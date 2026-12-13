#!/usr/bin/env python3
"""Aggregate the 2021 hindsight files (one per month, from src/hindsight.py) into a year table.

usage: python3 data/snapshots/_inputs/2021/tools/aggregate_hindsight.py [DIR]
  DIR holds hindsight_2021-MM.json (default data/snapshots/_inputs/2021/hindsight).
Writes DIR/hindsight_2021_year.json and prints markdown tables (idea type x month, status accuracy).
Hindsight uses data published after each report date; it is never shown inside a report.
"""
import json, pathlib, statistics as st, sys

ROOT = pathlib.Path(__file__).resolve().parents[5]
D = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data/snapshots/_inputs/2021/hindsight"
HZ = ("h1m", "h3m")


def signed(x, hz):
    v = x[hz].get("excess_return_pct")
    return None if v is None else v * (-1 if x["status"] == "avoid" else 1)


rows = {}          # type -> month -> hz -> list of signed excess / verdicts
status = {}        # status -> hz -> verdict counts
ideas_all = []
for f in sorted(D.glob("hindsight_2021-??.json")):
    m = f.stem.split("_")[1]
    for R, xs in json.loads(f.read_text())["reports"].items():
        for x in xs:
            ideas_all.append((R, x))
            t = rows.setdefault(x["type"], {}).setdefault(m, {hz: {"ex": [], "v": []} for hz in HZ})
            for hz in HZ:
                v = signed(x, hz)
                if v is not None:
                    t[hz]["ex"].append(v)
                t[hz]["v"].append(x[hz].get("verdict") or "n/a")
                s = status.setdefault(x["status"], {h: {} for h in HZ})[hz]
                s[x[hz].get("verdict") or "n/a"] = s.get(x[hz].get("verdict") or "n/a", 0) + 1


def cell(c):
    w, fl = c["v"].count("worked"), c["v"].count("failed")
    a = f"{st.mean(c['ex']):+.2f}" if c["ex"] else "n/a"
    return f"{a} ({w}W/{fl}F)"


months = sorted({m for t in rows.values() for m in t})
out = {"months": months, "by_type": {}, "by_status": status}
L = []
for hz in HZ:
    L += [f"### Average excess return %, {hz[1:].upper()} horizon (worked/failed count; 'avoid' ideas sign-reversed)", "",
          "| Idea type | " + " | ".join(m[5:] for m in months) + " | Year |", "|---|" + "---|" * (len(months) + 1)]
    for t, bym in rows.items():
        allc = {"ex": sum((bym[m][hz]["ex"] for m in bym), []), "v": sum((bym[m][hz]["v"] for m in bym), [])}
        L.append(f"| {t} | " + " | ".join(cell(bym[m][hz]) if m in bym else "" for m in months) + f" | **{cell(allc)}** |")
        out["by_type"].setdefault(t, {})[hz] = {
            "year_avg_excess_pct": round(st.mean(allc["ex"]), 4) if allc["ex"] else None,
            "worked": allc["v"].count("worked"), "failed": allc["v"].count("failed"),
            "flat": allc["v"].count("flat"), "n/a": allc["v"].count("n/a"),
            "by_month": {m: (round(st.mean(bym[m][hz]["ex"]), 4) if bym[m][hz]["ex"] else None) for m in bym}}
    L.append("")
L += ["### Verdicts by the status the report gave", "", "| Status | 1M worked/failed/flat/n.a. | 3M worked/failed/flat/n.a. |", "|---|---|---|"]
for s_, d in status.items():
    L.append(f"| {s_} | " + " | ".join("/".join(str(d[hz].get(k, 0)) for k in ("worked", "failed", "flat", "n/a")) for hz in HZ) + " |")
out["n_reports"] = len({R for R, _ in ideas_all})
out["n_ideas"] = len(ideas_all)
(D / "hindsight_2021_year.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
print("\n".join(L))
