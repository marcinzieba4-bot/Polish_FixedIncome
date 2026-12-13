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

Usage: python src/strategy_data.py [--rebuild]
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

# Polish public holidays (no BondSpot session / settlement), 2025-2027
HOL = {dt.date(*x) for x in [
    (2025, 1, 1), (2025, 1, 6), (2025, 4, 21), (2025, 5, 1), (2025, 6, 19), (2025, 8, 15), (2025, 11, 11),
    (2025, 12, 24), (2025, 12, 25), (2025, 12, 26), (2025, 12, 31),
    (2026, 1, 1), (2026, 1, 6), (2026, 4, 6), (2026, 5, 1), (2026, 6, 4), (2026, 11, 11), (2026, 12, 24),
    (2026, 12, 25), (2027, 1, 1), (2027, 1, 6)]}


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


def tbsp_units_path(dates, static, first_seen, ops):
    """Units in force on each date. Known communiques are used as published; months without one are rebuilt by the
    GPW Benchmark rules: leavers = maturity within 6 months of the next periodic change, entrants = fixed-rate lines in
    the BondSpot fixing for >= 20 sessions, units = previous units + MoF sales - buybacks settled since the last change.
    Periodic changes take effect after the close of the last session of each month."""
    known = index_portfolios()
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


def build(rebuild=False):
    p_out = OUT / "panel.json"
    if p_out.exists() and not rebuild:
        return json.loads(p_out.read_text())
    H = json.loads((OUT / "fixing_history_full.json").read_text())
    static = load_static()
    dates = sorted(H)
    bonds = {t: Bond(t, s["isin"], s["coupon"], dt.date.fromisoformat(s["maturity"])) for t, s in static.items()}
    first_seen = {}
    for d in dates:
        for t in H[d]:
            first_seen.setdefault(t, d)
    px, curves = {}, {}
    prev = {}
    for d in dates:
        D = dt.date.fromisoformat(d)
        stl = add_bdays(D, 2)
        row, fit_b, fit_c, fit_w, sub1 = {}, [], [], [], []
        for t, (clean, _y) in H[d].items():
            if t[:2] not in FIXED or t not in bonds or clean is None:
                continue
            b = bonds[t]
            if b.maturity <= stl + dt.timedelta(days=10):
                continue
            y = b.yield_from_clean(clean, stl)
            r = b.risk(y, stl)
            ttm = (b.maturity - stl).days / 365.25
            row[t] = [clean, y * 100, r["mod"], r["dirty"], None, None, ttm]
            if ttm < 1.0:
                sub1.append(y * 100)
            if ttm >= 0.35:
                fit_b.append(b)
                fit_c.append(clean)
                fit_w.append(0.5 if ttm < 0.75 else 1.0)
        # total return since the previous session (coupon paid to the holder at settlement)
        if prev:
            pd_, pstl = prev["d"], prev["stl"]
            for t, v in row.items():
                if t in prev["row"]:
                    cpn = sum(a for _, cd, a in bonds[t].flows(pstl) if pstl < cd <= stl and cd != bonds[t].maturity) \
                        if bonds[t].coupon else 0.0
                    v[4] = (v[3] + cpn) / prev["row"][t][3] - 1.0
        anchors = [(0.25, sum(sub1) / len(sub1), 0.5)] if sub1 else []
        cv = fit_curve(fit_b, fit_c, stl, fit_w, anchors=anchors)
        curves[d] = list(map(float, cv.params))
        for b in fit_b:
            fd = cv.price(b, stl)
            fy = b.yield_from_clean(fd - b.accrued(stl), stl) * 100
            row[b.ticker][5] = (row[b.ticker][1] - fy) * 100
        px[d] = row
        prev = dict(d=d, stl=stl, row=row)
        print(d, len(row), " ".join(f"{t}:{v[5]:+.1f}" for t, v in sorted(row.items(), key=lambda kv: kv[1][6]) if v[5] is not None)[:160], flush=True)
    ops = load_ops()
    units = tbsp_units_path(dates, static, first_seen, ops)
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
               auctions=auctions(ops),
               _note="px row = [clean, ytm %, modified duration, dirty, 1-day total return, rich/cheap bp vs NSS fit, years to maturity]")
    OUT.mkdir(parents=True, exist_ok=True)
    p_out.write_text(json.dumps(out, separators=(",", ":")))
    return out


if __name__ == "__main__":
    P = build(rebuild="--rebuild" in sys.argv)
    print(len(P["dates"]), "sessions", P["dates"][0], "-", P["dates"][-1])
