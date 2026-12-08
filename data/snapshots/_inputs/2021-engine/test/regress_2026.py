"""2026 regression: rebuild committed 2026 snapshots with two code versions and compare the reports byte by byte.

Usage: python regress_2026.py BASE_ROOT NEW_ROOT OUT R1 [R2 ...]
  BASE_ROOT / NEW_ROOT: folders that contain a src/ tree (e.g. `git worktree` of 78922c2 and of this branch; a plain copy works).
  For each R: copy data/snapshots/R (without dist) to OUT/<base|new>/R, run analytics -> ... -> build_report; when a day spec for R
  exists in _inputs/*/specs, also re-run pit_snapshot.py from the previous committed snapshot (raw = the committed bondspot,
  fixing history and core files) into R_pit and compare its JSON files with the committed ones. Footer timestamps are masked.
"""
import json
import pathlib
import re
import shutil
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[5]
SNAP = REPO / "data/snapshots"
FILES = ["bonds_static.json", "index_portfolios.json", "mof_operations_2025H2.json", "floaters.json", "market_inputs.json", "core_inputs.json",
         "quasi_inputs.json", "facts.json", "core_rates.json", "fixing_history.json"]


def chain(src, S, C):
    for cmd in (["analytics.py", C, "--snap", S], ["auction_study.py", "--snap", S], ["floaters_linkers.py", C, "--snap", S],
                ["quasi.py", C, "--snap", S], ["core_compare.py", C, "--snap", S], ["build_report.py", S]):
        r = subprocess.run([sys.executable, str(src / cmd[0]), *map(str, cmd[1:])], cwd=REPO, capture_output=True, text=True)
        if r.returncode:
            sys.exit(f"{S}: {cmd[0]} failed\n{r.stderr[-3000:]}")
    return re.sub(r"<footer>Generated [^·]*·", "<footer>Generated X ·", (S / "dist/index.html").read_text())


def build(src, out, R, allR):
    S = out / R
    if S.exists():
        shutil.rmtree(S)
    shutil.copytree(SNAP / R, S, ignore=shutil.ignore_patterns("dist"))
    C = json.loads((S / "facts.json").read_text())["market_cutoff"]
    res = {R: chain(src, S, C)}
    specs = list((SNAP / "_inputs").glob(f"*/specs/{R}.json"))
    sp = json.loads(specs[0].read_text()) if specs else {}
    if specs and (not sp.get("index_portfolios") or (REPO / sp["index_portfolios"]).exists()):
        raw = out / f"{R}_raw"
        raw.mkdir(exist_ok=True)
        Cs = C.replace("-", "")
        shutil.copy(SNAP / R / f"bondspot_{Cs}.json", raw)
        shutil.copy(SNAP / R / "fixing_history.json", raw / "hist.json")
        shutil.copy(SNAP / R / "core_rates.json", raw / f"core_{Cs}.json")
        P = out / f"{R}_pit"
        if P.exists():
            shutil.rmtree(P)
        r = subprocess.run([sys.executable, str(src / "pit_snapshot.py"), str(SNAP / allR[allR.index(R) - 1]), str(P), str(specs[0]), str(raw)],
                           cwd=REPO, capture_output=True, text=True)
        if r.returncode:
            sys.exit(f"pit {R} failed\n{r.stderr[-3000:]}")
        res[R + "_pit"] = chain(src, P, C)
        bad = [f for f in FILES if (SNAP / R / f).exists() and json.loads((SNAP / R / f).read_text()) != json.loads((P / f).read_text())]
        if bad:
            print(f"  {R}_pit JSON differs from the committed snapshot: {bad}")
    return res


def main():
    base, new, out = (pathlib.Path(x).resolve() for x in sys.argv[1:4])
    allR = sorted(p.name for p in SNAP.iterdir() if re.fullmatch(r"\d{4}-\d\d-\d\d", p.name))
    n_bad = 0
    for R in sys.argv[4:]:
        a = build(base / "src", out / "base", R, allR)
        b = build(new / "src", out / "new", R, allR)
        for k in a:
            same = a[k] == b.get(k)
            n_bad += not same
            print(k, "identical" if same else "DIFFERENT")
    print("RESULT:", "PASS" if not n_bad else f"{n_bad} difference(s)")
    sys.exit(1 if n_bad else 0)


if __name__ == "__main__":
    main()
