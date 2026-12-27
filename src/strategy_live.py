"""Live run of the adopted strategy (S1 + S5b + S6) to the latest BondSpot close, and the "what to do now" brief.

Steps (idempotent, safe to run every session):
  1. fetch new BondSpot closing fixings into data/strategy/fixing_history_full.json (holidays and pages that only repeat
     the previous session are skipped);
  2. merge them and the hand-kept live events (data/strategy/live/events.json: MoF auctions, NBP decisions, TBSP
     communiques, new fixed-rate lines) into data/strategy/history/inputs.json;
  3. extend data/strategy/history/panel.json with the new sessions only (each close is fitted once, point in time);
  4. run the strategy from 4 Jan 2021 with the recommended settings (Portfolio B: S6 0.5 dur-yr, hybrid funding; S1 and
     S5b as frozen), bid/ask 0.06 in price, switches at one spread. Auctions announced for later dates are put on the
     calendar, so S6's pre-auction underweight is known three sessions ahead;
  5. write data/strategy/live/today.json: the book from the last close, the trades for the next close with the reason for
     each, the S6 calendar for the coming weeks, S1 flags, the S5b policy gap, the live record and the market context;
  6. book the trades of every new close in data/strategy/live/blotter.json (append-only): trade = the engine's target at
     that close minus the booked position, executed at the BondSpot fixing, charged the model spread; the booked book is
     marked to market every session. Past entries are never rewritten, so a late input change shows up as a correcting
     trade on the next close, not as revised history.

Usage: python src/strategy_live.py [--no-fetch] [--size 0.5] [--tick 3]
REPORT.md explains the sleeves; STRATEGY.md section 3 has the full rules.
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import statistics as st
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import strategy_backtest as sb  # noqa: E402
import strategy_data as sd  # noqa: E402
from analytics import Bond  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
FULL = ROOT / "data/strategy/fixing_history_full.json"
INPUTS = ROOT / "data/strategy/history/inputs.json"
PANEL = ROOT / "data/strategy/history/panel.json"
LIVE = ROOT / "data/strategy/live"
LIVE_START = "2026-12-14"  # first session after the report window (REPORT.md ends 11 Dec 2026)
FIXED = sd.FIXED


def _j(p):
    return json.loads(pathlib.Path(p).read_text())


def _session(d: dt.date) -> bool:
    return d.weekday() < 5 and d not in sd.HOL


# ------------------------------------------------------------------ 1. fixings
def fetch_new_fixings(today: dt.date) -> list[str]:
    from fetch_bondspot import fetch_fixing
    H = _j(FULL)
    last = max(H)
    prev = {t: v[0] for t, v in H[last].items()}
    d, added = dt.date.fromisoformat(last) + dt.timedelta(days=1), []
    while d <= today:
        if _session(d):
            try:
                _, _, fx = fetch_fixing(d)
            except Exception as e:  # noqa: BLE001 - a missing page is a skipped day, reported
                print(d, "fetch failed:", e)
                fx = []
            row = {f["ticker"]: [f["fix_price"], f["fix_yld"]] for f in fx if f.get("fix_price") is not None}
            same = row and all(prev.get(t) == v[0] for t, v in row.items() if t[:2] in FIXED)
            if row and not same:
                H[d.isoformat()] = row
                prev = {t: v[0] for t, v in row.items()}
                added.append(d.isoformat())
            else:
                print(d, "no new fixing" + (" (page repeats the previous session)" if same else ""))
        d += dt.timedelta(days=1)
    if added:
        FULL.write_text(json.dumps(dict(sorted(H.items())), separators=(",", ":")))
    return added


# ------------------------------------------------------------------ 2. inputs
def update_inputs(ev) -> dict:
    I = _j(INPUTS)
    H = _j(FULL)
    last_in = max(I["fixings"])
    for d, row in H.items():
        if d > last_in and _session(dt.date.fromisoformat(d)):
            I["fixings"][d] = {t: v for t, v in row.items() if not t.startswith("_")}
    last = max(I["fixings"])
    have = {e["date"] for e in I["auction_events"]}
    for a in ev.get("auctions", []):
        if a.get("kind") == "cancelled":
            continue
        if a["date"] <= last and a["date"] not in have:
            I["auction_events"].append({k: a[k] for k in a if k != "src"} | {"src": a.get("src", "live")})
            if a["date"] not in I["auctions"]:
                I["auctions"].append(a["date"])
    I["auction_events"].sort(key=lambda e: e["date"])
    I["auctions"] = sorted(set(I["auctions"]))
    nbp = {d: r for d, r in I["nbp"]}
    nbp.update({d: r for d, r in ev.get("nbp", [])})
    I["nbp"] = sorted([d, r] for d, r in nbp.items())
    effs = {p["effective"] for p in I["portfolios"]}
    for p in ev.get("portfolios", []):
        ip = _j(ROOT / p)
        if ip["effective"] not in effs:
            I["portfolios"].append(dict(effective=ip["effective"], published=ip.get("published"),
                                        units={t: float(u) for t, u in ip["indices"]["TBSP.Index"]["units"].items()}))
    I["portfolios"].sort(key=lambda p: p["effective"])
    I["statics"].update(ev.get("statics", {}))
    INPUTS.write_text(json.dumps(I, separators=(",", ":")))
    return I


# ------------------------------------------------------------------ 3. panel
def extend_panel(I) -> list[str]:
    P = _j(PANEL)
    H, static = I["fixings"], I["statics"]
    dates = sorted(H)
    new = [d for d in dates if d not in P["px"]]
    unknown = sorted({t for d in new for t in H[d] if t[:2] in FIXED and t not in static})
    if unknown:
        print("WARNING: fixed-rate lines without coupon/maturity (add them to events.json 'statics'):", unknown)
    bonds = {t: Bond(t, s["isin"], s["coupon"], dt.date.fromisoformat(s["maturity"])) for t, s in static.items()}
    sd._W.update(H=H, bonds=bonds)
    for d in new:
        _, row, params = sd._row(d)
        i = dates.index(d)
        if i:
            pd_ = dates[i - 1]
            prow, pstl = P["px"][pd_], sd.add_bdays(dt.date.fromisoformat(pd_), 2)
            stl = sd.add_bdays(dt.date.fromisoformat(d), 2)
            for t, v in row.items():
                if t in prow:
                    cpn = sum(a for _, cd, a in bonds[t].flows(pstl) if pstl < cd <= stl and cd != bonds[t].maturity) \
                        if bonds[t].coupon else 0.0
                    v[4] = (v[3] + cpn) / prow[t][3] - 1.0
        P["px"][d], P["curve"][d] = row, params
    first_seen = {}
    for d in dates:
        for t in H[d]:
            first_seen.setdefault(t, d)
    known = [(p["effective"], p["effective"], p["units"]) for p in I["portfolios"]]
    units = sd.tbsp_units_path(dates, static, first_seen, sd.load_ops(), known)
    tbsp, tbsp_tr = {}, {}
    for i, d in enumerate(dates):
        mv = {t: n * P["px"][d][t][3] for t, n in units[d].items() if t in P["px"][d]}
        tot = sum(mv.values())
        tbsp[d] = {t: v / tot for t, v in mv.items()}
        if i:
            w = tbsp[dates[i - 1]]
            tbsp_tr[d] = sum(wt * (P["px"][d][t][4] if t in P["px"][d] and P["px"][d][t][4] is not None else 0.0)
                             for t, wt in w.items())
    P.update(dates=dates, bonds=static, first_seen=first_seen, tbsp=tbsp, tbsp_tr=tbsp_tr,
             auctions={d: [] for d in I["auctions"]}, nbp=I["nbp"])
    PANEL.write_text(json.dumps(P, separators=(",", ":")))
    return new


# ------------------------------------------------------------------ 4./5. run and brief
def _basket_yield(pn, d, name):
    b = pn.basket(d, name)
    return sum(s * pn.px[d][t][1] for t, s in b.items())


def _mv(pn, d, t, x):
    """% of NAV in market value for x duration-years of bond t."""
    return x / pn.px[d][t][2] * 100


def live(size=0.5, tick=3.0, ev=None):
    ev = ev or _j(LIVE / "events.json")
    pn = sb.Panel(history=True, switch_pricing=True)
    pn.tick_cost = tick
    keep = dict(sb.PAR)
    try:
        sb.PAR.update(auc10_size=size, auc10_fund="hybrid")
        last = pn.D[-1]
        k0 = len(pn.D) - 1
        fut, d = [], dt.date.fromisoformat(last)
        for n in range(1, 41):  # the next 40 sessions on the Polish calendar
            d = sd.add_bdays(d, 1)
            pn.i[d.isoformat()] = k0 + n
            fut.append(d.isoformat())
        upcoming = sorted({a["date"] for a in ev.get("auctions", []) if a["date"] > last and a.get("kind") != "cancelled"})
        pn.auc_days = sorted(set(pn.auc_days) | {a for a in upcoming if a in pn.i})
        rows, _ = sb.run(start="2021-01-04", end=last, sleeves=sb.ADOPTED_SLEEVES, pn=pn)
        out = brief(pn, rows, last, fut, upcoming, ev, size, tick)
        out["blotter"] = blotter_brief(book(pn, rows, ev, tick), pn, last)
    finally:
        sb.PAR.clear()
        sb.PAR.update(keep)
    return out


def s6_size_at(pn, d):
    i, sz = pn.i[d], 0.0
    for a in pn.auc_days:
        k = i - pn.i[a]
        if -sb.PAR["auc10_pre"] <= k <= -1:
            sz -= sb.PAR["auc10_size"]
        elif 0 <= k <= sb.PAR["auc10_post"] - 1:
            sz += sb.PAR["auc10_size"]
    return sz


def brief(pn, rows, last, fut, upcoming, ev, size, tick):
    r, rp = rows[-1], rows[-2]
    nxt = fut[0]
    px = pn.px[last]
    pos, pend = r["pos"], r.get("pending", {})
    # ---- S6 calendar: position held from each coming close, and the tickets at today's basket weights
    b10, b2 = pn.basket(last, "10Y"), pn.basket(last, "2Y")
    a10 = sum(s / px[t][2] for t, s in b10.items())
    a2 = sum(s / px[t][2] for t, s in b2.items())
    def s6_legs(sz):
        """market value (% of NAV) of the 10Y and 2Y legs for an S6 position of sz duration-years (hybrid funding)."""
        if sz < 0:
            return dict(y10=round(sz * a10 * 100, 2), y2=0.0)
        if sz > 0:
            x10, x2 = sz * a2 / (a2 - a10), -sz * a10 / (a2 - a10)
            return dict(y10=round(x10 * a10 * 100, 2), y2=round(x2 * a2 * 100, 2))
        return dict(y10=0.0, y2=0.0)

    sched, prev_sz = [], s6_size_at(pn, last)
    for d in fut[:25]:
        sz = s6_size_at(pn, d)
        if abs(sz - prev_sz) > 1e-9:
            hold, was = s6_legs(sz), s6_legs(prev_sz)
            aucs = [a for a in pn.auc_days if -sb.PAR["auc10_pre"] <= pn.i[d] - pn.i[a] <= sb.PAR["auc10_post"]]
            sched.append(dict(close=d, from_dur=round(prev_sz, 3), to_dur=round(sz, 3), auctions=aucs, hold=hold,
                              trade=dict(y10=round(hold["y10"] - was["y10"], 2), y2=round(hold["y2"] - was["y2"], 2))))
        prev_sz = sz
    # ---- S6: the most recent auction cycle (P&L of the sleeve and the 10Y basket yield move, pre and post)
    kinds = {e["date"]: e.get("kind") for e in _j(INPUTS)["auction_events"]}
    kinds.update({a["date"]: a.get("kind") for a in ev.get("auctions", [])})
    D, il = pn.D, pn.i[last]
    done = [a for a in pn.auc_days if a <= last]
    last_cycle = None
    if done:
        a = done[-1]
        ia = pn.i[a]
        e3, e5 = D[max(0, ia - sb.PAR["auc10_pre"])], D[min(il, ia + sb.PAR["auc10_post"])]
        y10 = lambda d: _basket_yield(pn, d, "10Y")
        last_cycle = dict(auction=a, kind=kinds.get(a), complete=ia + sb.PAR["auc10_post"] <= il,
                          pre_bp=round(sum(x["sleeves"].get("auc10", 0.0) for x in rows if e3 < x["d"] <= a), 1),
                          post_bp=round(sum(x["sleeves"].get("auc10", 0.0) for x in rows if a < x["d"] <= e5), 1),
                          y10_pre_bp=round((y10(a) - y10(e3)) * 100, 1), y10_post_bp=round((y10(e5) - y10(a)) * 100, 1))
    hol = sorted(h.isoformat() for h in sd.HOL if last < h.isoformat() <= (fut[24] if len(fut) > 24 else fut[-1]))
    # ---- S1: flags, signals, trades at the next close
    sig = sb.S1RV().signal(pn, last)
    state = r.get("live", {}).get("rv_state", {})
    flags = []
    for t, s_ in sorted(state.items(), key=lambda kv: -abs(sig.get(kv[0], 0.0))):
        if not s_:
            continue
        x = pend.get("rv", {}).get(t, 0.0)
        flags.append(dict(ticker=t, side="overweight" if s_ > 0 else "underweight", signal_bp=round(sig.get(t, 0.0), 1),
                          bucket=next(f"{lo:g}-{hi:g}Y" for lo, hi in sb.BUCKETS if lo <= px[t][6] < hi),
                          dur=round(x, 3), mv=round(_mv(pn, last, t, x), 2), ytm=round(px[t][1], 3),
                          rc_bp=round(px[t][5], 1) if px[t][5] is not None else None))
    watch = [dict(ticker=t, signal_bp=round(v, 1)) for t, v in sorted(sig.items(), key=lambda kv: -abs(kv[1]))
             if not state.get(t) and 2.5 <= abs(v) < sb.PAR["rv_entry"]][:6]

    def diff(new, old):
        out = []
        for t in sorted(set(new) | set(old)):
            dx = new.get(t, 0.0) - old.get(t, 0.0)
            if abs(dx) > 1e-4 and t in px:
                out.append(dict(ticker=t, dur=round(dx, 3), mv=round(_mv(pn, last, t, dx), 2)))
        return out

    s6_next = s6_size_at(pn, nxt)
    s6_tgt = {}
    if s6_next < 0:
        s6_tgt = {t: s6_next * s for t, s in b10.items()}
    elif s6_next > 0:
        x10, x2 = s6_next * a2 / (a2 - a10), -s6_next * a10 / (a2 - a10)
        s6_tgt = {t: x10 * s for t, s in b10.items()}
        for t, s in b2.items():
            s6_tgt[t] = s6_tgt.get(t, 0.0) + x2 * s
    trades = dict(rv=diff(pend.get("rv", {}), pos.get("rv", {})), pol_dur=diff(pend.get("pol_dur", {}), pos.get("pol_dur", {})),
                  auc10=diff(s6_tgt, pos.get("auc10", {})))
    # ---- S5b
    gap, z1 = sb.policy_gap(pn, last)
    s5 = r.get("live", {}).get("pol_dur", {})
    # ---- book from the last close (net of all sleeves, after the long-only floor)
    net = {}
    for s, p in pos.items():
        for t, v in p.items():
            net[t] = net.get(t, 0.0) + v
    book = [dict(ticker=t, dur=round(v, 3), mv=round(_mv(pn, last, t, v), 2), tbsp_w=round(pn.tb[last].get(t, 0.0) * 100, 2))
            for t, v in sorted(net.items(), key=lambda kv: -abs(kv[1])) if abs(v) > 1e-4 and t in px]
    # ---- live record and history
    alpha = lambda x: sum(x["sleeves"].values()) - x["net_cost"]
    live_rows = [x for x in rows if x["d"] >= LIVE_START]
    yr = [x for x in rows if x["d"][:4] == last[:4]]
    mtd = [x for x in rows if x["d"][:7] == last[:7]]
    rec = dict(since=LIVE_START, net_bp=round(sum(alpha(x) for x in live_rows), 1), sessions=len(live_rows),
               by_sleeve={s: round(sum(x["sleeves"].get(s, 0.0) for x in live_rows), 1) for s in sb.ADOPTED_SLEEVES},
               cost_bp=round(sum(x["net_cost"] for x in live_rows), 1),
               mtd_bp=round(sum(alpha(x) for x in mtd), 1), ytd_bp=round(sum(alpha(x) for x in yr), 1),
               last_session_bp=round(alpha(r), 2),
               cum=[(x["d"], round(c, 1)) for x, c in zip(rows, _cumsum([alpha(x) for x in rows])) if x["d"] >= "2025-01-01"])
    # ---- market context
    i = pn.i[last]
    ago = lambda n: pn.D[max(0, i - n)]
    mk = {}
    for name in ("2Y", "5Y", "10Y"):
        y0 = _basket_yield(pn, last, name)
        mk[name] = dict(ytm=round(y0, 3), chg_1d_bp=round((y0 - _basket_yield(pn, ago(1), name)) * 100, 1),
                        chg_1w_bp=round((y0 - _basket_yield(pn, ago(5), name)) * 100, 1),
                        chg_1m_bp=round((y0 - _basket_yield(pn, ago(21), name)) * 100, 1))
    tb_mtd = _compound([pn.P["tbsp_tr"].get(d, 0.0) for d in pn.D if d[:7] == last[:7]])
    tb_ytd = _compound([pn.P["tbsp_tr"].get(d, 0.0) for d in pn.D if d[:4] == last[:4]])
    past_auc = [e for e in _j(INPUTS)["auction_events"] if e["date"] <= last][-3:]
    return dict(
        asof=last, next_close=nxt, generated=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        settings=dict(portfolio="B" if size == 0.5 else f"S6 {size}", s6_size=size, s6_funding="hybrid", bidask=tick * 0.02,
                      ticks_per_side=tick, s1_entry_bp=sb.PAR["rv_entry"], s1_size=sb.PAR["rv_size"]),
        active_dur=round(r["active_dur"], 3), active_dur_next=round(r["active_dur"] + sum(x["dur"] for v in trades.values() for x in v), 3),
        book=book, trades=trades, s6=dict(now=round(s6_size_at(pn, last), 3), next=round(s6_next, 3), schedule=sched,
                                          upcoming_auctions=upcoming, last_cycle=last_cycle, kinds={a: kinds.get(a) for a in upcoming},
                                          holidays=hol, b10={t: round(s, 3) for t, s in b10.items()},
                                          b2={t: round(s, 3) for t, s in b2.items()}),
        s1=dict(flags=flags, watch=watch, n_flags=len(flags)),
        s5b=dict(on=bool(s5.get("on")), locked=bool(s5.get("locked")), gap_bp=round(gap, 1), z1_bp=round(z1, 1),
                 nbp=sb.nbp_ref(last), hiked_3m=sb._hiked(last), entry_gap=sb.PAR["t2_gap"], entry_z1=sb.PAR["t2_z1"],
                 exit_gap=100.0, pnl_bp=round(s5.get("pnl", 0.0), 1)),
        record=rec, market=dict(baskets=mk, tbsp_mtd_pct=round(tb_mtd * 100, 2), tbsp_ytd_pct=round(tb_ytd * 100, 2),
                                nbp=sb.nbp_ref(last), mpc_next=ev.get("mpc_next"), mpc_next_note=ev.get("mpc_next_note"),
                                last_auctions=[dict(date=e["date"], kind=e.get("kind"), lines=e.get("lines", []),
                                                    sold_mln=e.get("sold_mln")) for e in past_auc]),
        events_src=[a.get("src") for a in ev.get("auctions", []) if a["date"] > last],
    )


def _cumsum(xs):
    c, out = 0.0, []
    for x in xs:
        c += x
        out.append(c)
    return out


def _compound(rs):
    v = 1.0
    for x in rs:
        v *= 1 + x
    return v - 1



BLOTTER = LIVE / "blotter.json"
SLEEVE = {"auc10": "S6 auction cycle", "rv": "S1 rich/cheap", "pol_dur": "S5b policy duration", "lo_fix": "long-only repair"}


def _fmt_d(d):
    x = dt.date.fromisoformat(d)
    return f"{x.day} {x:%b %Y}"


def _reason(pn, s, d, dprev, kinds):
    """one line on why sleeve s traded at close d."""
    if s == "auc10":
        a, b = s6_size_at(pn, dprev), s6_size_at(pn, d)
        near = [x for x in pn.auc_days if -sb.PAR["auc10_pre"] <= pn.i[d] - pn.i[x] <= sb.PAR["auc10_post"]]
        lab = ", ".join(f"{_fmt_d(x)} {kinds.get(x) or 'auction'}" for x in near) or "no auction in the window"
        if abs(a - b) < 1e-9:
            return f"S6 {b:+.2f} dur-yr held; basket re-weighted ({lab})"
        if b < 0:
            return f"S6 {a:+.2f} -> {b:+.2f} dur-yr: underweight the 10Y into the {lab}"
        if b > 0:
            return f"S6 {a:+.2f} -> {b:+.2f} dur-yr: overweight the 10Y (2Y-funded) after the {lab}"
        return f"S6 {a:+.2f} -> 0 dur-yr: cycle closed ({lab})"
    if s == "rv":
        return "S1 rich/cheap: bonds more than 4bp off the fitted curve enter (buy cheap, sell rich within the bucket); they exit when back inside"
    if s == "pol_dur":
        return "S5b policy duration: switched by the gap between the 1y1y swap and the NBP rate"
    return "long-only repair: keeps every bond at or above 10% of its TBSP weight"


def book(pn, rows, ev, tick):
    """append the trades of every close after the last booked one; returns the blotter."""
    kinds = {e["date"]: e.get("kind") for e in _j(INPUTS)["auction_events"]}
    kinds.update({a["date"]: a.get("kind") for a in ev.get("auctions", [])})
    D = [r["d"] for r in rows]
    by = {r["d"]: r for r in rows}
    clean = lambda P: {s: {t: v for t, v in P.get(s, {}).items() if abs(v) > 1e-6} for s in SLEEVE}
    if BLOTTER.exists():
        B = _j(BLOTTER)
    else:  # opening book: the engine's positions at the last close before the live start
        d0 = D[[i for i, d in enumerate(D) if d >= LIVE_START][0] - 1]
        B = dict(_note=("Append-only trade blotter of the live strategy (src/strategy_live.py). trades: one row per bond and sleeve "
                        "at a close, side BUY/SELL of active duration (dur_yr), mv_pct = market value in % of NAV, nominal_pln_m = "
                        "face value per PLN 100m of NAV, clean/ytm = BondSpot fixing of that close, cost_ticks = model spread per "
                        "side (0.01 of price each). daily: P&L of the booked book per sleeve (bp of NAV, carry and repo included) "
                        "and the trading cost charged at that close (switch packages pay one spread)."),
                 start=LIVE_START, opened=d0, last=d0, positions=clean(by[d0]["pos"]), trades=[], daily=[])
        for s, P in B["positions"].items():
            for t, x in sorted(P.items()):
                v = pn.px[d0][t]
                B["trades"].append(dict(d=d0, sleeve=s, ticker=t, side="BUY" if x > 0 else "SELL", dur_yr=round(x, 4),
                                        mv_pct=round(x / v[2] * 100, 3), nominal_pln_m=round(x / v[2] * 1e2 / v[3] * 100, 3),
                                        clean=round(v[0], 3), ytm=round(v[1], 3), cost_ticks=0.0,
                                        reason=f"opening position (book at the {_fmt_d(d0)} close, before the live start)"))
    pos = B["positions"]
    for d in [x for x in D if x > B["last"]]:
        k = pn.i[d]
        dprev = pn.D[k - 1]
        dtau = (dt.date.fromisoformat(d) - dt.date.fromisoformat(dprev)).days / 365.0
        pnl = {}
        for s, P in pos.items():
            v = 0.0
            for t, x in P.items():
                if t not in pn.px[dprev]:
                    continue
                tr = pn.px[d][t][4] if t in pn.px[d] and pn.px[d][t][4] is not None else 0.0
                v += x / pn.px[dprev][t][2] * (tr - pn.repo[dprev] / 100 * dtau)
            pnl[s] = round(v * 1e4, 3)
        tgt, cost = clean(by[d]["pos"]), {}
        for s in SLEEVE:
            old, new = pos.get(s, {}), tgt[s]
            cost[s] = round(sb.trade_cost(pn, d, new, old), 3)
            for t in sorted(set(old) | set(new)):
                dx = new.get(t, 0.0) - old.get(t, 0.0)
                if abs(dx) < 1e-4 or t not in pn.px[d]:
                    continue
                v = pn.px[d][t]
                B["trades"].append(dict(d=d, sleeve=s, ticker=t, side="BUY" if dx > 0 else "SELL", dur_yr=round(dx, 4),
                                        mv_pct=round(dx / v[2] * 100, 3), nominal_pln_m=round(dx / v[2] * 1e2 / v[3] * 100, 3),
                                        clean=round(v[0], 3), ytm=round(v[1], 3), cost_ticks=tick,
                                        reason=_reason(pn, s, d, dprev, kinds)))
        pos = tgt
        B["daily"].append(dict(d=d, pnl=pnl, cost=cost, net_bp=round(sum(pnl.values()) - sum(cost.values()), 3)))
        B["last"] = d
    B["positions"] = pos
    BLOTTER.write_text(json.dumps(B, indent=1))
    return B


def blotter_brief(B, pn, last, min_mv=0.05):
    """what the card shows: the net execution of each recent close (all sleeves summed per bond, as one would deal it;
    re-weights below min_mv % of NAV per bond are booked but not listed), the open book by sleeve, P&L since the start."""
    T = [x for x in B["trades"] if x["d"] > B["opened"]]
    closes = {}
    for x in T:
        c = closes.setdefault(x["d"], {"legs": {}, "why": {}})
        g = c["legs"].setdefault(x["ticker"], dict(ticker=x["ticker"], dur_yr=0.0, mv_pct=0.0, nominal_pln_m=0.0, clean=x["clean"], ytm=x["ytm"], by={}))
        g["dur_yr"] += x["dur_yr"]; g["mv_pct"] += x["mv_pct"]; g["nominal_pln_m"] += x["nominal_pln_m"]
        g["by"][x["sleeve"]] = round(g["by"].get(x["sleeve"], 0.0) + x["mv_pct"], 3)
        if abs(x["mv_pct"]) >= min_mv:
            c["why"].setdefault(x["sleeve"], x["reason"])
    recent = []
    for d in sorted(closes, reverse=True):
        legs = [dict(g, side="BUY" if g["mv_pct"] > 0 else "SELL", dur_yr=round(g["dur_yr"], 4), mv_pct=round(g["mv_pct"], 2),
                     nominal_pln_m=round(g["nominal_pln_m"], 2)) for g in closes[d]["legs"].values() if abs(g["mv_pct"]) >= min_mv]
        if not legs:
            continue
        legs.sort(key=lambda g: -abs(g["mv_pct"]))
        recent.append(dict(d=d, legs=legs, why=[dict(sleeve=s, name=SLEEVE[s], reason=r) for s, r in closes[d]["why"].items()],
                           buy_pct=round(sum(g["mv_pct"] for g in legs if g["mv_pct"] > 0), 2),
                           sell_pct=round(-sum(g["mv_pct"] for g in legs if g["mv_pct"] < 0), 2)))
    open_ = {}
    for s, P in B["positions"].items():
        if P:
            open_[s] = dict(name=SLEEVE[s], dur_yr=round(sum(P.values()), 3), lines=len(P),
                            gross_mv_pct=round(sum(abs(x) / pn.px[last][t][2] for t, x in P.items() if t in pn.px[last]) * 100, 2))
    pnl = {s: round(sum(r["pnl"].get(s, 0.0) - r["cost"].get(s, 0.0) for r in B["daily"]), 1) for s in SLEEVE}
    return dict(start=B["start"], opened=B["opened"], last=B["last"], n_trades=len(T), min_mv=min_mv, recent=recent[:8], open=open_,
                pnl_bp={k: v for k, v in pnl.items() if abs(v) >= 0.05}, net_bp=round(sum(r["net_bp"] for r in B["daily"]), 1),
                cost_bp=round(sum(sum(r["cost"].values()) for r in B["daily"]), 1))


def main():
    args = sys.argv[1:]
    size = float(args[args.index("--size") + 1]) if "--size" in args else 0.5
    tick = float(args[args.index("--tick") + 1]) if "--tick" in args else 3.0
    ev = _j(LIVE / "events.json")
    if "--no-fetch" not in args:
        print("new fixings:", fetch_new_fixings(dt.date.today()))
    I = update_inputs(ev)
    print("panel: added sessions", extend_panel(I))
    out = live(size, tick, ev)
    LIVE.mkdir(parents=True, exist_ok=True)
    (LIVE / "today.json").write_text(json.dumps(out, indent=1, default=float))
    print(f"as of {out['asof']}; next close {out['next_close']}; active duration {out['active_dur']:+.2f} -> {out['active_dur_next']:+.2f}")
    print("S6 now/next", out["s6"]["now"], out["s6"]["next"], "schedule", [(s["close"], s["to_dur"]) for s in out["s6"]["schedule"]])
    print("S1 flags", [(f["ticker"], f["side"], f["signal_bp"]) for f in out["s1"]["flags"]])
    print("S5b", out["s5b"])
    print("live record", {k: v for k, v in out["record"].items() if k != "cum"})
    bl = out["blotter"]
    print(f"blotter: {bl['n_trades']} trades since {bl['start']}, booked to {bl['last']}, net {bl['net_bp']:+.1f}bp (cost {bl['cost_bp']:.1f}bp)",
          "| last executions:", [(r["d"], len(r["legs"]), r["buy_pct"], r["sell_pct"]) for r in bl["recent"][:4]])


if __name__ == "__main__":
    main()
