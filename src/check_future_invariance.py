"""Look-ahead test for the 2023-2025 retrospective reports (src/build_retrospective.py).

For every report R (market cutoff C = previous session, information cutoff I = R - 1 day) this
builds a copy of the year's inputs with every record dated after the cutoff removed, rebuilds
report R from that copy alone and compares it with the full-year build. The copy also drops commentary entries
(narrative/) published after 23:59 Warsaw time on the cutoff day. Any difference means
information from after the cutoff reached report R. Exit code 1 if any report differs.

Usage: python src/check_future_invariance.py [YEAR ...] [--out DIR] [--dates R1,R2]
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import narrative  # noqa: E402


def rd(p):
    return json.loads(Path(p).read_text())


def wr(p, obj):
    Path(p).write_text(json.dumps(obj))


def keep(rows, last):
    return [r for r in rows if r.get("published", "0000") <= last]


def truncated_source(src, report, cutoff, info, dst):
    """Copy of the year's inputs as they stood on the morning of the report."""
    shutil.rmtree(dst, ignore_errors=True)
    (dst / "bondspot").mkdir(parents=True)
    for f in (src / "bondspot").iterdir():
        d = f.stem.split("_")[1]
        if f"{d[:4]}-{d[4:6]}-{d[6:]}" <= cutoff:
            os.symlink(f, dst / "bondspot" / f.name)
    sessions = rd(src / "sessions.json")
    sessions["report_market_cutoffs"] = {report: cutoff}
    wr(dst / "sessions.json", sessions)
    bonds = rd(src / "bonds.json")
    bonds["bonds"] = [b for b in bonds["bonds"] if b["first_sale"] <= cutoff]
    wr(dst / "bonds.json", bonds)
    for f in src.glob("events-*.json"):
        wr(dst / f.name, keep(rd(f), info))
    for name in ("auctions.json", "portfolios.json", "rates.json", "ust_vintage.json",
                 "cpi_vintages.json", "catalyst_quasi_terms.json"):
        wr(dst / name, keep(rd(src / name), info))
    plans = rd(src / "auction_plans.json")
    plans["monthly_plans"] = keep(plans["monthly_plans"], info)
    wr(dst / "auction_plans.json", plans)
    policy = rd(src / "policy.json")
    policy["rates"] = [x for x in policy["rates"] if x["date"] <= cutoff]
    wr(dst / "policy.json", policy)
    wr(dst / "fx.json", {k: keep(v, info) for k, v in rd(src / "fx.json").items()})
    linkers = rd(src / "linkers.json")
    linkers["bonds"] = keep(linkers["bonds"], info)
    wr(dst / "linkers.json", linkers)
    wr(dst / "catalyst_quasi.json",
       {k: v for k, v in rd(src / "catalyst_quasi.json").items() if v["published"] <= info and k <= cutoff})
    wz = rd(src / "wz_periods.json")
    for ticker, fl in list(wz["floaters"].items()):
        if fl["first_sale"] > cutoff:
            del wz["floaters"][ticker]
            continue
        fl["periods"] = [p for p in fl["periods"] if p.get("notice_published", "0000") <= info]
        for p in fl["periods"]:
            if "wibor_evidence" in p:
                p["wibor_evidence"] = keep(p["wibor_evidence"], info)
    wr(dst / "wz_periods.json", wz)
    if (src / "narrative").is_dir():
        # commentary entries published after 23:59 Warsaw on the information cutoff day, and calendar entries (or their
        # withdrawal) announced after that day, did not exist yet
        end = narrative.info_end(info)
        (dst / "narrative").mkdir()
        for f in (src / "narrative").glob("*.json"):
            d = rd(f)
            for key in ("items", "states", "cpi"):
                if key in d:
                    d[key] = [x for x in d[key] if narrative.at(x["published"]) <= end]
            if "calendar" in d:
                d["calendar"] = [{k: v for k, v in e.items() if k != "withdrawn" or v <= info}
                                 for e in d["calendar"] if e["announced"] <= info]
            wr(dst / "narrative" / f.name, d)
    if (src / "polstr.json").exists():
        polstr = rd(src / "polstr.json")
        if polstr["terms"]["published"] <= info:
            polstr["observations"] = keep(polstr["observations"], info)
            wr(dst / "polstr.json", polstr)


def build(year, source, out):
    cmd = [sys.executable, str(ROOT / "src/build_retrospective.py"), "--year", year,
           "--source", str(source), "--output", str(out)]
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def audit_json(path):
    data = rd(path)
    if data.get("polstr", "absent") is None:  # no POLSTR file before its terms were published
        del data["polstr"]
    return data


def check_year(year, work, only):
    src = ROOT / "data/snapshots/_inputs" / year
    full = work / year / "full"
    rc, log = build(year, src, full)
    if rc:
        sys.exit(f"{year}: full build failed\n{log}")
    cutoffs = rd(src / "sessions.json")["report_market_cutoffs"]
    reports = [r for r in sorted(cutoffs) if r.startswith(year) and (not only or r in only)]

    def one(report):
        cutoff = cutoffs[report]
        info = (date.fromisoformat(report) - timedelta(days=1)).isoformat()
        source, out = work / year / "src" / report, work / year / "trunc" / report
        truncated_source(src, report, cutoff, info, source)
        rc, log = build(year, source, out)
        shutil.rmtree(source, ignore_errors=True)
        if rc:
            return report, [f"build failed: {log.splitlines()[-1] if log else '?'}"]
        a, b = full / report / "dist", out / report / "dist"
        diffs = [f for f in ("index.html", "archive_row.json") if (a / f).read_text() != (b / f).read_text()]
        if audit_json(a / "model_audit.json") != audit_json(b / "model_audit.json"):
            diffs.append("model_audit.json")
        return report, diffs

    with ThreadPoolExecutor(os.cpu_count() or 2) as ex:
        results = list(ex.map(one, reports))
    bad = [(r, d) for r, d in results if d]
    print(f"{year}: {len(results)} reports, {len(results) - len(bad)} unchanged without later data, {len(bad)} differ")
    for r, d in bad:
        print(f"  {r}: {', '.join(d)}")
    return not bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("years", nargs="*", default=["2023", "2024", "2025"])
    ap.add_argument("--out", type=Path, help="work directory (default: a temporary directory)")
    ap.add_argument("--dates", help="comma-separated report dates to test")
    args = ap.parse_args()
    only = set(args.dates.split(",")) if args.dates else None
    work = args.out or Path(tempfile.mkdtemp(prefix="pit_check_"))
    ok = all([check_year(y, work, only) for y in args.years])
    if not args.out:
        shutil.rmtree(work, ignore_errors=True)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
