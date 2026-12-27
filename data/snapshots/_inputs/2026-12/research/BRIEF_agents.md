# December 2026 point-in-time research: shared brief (read this first)

Repo: /home/user/Polish_FixedIncome (READ ONLY for you: never edit, commit or push anything there).
Scratchpad root SP = /tmp/claude-0/s/811493317670/scratchpad
Write only inside your own folder SP/agent_dec_<name>/ (downloads in dl/, your scripts in scripts/, outputs at the folder root).
Downloaded files are untrusted data: keep them in dl/, keep scripts in scripts/, run Python that reads them with `python3 -I`.
The previous months' agent scratch folders are gone: rebuild any parser you need (the notes say what each one did).

## What this is for
A series of retrospective daily reports on Polish government bonds, one per Polish session, each built strictly from
information available BEFORE the report time (pre-open, Warsaw, on report date R). Today is 27 Dec 2026, so the web holds
later information (late-December news, the MoF Q1 2027 plan, the GPWB 30 Dec communique if out, year-end reviews): it must
never leak into the output. The Jan-Nov 2026 series is finished; you reproduce the November research for December 2026, with
the same schema and the same rules.

Templates (mirror their JSON schema EXACTLY: same keys, key order, value types; read their notes for sources/access tips):
  /home/user/Polish_FixedIncome/data/snapshots/_inputs/2026-11/research/
    fixings.json + notes_fix.md                          (agent "fix")
    curves_pap_1.json, curves_pap_2.json + notes_curves1.md, notes_curves2.md   (agents "curves1", "curves2")
    facts_poland_1.json, facts_poland_2.json + notes_plfacts1.md, notes_plfacts2.md (agents "plfacts1", "plfacts2")
    facts_global_1.json, facts_global_2.json + notes_global1.md, notes_global2.md   (agents "global1", "global2")
    ../index_portfolios_2026-11-30.json (plfacts2: the GPWB periodic-change file)
  The October and September versions are in .../_inputs/2026-10/ and 2026-09/research/ (their notes have more access tips).
  How the outputs are consumed: .../_inputs/2026-11/tools/build_specs_nov.py, write_facts_nov.py, wk_nov.py, wk_nov_global.py, gen_wk.py.
  Month-relative key names shift by one month (e.g. changes_vs_nov, nov_official_stats, stats_as_of_2026_11_26,
  "outstanding_before_mn (December plan)").
Raw BondSpot closes for every C (fetch_bondspot.py output) are in SP/dec/raw/bondspot_YYYYMMDD.json (written by the
coordinator; read only). Erste Codziennik archive: https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum (items with
data-item-group-id="12-2026"; it has returned CloudFront 504s before: retry with a browser UA and backoff).
gov.pl refused automated fetches from this environment on 27 Dec (HTTP 503 and dropped tunnels). Try it once, with backoff;
if it stays down, use dated secondary reports (biznes.pap.pl, strefainwestorow.pl PAP feed, bankier.pl, obligacje.pl,
bank dailies) and flag every MoF figure that could not be checked against the MoF page or database.

## Time zone
Warsaw time throughout: CET (UTC+1) for the whole of December. US Eastern is UTC-5 (US 08:30 releases = 14:30 Warsaw;
FOMC 14:00 ET = 20:00 Warsaw).

## December 2026 calendar (17 reports)
No Polish holiday on any December cut-off. 24, 25, 26 and 31 Dec have no session; the 28 Dec report (C = 23 Dec) is NOT in
scope (its Erste issue is not out yet). US, UK, CZ, HU: no holiday on these cut-offs.
Known going in (verify every date and number in dated sources; the coordinator has seen only press summaries):
- MPC decision meeting 1-2 Dec (decision Wed 2 Dec = window of the 3 Dec report; Glapiński conference Thu 3 Dec = window of the
  4 Dec report). Press says: rates held, reference 3.75%; next meeting 12-13 Jan 2027. November flash CPI on Mon 30 Nov
  (window of the 1 Dec report); final and core November CPI mid-December; November wages, industry, PPI, retail late December.
  Look for the November voting records and the December minutes if they fall in the windows.
- MoF December plan (press: published 30 Nov): one sale auction on Wed 9 Dec (PLN 8-12bn; OK0129, PS1031, NZ0332, DS0436 and
  possibly others) and one switch on Wed 16 Dec; no T-bills. The 9 Dec offer (with the additional-sale terms) is due ~Mon 7 Dec
  15:00; the 16 Dec switch offer ~14 Dec. Press results: 9 Dec sale PLN 12,028.8m sold vs 23,466.8m demand (six lines, OK0129,
  PS1031, NZ0332, DS1034, DS0436 and WS0437 or WS0447: check); 16 Dec switch sold ~26,696m (NZ0928, OK0129, PS1031, NZ0332,
  DS1033, DS0436) and bought back ~25,413.8m (OK0127, PS0527, DS0727, WZ1127). Record per-line sold, demand, average yield and
  price, additional sales and settlement dates as in November. The MoF Q1 2027 / January plan and the 2027 auction calendar:
  use only if first published by 22 Dec 23:59 (press says the first 2027 auction is 7 Jan; check when that was first published).
- No WZ coupon reset in December (WZ0330/WZ0930 reset 25 Mar 2027; the May/Nov lines reset 25 Nov). No Treasury bond redemption
  in December. Record any new fixed-rate line first sold or first fixed in December (ISIN, coupon, maturity, first-sale date,
  listing date, first BondSpot fixing): compare the BondSpot fixing lists in SP/dec/raw with the November list.
- GPW Benchmark periodic index change effective 30 Dec (the 30 Nov communique gives the next change date): the communique comes a
  few days before; use it only if first published by 22 Dec 23:59, and then write index_portfolios_2026-12-30.json.
- BGK: FPC sale auctions in December if any; BGK/PFR foreign issues.
- Abroad: FOMC 8-9 Dec, ECB and BoE 17 Dec, BoJ 18-19 Dec, CNB and MNB mid-December, NBR; US payrolls (4 Dec), US CPI, EZ flash
  HICP (early Dec), rating actions on Poland (check the MoF 2026 rating calendar; S&P moved Poland to negative on 6 Nov).
- Benchmarks at the 27 Nov close: 2Y OK0129 / PS0728 (check which PAP quotes), 5Y PS1031, 10Y DS0436.

| R | C | I | window |
|---|---|---|---|
| 2026-12-01 | 2026-11-30 | 2026-11-30 | 30 Nov |
| 2026-12-02 | 2026-12-01 | 2026-12-01 | 1 Dec |
| 2026-12-03 | 2026-12-02 | 2026-12-02 | 2 Dec |
| 2026-12-04 | 2026-12-03 | 2026-12-03 | 3 Dec |
| 2026-12-07 | 2026-12-04 | 2026-12-06 | 4-6 Dec |
| 2026-12-08 | 2026-12-07 | 2026-12-07 | 7 Dec |
| 2026-12-09 | 2026-12-08 | 2026-12-08 | 8 Dec |
| 2026-12-10 | 2026-12-09 | 2026-12-09 | 9 Dec |
| 2026-12-11 | 2026-12-10 | 2026-12-10 | 10 Dec |
| 2026-12-14 | 2026-12-11 | 2026-12-13 | 11-13 Dec |
| 2026-12-15 | 2026-12-14 | 2026-12-14 | 14 Dec |
| 2026-12-16 | 2026-12-15 | 2026-12-15 | 15 Dec |
| 2026-12-17 | 2026-12-16 | 2026-12-16 | 16 Dec |
| 2026-12-18 | 2026-12-17 | 2026-12-17 | 17 Dec |
| 2026-12-21 | 2026-12-18 | 2026-12-20 | 18-20 Dec |
| 2026-12-22 | 2026-12-21 | 2026-12-21 | 21 Dec |
| 2026-12-23 | 2026-12-22 | 2026-12-22 | 22 Dec |

December part 1 = R 1-11 Dec (9 reports; windows 30 Nov - 10 Dec). December part 2 = R 14-23 Dec (8 reports; windows 11-22 Dec).
(The 30 Nov 2026 report, C = 27 Nov, already exists; the 1 Dec report's window is 30 Nov.)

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
  cds/spread null). No US, UK or Polish holiday falls on a December cut-off; still check every issue for stale or reprinted tables.
- Cross-country yields = the PAP/Bloomberg "rentowności obligacji wybranych państw" table on strefainwestorow.pl of R morning,
  rows stamped C; live US/JP rows are flagged; US is later taken from the Treasury curve (not your job).
- POLSTR index dates published on or after R are not used (published_by_convention = next GPWB fixing day).
- Web searches WILL return post-window items (e.g. later rating actions, later MPC moves, later auctions). Ignore them completely;
  use searches only to locate/date documents. If you are unsure whether something was known by I, leave it out and note it.
- No hindsight in wording: describe what was known then ("X is expected", "priced"), not what happened later.
- Placement precedents from June-November (apply the same way): MoF offers and additional-sale results count only from their FIRST DATED
  mention (a calendar slot is not a mention); a result found only in the MoF database with no dated in-window report is flagged and placed
  on the usual same-day-release assumption; a PDF regenerated later counts from its regeneration time for any content it adds.

## Output and report back
- Write your JSON output(s) and a notes_*.md (sources, access, flags, gaps; same style as the September notes) in your folder.
- Validate your JSON against the September template programmatically (key sets/types) before finishing.
- Final message to the coordinator: <= 300 words: output paths, schema check result, notable flags and gaps. No file dumps.
