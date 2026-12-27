"""One point-in-time daily report: prepare its inputs, then build, archive and publish it.

    python src/pit_day.py prep R     # R = report date (YYYY-MM-DD), a Warsaw session day
    (fill the day spec by research: see data/snapshots/_inputs/DAILY_RUNBOOK.md)
    python src/pit_day.py build R [--no-publish]

prep
  - C = the previous Warsaw session (market cut-off), I = R - 1 day (information cut-off: the evening before R);
    the previous snapshot P must be the report of the session before R (build any missing day first);
  - raw inputs in dist/work/R/raw (not tracked): BondSpot close of C, core curves to C, fixing history to C;
  - the day spec data/snapshots/_inputs/<YYYY-MM>/specs/R.json, copied from P's spec with the dates moved on, the one-off
    keys dropped (index_portfolios, bonds_static_add, wibor_1y_fallback, pribor_fallback) and a "_refresh" list of the
    keys that must be re-read for C / for the new window. dist/work/R/TODO.md lists them with P's values and sources.
build
  - checks the spec: every "_refresh" key changed from P's spec or explained in "_unchanged" {key: reason};
    WIBOR 1Y / PRIBOR gaps need their labelled fallback;
  - runs pit_snapshot -> analytics -> auction_study -> floaters_linkers -> quasi -> core_compare -> build_report for R,
    rebuilds P's page (its "next" link), rebuilds the archive (committed row cache for reports not built here) and
    publishes R, P and the archive with publish_site.py --no-dashboard (targets from PFI_S3_BUCKET, PFI_S3_PREFIX,
    PFI_CF_DIST; the live dashboard keeps its strategy card), then checks the live pages.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import pathlib
import re
import subprocess
import sys
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
SNAP = ROOT / "data" / "snapshots"
sys.path.insert(0, str(ROOT / "src"))
import strategy_data as sd  # noqa: E402

PY = sys.executable
REFRESH = {  # key -> what to read, and where (details and parsers: DAILY_RUNBOOK.md, _inputs/2026-12/research/notes_*.md)
    "wibor": "WIBOR/WIBID fixings of C (GPW Benchmark delayed page); 1y null from 22 Dec 2026 -> wibor_1y_fallback",
    "polstr": "latest POLSTR index date published by the R-morning report time (published next GPWB fixing day; month-end dip rule)",
    "irs": "PLN IRS pillars 1-10Y, LSEG bid, table headed C in the Erste Bank Polska Codziennik of R (header, src_label, published)",
    "fra": "FRA 1x4 ... 9x12 of C from the same Erste table",
    "cds5y": "Poland CDS 5Y of C (Erste table); null with a note if missing",
    "pl_bund_10y": "PL-Bund 10Y spread of C (Erste table); null with a note if missing",
    "euribor": "EURIBOR 3M/6M/12M of C (EMMI delayed)",
    "pribor": "PRIBOR 3M/6M/1Y of C (CNB year file; 5 working days late -> pribor_fallback)",
    "bubor": "BUBOR 3M/6M/12M of C (MNB)",
    "fx": "NBP table A fixing of C (EUR, USD, CHF, CZK, HUF ...) as in P",
    "fpc": "BGK FPC lines on Catalyst at the C close (close, vol, traded, last_trade_date)",
    "pap": "PAP/Bloomberg 'rentownosci obligacji wybranych panstw' table of R morning on strefainwestorow.pl (rows stamped C; live US/JP rows dropped)",
    "pap_close": "PAP 'Dzien na FX/FI' closing piece of C: 2Y/5Y/10Y quotes and EUR/PLN",
    "new_facts_audit": "window of facts first published after P's info cut-off and by I (23:59 Warsaw)",
    "facts": "policy/macro/calendar/core texts moved on for the new window (backdrop_text: Poland + abroad digest of the window)",
    "audit_updates": "as-of / published / note strings of each audit row for the new window",
    "quasi_lede": "Catalyst quasi-sovereign lede from the C volumes",
    "quasi_takeaways": "quasi takeaways for the new window",
}
ONE_OFF = ("index_portfolios", "bonds_static_add", "wibor_1y_fallback", "pribor_fallback")


def snapshots():
    return sorted(d.name for d in SNAP.iterdir() if re.fullmatch(r"\d{4}-\d\d-\d\d", d.name) and (d / "facts.json").exists())


def session(d: dt.date) -> bool:
    return d.weekday() < 5 and d not in sd.HOL


def prev_session(d: dt.date) -> dt.date:
    d -= dt.timedelta(days=1)
    while not session(d):
        d -= dt.timedelta(days=1)
    return d


def spec_path(R: str) -> pathlib.Path:
    return SNAP / "_inputs" / R[:7] / "specs" / f"{R}.json"


def find_spec(R: str) -> pathlib.Path:
    p = spec_path(R)
    if p.exists():
        return p
    hits = sorted(SNAP.glob(f"_inputs/*/specs/{R}.json"))
    if not hits:
        sys.exit(f"no day spec for {R} under data/snapshots/_inputs/*/specs/")
    return hits[-1]


def dates(R: str):
    r = dt.date.fromisoformat(R)
    if not session(r):
        sys.exit(f"{R} is not a Warsaw session day")
    C = prev_session(r).isoformat()
    I = (r - dt.timedelta(days=1)).isoformat()
    P = max((s for s in snapshots() if s < R), default=None)
    if P != C:  # reports exist for every session, so the report before R is dated C (the session R's report closes on)
        sys.exit(f"the newest snapshot before {R} is {P}, but the {C} report is missing: build the missing day(s) first, oldest first")
    return C, I, P


def run(cmd, log=None):
    r = subprocess.run([PY] + cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if log:
        with open(log, "a") as f:
            f.write("$ " + " ".join(cmd) + "\n" + r.stdout)
    if r.returncode:
        sys.exit(f"{cmd[0]} failed:\n{r.stdout[-3000:]}")
    return r.stdout


def prep(R: str):
    C, I, P = dates(R)
    Cs = C.replace("-", "")
    W = ROOT / "dist" / "work" / R
    raw = W / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    print(f"R {R}  C {C}  I {I}  previous snapshot {P}")
    run(["src/fetch_bondspot.py", C, "--out", str(raw / f"bondspot_{Cs}.json")])
    B = json.loads((raw / f"bondspot_{Cs}.json").read_text())
    if B.get("date") != C or B.get("quotes_date") != C:
        sys.exit(f"BondSpot page for {C} is not that session's close yet (date {B.get('date')}, quotes {B.get('quotes_date')})")
    K0 = json.loads((SNAP / P / "core_rates.json").read_text())
    start = min(K0["ust"])
    run(["src/fetch_core_asof.py", C, start, str(raw / f"core_{Cs}.json")])
    H = json.loads((SNAP / P / "fixing_history.json").read_text())
    (raw / "hist.json").write_text(json.dumps(H))
    for k in range(4):
        run(["src/fetch_history.py", C, C, "--out", str(raw / "hist.json")])
        if C in json.loads((raw / "hist.json").read_text()):
            break
        time.sleep(20 * (k + 1))
    else:
        sys.exit(f"fixing history for {C} could not be fetched")
    # new fixed-rate lines: tickers in the C fixing that the previous snapshot's statics do not know
    known = {b["ticker"] for b in json.loads((SNAP / P / "bonds_static.json").read_text())["bonds"]}
    new = sorted(f["ticker"] for f in B["fixing"] if f["ticker"][:2] in ("OK", "PS", "DS", "WS") and f["ticker"] not in known)
    # the day spec, moved on from P's
    S = json.loads(find_spec(P).read_text())
    prevS = dict(S)
    for k in ONE_OFF + ("_refresh", "_unchanged"):
        S.pop(k, None)
    S.update(report_date=R, market_cutoff=C, info_cutoff=I)
    S["_refresh"] = list(REFRESH)
    out = spec_path(R)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(S, indent=1, ensure_ascii=False))
    lines = [f"# Day spec TODO for the {R} report (C = {C}, I = {I}, previous report {P})", "",
             f"Spec: {out.relative_to(ROOT)} (copied from {P}). Raw inputs: {raw.relative_to(ROOT)}.",
             "Re-read every key below for C / the new window, in the same format as the previous value. A key that truly did",
             'not change goes into "_unchanged": {"key": "reason"}. Then: python src/pit_day.py build ' + R, ""]
    if new:
        lines += [f"NEW FIXED-RATE LINES in the {C} fixing, not in the statics: {', '.join(new)} -> add bonds_static_add "
                  "(isin, coupon, maturity; see the September 2026 PS1031 entry) before building.", ""]
    for k, why in REFRESH.items():
        v = json.dumps(prevS.get(k), ensure_ascii=False)
        lines += [f"## {k}", why, f"previous ({P}): {v[:600]}{' ...' if len(v) > 600 else ''}", ""]
    lines += ["## also check",
              "- mof_ops_add: add the rows of any MoF auction/switch whose result was published in the window (same row format as P's)",
              "- floaters_update: WZ coupon resets once the new period has started; index_portfolios: a GPWB communique that takes",
              "  effect at C (file under _inputs/<month>/); hedge_note: keep or update the hedge sentence",
              "- wibor_1y_fallback / pribor_fallback when those fixings are missing (see the 2026-12-23 spec)"]
    (W / "TODO.md").write_text("\n".join(lines) + "\n")
    print(f"wrote {out.relative_to(ROOT)} and {(W / 'TODO.md').relative_to(ROOT)}" + (f"; NEW LINES: {new}" if new else ""))


def check(R: str, S: dict, P: str):
    prevS = json.loads(find_spec(P).read_text())
    unchanged = S.get("_unchanged", {})
    stale = [k for k in S.get("_refresh", []) if S.get(k) == prevS.get(k) and k not in unchanged]
    errs = []
    if stale:
        errs.append(f"keys not refreshed (identical to {P}'s spec and not in _unchanged): {stale}")
    if S.get("wibor", {}).get("1y") is None and "wibor_1y_fallback" not in S:
        errs.append("wibor.1y is null: add wibor_1y_fallback {value, date, note}")
    if (S.get("pribor") or {}).get("1y") is None and "pribor_fallback" not in S:
        errs.append("pribor.1y is null: add pribor_fallback {3m, 6m, 1y, date, note}")
    for k in ("report_date", "market_cutoff", "info_cutoff"):
        if not S.get(k):
            errs.append(f"{k} missing")
    if errs:
        sys.exit("spec check failed:\n- " + "\n- ".join(errs))


def build(R: str, publish=True):
    C, I, P = dates(R)
    S = json.loads(spec_path(R).read_text())
    assert (S["report_date"], S["market_cutoff"], S["info_cutoff"]) == (R, C, I), (S["report_date"], S["market_cutoff"], S["info_cutoff"])
    check(R, S, P)
    W = ROOT / "dist" / "work" / R
    raw, log = W / "raw", W / "build.log"
    out = SNAP / R
    if out.exists():
        sys.exit(f"{out} exists: remove it to rebuild")
    for cmd in (["src/pit_snapshot.py", str(SNAP / P), str(out), str(spec_path(R)), str(raw)], ["src/analytics.py", C, "--snap", str(out)],
                ["src/auction_study.py", "--snap", str(out)], ["src/floaters_linkers.py", C, "--snap", str(out)],
                ["src/quasi.py", C, "--snap", str(out)], ["src/core_compare.py", C, "--snap", str(out)], ["src/build_report.py", str(out)]):
        run(cmd, log)
    if not (SNAP / P / "dist" / "index.html").exists():
        run(["src/build_report.py", str(SNAP / P)], log)  # P's page gets its "next" link from the archive step
    print(run(["src/build_archive.py"], log).strip().splitlines()[0])
    if not publish:
        print(f"built {out.relative_to(ROOT)}/dist/index.html (not published)")
        return
    if not (os.environ.get("PFI_S3_BUCKET") and os.environ.get("PFI_S3_PREFIX")):
        sys.exit("set PFI_S3_BUCKET, PFI_S3_PREFIX and PFI_CF_DIST to publish")
    print(run(["src/publish_site.py", "--no-dashboard", f"--dates={R},{P}"], log).strip())
    site = os.environ.get("PFI_SITE", "").rstrip("/")
    if site:
        for k in range(6):
            time.sleep(20)
            try:
                page = urllib.request.urlopen(f"{site}/{R}/", timeout=30).read().decode()
                arch = urllib.request.urlopen(f"{site}/archive/", timeout=30).read().decode()
            except Exception as e:  # noqa: BLE001
                print("live check", k + 1, "error", e)
                continue
            if f"report date {R}" in page and f"/polishfi/{R}" in arch:
                print(f"live check {k + 1}: {site}/{R}/ ok; archive lists it")
                return
        sys.exit("live check failed: the new report or its archive row is not served yet")


def main():
    a = sys.argv[1:]
    if len(a) < 2 or a[0] not in ("prep", "build") or not re.fullmatch(r"\d{4}-\d\d-\d\d", a[1]):
        sys.exit(__doc__)
    if a[0] == "prep":
        prep(a[1])
    else:
        build(a[1], publish="--no-publish" not in a)


if __name__ == "__main__":
    main()
