# October 2021 (session M10): point-in-time reports 1-29 Oct 2021

21 reports (`data/snapshots/2021-10-DD/`), entry seed = report 30 Sep 2021 (`seed/2021-09-30/`, built from `seed/seed_spec_2021-09-30.json`
with `src/seed_snapshot.py`; seeds are not published).

## Rebuild
```
python tools/write_facts_oct21.py         # research/facts_days.json (narrative per R + seed base)
python tools/build_specs_oct21.py         # specs/2021-10-DD.json + seed/seed_spec_2021-09-30.json
python tools/run_chain.py RAW_DIR         # seed + chain; RAW_DIR = bondspot_<C>.json, core_<C>.json per C + hist.json (master fixing history)
python src/hindsight.py 2021-10 --hist hindsight_inputs/fixing_history_2022-01.json --irs hindsight_inputs/irs_by_date_santander.json --md
```
(the hindsight command takes the full paths under `data/snapshots/_inputs/2021-10/`; `seed/raw/` holds the seed's C files.)

## Sources (all values dated C; texts placed by first publication, Warsaw time)
- PLN IRS 1-10Y (bid), FRA, WIBOR O/N-1Y, 5Y CDS, PL-Bund 10Y: tables of the Santander Bank Polska *Codziennik* of the R morning
  (archived at erste.pl, table headed C): `research/santander_daily_tables.json` (`tools/parse_daily.py`). Every header was checked equal to C.
- WIBID: GPW Benchmark 2021 annual table (scanned PDF, transcribed; its WIBOR columns equal the Santander values on all 22 dates).
- EURIBOR (Bundesbank), PRIBOR (CNB; 28 Oct = Czech holiday -> 27 Oct fixing), BUBOR (MNB), NBP table A: `research/money_markets.json` (`tools/mm.py`).
- Cross-country yields: no 2021 PAP/Bloomberg table exists. The table is built from closes dated C (`research/curves_pap.json`, notes_mkt.md):
  - PL: Santander daily.
  - DE: Bundesbank fitted curve. UK: BoE fitted curve.
  - US: Treasury. JP: MoF Japan. HU: ÁKK.
  - FR/IT/ES/PT/IE: 10Y derived from the Santander spreads to Bunds.
  - CZ, TR: null.
- Catalyst closes of the FPC/PFR lines: official Catalyst daily .xls files (`research/catalyst.json`).
- Facts: `research/facts_poland_1/2.json`, `facts_global_1/2.json`, `baseline_2021-09-29.json` (+ notes_*.md, BRIEF_agents.md).

## Placement decisions and flags
- September flash CPI: 1 Oct (R 4 Oct), not 30 Sep. MoF Q4 and October plans: 30 Sep (R 1 Oct); the PDFs were created 29 Sep.
- 7 Oct switch auction:
  - The offer was published 5 Oct (R 6 Oct).
  - The cancellation is first dated 7 Oct 08:08 (PAP), so it appears from R 8 Oct.
  - The R 7 Oct report still lists the switch as expected that day.
- MPC hike: 6 Oct 15:26 (R 7 Oct). The rate path is 0.10% -> 0.50% (lombard 1.00%, deposit 0.00%); the reserve ratio goes to 2.0% from 30 Nov.
- NBP outright 13 Oct: PLN 578m, results 15:35 (R 14 Oct).
- 21 Oct switch:
  - The offer came 19 Oct 15:01 (R 20 Oct); the results on 21 Oct (R 22 Oct).
  - The per-line figures are from the master and match ISBnews totals.
- TBSP 29 Oct change: communique 27 Oct 17:27 (R 28 Oct). It is quoted in text only; it takes effect with the report whose C is 29 Oct (November).
- BGK 25 Oct tender: the headline says 516.7m sold, but the per-series amounts sum to 498.7m. The headline figure is quoted and the gap flagged.
- Non-market OB issues (1 Oct OK0423 400m, 26 Oct OK0724 346m) are in `mof_operations.json` but are not auctions.
- Not used (outside the month): October flash CPI (29 Oct), Moody's review (29 Oct), MoF November plan (29 Oct).
- Repo: BondSpot special repo on every C (-0.08% before the hike, ~0.07% after).
- Hungary: the brief lists 22 Oct as a holiday, but ÁKK and BUBOR both have 22 Oct rows (23 Oct was a Saturday).
