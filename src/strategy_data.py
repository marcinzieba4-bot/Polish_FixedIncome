"""Daily panel for the strategy backtest: prices, yields, risk, total returns, curve residuals, TBSP benchmark.

Inputs (all point-in-time by construction: a value on date d uses only the close of d):
  data/strategy/fixing_history_full.json   BondSpot closing fixings 25 Aug 2025 - 11 Dec 2026
                                           (snapshot history to 30 Mar 2026 + fetch_history.py from 31 Mar 2026)
  data/snapshots/*/bonds_static.json, data/bonds_static.json   coupons / maturities
  data/snapshots/*/index_portfolios.json, data/index_portfolios.json   GPW Benchmark TBSP units
  data/snapshots/2026-03-31/mof_operations_2025H2.json, data/market/mof_operations_2026.json   MoF auctions

Output: data/strategy/panel.json  (cached; rebuild with --rebuild)
  dates[], bonds{ticker: {coupon, maturity}}, px{date: {ticker: [clean, ytm%, mod, dirty, tr_1d, rc_bp]}},
  curve{date: [nss params]}, tbsp{date: {ticker: weight}}, tbsp_tr{date: r}

Usage: python src/strategy_data.py [--rebuild] [--history]
"""
from __future__ import annotations

import datetime as dt
import glob
import json
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from analytics import Bond, Curve, fit_curve  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "strategy"
FIXED = ("OK", "PS", "DS", "WS")

def _easter(y: int) -> dt.date:
    a, b, c = y % 19, y // 100, y % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l_ = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l_) // 451
    mo = (h + l_ - 7 * m + 114) // 31
    return dt.date(y, mo, (h + l_ - 7 * m + 114) % 31 + 1)


def _pl_holidays(y0=2020, y1=2027):
    """Polish public holidays plus the BondSpot/KDPW closures on 24 and 31 Dec (no session, no settlement)."""
    out = set()
    for y in range(y0, y1 + 1):
        e = _easter(y)
        out |= {dt.date(y, 1, 1), dt.date(y, 1, 6), e + dt.timedelta(days=1), dt.date(y, 5, 1), dt.date(y, 5, 3),
                e + dt.timedelta(days=60), dt.date(y, 8, 15), dt.date(y, 11, 1), dt.date(y, 11, 11),
                dt.date(y, 12, 24), dt.date(y, 12, 25), dt.date(y, 12, 26), dt.date(y, 12, 31)}
    return out


HOL = _pl_holidays(2020, 2030)


def add_bdays(d: dt.date, n: int) -> dt.date:
    while n:
        d += dt.timedelta(days=1)
        if d.weekday() < 5 and d not in HOL:
            n -= 1
    return d


def load_static():
    st = {}
    for p in sorted(glob.glob(str(ROOT / "data/snapshots/2026-*/bonds_static.json"))) + [str(ROOT / "data/bonds_static.json")]:
        for b in json.loads(pathlib.Path(p).read_text())["bonds"]:
            st[b["ticker"]] = dict(coupon=b["coupon"], maturity=b["maturity"], isin=b.get("isin", ""))
    return st


def load_ops():
    """All MoF wholesale operations (2025H2 snapshot file + 2026 database extract), de-duplicated by (date, type, op)."""
    seen, out = set(), []
    for p in (ROOT / "data/snapshots/2026-03-31/mof_operations_2025H2.json", ROOT / "data/market/mof_operations_2026.json"):
        for o in json.loads(p.read_text()):
            k = (o["date"], o["type"], o["op"])
            if k in seen:
                continue
            seen.add(k)
            out.append(o)
    return sorted(out, key=lambda o: o["date"])


def auctions(ops=None):
    """Sale / switch auctions: {date: [fixed-rate series offered]} (the offer is published two sessions before)."""
    ops = ops or load_ops()
    out = {}
    for o in ops:
        if o["type"] == "S" and o["op"] in ("AS", "AZ"):
            out.setdefault(o["date"], [])
            for l in o["lines"]:
                if l["series"][:2] in FIXED and l["series"] not in out[o["date"]]:
                    out[o["date"]].append(l["series"])
    return dict(sorted(out.items()))


def index_portfolios():
    """Known TBSP communiques: [(effective date, stats date, units)] in date order."""
    seen, out = set(), []
    for p in sorted(glob.glob(str(ROOT / "data/snapshots/2026-*/index_portfolios.json"))) + [str(ROOT / "data/index_portfolios.json")]:
        ip = json.loads(pathlib.Path(p).read_text())
        if ip["effective"] in seen:
            continue
        seen.add(ip["effective"])
        out.append((ip["effective"], ip["official_stats_asof"], ip["indices"]["TBSP.Index"]["units"]))
    return sorted(out)


def tbsp_units_path(dates, static, first_seen, ops, known=None):
    """Units in force on each date. Known communiques are used as published; months without one are rebuilt by the
    GPW Benchmark rules: leavers = maturity within 6 months of the next periodic change, entrants = fixed-rate lines in
    the BondSpot fixing for >= 20 sessions, units = previous units + MoF sales - buybacks settled since the last change.
    Periodic changes take effect after the close of the last session of each month."""
    known = known or index_portfolios()
    known_by_eff = {k[0]: k for k in known}
    month_ends = []
    for i, d in enumerate(dates):
        if i + 1 == len(dates) or dates[i + 1][:7] != d[:7]:
            month_ends.append(d)
    # sales/buybacks per series by settlement date
    flows = []
    for o in ops:
        for l in o["lines"]:
            if l["series"][:2] in FIXED and l.get("sold"):
                flows.append((o.get("settle") or add_bdays(dt.date.fromisoformat(o["date"]), 2).isoformat(), l["series"],
                              float(l["sold"]) * 1000.0))  # PLN m -> number of 1,000 PLN bonds
    eff0 = known[0]
    units, last_stats = dict(eff0[2]), eff0[1]
    path = {}
    for d in dates:
        if d in month_ends and d > eff0[0]:  # periodic change after this close
            nxt_change = dt.date.fromisoformat(d) + dt.timedelta(days=31)
            if d in known_by_eff:  # published portfolio
                units, last_stats = dict(known_by_eff[d][2]), known_by_eff[d][1]
            else:
                stats = (dt.date.fromisoformat(d) - dt.timedelta(days=4)).isoformat()
                for s_date, ser, n in flows:
                    if last_stats < s_date <= stats and ser in units:
                        units[ser] += n
                for t in list(units):
                    if (dt.date.fromisoformat(static[t]["maturity"]) - nxt_change).days < 183:
                        units.pop(t)
                for t, fs in first_seen.items():
                    if t in units or t[:2] not in FIXED or t not in static or fs >= d:
                        continue
                    n_sessions = sum(1 for x in dates if fs <= x <= d)
                    if n_sessions >= 20 and (dt.date.fromisoformat(static[t]["maturity"]) - nxt_change).days >= 183:
                        out_n = sum(n for s_date, ser, n in flows if ser == t and s_date <= stats)
                        if out_n > 0:
                            units[t] = out_n
                last_stats = stats
        path[d] = dict(units)  # portfolio held from the close of d
    return path


_W = {}  # worker globals (fork)


def _row(d):
    """Prices, yields, risk and the NSS rich/cheap residual of every fixed-rate line on the close of d."""
    H, bonds = _W["H"], _W["bonds"]
    D = dt.date.fromisoformat(d)
    stl = add_bdays(D, 2)
    row, fit_b, fit_c, fit_w, sub1 = {}, [], [], [], []
    for t, v in H[d].items():
        clean = v[0] if isinstance(v, (list, tuple)) else None
        if t[:2] not in FIXED or t not in bonds or clean is None:
            continue
        b = bonds[t]
        if b.maturity <= stl + dt.timedelta(days=10):
            continue
        y = b.yield_from_clean(clean, stl)
        r = b.risk(y, stl)
        ttm = (b.maturity - stl).days / 365.25
        row[t] = [clean, y * 100, r["mod"], r["dirty"], None, None, ttm]
        if len(v) > 2 and v[2]:  # stale (carried) price: kept for returns and index weights, not for the curve
            continue
        if ttm < 1.0:
            sub1.append(y * 100)
        if ttm >= 0.35:
            fit_b.append(b)
            fit_c.append(clean)
            fit_w.append(0.5 if ttm < 0.75 else 1.0)
    anchors = [(0.25, sum(sub1) / len(sub1), 0.5)] if sub1 else []
    cv = fit_curve(fit_b, fit_c, stl, fit_w, anchors=anchors)
    for b in fit_b:
        fd = cv.price(b, stl)
        fy = b.yield_from_clean(fd - b.accrued(stl), stl) * 100
        row[b.ticker][5] = (row[b.ticker][1] - fy) * 100
    return d, row, list(map(float, cv.params))


def build(rebuild=False, history=False, workers=4):
    """history=False: the Sep 2025 - Dec 2026 panel (data/strategy/panel.json).
    history=True: the 24 Aug 2020 - 11 Dec 2026 panel from data/strategy/history/inputs.json
    (see strategy_history.py) -> data/strategy/history/panel.json."""
    p_out = OUT / ("history/panel.json" if history else "panel.json")
    if p_out.exists() and not rebuild:
        return json.loads(p_out.read_text())
    known = None
    if history:
        I = json.loads((OUT / "history/inputs.json").read_text())
        H, static = I["fixings"], I["statics"]
        known = [(p["effective"], p["effective"], p["units"]) for p in I["portfolios"]]
    else:
        H = json.loads((OUT / "fixing_history_full.json").read_text())
        static = load_static()
    dates = sorted(H)
    bonds = {t: Bond(t, s["isin"], s["coupon"], dt.date.fromisoformat(s["maturity"])) for t, s in static.items()}
    first_seen = {}
    for d in dates:
        for t in H[d]:
            first_seen.setdefault(t, d)
    _W.update(H=H, bonds=bonds)
    import multiprocessing as mp
    with mp.get_context("fork").Pool(workers) as pool:
        res = {}
        for k, (d, row, params) in enumerate(pool.imap(_row, dates, chunksize=8)):
            res[d] = (row, params)
            if k % 50 == 0:
                print(d, len(row), flush=True)
    px, curves, prev = {}, {}, None
    for d in dates:
        row, curves[d] = res[d]
        stl = add_bdays(dt.date.fromisoformat(d), 2)
        if prev:  # total return since the previous session (coupon paid to the holder at settlement)
            pstl, prow = prev
            for t, v in row.items():
                if t in prow:
                    cpn = sum(a for _, cd, a in bonds[t].flows(pstl) if pstl < cd <= stl and cd != bonds[t].maturity) \
                        if bonds[t].coupon else 0.0
                    v[4] = (v[3] + cpn) / prow[t][3] - 1.0
        px[d] = row
        prev = (stl, row)
    ops = load_ops()
    units = tbsp_units_path(dates, static, first_seen, ops, known)
    tbsp, tbsp_tr = {}, {}
    for i, d in enumerate(dates):
        u = units[d]
        mv = {t: n * px[d][t][3] for t, n in u.items() if t in px[d]}
        tot = sum(mv.values())
        tbsp[d] = {t: v / tot for t, v in mv.items()}
        if i:
            w = tbsp[dates[i - 1]]
            tbsp_tr[d] = sum(wt * (px[d][t][4] if t in px[d] and px[d][t][4] is not None else 0.0) for t, wt in w.items())
    out = dict(dates=dates, bonds=static, first_seen=first_seen, px=px, curve=curves, tbsp=tbsp, tbsp_tr=tbsp_tr,
               auctions=({d: [] for d in I["auctions"]} if history else auctions(ops)),
               nbp=(I["nbp"] if history else None), spreads_bp=(I["spreads_bp"] if history else None),
               _note="px row = [clean, ytm %, modified duration, dirty, 1-day total return, rich/cheap bp vs NSS fit, years to maturity]")
    OUT.mkdir(parents=True, exist_ok=True)
    p_out.write_text(json.dumps(out, separators=(",", ":")))
    return out


if __name__ == "__main__":
    P = build(rebuild="--rebuild" in sys.argv, history="--history" in sys.argv)
    print(len(P["dates"]), "sessions", P["dates"][0], "-", P["dates"][-1])
