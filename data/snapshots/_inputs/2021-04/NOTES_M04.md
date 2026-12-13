# April 2021 (session M04): how the month was built

20 reports (R 1 Apr - 30 Apr 2021) chained from the entry seed R 31 Mar 2021 (C 30 Mar, I 30 Mar 23:59; `seed/2021-03-31/`, not published).

Pipeline: `tools/write_facts_apr.py` (per-day facts, audit rows, MoF rows, quasi notes -> `tools/facts_days.json`) -> `tools/build_specs_apr.py`
(market part from `research/fixings.json` + `research/curves_pap.json`; writes `specs/R.json` and `seed/market_2021-03-31.json`) ->
`tools/build_seed_apr.py --build` (seed spec `seed/seed_spec_2021-03-31.json` + seed snapshot) -> `tools/run_chain.py` -> `src/hindsight.py 2021-04 --md`.
Raw inputs: `seed/raw/` (BondSpot session files per C, core curves truncated at each C, `hist.json` = master fixing history cut at 29 Apr).

Research (agents; notes alongside): `fixings.json` (WIBOR/WIBID from the GPWB 2021 annual PDF, EURIBOR, PRIBOR, BUBOR, NBP FX, Catalyst closes),
`curves_pap.json` (Santander Bank Polska Codziennik IRS/FRA/CDS/spread archived at erste.pl; PAP/Bloomberg cross-country table, which existed in 2021;
PAP FX/FI afternoon close), `facts_poland_1/2.json`, `facts_global.json` (dated facts with Warsaw publication times and bases, baseline at 30 Mar).

Flags and choices:
- R 6 Apr (C 1 Apr): the 6 Apr Santander issue has no tables (Easter): IRS 2/5/10Y from its text, other tenors/FRA derived from the 7 Apr issue
  (level minus change). WIBOR and NBP also fixed on 2 Apr (Good Friday, no GPW session): the report uses the 1 Apr cut-off values.
- R 1 Apr: PL-Bund spread table reprinted -> null.
- PFR lines: Catalyst prints older than 1 Mar 2021 and GPW reference prices of never-traded lines are not used (listed unpriced).
- MoF offers/results placed from their first dated mention (offer 8 Apr: 6 Apr 17:24; 23 Apr offer: 21 Apr 19:34 PAP digest; 23 Apr results:
  upper bound 18:40 PAP digest, MoF had announced a technical delay). OG0423 (22 Apr, 496.7m) is a non-market issue (not an auction).
- PS1026 added from R 7 Apr (first fixing 6 Apr). PS0721 left the fixing after 23 Apr (handled by the engine).
- GPWB 30 Apr change: communique 28 Apr 17:24 (R 29 Apr); effective after the 30 Apr session, i.e. it is loaded by May's first report.
- MPC minutes of 7 Apr not out by any April cut-off. No dated 2021 Fed/ECB/BoE probability quotes found (pricing described qualitatively).
- Master caveat: `tbsp_index_close` in calendar_2021.json and the raw BondSpot `tbsp_index` are a constant 2263.31 (page shows the current value); the
  engine drops the level, so reports are unaffected.
