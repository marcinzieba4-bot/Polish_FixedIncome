# Polish Fixed Income dashboard

Bond-by-bond analytics for Polish government bonds (POLGB), rendered as one self-contained HTML page:

- **Index duration**: modified/Macaulay duration, cash-flow yield, convexity, DV01, carry/roll and scenario P&L
  for GPWB 1-3Y (`GPWB-B1Y3Y`), GPWB 1-4Y (`GPWB-B1Y4Y`) and `TBSP.Index`. Computed from the official GPW Benchmark
  portfolios and cross-checked against the published index statistics.
- **Curve & asset swaps**: Nelson-Siegel-Svensson fit to Treasury BondSpot fixings; yield-to-IRS spreads by bond and tenor bucket.
- **Rich/cheap**: residual of each bond vs the fitted zero curve.
- **Roll yield, decomposed**: coupon income, pull-to-par, roll-down and repo funding as separate additive pieces (3M and 12M horizons), with breakevens.
- **Poland vs core markets**: curve steepness, carry+roll, central-bank stance and real rates (NBP, ECB, Fed, BoE, CNB, MNB, BNR),
  PL−DE/PL−US spread history, FX-hedged yields from EUR/PLN forward points, German/French/Italian/Spanish/Czech/Hungarian/US bonds
  asset-swapped and swapped into PLN/EUR (ASW now, 1M and 12M ago) vs POLGB, and POLGB vs Poland EUR Eurobonds.
- **Floaters, linkers & quasi-sovereigns**: WZ (6M WIBOR) and NZ (POLSTR) discount margins from a bootstrapped WIBOR forward curve,
  spread/rate duration, floater-vs-fixed-ASW by tenor; IZ real yields, breakevens and 12M carry vs nominals under CPI scenarios; BGK/PFR spreads.
- **Auctions & timing**: MoF calendar, recent auction results, measured auction-cycle behaviour, cash flows, index rebalances.
- **Assessment**: ranked trade ideas with entry timing and risks.

## Refresh

```bash
pip install -r requirements.txt
python src/fetch_bondspot.py 2026-11-09          # BondSpot fixing + session summary
python src/fetch_history.py 2026-08-03 2026-11-09 # optional: fixing history for the auction-cycle study
python src/auction_study.py                       # auction-cycle stats (add --xlsm to re-read the MoF database)
python src/analytics.py 2026-11-09               # -> data/analytics/analytics_YYYYMMDD.json
python src/fetch_swaps.py                        # PLN/CZK/HUF/EUR/USD swap curves + €STR OIS (BlueGamma, last close)
python src/fetch_core.py 2026-08-01              # Bund/UST curves, €STR, SOFR, EURIBOR, PAP cross-country table
python src/core_compare.py 2026-11-09            # -> data/analytics/core_YYYYMMDD.json
python src/floaters_linkers.py 2026-11-09        # -> data/analytics/fl_YYYYMMDD.json (WZ/NZ/IZ)
python src/quasi.py 2026-11-09                   # -> data/quasi.json (BGK FPC/FWSZ, PFR; prices hand-entered in the script)
python src/build_dashboard.py 2026-11-09         # -> dist/dashboard/index.html
python src/deploy.py                             # needs PFI_S3_BUCKET / PFI_S3_KEY (+ optional PFI_CF_DIST, PFI_CF_PATHS)
```

Inputs that are maintained by hand (sources are listed inside each file):

| File | What | Update |
|---|---|---|
| `data/market_inputs.json` | IRS pillars, WIBOR/POLSTR, repo/funding, NBP rates, macro notes | daily/weekly |
| `data/index_portfolios.json` | GPW Benchmark index units + official stats | monthly (after each "Portfele obligacji" communiqué) |
| `data/bonds_static.json` | coupons/maturities of fixed-rate POLGBs | when a new line is issued |
| `data/core/core_inputs.json` | central-bank rates/stance, CPI, EUR/USD swaps & OIS, EUR/PLN forward points, Poland Eurobond yields | weekly / after CB meetings |
| `data/calendar.json` | auctions, MPC, data, flows, index events | monthly (MoF supply plan) |

## Conventions

Annual coupons on the 25th, Act/Act ICMA accrual, annual-compounding yields, clean prices, T+2 settlement (Polish holidays).
Modified duration = Macaulay / (1 + y). Index statistics are market-value weighted at today's dirty prices.
Horizon returns hold the fitted zero curve fixed by time-to-cash-flow and keep each bond's z-spread residual constant.

Not investment advice.

## Point-in-time (retrospective) reports

A snapshot folder holds every input as it was known on a cut-off date, so a report can be rebuilt for a past date
without look-ahead. Example: `data/snapshots/2026-01-02/` (report date Fri 2 Jan 2026; market close 30 Dec 2025;
information published by 31 Dec 2025). `facts.json` carries every qualitative statement with its publication date and
an audit table; benchmarks, RV switches, rebalance projections and trade ideas are chosen by rules in `build_report.py`.

```bash
S=data/snapshots/2026-01-02
python src/fetch_bondspot.py 2025-12-30 --out $S/bondspot_20251230.json
python src/fetch_history.py 2025-08-25 2025-12-30 --out $S/fixing_history.json
python src/fetch_core_asof.py 2025-12-30 2025-08-25 $S/core_rates.json
python src/analytics.py 2025-12-30 --snap $S
python src/auction_study.py --snap $S
python src/floaters_linkers.py 2025-12-30 --snap $S
python src/quasi.py 2025-12-30 --snap $S
python src/core_compare.py 2025-12-30 --snap $S
python src/build_report.py $S                     # -> $S/dist/index.html
```

### Daily series (January 2026) and how to continue it

Snapshots exist for every session report from 2 Jan to 30 Nov 2026 (`data/snapshots/2026-MM-DD/`). From 7 Jan they are
generated by `src/pit_snapshot.py` from the previous snapshot plus a *day spec* holding the hand-collected, dated
inputs. The specs, the raw research (with source URLs and publication times) and the helper scripts are archived in
`data/snapshots/_inputs/2026-01-H1/` (7-15 Jan) and `data/snapshots/_inputs/2026-01-H2/` (16-30 Jan, incl. the GPWB communique for the 30 Jan change).
February inputs are in `data/snapshots/_inputs/2026-02/`; the 2 Feb spec switches to the post-30 Jan portfolios (`index_portfolios` key). March inputs are in `data/snapshots/_inputs/2026-03/` (2 Mar spec switches to the 27 Feb portfolios; WZ0330/WZ0930 coupons reset via `floaters_update` from 26 Mar; NBP reference 3.75% from the 5 Mar report). For April: load the 31 Mar communique (PS1026 leaves TBSP; PDF in `_inputs/2026-03/research/`, regenerated 30 Mar) as `index_portfolios` on the 1 Apr spec, and added PS0731 to `bonds_static.json` via the `bonds_static_add` spec key from the 9 Apr report (first fixing 8 Apr). April inputs are in `data/snapshots/_inputs/2026-04/` (twenty reports; no session on 3 and 6 Apr; Erste tables for 9, 14 and 23 Apr rebuilt from the next issue's change columns, see `tools/build_specs_apr.py`). May (done): the 4 May spec loads the 30 Apr portfolios; DS0436 (5.25%, coupon back-solved from its first fixing) joins from the 12 May report and OK0129 from 29 May (`bonds_static_add`); the WZ May/Nov lines reset to 3.96% from the 26 May report (`floaters_update`). May inputs are in `data/snapshots/_inputs/2026-05/` (Erste: 4 May issue headed 01.05 = 30 Apr closes; 5 May PL IRS table stale after the UK holiday, so the 30 Apr swaps are carried for that report). June (done): the 1 Jun spec loads the 29 May portfolios; no new fixed-rate line (no `bonds_static_add`) and no WZ reset; no session on Corpus Christi (4 Jun), so the 5 Jun report uses the 3 Jun close (T+2 = 8 Jun). June inputs are in `data/snapshots/_inputs/2026-06/` (21 reports; agents' brief in `research/BRIEF_agents.md`). The 3 Jun switch enters via `mof_ops_add` as S/AZ + O/AZ rows from the 5 Jun report (MoF database row, same-day release assumed); MoF offers and the 17 Jun additional sale are used only from their first dated mention; the 2Y benchmark rolled WS0428 -> PS0728 on 12 Jun. July (done): the 1 Jul spec loads the 30 Jun portfolios (OK0129 joins TBSP, 1-3Y and 1-4Y; OK0127 leaves TBSP; stats from the PDF regenerated 29 Jun); no new fixed-rate line and no WZ reset; DS0726 matured 25 Jul (dropped by the redemption-week rule from the 17 Jul report); US holiday 3 Jul (US row from the 2 Jul Treasury curve). July inputs are in `data/snapshots/_inputs/2026-07/` (23 reports). The 10 Jul T-bill result is the MoF database row (same-day release assumed) and is quoted in text only; ARP capital bonds (14 and 20 Jul) are not auction rows. August (done): the 3 Aug spec loads the 31 Jul portfolios (PS0729 joins 1-3Y, PS0730 joins 1-4Y, DS0727 leaves); no new fixed-rate line fixed in August; WZ1126 leaves the BondSpot fixing on 25 Aug (the floater engine falls back to session mids); MPC summer break. August inputs are in `data/snapshots/_inputs/2026-08/` (21 reports). The 12 Aug switch enters as S/AZ + O/AZ rows from the 13 Aug report; the 26 Aug offer was first reported on the auction morning and enters with the result (27 Aug). September (done): the 1 Sep spec loads the 31 Aug portfolios; PS1031 (4.75%, 25 Oct 2031, PL0000119426) joins via `bonds_static_add` from the 29 Sep report (first BondSpot fixing 28 Sep); WZ0330/WZ0930 reset to 3.88% via `floaters_update` from the 28 Sep report (MoF notice 22 Sep). Erste special cases (`tools/build_specs_sep.py`): 1 Sep PL IRS stale after the UK holiday (28 Aug levels carried, as on 5 May); 11 and 25 Sep rebuilt from the next issue's change column (as in April). September inputs are in `data/snapshots/_inputs/2026-09/` (22 reports). October (done): the 1 Oct spec loads the 30 Sep portfolios (PS1031 enters TBSP). WIBOR/WIBID O/N and S/W are no longer fixed after 30 Sep: from the 1 Oct spec `wibor.on` is null and `pit_snapshot.py` labels the overnight row with the latest usable POLSTR. POLSTR month-end rule (`tools/build_specs_oct.py`): an index date in the last days of a month that prints more than 20bp below the previous one is skipped for the previous index date (covers the two-day quarter-end dip of 29-30 Sep). No new fixed-rate line and no WZ reset; PS1026 matured 25 Oct and OK0127 left the BondSpot fixing on 26 Oct; the new POLSTR floater NZ0332 (Mar 2032, first sold 14 Oct) is in the auction rows but not in the floater engine (as before, only NZ0928 is priced). The 2 Oct T-bill result is quoted in text only. Erste special case: the 14 Oct issue reprinted the 12 Oct tables, so the 13 Oct levels are rebuilt from the 15 Oct issue's change column (CDS and spread not used). October inputs are in `data/snapshots/_inputs/2026-10/` (22 reports; research from six agents, `research/BRIEF_agents.md`; `tools/run_chain.py` runs a month's chain, `tools/gen_wk.py` + `tools/pricing_oct.py` write the backdrop files). November (done): the 2 Nov spec loads the 30 Oct portfolios (PS0527 leaves TBSP; DS1029 joins 1-3Y, DS1030 joins 1-4Y); the 12 Nov switch enters as S/AZ + O/AZ rows from the 13 Nov report; WZ1127-WZ0533 reset to 3.98% via `floaters_update` from the 26 Nov report (MoF notice 20 Nov); WZ1126 matured 25 Nov (no fixing since August); no session on 11 Nov, so the 12 Nov report uses the 10 Nov close (Erste 12 Nov tables headed 11.11 carry the 10 Nov levels). November inputs are in `data/snapshots/_inputs/2026-11/` (20 reports). December (done, built 27 Dec 2026): the 1 Dec spec loads the 30 Nov portfolios (no TBSP entries or exits; NZ0332 enters BWZ); no new fixed-rate line and no WZ reset (the WZ0330/WZ0930 reset falls on 25 Mar 2027); the 9 Dec sale enters as S/AS + OB rows from the 10 Dec report and the 16 Dec switch as S/AZ + O/AZ rows from the 17 Dec report. Erste published no daily on 11 Dec, so the 11 Dec report's swap levels are rebuilt from the 14 Dec issue's change column (CDS and the 10Y spread not quoted). WIBOR 1Y is no longer fixed from 22 Dec 2026 and the CNB PRIBOR file lags five working days: the spec keys `wibor_1y_fallback` and `pribor_fallback` give `pit_snapshot.py` the last published fixing, labelled in the report (23 Dec for WIBOR 1Y; 18-23 Dec for PRIBOR, which a rebuild after the CNB file catches up would fill). The 30 Dec GPWB communique, the Q1 2027 supply plan and the January retail offer were published after 22 Dec and are not used. December inputs are in `data/snapshots/_inputs/2026-12/` (17 reports, 1-23 Dec; research from seven agents, `research/BRIEF_agents.md`; the per-day narrative brief in `research/BRIEF_writer.md`). For the 28-31 Dec reports: load the 30 Dec communique as `index_portfolios` on the 31 Dec spec once it is published.

Conventions for report date R (pre-open):
- market cut-off C = previous Polish session close; info cut-off = evening before R;
- PLN IRS/FRA = LSEG bid table headed C in the Erste Codziennik of R (only those levels, never its commentary);
- cross-country yields = PAP/Bloomberg table on strefainwestorow.pl of R morning, rows stamped C (live US/JP rows dropped, US from the Treasury curve);
- POLSTR index dates published on or after R are not used; SOFR is cut one day before C;
- every fact sits in the window in which it was first published (`research/facts_*.json`).

```bash
J=raw_dir            # holds bondspot_YYYYMMDD.json, hist.json, core_YYYYMMDD.json for the cut-off
python src/fetch_bondspot.py $C --out $J/bondspot_${C//-/}.json
python src/fetch_history.py 2026-01-05 $C --out $J/hist.json     # start from a copy of the previous fixing_history.json
python src/fetch_core_asof.py $C 2025-08-25 $J/core_${C//-/}.json
python src/pit_snapshot.py data/snapshots/$PREV data/snapshots/$R spec_$R.json $J
# then analytics / auction_study / floaters_linkers / quasi / core_compare / build_report as above
```

### 2021 series (retrospective year, built month by month)

Snapshots exist for every 2021 session report (`data/snapshots/2021-MM-DD/`, 251 reports, 4 Jan - 30 Dec 2021) under
the same point-in-time rules. They were built by one session per month in parallel; the coordination brief, with the
2021 calendar and the differences from 2026, is `data/snapshots/_inputs/2021/BRIEF_2021.md`.
- Master data, as-of dated (bonds, WZ coupon periods, IZ0823, TBSP portfolios per periodic change, MoF operations and
  supply plans, BGK FPC / PFR lines, calendar): `data/snapshots/_inputs/2021-master/`.
- Engine notes (seed spec schema, replicas of the TBSP 1-3Y / 1-4Y buckets, which GPW did not publish in 2021, tests):
  `data/snapshots/_inputs/2021-engine/ENGINE_2021.md`.
- Each month's research, day specs, entry seed and hindsight: `data/snapshots/_inputs/2021-MM/`. A month starts from a
  seed snapshot (the previous month's last report) built from master data, then chains with `pit_snapshot.py`.
- 2021 differences: no POLSTR/NZ (`"polstr": null`, WIBOR O/N, T/N, S/W used); PLN IRS/FRA from the Santander Bank
  Polska Codziennik (archived at erste.pl); cross-country yields from the PAP/Bloomberg table on strefainwestorow.pl;
  NBP reference rate 0.10% until the 6 Oct hike (0.50%), then 1.25% (3 Nov) and 1.75% (8 Dec).

```bash
python src/seed_snapshot.py SEED_SPEC.json data/snapshots/$SEED_R RAW_DIR     # a month's entry snapshot
python src/refresh_master_rows.py data/snapshots/2021-*                       # re-derive quasi/floater/bond rows as of C
python src/hindsight.py 2021-MM --hist data/snapshots/_inputs/2021-10/hindsight_inputs/fixing_history_2022-01.json \
  --hist data/snapshots/_inputs/2021-12/hindsight_fixings_2022-01-03_2022-04-08.json \
  --irs data/snapshots/_inputs/2021/hindsight/irs_horizons_2021-06_2022-04.json --out data/snapshots/_inputs/2021/hindsight
python data/snapshots/_inputs/2021/tools/aggregate_hindsight.py              # year table
```

The year review (what the reports said vs what happened, scored at 1M and 3M) is
`data/snapshots/_inputs/2021/HINDSIGHT_2021.md`; hindsight files use later data and are never shown inside a report.

### H1 2022 series (continuation, built month by month)

Snapshots exist for every session report of January-June 2022 (`data/snapshots/2022-MM-DD/`, 124 reports, 3 Jan - 30 Jun
2022). The series chains from the last 2021 report (30 Dec 2021), under the same point-in-time rules. As in 2021, one session
built each month in parallel and a separate session built the master data; the coordination brief, with the H1 2022
calendar and the differences from 2021, is `data/snapshots/_inputs/2022/BRIEF_2022H1.md`.
- Master data for 2022, as-of dated: `data/snapshots/_inputs/2022-master/`. `refresh_master_rows.py` picks the master
  by the report's cut-off C (`MASTERS`: 2021-master to 31 Dec 2021, 2022-master from 1 Jan 2022); `seed_snapshot.py` and
  `hindsight.py` default to the master of the year in question.
- Each month's research, day specs, entry seed, notes and hindsight: `data/snapshots/_inputs/2022-MM/`.
- Engine change: a day spec may carry `cpi_scenarios` (+ `cpi_scenarios_note`). It replaces the linker CPI scenarios
  (the second one is central) once a new NBP projection or forecast is published (used from R 1 Mar and R 9 Mar 2022).
- 2022 is still without POLSTR/WIRON/NZ (`"polstr": null`); TBSP sub-indices use the 1-3Y / 1-4Y bucket replicas;
  IRS/FRA and cross-country yields come from the same sources as 2021. NBP reference rate 1.75% at the start, then
  2.25% (4 Jan), 2.75% (8 Feb), 3.50% (8 Mar), 4.50% (6 Apr), 5.25% (5 May), 6.00% (8 Jun).

```bash
python src/hindsight.py 2022-MM --hist data/snapshots/_inputs/2022-master/hindsight/fixing_history_2022-07-01_2022-10-14.json \
  --irs data/snapshots/_inputs/2022-master/hindsight/irs_horizons_2022-07_2022-10.json --out data/snapshots/_inputs/2022/hindsight --md
python data/snapshots/_inputs/2022/tools/aggregate_hindsight.py              # half-year table
python data/snapshots/_inputs/2022/tools/gate_tests.py                       # ex-ante rule tests (incl. the 2021 rules, out of sample)
```

The half-year review (scores at 1M and 3M, whether the 2021 review's rules held up, what separated winners from losers) is
`data/snapshots/_inputs/2022/HINDSIGHT_2022H1.md`; hindsight files use later data and are never shown inside a report.

### 2022 second-half series

The July–December 2022 pre-open replay covers 127 Warsaw sessions and follows the same prior-close and publication cutoffs.
[Rebuild steps, coverage and the half-year review](data/snapshots/_inputs/2022-H2/README.md) are stored with the month inputs.
These reports carry the full market tables, swap analytics and rule-based ideas, a dated-context section
(core-market levels with observation dates, European bond closes and new dated releases since the previous report)
and the same commentary fields as H1 2022: MPC and pricing notes, macro backdrop with the prior session's recap,
fiscal and funding notes, projections, supply plan, event calendar, central-bank table and core-market note. The
commentary is composed from 967 dated, sourced facts in `data/snapshots/_inputs/2022-H2/narrative/` (researched
12 Dec 2026); `tools/narrative.py` uses only facts published by 23:59 Warsaw on the evening before each report and
stops the build if a later one slips through. Swap levels in ten reports (15 Jul, 5, 19 and 23 Sep, 18 and 20 Oct,
27–30 Dec) are prior-close values recovered from later publications (about ±1–2 bp), as their audit rows and page
notes state; no dated source was found for the 9x12 FRA closes behind the 27–29 Dec reports.

Build these pages with the replay tool (rebuild steps in its README). `src/build_report.py` alone produces the same
tables but omits the dated-context section, the swap-estimate notes and the commentary.

### Daily archive

`python src/build_archive.py` builds `dist/archive/index.html` (all point-in-time reports by month with key numbers and two
charts) and injects previous / archive / next links into every report and an archive link into the live dashboard
(idempotent). `python src/publish_site.py` uploads the dashboard, the archive and all reports and issues one CloudFront
invalidation (targets from `PFI_S3_BUCKET`, `PFI_S3_PREFIX`, `PFI_CF_DIST`). After adding new daily reports, run both.
The archive holds 1,498 reports from 4 Jan 2021 to 23 Dec 2026: 251 in 2021, 251 in 2022, 250 in 2023, 249 in 2024,
249 in 2025 and 248 in 2026.
`dist/` is not tracked. `build_archive.py` takes the row of every report not built in the checkout from the committed
`data/snapshots/_archive_rows.json` (refreshed on each full build), so a fresh clone rebuilds the complete archive after
building only its new reports; nav links are injected only into the pages built locally. Publish with
`publish_site.py --no-dashboard` to keep the strategy card on the live dashboard (`--month=YYYY-MM` or `--dates=D1,D2`
limit the upload to those reports).
Previous / next links run as one chain through all of them; a gap of more than 10 days between reports would end it.

Daily continuation (from 28 Dec 2026). `python src/pit_day.py prep R` fetches the raw market inputs for one report date and
writes its day spec (copied from the previous report's spec, with a `_refresh` list of the keys to re-read) and a TODO;
after the research, `python src/pit_day.py build R` checks that every listed key was refreshed, builds the snapshot and
report, rebuilds the previous report's page and the archive (rows of reports not built locally come from the committed
`data/snapshots/_archive_rows.json`), publishes the two reports and the archive with `--no-dashboard` and checks them
live. The steps, sources and rules are in `data/snapshots/_inputs/DAILY_RUNBOOK.md`; the weekday morning scheduled task
follows it.

### 2023–2025 series and look-ahead checks

The 2023, 2024 and 2025 reports are built from dated year inputs by `src/build_retrospective.py` (see
`data/snapshots/_inputs/2023/README.md` and its 2024/2025 siblings). `python src/check_future_invariance.py [YEAR ...]`
rebuilds every 2023–2025 report from a copy of the inputs cut at that report's cutoffs and compares it with the full
build; it exits with 1 if any report changes.

The 2023, 2024 and 2025 reports also carry a desk-commentary card and rule-based trade ideas (added 13 Dec 2026).
The commentary is composed by `src/narrative.py` from dated, sourced items in
`data/snapshots/_inputs/<year>/narrative/`: for 2023, 2,254 items, 70 central-bank decisions, 78 peer CPI releases and
460 calendar entries; for 2024, 2,387 items, 70 decisions, 79 CPI releases and 418 calendar entries; for 2025, 2,544
items, 70 decisions, 89 CPI releases and 397 calendar entries. Each report uses only items published by 23:59 Warsaw
time on the evening before it, and calendar events only once they were announced. The card covers MPC decisions and
comments with the FRA pricing of the report's swap bulletin, the macro backdrop with the previous session's recap,
projections, budget, financing, ratings and MoF supply, a central-bank table and a two-week calendar. The ideas
(`src/retrospective_ideas.py`) follow the 2021–2022 rules: carry per year of duration, the same-duration Z-spread switch,
the widest long bond–swap spread, the best floater margin, the linker breakeven when one exists and the negative-carry
screen of bonds under a year. The future-data check drops the later commentary entries too. The 2026 reports carry the
same kind of commentary in their "Bottom line" section, written by the daily pipeline.

Look-ahead audit (11 Dec 2026). Text first published after the report's information cutoff was corrected in the
snapshots, day specs and fact writers:
- MPC quotes on 20 and 25 Feb, 12, 20 and 23 Mar and 14 Apr 2026;
- the end-February budget-account figure on 2–6 Mar 2026;
- audit notes asserting no switches or buybacks beyond the cutoff (12–29 Jan 2026);
- the auction audit row on 1–23 Apr 2021;
- the November 2022 sub-index start date in the 2022 H1 index metadata.

The July–December 2022 snapshots were checked the same way on 12 Dec 2026: no text or market value postdates its
cutoff, and the 1–3Y and 1–4Y index portfolios first appear on 28 Nov 2022 (published 22 Nov).

Unpublished index rebalances no longer blank the 2023 durations. Deployed copies change only after the affected reports
are rebuilt and the site is republished.

## Strategy: duration-neutral RV overlay vs TBSP

`STRATEGY.md` describes a TBSP-benchmarked strategy built from the point-in-time reports. It is a TBSP replica plus
DV01-neutral sleeves (structural rich/cheap, NBP policy-anchor curve), one rare capped duration tier, execution rules
for auctions and index month-ends, and structural carry sleeves (WZ floater swap, long-end ASW, BGK FPC, EUR issuer
basis, IZ breakeven). It also reports a backtest on Sep 2025 – Mar 2026 (training) and Apr – Dec 2026 (out of sample).

```bash
python src/strategy_data.py --rebuild     # daily panel from data/strategy/fixing_history_full.json (~10 min)
python src/strategy_backtest.py --grid    # -> data/strategy/backtest.json
python src/build_strategy_page.py         # -> dist/strategy/index.html (charts)
```

The same rules re-run over the whole 2021–2026 retrospective archive (section 0 of `STRATEGY.md`):

```bash
python src/strategy_history.py                    # -> data/strategy/history/inputs.json
python src/strategy_data.py --rebuild --history   # 1,580-session panel (~13 min on 4 cores)
python src/strategy_history_backtest.py           # -> data/strategy/history/backtest_history.json
python src/strategy_history_backtest.py --s6      # S6 auction sleeve + adopted mix at model / your costs only (~15 s)
python src/strategy_history_backtest.py --lev     # S6 leverage x bid/ask 0.04-0.10 x funding (AUCTION_LEVERAGE.md) (~30 s)
python src/strategy_history_backtest.py --report  # complete report: sleeves + portfolios x bid/ask 0.04-0.10, risk stats (REPORT.md) (~10 s)
python src/strategy_insample.py                   # in-sample study (auctions, reshuffle, ASW, curve, roll-down) -> INSAMPLE.md tables
```

### Live run and the daily strategy desk (from 14 Dec 2026)

The adopted mix (Portfolio B: S1 + S5b + S6 at 0.5 dur-yr, hybrid funding, bid/ask 0.06, switches at one spread) runs
live after every BondSpot close. The result is the "What to do now" card at the top of the dashboard: the trades for
the coming closes with tickets, the reasons, the market background, the book and the record. The "Strategy document"
button on the dashboard opens `REPORT.md` rendered at `/polishfi/strategy/`.

```bash
python src/strategy_live.py            # fetch new fixings, extend the history panel, run, -> data/strategy/live/today.json
python src/build_strategy_desk.py --page <dashboard.html> --out dist/polishfi/index.html   # card + button (idempotent)
python src/build_strategy_doc.py       # REPORT.md -> dist/polishfi/strategy/index.html
python src/publish_strategy_desk.py    # download the live dashboard, insert the card, upload both pages, check live
```

Hand-kept inputs, all in `data/strategy/live/`:
- `events.json`: every MoF sale or switch auction (S6 needs the date three sessions ahead), NBP decisions, the next MPC
  meeting, new TBSP communiqués and statics for any new fixed-rate line. Give each row a source.
- `notes.json`: the day's market background (news, supply, MPC), with sources. The card shows it only when it is dated
  for the same close or later.

Trade blotter (`data/strategy/live/blotter.json`, append-only, from 14 Dec 2026). Each run books the trades of every new
close: trade = the engine's target position at that close minus the booked position, per sleeve and bond, executed at
the BondSpot fixing (clean price and yield recorded) and charged the model spread (3 ticks per side; switch packages pay
one spread). The opening book is the engine's position at the 11 Dec close. The booked book is marked to market every
session (carry and repo included), so its P&L matches the live record (−6.8bp booked vs −6.7bp engine to 23 Dec).
Booked rows are never rewritten: a late input change (say, an auction date added after the fact) shows up as a
correcting trade at the next close. The card's "Trade blotter" table shows the net execution per bond for the last
eight closes, i.e. all sleeves summed as one would deal it, with the sleeve split and the reason. Re-weights under
0.05% of NAV per bond are booked but not listed.

`publish_strategy_desk.py` reads its targets from `PFI_S3_BUCKET`, `PFI_S3_PREFIX`, `PFI_CF_DIST` and `PFI_SITE`. They
are not stored in this repository. A weekday scheduled task runs all of this each morning (after the Erste daily, see
below), books the previous close's trades and commits the outputs.
The live run adds the 9 Dec 2026 sale, which the report's inputs (to 25 Nov) did not have. That moves the 2021–2026
total by +0.9bp, to +646bp at 0.06.
