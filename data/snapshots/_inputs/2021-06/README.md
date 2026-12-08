# June 2021 (session M06)

21 point-in-time reports, R = 1-30 Jun 2021 (`data/snapshots/2021-06-DD/`), chained from the entry seed R 2021-05-31
(`seed/seed_spec_2021-05-31.json` -> `seed/2021-05-31/`, built with `src/seed_snapshot.py` on the 2021 masters).

Rebuild: `tools/write_facts_jun.py` (narrative -> SP/jun/facts_days.json) -> `tools/build_specs_jun.py` (specs + entry market part) ->
`tools/build_seed_jun.py` -> seed_snapshot + analytics chain on the seed -> `tools/run_chain.py`. Raw BondSpot/core files were
fetched with `src/fetch_bondspot.py` / `src/fetch_core_asof.py` into the scratchpad (not committed; €STR re-fetched where the ECB API
returned empty, observations <= C only). Hindsight: `python src/hindsight.py 2021-06 --irs research/irs_hindsight_horizons.json`.

Research (`research/`, agents' briefs in BRIEF_agents.md): fixings.json (WIBOR O/N-1Y + WIBID from GPW Benchmark's 2021 annual table,
cross-checked with the Santander daily; EURIBOR, PRIBOR, BUBOR, NBP table A, Catalyst FPC/PFR), curves_irs.json (Santander Bank Polska
Codziennik, archived at erste.pl: IRS/FRA bid, CDS, 10Y spread), curves_pap.json (PAP/Bloomberg cross-country table, 2021 URL
`.../rentownosci-obligacji-wybranych-panstw`; PAP FX/FI evening closes), facts_poland_1/2.json (+ entry baseline), facts_global.json.

Flags:
- R 4 Jun: 3 Jun holiday; Santander tables headed 03.06 (PL change columns zero = 2 Jun levels); CDS/spread not used.
- R 31 May: Santander 10Y-spread block was a copy of the previous daily -> null. R 1 Jun: US/UK holiday on C (UK row carried).
- Catalyst: PFR0925, PFR0927, PF10927, PFR0827 never traded (and PFR0330 before 22 Jun), and closes older than 60 days
  (PFR0324 Aug 2020, PFR0627 Feb 2021) are left out: those lines are listed unpriced.
- MoF results: 11 Jun switch dated by ISBnews 13:41 (no PAP item) -> R 14 Jun; 24 Jun switch offer PAP 22 Jun 15:03 -> R 23 Jun,
  result ISBnews 24 Jun 12:17 -> R 25 Jun. 18 Jun 'OB' row = OP0423 non-market issue to CPK (2.235bn), R 21 Jun, not an auction.
  Q3/July plans and the June flash CPI were published 30 Jun: outside every June window.
- DS0432 first sold 11 Jun (not on the BondSpot fixing in 2021): appears in MoF operations only.
- No dated FedWatch/OIS levels found for June 2021: central-bank pricing is qualitative.
- Ratings and the 2021 review calendar come from press summaries (no agency page fetched).
- TBSP.Index level dropped (BondSpot shows the current value; D's calendar tbsp_index_close is a constant 2263.31 for the same reason).
