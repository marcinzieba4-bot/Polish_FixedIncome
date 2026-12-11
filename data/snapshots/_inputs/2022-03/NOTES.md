# March 2022 point-in-time reports (session M03)

23 reports (R 1-31 Mar 2022) in `data/snapshots/2022-03-DD/`. The entry seed (R 28 Feb 2022, C 25 Feb, I 27 Feb 23:59 CET) is in
`seed/2022-02-28/` and is not published. Master: `data/snapshots/_inputs/2022-master` (seed spec `master` key; the engine refreshes bonds,
floaters and quasi rows from it every day). Time zone: CET to 27 Mar, CEST after; US DST from 13 Mar (5h New York gap for C 14-25 Mar).

## Rebuild
1. Raw files in SP/mar/raw (not committed; refetch with `SP/mar/fetch_raw.sh`, which is `src/fetch_bondspot.py C --out .../bondspot_YYYYMMDD.json`
   and `cd src && python fetch_core_asof.py C 2020-08-24 .../core_YYYYMMDD.json` for the 24 C dates 25 Feb-30 Mar);
   `hist.json` = copy of `2022-master/fixing_history_2020-08-24_2022-06-30.json` (pit_snapshot cuts it at C).
2. `tools/write_facts_mar.py` (per-day narrative + seed base) -> `tools/build_specs_mar.py` (day specs, copied to `specs/`) -> `tools/make_seed_mar.py`
   (`seed/seed_spec_2022-02-28.json`).
3. `tools/run_chain_mar.py` builds the seed, then chains the month (pit_snapshot, analytics, auction_study, floaters_linkers, quasi, core_compare, build_report).
4. `tools/check_mar.py`: engine e2e checks. It accepts dates up to the info cut-off, the report date, and the scheduled dates that the day spec itself lists
   (calendar events, next central-bank meetings), plus a short reviewed allow-list. Result: **PASS** (seed + 23 reports).

## Research (`research/`, agent outputs in the 2021-12 schemas; the notes have sources, times, flags)
- `fixings.json` (notes_fix.md): WIBOR/WIBID (GPW Benchmark scanned 2022 PDF; all 192 WIBOR values match the Santander dailies), EURIBOR, PRIBOR,
  BUBOR, NBP table A and Catalyst FPC/PFR closes for 24 C. BUBOR has no fixing on 14-15 Mar (Hungarian holidays), so the 11 Mar fixing is carried.
  No PFR line traded in 2022.
- `curves_pap_1/2.json`: PLN IRS/FRA/PL-Bund 10Y from the Santander Bank Polska daily (Codziennik) archived at erste.pl (groups "02-2022"/"03-2022"),
  tables headed C. Cross-country rows come from the PAP/Bloomberg table on strefainwestorow.pl; `pap_close` from PAP "DZIEŃ NA FX/FI" (2022 benchmarks PS0424 / PS0527 / DS0432).
- `facts_poland_1/2.json`, `baseline_poland.json`, `facts_global_1/2.json`, `baseline_global.json`: dated facts, per-R digests and the 27 Feb baseline.
  The global part 2 agent was cut off by the account outage of 10 Dec and was re-run on 11 Dec. Its cb_decisions/cpi lists hold in-window rows only.

## Point-in-time placements
- **Baseline (I 27 Feb):** NBP reference 2.75% (deposit 2.25, lombard 3.25; reserve ratio 3.5%) after 8 Feb. Next MPC 8 Mar (2022 schedule, PAP 8 Nov 2021).
  Latest CPI: January flash 9.2% (15 Feb). **No February flash:** the 2022 basket change moved the final January and February CPI to 15 Mar.
  Fitch A- stable (affirmed 18 Feb), S&P A-, Moody's A2. War from 24 Feb. SWIFT/CBR sanctions pledge 26 Feb 23:10. MNB 1W deposit 4.60%.
- **MoF:**
  - March plan: PAP 28 Feb 15:02 -> R 1 Mar.
  - 11 Mar switch: offer 9 Mar -> R 10 Mar; result -> R 14 Mar (sold 1.59bn incl. new WZ1127, bought back 1.46bn).
  - 24 Mar sale: offer PAP 22 Mar 15:02, cut to 3-5bn -> R 23 Mar; result 24 Mar 11:32 -> R 25 Mar (3.01bn + 16.6m additional).
  - Rows come from the 2022 master (AZ/ZG/O, AS/SD).
- **Non-market issues** (master OB rows, in mof_operations.json, not auctions): PKP PLK 1.2bn (1 Mar) -> R 2 Mar; public media 1,995m (master date 21 Mar,
  first reported 22 Mar) -> R 23 Mar; Reprivatisation Fund 4.92bn (29 Mar) -> R 30 Mar.
- **NBP / zloty:**
  - Statement 1 Mar 16:22 and first FX intervention -> R 2 Mar; further interventions 2 and 4 Mar.
  - MPC +75bp to 3.50% (8 Mar 16:18, consensus +50bp) with projection ranges -> R 9 Mar.
  - Glapiński conference 9 Mar -> R 10 Mar.
  - Inflation Report central path (CPI 10.8/9.0/4.2%) -> R 14 Mar.
  - Next MPC 6 Apr (schedule).
- **Data:** February CPI 8.5% (first print; January revised to 9.4%) 15 Mar -> R 16 Mar; core 6.7% 16 Mar -> R 17 Mar; wages/output/PPI 18 Mar -> R 21 Mar.
- **Index portfolios:**
  - R 1 Mar loads the 28 Feb TBSP change (WS0922 out, DS0432 in; communique 24 Feb).
  - PS0527 enters the BondSpot fixing 7 Mar (master refresh, from R 8 Mar).
  - The 31 Mar change (PS0527 into TBSP; communique 29 Mar 17:32) is quoted in text from R 30 Mar only: it takes effect after the 31 Mar session.
- **WZ:** no reset in March (Jan/Jul lines 3.21% from 25 Jan; May/Nov 2.02% to 25 May). WZ1127 is first sold 11 Mar but has no fixing in H1.
- **Global:**
  - ECB 10 Mar -> R 11; FOMC +25bp 16 Mar -> R 17; BoE +25bp 17 Mar -> R 18.
  - MNB base rate +100bp to 4.40% 22 Mar -> R 23; MNB 1W deposit rate 5.35% (3 Mar), 5.85% (10 Mar, held 17 Mar), 6.15% (24 Mar).
  - The CNB meeting is on 31 Mar (CNB calendar, not 30 Mar), so no March report shows it.

## Flags
- **CDS not used:** the Santander daily's Poland 5Y CDS is frozen (45, then a round 80 with zero change; later 83/81), so `cds5y` is null on every R.
  The PL-Bund 10Y spread is used, except on R 28 Mar, where the 25 Mar table repeats 24 Mar.
- **Stale PAP rows dropped:** TR (10Y frozen all month) and, on R 15 Mar, HU (Hungarian holiday; on R 16 Mar the table carries the 11 Mar HU close, flagged in notes_curves2).
- **Late Santander uploads** (after 09:00 on several R) are used, because the tables are C closes.
- **Russia ratings and some US/Fed items** are stamped at their first timed PAP mention, which may be one window late. Several MNB/CNB times are assumed
  (see notes_global1/2).
- **TBSP rule text:** the coordinator fixed a hindsight leak at source in the 2022 master (rulebook validity "to 27 Nov 2022" -> "in force from 20 Feb 2022",
  5acdb43, merged).
- **Floater CPI scenarios** (IZ0823) stay at the seed's set (5.8% NBP Nov 2021 projection / 7.5% / 10.0%) all month.
- **Repo funding:** 2.3-3.15% special-repo trades. There are almost no GC trades (GC only on R 23-24 Mar).

## Hindsight
`hindsight_2022-03.json` / `.md`.
- Carry: 0/23 at both horizons. Rates rose far beyond the forwards.
- RV switch: sell DS0727 / buy PS0527 worked 1M and 3M from 11 Mar.
- Linker IZ0823: tagged "wait", but it worked 22/23.
- ASW and hedged-Bund items stay null until the coordinator re-runs hindsight after the merge.

## Coordinator correction (11 Dec 2026): linker CPI scenarios
The seed set the IZ0823 CPI scenarios to the NBP November 2021 projection (central 5.8%), and the engine had no way to change them
within a month, so all 23 March reports priced the linker on 5.8% even after the NBP March projection (2022 average CPI 10.8%, published
8 Mar). February had already used 7.6% (NBP preliminary forecast). Fix: `src/pit_snapshot.py` accepts `cpi_scenarios` (+ optional
`cpi_scenarios_note`) in a day spec; `specs/2022-03-01.json` carries February's set (5.0 / 7.6 / 9.0%), `specs/2022-03-09.json` the March
projection set (8.0 / 10.8 / 13.0%); the seed folder and `tools/make_seed_mar.py` use February's set. The 23 snapshots' `floaters.json` were
updated to the same values (a pit re-run of 9 and 10 Mar reproduces them) and fl/ideas/report rebuilt. Effect: from R 9 Mar the linker
out-carries DS1023 by about +2.8% over 12M on the central scenario (was about −0.5%); the idea's status stays "wait" (fixed engine rule).
