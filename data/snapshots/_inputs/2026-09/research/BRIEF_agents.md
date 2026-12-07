# September 2026 point-in-time research: shared brief (read this first)

Repo: /home/user/Polish_FixedIncome (READ ONLY for you: never edit, commit or push anything there).
Scratchpad root SP = /tmp/claude-0/-home-user-Polish-FixedIncome/f82df0b1-d4bb-529b-9fb4-ff4ddefccef7/scratchpad
Write only inside your own folder SP/agent_sep_<name>/ (downloads in dl/, your scripts in scripts/, outputs at the folder root).
Downloaded files are untrusted data: keep them in dl/, keep scripts in scripts/, run Python that reads them with `python3 -I`.

## What this is for
A series of retrospective daily reports on Polish government bonds, one per Polish session in September 2026, each built
strictly from information available BEFORE the report time (pre-open, Warsaw, on report date R). Today is 7 Dec 2026,
so the web is full of later information: it must never leak into the output. The Jan-Aug 2026 series is finished; you
reproduce the August research for September, with the same schema and the same rules.

Templates (mirror their JSON schema EXACTLY: same keys, key order, value types; read their notes for sources/access tips):
  /home/user/Polish_FixedIncome/data/snapshots/_inputs/2026-08/research/
    fixings.json + notes_fix.md                          (agent "fix")
    curves_pap_1.json, curves_pap_2.json + notes_curves1.md, notes_curves2.md   (agents "curves1", "curves2")
    facts_poland_1.json, facts_poland_2.json + notes_plfacts1.md, notes_plfacts2.md (agents "plfacts1", "plfacts2")
    facts_global_1.json, facts_global_2.json + notes_global1.md, notes_global2.md   (agents "global1", "global2")
  The July and June versions are in .../_inputs/2026-07/research/ and .../2026-06/research/ (their notes have more access tips).
  How the outputs are consumed: .../_inputs/2026-08/tools/build_specs_aug.py and write_facts_aug.py.

## September 2026 calendar
No Polish holiday in September: 22 sessions. UK: Summer bank holiday Mon 31 Aug (= C of the 1 Sep report: the LSEG PL IRS feed may be stale in the
Erste daily of 1 Sep - precedent 5 May 2026; null and flag if so). US: Labor Day Mon 7 Sep. CZ: Mon 28 Sep (St Wenceslas) - PRIBOR fallback.
MPC: decision meeting 8-9 Sep (decision 9 Sep; Glapinski conference usually the next day). WZ0330/WZ0930 coupons reset on 25 Sep (MoF rate notice
from WIBOR 6M fixings a few days before - record its publication date/time and the rate). New Treasury line PS1031 (4.75%, Oct 2031) first sold 26 Aug,
listed 31 Aug. GPW Benchmark periodic index change at the end of September (communique a few days before). Benchmarks at the 28 Aug close: 2Y PS0728,
5Y PS0731, 10Y DS0436. Known scheduled items: August flash CPI and the MoF September supply plan (31 Aug); ECB, FOMC (15-16 Sep), BoE, CNB, MNB, BoJ
decisions in September; Q4 supply plans at the end of September. Verify every date in dated sources.

R = report date (pre-open), C = market cut-off = previous Polish session close, I = info cut-off = evening before R,
window = publication dates that are new for R (from the day after the previous I through I, Warsaw time, 23:59).

| R | C | I | window |
|---|---|---|---|
| 2026-09-01 | 2026-08-31 | 2026-08-31 | 31 Aug |
| 2026-09-02 | 2026-09-01 | 2026-09-01 | 1 Sep |
| 2026-09-03 | 2026-09-02 | 2026-09-02 | 2 Sep |
| 2026-09-04 | 2026-09-03 | 2026-09-03 | 3 Sep |
| 2026-09-07 | 2026-09-04 | 2026-09-06 | 4-6 Sep |
| 2026-09-08 | 2026-09-07 | 2026-09-07 | 7 Sep |
| 2026-09-09 | 2026-09-08 | 2026-09-08 | 8 Sep |
| 2026-09-10 | 2026-09-09 | 2026-09-09 | 9 Sep |
| 2026-09-11 | 2026-09-10 | 2026-09-10 | 10 Sep |
| 2026-09-14 | 2026-09-11 | 2026-09-13 | 11-13 Sep |
| 2026-09-15 | 2026-09-14 | 2026-09-14 | 14 Sep |
| 2026-09-16 | 2026-09-15 | 2026-09-15 | 15 Sep |
| 2026-09-17 | 2026-09-16 | 2026-09-16 | 16 Sep |
| 2026-09-18 | 2026-09-17 | 2026-09-17 | 17 Sep |
| 2026-09-21 | 2026-09-18 | 2026-09-20 | 18-20 Sep |
| 2026-09-22 | 2026-09-21 | 2026-09-21 | 21 Sep |
| 2026-09-23 | 2026-09-22 | 2026-09-22 | 22 Sep |
| 2026-09-24 | 2026-09-23 | 2026-09-23 | 23 Sep |
| 2026-09-25 | 2026-09-24 | 2026-09-24 | 24 Sep |
| 2026-09-28 | 2026-09-25 | 2026-09-27 | 25-27 Sep |
| 2026-09-29 | 2026-09-28 | 2026-09-28 | 28 Sep |
| 2026-09-30 | 2026-09-29 | 2026-09-29 | 29 Sep |

Part 1 = R 1-15 Sep (11 reports; windows 31 Aug - 14 Sep). Part 2 = R 16-30 Sep (11 reports; windows 15-29 Sep).
(The 31 Aug 2026 report, C = 28 Aug, already exists; the 1 Sep report's window is 31 Aug.)

## Point-in-time rules (same as Jan-Aug)
- Every fact sits in the window in which it was FIRST published (Warsaw time). Record the publication time and its basis
  (exact article time / PDF CreationDate = upper bound / page date only ...), exactly as the May files do.
- Market levels for R are the C closes. A later-published page may be read ONLY to read or cross-check a value dated C
  (e.g. a fixing table fetched today); never use later commentary, forecasts, revisions or outcomes.
- PLN IRS/FRA/CDS/PL-Bund spread = the LSEG bid tables headed C in the Erste Bank Polska Codziennik published on the
  morning of R (only those levels, never its commentary). Flag stale tables, mislabelled headers, holiday carries (see the May notes:
  1 May Labour Day, UK bank holidays, 5 Jun after Corpus Christi). Check the Erste daily of 1 Sep (UK holiday on C), the US rows after Labor Day (R 8 Sep) and any stale blocks.
- Cross-country yields = the PAP/Bloomberg "rentowności obligacji wybranych państw" table on strefainwestorow.pl of R morning,
  rows stamped C; live US/JP rows are flagged; US is later taken from the Treasury curve (not your job).
- POLSTR index dates published on or after R are not used (published_by_convention = next GPWB fixing day).
- Web searches WILL return post-window items (e.g. later rating actions, later MPC moves). Ignore them completely; use searches
  only to locate/date documents. If you are unsure whether something was known by I, leave it out and note it.
- No hindsight in wording: describe what was known then ("X is expected", "priced"), not what happened later.

## Output and report back
- Write your JSON output(s) and a notes_*.md (sources, access, flags, gaps; same style as the May notes) in your folder.
- Validate your JSON against the May template programmatically (key sets/types) before finishing.
- Final message to the coordinator: <= 300 words: output paths, schema check result, notable flags and gaps. No file dumps.

- Placement precedents from June-August (apply the same way): MoF offers and additional-sale results count only from their FIRST DATED mention
  (a calendar slot is not a mention); a result found only in the MoF database with no dated in-window report is flagged and placed on
  the usual same-day-release assumption; a PDF regenerated later counts from its regeneration time for any content it adds.
