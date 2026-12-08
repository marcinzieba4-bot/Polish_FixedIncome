"""Re-derive master-driven rows of a snapshot as of its own cut-offs (idempotent).

Usage: python src/refresh_master_rows.py SNAP_DIR [SNAP_DIR ...] [--master DIR] [--dry-run]

For each snapshot (facts.json market_cutoff C / info_cutoff I):
  * quasi_inputs.json: BGK FPC / PFR rows from quasi_master.json as of C/I (same rules as seed_snapshot.py: lines with an ISIN,
    first issue <= C, alive at C; outstanding = last outstanding_path amount published by I; last auction yield published by I).
    The price and note columns of rows already in the file are kept (fixed: columns 5-6; floaters: column 4); rows that are not
    in the master are kept unless matured.
  * facts.json audit: "Index portfolios..." as_of follows the snapshot's index_portfolios.json effective date, and "WZ coupons"
    as_of/note follow floaters.json, but only where the row still carries a stale engine-generated value (hand-written text
    from audit_updates is left alone).
pit_snapshot.py applies the same refresh every day for snapshots the 2020-21 master covers (C between 24 Aug 2020 and
31 Dec 2021, or quasi_inputs.json "_master" set); the 2026 series is never touched.
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
DEFAULT_MASTER = ROOT / "data" / "snapshots" / "_inputs" / "2021-master"
MASTER_SPAN = ("2020-08-24", "2021-12-31")


def dmy(d):
    d = dt.date.fromisoformat(d) if isinstance(d, str) else d
    return f"{d.day} {d:%b %Y}"


def master_for(Q, C):
    """Master folder that governs this snapshot's quasi rows, or None (2026 series)."""
    if Q.get("_master"):
        p = pathlib.Path(Q["_master"])
        p = p if p.is_absolute() else ROOT / p
        return p if (p / "quasi_master.json").exists() else None
    if MASTER_SPAN[0] <= C <= MASTER_SPAN[1] and (DEFAULT_MASTER / "quasi_master.json").exists():
        return DEFAULT_MASTER
    return None


def refresh_quasi(Q, master, C, I):
    """Return (new Q, list of changes). Q is not modified."""
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    from seed_snapshot import select_quasi  # lazy: seed_snapshot imports pit_snapshot
    fresh = select_quasi(pathlib.Path(master), C, I if len(I) > 10 else I + " 23:59", {})
    old_f = {r[0]: r for r in Q.get("fixed", [])}
    old_fl = {r[0]: r for r in Q.get("floaters", [])}
    fixed, floaters, changes = [], [], []
    for r in fresh["fixed"]:
        o = old_f.get(r[0])
        if o:
            r[5], r[6] = o[5], o[6]
            if list(o) != list(r):
                changes.append(f"{r[0]} updated (outstanding {o[4]} -> {r[4]}, auction yield {o[7] if len(o) > 7 else None} -> {r[7]})")
        else:
            changes.append(f"{r[0]} enters")
        fixed.append(r)
    for r in fresh["floaters"]:
        o = old_fl.get(r[0])
        if o:
            r[4] = o[4]
            if list(o) != list(r):
                changes.append(f"{r[0]} updated")
        else:
            changes.append(f"{r[0]} enters")
        floaters.append(r)
    known = {r[0] for r in fixed} | {r[0] for r in floaters}
    fixed += [r for t, r in old_f.items() if t not in known and r[3] > C]
    floaters += [r for t, r in old_fl.items() if t not in known and r[2] > C]
    for t, r in old_f.items():
        if t not in known and r[3] <= C:
            changes.append(f"{t} leaves (matured)")
    Q2 = dict(Q, fixed=fixed, floaters=floaters)
    try:
        Q2["_master"] = str(pathlib.Path(master).resolve().relative_to(ROOT))
    except ValueError:
        Q2["_master"] = str(pathlib.Path(master).resolve())
    return Q2, changes


def refresh_audit(F, IP, FL, C):
    """Refresh engine-generated as_of values of the index-portfolio and WZ-coupon audit rows in place; return changes."""
    changes = []
    eff = dmy(IP["effective"]) if IP.get("effective") else None
    for a in F.get("audit", []):
        if a["input"].startswith("Index portfolios") and eff:
            cur = a.get("as_of") or ""
            if cur in ("", "–") or (" change" in cur and eff not in cur):
                ref = IP.get("official_stats_asof") or IP.get("holdings_asof")
                a["as_of"] = f"{eff} change" + (f" (holdings {dmy(ref)})" if ref else "")
                a["published"] = " ".join(str(x) for x in (IP.get("published"), IP.get("published_time")) if x)
                changes.append(f"audit Index portfolios -> {a['as_of']}")
        if a["input"] == "WZ coupons" and FL.get("floaters"):
            cur = a.get("as_of") or ""
            if cur in ("", "–") or (cur.startswith("coupons in force at") and dmy(C) not in cur):
                a["as_of"] = f"coupons in force at {dmy(C)}"
                a["note"] = "; ".join(f"{t} {v['coupon']:.2f}% from {v['period_start']}" for t, v in FL["floaters"].items()
                                      if v.get("coupon") is not None and v.get("maturity", "9999") > C)
                changes.append("audit WZ coupons refreshed")
    return changes


def refresh_snapshot(snap, master=None, dry=False):
    snap = pathlib.Path(snap)
    F = json.loads((snap / "facts.json").read_text())
    C, I = F["market_cutoff"], F["info_cutoff"]
    Q = json.loads((snap / "quasi_inputs.json").read_text())
    m = pathlib.Path(master) if master else master_for(Q, C)
    out = []
    if m:
        Q2, ch = refresh_quasi(Q, m, C, I)
        out += ch
        if Q2 != Q and not dry:
            (snap / "quasi_inputs.json").write_text(json.dumps(Q2, indent=1, ensure_ascii=False))
    IP = json.loads((snap / "index_portfolios.json").read_text())
    FL = json.loads((snap / "floaters.json").read_text())
    ch = refresh_audit(F, IP, FL, C) if m else []
    out += ch
    if ch and not dry:
        (snap / "facts.json").write_text(json.dumps(F, indent=1, ensure_ascii=False))
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    master = a[a.index("--master") + 1] if "--master" in a else None
    dirs = [x for x in a if not x.startswith("--") and x != master]
    for d in dirs:
        ch = refresh_snapshot(d, master, "--dry-run" in a)
        print(pathlib.Path(d).name, "unchanged" if not ch else "; ".join(ch))
