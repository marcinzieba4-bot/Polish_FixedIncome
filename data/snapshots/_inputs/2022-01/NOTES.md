# January 2022 point-in-time reports (session M01)

20 reports (R 3-31 Jan 2022) in `data/snapshots/2022-01-DD/`. No entry seed: the chain starts from the last 2021 report
`data/snapshots/2021-12-30/` (read only, unchanged). The engine reads the 2021 master for R 3 Jan (C 30 Dec 2021) and hands over to
`_inputs/2022-master/` from R 4 Jan (C 3 Jan).

## Rebuild
1. Raw files in SP/jan/raw (not committed; refetch):
   - `src/fetch_bondspot.py C --out .../bondspot_YYYYMMDD.json` for the 20 C dates (30 Dec 2021, 3-28 Jan 2022)
   - `cd src && python fetch_core_asof.py C 2020-08-24 .../core_YYYYMMDD.json`
   - `hist.json` = copy of `2022-master/fixing_history_2020-08-24_2022-06-30.json`
2. `tools/write_facts_jan.py` writes the per-day narrative (SP/jan/facts_days.json), then `tools/build_specs_jan.py` writes `specs/R.json`
   (calendar table embedded from the H1 brief).
3. `tools/run_chain_jan.py` chains the month from 2021-12-30 (pit_snapshot, analytics, auction_study, floaters_linkers, quasi, core_compare, build_report).
4. `tools/check_jan.py`: engine e2e checks + a date check (dated text must be on/before R, or a date scheduled/announced by the cut-off:
   meetings, releases, auctions, coupon resets, index change, T+2 days). Result: PASS (the e2e yield range, set for Jan 2021, is skipped: yields reach ~4.1%).

## Research (`research/`, agent outputs in the December 2021 schemas; read the notes for sources, times, flags)
- `fixings.json` (notes_fix.md): WIBOR/WIBID (GPW Benchmark annual scanned tables, read by eye; 144/144 match the Santander dailies on 18 dates,
  30 Dec and 5 Jan via change columns), EURIBOR, PRIBOR, BUBOR, NBP table A, Catalyst FPC/PFR closes. No WIBOR 9M in 2022.
- `curves_pap_1/2.json` (+ `derived_1230.json`): PLN IRS/FRA/CDS/PL-Bund from the Santander Bank Polska daily (Codziennik) archived at erste.pl; PAP/Bloomberg
  cross-country table (strefainwestorow.pl); pap_close = PAP "Dzień na FX/FI" (DS1023/PS1026/DS0432; PAP switched its 2Y benchmark to PS0424 on 27 Jan,
  so R 28 and 31 Jan key PS0424).
- `facts_poland_1/2.json`, `baseline_poland.json`, `facts_global_1/2.json`, `baseline_global.json`: dated facts, per-R digests, 29 Dec 2021 baselines.

## Point-in-time placements
- **IRS/FRA, R 3 Jan (C 30 Dec):** no Santander table is headed 30.12.2021 (no daily 23 Dec - 3 Jan; the 3 Jan daily heads its tables 31/12/2021).
  30 Dec levels are DERIVED as the 31/12 level minus that daily's change column (+-1bp; 2026-09 precedent), labelled "30.12.2021 (derived)"; CDS 41bp and
  the 10Y spread 388bp likewise. (December's carry of the 22.12 table would be 6 sessions and ~25bp stale.)
- **IRS/FRA, R 7 Jan (C 5 Jan):** no daily on 6 (Epiphany) or 7 Jan and the 10 Jan daily's changes run from 6 Jan: the 4 Jan tables are carried,
  labelled "(carried)"; CDS and spread null. PAP table of 7 Jan carries 6 Jan prints: the 1D column gives the 5 Jan closes.
- **R 3 Jan PAP table:** the 3 Jan edition carries 31 Dec prints, so the 31 Dec edition (06:48, 30 Dec closes) is used.
- **MoF January plan, Q1 plan, 2022 calendar:** first dated PAP 31 Dec 12:03 -> R 3 Jan (plan PDFs created 29 Dec were drafts, not published).
- **Non-market OK0724 taps** (OT0724 3.0bn + OU0724 0.26bn on 30 Dec, OW0724 0.06bn on 31 Dec): master OB rows added at R 3 Jan; not auctions.
- **MPC 4 Jan** +50bp to 2.25% (deposit 1.75%, lombard 2.75%; PAP 16:05) -> R 5 Jan; Glapiński's conference (5 Jan 15:00) -> R 7 Jan;
  next MPC 8 Feb first dated PAP 11 Jan 12:10 -> R 12 Jan ("February" before). Minutes of 8 Dec (7 Jan 14:03) -> R 10 Jan; 4 Jan minutes not in January.
- **CPI:** December flash 8.6% (7 Jan 10:00, cons. 8.3%) -> R 10 Jan; final 8.6% (14 Jan) -> R 17 Jan; core 5.3% (17 Jan 14:00) -> R 18 Jan.
- **13 Jan switch:** offer 11 Jan 11:29 -> R 12 Jan; results 13 Jan 13:19 -> R 14 Jan (master AZ/ZG rows; 4.07bn sold incl. non-competitive vs 3.86bn
  bought back). New line PS0527 (coupon 3.75% derived from the offer's accrued interest, no dated text).
- **27 Jan sale** (first since July 2021): offer PAP 25 Jan 15:02 -> R 26 Jan; results PAP 27 Jan 11:39 + additional sale 275m -> R 28 Jan (master AS/SD rows).
  February plan (31 Jan 15:03) is after the last info cut-off: not used.
- **WZ0124/WZ0126** 3.21% from 25 Jan: MoF notice 20 Jan -> quoted from R 21 Jan; the engine prices the new coupon from R 24 Jan (settlement T+2 = 25 Jan).
- **TBSP:** the 30 Dec 2021 change (published 28 Dec 17:41) is loaded by the R 3 Jan spec (OK0722 out, 15 bonds). The 31 Jan change (PDF 27 Jan, Last-Modified
  17:18; no entries/exits, WS0922 -487k units) is quoted in text from R 28 Jan only; it takes effect after the 31 Jan session (February).
- **Other:** Scope outlook to negative (18 Jan) -> R 19 Jan; Glapiński to Bloomberg (PAP digest 21 Jan 18:38, upper bound) -> R 24 Jan; MNB +50bp to 2.90%
  (25 Jan 14:00) -> R 26 Jan; FOMC (26 Jan 20:00) -> R 27 Jan; NBR +25bp to 2.00% (10 Jan) -> R 11 Jan; HU December CPI placed at R 17 Jan (conservative:
  research sources disagree between 11 and 14 Jan); Russia-Ukraine items only as published in each window.

## Data correction (not news)
- **FPC outstanding steps up at R 4 Jan** (e.g. FPC0725 19.0 -> 21.0bn, FPC0328 14.3 -> 15.6bn): the engine switches to the 2022 master, in which D corrected a
  2021-master omission (same-day additional sales, PLN 6.40bn in total). This is a data correction, not a market event; 2021 reports are not changed.

## Flags
- Santander dailies were uploaded 13-48 min after 09:00 on most days (R 5 Jan PDF created after the open); the tables are C closes and are used.
- R 13 Jan daily is headed "11/01" by mistake (values are 12 Jan levels; EUR/PLN session fields stale, not used).
- Trading Economics returned 403 in January: global facts come from PAP Biznes, Pound Sterling Live and official releases; Fed/ECB/BoE pricing is from dated
  strategist/press quotes (no CME FedWatch).
- ISBnews times from the inwestycje.pl API are already Warsaw time (no +1h, unlike December's page timestamps).
- Gaps: per-line demand/prices of the 13 Jan switch beyond the master; BGK/PFR had no January news; no 4 Jan MPC minutes in January; PFR lines never traded.
- 31 Jan report: repo funding falls back to WIBOR T/N 2.19% (no BondSpot repo trade on 28 Jan).

## Hindsight
`hindsight_2022-01.json` / `.md` (scored with the 2022 master history + hindsight files). Carry 'go' failed at 3M in all 20 reports (2Y 3.4% -> >6% by
April); floaters worked at 1M, failed at 3M; IZ0823 (wait) worked at both horizons. ASW and hedged-Bund items stay null until the coordinator re-runs.
