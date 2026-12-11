# May 2022 point-in-time reports (session M05)

21 reports (R 2-31 May 2022; no session on Tue 3 May) in `data/snapshots/2022-05-DD/`. The entry seed (R 29 Apr 2022, C 28 Apr, I 28 Apr 23:59)
is in `seed/2022-04-29/` and is not published. Master: `data/snapshots/_inputs/2022-master` (D, READY 9113a3e) + engine of
`claude/gracious-hamilton-4c5btw` (incl. the 5acdb43 TBSP rule-text fix). Checks: `tools/check_may.py` RESULT PASS.

## Rebuild
1. Raw files in SP/may/raw (not committed; refetch):
   - `python src/fetch_bondspot.py C --out .../bondspot_YYYYMMDD.json` for the 22 C (28 Apr - 30 May);
   - `cd src && python fetch_core_asof.py C 2020-08-24 .../core_YYYYMMDD.json`;
   - `hist.json` = copy of `2022-master/fixing_history_2020-08-24_2022-06-30.json`.
2. `tools/write_facts_may.py` (texts in `tools/narr_may.py`) writes SP/may/facts_days.json, seed_base.json and spec_cfg.json; then
   `tools/build_specs_may.py` writes the day specs (copied to `specs/`); then `tools/make_seed_may.py` writes `seed/seed_spec_2022-04-29.json`.
   Calendar: `tools/cal_may.py` (= brief table = D's calendar_2022H1.json).
3. `tools/run_chain_may.py [SP] [FIRST_R]` builds the seed, then chains the month (pit_snapshot, analytics, auction_study, floaters_linkers,
   quasi, core_compare, build_report).
4. `tools/check_may.py`: engine e2e checks + a date scan (any 2022 date after R must be a scheduled calendar item or on the reviewed allow-list).
5. Hindsight: `python src/hindsight.py 2022-05 --hist <master history> --hist <hindsight/fixing_history_2022-07-01_2022-10-14.json> --irs <hindsight irs> --out data/snapshots/_inputs/2022-05 --md`
   (one `--hist` flag per file: `--hist A B` silently drops B).

## Research (`research/`, agent outputs in the Dec 2021 schemas; read the notes for sources, times, flags)
- `fixings.json` (notes_fix.md): WIBOR/WIBID O/N-1Y (GPWB 2022 annual table, scanned, read by eye; 224/224 WIBOR values = Santander dailies;
  May means = published averages), EURIBOR, PRIBOR, BUBOR, NBP FX, Catalyst FPC/PFR closes for 22 C. No 9M tenor in 2022. No PFR trade in 2022.
- `curves_pap_1/2.json` (notes_curves1/2.md, METHOD_curves.md): PLN IRS/FRA/CDS/PL-Bund from the Santander Bank Polska daily (Codziennik)
  archived at erste.pl (LSEG bid, tables headed C); PAP/Bloomberg cross-country table (strefainwestorow.pl); pap_close = PAP FX/FI 2022
  benchmarks **PS0424 / PS0527 / DS0432**.
- `facts_poland_1/2.json`, `baseline_poland.json`, `facts_global_1/2.json`, `baseline_global.json`: dated facts, per-R digests, 28 Apr baseline.
  Trading Economics (the 2021 global source) answers 403 now: PAP Biznes, Pound Sterling Live and official pages were used instead.

## Point-in-time placements (Warsaw time, CEST)
- April flash CPI 12.3% (GUS 29 Apr 10:00) -> R 2 May; final 12.4% (13 May) -> R 16 May; core 7.7% (16 May 14:03) -> R 17 May; Q1 GDP flash 8.5% (17 May) -> R 18 May.
- MoF May plan (PAP 29 Apr 15:03) -> R 2 May (not in the seed). Moody's A2 stable affirmed 29 Apr evening -> R 2 May. R&I A affirmed -> R 25 May.
- MPC +75bp to 5.25% (5 May, PAP 16:12; consensus +100bp) -> R 6 May; Glapiński conference (6 May 15:00) and April minutes (6 May) -> R 9 May.
  No May minutes in the month (PDF 10 Jun). Next MPC 8 Jun (2022 schedule).
- 12 May switch: offer 10 May 15:02 -> R 11 May; result (ISBnews 12:20) -> R 13 May: 5,209.3m sold vs 4,259.8m bought back. Master rows AZ/ZG/O from R 13 May.
- 17 May non-market issue PLN 360m (OB) -> R 18 May (in mof_operations.json, not an auction). EUR 2bn 10Y bond priced 18 May -> R 19 May.
- 26 May sale: offer 24 May 15:02 -> R 25 May; result (PAP 11:34) and additional sale (15:03) -> R 27 May: 5,529.3m + 253.0m. Master AS/SD from R 27 May.
- BGK FPC tender 18 May (offer 16 May 15:09 -> R 17/18; result 1,258.5m + 56.15m -> R 19 May); quasi rows refresh from the master on R 19 May.
- WZ May/Nov reset 6.68% for 25 May-25 Nov (MoF notice 20 May, PDF 11:11; WIBOR 6M 6.67/6.68/6.69) -> text from R 23 May; the engine's
  master refresh switches the coupon from R 24 May (period start <= T+2).
- TBSP: the 29 Apr change (27 Apr communique, no entries/exits) is loaded by the R 2 May spec. The 31 May change (27 May communique: OK0724
  enters, 17 bonds) is quoted from R 30 May; it takes effect after the 31 May session, i.e. in no May report.
- OK0724 enters `bonds_static` from R 4 May (first BondSpot fixing 2 May), via the master refresh.
- June MoF plan: gov.pl page dated 31 May -> not in any May report (R 31 says "no June plan by the info cut-off").
- Settlement: T+2 from C skips 3 May (R 2 and R 4 May), stated in the specs.

## Flags
- **R 2 May:** no Santander daily dated 2 May (long weekend): IRS/FRA tables headed 28.04 are carried, labelled "(carried)"; CDS/spread null.
- **R 4 May:** the daily's tables are headed 03.05 (Polish holiday, London/NY open); the C = 2 May levels are the published levels minus
  the published one-day changes (+/-1bp), labelled "(implied)"; CDS 92, spread 547.
- **R 9, 16, 30 May:** the PL-Bund 10Y spread cell of the daily is a stale copy -> null. R 13 May: FX block copied from the previous day -> EUR/PLN close null.
- Santander archive uploads after 09:00 on most R (worst 26 May 09:57): used, as in Dec 2021, because the tables are C closes.
- Master look-ahead: the TBSP rule text "in force 20 Feb 2022 - 27 Nov 2022" (fixed by the coordinator, 5acdb43). The source notes of
  `index_portfolios_2022-03-31/04-29.json` still say "GPWB-B1Y3Y/B1Y4Y started 28 Nov 2022"; this is not rendered in any report (checked).
- Engine limitation: the "At the 31 May rebalance: 1-3Y keeps its members" projection (R 27-31) ignores the known 27 May communique (OK0724
  enters TBSP and would join the 1-3Y replica bucket). The plan text states the change correctly.
- No dated CME FedWatch quotes; Fed/ECB/BoE pricing uses dated strategist/press quotes (PSL, PAP); several days have no numeric quote.
- Rehn's 50bp-July quote (PAP 25 May) not verified elsewhere; the budget surplus 9.2bn (24 May) comes via se.pl citing PAP.

## Hindsight
`hindsight_2022-05.json` / `.md` (Jul-Oct 2022 hindsight files from D). 1M = late June (the ~100bp June sell-off), 3M = early August (the
summer rally). ASW items at 1M and hedged-Bund items need later snapshots and stay null until the coordinator re-runs after the merge.
