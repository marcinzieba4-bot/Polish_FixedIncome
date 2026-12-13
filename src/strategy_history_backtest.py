"""Run the frozen strategy (STRATEGY.md rules, parameters unchanged) over the whole 2021-2026 retrospective history.

The rules were designed on Sep 2025 - Mar 2026 and first tested on Apr - Dec 2026. Jan 2021 - Aug 2025 was never
looked at when they were set, so it is a second, much longer out-of-sample test spanning the 2021-2022 hiking cycle,
the 2023 cuts, the 2024 hold and the 2025-2026 easing.

Inputs : data/strategy/history/panel.json (python src/strategy_history.py; python src/strategy_data.py --rebuild --history)
Output : data/strategy/history/backtest_history.json
Usage  : python src/strategy_history_backtest.py
"""
from __future__ import annotations

import json
import math
import statistics as st
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import strategy_backtest as sb  # noqa: E402

START, END = "2020-12-30", sb.OOS1  # last 2020 close: positions decided here trade on 4 Jan 2021
YEARS = {str(y): (f"{y}-01-01", f"{y}-12-31") for y in range(2021, 2027)}
PERIODS = {**{f"{y}": v for y, v in YEARS.items()},
           "Never seen: Jan 2021 - Aug 2025": ("2021-01-01", "2025-08-31"),
           "Design + first test: Sep 2025 - Dec 2026": ("2025-09-01", END),
           "Full: Jan 2021 - Dec 2026": (START, END)}


# Official TBSP.Index calendar-year returns, % (GPW Benchmark monthly "stopy zwrotu" sheets, December of each year;
# 2026 = year to 30 Nov from the November 2026 sheet), e.g.
# https://gpwbenchmark.pl/pub/BENCHMARK/files/PDF/statystyki/2025_12_stopy_zwrotu.pdf
OFFICIAL_TBSP = {"2021": -9.74, "2022": -5.03, "2023": 12.80, "2024": 3.27, "2025": 9.51, "2026 to 30 Nov": 1.81}


def replica_check(pn):
    """Rebuilt TBSP total return per calendar year vs the official index."""
    out = {}
    for k, off in OFFICIAL_TBSP.items():
        y = k[:4]
        hi = f"{y}-11-30" if "Nov" in k else f"{y}-12-31"
        R = [pn.P["tbsp_tr"].get(d, 0.0) for d in pn.D if f"{y}-01-01" <= d <= hi]
        rep = (math.prod(1 + r for r in R) - 1) * 100
        out[k] = dict(official=off, replica=round(rep, 2), diff_bp=round((rep - off) * 100, 0))
    return out


def corr(x, y):
    if len(x) < 3:
        return None
    mx, my = st.mean(x), st.mean(y)
    sx = math.sqrt(sum((a - mx) ** 2 for a in x))
    sy = math.sqrt(sum((b - my) ** 2 for b in y))
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy) if sx and sy else None


def evidence_by_year(pn):
    """Re-test the reports' evidence year by year on the full history (same definitions as STRATEGY.md)."""
    D, px, cv = pn.D, pn.px, pn.P["curve"]
    s210 = {d: sb.zc(cv[d], 10) * 100 - sb.zc(cv[d], 2) * 100 for d in D}  # 2s10s, bp
    out = {}
    for y, (lo, hi) in YEARS.items():
        idx = [k for k, d in enumerate(D) if lo <= d <= hi]
        if not idx:
            continue
        # S1 evidence: rich/cheap level (bucket-demeaned) vs its change over the next 20 sessions
        xs, ys = [], []
        for k in idx:
            if k + 20 >= len(D):
                break
            d, d2 = D[k], D[k + 20]
            by_b = {}
            for t, v in px[d].items():
                b = sb.bucket_of(v[6])
                if b and v[5] is not None:
                    by_b.setdefault(b, []).append(t)
            for b, ts in by_b.items():
                if len(ts) < 2:
                    continue
                m = st.mean(px[d][t][5] for t in ts)
                for t in ts:
                    if t in px[d2] and px[d2][t][5] is not None:
                        xs.append(px[d][t][5] - m)
                        ys.append(px[d2][t][5] - px[d][t][5])
        # auctions: 2s10s change into the auction (close T-3 -> T-1) and after it (close T -> T+3), bp
        pre, post, n_auc = [], [], 0
        for a in pn.auc:
            if a in pn.i and lo <= a <= hi:
                k = pn.i[a]
                if k >= 3 and k + 3 < len(D):
                    pre.append(s210[D[k - 1]] - s210[D[k - 3]])
                    post.append(s210[D[k + 3]] - s210[D[k]])
                    n_auc += 1
        # month-end: daily 2s10s change on the last two sessions of a month vs the other sessions
        me, other = [], []
        for k in idx:
            if k == 0 or k + 1 >= len(D):
                continue
            ch = s210[D[k]] - s210[D[k - 1]]
            last2 = D[k + 1][:7] != D[k][:7] or (k + 2 < len(D) and D[k + 2][:7] != D[k][:7])
            (me if last2 else other).append(ch)
        # policy gap range
        gaps = [sb.policy_gap(pn, D[k])[0] for k in idx]
        out[y] = dict(rc_level_vs_fwd20_corr=corr(xs, ys), n_obs=len(xs),
                      auctions=n_auc, s2s10_into_auction=st.mean(pre) if pre else None,
                      s2s10_after_auction=st.mean(post) if post else None,
                      s2s10_month_end=st.mean(me) if me else None, s2s10_other=st.mean(other) if other else None,
                      gap_min=min(gaps), gap_max=max(gaps), nbp_start=sb.nbp_ref(D[idx[0]]), nbp_end=sb.nbp_ref(D[idx[-1]]))
    return out


def episodes(rows, key="pol_dur", pn=None):
    """On/off episodes of a policy tier with the signal at entry and the gross P&L they earned. A decision at close i is
    traded at close i+1 (one-session lag), so an episode decided on sessions i0..i1 earns the P&L of rows i0+2..i1+2."""
    eps, i0 = [], None
    flag = [r["meta"].get(f"{key}_on", 0.0) for r in rows]
    for i, on in enumerate(flag + [0.0]):
        if on and i0 is None:
            i0 = i
        elif not on and i0 is not None:
            i1 = i - 1
            r0 = rows[i0]
            g0, z0 = (r0["meta"].get("pol_curve_gap"), r0["meta"].get("pol_curve_z1"))
            if g0 is None and pn is not None:
                g0, z0 = sb.policy_gap(pn, r0["d"])
            eps.append(dict(start=r0["d"], end=rows[i1]["d"], days=i1 - i0 + 1, sign=flag[i0], gap=g0, z1=z0,
                            pnl=sum(r["sleeves"].get(key, 0.0) for r in rows[i0 + 1:i1 + 3])))
            i0 = None
    return eps


def tier2_checks(pn):
    """(a) the hike guard: tier 2 alone with and without the 'no hike in 3 months' rule; (b) the threshold grid on the
    never-seen window (the 2026 grid in STRATEGY.md was contaminated; 2021 - Aug 2025 is not)."""
    out = {}
    keep_hikes = list(sb.NBP_HIKES)
    for tag, hikes in (("with_hike_guard", keep_hikes), ("without_hike_guard", [])):
        sb.NBP_HIKES = hikes
        rows, _ = sb.run(start=START, end=END, sleeves=("pol_dur",), pn=pn)
        res = sb.summarize(rows, ("pol_dur",), PERIODS)
        out[tag] = dict(by_period={k: round(v["sleeves"]["pol_dur"]["gross"]["total_bp"], 1) for k, v in res.items()},
                        episodes=episodes(rows, "pol_dur", pn))
    sb.NBP_HIKES = keep_hikes
    keep = dict(sb.PAR)
    grid = []
    for g in (100.0, 125.0, 150.0, 175.0):
        for z in (0.0, 15.0, 25.0, 35.0):
            sb.PAR.update(t2_gap=g, t2_z1=z)
            rows, _ = sb.run(start=START, end=END, sleeves=("pol_dur",), pn=pn)
            res = sb.summarize(rows, ("pol_dur",), PERIODS)
            grid.append(dict(gap=g, z1=z, never_seen_net=res["Never seen: Jan 2021 - Aug 2025"]["alpha"]["total_bp"],
                             y2026_net=res["2026"]["alpha"]["total_bp"], full_net=res["Full: Jan 2021 - Dec 2026"]["alpha"]["total_bp"],
                             episodes=len(episodes(rows, "pol_dur", pn))))
    sb.PAR.clear()
    sb.PAR.update(keep)
    out["grid"] = grid
    return out


def s1_grid(pn, pn_rc):
    """Exploratory, with hindsight: S1 entry/exit thresholds by year. The frozen rule is E=4, X=0."""
    out = []
    for E in (3.0, 4.0, 5.0, 6.0, 8.0):
        for X in (0.0, 1.0, 2.0):
            rec = dict(E=E, X=X)
            for tag, P in (("base", pn), ("quoted", pn_rc)):
                rows, _ = sb.run(start=START, end=END, sleeves=("rv",), pn=P, rv_kw=dict(a=0.0, b=1.0, E=E, X=X))
                res = sb.summarize(rows, ("rv",), PERIODS)
                rec[tag] = {k: round(v["alpha"]["total_bp"], 1) for k, v in res.items()}
                rec[tag + "_gross"] = {k: round(v["gross"]["total_bp"], 1) for k, v in res.items()}
            out.append(rec)
    return out


def table(res, label):
    print(f"\n=== {label}")
    print(f"{'period':40} {'TBSP':>7} {'port':>7} {'alpha':>7} {'IR':>5} {'TE':>4} {'DD':>5} {'cost':>5} | {'S1':>6} {'S5a':>6} {'S5b':>6} {'dur days':>9}")
    for name, b in res.items():
        a, sl = b["alpha"], b["sleeves"]
        print(f"{name:40} {b['tbsp_pct']:+6.2f}% {b['port_pct']:+6.2f}% {a['total_bp']:+6.1f} {(a['ir'] or 0):5.2f} {a['vol_bp']:4.0f} "
              f"{a['maxdd_bp']:5.0f} {b['cost_bp']:5.1f} | {sl['rv']['gross']['total_bp']:+6.1f} {sl['pol_curve']['gross']['total_bp']:+6.1f} "
              f"{sl['pol_dur']['gross']['total_bp']:+6.1f} {b['days_with_duration']:4}/{b['n_days']}")


def table6(res, label, sleeves):
    print(f"\n=== {label}")
    print(f"{'period':40} {'alpha':>7} {'IR':>5} {'TE':>4} {'DD':>5} {'cost':>5} | " + " ".join(f"{s:>7}" for s in sleeves))
    for name, b in res.items():
        a, sl = b["alpha"], b["sleeves"]
        print(f"{name:40} {a['total_bp']:+6.1f} {(a['ir'] or 0):5.2f} {a['vol_bp']:4.0f} {a['maxdd_bp']:5.0f} {b['cost_bp']:5.1f} | "
              + " ".join(f"{sl[s]['gross']['total_bp']:+7.1f}" for s in sleeves))


def s6_runs():
    """The auction sleeve S6 (10Y supply cycle, from the 2021-2026 in-sample study) alone and added to the strategy, under four
    cost cases: model half-spreads (1.5/1.0/0.75bp), model x quoted-spread regime, the user's execution (0.45bp half-spread,
    ~2 ticks per side at 5Y) flat, and the user's execution x regime."""
    panels = {"model": sb.Panel(history=True), "model x regime": sb.Panel(history=True, regime_costs=True),
              "user": sb.Panel(history=True, cost_profile="user"),
              "user x regime": sb.Panel(history=True, regime_costs=True, cost_profile="user")}
    combos = {
        "S6 alone": (("auc10",), None),
        "frozen core (S1 E4 + S5a + S5b) + S6": (sb.CORE_SLEEVES + ("auc10",), None),
        "v3: S1 E4 + S5b + S6 (no S5a)": (("rv", "pol_dur", "auc10"), None),
        "v3 without S6: S1 E4 + S5b": (("rv", "pol_dur"), None),
        "S1 E4 alone": (("rv",), None),
    }
    out = {}
    for cname, P in panels.items():
        out[cname] = {}
        for lab, (sl, kw) in combos.items():
            rows, _ = sb.run(start=START, end=END, sleeves=sl, pn=P, rv_kw=kw)
            res = sb.summarize(rows, sl, PERIODS)
            out[cname][lab] = res
            table6(res, f"{lab} | costs: {cname}", sl)
    return out


TICKS = {"0.04": 2.0, "0.06": 3.0, "0.08": 4.0, "0.10": 5.0}  # full bid/ask in price -> half-spread in ticks per side
FULL = "Full: Jan 2021 - Dec 2026"


def _lev_stats(rows, sl):
    """Headline numbers of one run, plus leverage and capacity measures for a long-only benchmarked fund."""
    res = sb.summarize(rows, sl, PERIODS)
    f = res[FULL]
    a = f["alpha"]
    mon = {}
    for r in rows:
        if r["d"] >= "2021-01-01":
            mon[r["d"][:7]] = mon.get(r["d"][:7], 0.0) + sum(r["sleeves"].values()) - r["net_cost"]
    mv = [r["mv"] for r in rows if r["d"] >= "2021-01-01"]
    lost = [abs(r["floor_lost"]) for r in rows if r["d"] >= "2021-01-01"]
    want = [sum(sum(v.values()) for s_, v in r["pos"].items() if s_ != "lo_fix") for r in rows if r["d"] >= "2021-01-01"]
    got = [r["active_dur"] for r in rows if r["d"] >= "2021-01-01"]
    fill = sum(abs(g) for g in got) / max(sum(abs(w) for w in want), 1e-9)
    return dict(net=a["total_bp"], ann=a["ann_bp"], ir=a["ir"], te=a["vol_bp"], maxdd=a["maxdd_bp"],
                gross=f["gross"]["total_bp"], cost=f["cost_bp"], years={y: res[y]["alpha"]["total_bp"] for y in YEARS},
                never_seen=res["Never seen: Jan 2021 - Aug 2025"]["alpha"]["total_bp"],
                worst_month=min(mon.values()), worst_month_at=min(mon, key=mon.get),
                cash_peak=max(mv), cash_avg_when_long=st.mean([v for v in mv if v > 1e-6] or [0.0]),
                days_cash_over_10pct=sum(v > 0.10 for v in mv), max_uw_share=f["max_uw_share"],
                days_short_needed=f["days_short_needed"], days_floor_bound=sum(v > 1e-4 for v in lost), floor_lost_max=max(lost),
                active_dur_max=f["active_dur_max"], fill=fill,
                sleeves={k: (v["gross"]["total_bp"], v["standalone_cost_bp"]) for k, v in f["sleeves"].items()})


def lev_runs():
    """Auction sleeve S6 scaled up (leverage), at execution costs of 0.04-0.10 price bid/ask (flat in price across bonds),
    with same-close buys and sells priced as switch packages at one leg's spread. Funding of S6: "cash" (outright vs
    repo/cash: the long leg needs borrowed cash) or "hybrid" (underweight sold into cash; overweight as a cash-neutral
    switch out of the 2Y basket: no borrowing). The long-only floor is strict: underweight beyond 90% of the benchmark
    holding is dropped, so large sizes are truncated by what TBSP holds.
    Also the adopted mix (S1 + S5b + S6) with S6 at several sizes, and S1 with and without switch pricing."""
    pn = sb.Panel(history=True, switch_pricing=True)
    keep = dict(sb.PAR)
    out = {"ticks_per_side": TICKS, "s6_alone": {}, "mix": {}, "s1": {}, "capacity": {}}
    # benchmark capacity: DV01 the TBSP holds in the baskets S6 trades (an underweight can be at most 90% of it)
    D = [d for d in pn.D if "2021-01-01" <= d <= END]
    for nm, (lo, hi) in (("10Y basket 8-11y", sb.BASKETS["10Y"]), ("6.5-11y bucket", (6.5, 11.0)),
                         ("2Y basket 1.5-3y", sb.BASKETS["2Y"]), ("1.5-3.5y bucket", (1.5, 3.5))):
        v = sorted(sum(w * pn.px[d][t][2] for t, w in pn.tb[d].items() if t in pn.px[d] and lo <= pn.px[d][t][6] < hi) for d in D)
        out["capacity"][nm] = dict(min=v[0], p10=v[len(v) // 10], median=v[len(v) // 2])
    print("TBSP DV01 held (dur-yr of NAV):", {k: {kk: round(x, 2) for kk, x in c.items()} for k, c in out["capacity"].items()})
    try:
        for bid_ask, tk in TICKS.items():
            pn.tick_cost = tk
            out["s6_alone"][bid_ask], out["mix"][bid_ask], out["s1"][bid_ask] = {}, {}, {}
            for fund in ("cash", "hybrid"):
                sb.PAR["auc10_fund"] = fund
                for size in (0.25, 0.5, 0.75, 1.0, 1.5, 2.0):
                    sb.PAR["auc10_size"] = size
                    rows, _ = sb.run(start=START, end=END, sleeves=("auc10",), pn=pn)
                    r = out["s6_alone"][bid_ask][f"{fund} {size}"] = _lev_stats(rows, ("auc10",))
                    print(f"bid/ask {bid_ask} S6 {fund:6} {size:4}: net {r['net']:+7.1f} ann {r['ann']:+6.1f} IR {r['ir']:.2f} "
                          f"TE {r['te']:5.1f} DD {r['maxdd']:+7.1f} cash peak {r['cash_peak']:.3f} uw {r['max_uw_share']:.2f} "
                          f"floor days {r['days_floor_bound']} fill {r['fill']:.2f}")
            sb.PAR["auc10_fund"] = "hybrid"
            for size in (0.25, 0.5, 0.75, 1.0):
                sb.PAR["auc10_size"] = size
                sl = ("rv", "pol_dur", "auc10")
                rows, _ = sb.run(start=START, end=END, sleeves=sl, pn=pn)
                r = out["mix"][bid_ask][f"S1 + S5b + S6 hybrid {size}"] = _lev_stats(rows, sl)
                print(f"bid/ask {bid_ask} mix S6 {size}: net {r['net']:+7.1f} IR {r['ir']:.2f} TE {r['te']:5.1f} DD {r['maxdd']:+7.1f}")
            rows, _ = sb.run(start=START, end=END, sleeves=("rv", "pol_dur"), pn=pn)
            out["mix"][bid_ask]["S1 + S5b (no S6)"] = _lev_stats(rows, ("rv", "pol_dur"))
            for sw in (True, False):
                pn.switch_pricing = sw
                rows, _ = sb.run(start=START, end=END, sleeves=("rv",), pn=pn)
                r = out["s1"][bid_ask]["switch pricing" if sw else "each leg pays"] = _lev_stats(rows, ("rv",))
                print(f"bid/ask {bid_ask} S1 {'switch' if sw else 'legs  '}: net {r['net']:+7.1f} IR {r['ir']:.2f} cost {r['cost']:.1f}")
            pn.switch_pricing = True
    finally:
        sb.PAR.clear()
        sb.PAR.update(keep)
        pn.tick_cost, pn.switch_pricing = None, False
    return out


def _risk(rows, pn, tick, sl):
    """Full risk card of one run (daily net alpha vs TBSP, bp of NAV, from 4 Jan 2021)."""
    R = [r for r in rows if r["d"] >= "2021-01-01"]
    a = [sum(r["sleeves"].values()) - r["net_cost"] for r in R]
    g = [sum(r["sleeves"].values()) for r in R]
    n, yrs = len(a), len(a) / 252
    m, sd = st.mean(a), st.pstdev(a)
    dn = math.sqrt(sum(min(x, 0.0) ** 2 for x in a) / n)
    cum, c = [], 0.0
    for x in a:
        c += x
        cum.append(c)
    peak, pk_i, mdd, dd_pk, dd_tr = 0.0, -1, 0.0, None, None
    under, longest, start = 0, 0, None
    for i, v in enumerate(cum):
        if v >= peak:
            peak, pk_i = v, i
        if v - peak < mdd:
            mdd, dd_pk, dd_tr = v - peak, pk_i, i
    rec = next((i for i in range(dd_tr, n) if cum[i] >= (cum[dd_pk] if dd_pk >= 0 else 0.0)), None) if dd_tr is not None else None
    run_pk, uw = 0.0, (None, None)
    for i, v in enumerate(cum):
        if v >= run_pk:
            run_pk, under, start = v, 0, i
        else:
            under += 1
            if under > longest:
                longest, uw = under, (start, i)
    mon = {}
    for r, x in zip(R, a):
        mon[r["d"][:7]] = mon.get(r["d"][:7], 0.0) + x
    mv = sorted(mon.values())
    k5 = max(1, round(0.05 * len(mv)))
    mm, ms = st.mean(mv), st.pstdev(mv)
    skew = sum((x - mm) ** 3 for x in mv) / len(mv) / ms ** 3 if ms > 0 else 0.0
    roll = [cum[i] - (cum[i - 252] if i >= 252 else 0.0) for i in range(251, n)]
    tb = [r["tbsp"] * 1e4 for r in R]
    mt, vt = st.mean(tb), st.pvariance(tb)
    cov = sum((x - m) * (y - mt) for x, y in zip(a, tb)) / n
    # notional traded (share of NAV) from the net book
    turn, prev = 0.0, {}
    for r in R:
        net = {}
        for s_, pos in r["pos"].items():
            for t, v in pos.items():
                net[t] = net.get(t, 0.0) + v
        px = pn.px[r["d"]]
        for t in set(net) | set(prev):
            dx = abs(net.get(t, 0.0) - prev.get(t, 0.0))
            if dx and t in px:
                turn += dx / px[t][2] * 100 / px[t][3]
        prev = net
    cost = sum(r["net_cost"] for r in R)
    gross = sum(g)
    sl_g = {s_: [r["sleeves"].get(s_, 0.0) for r in R] for s_ in sl}
    corr = {}
    for i, s1 in enumerate(sl):
        for s2 in sl[i + 1:]:
            x, y = sl_g[s1], sl_g[s2]
            sx, sy = st.pstdev(x), st.pstdev(y)
            if sx > 0 and sy > 0:
                mx, my = st.mean(x), st.mean(y)
                corr[f"{s1}~{s2}"] = sum((u - mx) * (v - my) for u, v in zip(x, y)) / n / sx / sy
    years = {}
    for y in YEARS:
        idx = [i for i, r in enumerate(R) if r["d"][:4] == y]
        years[y] = dict(net=sum(a[i] for i in idx), gross=sum(g[i] for i in idx), cost=sum(R[i]["net_cost"] for i in idx))
    ns = [x for r, x in zip(R, a) if r["d"] <= "2025-08-31"]
    worst = []
    for mo in sorted(mon, key=mon.get)[:5]:
        idx = [i for i, r in enumerate(R) if r["d"][:7] == mo]
        worst.append(dict(month=mo, net=mon[mo], cost=sum(R[i]["net_cost"] for i in idx),
                          gross={s_: sum(R[i]["sleeves"].get(s_, 0.0) for i in idx) for s_ in sl}))
    cv = sorted(r["mv"] for r in R)
    ad = [r["active_dur"] for r in R]
    return dict(total=sum(a), ann=m * 252, te=sd * math.sqrt(252), ir=m / sd * math.sqrt(252) if sd > 0 else None,
                sortino=m * 252 / (dn * math.sqrt(252)) if dn > 0 else None, maxdd=mdd,
                dd_peak=R[dd_pk]["d"] if dd_pk is not None and dd_pk >= 0 else R[0]["d"], dd_trough=R[dd_tr]["d"] if dd_tr is not None else None,
                dd_recovered=R[rec]["d"] if rec is not None else None, longest_underwater_sessions=longest,
                underwater_from=R[uw[0]]["d"] if uw[0] is not None else None, underwater_to=R[uw[1]]["d"] if uw[1] is not None else None,
                worst_months=worst,
                months=len(mv), pos_months=sum(x > 0 for x in mv) / len(mv), best_month=mv[-1], worst_month=mv[0],
                worst_month_at=min(mon, key=mon.get), var95_month=mv[k5 - 1], cvar95_month=st.mean(mv[:k5]), skew_month=skew,
                worst_12m=min(roll) if roll else None, best_12m=max(roll) if roll else None,
                corr_tbsp=cov / math.sqrt(vt) / sd if vt > 0 and sd > 0 else None, beta_tbsp=cov / vt if vt > 0 else None,
                gross_yr=gross / yrs, cost_yr=cost / yrs, turnover_yr=turn / yrs, be_ticks=gross * tick / cost if cost > 0 else None,
                active_dur_avg=st.mean(ad), active_dur_max=max(ad), active_dur_min=min(ad),
                days_long=sum(x > 0.01 for x in ad) / n, days_short=sum(x < -0.01 for x in ad) / n,
                cash_peak=cv[-1], cash_p95=cv[int(0.95 * n)], days_cash_over_10pct=sum(x > 0.10 for x in cv), years=years, pos_years=sum(v["net"] > 0 for v in years.values()),
                ann_since_2024=st.mean([x for r, x in zip(R, a) if r["d"] >= "2024-01-01"]) * 252,
                ann_since_2025=st.mean([x for r, x in zip(R, a) if r["d"] >= "2025-01-01"]) * 252,
                never_seen=sum(ns), since_sep25=sum(x for r, x in zip(R, a) if r["d"] >= "2025-09-01"),
                sleeves={s_: dict(gross_yr=sum(v) / yrs) for s_, v in sl_g.items()}, sleeve_corr=corr,
                cum=[(R[i]["d"], round(cum[i], 2)) for i in range(0, n, 1 if len(sl) > 1 else 5)] + [(R[-1]["d"], round(cum[-1], 2))])


def report_runs():
    """Everything the complete report (REPORT.md) needs: each working sleeve alone and the two portfolios, at bid/ask
    0.04 / 0.06 / 0.08 / 0.10 in price (flat across bonds, half per side), switches at one spread, S6 hybrid-funded."""
    pn = sb.Panel(history=True, switch_pricing=True)
    keep = dict(sb.PAR)
    cfg = {"S1 rich/cheap": (("rv",), None), "S5b policy duration": (("pol_dur",), None),
           "S6 auction 0.25": (("auc10",), 0.25), "S6 auction 0.5": (("auc10",), 0.5),
           "Portfolio A: S1 + S5b + S6 0.25": (("rv", "pol_dur", "auc10"), 0.25),
           "Portfolio B: S1 + S5b + S6 0.5": (("rv", "pol_dur", "auc10"), 0.5),
           "S1 + S6 0.5 (no S5b)": (("rv", "auc10"), 0.5)}
    out = {"ticks_per_side": TICKS, "runs": {}}
    try:
        for ba, tk in TICKS.items():
            pn.tick_cost = tk
            out["runs"][ba] = {}
            for lab, (sl, size) in cfg.items():
                sb.PAR["auc10_fund"] = "hybrid"
                if size:
                    sb.PAR["auc10_size"] = size
                rows, _ = sb.run(start=START, end=END, sleeves=sl, pn=pn)
                r = out["runs"][ba][lab] = _risk(rows, pn, tk, sl)
                print(f"{ba} {lab:34} net/yr {r['ann']:+6.1f} IR {r['ir']:.2f} TE {r['te']:5.1f} DD {r['maxdd']:+6.1f} "
                      f"worst m {r['worst_month']:+6.1f} +m {r['pos_months']:.0%} BE {r['be_ticks'] or 0:.1f}")
                sb.PAR.clear()
                sb.PAR.update(keep)
    finally:
        sb.PAR.clear()
        sb.PAR.update(keep)
        pn.tick_cost, pn.switch_pricing = None, False
    return out


def main():
    out = {}
    if "--report" in sys.argv:  # the complete report's runs, merged into the existing results file
        p = sb.ROOT / "data" / "strategy" / "history" / "backtest_history.json"
        prev = json.loads(p.read_text()) if p.exists() else {}
        prev["report"] = report_runs()
        p.write_text(json.dumps(prev, indent=1, default=float))
        print("wrote", p)
        return
    if "--lev" in sys.argv:  # S6 leverage x execution cost x funding grid, merged into the existing results file
        p = sb.ROOT / "data" / "strategy" / "history" / "backtest_history.json"
        prev = json.loads(p.read_text()) if p.exists() else {}
        prev["s6_leverage"] = lev_runs()
        p.write_text(json.dumps(prev, indent=1, default=float))
        print("wrote", p)
        return
    if "--s6" in sys.argv:  # only the auction-sleeve runs, merged into the existing results file
        p = sb.ROOT / "data" / "strategy" / "history" / "backtest_history.json"
        prev = json.loads(p.read_text()) if p.exists() else {}
        prev["s6"] = s6_runs()
        prev["params"] = sb.PAR
        p.write_text(json.dumps(prev, indent=1, default=float))
        print("wrote", p)
        return
    pn = sb.Panel(history=True)
    pn_rc = sb.Panel(history=True, regime_costs=True)
    print("NBP hikes:", sb.NBP_HIKES)
    out["replica_check"] = replica_check(pn)
    print("TBSP replica vs official (%):", out["replica_check"])
    print("cost scale (short/mid/long) by year-mid:", {m: [round(x, 2) for x in pn_rc.cost_scale[m]] for m in sorted(pn_rc.cost_scale) if m[5:] == "06"})
    for tag, P in (("base_costs", pn), ("regime_costs", pn_rc)):
        rows, _ = sb.run(start=START, end=END, sleeves=sb.CORE_SLEEVES, pn=P)
        res = sb.summarize(rows, sb.CORE_SLEEVES, PERIODS)
        table(res, f"core strategy, {tag}")
        dn_rows, _ = sb.run(start=START, end=END, sleeves=("rv", "pol_curve"), pn=P)
        dn = sb.summarize(dn_rows, ("rv", "pol_curve"), PERIODS)
        print("  duration-neutral only (S1 + S5a), net bp / IR:",
              {k: (round(v["alpha"]["total_bp"], 1), round(v["alpha"]["ir"] or 0, 2)) for k, v in dn.items()})
        rv_rows, _ = sb.run(start=START, end=END, sleeves=("rv",), pn=P)
        rv = sb.summarize(rv_rows, ("rv",), PERIODS)
        print("  S1 alone, net bp / IR / cost:",
              {k: (round(v["alpha"]["total_bp"], 1), round(v["alpha"]["ir"] or 0, 2), round(v["cost_bp"], 1)) for k, v in rv.items()})
        out[tag] = dict(summary=res, duration_neutral_only=dn, rv_only=rv,
                        monthly={s: sb.monthly(rows, lambda r, s=s: r["sleeves"].get(s, 0.0)) for s in sb.CORE_SLEEVES + ("lo_fix",)} |
                                {"cost": sb.monthly(rows, lambda r: -r["net_cost"]), "tbsp": sb.monthly(rows, lambda r: r["tbsp"] * 1e4)})
        if tag == "base_costs":
            out["daily"] = [dict(d=r["d"], tbsp=r["tbsp"], sleeves=r["sleeves"], net_cost=r["net_cost"], active_dur=r["active_dur"],
                                 gap=r["meta"].get("pol_curve_gap"), z1=r["meta"].get("pol_curve_z1"),
                                 t1=r["meta"].get("pol_curve_on"), t2=r["meta"].get("pol_dur_on")) for r in rows]
            out["tier2_episodes"] = episodes(rows, "pol_dur")
            out["tier1_episodes"] = episodes(rows, "pol_curve")
            out["max_uw_share"] = max(r["max_uw_share"] for r in rows)
            out["short_needed_days"] = sum(r["short_needed"] for r in rows)
            print("\n  tier-2 episodes (start, end, sessions, gross bp, entry gap, entry 1Y-NBP):")
            for e in out["tier2_episodes"]:
                print(f"    {e['start']} -> {e['end']} {e['days']:4}d {e['pnl']:+7.1f}bp gap {e['gap'] or 0:+5.0f} z1 {e['z1'] or 0:+4.0f}")
            print("  tier-1 episodes:")
            for e in out["tier1_episodes"]:
                print(f"    {e['start']} -> {e['end']} {e['days']:4}d {e['pnl']:+7.1f}bp sign {e['sign']:+.0f} gap {e['gap'] or 0:+5.0f}")
            print("  max underweight share", round(out["max_uw_share"], 3), "short-needed days", out["short_needed_days"])
    rej_rows, _ = sb.run(start=START, end=END, sleeves=sb.REJECTED, pn=pn)
    rej = sb.summarize(rej_rows, sb.REJECTED, PERIODS)
    out["rejected"] = rej
    print("\n-- rejected sleeves, standalone gross / standalone cost (base costs):")
    for name, b in rej.items():
        print(f"  {name:40}", {s: (round(v["gross"]["total_bp"], 1), round(v["standalone_cost_bp"], 1)) for s, v in b["sleeves"].items() if s != "lo_fix"})
    t2 = tier2_checks(pn)
    out["tier2_checks"] = t2
    print("\n-- tier 2 alone, gross bp by period:")
    for tag in ("with_hike_guard", "without_hike_guard"):
        print(f"  {tag}: {t2[tag]['by_period']}")
        for e in t2[tag]["episodes"]:
            print(f"     {e['start']} -> {e['end']} {e['days']:4}d {e['pnl']:+7.1f}bp gap {e['gap'] or 0:+5.0f} z1 {e['z1'] or 0:+4.0f}")
    print("  threshold grid (gap, 1Y-NBP): never-seen net | 2026 net | full net | episodes")
    for g in t2["grid"]:
        print(f"    {g['gap']:5.0f} {g['z1']:4.0f}: {g['never_seen_net']:+7.1f} | {g['y2026_net']:+6.1f} | {g['full_net']:+7.1f} | {g['episodes']}")
    g1 = s1_grid(pn, pn_rc)
    out["s1_grid"] = g1
    print("\n-- S1 grid (hindsight), net bp by year at base | quoted costs:")
    for r in g1:
        yrs = [str(y) for y in range(2021, 2027)]
        print(f"  E={r['E']:.0f} X={r['X']:.0f}: " + " ".join(f"{y[2:]}:{r['base'][y]:+5.1f}/{r['quoted'][y]:+5.1f}" for y in yrs)
              + f" | full {r['base']['Full: Jan 2021 - Dec 2026']:+6.1f}/{r['quoted']['Full: Jan 2021 - Dec 2026']:+6.1f}")
    # Revision suggested by the history (chosen with hindsight on 2021-2026, so not an out-of-sample result):
    # drop S5a, raise the S1 entry to 6bp, keep S5b with its hike guard.
    v2 = {}
    for tag, P in (("base_costs", pn), ("regime_costs", pn_rc)):
        rows, _ = sb.run(start=START, end=END, sleeves=("rv", "pol_dur"), pn=P, rv_kw=dict(a=0.0, b=1.0, E=6.0, X=0.0))
        v2[tag] = sb.summarize(rows, ("rv", "pol_dur"), PERIODS)
        print(f"\n-- v2 candidate (S1 E=6 X=0 + S5b, no S5a), {tag}: net bp / IR / cost:",
              {k: (round(v["alpha"]["total_bp"], 1), round(v["alpha"]["ir"] or 0, 2), round(v["cost_bp"], 1)) for k, v in v2[tag].items()})
    out["v2_candidate"] = v2
    nos5a = {}
    for tag, P in (("base_costs", pn), ("regime_costs", pn_rc)):
        rows, _ = sb.run(start=START, end=END, sleeves=("rv", "pol_dur"), pn=P)
        nos5a[tag] = sb.summarize(rows, ("rv", "pol_dur"), PERIODS)
        print(f"-- frozen without S5a (S1 E=4 + S5b), {tag}:", {k: round(v["alpha"]["total_bp"], 1) for k, v in nos5a[tag].items()})
    out["frozen_without_s5a"] = nos5a
    ev = evidence_by_year(pn)
    out["evidence_by_year"] = ev
    print("\n-- evidence by year")
    for y, e in ev.items():
        print(f"  {y}: rc level vs next-20d change corr {e['rc_level_vs_fwd20_corr']:+.2f} (n={e['n_obs']}); auctions {e['auctions']}: "
              f"2s10s into {e['s2s10_into_auction']:+.2f} after {e['s2s10_after_auction']:+.2f}bp; month-end {e['s2s10_month_end']:+.2f} vs "
              f"{e['s2s10_other']:+.2f}/day; gap {e['gap_min']:+.0f}..{e['gap_max']:+.0f}bp; NBP {e['nbp_start']:.2f}->{e['nbp_end']:.2f}")
    out["s6"] = s6_runs()
    out["s6_leverage"] = lev_runs()
    out["report"] = report_runs()
    out["params"], out["nbp"], out["nbp_hikes"] = sb.PAR, pn.P["nbp"], sb.NBP_HIKES
    out["cost_scale"] = pn_rc.cost_scale
    p = sb.ROOT / "data" / "strategy" / "history" / "backtest_history.json"
    p.write_text(json.dumps(out, indent=1, default=float))
    print("wrote", p)


if __name__ == "__main__":
    main()
