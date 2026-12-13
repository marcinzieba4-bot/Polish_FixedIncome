# December 2021 point-in-time reports (session M12)

21 reports (R 1-30 Dec 2021) in `data/snapshots/2021-12-DD/`. The entry seed (R 30 Nov 2021, C 29 Nov, I 29 Nov 23:59) is in
`seed/2021-11-30/` and is not published.

## Rebuild
1. Raw files go in SP/dec/raw (not committed; refetch with the commands below):
   - `src/fetch_bondspot.py C --out .../bondspot_YYYYMMDD.json`
   - `cd src && python fetch_core_asof.py C 2020-08-24 .../core_YYYYMMDD.json` (refetch if €STR is empty: ECB portal outages)
   - `hist.json` = copy of `2021-master/fixing_history_2020-08-24_2021-12-30.json`
2. `tools/write_facts_dec.py` writes the per-day narrative and the seed base, then `tools/build_specs_dec.py` writes the day specs (copied
   to `specs/`), then `tools/make_seed_dec.py` writes `seed/seed_spec_2021-11-30.json`.
3. `tools/run_chain_dec.py` builds the seed, then chains the month (pit_snapshot, analytics, auction_study, floaters_linkers, quasi,
   core_compare, build_report).
4. `tools/check_dec.py` runs the engine e2e checks plus a reviewed allow-list for 2022 dates that were scheduled or announced by the cut-off.
   Result: PASS.

## Research (`research/`, agent outputs in the 2026 schemas; read the notes for sources, times, flags)
- `fixings.json` (notes_fix.md): WIBOR/WIBID O/N-1Y, EURIBOR, PRIBOR, BUBOR, NBP FX and Catalyst FPC/PFR closes for 22 cut-off dates.
  - WIBOR comes from GPW Benchmark's scanned annual PDF, read by eye. For 29 Nov-22 Dec all 144 values match the Santander dailies;
    23-29 Dec are single-source.
  - No WIBOR 9M in 2021.
  - PFR0927, PF10927 and PFR0827 never traded and are listed unpriced.
- `curves_pap_1/2.json`: PLN IRS, FRA, CDS and the PL-Bund spread come from the Santander Bank Polska daily (Codziennik) archived at
  erste.pl: LSEG/Refinitiv bid, tables headed C.
  - **No daily between 23 Dec 2021 and 3 Jan 2022**, so R 27-30 Dec carry the tables headed 22 Dec, labelled "(carried)"
    (precedents: 2026 R 5 May and 1 Sep). CDS and the spread are null on those days.
  - Cross-country table: the PAP/Bloomberg table on strefainwestorow.pl (2021 URL without "-tabela"). For R 27 Dec the 24 Dec 07:50
    edition is used.
  - pap_close uses the PAP FX/FI benchmarks DS1023/PS1026/DS0432.
- `facts_poland_1/2.json`, `baseline_poland.json`, `facts_global_1/2.json`, `baseline_global.json`: dated facts, per-R digests, and the
  29 Nov baseline.

## Point-in-time placements and corrections to the brief
- **NBP rates at entry:** deposit rate 0.75% (not 1.15%). The 3 Nov decision and Glapiński's conference were both on 3 Nov. The December
  MPC was a one-day meeting on 8 Dec: +50bp to 1.75% (deposit 1.25%, lombard 2.25%).
- **NBP purchases:** Glapiński announced the suspension on 9 Dec, so it appears from R 10 Dec. The last purchase was on 17 Nov.
- **MoF December plan:** first dated mention PAP 30 Nov 15:03, so R 1 Dec.
- **9 Dec switch:**
  - Offer 7 Dec 15:03.
  - Results (ISBnews 13:17) used from R 10 Dec: 4.02bn sold vs 3.65bn bought back.
  - The rows come from the 2021 master (AZ/ZG/O).
- **Non-market issues:** the master's OB rows (OT0724 3.0bn to the Reprivatisation Fund, 8 Dec, from R 9 Dec; OJ0724 2.1bn to ARP,
  22 Dec, from R 23 Dec) are in mof_operations.json but are not auctions.
- **Index portfolios:**
  - The TBSP 30 Nov change is loaded by the R 1 Dec spec.
  - The 30 Dec change was published 28 Dec 17:41 (not ~27 Dec) and is quoted in text from R 29 Dec only. It takes effect after the
    30 Dec session, so no December report uses it.
- **Next MPC:** moved to 4 Jan 2022 (PAP 23 Dec 16:44), so R 27 Dec onward. The MPC minutes of 8 Dec (published 7 Jan 2022) are not used.
- **No WZ reset in December.** May/Nov lines pay 2.02% from 25 Nov; Jan/Jul lines pay 0.25%.
- **Settlement:** T+2 from C skips 24 and 31 Dec (R 23, 27 and 30 Dec), as stated in each spec.
- **Pricing:** no CME FedWatch quotes were found for Dec 2021. Fed/ECB/BoE pricing uses dated strategist and press quotes; many days have
  no numeric quote.

## Flags
- Late Santander archive uploads (after 09:00 on several R) are used: the tables are C closes.
- ISBnews times on inwestycje.pl appear to be UTC: plfacts2 added 1h. D's quasi_master may be 1h early, which is worth a check by D.
- Repo funding is 1.20% on most days from 15 Dec: genuine BondSpot special-repo trades near the NBP deposit rate.

## Hindsight
`hindsight_2021-12.json` / `.md`, scored with Jan-Apr 2022 BondSpot fixings (`hindsight_fixings_2022-01-03_2022-04-08.json`). ASW,
hedged-Bund and floater DM items need later snapshots and stay null; the coordinator re-runs after the merge.
