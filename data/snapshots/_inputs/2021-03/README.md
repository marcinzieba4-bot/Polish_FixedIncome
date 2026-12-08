# March 2021 (session M03)

23 point-in-time reports, `data/snapshots/2021-03-01` ... `2021-03-31`, chained from the entry seed `seed/2021-02-26/` (report R 26 Feb, C 25 Feb).

Build: `python tools/build_specs_mar.py` (needs `facts_days.json` from `tools/write_facts_mar.py`), `python tools/build_seed_mar.py`,
then `python tools/run_chain.py --seed` (raw BondSpot/core files from `tools/fetch_raw.py`; `hist.json` = the master fixing history).
Hindsight: `python src/hindsight.py 2021-03 --md` -> `hindsight_2021-03.json/.md` (narrative added by hand on top of the generated tables).

Research (`research/`, agent briefs in `BRIEF_agents.md`): fixings (WIBOR/WIBID from the GPW Benchmark 2021 annual table, OCR + visual check;
EURIBOR, PRIBOR, BUBOR, NBP FX, Catalyst closes), curves_pap_1 (Santander Bank Polska Codziennik archived at erste.pl: IRS/FRA bid levels at C),
curves_pap_2 (PAP/Bloomberg cross-country table of R morning; 29 Mar built from 26 Mar closes - no edition that day), facts_poland_1/2,
facts_global_1/2 (dated facts, digests, baseline at 25 Feb 23:59).

Flags and month-only choices
- Quasi rows: chained days are re-derived from `quasi_master.json` after pit_snapshot (`tools/quasi_rows.py`) so FPC0328 (listed 11 Mar) and
  issued amounts follow the dated BGK releases; PFR lines are listed unpriced (no trades in March; listing from 23 Mar).
- MoF: 4 Mar switch (offer first dated 2 Mar), 15 Mar OH0423 transfer (non-market OB), 25 Mar sale (offer released 23 Mar, page date only ->
  window of R 24 Mar; results 25 Mar). No Q2/April plan by 30 Mar.
- 5Y CDS null to R 29 Mar (frozen 50bp cell in the Santander daily); 7Y IRS not published; no quantified ECB/BoE pricing found.
- Global facts part 1: two figures recalled from memory by the agent were removed (see notes_global1.md).
- GPWB: 26 Feb change loaded on the 1 Mar report; 31 Mar change (29 Mar communique) quoted in text only (effective for April).
