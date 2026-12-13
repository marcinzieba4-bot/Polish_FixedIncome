# January 2021 point-in-time reports (session M01)

19 reports (R = 4, 5, 7, 8, 11-15, 18-22, 25-29 Jan 2021) in `data/snapshots/2021-01-DD/`, chained from the entry seed
`seed/2020-12-30/` (R 30 Dec 2020, C 29 Dec, I 29 Dec 23:59; built with `src/seed_snapshot.py`, not published).

## Rebuild
```
python data/snapshots/_inputs/2021-01/tools/write_facts_jan.py      # research -> facts_days.json (per-day narrative)
python data/snapshots/_inputs/2021-01/tools/build_specs_jan.py      # research + facts_days -> specs/2021-01-DD.json
python data/snapshots/_inputs/2021-01/tools/write_seed_jan.py       # seed/seed_spec_2020-12-30.json
python src/seed_snapshot.py data/snapshots/_inputs/2021-01/seed/seed_spec_2020-12-30.json data/snapshots/_inputs/2021-01/seed/2020-12-30 <RAW>
  (then analytics, auction_study, floaters_linkers, quasi, core_compare, build_report on the seed folder, as run_chain.py does per day)
python data/snapshots/_inputs/2021-01/tools/run_chain.py            # 19 January snapshots
python data/snapshots/_inputs/2021-01/tools/check_reports.py        # look-ahead / text / audit checks
python src/hindsight.py 2021-01 --md
```
`paths.json` names the raw folder (BondSpot session pages `bondspot_<C>.json`, `core_<C>.json` from `fetch_core_asof.py`, `hist.json` =
D's `fixing_history_2020-08-24_2021-12-30.json`, truncated at C by pit_snapshot). A copy of the BondSpot/core raw files is in `seed/raw/`.

## Research (`research/`, agents' briefs in `BRIEF_agents.md`)
| File | Content |
|---|---|
| `fixings.json` + `notes_fix.md` | WIBOR/WIBID incl. O/N, T/N, S/W (GPW Benchmark 2020/2021 reference-rate PDFs, read from page images; 152/152 cross-checks vs the Santander daily), EURIBOR, PRIBOR, BUBOR, NBP table A, Catalyst closes of FPC/PFR lines (GPW Catalyst daily files) for the 20 C |
| `curves_pap_1.json`, `curves_pap_2.json` + notes | PLN IRS/FRA/CDS/PL-Bund 10Y from the Santander Bank Polska daily (Codziennik) archived at erste.pl (bid, LSEG/Refinitiv), PAP/Bloomberg cross-country table (strefainwestorow.pl, 2021 edition), PAP Biznes FX/FI afternoon piece (`pap_close`) |
| `xc_tables.json` + `notes_xc.md` | cross-country yields rebuilt from official daily series (cross-check / fallback; not used in the specs because the dated PAP table exists) |
| `facts_poland_1/2.json` + notes | Polish facts per window + the 29 Dec 2020 baseline (`baseline`), NBP purchase operations (`nbp_purchases`), PFR (`pfr`) |
| `facts_global_1/2.json` + notes | global facts per window + baseline of central banks, CPI, pricing |
| `Santander_Codziennik_2020-12-22.pdf` | last swap table before the holiday break (used by the seed) |

## Placement decisions and flags
- **Entry seed (R 30 Dec 2020)**: the Santander daily paused 23 Dec-3 Jan and no other dated source of 29 Dec PLN IRS/FRA closes was found:
  the seed uses the latest published table (22 Dec issue, 21 Dec close), labelled STALE in the IRS source and audit (bond yields are 29 Dec, so
  the seed's ASW carries the 22-29 Dec swap move, roughly -5 to -10bp).
- **Glapinski's "further cut possible in Q1 2021" preview** (NBP site, evening of 29 Dec, time unknown; first timed PAP item 30 Dec 08:44) is
  placed in R 4 Jan, not in the entry report.
- R 4 Jan (tables headed 31 Dec, printed "12/31/2019") and R 7 Jan (headed 6 Jan): C levels = printed level minus change column; CDS/spread not used on R 7 Jan.
- Santander PL IRS 4Y/5Y printed unchanged (0.50/0.65) 18-26 Jan, and the 21 Jan block equals 20 Jan: values kept as published and flagged in the IRS audit note.
- PL CDS 5Y is a static 50bp print all month (shown, flagged as static in the core text).
- PAP 2021 afternoon pieces quote at 15:10-16:40 (not at the close); on 4, 7, 11, 14 Jan the C value comes from the next day's piece (previous-session column).
- MoF: January plan/Q1 plan/2021 calendar 31 Dec (R 4 Jan); 7 Jan offer 4 Jan 15:14 (R 5); results 7 Jan (R 8); 22 Jan offer 20 Jan 15:12 (R 21); results 22 Jan 13:51 (R 25). Master rows (AS + SD) are added via `mof_ops_add`.
- NBP structural purchase 20 Jan (1.49bn; PFR0827 0.93bn) -> R 21 Jan; MPC one-day meeting 13 Jan (hold; FX interventions added) -> R 14; Glapinski conference 15 Jan -> R 18.
- WZ0124/WZ0126: 0.25% for 25 Jan-25 Jul 2021 (MoF notice 20 Jan 13:01) quoted from R 21, applied (`floaters_update`) from R 26; WZ0121 redeemed 25 Jan.
- TBSP.Index: portfolios of 30 Nov 2020 (seed) and 30 Dec 2020 (from R 4 Jan) from D's files; the 29 Jan change (communique 27 Jan 18:47) is quoted from R 28 and takes effect in February (M02).
- Engine limitation seen: WZ0121 (no fixing since Oct 2020, maturing 25 Jan) is priced from session mids, so its DM row is meaningless; ideas ignore WZ under 0.9Y.
