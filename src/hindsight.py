"""Hindsight scoring of the rule-based ideas of one month of point-in-time reports (kept apart from the reports).

Usage: python src/hindsight.py YYYY-MM [--snaps data/snapshots] [--hist FILE [--hist FILE ...]] [--irs FILE] [--out DIR] [--md]
  2021-MM  month whose reports are scored (every data/snapshots/2021-MM-DD/ with ideas.json, written by build_report.py)
  --hist   BondSpot fixing history {date: {ticker: [fix_price, fix_yield]}} covering R .. R+3M. Default: the master history
           data/snapshots/_inputs/<year>-master/fixing_history_*.json (2021-master if absent); give extra files, one per --hist flag (e.g. Jan-Mar 2022 for the
           October-December reports, fetched with src/fetch_history.py) - they are merged, later files win.
  --irs    optional {date: {"pillars": {"1": x, "2": y, ...}, "wibor_6m": z}} PLN IRS closes for horizon dates that have no
           snapshot (e.g. 2022); otherwise the IRS of the snapshot whose market cut-off is the horizon date is used.
  --out    output folder (default data/snapshots/_inputs/2021-MM/) -> hindsight_2021-MM.json (+ hindsight_2021-MM.md with --md)

Method (identical for every month so the coordinator can aggregate):
  * entry = the report's market cut-off C (the prices the report was built on); horizon H = first BondSpot session on or
    after R + 1 month / R + 3 months (h1m / h3m); settlement T+2 on both sides (Polish holidays as in analytics.py);
  * bond total return = (clean_H + accrued_H + coupons paid in between) / (clean_C + accrued_C) - 1, from BondSpot fixings;
    repo cost = the report's funding rate x days / 365; excess = total return - repo;
  * idea types (ideas.json "type"):
      carry       long the listed bonds (equal weights): excess return; yield change = average change
      rv_switch   long the cheap bond, short the rich one: excess = TR(buy) - TR(sell); spread change = change of y(buy) - y(sell)
      asw_long    long the bond, pay fixed PLN IRS of the same maturity: excess = TR - repo + MD x dIRS + (WIBOR 6M - IRS) x h;
                  spread change = change of the asset swap (yield - IRS); needs the IRS at H (snapshot or --irs), else null
      floater     long the WZ line: TR from fixing prices + running coupon x h; DM change from the snapshot at H when present
      linker      long the IZ line vs its nominal neighbour: TR(IZ) adds indexation at the latest CPI y/y known at H (facts of the
                  snapshot at H, else the report's CPI) x h; excess = TR(IZ) - TR(nominal)
      hedged_bund 1Y Bund hedged into PLN vs 1Y POLGB: excess = pickup at entry x h - (1 - h) x (dDE1Y - dPL1Y) (core.json at H)
      sub1y       long the sub-1Y bonds: excess over repo (the report said avoid)
  * verdict: excess > +0.10% -> worked for go/wait ideas, < -0.10% -> failed, else flat; for "avoid" ideas the sign is
    reversed (worked = the avoided position lost more than 0.10% vs repo / vs the alternative).
Hindsight uses data published after the report date by construction: it is never shown inside a report.
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import statistics as st
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from analytics import Bond, add_bdays, add_months  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
FLAT = 0.10  # % excess return inside which an idea is "flat"


def load(p):
    return json.loads(pathlib.Path(p).read_text())


def irs_at(pillars, T):
    pts = sorted((float(k), v) for k, v in pillars.items() if v is not None)
    if T <= pts[0][0]:
        return pts[0][1]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= T <= x1:
            return y0 + (y1 - y0) * (T - x0) / (x1 - x0)
    return pts[-1][1]


class Ctx:
    def __init__(self, snaps, hist, irs_extra):
        self.snaps = snaps
        self.hist = hist
        self.days = sorted(hist)
        self.irs_extra = irs_extra or {}
        self._by_cut = None

    def horizon(self, R, months):
        t = add_months(dt.date.fromisoformat(R), months).isoformat()
        return next((d for d in self.days if d >= t), None)

    def snap_at_cutoff(self, C):
        """Snapshot folder whose market cut-off is C (any year), else None."""
        if self._by_cut is None:
            self._by_cut = {}
            for d in self.snaps.iterdir():
                f = d / "facts.json"
                if d.is_dir() and f.exists() and (d / "analytics.json").exists():
                    self._by_cut.setdefault(load(f).get("market_cutoff"), d)
        return self._by_cut.get(C)

    def fix(self, d, tk):
        x = self.hist.get(d, {}).get(tk)
        return (x[0], x[1]) if x and x[0] is not None else (None, None)


def bond_tr(ctx, b: Bond, C, H):
    """Total return % and yield change bp of a bond from the C fixing to the H fixing."""
    p0, y0 = ctx.fix(C, b.ticker)
    p1, y1 = ctx.fix(H, b.ticker)
    if p0 is None or p1 is None:
        return None
    s0, s1 = add_bdays(dt.date.fromisoformat(C), 2), add_bdays(dt.date.fromisoformat(H), 2)
    if b.maturity <= s1:
        return None
    paid = sum(a for _, d, a in b.flows(s0) if d <= s1)
    d0 = p0 + b.accrued(s0)
    v1 = p1 + b.accrued(s1) + paid
    return dict(tr=(v1 / d0 - 1) * 100, dy_bp=(y1 - y0) * 100 if (y0 is not None and y1 is not None) else None,
                days=(s1 - s0).days, p0=p0, p1=p1, y0=y0, y1=y1)


def verdict(x, status):
    if x is None:
        return None
    if status == "avoid":
        x = -x
    return "worked" if x > FLAT else ("failed" if x < -FLAT else "flat")


def score(ctx, snap, idea, I, months):
    R, C, fund = I["report_date"], I["market_cutoff"], I["funding"]
    H = ctx.horizon(R, months)
    out = dict(date=H)
    if H is None:
        out["note"] = "no BondSpot fixing at the horizon in the history files"
        return out
    static = {b["ticker"]: Bond(b["ticker"], b["isin"], b["coupon"], dt.date.fromisoformat(b["maturity"])) for b in load(snap / "bonds_static.json")["bonds"]}
    A = load(snap / "analytics.json")
    rows = {b["ticker"]: b for b in A["bonds"]}
    s0, s1 = add_bdays(dt.date.fromisoformat(C), 2), add_bdays(dt.date.fromisoformat(H), 2)
    h = (s1 - s0).days / 365.0
    repo = fund * h
    out.update(days=(s1 - s0).days, repo_pct=repo)
    t, ins, st_ = idea["type"], idea["instruments"], idea["status"]
    snapH = ctx.snap_at_cutoff(H)
    ex = None
    if t in ("carry", "sub1y"):
        res = {tk: bond_tr(ctx, static[tk], C, H) for tk in ins if tk in static}
        ok = {k: v for k, v in res.items() if v}
        if ok:
            tr = st.mean(v["tr"] for v in ok.values())
            dys = [v["dy_bp"] for v in ok.values() if v["dy_bp"] is not None]
            ex = tr - repo
            out.update(total_return_pct=tr, yield_change_bp=st.mean(dys) if dys else None,
                       detail={k: dict(tr_pct=round(v["tr"], 3), dy_bp=None if v["dy_bp"] is None else round(v["dy_bp"], 1)) for k, v in ok.items()})
        if len(ok) < len(ins):
            out["missing"] = [k for k in ins if k not in ok]
    elif t == "rv_switch":
        sell, buy = (bond_tr(ctx, static[k], C, H) if k in static else None for k in ins[:2])
        if sell and buy:
            ex = buy["tr"] - sell["tr"]
            out.update(total_return_pct=ex, spread_change_bp=(buy["dy_bp"] - sell["dy_bp"]) if None not in (buy["dy_bp"], sell["dy_bp"]) else None,
                       detail={ins[0]: dict(side="sell", tr_pct=round(sell["tr"], 3), dy_bp=sell["dy_bp"]), ins[1]: dict(side="buy", tr_pct=round(buy["tr"], 3), dy_bp=buy["dy_bp"])})
    elif t == "asw_long":
        tk = ins[0]
        r = bond_tr(ctx, static[tk], C, H) if tk in static else None
        irs0 = A["market_inputs"]["irs"]["pillars"]
        w6 = A["market_inputs"]["money_market"]["wibor_6m"]
        irs1 = (load(snapH / "analytics.json")["market_inputs"]["irs"]["pillars"] if snapH else (ctx.irs_extra.get(H) or {}).get("pillars"))
        if r and irs1:
            T0 = rows[tk]["ttm"]
            i0, i1 = irs_at(irs0, T0), irs_at(irs1, max(T0 - h, 0.5))
            md = rows[tk]["mod"]
            ex = r["tr"] - repo + md * (i1 - i0) + (w6 - i0) * h
            out.update(total_return_pct=r["tr"], yield_change_bp=r["dy_bp"], irs_change_bp=(i1 - i0) * 100,
                       spread_change_bp=(r["dy_bp"] - (i1 - i0) * 100) if r["dy_bp"] is not None else None,
                       detail=dict(irs_source=str(snapH.name) if snapH else "--irs file"))
        elif r:
            out["note"] = "no PLN IRS at the horizon (no snapshot with that cut-off and no --irs file)"
    elif t == "floater":
        tk = ins[0]
        p0, _ = ctx.fix(C, tk)
        p1, _ = ctx.fix(H, tk)
        FL = load(snap / "fl.json") if (snap / "fl.json").exists() else {"floaters": []}
        x0 = next((x for x in FL["floaters"] if x["ticker"] == tk), None)
        p0 = p0 if p0 is not None else (x0 or {}).get("clean")
        if p0 is not None and p1 is not None and x0:
            tr = (p1 - p0 + x0["current_coupon"] * h) / (p0 + x0.get("accrued", 0)) * 100
            ex = tr - repo
            out.update(total_return_pct=tr, price_change=p1 - p0)
            if snapH and (snapH / "fl.json").exists():
                x1 = next((x for x in load(snapH / "fl.json")["floaters"] if x["ticker"] == tk), None)
                if x1:
                    out["dm_change_bp"] = x1["dm_bp"] - x0["dm_bp"]
        else:
            out["note"] = "floater without a BondSpot fixing price at entry or horizon"
    elif t == "linker":
        iz, nom = ins[0], ins[1]
        p0, _ = ctx.fix(C, iz)
        p1, _ = ctx.fix(H, iz)
        FL = load(snap / "fl.json") if (snap / "fl.json").exists() else {"linkers": []}
        lk = next((x for x in FL["linkers"] if x["ticker"] == iz), None)
        n = bond_tr(ctx, static[nom], C, H) if nom in static else None
        if p0 is not None and p1 is not None and lk and n:
            cpi = None
            if snapH:
                cpi = (load(snapH / "facts.json").get("macro", {}).get("cpi") or {}).get("v")
            cpi = cpi if cpi is not None else (load(snap / "facts.json").get("macro", {}).get("cpi") or {}).get("v", 0.0)
            b = Bond(iz, "", lk["real_coupon"], dt.date.fromisoformat(lk["maturity"]))
            paid = sum(a for _, d, a in b.flows(s0) if d <= s1)
            d0 = p0 + b.accrued(s0)
            tr_real = ((p1 + b.accrued(s1) + paid) / d0 - 1) * 100
            tr = tr_real + cpi * h
            ex = tr - n["tr"]
            out.update(total_return_pct=tr, nominal_return_pct=n["tr"], cpi_used=cpi,
                       yield_change_bp=None, detail=dict(real_return_pct=round(tr_real, 3), indexation_pct=round(cpi * h, 3)))
        else:
            out["note"] = "linker or nominal neighbour without a BondSpot fixing price at entry or horizon"
    elif t == "hedged_bund":
        K0 = load(snap / "core.json") if (snap / "core.json").exists() else None
        K1 = load(snapH / "core.json") if snapH and (snapH / "core.json").exists() else None
        if K0 and K1:
            g = lambda K, a: next(x[a] for x in K["grid"] if x["t"] == 1)
            hd = {(x["asset"], x["T"]): x for x in K0["hedged"]}
            pick = hd[("DE", 1)]["PLN"] - hd[("PL", 1)]["local"]
            dde, dpl = g(K1, "DE") - g(K0, "DE"), g(K1, "PL") - g(K0, "PL")
            ex = pick * h - max(1 - h, 0) * (dde - dpl)
            out.update(total_return_pct=ex, spread_change_bp=(dde - dpl) * 100, detail=dict(pickup_entry_pct=round(pick, 3)))
        else:
            out["note"] = "no core.json at the horizon (needs the snapshot whose cut-off is the horizon date)"
    out["excess_return_pct"] = ex
    out["verdict"] = verdict(ex, st_)
    for k, v in list(out.items()):
        if isinstance(v, float):
            out[k] = round(v, 4)
    return out


def main():
    a = sys.argv[1:]
    month = a[0]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    snaps = pathlib.Path(opt("--snaps", ROOT / "data" / "snapshots"))
    hist = {}
    ym = ROOT / "data/snapshots/_inputs" / f"{month[:4]}-master"  # the month's year master, else 2021-master
    hfiles = sorted((ym if ym.exists() else ROOT / "data/snapshots/_inputs/2021-master").glob("fixing_history_*.json")) + [pathlib.Path(a[i + 1]) for i, x in enumerate(a) if x == "--hist"]
    for f in hfiles:
        for d, row in load(f).items():
            hist.setdefault(d, {}).update({k: v for k, v in row.items() if not k.startswith("_")})
    if not hist:
        sys.exit("no fixing history: give --hist")
    ctx = Ctx(snaps, hist, load(opt("--irs")) if opt("--irs") else None)
    out_dir = pathlib.Path(opt("--out", ROOT / "data" / "snapshots" / "_inputs" / month))
    reps = {}
    for d in sorted(snaps.glob(f"{month}-*")):
        if not (d / "ideas.json").exists():
            print("skip (no ideas.json - rebuild with src/build_report.py):", d.name)
            continue
        I = load(d / "ideas.json")
        reps[d.name] = [dict(idea=x["idea"], status=x["status"], type=x["type"], instruments=x["instruments"],
                             h1m=score(ctx, d, x, I, 1), h3m=score(ctx, d, x, I, 3)) for x in I["ideas"]]
    by = {}
    for R, xs in reps.items():
        for x in xs:
            b = by.setdefault(x["type"], dict(n=0, h1m={"worked": 0, "failed": 0, "flat": 0, "n/a": 0, "avg_excess_pct": []},
                                               h3m={"worked": 0, "failed": 0, "flat": 0, "n/a": 0, "avg_excess_pct": []}, statuses={}))
            b["n"] += 1
            b["statuses"][x["status"]] = b["statuses"].get(x["status"], 0) + 1
            for hz in ("h1m", "h3m"):
                v = x[hz].get("verdict")
                b[hz][v or "n/a"] += 1
                if x[hz].get("excess_return_pct") is not None:
                    b[hz]["avg_excess_pct"].append(x[hz]["excess_return_pct"] * (-1 if x["status"] == "avoid" else 1))
    for b in by.values():
        for hz in ("h1m", "h3m"):
            v = b[hz]["avg_excess_pct"]
            b[hz]["avg_excess_pct"] = round(st.mean(v), 4) if v else None
    notes = [f"{len(reps)} reports scored; excess returns in % of the dirty price; 'avoid' ideas are scored with the sign reversed in avg_excess_pct.",
             "Hindsight file: uses data published after each report date; never shown inside a report."]
    na = sorted({x[hz].get("note") for xs in reps.values() for x in xs for hz in ("h1m", "h3m") if x[hz].get("note")})
    notes += [f"n/a cases: {n}" for n in na]
    res = dict(month=month, method=__doc__.split("Method (identical for every month so the coordinator can aggregate):")[1].split("Hindsight uses")[0].strip(),
               reports=reps, summary=dict(by_idea_type=by, notes=notes))
    out_dir.mkdir(parents=True, exist_ok=True)
    p = out_dir / f"hindsight_{month}.json"
    p.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print("wrote", p)
    for k, b in by.items():
        print(f"{k:12} n={b['n']:3d} 1M: {b['h1m']['worked']}W/{b['h1m']['failed']}F/{b['h1m']['flat']}=/{b['h1m']['n/a']}na avg {b['h1m']['avg_excess_pct']} | "
              f"3M: {b['h3m']['worked']}W/{b['h3m']['failed']}F/{b['h3m']['flat']}=/{b['h3m']['n/a']}na avg {b['h3m']['avg_excess_pct']}")
    if "--md" in a:
        L = [f"# Hindsight {month} (generated skeleton: add what the reports said at the time vs what happened, and what was useful)", "",
             "| Idea type | n | 1M worked/failed/flat/n.a. | 1M avg excess % | 3M worked/failed/flat/n.a. | 3M avg excess % |", "|---|---|---|---|---|---|"]
        for k, b in by.items():
            L.append(f"| {k} | {b['n']} | {b['h1m']['worked']}/{b['h1m']['failed']}/{b['h1m']['flat']}/{b['h1m']['n/a']} | {b['h1m']['avg_excess_pct']} | "
                     f"{b['h3m']['worked']}/{b['h3m']['failed']}/{b['h3m']['flat']}/{b['h3m']['n/a']} | {b['h3m']['avg_excess_pct']} |")
        L += ["", "## Reports", ""]
        for R, xs in reps.items():
            L.append(f"- **{R}**: " + "; ".join(f"{x['idea']} [{x['status']}] 1M {x['h1m'].get('verdict') or 'n/a'}, 3M {x['h3m'].get('verdict') or 'n/a'}" for x in xs))
        (out_dir / f"hindsight_{month}.md").write_text("\n".join(L) + "\n")
        print("wrote", out_dir / f"hindsight_{month}.md")


if __name__ == "__main__":
    main()
