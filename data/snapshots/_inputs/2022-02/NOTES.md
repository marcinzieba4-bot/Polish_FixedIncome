# February 2022 point-in-time reports (session M02)

20 reports (R 1-28 Feb 2022) in `data/snapshots/2022-02-DD/`. The entry seed (R 31 Jan 2022, C 28 Jan, I 30 Jan 23:59) is in `seed/2022-01-31/`
and is not published. Master: `data/snapshots/_inputs/2022-master` (D), engine `claude/gracious-hamilton-4c5btw` incl. the TBSP rule-text
look-ahead fix (5acdb43), merged before the final build.

## Rebuild
1. Raw files in SP/feb/raw (not committed): `src/fetch_bondspot.py C --out .../bondspot_YYYYMMDD.json` (retry on resets),
   `cd src && python fetch_core_asof.py C 2020-08-24 .../core_YYYYMMDD.json`, `hist.json` = copy of `2022-master/fixing_history_2020-08-24_2022-06-30.json`.
2. `tools/write_facts_feb.py` (uses `tools/glob2_tables.py`, `tools/cal_feb.py`) writes the per-day narrative and the seed base; `tools/build_specs_feb.py`
   writes the day specs (copied to `specs/`); `tools/make_seed_feb.py` writes `seed/seed_spec_2022-01-31.json`.
3. `tools/run_chain_feb.py [SP] [FIRST_R]` builds the seed, then chains the month (pit_snapshot, analytics, auction_study, floaters_linkers, quasi,
   core_compare, build_report). Needs scipy.
4. `tools/check_feb.py`: engine e2e checks + dates after R only if scheduled (calendar rows, next CB meetings, reviewed allow-list) + a look-ahead
   word list (invasion, SWIFT, recognition, Nord Stream 2 halt, swap line, Fitch affirmation, 9.2% CPI, the 8 Feb hike) against first-publication R.
   Result: PASS (seed + 20 reports).

## Research (`research/`, December 2021 schemas; notes_*.md give sources, times, flags)
- `fixings.json`: WIBOR/WIBID (no 9M in 2022), EURIBOR, PRIBOR, BUBOR, NBP FX, Catalyst FPC/PFR, 21 cut-offs. WIBOR read by eye from the GPWB scanned
  annual PDF; 176/176 match the Santander dailies. Single-source: WIBID, NBP CHF, EURIBOR/PRIBOR/BUBOR, FPC0725. PFR lines never/no longer trade.
- `curves_pap_1/2.json`: IRS/FRA/CDS/PL-Bund from the Santander Codziennik (erste.pl archive groups "01-2022"/"02-2022"); PAP/Bloomberg cross-country
  table; pap_close. PAP benchmarks: 2Y DS1023 -> PS0424 from 27 Jan; 5Y PS1026 -> PS0527 from 21 Feb; 10Y DS0432.
- `facts_poland_1/2.json`, `baseline_poland.json`, `facts_global_1/2.json`, `baseline_global.json`. Trading Economics refused automated fetches (403):
  pricing comes from PAP Biznes, Pound Sterling Live, Reuters copies with exact times and official sources.

## Point-in-time placements (Warsaw, CET)
- NBP going in: 2.25% (deposit 1.75, lombard 2.75) from 5 Jan. MPC 8 Feb (15:55): +50bp to 2.75%, reserve ratio 2.0% -> 3.5% -> R 9 Feb;
  Glapiński conference 9 Feb -> R 10 Feb. Next MPC 8 Mar (2022 schedule, 8 Nov 2021).
- February MoF plan (PAP 31 Jan 15:03) -> R 1 Feb. 11 Feb switch offer (9 Feb) -> R 10 Feb; results -> R 14 Feb (sold 3,352m, bought back 3,066m).
  **Flag:** the per-line buyback split of the switch exists only in the MoF database (2022 master): same-day-release assumption.
- 24 Feb sale offer (ISBnews 22 Feb 15:58) -> R 23 Feb; result (PAP 24 Feb 11:35: 3,445m on 4,512m demand, + 31m additional) -> R 25 Feb.
- January CPI: no end-January flash (first dated 31 Jan); release date first dated 11 Feb -> R 14 Feb; 9.2% (15 Feb) -> R 16 Feb. Core for January
  not published in February. Q4 GDP flash 7.3% -> R 16 Feb.
- Fitch A- stable affirmed 18 Feb evening (hour not seen) -> R 21 Feb.
- Russia-Ukraine: US "any moment" warnings 11 Feb evening -> R 14 Feb; troop-return relief 15 Feb -> R 16 Feb; Putin's recognition of the DNR/LNR
  (Kremlin readout 21 Feb 19:18, after the Polish close; US closed) -> R 22 Feb; troops into Donbas, Nord Stream 2 halted (13:36), first sanctions
  -> R 23 Feb; US warning of an imminent attack, Ukraine state of emergency (23 Feb evening) -> R 24 Feb; invasion (24 Feb ~04:00-05:20), market
  reaction, NBP swap line for the NBU (16:18) -> R 25 Feb; SWIFT exclusions and Bank of Russia reserve freeze (26 Feb 23:14/23:32) -> R 28 Feb.
  No NBP statement on PLN intervention by 27 Feb 23:59.
- TBSP: the 31 Jan change (WS0922 -0.49m units; no entries/exits) loads on the R 1 Feb spec. The 28 Feb change (DS0432 in, WS0922 out; PDF 24 Feb)
  is quoted in text from R 25 Feb only; no February report uses it. New Regulamin from 20 Feb (closing time only). DS0432 enters bonds_static from
  R 8 Feb (first BondSpot fixing 7 Feb).
- WZ: Jan/Jul lines 3.21% from 25 Jan (notice 20 Jan); May/Nov lines 2.02% until 25 May.
- IZ0823 scenarios: 5.0% / 7.6% (NBP preliminary 2022 forecast, Glapiński 30 Dec 2021) / 9.0%.

## Flags
- Every Santander daily was uploaded after 09:00 (09:02-09:34); values are C closes and are used (as in December 2021).
- **R 24 Feb IRS/FRA/PL-Bund = reconstructed**: the 24 Feb daily was a stale copy of 23 Feb's; the 23 Feb levels are the 25 Feb daily's level minus its
  change column (a later document read only for values dated C; matches Bloomberg). Labelled "(reconstructed)" in the report; CDS null.
- R 2 Feb: no PL-Bund spread (table repeated); CDS sentence dropped that day. CDS change column is 0 every day in February (stale series, kept).
- R 16 Feb: the 16 Feb daily labels its tables 14/02 but carries 15 Feb levels.
- PAP close quotes are intraday (14:55-16:50); 24 Feb quote 15:20.
- TR 10Y in the PAP table is frozen 15 Feb-4 Mar (not a close).
- Event placement upper bounds: several items carry only PAP evening-digest times; the US "false flag" claim is placed on 4 Feb (it may date from
  3 Feb evening); NBR 9 Feb stamped 18:15 (upper bound).

## Hindsight
`hindsight_2022-02.json` / `.md` (fixings to mid-October 2022 from `2022-master/hindsight/`). Carry and floater "go" ideas failed 20/20; the linker
("wait") would have worked 19-20/20. ASW and hedged-Bund items stay n/a until the coordinator re-runs hindsight after the merge.
