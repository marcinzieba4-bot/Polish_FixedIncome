# June 2022 point-in-time reports (session M06)

21 reports (R 1-30 Jun 2022; no session on Thu 16 Jun, Corpus Christi) in `data/snapshots/2022-06-DD/`. The entry seed (R 31 May 2022,
C 30 May, I 30 May 23:59 CEST) is in `seed/2022-05-31/` and is not published. June is the last month of the H1 2022 series.

## Rebuild
1. Raw files go in SP/jun/raw (not committed; refetch with the commands below):
   - `src/fetch_bondspot.py C --out .../bondspot_YYYYMMDD.json`
   - `cd src && python fetch_core_asof.py C 2020-08-24 .../core_YYYYMMDD.json` (refetch if €STR is empty)
   - `hist.json` = copy of `2022-master/fixing_history_2020-08-24_2022-06-30.json`
2. `tools/write_facts_jun.py` writes the per-day narrative and the seed base, then `tools/build_specs_jun.py` writes the day specs (copied
   to `specs/`), then `tools/make_seed_jun.py` writes `seed/seed_spec_2022-05-31.json` (`master` = `data/snapshots/_inputs/2022-master`).
3. `tools/run_chain_jun.py` builds the seed, then chains the month (pit_snapshot, analytics, auction_study, floaters_linkers, quasi,
   core_compare, build_report).
4. `tools/check_jun.py` runs the engine e2e checks plus a reviewed allow-list for dates after June 2022 that were scheduled or announced by
   the cut-off (MPC 7 Jul, ECB 21 Jul, FOMC 26-27 Jul, BoE 4 Aug, CNB 3 Aug, NBR 6 Jul, June flash CPI 1 Jul, WZ reset 25 Jul, Fitch 22 Jul,
   shield to 31 Oct). 'FWSZ' (banned by the e2e test for 2026 wording) is allowed from R 23 Jun: the plan was first published 22 Jun 2022.
   Result: PASS (seed + 21 reports).

## Research (`research/`, agent outputs in the 2021-12 schemas; read the notes for sources, times, flags)
- `fixings.json` (notes_fix.md): WIBOR/WIBID O/N-1Y (GPW Benchmark scanned 2022 annual table, read by eye; 192/192 WIBOR values match the
  Santander dailies), EURIBOR, PRIBOR, BUBOR, NBP FX, Catalyst FPC/PFR closes for 22 cut-off dates. BUBOR for C 6 Jun = 3 Jun fixing
  (Whit Monday in Hungary). PFR lines did not trade (3 never traded, listed unpriced).
- `curves_pap_1/2.json`: PLN IRS, FRA, CDS and the PL-Bund spread from the Santander Bank Polska daily (Codziennik) archived at erste.pl
  (LSEG/Refinitiv bid, tables headed C); cross-country table = PAP/Bloomberg table on strefainwestorow.pl; pap_close = PAP FX/FI 2Y/5Y/10Y
  benchmarks: PS0424 / PS0527 / DS0432 until the 10 Jun morning piece, OK0724 as 2Y from the 10 Jun afternoon piece (no footnote announces it).
- `facts_poland_1/2.json`, `baseline_poland.json`, `facts_global_1/2.json`, `baseline_global.json`: dated facts, per-R digests, the 30 May baseline.
- Trading Economics answered 403 in this run (the 2021 main global source): global facts use PAP Biznes, Pound Sterling Live, official
  releases and Reuters items via investing.com. Market colour is thinner than in 2021.

## Point-in-time placements and corrections to the brief
- **NBP at entry:** reference 5.25%, lombard 5.75%, deposit 4.75% (5 May +75bp); reserve ratio 3.5%.
- **June MPC:** one-day meeting Wed 8 Jun (not 7-8 Jun): +75bp to 6.00% (lombard 6.50%, deposit 5.50%), PAP 15:35 -> R 9 Jun.
  Glapiński's 9 Jun conference ('gradually approaching the end of the cycle') -> R 10 Jun. Next MPC 7 Jul (2022 schedule).
- **MoF June plan:** first dated mention PAP 31 May 15:03 (the PDF was created 30 May 14:41 but not public) -> R 1 Jun, not the seed.
- **10 Jun switch:** offer 8 Jun -> R 9 Jun (DS1030 added to the plan's lines); result ISBnews 10 Jun 12:08 -> R 13 Jun: 4,419.6m sold
  vs 3,415.0m bought back (net +1.00bn). Rows from the 2022 master.
- **23 Jun sale:** offer PAP 21 Jun 15:07 -> R 22 Jun (3-4bn); result PAP 23 Jun 11:35 -> R 24 Jun: 4,023.5m + 541m additional sale
  (ISBnews misprints the DS0432 additional sale as 21.92m; the totals show 219.2m).
- **Non-market transfers (OB, not auctions):** 1,006.7m to PGG/Tauron (1 Jun) -> R 2 Jun; 5.0bn to BGK (29 Jun) -> R 30 Jun.
- **Index portfolios:** the 31 May TBSP change (OK0724 enters, 17 bonds) is loaded by the R 1 Jun spec. The 30 Jun change (communique
  28 Jun, PDF Last-Modified 18:00; PS0123 leaves, 16 bonds) is quoted in text from R 29 Jun only; it takes effect after the 30 Jun session,
  so no June report uses it.
- **WZ coupons:** no reset in June; May/Nov lines 6.68% from 25 May (notice 20 May), Jan/Jul lines 3.21% to 25 Jul (the July notice is
  dated 20 Jul: not used).
- **WZ1127** has its first BondSpot fixing on 23 Jun and enters the reports from R 24 Jun (master refresh).
- **July/Q3 plans:** published 30 Jun (after every June info cut-off): not used. R 30 Jun says no July plan by the cut-off.
- **MNB:** the brief's '21 Jun' is wrong. The May decision was 31 May (+50bp to 5.90%, MNB press release; global2's carried row dated
  24 May was corrected in `facts_global_2.json`), the June decision 28 Jun (+185bp to 7.75%) -> R 29 Jun. 1W deposit rate 6.75% (2 Jun),
  7.25% (16 Jun).
- **Fed 15 Jun:** +75bp to 1.50-1.75% (vote 10-1, George for 50bp) -> R 16 Jun is no session, so R 17 Jun. ECB ad hoc meeting 15 Jun
  (announced the same morning) -> R 17 Jun. BoE +25bp to 1.25% and SNB +50bp on the 16 Jun holiday -> R 17 Jun. CNB +125bp to 7.00% 22 Jun -> R 23 Jun.
- **16 Jun holiday (R 17 Jun, C 15 Jun):** the 17 Jun Santander daily (uploaded 11:57) has tables headed 16.06.2022: Polish IRS unchanged
  (= 15 Jun); FRA, CDS and the 10Y spread are printed value minus printed change (15 Jun levels). 10 of 11 PAP-table rows already show
  16 Jun closes, so their previous-close column is used. T+2 from C 14 and 15 Jun skips 16 Jun (stated in the specs).
- **US Juneteenth (C 20 Jun):** US closes for R 21 Jun are the 17 Jun values.
- **Ratings:** S&P A- stable (1 Apr), Fitch A- stable (18 Feb), Moody's A2 stable (29 Apr); no June review; Fitch's next review date
  (22 Jul) first appears 29 Jun -> R 30 Jun.
- **CPI wording:** the reports do not say "highest since 1997" (not verified in an in-window source).

## Flags
- **TBSP rule text (look-ahead, fixed):** the master's index_portfolios files said the Regulamin version was 'in force 20 Feb 2022 - 27 Nov 2022'
  (the end date is hindsight). The coordinator fixed it (5acdb43); the seed and all reports were rebuilt after merging.
- Late Santander archive uploads after the 09:00 open on several R (31 May, 14, 15, 17, 21, 22, 23, 27, 29, 30 Jun): the tables are C closes, used as usual.
- Santander data slips: R 1 Jun 10Y spread is a copy of the previous day (null); R 6 Jun prints the 2 Jun NBP fixings (NBP used); R 8 Jun
  tables are headed 06/06 but the rate block is 7 Jun (used), FX session block copied (null).
- Early PAP closing quotes (before 16:00, >= 5bp off the Bloomberg close) on several C; PAP vs Santander EUR/PLN >= 60 pips on several C.
- Kotecki's 13 Jun interview may have appeared online earlier; Sura's 'July 50bp' is first dated only by the 14 Jun Santander daily.
- Autumn 2022 rating dates (other than Fitch 22 Jul) were not established.

## Hindsight
`hindsight_2022-06.json` / `.md`, scored with D's hindsight files (`2022-master/hindsight/`: fixings 1 Jul-14 Oct 2022, PLN IRS by date;
IRS missing 14 Jul, 2 Sep, 16 Sep, 22 Sep). Never shown inside a report. Command (the master history is the default; pass only the hindsight
file after --hist, which takes one file per flag):
`python src/hindsight.py 2022-06 --hist data/snapshots/_inputs/2022-master/hindsight/fixing_history_2022-07-01_2022-10-14.json --irs
data/snapshots/_inputs/2022-master/hindsight/irs_horizons_2022-07_2022-10.json --out data/snapshots/_inputs/2022-06 --md`
Scores: carry 1M 10W/10F, 3M 20W/0F (+1.56%); RV switch 1M 16W/1F, 3M 13W/2F; ASW long (wait) 3M 18W/1F; floater mixed; linker 3M 16W/1F;
hedged Bund not scored (needs later snapshots, coordinator re-run).
