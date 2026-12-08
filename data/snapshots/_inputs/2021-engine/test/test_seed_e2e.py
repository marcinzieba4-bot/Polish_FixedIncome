"""End-to-end engine test for the 2021 series: seed the 30 Dec 2020 report, chain 4 Jan 2021, build both reports, check them.

Usage: python data/snapshots/_inputs/2021-engine/test/test_seed_e2e.py WORKDIR [--master DIR] [--raw DIR]
  WORKDIR  scratch folder (snapshots are written to WORKDIR/2020-12-30 and WORKDIR/2021-01-04; nothing is written in the repo)
  --master master-data folder (default data/snapshots/_inputs/2021-master). Files it lacks (index portfolios, floaters,
           quasi) are completed with PROVISIONAL test files from this script (marked "_provisional"), so the test runs
           before session D is complete; re-run without gaps once D is READY.
  --raw    folder with bondspot_20201229.json, bondspot_20201230.json, core_20201229.json, core_20201230.json; missing files
           are fetched (src/fetch_bondspot.py, src/fetch_core_asof.py) into WORKDIR/raw.
Market values in the specs are the illustrative ones of example_seed_spec.json (the test checks the engine, not the research).
"""
import copy
import json
import pathlib
import re
import shutil
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[5]
SRC = REPO / "src"
HERE = pathlib.Path(__file__).resolve().parent
EXAMPLE = HERE.parent / "example_seed_spec.json"


def run(*cmd):
    r = subprocess.run([sys.executable, *map(str, cmd)], cwd=REPO, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"FAILED: {' '.join(map(str, cmd))}\n{r.stdout[-3000:]}\n{r.stderr[-3000:]}")
    return r.stdout


def provisional_masters(master, work):
    """Copy the master folder and add provisional index / floater / quasi files where the real ones are missing."""
    M = work / "master"
    if M.exists():
        shutil.rmtree(M)
    shutil.copytree(master, M, ignore=shutil.ignore_patterns("research", "tools", "*.pdf"))
    BM = json.loads((M / "bonds_master.json").read_text())
    C = "2020-12-29"
    added = []
    have = [json.loads(f.read_text()) for f in sorted(M.glob("index_portfolios_*.json"))]
    if not any(x.get("effective", "9999") <= C for x in have):
        nxt = min(have, key=lambda x: x["effective"]) if have else None
        if nxt and any(k.startswith("changes_vs_") for k in nxt):
            # previous periodic change rebuilt from the next file: undo its unit changes, re-add leavers (outstanding x 1000)
            ch = next(v for k, v in nxt.items() if k.startswith("changes_vs_"))["TBSP.Index"]
            units = dict(nxt["indices"]["TBSP.Index"]["units"])
            for t in ch.get("enter", []):
                units.pop(t, None)
            for t, u in ch.get("unit_changes", {}).items():
                units[t] = u[list(u)[0]]  # value before the change (first key, e.g. "nov")
            for t in ch.get("leave", []):
                b = next(b for b in BM["bonds"] if b["ticker"] == t)
                units[t] = round(b["outstanding_mln"]["2020-11-30"] * 1000)
            src = "rebuilt from " + nxt["effective"] + " changes block; leavers at MoF outstanding"
        else:
            fixed = [b for b in BM["bonds"] if b["maturity"] > "2021-12-31" and (b.get("first_fixing") or "") <= C]
            units = {b["ticker"]: round(b["outstanding_mln"]["2020-11-30"] * 1000) for b in fixed if b.get("outstanding_mln", {}).get("2020-11-30")}
            src = "units = MoF outstanding at 30 Nov 2020"
        nul = dict(ytm=None, mac_dur=None, mod_dur=None, maturity=None, coupon=None, n=None, value_mln=None)
        IP = {"_provisional": "TEST ONLY (engine session E): " + src + "; not the GPW Benchmark communique",
              "source_url": "", "published": "2020-11-26", "effective": "2020-11-30", "next_rebalance": "2020-12-30", "official_stats_asof": None,
              "indices": {"TBSP.Index": {"label": "TBSP.Index", "rule": "Fixed-rate and zero-coupon POLGBs on Treasury BondSpot Poland (broad market)", "official": dict(nul), "units": units}}}
        (M / "index_portfolios_2020-11-30.json").write_text(json.dumps(IP, indent=1))
        added.append("index_portfolios_2020-11-30.json (" + src + ")")
    if not (M / "floaters_master.json").exists():
        FLM = {"_provisional": "TEST ONLY: coupons are placeholders, not MoF rate notices", "floaters": {}, "linkers": {}}
        for b in BM["floaters_linkers_on_fixing"]:
            if b["ticker"].startswith("WZ"):
                m = int(b["maturity"][5:7])
                last = "2020-11-25" if m in (5, 11) else "2020-07-25"
                FLM["floaters"][b["ticker"]] = {"maturity": b["maturity"], "first_sale": b["first_sale"], "outstanding_mln": b.get("outstanding_mln"),
                                               "periods": [{"start": last, "coupon": 0.27 if m in (5, 11) else 0.29, "notice_published": None}]}
            elif b["ticker"].startswith("IZ"):
                FLM["linkers"][b["ticker"]] = {"maturity": b["maturity"], "real_coupon": float(b["coupon"]), "outstanding_mln": b.get("outstanding_mln")}
        (M / "floaters_master.json").write_text(json.dumps(FLM, indent=1))
        added.append("floaters_master.json")
    if not (M / "quasi_master.json").exists():
        QM = {"_provisional": "TEST ONLY", "fixed": [
            {"ticker": "FPC0630", "isin": "PL0000500278", "coupon": 2.125, "maturity": "2030-06-05", "catalyst_listing": "2020-06-30", "outstanding_bn": None},
            {"ticker": "FPC0733", "isin": "PL0000500294", "coupon": 2.25, "maturity": "2033-07-21", "catalyst_listing": "2020-08-10", "outstanding_bn": None},
            {"ticker": "FPC1140", "isin": "PL0000500302", "coupon": 2.375, "maturity": "2040-11-27", "catalyst_listing": "2021-01-20", "outstanding_bn": None}]}
        (M / "quasi_master.json").write_text(json.dumps(QM, indent=1))
        added.append("quasi_master.json")
    return M, added


def ensure_raw(raw, work):
    R = work / "raw"
    R.mkdir(parents=True, exist_ok=True)
    for C in ("2020-12-29", "2020-12-30"):
        Cs = C.replace("-", "")
        for n in (f"bondspot_{Cs}.json", f"core_{Cs}.json"):
            if raw and (pathlib.Path(raw) / n).exists():
                shutil.copy(pathlib.Path(raw) / n, R / n)
        if not (R / f"bondspot_{Cs}.json").exists():
            run(SRC / "fetch_bondspot.py", C, "--out", (R / f"bondspot_{Cs}.json").relative_to(REPO) if R.is_relative_to(REPO) else pathlib.Path("/") / R)
        if not (R / f"core_{Cs}.json").exists():
            subprocess.run([sys.executable, "fetch_core_asof.py", C, "2020-08-24", str(R / f"core_{Cs}.json")], cwd=SRC, check=True)
        K = json.loads((R / f"core_{Cs}.json").read_text())
        if not K.get("estr"):  # ECB portal outage: the test needs one value (a real run must refetch)
            K["estr"] = {C: -0.56}
            K["_test_note"] = "estr missing in the fetch (ECB data portal outage); test-only placeholder"
            (R / f"core_{Cs}.json").write_text(json.dumps(K))
    return R


def chain(S, C):
    for cmd in (["analytics.py", C, "--snap", S], ["auction_study.py", "--snap", S], ["floaters_linkers.py", C, "--snap", S],
                ["quasi.py", C, "--snap", S], ["core_compare.py", C, "--snap", S], ["build_report.py", S]):
        run(SRC / cmd[0], *cmd[1:])


def check(S, R, C):
    h = (S / "dist" / "index.html").read_text()
    body = re.sub(r"<script.*?</script>", "", h, flags=re.S)
    txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body))
    problems = []
    late = re.compile(r"\b(?:\d{1,2} )?(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\w* 20(?:2[2-9])\b")  # dated text after 2021
    for m in late.finditer(txt):
        problems.append(f"late date '{m.group(0)}': ..." + txt[max(0, m.start() - 80): m.end() + 40])
    for bad in ("POLSTR", "WIRON", "NZ0", "Erste Bank Polska", "FWSZ", "Pekao became", "2025H2"):
        if bad in txt:
            problems.append(f"text contains '{bad}': ..." + txt[max(0, txt.find(bad) - 80): txt.find(bad) + 80])
    A = json.loads((S / "analytics.json").read_text())
    ys = [b["ytm"] for b in A["bonds"]]
    if not (-1 < min(ys) and max(ys) < 3):
        problems.append(f"yields out of range {min(ys)}..{max(ys)}")
    for k, ix in A["indices"].items():
        if not (0 < ix["mod"] < 10):
            problems.append(f"{k} MD {ix['mod']}")
    F = json.loads((S / "facts.json").read_text())
    if (F["report_date"], F["market_cutoff"]) != (R, C):
        problems.append("dates")
    if any(not a.get("as_of") for a in F["audit"] if a["input"] not in ("NOT used (unavailable point-in-time)",)):
        problems.append("audit rows without as_of: " + ", ".join(a["input"] for a in F["audit"] if not a.get("as_of")))
    I = json.loads((S / "ideas.json").read_text())
    print(f"{R}: {len(h) // 1024} KB, {len(A['bonds'])} bonds, yields {min(ys):.2f}..{max(ys):.2f}, funding {A['funding']:.3f}, "
          f"MD {', '.join(f'{k} {v['mod']:.2f}' for k, v in A['indices'].items())}, ideas {[i['type'] + ':' + i['status'] for i in I['ideas']]}")
    for p in problems:
        print("  PROBLEM:", p)
    return problems


def main():
    work = pathlib.Path(sys.argv[1]).resolve()
    master = pathlib.Path(sys.argv[sys.argv.index("--master") + 1]) if "--master" in sys.argv else REPO / "data/snapshots/_inputs/2021-master"
    raw = sys.argv[sys.argv.index("--raw") + 1] if "--raw" in sys.argv else None
    work.mkdir(parents=True, exist_ok=True)
    M, added = provisional_masters(master, work)
    print("master:", M, "| provisional files:", added or "none")
    R = ensure_raw(raw, work)
    seed = json.loads(EXAMPLE.read_text())
    seed.pop("raw"), seed.pop("master")
    (work / "seed_spec.json").write_text(json.dumps(seed, ensure_ascii=False))
    S0 = work / "2020-12-30"
    print(run(SRC / "seed_snapshot.py", work / "seed_spec.json", S0, R, "--master", M).strip()[-600:])
    chain(S0, "2020-12-29")
    # day spec for 4 Jan 2021: the seed spec without the base block, new dates (values illustrative)
    day = {k: copy.deepcopy(v) for k, v in seed.items() if k not in ("base", "info_cutoff_time")}
    day.update(report_date="2021-01-04", market_cutoff="2020-12-30", info_cutoff="2021-01-03", settlement_note="normal T+2")
    day["bubor"]["date"] = "2020-12-30"
    day["irs"]["header"] = "30.12.2020"
    day["new_facts_audit"] = {"input": "New facts 30 Dec 2020 - 3 Jan 2021", "as_of": "30 Dec - 3 Jan", "published": "30 Dec - 3 Jan", "source": "illustrative", "note": ""}
    day["index_portfolios"] = str(next(M.glob("index_portfolios_2020-12-30.json"), M / "index_portfolios_2020-11-30.json"))  # change effective 30 Dec
    (work / "spec_2021-01-04.json").write_text(json.dumps(day, ensure_ascii=False))
    hist = sorted(M.glob("fixing_history_*.json"))
    shutil.copy(hist[-1], R / "hist.json")
    S1 = work / "2021-01-04"
    print(run(SRC / "pit_snapshot.py", S0, S1, work / "spec_2021-01-04.json", R).strip())
    chain(S1, "2020-12-30")
    probs = check(S0, "2020-12-30", "2020-12-29") + check(S1, "2021-01-04", "2020-12-30")
    print("RESULT:", "PASS" if not probs else f"{len(probs)} problem(s)")
    sys.exit(1 if probs else 0)


if __name__ == "__main__":
    main()
