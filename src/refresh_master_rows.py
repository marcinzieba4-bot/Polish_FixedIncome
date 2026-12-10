"""Re-derive master-driven rows of a snapshot as of its own cut-offs (idempotent).

Usage: python src/refresh_master_rows.py SNAP_DIR [SNAP_DIR ...] [--master DIR] [--dry-run]

For each snapshot (facts.json market_cutoff C / info_cutoff I):
  * quasi_inputs.json: BGK FPC / PFR rows from quasi_master.json as of C/I (same rules as seed_snapshot.py: lines with an ISIN,
    first issue <= C, alive at C; outstanding = last outstanding_path amount published by I; last auction yield published by I).
    The price and note columns of rows already in the file are kept (fixed: columns 5-6; floaters: column 4); rows that are not
    in the master are kept unless matured.
  * floaters.json: WZ lines alive with first fixing <= C, coupon period in force (start <= T+2, MoF notice published by I),
    IZ linkers; matured lines dropped (seed_snapshot rules); other keys (cpi_scenarios ...) kept.
  * bonds_static.json: fixed-rate lines on the BondSpot fixing by C and alive at C (bonds_static_add extras kept while alive).
  * facts.json audit: "Index portfolios..." as_of follows the snapshot's index_portfolios.json effective date, and "WZ coupons"
    as_of/note follow floaters.json, but only where the row still carries a stale engine-generated value (hand-written text
    from audit_updates is left alone).
pit_snapshot.py applies the same refresh every day for snapshots a year master covers (MASTERS below: 2021-master for C between
24 Aug 2020 and 31 Dec 2021, 2022-master for C in 2022; or quasi_inputs.json "_master" set); the 2026 series is never touched.
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
_IN = ROOT / "data" / "snapshots" / "_inputs"
# year masters: (first C, last C, folder). A snapshot whose C falls in a span is refreshed from that folder; a "_master" that names
# one of these folders but does not cover C (a chain crossing a year end, e.g. 30 Dec 2021 -> 3 Jan 2022) hands over to the one that does.
MASTERS = (("2020-08-24", "2021-12-31", _IN / "2021-master"), ("2022-01-01", "2022-12-31", _IN / "2022-master"))
DEFAULT_MASTER = MASTERS[0][2]
MASTER_SPAN = MASTERS[0][:2]


def registered_master(C):
    """Year master whose span covers C and that exists, else None (the 2026 series)."""
    for a, b, p in MASTERS:
        if a <= C <= b and (p / "quasi_master.json").exists():
            return p
    return None


def dmy(d):
    d = dt.date.fromisoformat(d) if isinstance(d, str) else d
    return f"{d.day} {d:%b %Y}"


def master_for(Q, C):
    """Master folder that governs this snapshot's quasi rows, or None (2026 series)."""
    if Q.get("_master"):
        p = pathlib.Path(Q["_master"])
        p = p if p.is_absolute() else ROOT / p
        for a, b, m in MASTERS:
            if p.resolve() == m.resolve() and not a <= C <= b:
                return registered_master(C)
        return p if (p / "quasi_master.json").exists() else None
    return registered_master(C)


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


def refresh_floaters(FL, master, C, I):
    """WZ lines alive with first fixing <= C and the coupon period in force (start <= T+2, notice published by I); IZ linkers;
    matured lines dropped. Lines the master does not know are kept while alive. Returns (new FL, changes)."""
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    from seed_snapshot import select_floaters
    if not (pathlib.Path(master) / "floaters_master.json").exists():
        return FL, []
    fresh, _ = select_floaters(pathlib.Path(master), C, I if len(I) > 10 else I + " 23:59", {})
    FL2, ch = dict(FL), []
    for k in ("floaters", "linkers"):
        old, new = FL.get(k) or {}, dict(fresh[k])
        for t, v in old.items():
            if t not in new and v.get("maturity", "9999") > C:
                new[t] = v
        for t in sorted(set(old) | set(new)):
            if t not in old:
                ch.append(f"{t} enters")
            elif t not in new:
                ch.append(f"{t} leaves")
            elif {x: old[t].get(x) for x in ("coupon", "period_start")} != {x: new[t].get(x) for x in ("coupon", "period_start")}:
                ch.append(f"{t} coupon {old[t].get('coupon')} -> {new[t].get('coupon')}")
        FL2[k] = new
    return FL2, ch


def refresh_bonds(BS, master, C):
    """Fixed-rate lines on the BondSpot fixing by C and alive at C; extra lines (bonds_static_add) kept while alive."""
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    from seed_snapshot import select_bonds
    if not (pathlib.Path(master) / "bonds_master.json").exists():
        return BS, []
    fresh = select_bonds(pathlib.Path(master), C, {})
    have = {b["ticker"] for b in fresh["bonds"]}
    extra = [b for b in BS["bonds"] if b["ticker"] not in have and b["maturity"] > C]
    bonds = sorted(fresh["bonds"] + extra, key=lambda b: b["maturity"])
    old = {b["ticker"] for b in BS["bonds"]}
    new = {b["ticker"] for b in bonds}
    ch = [f"{t} enters" for t in sorted(new - old)] + [f"{t} leaves" for t in sorted(old - new)]
    BS2 = dict(BS, bonds=bonds)
    if ch:
        BS2["_source"] = fresh["_source"]
    return BS2, ch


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
                if (a.get("note") or "").startswith("Indices:"):  # engine-generated note of the seed
                    a["note"] = "Indices: " + ", ".join(v["label"] for v in IP["indices"].values()) + "."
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
    FL = json.loads((snap / "floaters.json").read_text())
    if m:
        Q2, ch = refresh_quasi(Q, m, C, I)
        out += ["quasi: " + x for x in ch]
        if Q2 != Q and not dry:
            (snap / "quasi_inputs.json").write_text(json.dumps(Q2, indent=1, ensure_ascii=False))
        FL2, ch = refresh_floaters(FL, m, C, I)
        out += ["floaters: " + x for x in ch]
        if FL2 != FL and not dry:
            (snap / "floaters.json").write_text(json.dumps(FL2, indent=1, ensure_ascii=False))
        FL = FL2
        BS = json.loads((snap / "bonds_static.json").read_text())
        BS2, ch = refresh_bonds(BS, m, C)
        out += ["bonds: " + x for x in ch]
        if BS2 != BS and not dry:
            (snap / "bonds_static.json").write_text(json.dumps(BS2, indent=1, ensure_ascii=False))
    IP = json.loads((snap / "index_portfolios.json").read_text())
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
