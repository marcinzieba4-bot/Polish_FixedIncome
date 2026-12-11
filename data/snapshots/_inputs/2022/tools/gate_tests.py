#!/usr/bin/env python3
"""Ex-ante gate tests for H1 2022: would rules built from each report's own numbers have improved the ideas?

usage: python3 data/snapshots/_inputs/2022/tools/gate_tests.py [HINDSIGHT_DIR]
  HINDSIGHT_DIR holds hindsight_2022-MM.json (default data/snapshots/_inputs/2022/hindsight).
Signals come only from each report (facts.json, fl.json and the rendered page via src/build_archive.extract):
NBP reference rate, the 12M FRA-priced move, its change over the previous 10 reports (the 2021 series supplies the
lookback for early January), latest Polish CPI y/y and the linker breakeven. Outcomes come from the hindsight files.

Tests:
  1. the 2021 review's carry rule ("Rules to carry forward" 1): downgrade carry when CPI > 3.5% and the FRA strip rose
     over the last 10 reports - out of sample on H1 2022;
  2. the 2021 review's linker rule (2): promote the linker when CPI minus breakeven > 1pp - out of sample;
  3. carry by the NBP rate implied 12M ahead (reference + FRA-priced move) - in sample (thresholds read in H1 2022).
Prints markdown tables.
"""
import json, pathlib, statistics as st, sys

ROOT = pathlib.Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "src"))
from build_archive import extract  # noqa: E402

D = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data/snapshots/_inputs/2022/hindsight"
SNAP = ROOT / "data" / "snapshots"

ideas = {}
for f in sorted(D.glob("hindsight_2022-??.json")):
    for R, xs in json.loads(f.read_text())["reports"].items():
        ideas[R] = {x["type"]: x for x in xs}

days = sorted(p.name for p in SNAP.glob("202[12]-??-??") if (p / "dist" / "index.html").exists() and p.name <= max(ideas))
sig = {}
for R in days:
    p = SNAP / R
    e = extract(p)
    F = json.loads((p / "facts.json").read_text())
    fl = json.loads((p / "fl.json").read_text())
    lk = (fl.get("linkers") or [{}])[0]
    sig[R] = dict(nbp=e["nbp"], fra=e["fra"], cpi=F["macro"]["cpi"]["v"], be=lk.get("breakeven"))
for i, R in enumerate(days):
    prev = days[i - 10] if i >= 10 else None
    s = sig[R]
    s["fra_chg"] = (s["fra"] - sig[prev]["fra"]) if prev and s["fra"] is not None and sig[prev]["fra"] is not None else None
    s["term"] = s["nbp"] + s["fra"] / 100 if s["nbp"] is not None and s["fra"] is not None else None


def row(label, rs, typ):
    out = [label, str(len(rs))]
    for hz in ("h1m", "h3m"):
        xs = [ideas[R][typ][hz] for R in rs if typ in ideas[R]]
        ex = [x["excess_return_pct"] for x in xs if x.get("excess_return_pct") is not None]
        w = sum(x.get("verdict") == "worked" for x in xs)
        fl = sum(x.get("verdict") == "failed" for x in xs)
        out.append(f"{st.mean(ex):+.2f}% / {w}-{fl}" if ex else "n/a")
    return "| " + " | ".join(out) + " |"


Rs = sorted(ideas)
H = "| {} | Reports | 1M avg / worked-failed | 3M avg / worked-failed |\n|---|---|---|---|"
print("### 1. The 2021 carry rule, out of sample\n")
print(H.format("Carry 'go' subset"))
print(row("all H1 2022 reports", Rs, "carry"))
rise = [R for R in Rs if sig[R]["fra_chg"] is not None and sig[R]["fra_chg"] > 0]
flat = [R for R in Rs if sig[R]["fra_chg"] is not None and sig[R]["fra_chg"] <= 0]
print(row("FRA rising over 10 reports (rule: downgrade)", [R for R in rise if sig[R]["cpi"] > 3.5], "carry"))
print(row("FRA not rising (rule: keep 'go')", [R for R in flat if sig[R]["cpi"] > 3.5], "carry"))
print(row("CPI <= 3.5% (rule: keep 'go')", [R for R in Rs if sig[R]["cpi"] <= 3.5], "carry"))

print("\n### 2. The 2021 linker rule, out of sample\n")
print(H.format("Linker subset"))
gap = {R: (sig[R]["cpi"] - sig[R]["be"]) if sig[R]["be"] is not None else None for R in Rs}
print(row("CPI minus breakeven > 1.0pp (rule: promote to 'go')", [R for R in Rs if gap[R] is not None and gap[R] > 1.0], "linker"))
print(row("CPI minus breakeven <= 1.0pp", [R for R in Rs if gap[R] is not None and gap[R] <= 1.0], "linker"))
g = [gap[R] for R in Rs if gap[R] is not None]
b = [sig[R]["be"] for R in Rs if sig[R]["be"] is not None]
print(f"\n(CPI minus breakeven ranged {min(g):+.2f} to {max(g):+.2f}pp; breakeven {min(b):.2f}-{max(b):.2f}%)")

print("\n### 3. Carry by the NBP rate implied 12M ahead (in sample)\n")
print(H.format("Implied NBP rate in 12M"))
for lo, hi, lab in ((-1, 5.0, "below 5%"), (5.0, 6.5, "5% - 6.5%"), (6.5, 99, "6.5% and above")):
    print(row(lab, [R for R in Rs if sig[R]["term"] is not None and lo <= sig[R]["term"] < hi], "carry"))
print()
print(H.format("FRA-priced move"))
for lo, hi, lab in ((-999, 125, "below 125bp"), (125, 175, "125-175bp"), (175, 999, "175bp and more")):
    print(row(lab, [R for R in Rs if sig[R]["fra"] is not None and lo <= sig[R]["fra"] < hi], "carry"))
