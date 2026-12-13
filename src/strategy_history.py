"""Assemble the 2020-2026 inputs for the strategy backtest from the retrospective archive.

Sources (all already in the repository; nothing is fetched):
  fixings     data/snapshots/2022-12-30/fixing_history.json            BondSpot closes 24 Aug 2020 - 29 Dec 2022
              data/snapshots/_inputs/{2023,2024,2025}/bondspot/*.json    daily BondSpot fixings Dec 2022 - Dec 2025
              data/strategy/fixing_history_full.json                     25 Aug 2025 - 11 Dec 2026 (snapshots + fetch)
  quotes      bid/ask of the same fixings (2021-2022 masters, 2022 H2 snapshots, 2023-2025 inputs, 2026 snapshots)
  statics     2021/2022 bond masters, 2023-2025 bonds.json, snapshot bonds_static.json, data/bonds_static.json
  TBSP        every published GPW Benchmark TBSP.Index portfolio Nov 2020 - Oct 2026 (ISIN units mapped to tickers)
  NBP         reference rate from the 2021-2022 snapshot market inputs, the 2023-2025 BIS series and the 2026 decisions
  auctions    MoF sale/switch auction dates: 2020-2022 operations masters, 2023-2025 supply plans, 2025 H2 - 2026 ops

Output: data/strategy/history/inputs.json (fixings, statics, portfolios, nbp, auctions, spreads)
Usage:  python src/strategy_history.py
"""
from __future__ import annotations

import datetime as dt
import glob
import json
import pathlib
import statistics

ROOT = pathlib.Path(__file__).resolve().parents[1]
INP = ROOT / "data" / "snapshots" / "_inputs"
OUT = ROOT / "data" / "strategy" / "history"
FIXED = ("OK", "PS", "DS", "WS")


def _j(p):
    return json.loads(pathlib.Path(p).read_text())


def fixings():
    """{date: {ticker: [clean, ytm]}} for every fixing session 24 Aug 2020 - 11 Dec 2026 (later sources win)."""
    H = {}
    fh = _j(ROOT / "data/snapshots/2022-12-30/fixing_history.json")
    for d, row in fh.items():
        if d[:2] == "20":
            H[d] = {t: v for t, v in row.items() if not t.startswith("_")}
    for y in (2023, 2024, 2025):
        for p in sorted(glob.glob(str(INP / f"{y}/bondspot/bondspot_*.json"))):
            f = _j(p)
            H[f["date"]] = {x["ticker"]: [x["fix_price"], x["fix_yld"]] for x in f["fixing"] if x.get("fix_price") is not None}
    for d, row in _j(ROOT / "data/strategy/fixing_history_full.json").items():
        H[d] = {t: v for t, v in row.items() if not t.startswith("_")}
    H = dict(sorted(H.items()))
    # A fixed-rate line missing from one session but back within three keeps its previous close, flagged stale
    # ([clean, ytm, 1]): the index replica keeps its weight and the next session's return covers both days.
    # Stale prices stay out of the curve fit. (4 cases: OK0722 12 Oct 2021, OK0426 22 Feb 2024, DS0432 and DS1033 3 Apr 2025.)
    D = list(H)
    for k in range(1, len(D) - 1):
        for t, v in H[D[k - 1]].items():
            if t[:2] in FIXED and t not in H[D[k]] and any(t in H[D[j]] for j in range(k + 1, min(k + 4, len(D)))):
                H[D[k]][t] = [v[0], v[1], 1]
    return H


def quotes():
    """{date: {ticker: [bid, ask]}} where the archive keeps the full fixing table (bid/ask prices)."""
    Q = {}

    def put(d, rows):
        Q[d] = {x["ticker"]: [x["bid"], x["ask"]] for x in rows if x.get("bid") and x.get("ask")}

    for d, rows in _j(INP / "2022-master/bondspot_fixing_full_2020-08-24_2022-06-30.json").items():
        put(d, rows)
    for p in sorted(glob.glob(str(ROOT / "data/snapshots/202[26]-*/bondspot_*.json"))):
        f = _j(p)
        if isinstance(f, dict) and f.get("fixing") and f.get("date"):
            put(f["date"], f["fixing"])
    for y in (2023, 2024, 2025):
        for p in sorted(glob.glob(str(INP / f"{y}/bondspot/bondspot_*.json"))):
            f = _j(p)
            put(f["date"], f["fixing"])
    return dict(sorted(Q.items()))


def statics():
    st = {}

    def add(t, isin, cpn, mat):
        if t and mat:
            st[t] = dict(coupon=float(cpn or 0.0), maturity=mat, isin=isin or st.get(t, {}).get("isin", ""))

    for m in ("2021-master", "2022-master"):
        for b in _j(INP / m / "bonds_master.json")["bonds"]:
            add(b["ticker"], b.get("isin"), b.get("coupon"), b.get("maturity"))
    for y in (2023, 2024, 2025):
        for b in _j(INP / f"{y}/bonds.json")["bonds"]:
            add(b["ticker"], b.get("isin"), b.get("coupon"), b.get("maturity"))
    for p in sorted(glob.glob(str(ROOT / "data/snapshots/*/bonds_static.json"))) + [str(ROOT / "data/bonds_static.json")]:
        for b in _j(p)["bonds"]:
            add(b["ticker"], b.get("isin"), b.get("coupon"), b.get("maturity"))
    return dict(sorted(st.items()))


def portfolios(st):
    """[(effective, published, {ticker: units})] - TBSP.Index after each periodic change, one per effective date."""
    isin2t = {v["isin"]: t for t, v in st.items() if v["isin"]}
    out = {}

    def norm(units):
        u = {}
        for k, n in units.items():
            t = isin2t.get(k, k)
            if t[:2] in FIXED:
                u[t] = float(n)
        return u

    files = sorted(glob.glob(str(INP / "2021-master/index_portfolios_*.json"))) + \
        sorted(glob.glob(str(INP / "2022-master/index_portfolios_*.json"))) + \
        sorted(glob.glob(str(ROOT / "data/snapshots/*/index_portfolios.json"))) + [str(ROOT / "data/index_portfolios.json")]
    for p in files:
        ip = _j(p)
        tb = ip.get("indices", {}).get("TBSP.Index", {})
        if isinstance(tb, dict) and tb.get("units"):
            out.setdefault(ip["effective"], (ip.get("published"), norm(tb["units"])))
    for p in [INP / "2022-H2/portfolios/portfolios.json"] + [INP / f"{y}/portfolios.json" for y in (2023, 2024, 2025)]:
        for ip in _j(p):
            tb = ip["indices"].get("TBSP.Index")
            if not tb:
                continue
            units = tb.get("units", tb) if isinstance(tb, dict) else tb
            out.setdefault(ip["effective"], (ip.get("published"), norm(units)))
    return [(e, pub, u) for e, (pub, u) in sorted(out.items())]


def nbp_path():
    """[(effective date, NBP reference rate)] change points 2020-2026."""
    obs = {}
    for p in sorted(glob.glob(str(ROOT / "data/snapshots/202[12]-*/market_inputs.json"))):
        m = _j(p)
        r = (m.get("policy") or {}).get("nbp_reference")
        if r is not None and m.get("asof"):
            obs[m["asof"]] = float(r)
    path = [("2020-05-29", 0.10)]  # NBP cut to 0.10% on 28 May 2020 (effective 29 May); unchanged until 6 Oct 2021
    for d in sorted(obs):  # the as-of date is the close the rate applied to; record the first close of each level
        if not path or path[-1][1] != obs[d]:
            path.append((d, obs[d]))
    for y in (2023, 2024, 2025):
        for r in _j(INP / f"{y}/policy.json")["rates"]:
            path.append((r["date"], float(r["rate"])))
    path.append(("2026-03-05", 3.75))  # MPC 4 Mar 2026 (-25bp), held through the 1-2 Dec 2026 MPC
    clean = []
    for d, r in sorted(set(path)):
        if not clean or clean[-1][1] != r:
            clean.append((d, r))
    return clean


def auction_dates():
    """Sorted MoF bond sale / switch auction dates."""
    ds = set()
    for p in (INP / "2022-master/mof_operations_master.json", INP / "2022-H2/common/mof-operations.json",
              ROOT / "data/snapshots/2026-03-31/mof_operations_2025H2.json", ROOT / "data/market/mof_operations_2026.json"):
        for o in _j(p):
            if o["type"] == "S" and o["op"] in ("AS", "AZ") and any(l["series"][:2] in FIXED for l in o["lines"]):
                ds.add(o["date"])
    for y in (2023, 2024, 2025):
        for a in _j(INP / f"{y}/auctions.json"):
            ds.add(a["auction_date"])
        for pl in _j(INP / f"{y}/auction_plans.json")["monthly_plans"]:
            t = pl["title"].lower()
            if "bond" in t and ("sale" in t or "switch" in t) and "cancel" not in pl.get("detail", "").lower():
                ds.add(pl["date"])
    return sorted(d for d in ds if "2020-08-24" <= d <= "2026-12-31")


def spread_summary(Q, H, st):
    """Median quoted bid/ask (full, in bp of yield) per month and maturity bucket: <3.5Y, 3.5-6.5Y, >6.5Y."""
    import sys
    sys.path.insert(0, str(ROOT / "src"))
    from analytics import Bond  # noqa: E402
    from strategy_data import add_bdays  # noqa: E402
    acc = {}
    for d, row in Q.items():
        if d not in H:
            continue
        D = dt.date.fromisoformat(d)
        stl = add_bdays(D, 2)
        for t, (bid, ask) in row.items():
            if t[:2] not in FIXED or t not in st or ask <= bid:
                continue
            b = Bond(t, st[t]["isin"], st[t]["coupon"], dt.date.fromisoformat(st[t]["maturity"]))
            ttm = (b.maturity - stl).days / 365.25
            if ttm < 1.5:
                continue
            try:
                yb, ya = b.yield_from_clean(bid, stl), b.yield_from_clean(ask, stl)
            except Exception:
                continue
            k = (d[:7], 0 if ttm < 3.5 else 1 if ttm < 6.5 else 2)
            acc.setdefault(k, []).append((yb - ya) * 1e4)
    out = {}
    for (m, bk), v in sorted(acc.items()):
        out.setdefault(m, [None, None, None])[bk] = round(statistics.median(v), 2)
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    H = fixings()
    st = statics()
    Q = quotes()
    pf = portfolios(st)
    res = dict(
        _source=__doc__.split("Output:")[0].strip(),
        fixings=H, statics=st,
        portfolios=[dict(effective=e, published=p, units=u) for e, p, u in pf],
        nbp=nbp_path(), auctions=auction_dates(), spreads_bp=spread_summary(Q, H, st))
    (OUT / "inputs.json").write_text(json.dumps(res, separators=(",", ":")))
    ds = sorted(H)
    missing = sorted({t for d in ds for t in H[d] if t[:2] in FIXED and t not in st})
    print(f"sessions {len(ds)} {ds[0]}..{ds[-1]}; statics {len(st)} (fixed lines without static: {missing})")
    print(f"TBSP portfolios {len(pf)}: {pf[0][0]}..{pf[-1][0]}; auctions {len(res['auctions'])}")
    print("NBP path:", res["nbp"])
    by_year = {}
    for d in ds:
        by_year[d[:4]] = by_year.get(d[:4], 0) + 1
    print("sessions per year:", by_year)
    for m in ("2021-06", "2022-03", "2022-10", "2023-06", "2024-06", "2025-06", "2026-02"):
        print("quoted bid/ask bp", m, res["spreads_bp"].get(m))


if __name__ == "__main__":
    main()
