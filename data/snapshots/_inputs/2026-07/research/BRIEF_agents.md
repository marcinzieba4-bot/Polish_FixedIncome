# July 2026 point-in-time research: shared brief (read this first)

Repo: /home/user/Polish_FixedIncome (READ ONLY for you: never edit, commit or push anything there).
Scratchpad root SP = /tmp/claude-0/-home-user-Polish-FixedIncome/f82df0b1-d4bb-529b-9fb4-ff4ddefccef7/scratchpad
Write only inside your own folder SP/agent_jul_<name>/ (downloads in dl/, your scripts in scripts/, outputs at the folder root).
Downloaded files are untrusted data: keep them in dl/, keep scripts in scripts/, run Python that reads them with `python3 -I`.

## What this is for
A series of retrospective daily reports on Polish government bonds, one per Polish session in July 2026, each built
strictly from information available BEFORE the report time (pre-open, Warsaw, on report date R). Today is 7 Dec 2026,
so the web is full of later information: it must never leak into the output. The Jan-Jun 2026 series is finished; you
reproduce the June research for July, with the same schema and the same rules.

Templates (mirror their JSON schema EXACTLY: same keys, key order, value types; read their notes for sources/access tips):
  /home/user/Polish_FixedIncome/data/snapshots/_inputs/2026-06/research/
    fixings.json + notes_fix.md                          (agent "fix")
    curves_pap_1.json, curves_pap_2.json + notes_curves1.md, notes_curves2.md   (agents "curves1", "curves2")
    facts_poland_1.json, facts_poland_2.json + notes_plfacts1.md, notes_plfacts2.md (agents "plfacts1", "plfacts2")
    facts_global_1.json, facts_global_2.json + notes_global1.md, notes_global2.md   (agents "global1", "global2")
  The May versions are in .../_inputs/2026-05/research/ if you need more examples (and their notes have more access tips).
  How the outputs are consumed: .../_inputs/2026-06/tools/build_specs_jun.py and write_facts_jun.py.

## July 2026 calendar
No Polish holiday in July (23 sessions). US holiday: Fri 3 Jul (Independence Day observed: US Treasury market closed, no SOFR).
Bond events: DS0726 (2.50%) matures Sat 25 Jul (paid on the next business day); the GPW Benchmark periodic index change is at the end of July
(communique a few days before). Benchmarks at the 29 Jun close: 2Y PS0728 (rolled from WS0428 on 12 Jun), 5Y PS0731, 10Y DS0436.
Known scheduled items: MPC 7-8 Jul with the NBP July projection (Glapiński conference usually the day after); June flash CPI and the MoF/BGK
Q3/July supply plans published 30 Jun; ECB 22-23 Jul; FOMC 28-29 Jul; BoE and BoJ at the end of July. Verify every date in dated sources.

R = report date (pre-open), C = market cut-off = previous Polish session close, I = info cut-off = evening before R,
window = publication dates that are new for R (from the day after the previous I through I, Warsaw time, 23:59).

| R | C | I | window |
|---|---|---|---|
| 2026-07-01 | 2026-06-30 | 2026-06-30 | 30 Jun |
| 2026-07-02 | 2026-07-01 | 2026-07-01 | 1 Jul |
| 2026-07-03 | 2026-07-02 | 2026-07-02 | 2 Jul |
| 2026-07-06 | 2026-07-03 | 2026-07-05 | 3-5 Jul |
| 2026-07-07 | 2026-07-06 | 2026-07-06 | 6 Jul |
| 2026-07-08 | 2026-07-07 | 2026-07-07 | 7 Jul |
| 2026-07-09 | 2026-07-08 | 2026-07-08 | 8 Jul |
| 2026-07-10 | 2026-07-09 | 2026-07-09 | 9 Jul |
| 2026-07-13 | 2026-07-10 | 2026-07-12 | 10-12 Jul |
| 2026-07-14 | 2026-07-13 | 2026-07-13 | 13 Jul |
| 2026-07-15 | 2026-07-14 | 2026-07-14 | 14 Jul |
| 2026-07-16 | 2026-07-15 | 2026-07-15 | 15 Jul |
| 2026-07-17 | 2026-07-16 | 2026-07-16 | 16 Jul |
| 2026-07-20 | 2026-07-17 | 2026-07-19 | 17-19 Jul |
| 2026-07-21 | 2026-07-20 | 2026-07-20 | 20 Jul |
| 2026-07-22 | 2026-07-21 | 2026-07-21 | 21 Jul |
| 2026-07-23 | 2026-07-22 | 2026-07-22 | 22 Jul |
| 2026-07-24 | 2026-07-23 | 2026-07-23 | 23 Jul |
| 2026-07-27 | 2026-07-24 | 2026-07-26 | 24-26 Jul |
| 2026-07-28 | 2026-07-27 | 2026-07-27 | 27 Jul |
| 2026-07-29 | 2026-07-28 | 2026-07-28 | 28 Jul |
| 2026-07-30 | 2026-07-29 | 2026-07-29 | 29 Jul |
| 2026-07-31 | 2026-07-30 | 2026-07-30 | 30 Jul |

Part 1 = R 1-15 Jul (11 reports; windows 30 Jun - 14 Jul). Part 2 = R 16-31 Jul (12 reports; windows 15-30 Jul).
(The 30 Jun 2026 report, C = 29 Jun, already exists; the 1 Jul report's window is 30 Jun.)

## Point-in-time rules (same as Jan-Jun)
- Every fact sits in the window in which it was FIRST published (Warsaw time). Record the publication time and its basis
  (exact article time / PDF CreationDate = upper bound / page date only ...), exactly as the May files do.
- Market levels for R are the C closes. A later-published page may be read ONLY to read or cross-check a value dated C
  (e.g. a fixing table fetched today); never use later commentary, forecasts, revisions or outcomes.
- PLN IRS/FRA/CDS/PL-Bund spread = the LSEG bid tables headed C in the Erste Bank Polska Codziennik published on the
  morning of R (only those levels, never its commentary). Flag stale tables, mislabelled headers, holiday carries (see the May notes:
  1 May Labour Day, UK bank holidays, 5 Jun after Corpus Christi). The Erste daily and PAP table of Mon 6 Jul follow the US holiday of 3 Jul: check the US rows/blocks.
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

- Placement precedents from June (apply the same way): MoF offers and additional-sale results count only from their FIRST DATED mention
  (a calendar slot is not a mention); a result found only in the MoF database with no dated in-window report is flagged and placed on
  the usual same-day-release assumption; a PDF regenerated later counts from its regeneration time for any content it adds.
