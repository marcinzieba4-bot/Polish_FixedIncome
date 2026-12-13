"""In-sample study, Jan 2021 - Dec 2026: what in the POLGB market paid enough to cover trading costs?

Families (all positions in duration-years of NAV; P&L in bp of NAV, self-financed at repo, from BondSpot fixings):
  A  auctions      A1 outright yields and short-term duration plays around MoF auctions; A2 the auctioned lines vs
                   their neighbours (concession and recovery); A3 the auction's average price vs the BondSpot fixing, in
                   ticks; A4 demand (bid-to-cover) and size vs the move after; A5 long-end vs short-end supply days
  B  roll-down     1-month carry + roll per duration-year: curve-segment tilts
  C  curve         momentum vs reversion in 2s5s, 5s10s, 2s10s and the 2s5s10s fly
  D  front basis   1-3Y POLGB basket vs matched IRS (asset-swap spread): reversion and carry
  E  ASW carry     5Y and 10Y asset-swap packages: carry harvest, carry sign, reversion, cross-segment box
  F  reshuffle     cheap-vs-rich switches inside maturity buckets: periodic rank rebalancing vs threshold state machine,
                   plus the reversion profile (how many ticks a cheap bond pays back, by horizon)

Transaction costs are in TICKS: 1 tick = 0.01 of price per 100 nominal = 1bp of the nominal traded. A trade of
|dx| duration-years in a bond with modified duration D and dirty price P moves |dx|/D x 100/P of NAV in nominal, so
cost (bp of NAV) = sum |dx|/D x 100/P x c, with c ticks paid per side versus the fixing (mid). For IRS legs the same
c is applied to the swap notional |dx|/D_swap (a price-equivalent tick: 0.5bp of yield on a 5Y swap is ~2.3 ticks).
Every table reports the break-even cost (ticks per side at which the idea nets zero) and the net at 1, 2 and 3 ticks.

Timing: signals that use data of close t trade at the close of t+1; calendar trades (auctions, month-end) are known in
advance from the MoF issuance plan and trade on schedule. Swap data (LSEG/bank sheets) and BondSpot fixings are not
synchronous, so every IRS-based signal trades one session late and its P&L is measured on later closes only.

This is an IN-SAMPLE study: grids are searched on the whole 2021-2026 history. Every table therefore also shows the two
halves (2021-23 vs 2024-26) and the count of positive years; an idea is only worth carrying forward if both halves agree.

Usage: python src/strategy_insample.py  ->  data/strategy/history/insample.json (+ markdown tables on stdout)
"""
from __future__ import annotations

import datetime as dt
import json
import math
import pathlib
import statistics as st

ROOT = pathlib.Path(__file__).resolve().parents[1]
HIST = ROOT / "data/strategy/history"
S0, S1 = "2020-12-30", "2026-12-11"
YEARS = [str(y) for y in range(2021, 2027)]
HALVES = {"2021-23": ("2021-01-01", "2023-12-31"), "2024-26": ("2024-01-01", "2026-12-31")}
TICKS = (1, 2, 3)
STUB = 0.46  # years of 6M WIBOR already fixed on a swap rolled monthly (5/12 + 1/24)

P = json.loads((HIST / "panel.json").read_text())
I = json.loads((HIST / "inputs.json").read_text())
D = P["dates"]
IX = {d: k for k, d in enumerate(D)}
PX, TB, CV = P["px"], P["tbsp"], P["curve"]  # px row = [clean, ytm, mod dur, dirty, 1d TR, rc bp, ttm]
NBP = sorted((d, float(r)) for d, r in P["nbp"])
BKT3 = [(1.5, 3.5), (3.5, 6.5), (6.5, 11.0)]
BASK = {"2Y": (1.5, 3.0), "5Y": (4.0, 6.0), "10Y": (8.0, 11.0), "FRONT": (1.0, 3.0)}


def nbp(d):
    r = NBP[0][1]
    for dd, v in NBP:
        if d >= dd:
            r = v
    return r


def zc(c, T):
    b0, b1, b2, b3, l1, l2 = c
    x1, x2 = T / l1, T / l2
    f1 = (1 - math.exp(-x1)) / x1
    return (b0 + b1 * f1 + b2 * (f1 - math.exp(-x1)) + b3 * ((1 - math.exp(-x2)) / x2 - math.exp(-x2))) * 100


def ttm_of(t, d):
    if t in PX.get(d, {}):
        return PX[d][t][6]
    s = I["statics"].get(t)
    mat = s["maturity"] if s else f"20{t[4:6]}-{t[2:4]}-25"
    return (dt.date.fromisoformat(mat) - dt.date.fromisoformat(d)).days / 365.25


# ------------------------------------------------------------------ rates: repo, IRS, WIBOR 6M (forward-filled <= 5 sessions)
def _ffill(get, lim=5):
    out, last, age = {}, None, 99
    for d in D:
        v = get(d)
        if v is not None:
            last, age = v, 0
        else:
            age += 1
        out[d] = last if age <= lim else None
    return out


RT = I["rates"]
REPO = {d: (v if v is not None else max(nbp(d) - 0.25, 0.0))
        for d, v in _ffill(lambda d: RT.get(d, {}).get("repo")).items()}
IRS = _ffill(lambda d: {float(k): v for k, v in RT[d]["irs"].items()} if "irs" in RT.get(d, {}) else None)
W6 = _ffill(lambda d: RT.get(d, {}).get("w6m"))
FRESH = {d for d in D if "irs" in RT.get(d, {})}


def irs(d, T):
    c = IRS.get(d)
    if not c:
        return None
    ks = sorted(c)
    if T <= ks[0]:
        return c[ks[0]]
    if T >= ks[-1]:
        return c[ks[-1]]
    for a, b in zip(ks, ks[1:]):
        if a <= T <= b:
            return c[a] + (c[b] - c[a]) * (T - a) / (b - a)


def annuity(T, s):
    s = max(s / 100, 1e-4)
    return (1 - (1 + s) ** -T) / s


# ------------------------------------------------------------------ instruments
def basket(d, lo, hi, pool="tbsp", excl=()):
    """DV01 shares of the bonds with lo <= ttm < hi: TBSP members (benchmark DV01) or every fixed line on fixing (equal DV01)."""
    if pool == "tbsp":
        w = {t: TB[d][t] * PX[d][t][2] for t in TB.get(d, {}) if t in PX[d] and lo <= PX[d][t][6] < hi and t not in excl}
    else:
        w = {t: 1.0 for t, v in PX[d].items() if lo <= v[6] < hi and t not in excl and v[5] is not None}
    if not w:
        if pool != "tbsp":
            return {}
        T = (lo + hi) / 2
        t = min(PX[d], key=lambda k: abs(PX[d][k][6] - T))
        return {t: 1.0}
    s = sum(w.values())
    return {t: v / s for t, v in w.items()}


def idx_basket(d):
    w = {t: TB[d][t] * PX[d][t][2] for t in TB.get(d, {}) if t in PX[d]}
    s = sum(w.values())
    return {t: v / s for t, v in w.items()}


def add(x, b, size):
    for t, s in b.items():
        x[t] = x.get(t, 0.0) + size * s
    return x


def legs(d, lng, sht, size=1.0):
    x = add({}, basket(d, *BASK[lng]), size)
    return add(x, basket(d, *BASK[sht]), -size)


def byield(d, b):
    return sum(s * PX[d][t][1] for t, s in b.items())


def bttm(d, b):
    return sum(s * PX[d][t][6] for t, s in b.items())


def asw(d, b):
    """DV01-weighted matched-maturity spread of the bonds over IRS, bp (+ = bonds cheap vs swaps)."""
    if IRS.get(d) is None:
        return None
    return sum(s * (PX[d][t][1] - irs(d, PX[d][t][6])) for t, s in b.items()) * 100


# ------------------------------------------------------------------ engine
FLAT_BIDASK = ("0.04", "0.06", "0.08", "0.10")  # full bid/ask in price; half is paid per side


def simulate(posfn, s0=S0, s1=S1):
    """posfn(k) -> {ticker | 'SW:T': duration-years} held from close D[k] to close D[k+1]. 'SW:T' = receive-fixed IRS of
    constant tenor T (x > 0 = long duration like a bond). Returns [(date, pnl bp NAV, notional traded as share of NAV)]."""
    ks = [k for k, d in enumerate(D) if s0 <= d <= s1]
    prev, out = {}, []
    for k in ks:
        d = D[k]
        pnl = 0.0
        if prev and k:
            dp = D[k - 1]
            dtau = (dt.date.fromisoformat(d) - dt.date.fromisoformat(dp)).days / 365.0
            for t, x in prev.items():
                if t.startswith("SW:"):
                    T = float(t[3:])
                    s_old, s_new, w = irs(dp, T), irs(d, T - dtau), W6.get(dp)
                    if s_old is None or s_new is None or w is None:
                        continue
                    A = annuity(T, s_old)
                    w_new = W6.get(d, w)
                    # receiver: -A dS on the par rate (with roll-down) + fixed-minus-float accrual; the float leg is fixed
                    # for its 6M period, so a WIBOR move does not reach it: + 0.5y x dWIBOR6M vs a fresh par swap
                    pnl += x * (-(s_new - s_old) / 100) + x / A * ((s_old - w) / 100 * dtau + STUB * (w_new - w) / 100)
                elif t in PX[dp]:
                    tr = PX[d][t][4] if t in PX[d] and PX[d][t][4] is not None else 0.0
                    pnl += x / PX[dp][t][2] * (tr - REPO[dp] / 100 * dtau)
        new = {t: v for t, v in posfn(k).items() if abs(v) > 1e-9}
        turn = c_mod = c_scr = c_usr = bond_nom = c_irs = 0.0
        for t in set(new) | set(prev):
            dx = abs(new.get(t, 0.0) - prev.get(t, 0.0))
            if not dx:
                continue
            if t.startswith("SW:"):
                T = float(t[3:])
                s = irs(d, T) or irs(D[k - 1], T) or 5.0
                turn += dx / annuity(T, s)
                c_mod += dx * IRS_HS[0]  # |dx|/A notional x hs_bp x A ticks
                c_scr += dx * IRS_HS[1]
                c_usr += dx * IRS_HS[0]
                c_irs += dx * IRS_HS[0]
            else:
                if t not in PX[d]:  # matured / left the fixing: redeemed, no trade
                    continue
                v = PX[d][t]
                nom = dx / v[2] * 100 / v[3]
                turn += nom
                c_mod += nom * model_ticks(v[6], v[2])
                c_scr += nom * screen_ticks(d, v[6])
                c_usr += nom * USER_HALF_BP * v[2]
                bond_nom += nom
        out.append((d, pnl * 1e4, turn, c_mod, c_scr, c_usr, bond_nom, c_irs))
        prev = new
    return out


HS_BP = [(3.5, 1.5), (6.5, 1.0), (99.0, 0.75)]  # model half bid/offer in bp of yield (the strategy backtest's base case)
IRS_HS = (0.5, 1.0)  # IRS half bid/offer, bp of yield: model / screen-like
USER_HALF_BP = 0.45  # the user's execution: ~0.04 price bid/ask on 5Y paper = ~0.9bp of yield -> ~2 ticks per side at 5Y
QT = I.get("quotes_ticks") or {}


def model_ticks(ttm, md):
    """Model half-spread in ticks = half-spread in yield x modified duration (2Y ~2.9, 5Y ~4.5, 10Y ~6 ticks)."""
    return next(h for lim, h in HS_BP if ttm < lim) * md


def screen_ticks(d, ttm):
    """Half the median quoted BondSpot bid/ask that year, ticks (17-27 ticks full spread in 2024-26)."""
    q = QT.get(d[:4]) or QT.get("2026") or [20, 20, 25]
    return q[0 if ttm < 3.5 else 1 if ttm < 6.5 else 2] / 2


def _maxdd(v):
    c = peak = mdd = 0.0
    for x in v:
        c += x
        peak = max(peak, c)
        mdd = min(mdd, c - peak)
    return mdd


def summary(days, extra=None):
    """Per year / half / full: gross bp, notional traded (x NAV), break-even ticks, net at 1-3 ticks, IR (gross, at 2 ticks)."""
    def agg(lo, hi):
        sel = [r for r in days if lo <= r[0] <= hi]
        if len(sel) < 20:
            return None
        g = sum(r[1] for r in sel)
        tn = sum(r[2] for r in sel)
        n = len(sel)
        yrs = n / 250
        dg = [r[1] for r in sel]
        dn = [r[1] - 2 * r[2] for r in sel]
        sd_g, sd_n = st.pstdev(dg), st.pstdev(dn)
        cm, cs, cu = sum(r[3] for r in sel), sum(r[4] for r in sel), sum(r[5] for r in sel)
        dm = [r[1] - r[3] for r in sel]
        du = [r[1] - r[5] for r in sel]
        sd_m, sd_u = st.pstdev(dm), st.pstdev(du)
        o = dict(gross=round(g, 1), turn=round(tn, 2), be=round(g / tn, 1) if tn > 1e-9 else None,
                 ir=round(st.mean(dg) / sd_g * math.sqrt(250), 2) if sd_g > 0 else None,
                 ir2=round(st.mean(dn) / sd_n * math.sqrt(250), 2) if sd_n > 0 else None,
                 irm=round(st.mean(dm) / sd_m * math.sqrt(250), 2) if sd_m > 0 else None,
                 per_yr=round(g / yrs, 1), turn_yr=round(tn / yrs, 2),
                 net_model=round(g - cm, 1), net_model_yr=round((g - cm) / yrs, 1), net_screen=round(g - cs, 1),
                 avg_model_ticks=round(cm / tn, 1) if tn > 1e-9 else None,
                 net_user=round(g - cu, 1), net_user_yr=round((g - cu) / yrs, 1),
                 iru=round(st.mean(du) / sd_u * math.sqrt(250), 2) if sd_u > 0 else None,
                 te=round(sd_g * math.sqrt(250), 1), avg_user_ticks=round(cu / tn, 1) if tn > 1e-9 else None,
                 maxdd_user=round(_maxdd(du), 1))
        for c in TICKS:
            o[f"net{c}"] = round(g - c * tn, 1)
        # flat bid/ask in price on every bond (half paid per side), IRS legs at 0.5bp: the 0.04-0.10 grid of the report
        bn, ci = sum(r[6] for r in sel), sum(r[7] for r in sel)
        o["flat"] = {}
        for ba in FLAT_BIDASK:
            tk = float(ba) * 50
            dd = [r[1] - r[6] * tk - r[7] for r in sel]
            sd = st.pstdev(dd)
            o["flat"][ba] = dict(net=round(g - bn * tk - ci, 1), net_yr=round((g - bn * tk - ci) / yrs, 1),
                                 ir=round(st.mean(dd) / sd * math.sqrt(250), 2) if sd > 0 else None, maxdd=round(_maxdd(dd), 1))
        return o
    out = {"years": {y: agg(f"{y}-01-01", f"{y}-12-31") for y in YEARS}}
    out["halves"] = {h: agg(*r) for h, r in HALVES.items()}
    out["full"] = agg("2021-01-01", "2026-12-31")
    ys = [v for v in out["years"].values() if v]
    out["pos_years"] = f"{sum(1 for v in ys if v['gross'] > 0)}/{len(ys)}"
    out["pos_years2"] = f"{sum(1 for v in ys if v['net2'] > 0)}/{len(ys)}"
    out["pos_years_model"] = f"{sum(1 for v in ys if v['net_model'] > 0)}/{len(ys)}"
    out["pos_years_user"] = f"{sum(1 for v in ys if v['net_user'] > 0)}/{len(ys)}"
    out["pos_years_flat"] = {ba: f"{sum(1 for v in ys if v['flat'][ba]['net'] > 0)}/{len(ys)}" for ba in FLAT_BIDASK}
    if extra:
        out.update(extra)
    return out


def tstat(v):
    if len(v) < 3:
        return None
    s = st.stdev(v)
    return round(st.mean(v) / (s / math.sqrt(len(v))), 2) if s > 0 else None


def mstat(v, nd=2):
    return dict(n=len(v), mean=round(st.mean(v), nd) if v else None, med=round(st.median(v), nd) if v else None,
                t=tstat(v), hit=round(sum(1 for x in v if x > 0) / len(v), 2) if v else None)


# ------------------------------------------------------------------ daily curve series
DK = [k for k, d in enumerate(D) if d >= "2020-10-01"]
Z = {d: {T: zc(CV[d], T) for T in (1, 2, 3, 5, 7, 10)} for d in D}
SPR = {
    "2s5s": lambda d: Z[d][5] - Z[d][2],
    "5s10s": lambda d: Z[d][10] - Z[d][5],
    "2s10s": lambda d: Z[d][10] - Z[d][2],
    "fly2s5s10s": lambda d: 2 * Z[d][5] - Z[d][2] - Z[d][10],
}
SPR_LEGS = {"2s5s": ("2Y", "5Y"), "5s10s": ("5Y", "10Y"), "2s10s": ("2Y", "10Y")}


def spread_pos(name, d, sign, size=1.0):
    """sign +1 = position that gains when the spread rises (steepener; for the fly: belly underweight vs wings)."""
    if name == "fly2s5s10s":
        x = add({}, basket(d, *BASK["5Y"]), -size * sign)
        add(x, basket(d, *BASK["2Y"]), 0.5 * size * sign)
        return add(x, basket(d, *BASK["10Y"]), 0.5 * size * sign)
    a, b = SPR_LEGS[name]
    return legs(d, a, b, size * sign)


# ------------------------------------------------------------------ A. auctions
def auction_events():
    ev = {}
    for e in I["auction_events"]:
        d = e["date"]
        if not ("2021-01-01" <= d <= S1) or d not in IX:
            continue
        m = ev.setdefault(d, dict(date=d, kinds=set(), lines=[], detail={}, sold=0.0, demand=0.0, has_sd=True, src=e["src"]))
        m["kinds"].add(e["kind"])
        for l in e["lines"]:
            if l not in m["lines"]:
                m["lines"].append(l)
        m["detail"].update(e.get("line_detail") or {})
        if e.get("sold_mln") and e.get("demand_mln"):
            m["sold"] += e["sold_mln"]
            m["demand"] += e["demand_mln"]
        else:
            m["has_sd"] = False
    out = sorted(ev.values(), key=lambda m: m["date"])
    for m in out:
        m["kinds"] = sorted(m["kinds"])
        m["k"] = IX[m["date"]]
        tt = {l: ttm_of(l, m["date"]) for l in m["lines"]}
        sold = {l: (m["detail"].get(l) or {}).get("sold") for l in m["lines"]}
        if all(sold.values()):
            tot = sum(sold.values())
            m["long_share"] = sum(v for l, v in sold.items() if tt[l] >= 7) / tot if tot else None
            m["dur_supply"] = sum(sold[l] * (PX[m["date"]][l][2] if l in PX[m["date"]] else min(tt[l], 9)) for l in sold)
        else:
            m["long_share"] = sum(1 for l in tt if tt[l] >= 7) / len(tt) if tt else None
            m["dur_supply"] = None
        m["cover"] = m["demand"] / m["sold"] if m["has_sd"] and m["sold"] else None
        m["ttm"] = tt
    return out


EV = auction_events()


def a1_event_study():
    """Average daily yield change (bp) around auction day T (k = 0 is the close of T), raw and net of the same-year drift."""
    keys = {"2Y": lambda d: Z[d][2], "5Y": lambda d: Z[d][5], "10Y": lambda d: Z[d][10],
            "2s10s": SPR["2s10s"], "5s10s": SPR["5s10s"]}
    drift = {}
    for y in YEARS:
        ks = [k for k in range(1, len(D)) if D[k][:4] == y]
        drift[y] = {n: st.mean(f(D[k]) - f(D[k - 1]) for k in ks) * 100 for n, f in keys.items()}
    prof = {n: {} for n in keys}
    for n, f in keys.items():
        for j in range(-5, 6):
            raw, ab = [], []
            for e in EV:
                k = e["k"] + j
                if 0 < k < len(D) and D[k] <= S1:
                    v = (f(D[k]) - f(D[k - 1])) * 100
                    raw.append(v)
                    ab.append(v - drift[e["date"][:4]][n])
            prof[n][j] = dict(raw=mstat(raw), abn=mstat(ab))
    win = {}
    for n, f in keys.items():
        win[n] = {}
        for lab, (a, b) in {"into T-3..T": (-3, 0), "into T-1..T": (-1, 0), "after T..T+3": (0, 3),
                            "after T..T+5": (0, 5), "T-5..T+5": (-5, 5)}.items():
            rows = {}
            for y in YEARS + ["all"]:
                v = [(f(D[e["k"] + b]) - f(D[e["k"] + a])) * 100 - drift[e["date"][:4]][n] * (b - a)
                     for e in EV if (y == "all" or e["date"][:4] == y) and e["k"] + b < len(D) and D[e["k"] + b] <= S1]
                rows[y] = mstat(v)
            win[n][lab] = rows
    return dict(profile=prof, windows=win, n_events=len(EV), drift_bp_day=drift)


def ret_series(instr):
    """Daily excess return per duration-year of an instrument (DV01 shares fixed at the previous close)."""
    r = {}
    for k in range(1, len(D)):
        dp, d = D[k - 1], D[k]
        b = idx_basket(dp) if instr == "IDX" else basket(dp, *BASK[instr])
        dtau = (dt.date.fromisoformat(d) - dt.date.fromisoformat(dp)).days / 365.0
        r[d] = sum(s / PX[dp][t][2] * ((PX[d][t][4] if t in PX[d] and PX[d][t][4] is not None else 0.0)
                                        - REPO[dp] / 100 * dtau) for t, s in b.items()) * 1e4
    return r


def a1_duration_plays():
    """Short-term outright duration around auctions, 1 duration-year: short from close T-a to close T, long from close T to
    close T+b. Event-level stats + a calendar simulation (overlapping auctions add up) with tick costs."""
    out = {}
    for instr in ("IDX", "5Y", "10Y"):
        R = ret_series(instr)
        ev_stats = {}
        for a in (0, 1, 2, 3, 5):
            for b in (0, 1, 2, 3, 5):
                if a == 0 and b == 0:
                    continue
                v = []
                for e in EV:
                    k = e["k"]
                    if k + b >= len(D) or D[k + b] > S1 or k - a < 1:
                        continue
                    v.append(-sum(R[D[j]] for j in range(k - a + 1, k + 1)) + sum(R[D[j]] for j in range(k + 1, k + b + 1)))
                ev_stats[f"a{a}b{b}"] = mstat(v)
        out[instr] = dict(events=ev_stats)
    # calendar simulations of the most natural schedules, instrument = TBSP-weighted index basket and the 10Y basket
    sims = {}
    for instr in ("IDX", "5Y", "10Y"):
        for a, b in ((3, 0), (2, 0), (1, 0), (0, 1), (0, 3), (3, 3), (2, 2), (1, 1)):
            ek = {e["k"] for e in EV}

            def pos(k, a=a, b=b, instr=instr):
                d = D[k]
                sz = 0.0
                for e in ek:
                    j = k - e  # position held from the close of D[k]
                    if -a <= j <= -1:
                        sz -= 1.0
                    elif 0 <= j <= b - 1:
                        sz += 1.0
                if not sz:
                    return {}
                bb = idx_basket(d) if instr == "IDX" else basket(d, *BASK[instr])
                return add({}, bb, sz)
            sims[f"{instr} short T-{a}..T, long T..T+{b}"] = summary(simulate(pos))
    out["sims"] = sims
    return out


def rel_rc(d, t, excl):
    """rc of t minus the median rc of the other fixed lines within +-3y of its maturity (bp, + = cheap vs neighbours)."""
    if t not in PX[d] or PX[d][t][5] is None:
        return None
    T = PX[d][t][6]
    nb = [v[5] for u, v in PX[d].items() if u not in excl and v[5] is not None and abs(v[6] - T) <= 3.0 and v[6] >= 0.8]
    if len(nb) < 2:
        return None
    return PX[d][t][5] - st.median(nb)


def a2_line_concession():
    prof = {}
    for j in range(-5, 6):
        v = []
        for e in EV:
            k = e["k"] + j
            if not (0 < k < len(D)) or D[k] > S1:
                continue
            ex = set(e["lines"])
            for l in e["lines"]:
                a, b = rel_rc(D[k], l, ex), rel_rc(D[k - 1], l, ex)
                if a is not None and b is not None and PX[D[k - 1]][l][6] >= 0.8:
                    v.append(a - b)
        prof[j] = mstat(v)
    win = {}
    for lab, (a, b) in {"T-5..T": (-5, 0), "T-3..T": (-3, 0), "T..T+3": (0, 3), "T..T+5": (0, 5), "T..T+10": (0, 10)}.items():
        rows = {}
        for y in YEARS + ["all"]:
            v, vt = [], []
            for e in EV:
                if y != "all" and e["date"][:4] != y:
                    continue
                ka, kb = e["k"] + a, e["k"] + b
                if kb >= len(D) or D[kb] > S1:
                    continue
                ex = set(e["lines"])
                for l in e["lines"]:
                    x0, x1 = rel_rc(D[ka], l, ex), rel_rc(D[kb], l, ex)
                    if x0 is None or x1 is None or PX[D[ka]][l][6] < 0.8:
                        continue
                    v.append(x1 - x0)
                    vt.append(-(x1 - x0) * PX[D[ka]][l][2])  # price ticks vs neighbours for a holder of the line
            rows[y] = dict(bp=mstat(v), ticks=mstat(vt, 1))
        win[lab] = rows
    sims = {}
    for a, b in ((3, 0), (5, 0), (0, 3), (0, 5), (0, 10), (3, 3), (3, 5)):
        def pos(k, a=a, b=b):
            d = D[k]
            x = {}
            for e in EV:
                j = k - e["k"]
                if -a <= j <= -1:
                    sgn = -1.0
                elif 0 <= j <= b - 1:
                    sgn = 1.0
                else:
                    continue
                ex = set(e["lines"])
                ls = [l for l in e["lines"] if l in PX[d] and PX[d][l][6] >= 0.8 and PX[d][l][5] is not None]
                for l in ls:
                    T = PX[d][l][6]
                    nb = {u: 1.0 for u, v in PX[d].items() if u not in ex and v[5] is not None and abs(v[6] - T) <= 3.0
                          and v[6] >= 0.8}
                    if not nb:
                        continue
                    sz = sgn / len(ls)
                    x[l] = x.get(l, 0.0) + sz
                    for u in nb:
                        x[u] = x.get(u, 0.0) - sz / len(nb)
            return x
        sims[f"line vs neighbours: short T-{a}..T, long T..T+{b}"] = summary(simulate(pos))
    return dict(profile=prof, windows=win, sims=sims)


def a3_auction_price():
    """MoF average auction price vs the BondSpot fixing (clean, same T+2 settlement), ticks; + = auction cheaper."""
    rec = []
    for e in EV:
        d, k = e["date"], e["k"]
        for l, det in e["detail"].items():
            p = det.get("price")
            if not p or l not in PX[d] or "switch" in e["kinds"] and det.get("sold") is None:
                continue
            fx = PX[d][l]
            r = dict(date=d, line=l, ttm=round(fx[6], 2), md=round(fx[2], 2), sold=det.get("sold"), price=p,
                     vs_close_T=round((fx[0] - p) * 100, 1),
                     yld_bp=round((det["avg_yld"] - fx[1]) * 100, 2) if det.get("avg_yld") is not None else None)
            if D[k - 1] in PX and l in PX[D[k - 1]]:
                r["vs_close_Tm1"] = round((PX[D[k - 1]][l][0] - p) * 100, 1)
            for h in (1, 3, 5):
                if k + h < len(D) and D[k + h] <= S1 and l in PX[D[k + h]]:
                    q = PX[D[k + h]][l]
                    r[f"T+{h}"] = round((q[0] - fx[0]) * 100, 1)  # outright price ticks after the close of T
                    if q[5] is not None and fx[5] is not None:
                        r[f"T+{h}_hedged"] = round(-(q[5] - fx[5]) * fx[2], 1)  # vs the fitted curve
            rec.append(r)
    ok = [r for r in rec if abs(r["vs_close_T"]) < 300]  # drop obviously mis-keyed prices
    bad = len(rec) - len(ok)
    tab = {}
    for grp in YEARS + ["all", "<3.5y", "3.5-6.5y", ">=6.5y"]:
        if grp in YEARS or grp == "all":
            sel = [r for r in ok if grp == "all" or r["date"][:4] == grp]
        else:
            lo, hi = {"<3.5y": (0, 3.5), "3.5-6.5y": (3.5, 6.5), ">=6.5y": (6.5, 99)}[grp]
            sel = [r for r in ok if lo <= r["ttm"] < hi]
        if not sel:
            continue
        w = [r["sold"] or 0 for r in sel]
        row = dict(vs_close_T=mstat([r["vs_close_T"] for r in sel], 1),
                   vs_close_T_vw=round(sum(r["vs_close_T"] * x for r, x in zip(sel, w)) / sum(w), 1) if sum(w) else None,
                   yld_bp=mstat([r["yld_bp"] for r in sel if r["yld_bp"] is not None]),
                   vs_close_Tm1=mstat([r["vs_close_Tm1"] for r in sel if "vs_close_Tm1" in r], 1))
        for h in (1, 3, 5):
            row[f"T+{h}"] = mstat([r[f"T+{h}"] for r in sel if f"T+{h}" in r], 1)
            row[f"T+{h}_hedged"] = mstat([r[f"T+{h}_hedged"] for r in sel if f"T+{h}_hedged" in r], 1)
        tab[grp] = row
    return dict(table=tab, n=len(ok), dropped=bad, records=ok)


def a4_demand():
    """Bid-to-cover and duration supply vs the yield move into and after the auction (bp, the auctioned maturities)."""
    rows = []
    for e in EV:
        k = e["k"]
        if k + 3 >= len(D) or D[k + 3] > S1 or k < 3:
            continue
        T = st.mean(min(max(v, 1.0), 10.0) for v in e["ttm"].values())
        y = lambda kk: zc(CV[D[kk]], T)
        rows.append(dict(date=e["date"], cover=e["cover"], dur=e["dur_supply"], long=e["long_share"],
                         into=(y(k) - y(k - 3)) * 100, after=(y(k + 3) - y(k)) * 100,
                         s10_after=(SPR["2s10s"](D[k + 3]) - SPR["2s10s"](D[k])) * 100))

    def corr(a, b):
        if len(a) < 5:
            return None
        ma, mb = st.mean(a), st.mean(b)
        sa = math.sqrt(sum((x - ma) ** 2 for x in a))
        sb = math.sqrt(sum((x - mb) ** 2 for x in b))
        return round(sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb), 2) if sa and sb else None

    out = {}
    for key in ("cover", "dur"):
        sel = sorted([r for r in rows if r[key]], key=lambda r: r[key])
        if len(sel) < 9:
            continue
        n = len(sel)
        terc = [sel[: n // 3], sel[n // 3: 2 * n // 3], sel[2 * n // 3:]]
        out[key] = dict(n=n, corr_after=corr([r[key] for r in sel], [r["after"] for r in sel]),
                        corr_into=corr([r[key] for r in sel], [r["into"] for r in sel]),
                        terciles=[dict(lo=round(t[0][key], 2), hi=round(t[-1][key], 2), into=mstat([r["into"] for r in t]),
                                       after=mstat([r["after"] for r in t]), s10_after=mstat([r["s10_after"] for r in t]))
                                  for t in terc])
    sel = [r for r in rows if r["cover"]]
    if sel:
        out["into_vs_cover"] = corr([r["into"] for r in sel], [r["cover"] for r in sel])
    return out


def a1_robust():
    """Placebo: the same windows on non-auction days (>= 4 sessions from any auction), and the event windows without 2022."""
    ek = sorted(e["k"] for e in EV)
    keys = {"5Y": lambda d: Z[d][5], "10Y": lambda d: Z[d][10], "2s10s": SPR["2s10s"]}
    drift = {y: {n: st.mean(f(D[k]) - f(D[k - 1]) for k in range(1, len(D)) if D[k][:4] == y) * 100 for n, f in keys.items()}
             for y in YEARS}
    plac = [k for k in range(4, len(D) - 4) if "2021-01-01" <= D[k] <= S1 and min(abs(k - e) for e in ek) >= 4]
    out = {"n_placebo": len(plac)}
    for n, f in keys.items():
        for lab, (a, b) in {"into T-3..T": (-3, 0), "after T..T+3": (0, 3)}.items():
            ab = lambda k: (f(D[k + b]) - f(D[k + a])) * 100 - drift[D[k][:4]][n] * (b - a)
            out[f"{n} {lab}"] = dict(placebo=mstat([ab(k) for k in plac]),
                                     auctions_ex2022=mstat([ab(e["k"]) for e in EV if e["date"][:4] != "2022"
                                                            and e["k"] + 3 < len(D) and D[e["k"] + 3] <= S1]))
    return out


def auction_sim(filt, a, b, maker):
    """Calendar simulation: maker(d, sign) = 1 duration-year position; short (sign -1) from close T-a to close T, long
    (sign +1) from close T to close T+b, for the auctions passing filt."""
    ek = [e["k"] for e in EV if filt(e)]

    def pos(k):
        sz = 0.0
        for e in ek:
            j = k - e
            if -a <= j <= -1:
                sz -= 1.0
            elif 0 <= j <= b - 1:
                sz += 1.0
        return maker(D[k], sz) if sz else {}
    return summary(simulate(pos))


def a1_conditional():
    ten = lambda d, s: add({}, basket(d, *BASK["10Y"]), s)
    stp = lambda d, s: legs(d, "10Y", "2Y", s)  # sign -1 = steepener (long 2Y, short 10Y), +1 = flattener
    sale = lambda e: e["kinds"] == ["sale"]
    longh = lambda e: (e["long_share"] or 0) >= 0.5
    return {
        "10Y short T-3..T, all auctions": auction_sim(lambda e: True, 3, 0, ten),
        "10Y short T-3..T, sale days only": auction_sim(sale, 3, 0, ten),
        "10Y long T..T+5, all auctions": auction_sim(lambda e: True, 0, 5, ten),
        "10Y long T..T+5, sale days only": auction_sim(sale, 0, 5, ten),
        "10Y long T..T+5, long-heavy sales": auction_sim(lambda e: sale(e) and longh(e), 0, 5, ten),
        "10Y short T-3..T + long T..T+5, sale days": auction_sim(sale, 3, 5, ten),
        "10Y short T-3..T + long T..T+5, all auctions": auction_sim(lambda e: True, 3, 5, ten),
        "10Y long T..T+5, switch days only": auction_sim(lambda e: "switch" in e["kinds"], 0, 5, ten),
        "2s10s steepener T-3..T, flattener T..T+3 (all)": auction_sim(lambda e: True, 3, 3, stp),
        "2s10s flattener T..T+3, long-heavy sales": auction_sim(lambda e: sale(e) and longh(e), 0, 3, stp),
        "2s10s steepener T-3..T, all auctions": auction_sim(lambda e: True, 3, 0, stp),
    }


def a5_segments():
    """2s10s and 5s10s around long-end-heavy vs short-end-heavy supply days, and sale vs switch days (bp, de-trended)."""
    drift = {y: st.mean((SPR["2s10s"](D[k]) - SPR["2s10s"](D[k - 1])) * 100 for k in range(1, len(D)) if D[k][:4] == y)
             for y in YEARS}
    groups = {"long-heavy (>=50% of supply 7y+)": lambda e: (e["long_share"] or 0) >= 0.5,
              "short/belly-heavy": lambda e: (e["long_share"] or 0) < 0.5,
              "switch days": lambda e: "switch" in e["kinds"], "sale days": lambda e: e["kinds"] == ["sale"]}
    out = {}
    for g, f in groups.items():
        sel = [e for e in EV if f(e) and e["k"] + 3 < len(D) and D[e["k"] + 3] <= S1]
        r = {}
        for lab, (a, b) in {"into T-3..T": (-3, 0), "after T..T+3": (0, 3)}.items():
            r[lab] = mstat([(SPR["2s10s"](D[e["k"] + b]) - SPR["2s10s"](D[e["k"] + a])) * 100 - drift[e["date"][:4]] * (b - a)
                            for e in sel])
        out[g] = r
    return out


# ------------------------------------------------------------------ B. carry + roll-down
def carry_roll(d, b, h=1 / 12):
    """1-month carry + roll per duration-year of a basket, bp: (ytm - repo) h / D + (z(T) - z(T-h)) on the fitted curve."""
    v = 0.0
    for t, s in b.items():
        y, md, T = PX[d][t][1], PX[d][t][2], PX[d][t][6]
        v += s * ((y - REPO[d]) * h / md + (zc(CV[d], T) - zc(CV[d], max(T - h, 0.05))))
    return v * 100


def fam_b():
    out = {"avg_carry_roll_bp_per_month": {}}
    for y in YEARS:
        ds = [d for d in D if d[:4] == y][::5]
        out["avg_carry_roll_bp_per_month"][y] = {n: round(st.mean(carry_roll(d, basket(d, *BASK[n])) for d in ds), 2)
                                                 for n in ("2Y", "5Y", "10Y")}
    sims = {}
    for H in (5, 21):
        state = {}

        def pos(k, H=H, state=state):
            if k < 1:
                return {}
            if (k % H == 0) or "x" not in state:
                d = D[k - 1]  # signal on the previous close
                cr = {n: carry_roll(d, basket(d, *BASK[n])) for n in ("2Y", "5Y", "10Y")}
                hi, lo = max(cr, key=cr.get), min(cr, key=cr.get)
                state["pair"] = (hi, lo)
                state["x"] = True
            hi, lo = state["pair"]
            return legs(D[k], hi, lo, 1.0)
        sims[f"best vs worst segment by carry+roll, rebalance {H}d"] = summary(simulate(pos))
        for name, (a, b) in SPR_LEGS.items():
            st2 = {}

            def pos2(k, H=H, a=a, b=b, st2=st2):
                if k < 1:
                    return {}
                if (k % H == 0) or "s" not in st2:
                    d = D[k - 1]
                    st2["s"] = 1.0 if carry_roll(d, basket(d, *BASK[a])) > carry_roll(d, basket(d, *BASK[b])) else -1.0
                return legs(D[k], a, b, st2["s"])
            sims[f"{name}: long the leg with more carry+roll, rebalance {H}d"] = summary(simulate(pos2))
    out["sims"] = sims
    return out


# ------------------------------------------------------------------ C. curve momentum vs reversion
def fam_c():
    res, rev = {}, {}
    for name, f in SPR.items():
        ser = {d: f(d) for d in D}
        for L in (5, 10, 21, 63):
            for H in (1, 5, 21):
                st3 = {}

                def pos(k, L=L, H=H, name=name, st3=st3, ser=ser):
                    if k < L + 2:
                        return {}
                    if (k % H == 0) or "s" not in st3:
                        d = D[k - 1]
                        ch = ser[d] - ser[D[k - 1 - L]]
                        st3["s"] = 1.0 if ch > 0 else -1.0
                    return spread_pos(name, D[k], st3["s"])  # momentum: bet on continuation
                res[f"{name} L{L} H{H}"] = summary(simulate(pos), dict(spread=name, L=L, H=H))
                st5 = {}

                def rpos(k, L=L, H=H, name=name, st5=st5, ser=ser):
                    if k < L + 2:
                        return {}
                    if (k % H == 0) or "s" not in st5:
                        d = D[k - 1]
                        st5["s"] = -1.0 if ser[d] - ser[D[k - 1 - L]] > 0 else 1.0
                    return spread_pos(name, D[k], st5["s"])  # reversion: fade the last L sessions
                rev[f"{name} fade L{L} H{H}"] = summary(simulate(rpos), dict(spread=name, L=L, H=H))
    best = {}
    for name in SPR:
        cand = {k: v for k, v in res.items() if v["spread"] == name}
        mom = max(cand, key=lambda k: cand[k]["full"]["gross"])
        rcand = {k: v for k, v in rev.items() if v["spread"] == name}
        best[name] = dict(momentum=mom, reversion=max(rcand, key=lambda k: rcand[k]["full"]["net_model"]))
    # z-score reversion with thresholds (state machine, lag 1)
    zres = {}
    for name, f in SPR.items():
        ser = {d: f(d) for d in D}
        for LB in (60, 120):
            for E in (1.0, 1.5, 2.0):
                st4 = {"s": 0.0}

                def pos(k, LB=LB, E=E, st4=st4, ser=ser, name=name):
                    if k < LB + 2:
                        return {}
                    d = D[k - 1]
                    w = [ser[D[j]] for j in range(k - 1 - LB, k)]
                    sdv = st.pstdev(w)
                    z = (ser[d] - st.mean(w)) / sdv if sdv > 0 else 0.0
                    s = st4["s"]
                    if s == 0:
                        s = -1.0 if z > E else (1.0 if z < -E else 0.0)
                    elif (s < 0 and z < 0.25) or (s > 0 and z > -0.25):
                        s = 0.0
                    st4["s"] = s
                    return spread_pos(name, D[k], s) if s else {}
                zres[f"{name} z{LB} E{E}"] = summary(simulate(pos), dict(spread=name, LB=LB, E=E))
    return dict(momentum_grid=res, reversion_grid=rev, best=best, zrev=zres)


# ------------------------------------------------------------------ D/E. asset swaps (front-end basis, 5Y/10Y carry)
def asw_package(d, seg, sign):
    """sign +1 = long ASW: long the bond basket, pay fixed on a DV01-matched IRS at the basket's maturity."""
    b = basket(d, *BASK[seg])
    T = round(bttm(d, b), 1)
    x = add({}, b, sign)
    x[f"SW:{T}"] = -sign
    return x


def asw_carry(d, seg):
    """Carry of long ASW per year, bp per duration-year: [(y - repo) - (S - W6M)] / D."""
    b = basket(d, *BASK[seg])
    T = bttm(d, b)
    s, w = irs(d, T), W6.get(d)
    if s is None or w is None:
        return None
    md = sum(sh * PX[d][t][2] for t, sh in b.items())
    return ((byield(d, b) - REPO[d]) - (s - w)) * 100 / md


def fam_de():
    out = {"levels": {}}
    for seg in ("FRONT", "2Y", "5Y", "10Y"):
        lv = {}
        for y in YEARS:
            ds = [d for d in D if d[:4] == y and IRS.get(d)][::5]
            a = [asw(d, basket(d, *BASK[seg])) for d in ds]
            c = [asw_carry(d, seg) for d in ds]
            lv[y] = dict(asw=round(st.mean(a), 1), carry=round(st.mean(x for x in c if x is not None), 1))
        out["levels"][seg] = lv
    sims = {}
    for seg in ("FRONT", "5Y", "10Y"):
        ser = {d: asw(d, basket(d, *BASK[seg])) for d in D if IRS.get(d)}
        st0 = {}

        def always(k, seg=seg, st0=st0):
            if D[k] < "2021-01-04" or not IRS.get(D[k]):
                return st0.get("x", {})
            if k % 21 == 0 or "x" not in st0:
                st0["x"] = asw_package(D[k], seg, 1.0)
            return st0["x"]
        sims[f"{seg}: always long ASW (monthly reset)"] = summary(simulate(always))
        st1 = {}

        def carry_sign(k, seg=seg, st1=st1):
            if k < 2 or not IRS.get(D[k - 1]):
                return st1.get("x", {})
            if k % 21 == 0 or "x" not in st1:
                c = asw_carry(D[k - 1], seg)
                st1["x"] = asw_package(D[k], seg, 1.0 if (c or 0) > 0 else -1.0)
            return st1["x"]
        sims[f"{seg}: long ASW if carry > 0 else short (monthly)"] = summary(simulate(carry_sign))
        for LB, E, lag in ((60, 1.0, 1), (60, 1.5, 1), (120, 1.0, 1), (120, 1.5, 1), (60, 1.0, 2), (60, 1.0, 3),
                           (120, 1.0, 3)):
            st2 = {"s": 0.0}

            def zrev(k, seg=seg, LB=LB, E=E, lag=lag, st2=st2, ser=ser):
                if k < LB + 2 + lag:
                    return {}
                d = D[k - lag]  # signal close; only sessions with a fresh (not carried) swap quote
                w = [ser[D[j]] for j in range(k - lag - LB, k - lag + 1) if D[j] in ser and D[j] in FRESH]
                if d not in ser or d not in FRESH or len(w) < 0.8 * LB:
                    return st2.get("x", {})
                sdv = st.pstdev(w)
                z = (ser[d] - st.mean(w)) / sdv if sdv > 0 else 0.0
                s = st2["s"]
                if s == 0:
                    s = 1.0 if z > E else (-1.0 if z < -E else 0.0)  # ASW wide (bonds cheap) -> long ASW
                elif (s > 0 and z < 0.25) or (s < 0 and z > -0.25):
                    s = 0.0
                if s != st2["s"] or "x" not in st2:
                    st2["x"] = asw_package(D[k], seg, s) if s else {}
                st2["s"] = s
                return st2["x"]
            sims[f"{seg}: ASW z-score reversion L{LB} E{E}" + (f" (trade {lag} sessions late)" if lag > 1 else "")] = \
                summary(simulate(zrev))
    # cross-segment box: long ASW where carry per duration-year is highest, short where lowest
    stb = {}

    def box(k, stb=stb):
        if k < 2 or not IRS.get(D[k - 1]):
            return stb.get("x", {})
        if k % 21 == 0 or "x" not in stb:
            c = {s: asw_carry(D[k - 1], s) for s in ("FRONT", "5Y", "10Y")}
            if any(v is None for v in c.values()):
                return stb.get("x", {})
            hi, lo = max(c, key=c.get), min(c, key=c.get)
            x = asw_package(D[k], hi, 1.0)
            for t, v in asw_package(D[k], lo, -1.0).items():
                x[t] = x.get(t, 0.0) + v
            stb["x"] = x
        return stb["x"]
    sims["box: long ASW in the best-carry segment, short in the worst (monthly)"] = summary(simulate(box))
    out["sims"] = sims
    return out


# ------------------------------------------------------------------ F. reshuffle cheap vs rich
def rc_signal(k, mode="level"):
    """Bucket-demeaned rich/cheap signal at close D[k] (bp, + = cheap): 3-session mean residual (level) or its change vs
    the 20 sessions before (change)."""
    d = D[k]
    sig = {}
    for t, v in PX[d].items():
        if v[5] is None or not (1.5 <= v[6] < 11.0):
            continue
        rec = [PX[D[j]][t][5] for j in range(k - 2, k + 1) if t in PX[D[j]] and PX[D[j]][t][5] is not None]
        if len(rec) < 3:
            continue
        lvl = st.mean(rec)
        if mode == "cr":  # 1-month carry + roll-down per duration-year (bp)
            lvl = carry_roll(d, {t: 1.0})
        elif mode == "change":
            past = [PX[D[j]][t][5] for j in range(k - 22, k - 2) if t in PX[D[j]] and PX[D[j]][t][5] is not None]
            if len(past) < 14:
                continue
            lvl -= st.mean(past)
        sig[t] = lvl
    out = {}
    for lo, hi in BKT3:
        mem = [t for t in sig if lo <= PX[d][t][6] < hi]
        if len(mem) < 3:
            continue
        m = st.median(sig[t] for t in mem)
        out.update({t: sig[t] - m for t in mem})
    return out


def bucket_neutral(d, flags, size=0.15):
    """flags {t: +1 cheap / -1 rich}: each flagged bond carries `size` duration-years, the bucket is DV01-neutralised with
    the benchmark basket of its unflagged members; long-only floor: underweight <= 90% of the benchmark holding."""
    x = {}
    for lo, hi in BKT3:
        fl = {t: s for t, s in flags.items() if lo <= PX[d][t][6] < hi}
        if not fl:
            continue
        for t, s in fl.items():
            v = size * s
            if v < 0:
                v = max(v, -0.9 * TB.get(d, {}).get(t, 0.0) * PX[d][t][2])
            x[t] = v
        resid = sum(x[t] for t in fl)
        off = basket(d, lo, hi, excl=set(fl))
        off = {t: s for t, s in off.items() if lo <= PX[d][t][6] < hi}
        if off:
            add(x, off, -resid)
        elif abs(resid) > 1e-12:
            lng = sum(x[t] for t in fl if x[t] > 0)
            sht = -sum(x[t] for t in fl if x[t] < 0)
            for t in fl:
                if resid > 0 and x[t] > 0:
                    x[t] *= sht / lng if lng else 0
                elif resid < 0 and x[t] < 0:
                    x[t] *= lng / sht if sht else 0
    return x


SIG_CACHE: dict = {}


def sig(k, mode):
    key = (k, mode)
    if key not in SIG_CACHE:
        SIG_CACHE[key] = rc_signal(k, mode) if k >= 25 else {}
    return SIG_CACHE[key]


def fam_f():
    # reversion profile: hedged ticks earned by holding a flagged bond vs the curve, entered at the next close
    prof = {}
    bins = [(2, 4), (4, 6), (6, 8), (8, 99)]
    for lo_b, hi_b in BKT3:
        for blo, bhi in bins:
            for h in (1, 5, 10, 21):
                v = []
                for k in range(25, len(D) - h - 1, 2):
                    if not ("2021-01-01" <= D[k] <= S1):
                        continue
                    s = sig(k, "level")
                    for t, x in s.items():
                        if not (blo <= abs(x) < bhi) or not (lo_b <= PX[D[k]][t][6] < hi_b):
                            continue
                        a, b = D[k + 1], D[k + 1 + h]
                        if t in PX[b] and PX[a][t][5] is not None and PX[b][t][5] is not None:
                            sgn = 1 if x > 0 else -1  # long cheap, short rich
                            v.append(-sgn * (PX[b][t][5] - PX[a][t][5]) * PX[a][t][2])
                prof[f"{lo_b}-{hi_b}y |s| {blo}-{bhi if bhi < 99 else '+'} h{h}"] = mstat(v, 1)
    sims = {}
    # periodic rank rebalancing: top-k cheapest long / k richest short per bucket, every N sessions
    for mode in ("level", "change", "cr"):
        for N in (1, 5, 10, 21):
            for kk in (1, 2):
                stt = {}

                def pos(k, N=N, kk=kk, mode=mode, stt=stt):
                    if k < 27:
                        return {}
                    if (k % N == 0) or "fl" not in stt:
                        s = sig(k - 1, mode)
                        fl = {}
                        for lo, hi in BKT3:
                            mem = sorted((t for t in s if lo <= PX[D[k - 1]][t][6] < hi), key=lambda t: s[t])
                            if len(mem) < 2 * kk + 1:
                                continue
                            for t in mem[-kk:]:
                                fl[t] = 1
                            for t in mem[:kk]:
                                fl[t] = -1
                        stt["fl"] = fl
                    fl = {t: v for t, v in stt["fl"].items() if t in PX[D[k]] and PX[D[k]][t][6] >= 1.2}
                    return bucket_neutral(D[k], fl)
                sims[f"rank {mode}: top/bottom {kk} per bucket, every {N}d"] = summary(simulate(pos),
                                                                                       dict(mode=mode, N=N, k=kk))
    # threshold state machine (frozen S1 logic) at several entry/exit levels, optional minimum hold and bucket choice
    for E, X, hold, bks in ((4, 0, 0, BKT3), (6, 0, 0, BKT3), (6, 2, 0, BKT3), (8, 0, 0, BKT3), (8, 2, 0, BKT3),
                            (10, 2, 0, BKT3), (4, 0, 10, BKT3), (6, 0, 21, BKT3), (6, 0, 0, BKT3[1:]),
                            (6, 0, 21, BKT3[1:]), (8, 0, 21, BKT3[1:]), (4, 0, 0, BKT3[1:]), (4, 0, 0, BKT3[:1]),
                            (8, 0, 21, BKT3[2:]), (6, 0, 21, BKT3[2:])):
        stm, age = {}, {}

        def pos(k, E=E, X=X, hold=hold, bks=bks, stm=stm, age=age):
            if k < 27:
                return {}
            s = sig(k - 1, "level")
            for t in list(stm):
                if t not in s:
                    stm.pop(t)
            for t, v in s.items():
                if not any(lo <= PX[D[k - 1]][t][6] < hi for lo, hi in bks):
                    continue
                cur = stm.get(t, 0)
                if cur == 0:
                    stm[t] = 1 if v > E else (-1 if v < -E else 0)
                    age[t] = 0
                else:
                    age[t] = age.get(t, 0) + 1
                    flip = (cur == 1 and v < -E) or (cur == -1 and v > E)
                    if flip or (age[t] >= hold and ((cur == 1 and v < X) or (cur == -1 and v > -X))):
                        stm[t] = 0
            fl = {t: v for t, v in stm.items() if v and t in PX[D[k]]}
            return bucket_neutral(D[k], fl)
        lab = f"state machine E{E} X{X}" + (f" min hold {hold}d" if hold else "") + \
            ("" if bks == BKT3 else f" ({bks[0][0]}-{bks[-1][1]}y only)")
        sims[lab] = summary(simulate(pos), dict(E=E, X=X, hold=hold))
    return dict(profile=prof, sims=sims)


# ------------------------------------------------------------------ G. rich/cheap as active weights vs the TBSP benchmark
def neutralize(d, act, bks):
    """act {t: active duration-years}; each bucket is made DV01-neutral with the benchmark basket of its unflagged members
    (or by shrinking the larger side when the bucket has no other member)."""
    x = dict(act)
    for lo, hi in bks:
        fl = [t for t in act if lo <= PX[d][t][6] < hi]
        if not fl:
            continue
        resid = sum(act[t] for t in fl)
        if abs(resid) < 1e-12:
            continue
        off = {t: s_ for t, s_ in basket(d, lo, hi, excl=set(fl)).items() if lo <= PX[d][t][6] < hi}
        if off:
            add(x, off, -resid)
        else:
            lng = sum(act[t] for t in fl if act[t] > 0)
            sht = -sum(act[t] for t in fl if act[t] < 0)
            for t in fl:
                if resid > 0 and act[t] > 0:
                    x[t] *= sht / lng if lng else 0
                elif resid < 0 and act[t] < 0:
                    x[t] *= lng / sht if sht else 0
    return x


def tilt_sim(kk=0.03, cap=0.3, dead=2.0, band=0.05, bks=BKT3, mode="level"):
    """Active weight per bond = kk x (|signal| - dead) in the signal's direction (duration-years, capped at +-cap; an
    underweight never exceeds 90% of the benchmark holding, so bonds outside TBSP can only be overweighted). A bond is
    re-traded only when its target moves more than `band` from the position held (no-trade band), or the signal flips."""
    st_ = {"a": {}, "x": {}}

    def pos(k):
        if k < 27:
            return {}
        d, dp = D[k], D[k - 1]
        sg = sig(k - 1, mode)
        a = st_["a"]
        changed = False
        for t in list(a):
            if t not in PX[d] or t not in sg or not any(lo <= PX[d][t][6] < hi for lo, hi in bks):
                a.pop(t)
                changed = True
        for t, v in sg.items():
            if t not in PX[d] or not any(lo <= PX[dp][t][6] < hi for lo, hi in bks) or \
                    not any(lo <= PX[d][t][6] < hi for lo, hi in bks):
                continue
            tgt = max(abs(v) - dead, 0.0) * kk * (1 if v > 0 else -1)
            tgt = max(-cap, min(cap, tgt))
            tgt = max(tgt, -0.9 * TB.get(d, {}).get(t, 0.0) * PX[d][t][2])
            cur = a.get(t, 0.0)
            flip = cur and ((cur > 0 and v < 0) or (cur < 0 and v > 0))
            if abs(tgt - cur) > band or flip:
                if abs(tgt) > 1e-9:
                    a[t] = tgt
                else:
                    a.pop(t, None)
                changed = True
        if changed or not st_["x"]:
            st_["x"] = neutralize(d, a, bks) if a else {}
        return {t: v for t, v in st_["x"].items() if t in PX[d]}
    return pos


def index_entry():
    """Bonds joining TBSP: rich/cheap vs neighbours (bp, + = cheap) from 10 sessions before the first session in the
    index to 10 after (the GPW communique comes out a few sessions before month-end)."""
    ev = []
    for a, b in zip(D, D[1:]):
        new = set(TB.get(b, {})) - set(TB.get(a, {}))
        for t in new:
            ev.append((IX[b], t))
    out = {}
    for lab, (u, v) in {"T-10..T": (-10, 0), "T-5..T": (-5, 0), "T..T+5": (0, 5), "T..T+10": (0, 10), "T..T+21": (0, 21)}.items():
        vals, tk = [], []
        for kc, t in ev:
            ka, kb = kc + u, kc + v
            if ka < 0 or kb >= len(D):
                continue
            x0, x1 = rel_rc(D[ka], t, ()), rel_rc(D[kb], t, ())
            if x0 is None or x1 is None:
                continue
            vals.append(x1 - x0)
            tk.append(-(x1 - x0) * PX[D[ka]][t][2])
        out[lab] = dict(bp=mstat(vals), ticks=mstat(tk, 1))
    out["n_entries"] = len(ev)
    return out


def fam_g():
    sims = {}
    for kk, dead, band in ((0.03, 0.0, 0.03), (0.03, 2.0, 0.03), (0.03, 2.0, 0.08), (0.03, 4.0, 0.05), (0.05, 2.0, 0.05),
                           (0.05, 4.0, 0.08), (0.03, 2.0, 0.15)):
        lab = f"tilt {kk} dur-yr/bp beyond {dead:.0f}bp, cap 0.3, band {band}"
        sims[lab] = summary(simulate(tilt_sim(kk, 0.3, dead, band)), dict(k=kk, dead=dead, band=band))
    for bk in BKT3:
        lab = f"tilt 0.03 beyond 2bp, band 0.05, {bk[0]}-{bk[1]}y only"
        sims[lab] = summary(simulate(tilt_sim(0.03, 0.3, 2.0, 0.05, [bk])))
    for bk in BKT3:
        lab = f"tilt 0.05 beyond 4bp, band 0.08, {bk[0]}-{bk[1]}y only"
        sims[lab] = summary(simulate(tilt_sim(0.05, 0.3, 4.0, 0.08, [bk])))
    sims["tilt on the 20-session change, 0.03 beyond 2bp, band 0.05"] = summary(simulate(tilt_sim(0.03, 0.3, 2.0, 0.05, mode="change")))
    return dict(sims=sims, index_entry=index_entry())


# ------------------------------------------------------------------ report
def table(sims, keys=None, title=""):
    lines = [f"\n### {title}", "| idea | gross /yr | turn/yr | BE ticks | user t | net user /yr | IR user | maxDD user | +yrs user | "
             "user 21-23 | user 24-26 | model t | net model /yr | IR model | net screen | +yrs gross |", "|---" * 16 + "|"]
    for k in keys or sims:
        v = sims[k]
        f = v["full"]
        h1, h2 = v["halves"]["2021-23"], v["halves"]["2024-26"]
        lines.append(f"| {k} | {f['per_yr']} | {f['turn_yr']} | {f['be']} | {f['avg_user_ticks']} | {f['net_user_yr']} | {f['iru']} | "
                     f"{f['maxdd_user']} | {v['pos_years_user']} | {h1['net_user'] if h1 else '-'} | {h2['net_user'] if h2 else '-'} | "
                     f"{f['avg_model_ticks']} | {f['net_model_yr']} | {f['irm']} | {f['net_screen']} | {v['pos_years']} |")
    return "\n".join(lines)


def main():
    out = {"_note": __doc__.split("\n\n")[0], "cost_unit": "1 tick = 0.01 price per 100 nominal = 1bp of nominal traded",
           "quoted_bidask_ticks": I.get("quotes_ticks"), "n_auctions": len(EV)}
    print("auctions:", len(EV), {y: sum(1 for e in EV if e["date"][:4] == y) for y in YEARS})
    out["A1_event"] = a1_event_study()
    out["A1_duration"] = a1_duration_plays()
    out["A2_lines"] = a2_line_concession()
    out["A3_price"] = a3_auction_price()
    out["A4_demand"] = a4_demand()
    out["A5_segments"] = a5_segments()
    out["A1_robust"] = a1_robust()
    out["A1_conditional"] = a1_conditional()
    print("A done")
    out["B_rolldown"] = fam_b()
    print("B done")
    out["C_curve"] = fam_c()
    print("C done")
    out["DE_asw"] = fam_de()
    print("D/E done")
    out["F_reshuffle"] = fam_f()
    out["G_benchmark"] = fam_g()
    print("G done")
    print("F done")
    (HIST / "insample.json").write_text(json.dumps(out, indent=1, default=str))
    md = [table(out["A1_duration"]["sims"], title="A1 duration plays around auctions (1 duration-year)"),
          table(out["A1_conditional"], title="A1/A5 conditional auction trades (1 duration-year)"),
          table(out["A2_lines"]["sims"], title="A2 auctioned line vs neighbours (1 duration-year)"),
          table(out["B_rolldown"]["sims"], title="B carry + roll-down tilts (1 duration-year per leg)"),
          table(out["C_curve"]["zrev"], title="C curve z-score reversion"),
          table(out["DE_asw"]["sims"], title="D/E asset swaps (1 duration-year)"),
          table(out["F_reshuffle"]["sims"], title="F reshuffle cheap vs rich (0.15 duration-years per flagged bond)"),
          table(out["G_benchmark"]["sims"], title="G rich/cheap as active weights vs TBSP (active return vs the benchmark)")]
    g = out["C_curve"]["momentum_grid"]
    md.append(table(g, sorted(g, key=lambda k: -g[k]["full"]["net_model"])[:6], title="C curve momentum, best 6 at model costs"))
    g = out["C_curve"]["reversion_grid"]
    md.append(table(g, sorted(g, key=lambda k: -g[k]["full"]["net_model"])[:12], title="C curve reversion (fade), best 12 at model costs"))
    (HIST / "insample_tables.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
