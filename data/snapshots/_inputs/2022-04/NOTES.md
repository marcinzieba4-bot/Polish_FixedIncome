# April 2022 point-in-time reports (session M04)

This session built 19 reports (R 1-29 Apr 2022; no session on 15 and 18 Apr) in `data/snapshots/2022-04-DD/`.
- The entry seed (R 31 Mar 2022, C 30 Mar, I 30 Mar 23:59 CEST) is in `seed/2022-03-31/`. It is not published.
- The master is `data/snapshots/_inputs/2022-master` (D, READY 9113a3e). The engine is the coordinator's (`claude/gracious-hamilton-4c5btw`, incl. the
  5acdb43 TBSP rule-text fix).

## Rebuild
1. Raw files go in SP/apr/raw (SP = scratchpad; they are not committed). Refetch with:
   - `src/fetch_bondspot.py C --out .../bondspot_YYYYMMDD.json`. BondSpot reset connections on 27/28 Apr; retry.
   - `cd src && python fetch_core_asof.py C 2020-08-24 .../core_YYYYMMDD.json`
   - `hist.json` = a copy of `2022-master/fixing_history_2020-08-24_2022-06-30.json` (pit_snapshot truncates it at C).
2. Build the specs and the seed spec:
   - `tools/write_facts_apr.py SP` writes the per-day narrative and the seed base.
   - `tools/build_specs_apr.py SP` writes the day specs; copy them to `specs/`.
   - `tools/make_seed_apr.py SP` writes `seed/seed_spec_2022-03-31.json`.
3. `tools/run_chain_apr.py SP` builds the seed, then chains the month: pit_snapshot, analytics, auction_study, floaters_linkers, quasi,
   core_compare, build_report.
4. `tools/check_apr.py` runs the engine e2e checks.
   - It keeps only dated text after R, then applies a reviewed allow-list of items scheduled or announced by the cut-off: MPC 5 May, FOMC
     3-4 May, BoE/CNB 5 May, auctions 12/21 Apr, PS0422 25 Apr, Moody's 29 Apr, TBSP 29 Apr, WZ reset 25 May, T+2 over Easter, and the
     announced WIBOR replacement from Jan 2023.
   - The e2e yield range (<3%) is dropped: April 2022 yields run 3.8-6.8%.
   - Result: **PASS**.
5. Hindsight: `src/hindsight.py 2022-04 --hist <hindsight fixings> --irs <hindsight irs> --out _inputs/2022-04 --md`, plus the narrative
   in `hindsight_2022-04.md`.

## Research (`research/`; agent outputs in the 2021-12 schemas; read the notes for sources, times and flags)
- `fixings.json` (notes_fix.md)
  - WIBOR/WIBID come from the GPW Benchmark 2022 annual PDF (scanned, read by eye). All WIBOR values match the Santander dailies
    (176/176). WIBID has a single source.
  - EURIBOR, PRIBOR, BUBOR and NBP table A are complete. NBP EUR/USD match the Santander fixing column.
  - Catalyst closes cover 15 FPC/PFR lines. PFR lines did not trade on any C: their last trades are carried from the 2021-12 research,
    and Jan-Mar 2022 was not scanned. No Last-Modified times for the Catalyst files.
- `curves_pap_1/2.json` (+ METHOD_curves.md)
  - PLN IRS/FRA/CDS/PL-Bund come from the Santander Bank Polska daily (Codziennik) archived at erste.pl (LSEG bid, tables headed C).
  - The cross-country table is the PAP/Bloomberg table on strefainwestorow.pl (2021-style slug).
  - pap_close uses the April 2022 PAP FX/FI benchmarks PS0424 / PS0527 / DS0432. The Santander daily still uses DS1023 / DS0726 / DS0432.
- `facts_poland_1/2.json`, `baseline_poland.json`, `facts_global_1/2.json`, `baseline_global.json`: dated facts, per-R digests, and the
  30 Mar baseline.

## Point-in-time placements (Warsaw CEST)
- **NBP at entry:** reference 3.50% (deposit 3.00%, lombard 4.00%) after +75bp on 8 Mar.
  - The MPC hiked **+100bp to 4.50%** (deposit 4.00%, lombard 5.00%) on 6 Apr (PAP 14:52) against a 50bp consensus. In the reports from R 7 Apr.
  - Glapiński's conference (7 Apr 15:00): R 8 Apr. March minutes (8 Apr 14:02): R 11 Apr.
  - Next MPC is 5 May.
- **MoF:**
  - April plan and Q2 plan: PAP 31 Mar 15:02, so R 1 Apr. They are not in the seed.
  - 12 Apr sale: offer 8 Apr 15:02 (R 11 Apr); results 12 Apr 11:39 (R 13 Apr). 4.00bn sold plus 0.58bn additional sale.
  - 21 Apr sale: offer 19 Apr 15:02 (R 20 Apr; 3-7bn); results 21 Apr 11:32 (R 22 Apr). 6.76bn sold plus 0.78bn additional sale; settled
    25 Apr against the PS0422 redemption.
  - Master rows are added by `mof_ops_add` from those reports. The 6 Apr non-market issue to universities (0.5bn) is in the text from
    R 7 Apr and in the file from R 8 Apr; it is not an auction.
  - The May plan was not published by 28 Apr (gov.pl 29 Apr): R 29 Apr says so.
- **CPI:**
  - March flash 10.9% (1 Apr 10:00) from R 4 Apr; final 11.0% (Good Friday 15 Apr) from R 19 Apr; core 6.9% (19 Apr 14:00) from R 20 Apr.
  - The NBP March projection is the floaters' CPI scenario centre (10.8%).
- **Ratings:**
  - S&P affirmed A- stable on Fri 1 Apr (evening; gov.pl page date 1 Apr), placed in R 4 Apr. The first PAP text is 4 Apr 06:32: strictly that
    would be R 5 Apr, but the gov.pl page is dated in the 1-3 Apr window.
  - Moody's review (29 Apr, after the close) is quoted as scheduled.
- **Index portfolios:**
  - The 31 Mar TBSP change (PS0527 enters, 16 bonds; communique 29 Mar 17:32) is loaded by the R 1 Apr spec.
  - The 29 Apr change (27 Apr 17:22; unit changes only) is quoted in text from R 28 Apr. It takes effect after the 29 Apr session, so it
    applies to no April report.
- **Bonds:** PS0422 matured 25 Apr and leaves through the master refresh from R 26 Apr. OK0724 and WZ1127 are not yet on the BondSpot
  fixing (first fixings 2 May and 23 Jun).
- **WZ:** no reset in April. May/Nov lines pay 2.02% (incl. WZ1127) and Jan/Jul lines 3.21%. The 25 May reset notice (20 May) is not used.
- **Global events:**
  - CNB +50bp to 5.00% (31 Mar): R 1 Apr. NBR +50bp (5 Apr): R 6 Apr. ECB hold, APP ends Q3 (14 Apr): R 19 Apr. MNB +100bp to 5.40%
    (26 Apr): R 27 Apr.
  - Gazprom's halt of gas to Poland: PGNiG 26 Apr 19:19 (R 27 Apr); the physical halt on 27 Apr 08:00 (R 28 Apr).
- **Easter:**
  - R 14 Apr T+2 = 19 Apr; R 19 Apr T+2 = 20 Apr.
  - R 19 Apr uses the Good Friday Santander daily of 15 Apr, whose tables are headed 14.04. The 19 Apr daily carries 18 Apr holiday prints.
  - R 19 Apr also uses the 15 Apr 06:38 PAP table, because the 19 Apr edition's rows are after C.

## Flags
- Every April Santander daily was uploaded after 09:00 (5-30 min late). The values are used because they are C closes; the dailies' original
  distribution time is unknown.
- **R 1 Apr:** the daily's CDS/10Y-spread block repeats the previous day (PL 456bp, CDS 81). It is kept as published.
- **R 22 Apr:** the daily's headers are misprinted "20.04" but the contents are 21 Apr. The EUR/PLN session block is a copy of 20 Apr and is
  nulled (not used by the specs).
- **R 27 Apr:** the Santander EUR/PLN close of 4.7045 is 523 pips above the 15:40 PAP quote. This is genuine: the zloty fell late on 26 Apr
  on the gas cut-off news.
- The Turkish row of the PAP table is dropped (its 10Y was frozen all month).
- Trading Economics refused automated access (403). Fed/ECB/BoE pricing therefore uses dated strategist and press quotes (Pound Sterling
  Live, ING, PAP), and there are no CME FedWatch quotes.
- Global2 filled a few US/Canadian values (BoC, BLS pages returned 403) from the official prints without a fetched page. They are used only in
  the digest text.
- The 24 Mar auction yields (seed) come from the master; the PAP results table for that day was a copy error.
- Repo funding is 3.15-4.20%: BondSpot special-repo trades, below the reference rate after each hike.

## Hindsight
`hindsight_2022-04.json` / `.md`. Run with one `--hist` file (the hindsight fixings; the master history is the default).

| Idea | 1M | 3M |
|---|---|---|
| RV switch | 13W/3F (+0.29%) | 19W/0F (+0.66%) |
| ASW long | n.a. | 18W/0F (+1.65%) |
| Linker | 18W (+0.92%) | 17W (+1.02%) |
| Floater | 16W/0F (+0.74%) | 6W/12F (+0.05%) |
| Carry | 11W/8F (-0.27%) | 5W/13F (-0.99%) |
| Hedged Bund | n.a. | n.a. |
