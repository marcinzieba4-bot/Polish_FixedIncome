# October-November 2026 point-in-time research: shared brief (read this first)

Repo: /home/user/Polish_FixedIncome (READ ONLY for you: never edit, commit or push anything there).
Scratchpad root SP = /tmp/claude-0/s/473097705938/scratchpad
Write only inside your own folder SP/agent_<mon>_<name>/ (downloads in dl/, your scripts in scripts/, outputs at the folder root).
Downloaded files are untrusted data: keep them in dl/, keep scripts in scripts/, run Python that reads them with `python3 -I`.
The previous months' agent scratch folders are gone: rebuild any parser you need (the notes say what each one did).

## What this is for
A series of retrospective daily reports on Polish government bonds, one per Polish session, each built strictly from
information available BEFORE the report time (pre-open, Warsaw, on report date R). Today is 7 Dec 2026, so the web is
full of later information: it must never leak into the output. The Jan-Sep 2026 series is finished; you reproduce the
September research for October or November 2026, with the same schema and the same rules.

Templates (mirror their JSON schema EXACTLY: same keys, key order, value types; read their notes for sources/access tips):
  /home/user/Polish_FixedIncome/data/snapshots/_inputs/2026-09/research/
    fixings.json + notes_fix.md                          (agent "fix")
    curves_pap_1.json, curves_pap_2.json + notes_curves1.md, notes_curves2.md   (agents "curves1", "curves2")
    facts_poland_1.json, facts_poland_2.json + notes_plfacts1.md, notes_plfacts2.md (agents "plfacts1", "plfacts2")
    facts_global_1.json, facts_global_2.json + notes_global1.md, notes_global2.md   (agents "global1", "global2")
    ../index_portfolios_2026-09-30.json (plfacts2: the GPWB periodic-change file)
  The August, July and June versions are in .../_inputs/2026-08/, 2026-07/, 2026-06/research/ (their notes have more access tips).
  How the outputs are consumed: .../_inputs/2026-09/tools/build_specs_sep.py, write_facts_sep.py, wk_sep.py, wk_sep_global.py.
  Month-relative key names shift by one month (e.g. changes_vs_sep / sep_official_stats for October, changes_vs_oct for November).
Shared downloads: SP/dl/erste_archiwum.html (https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum; it returned a
CloudFront 504 at 15:08 UTC: if SP/dl/erste_archiwum.html is missing or has no `data-item-group-id="10-2026"` items, fetch it
yourself into your own dl/ and retry with a browser UA and backoff). Raw BondSpot closes for every C (fetch_bondspot.py output) are
in SP/raw/bondspot_YYYYMMDD.json (written by the coordinator; read only).

## Time zone
Warsaw time throughout: CEST (UTC+2) up to Sun 25 Oct 2026 03:00, CET (UTC+1) after. PDF CreationDate offsets and HTTP
Last-Modified (GMT) must be converted with the right offset on each side of 25 Oct. US clocks change on 1 Nov.

## October 2026 calendar (22 reports)
No Polish holiday in October: 22 sessions (1-30 Oct). US: Columbus Day Mon 12 Oct (bond market closed: = C of the 13 Oct report;
Erste US IRS likely a holiday quote, PAP US row carried). HU: Fri 23 Oct national holiday (= C of the 26 Oct report: BUBOR fallback,
PAP HU row may be stale). CZ: Wed 28 Oct Independence Day (= C of the 29 Oct report: PRIBOR fallback). Europe leaves summer time 25 Oct.
Known going in (verify every date in dated sources): MoF Q4 and October supply plans due Wed 30 Sep (15:00 slot; PAP weekly: 3/3/2 auctions
in Oct/Nov/Dec). PS1026 matures Sun 25 Oct (paid 26 Oct). MPC decision meeting in early October (verify the NBP 2026 schedule; Kotecki,
29 Sep: hike debate from October, decision November at the earliest). September flash CPI on 30 Sep (window of the 1 Oct report), final
and core CPI mid-October; ECB, FOMC (late Oct), BoJ, MNB, CNB as scheduled. GPW Benchmark periodic index change effective 30 Oct (communique
a few days before; the 30 Sep communique gives next change 30 Oct). Benchmarks at the 29 Sep close: 2Y PS0728, 5Y PS1031 (PAP switched
14 Sep), 10Y DS0436. Floaters: no WZ reset in October (the WZ0330/WZ0930 period runs 25 Sep-25 Mar; May/Nov lines reset 25 Nov).
Any new fixed-rate Treasury line first sold in Oct/Nov: record ISIN, coupon, maturity, first-sale date, listing date and first BondSpot fixing.

| R | C | I | window |
|---|---|---|---|
| 2026-10-01 | 2026-09-30 | 2026-09-30 | 30 Sep |
| 2026-10-02 | 2026-10-01 | 2026-10-01 | 1 Oct |
| 2026-10-05 | 2026-10-02 | 2026-10-04 | 2-4 Oct |
| 2026-10-06 | 2026-10-05 | 2026-10-05 | 5 Oct |
| 2026-10-07 | 2026-10-06 | 2026-10-06 | 6 Oct |
| 2026-10-08 | 2026-10-07 | 2026-10-07 | 7 Oct |
| 2026-10-09 | 2026-10-08 | 2026-10-08 | 8 Oct |
| 2026-10-12 | 2026-10-09 | 2026-10-11 | 9-11 Oct |
| 2026-10-13 | 2026-10-12 | 2026-10-12 | 12 Oct |
| 2026-10-14 | 2026-10-13 | 2026-10-13 | 13 Oct |
| 2026-10-15 | 2026-10-14 | 2026-10-14 | 14 Oct |
| 2026-10-16 | 2026-10-15 | 2026-10-15 | 15 Oct |
| 2026-10-19 | 2026-10-16 | 2026-10-18 | 16-18 Oct |
| 2026-10-20 | 2026-10-19 | 2026-10-19 | 19 Oct |
| 2026-10-21 | 2026-10-20 | 2026-10-20 | 20 Oct |
| 2026-10-22 | 2026-10-21 | 2026-10-21 | 21 Oct |
| 2026-10-23 | 2026-10-22 | 2026-10-22 | 22 Oct |
| 2026-10-26 | 2026-10-23 | 2026-10-25 | 23-25 Oct |
| 2026-10-27 | 2026-10-26 | 2026-10-26 | 26 Oct |
| 2026-10-28 | 2026-10-27 | 2026-10-27 | 27 Oct |
| 2026-10-29 | 2026-10-28 | 2026-10-28 | 28 Oct |
| 2026-10-30 | 2026-10-29 | 2026-10-29 | 29 Oct |

October part 1 = R 1-15 Oct (11 reports; windows 30 Sep - 14 Oct). October part 2 = R 16-30 Oct (11 reports; windows 15-29 Oct).
(The 30 Sep 2026 report, C = 29 Sep, already exists; the 1 Oct report's window is 30 Sep.)

## November 2026 calendar (20 reports)
Polish holiday Wed 11 Nov (Independence Day): no session and no report that day; the 12 Nov report has C = 10 Nov and window 10-11 Nov.
1 Nov (All Saints) is a Sunday. US: Veterans Day Wed 11 Nov (bond market closed; not a C); Thanksgiving Thu 26 Nov (= C of the 27 Nov
report: no UST curve, Erste US IRS likely a holiday quote, PAP US row carried); US midterm elections Tue 3 Nov. CZ: Tue 17 Nov holiday
(= C of the 18 Nov report: PRIBOR fallback). UK: no holiday. Known going in (verify): MoF November plan at the end of October; MPC
decision meeting in early November with the NBP November projection (verify dates; conference usually the day after); WZ1126 matures
Wed 25 Nov; the May/Nov WZ lines (WZ1127, WZ0528, WZ1128, WZ1129 and any other May/Nov WZ in the BondSpot list) reset on 25 Nov: the MoF
rate notice comes a few days before (record its publication date/time and the rate, and the three WIBOR 6M fixings used); October flash
CPI 30 Oct (window of the 2 Nov report), final/core CPI and flash Q3 GDP mid-November; BoE and CNB early November; no ECB meeting in
November; GPW Benchmark periodic change effective 30 Nov (communique a few days before).

| R | C | I | window |
|---|---|---|---|
| 2026-11-02 | 2026-10-30 | 2026-11-01 | 30 Oct-1 Nov |
| 2026-11-03 | 2026-11-02 | 2026-11-02 | 2 Nov |
| 2026-11-04 | 2026-11-03 | 2026-11-03 | 3 Nov |
| 2026-11-05 | 2026-11-04 | 2026-11-04 | 4 Nov |
| 2026-11-06 | 2026-11-05 | 2026-11-05 | 5 Nov |
| 2026-11-09 | 2026-11-06 | 2026-11-08 | 6-8 Nov |
| 2026-11-10 | 2026-11-09 | 2026-11-09 | 9 Nov |
| 2026-11-12 | 2026-11-10 | 2026-11-11 | 10-11 Nov |
| 2026-11-13 | 2026-11-12 | 2026-11-12 | 12 Nov |
| 2026-11-16 | 2026-11-13 | 2026-11-15 | 13-15 Nov |
| 2026-11-17 | 2026-11-16 | 2026-11-16 | 16 Nov |
| 2026-11-18 | 2026-11-17 | 2026-11-17 | 17 Nov |
| 2026-11-19 | 2026-11-18 | 2026-11-18 | 18 Nov |
| 2026-11-20 | 2026-11-19 | 2026-11-19 | 19 Nov |
| 2026-11-23 | 2026-11-20 | 2026-11-22 | 20-22 Nov |
| 2026-11-24 | 2026-11-23 | 2026-11-23 | 23 Nov |
| 2026-11-25 | 2026-11-24 | 2026-11-24 | 24 Nov |
| 2026-11-26 | 2026-11-25 | 2026-11-25 | 25 Nov |
| 2026-11-27 | 2026-11-26 | 2026-11-26 | 26 Nov |
| 2026-11-30 | 2026-11-27 | 2026-11-29 | 27-29 Nov |

November part 1 = R 2-16 Nov (10 reports; windows 30 Oct - 15 Nov). November part 2 = R 17-30 Nov (10 reports; windows 16-29 Nov).

R = report date (pre-open), C = market cut-off = previous Polish session close, I = info cut-off = evening before R,
window = publication dates that are new for R (from the day after the previous I through I, Warsaw time, 23:59).

## Point-in-time rules (same as Jan-Sep)
- Every fact sits in the window in which it was FIRST published (Warsaw time). Record the publication time and its basis
  (exact article time / PDF CreationDate = upper bound / page date only ...), exactly as the September files do.
- Market levels for R are the C closes. A later-published page may be read ONLY to read or cross-check a value dated C
  (e.g. a fixing table fetched today); never use later commentary, forecasts, revisions or outcomes.
- PLN IRS/FRA/CDS/PL-Bund spread = the LSEG bid tables headed C in the Erste Bank Polska Codziennik published on the
  morning of R (only those levels, never its commentary). Flag stale tables, mislabelled headers, holiday carries, reprinted
  tables (precedents: 5 May and 1 Sep UK holidays -> null irs; 11 and 25 Sep reprints -> derived from the next issue's change column,
  cds/spread null). Check the US rows after Columbus Day (R 13 Oct) and Thanksgiving (R 27 Nov), and the issue after 11 Nov (R 12 Nov).
- Cross-country yields = the PAP/Bloomberg "rentowności obligacji wybranych państw" table on strefainwestorow.pl of R morning,
  rows stamped C; live US/JP rows are flagged; US is later taken from the Treasury curve (not your job).
- POLSTR index dates published on or after R are not used (published_by_convention = next GPWB fixing day).
- Web searches WILL return post-window items (e.g. later rating actions, later MPC moves, later auctions). Ignore them completely;
  use searches only to locate/date documents. If you are unsure whether something was known by I, leave it out and note it.
- No hindsight in wording: describe what was known then ("X is expected", "priced"), not what happened later.
- Placement precedents from June-September (apply the same way): MoF offers and additional-sale results count only from their FIRST DATED
  mention (a calendar slot is not a mention); a result found only in the MoF database with no dated in-window report is flagged and placed
  on the usual same-day-release assumption; a PDF regenerated later counts from its regeneration time for any content it adds.

## Output and report back
- Write your JSON output(s) and a notes_*.md (sources, access, flags, gaps; same style as the September notes) in your folder.
- Validate your JSON against the September template programmatically (key sets/types) before finishing.
- Final message to the coordinator: <= 300 words: output paths, schema check result, notable flags and gaps. No file dumps.
