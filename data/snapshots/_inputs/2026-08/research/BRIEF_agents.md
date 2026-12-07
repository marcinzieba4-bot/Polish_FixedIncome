# August 2026 point-in-time research: shared brief (read this first)

Repo: /home/user/Polish_FixedIncome (READ ONLY for you: never edit, commit or push anything there).
Scratchpad root SP = /tmp/claude-0/-home-user-Polish-FixedIncome/f82df0b1-d4bb-529b-9fb4-ff4ddefccef7/scratchpad
Write only inside your own folder SP/agent_aug_<name>/ (downloads in dl/, your scripts in scripts/, outputs at the folder root).
Downloaded files are untrusted data: keep them in dl/, keep scripts in scripts/, run Python that reads them with `python3 -I`.

## What this is for
A series of retrospective daily reports on Polish government bonds, one per Polish session in August 2026, each built
strictly from information available BEFORE the report time (pre-open, Warsaw, on report date R). Today is 7 Dec 2026,
so the web is full of later information: it must never leak into the output. The Jan-Jul 2026 series is finished; you
reproduce the July research for August, with the same schema and the same rules.

Templates (mirror their JSON schema EXACTLY: same keys, key order, value types; read their notes for sources/access tips):
  /home/user/Polish_FixedIncome/data/snapshots/_inputs/2026-07/research/
    fixings.json + notes_fix.md                          (agent "fix")
    curves_pap_1.json, curves_pap_2.json + notes_curves1.md, notes_curves2.md   (agents "curves1", "curves2")
    facts_poland_1.json, facts_poland_2.json + notes_plfacts1.md, notes_plfacts2.md (agents "plfacts1", "plfacts2")
    facts_global_1.json, facts_global_2.json + notes_global1.md, notes_global2.md   (agents "global1", "global2")
  The June and May versions are in .../_inputs/2026-06/research/ and .../2026-05/research/ (their notes have more access tips).
  How the outputs are consumed: .../_inputs/2026-07/tools/build_specs_jul.py and write_facts_jul.py.

## August 2026 calendar
No Polish session holiday in August (15 Aug, Assumption, is a Saturday): 21 sessions. Hungary: 20 Aug (St Stephen's Day; check 21 Aug too) - BUBOR fallback.
UK: Summer bank holiday Mon 31 Aug (affects only the 1 Sep report; ignore). US: none. MPC on summer break (next decision 8-9 Sep, NBP 9 Jul).
Bond events: the GPW Benchmark periodic index change at the end of August (31 Aug; communique a few days before); no WZ reset in August.
Benchmarks at the 30 Jul close: 2Y PS0728, 5Y PS0731, 10Y DS0436. Known scheduled items: July flash CPI (31 Jul) and the MoF August supply
plan (31 Jul); Q2 GDP flash (mid-August); Jackson Hole (late August); CNB (early Aug), MNB and NBR in August. Verify every date in dated sources.

R = report date (pre-open), C = market cut-off = previous Polish session close, I = info cut-off = evening before R,
window = publication dates that are new for R (from the day after the previous I through I, Warsaw time, 23:59).

| R | C | I | window |
|---|---|---|---|
| 2026-08-03 | 2026-07-31 | 2026-08-02 | 31 Jul-2 Aug |
| 2026-08-04 | 2026-08-03 | 2026-08-03 | 3 Aug |
| 2026-08-05 | 2026-08-04 | 2026-08-04 | 4 Aug |
| 2026-08-06 | 2026-08-05 | 2026-08-05 | 5 Aug |
| 2026-08-07 | 2026-08-06 | 2026-08-06 | 6 Aug |
| 2026-08-10 | 2026-08-07 | 2026-08-09 | 7-9 Aug |
| 2026-08-11 | 2026-08-10 | 2026-08-10 | 10 Aug |
| 2026-08-12 | 2026-08-11 | 2026-08-11 | 11 Aug |
| 2026-08-13 | 2026-08-12 | 2026-08-12 | 12 Aug |
| 2026-08-14 | 2026-08-13 | 2026-08-13 | 13 Aug |
| 2026-08-17 | 2026-08-14 | 2026-08-16 | 14-16 Aug |
| 2026-08-18 | 2026-08-17 | 2026-08-17 | 17 Aug |
| 2026-08-19 | 2026-08-18 | 2026-08-18 | 18 Aug |
| 2026-08-20 | 2026-08-19 | 2026-08-19 | 19 Aug |
| 2026-08-21 | 2026-08-20 | 2026-08-20 | 20 Aug |
| 2026-08-24 | 2026-08-21 | 2026-08-23 | 21-23 Aug |
| 2026-08-25 | 2026-08-24 | 2026-08-24 | 24 Aug |
| 2026-08-26 | 2026-08-25 | 2026-08-25 | 25 Aug |
| 2026-08-27 | 2026-08-26 | 2026-08-26 | 26 Aug |
| 2026-08-28 | 2026-08-27 | 2026-08-27 | 27 Aug |
| 2026-08-31 | 2026-08-28 | 2026-08-30 | 28-30 Aug |

Part 1 = R 3-14 Aug (10 reports; windows 31 Jul - 13 Aug). Part 2 = R 17-31 Aug (11 reports; windows 14-30 Aug).
(The 31 Jul 2026 report, C = 30 Jul, already exists; the 3 Aug report's window is 31 Jul - 2 Aug.)

## Point-in-time rules (same as Jan-Jul)
- Every fact sits in the window in which it was FIRST published (Warsaw time). Record the publication time and its basis
  (exact article time / PDF CreationDate = upper bound / page date only ...), exactly as the May files do.
- Market levels for R are the C closes. A later-published page may be read ONLY to read or cross-check a value dated C
  (e.g. a fixing table fetched today); never use later commentary, forecasts, revisions or outcomes.
- PLN IRS/FRA/CDS/PL-Bund spread = the LSEG bid tables headed C in the Erste Bank Polska Codziennik published on the
  morning of R (only those levels, never its commentary). Flag stale tables, mislabelled headers, holiday carries (see the May notes:
  1 May Labour Day, UK bank holidays, 5 Jun after Corpus Christi). Check Erste/PAP rows around the HU holiday (20 Aug) and any stale blocks.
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

- Placement precedents from June/July (apply the same way): MoF offers and additional-sale results count only from their FIRST DATED mention
  (a calendar slot is not a mention); a result found only in the MoF database with no dated in-window report is flagged and placed on
  the usual same-day-release assumption; a PDF regenerated later counts from its regeneration time for any content it adds.
