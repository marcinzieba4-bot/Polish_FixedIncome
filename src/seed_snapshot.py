"""Build a COMPLETE point-in-time snapshot for any report date R from a seed spec plus master files.

Usage: python src/seed_snapshot.py SEED_SPEC.json OUT_DIR [RAW_DIR] [--master DIR]

  SEED_SPEC = a normal day spec (the pit_snapshot.py schema: report_date, market_cutoff, info_cutoff, wibor, polstr,
              irs, fra, euribor, pribor, bubor, fx, fpc, pap, policy, facts, ...) plus a "base" block that holds what a
              chained snapshot would inherit from the previous one (facts.json content, market_inputs / core_inputs /
              quasi_inputs / floaters bases). Schema and a worked example: data/snapshots/_inputs/2021-engine/ENGINE_2021.md
              and example_seed_spec.json.
  RAW_DIR   = holds bondspot_<C>.json (fetch_bondspot.py), core_<C>.json (fetch_core_asof.py) and optionally hist.json
              (fetch_history.py). Without hist.json the master fixing history (fixing_history_*.json) is used.
              May also be given as "raw" in the seed spec (path relative to the repository root).
  --master  = master-data folder (default: "master" in the seed spec, else data/snapshots/_inputs/<year of C>-master if it exists,
              else data/snapshots/_inputs/2021-master).

What is selected from the masters, as of the market cut-off C and the information cut-off I:
  bonds_static.json     fixed-rate lines (bonds_master "bonds") already on the BondSpot fixing by C (first_fixing <= C,
                        or on the fixing from the start of the master window) and maturing after C;
  floaters.json         WZ lines alive at C with the coupon period in force at C (period start <= C) and the IZ linkers
                        (floaters_master.json; fallback: base.floaters);
  index_portfolios.json the periodic portfolio file with the latest effective date <= C (index_portfolios_YYYY-MM-DD.json);
                        its communique must be published by I;
  mof_operations.json   every MoF operation dated <= C (published <= I where a "published" time is given);
  quasi_inputs.json     BGK FPC / PFR lines alive at C and listed by C (quasi_master.json; fallback: base.quasi_inputs.fixed);
  facts.json etc.       from base, then the normal day logic of pit_snapshot.py runs on top (market data of C, audit rows).
The month sessions build their entry snapshot with this script, then chain the month with pit_snapshot.py.
"""
from __future__ import annotations

import copy
import datetime as dt
import json
import pathlib
import shutil
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pit_snapshot  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
DEFAULT_MASTER = ROOT / "data" / "snapshots" / "_inputs" / "2021-master"

# audit rows pit_snapshot.py fills automatically each day + the usual hand-written rows (base.facts.audit overrides by name)
_ROWS = [  # the 2026 row set with year-neutral names (base.facts.audit replaces it; day specs update rows by name)
    ("POLGB prices & yields", "Treasury BondSpot Poland closing fixing + session summary"),
    ("Index portfolios", "GPW Benchmark 'Portfele obligacji' / TBSP.Index communique"),
    ("PLN IRS curve", ""), ("WIBOR", "GPW Benchmark (WIBOR/WIBID fixings)"), ("FRA strip", ""),
    ("MoF auctions & switch results", "MoF wholesale-bond database; MoF/PAP communiques"),
    ("MoF plans, supply, financing, cash", "MoF issuance plans and communiques"),
    ("Fixing history (auction study, charts)", "Treasury BondSpot Poland fixing archive"),
    ("NBP rates, MPC comments, MPC schedule", "NBP/MPC communiques"), ("NBP asset purchases", "NBP structural open market operations"),
    ("CPI, core CPI, GDP, NBP projection", "GUS, NBP"), ("Ratings & review calendar", "rating agencies"), ("Bank views", "bank research"),
    ("WZ coupons", "MoF rate notices"), ("Bund curve, UST curve, €STR, SOFR", ""), ("EURIBOR, PRIBOR, BUBOR", ""), ("Cross-country yields", ""),
    ("Central banks (ECB, Fed, BoE, CNB, MNB, NBR), peer CPI", "central-bank and statistics releases"), ("BGK FPC prices & plans", "Catalyst"),
    ("NOT used (unavailable point-in-time)", ""),
]
DEFAULT_AUDIT = [dict(input=n, as_of="–", published="", source=src, note="") for n, src in _ROWS]


def load(p):
    return json.loads(pathlib.Path(p).read_text())


def dump(p, o):
    pathlib.Path(p).write_text(json.dumps(o, indent=1, ensure_ascii=False))


def items(x, key="ticker"):
    """Accept {ticker: {...}} or [{ticker: ...}, ...] and return [(ticker, dict)]."""
    if isinstance(x, dict):
        return [(k, v) for k, v in x.items() if not k.startswith("_")]
    return [(r[key], r) for r in (x or [])]


def first(d, *keys, default=None):
    for k in keys:
        if isinstance(d, dict) and d.get(k) is not None:
            return d[k]
    return default


def day(s):
    """'2021-01-04', '2021-01-04 17:35' or '2021-01-04T17:35' -> '2021-01-04' (None stays None)."""
    return str(s)[:10] if s else None


def outstanding_bn(rec, C):
    for key, scale in (("outstanding_mln", 1000), ("outstanding_bn", 1)):
        o = rec.get(key)
        if isinstance(o, dict):
            ks = [k for k in o if k <= C]
            return round(o[max(ks)] / scale, 2) if ks else None
        if o is not None:
            return round(o / scale, 2)
    return None


# ----------------------------------------------------------------------------------------------- selections
def select_bonds(master, C, base):
    if base.get("bonds_static"):  # explicit list in the seed spec wins
        return base["bonds_static"]
    BM = load(master / "bonds_master.json")
    keep = []
    for b in BM["bonds"] if isinstance(BM, dict) else BM:
        if str(b.get("coupon")) == "FRN" or b["ticker"][:2] not in ("OK", "PS", "DS", "WS"):
            continue
        ff = b.get("first_fixing")
        if b["maturity"] <= C or (ff is not None and ff > C) or (ff is None and not b.get("on_fixing_from_start", True)):
            continue
        keep.append(dict(ticker=b["ticker"], isin=b["isin"], coupon=float(b["coupon"]), maturity=b["maturity"]))
    keep.sort(key=lambda b: b["maturity"])
    return {"_source": (f"Fixed-rate POLGBs on the Treasury BondSpot Poland fixing by {pit_snapshot.dmy(C)} and maturing after it, from "
                        f"{master.name}/bonds_master.json ({(BM.get('_source', '') if isinstance(BM, dict) else '')[:300]})"), "bonds": keep}


def select_index(master, C, I, base):
    if base.get("index_portfolios"):
        p = base["index_portfolios"]
        return load(ROOT / p) if isinstance(p, str) else p
    files = sorted(master.glob("index_portfolios_*.json"))
    cand = []
    for f in files:
        x = load(f)
        if x.get("effective", "9999") <= C:
            cand.append((x["effective"], f.name, x))
    if not cand:
        raise SystemExit(f"no index_portfolios_*.json in {master} with effective <= {C}: give base.index_portfolios (repo path or object), "
                         "e.g. the previous periodic change rebuilt from the next file's changes_vs_* block")
    eff, name, x = max(cand)
    pub = x.get("published") or (x["_source"].get("published") if isinstance(x.get("_source"), dict) else None)
    pub = day(pub)
    if pub and pub > I[:10]:
        raise SystemExit(f"{name}: communique published {pub} after the information cut-off {I}")
    x = copy.deepcopy(x)
    x.setdefault("_selected", f"{name}: periodic change effective {eff} (latest effective <= {C})")
    return x


def select_ops(master, C, I, base):
    if base.get("mof_operations") is not None:
        return base["mof_operations"]
    p = master / "mof_operations_master.json"
    if not p.exists():
        return []
    ops = load(p)
    ops = ops.get("operations", ops) if isinstance(ops, dict) else ops
    keep = [o for o in ops if o["date"] <= C and not (o.get("published") and day(o["published"]) > I[:10])]
    return sorted(keep, key=lambda o: o["date"])


def months_of(mat, rec):
    m = first(rec, "months", "coupon_months")
    if m:
        return list(m)
    mm = int(mat[5:7])
    return sorted({mm, (mm + 6 - 1) % 12 + 1})


def select_floaters(master, C, I, base):
    FB = copy.deepcopy(base.get("floaters", {}))
    out = dict(floaters={}, linkers={}, polstr_basis=None, nz_running=None, basis_note="", cpi_scenarios={"0.0%": 0.0, "2.0%": 2.0, "4.0%": 4.0},
               _sources="")
    out.update({k: v for k, v in FB.items() if k not in ("floaters", "linkers")})
    p = master / "floaters_master.json"
    notes = []
    from analytics import add_bdays
    settle = add_bdays(dt.date.fromisoformat(C), 2).isoformat()
    if p.exists():
        FM = load(p)
        for tk, r in items(FM.get("floaters", FM.get("wz", {}))):
            mat = r["maturity"]
            fs = day(first(r, "first_fixing", "first_sale", "first_issue"))
            if mat <= C or (fs and fs > C):
                continue
            # period in force for the report's settlement (T+2 from C) whose MoF rate notice was published by I
            per = sorted((x for x in r.get("periods", []) if day(first(x, "start", "period_start")) <= settle
                          and (day(first(x, "notice_published", "published")) or "0") <= I[:10]), key=lambda x: day(first(x, "start", "period_start")))
            if not per:
                continue
            cur = per[-1]
            out["floaters"][tk] = dict(maturity=mat, months=months_of(mat, r), coupon=float(first(cur, "coupon", "rate")),
                                       period_start=day(first(cur, "start", "period_start")), outstanding_bn=outstanding_bn(r, C))
            notes.append(f"{tk} {out['floaters'][tk]['coupon']:.2f}% from {out['floaters'][tk]['period_start']}"
                         + (f" (MoF notice {first(cur, 'notice_published', 'published')})" if first(cur, 'notice_published', 'published') else ""))
        for tk, r in items(FM.get("linkers", FM.get("iz", {}))):
            if r["maturity"] <= C:
                continue
            out["linkers"][tk] = dict(maturity=r["maturity"], real_coupon=float(first(r, "real_coupon", "coupon")), outstanding_bn=outstanding_bn(r, C))
        out["_sources"] = (out.get("_sources") or "") + (" " if out.get("_sources") else "") + f"Coupons in force at {pit_snapshot.dmy(C)} from {master.name}/floaters_master.json: " + "; ".join(notes) + "."
    for k in ("floaters", "linkers"):  # base entries complete or override the master
        for tk, v in (FB.get(k) or {}).items():
            out[k].setdefault(tk, {}).update(v)
    for tk in [t for t, v in out["floaters"].items() if v.get("maturity", "9999") <= C]:
        out["floaters"].pop(tk)
    return out, notes


def select_quasi(master, C, I, base):
    QB = copy.deepcopy(base.get("quasi_inputs", {}))
    Q = dict(fixed=[], floaters=[], pfr=[], lede="", takeaways_html=[], sources="")
    Q.update({k: v for k, v in QB.items() if k != "fixed"})
    if QB.get("fixed") is not None:
        Q["fixed"] = QB["fixed"]
        return Q
    p = master / "quasi_master.json"
    if not p.exists():
        return Q
    QM = load(p)
    if isinstance(QM, dict) and "lines" in QM:  # D's 2021 format: one record per line with issues and an outstanding path
        for r in QM["lines"]:
            if not r.get("isin") or r["maturity"] <= C or (day(r.get("first_issue")) or "9999") > C:
                continue  # unlisted placements (no ISIN), matured or not yet issued
            path = [x for x in r.get("outstanding_path") or [] if (day(x.get("published")) or "9999") <= I[:10]]
            out_bn = path[-1]["cum_bn"] if path else None
            iss = [x for x in r.get("issues") or [] if (day(x.get("published")) or "9999") <= I[:10] and x.get("yield_pct") is not None]
            if r.get("coupon_type") == "fixed":
                Q["fixed"].append([r["ticker"], r["isin"], float(r["coupon"]), r["maturity"], out_bn, None, "", iss[-1]["yield_pct"] if iss else None])
            else:
                Q["floaters"].append([r["ticker"], f"{r.get('index', 'floating')} + {r.get('margin') or 0:g}%", r["maturity"], out_bn, None])
        Q["fixed"].sort(key=lambda r: (not r[0].startswith("FPC"), r[3]))
        return Q
    rows = QM.get("fixed", QM.get("bonds", [])) if isinstance(QM, dict) else QM
    for r in rows:
        if isinstance(r, list):  # quasi_inputs row convention
            if r[3] > C:
                Q["fixed"].append([r[0], r[1], r[2], r[3], r[4], None, "", r[7] if len(r) > 7 else None])
            continue
        cpn = r.get("coupon")
        listed = day(first(r, "catalyst_listing", "listing_date", "first_listing", "first_issue", "issue_date"))
        if r["maturity"] <= C or (listed and listed > C) or not isinstance(cpn, (int, float)):
            continue  # floating-rate quasi lines need a price and margin: add them via base.quasi_inputs.floaters
        out_bn = r.get("outstanding_bn")
        if isinstance(out_bn, dict):
            ks = [k for k in out_bn if k <= C]
            out_bn = out_bn[max(ks)] if ks else None
        Q["fixed"].append([r["ticker"], r.get("isin"), float(cpn), r["maturity"], out_bn, None, "", None])
    Q["fixed"].sort(key=lambda r: (not r[0].startswith("FPC"), r[3]))
    return Q


# ----------------------------------------------------------------------------------------------- main
def build(seed_path, out, raw=None, master=None):
    seed = load(seed_path)
    base = seed.get("base", {})
    C, R, I = seed["market_cutoff"], seed["report_date"], seed["info_cutoff"]
    I_full = seed.get("info_cutoff_time", I)
    ym = ROOT / "data" / "snapshots" / "_inputs" / f"{C[:4]}-master"  # default: the master of C's year, else 2021-master
    master = pathlib.Path(master or (ROOT / seed["master"] if seed.get("master") else (ym if (ym / "bonds_master.json").exists() else DEFAULT_MASTER)))
    raw = pathlib.Path(raw or (ROOT / seed["raw"]))
    out = pathlib.Path(out)
    tmp = pathlib.Path(tempfile.mkdtemp(prefix=f"seed_{R}_"))
    try:
        prev, rawd = tmp / "prev", tmp / "raw"
        prev.mkdir(); rawd.mkdir()
        # ---- static files of the synthetic "previous snapshot"
        BS = select_bonds(master, C, base)
        dump(prev / "bonds_static.json", BS)
        IP = select_index(master, C, I_full, base)
        dump(prev / "index_portfolios.json", IP)
        ops = select_ops(master, C, I_full, base)
        dump(prev / "mof_operations.json", ops)
        FL, fl_notes = select_floaters(master, C, I_full, base)
        dump(prev / "floaters.json", FL)
        Q = select_quasi(master, C, I_full, base)
        if (master / "quasi_master.json").exists():
            try:
                Q["_master"] = str(master.resolve().relative_to(ROOT))
            except ValueError:
                Q["_master"] = str(master.resolve())
        dump(prev / "quasi_inputs.json", Q)
        MI = dict(asof=C, policy={}, money_market={}, irs={"pillars": {}}, curve={"front_anchor": {"tau": 0.25, "rate": None, "weight": 0.5}, "source": ""}, macro={})
        for k, v in base.get("market_inputs", {}).items():
            MI[k] = {**MI.get(k, {}), **v} if isinstance(v, dict) and isinstance(MI.get(k), dict) else v
        MI["asof"] = C
        dump(prev / "market_inputs.json", MI)
        CI = dict(money={}, hedge_rates_1y={}, ibor_1y={}, pap_cols={"d6": 0, "m1": 3, "m12": 5}, swap_note="", fx={}, policy={})
        CI.update({k: v for k, v in base.get("core_inputs", {}).items() if k != "hedge_note"})
        dump(prev / "core_inputs.json", CI)
        F = copy.deepcopy(base.get("facts", {}))
        F.setdefault("calendar", {}).setdefault("events", [])
        for k in ("policy", "macro", "core_policy", "core_cpi"):
            F.setdefault(k, {})
        for k in ("core_policy_note", "core_text"):
            F.setdefault(k, "")
        audit = F.get("audit") or copy.deepcopy(DEFAULT_AUDIT)
        have = {a["input"] for a in audit}
        if "Index portfolios" in have and not any(a.get("as_of") not in (None, "", "–") for a in audit if a["input"] == "Index portfolios"):
            a = next(a for a in audit if a["input"] == "Index portfolios")
            ref = IP.get("official_stats_asof") or IP.get("holdings_asof")
            a.update(as_of=f"{pit_snapshot.dmy(IP['effective'])} change" + (f" (holdings {pit_snapshot.dmy(ref)})" if ref else ""),
                     published=" ".join(str(x) for x in (IP.get("published"), IP.get("published_time")) if x),
                     note=f"Indices: {', '.join(v['label'] for v in IP['indices'].values())}. " + (IP.get("_selected", "")))
        if "WZ coupons" in have and fl_notes and not any(a.get("as_of") not in (None, "", "–") for a in audit if a["input"] == "WZ coupons"):
            next(a for a in audit if a["input"] == "WZ coupons").update(as_of=f"coupons in force at {pit_snapshot.dmy(C)}", note="; ".join(fl_notes))
        if "MoF auctions & switch results" in have and ops and not any(a.get("as_of") not in (None, "", "–") for a in audit if a["input"] == "MoF auctions & switch results"):
            last = max(o["date"] for o in ops if o["type"] == "S" and o["op"] in ("AS", "AZ", "SD")) if any(o["type"] == "S" and o["op"] in ("AS", "AZ", "SD") for o in ops) else None
            next(a for a in audit if a["input"] == "MoF auctions & switch results").update(as_of=(f"{pit_snapshot.dmy(last)} operation" if last else ""))
        F["audit"] = audit
        F.update(report_date=R, market_cutoff=C, info_cutoff=I)
        dump(prev / "facts.json", F)
        # ---- raw: hist.json from the raw folder, else the master fixing history
        Cs = C.replace("-", "")
        for n in (f"bondspot_{Cs}.json", f"core_{Cs}.json"):
            if not (raw / n).exists():
                raise SystemExit(f"missing {raw / n}: fetch it (src/fetch_bondspot.py {C} / src/fetch_core_asof.py {C} 2020-08-24)")
            shutil.copy(raw / n, rawd / n)
        if (raw / "hist.json").exists():
            shutil.copy(raw / "hist.json", rawd / "hist.json")
        else:
            hs = sorted(master.glob("fixing_history_*.json"))
            if not hs:
                raise SystemExit(f"no hist.json in {raw} and no fixing_history_*.json in {master}")
            shutil.copy(hs[-1], rawd / "hist.json")
        # ---- day spec without the base block -> the normal day logic
        spec = {k: v for k, v in seed.items() if k not in ("base", "master", "raw", "info_cutoff_time")}
        if base.get("core_inputs", {}).get("hedge_note") and not spec.get("hedge_note"):
            spec["hedge_note"] = base["core_inputs"]["hedge_note"]
        spec.setdefault("fpc", {})
        (tmp / "spec.json").write_text(json.dumps(spec, ensure_ascii=False))
        if out.exists():
            shutil.rmtree(out)
        pit_snapshot.main(prev, out, tmp / "spec.json", rawd)
        man = dict(seed_spec=str(seed_path), master=str(master), report_date=R, market_cutoff=C, info_cutoff=I,
                   bonds_static=[b["ticker"] for b in BS["bonds"]], index_portfolios=IP.get("_selected") or IP.get("effective"),
                   index_keys=list(IP["indices"]), floaters=fl_notes or sorted(FL["floaters"]), linkers=sorted(FL["linkers"]),
                   mof_operations=f"{len(ops)} rows, last {ops[-1]['date'] if ops else None}", quasi=[r[0] for r in Q["fixed"]],
                   built=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"))
        dump(out / "seed_manifest.json", man)
        print("seed:", json.dumps({k: v for k, v in man.items() if k not in ("seed_spec", "built")}, ensure_ascii=False)[:1500])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    m = sys.argv[sys.argv.index("--master") + 1] if "--master" in sys.argv else None
    if m:
        a.remove(m)
    build(a[0], a[1], a[2] if len(a) > 2 else None, m)
