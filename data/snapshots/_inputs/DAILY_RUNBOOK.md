# Daily point-in-time report: runbook

One report per Warsaw session day R, built on the morning of R once the Erste Bank Polska *Codziennik* of R is online
(it carries the LSEG swap table headed C; uploads came between 08:30 and 09:34 in December 2026). Rules as for every
report in the series (README, "Point-in-time reports"): market data = the close of C, the previous session; qualitative
facts = only what was first published by I = 23:59 Warsaw on the evening before R; nothing later, no hindsight wording.

Worked examples of every input: `data/snapshots/_inputs/2026-12/` (research files, the agents' briefs and notes with
source URLs and access tricks, the day specs, the narrative writer `tools/write_facts_dec.py`).

## Steps

1. `python src/pit_day.py prep R`
   - fetches the BondSpot close of C, core curves to C and the fixing history into `dist/work/R/raw/` (not tracked);
   - writes the day spec `data/snapshots/_inputs/<YYYY-MM>/specs/R.json` (copied from the previous report's spec, dates
     moved on) and `dist/work/R/TODO.md` (every key to refresh, with its previous value);
   - refuses if the previous session's report is missing: build missing days first, oldest first, each as its own R;
   - flags new fixed-rate lines in the fixing (add `bonds_static_add`, as in the September 2026 PS1031 spec).
2. Research and fill every key listed in `_refresh` (same format as the previous value):

   | key | source (C = cut-off, R = report date) |
   |---|---|
   | wibor | https://gpwbenchmark.pl/dane-opoznione, row dated C (WIBOR and WIBID; O/N and S/W null since 1 Oct 2026; 1Y null from 22 Dec 2026 -> `wibor_1y_fallback` {value, date, note} with the last fixing, see the 2026-12-23 spec) |
   | polstr | https://gpwbenchmark.pl/wartosci_i_statystyki and /dane_opoznione: the latest index date whose value is published (next GPWB fixing day) before the R report; month-end rule: an index date at a month end more than 20bp below the previous one is skipped |
   | irs, fra, cds5y, pl_bund_10y | Erste Codziennik of R, page 2 (archive https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum, file https://www.erste.pl/regulation_file_server/download?id=ID&lang=pl_PL, curl -L with a browser user agent, `pdftotext -layout`). Use only the column headed C; set `header`, `src_label`, `published`; IRS 7Y stays null. No issue on R -> rebuild C's levels from the next issue's change column only in a later rebuild; for a same-day build skip the report and retry |
   | euribor | EMMI delayed rates of C (3M, 6M, 12M) |
   | pribor | CNB year file https://www.cnb.cz/en/financial-markets/money-market/pribor/fixing-of-interest-rates-on-interbank-deposits-pribor/year.txt?year=YYYY (five working days late -> `pribor_fallback` {3m, 6m, 1y, date, note}) |
   | bubor | MNB BUBOR of C |
   | fx | NBP table A of C (api.nbp.pl) as in the previous spec |
   | fpc | BGK FPC lines on Catalyst (gpwcatalyst.pl session statistics; biznesradar as a cross-check) at the C close |
   | pap | strefainwestorow.pl/wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw-tabela of R (rows stamped C; drop live US/JP rows; the US row comes from the core curves) |
   | pap_close | the PAP closing FX/FI piece of C on strefainwestorow.pl (afternoon, 16:50-17:40; titles do not always start "Dzień na FX/FI"): 2Y/5Y/10Y quotes and EUR/PLN |
   | new_facts_audit, facts, audit_updates, quasi_lede, quasi_takeaways | the window from the previous report's info cut-off to I: MoF (auction offers from their first dated mention, results, plans), NBP/MPC (decisions, comments, minutes), GUS data, ratings, BGK, GPW Benchmark communiques, abroad (Fed, ECB, BoE, CNB, MNB, NBR, US/EZ data, market moves). Sources: the PAP feed on strefainwestorow.pl, biznes.pap.pl, bank dailies (PKO, Erste, ING, Pekao, mBank, Millennium), nbp.pl, gpwbenchmark.pl; gov.pl often refuses automated fetches. Move each text on from the previous spec in the same style and length; `facts.macro.backdrop_text` = base sentence + the Poland digest of the window + " Abroad: " + the abroad digest (see `tools/wk_dec.py`) |

   Also: `mof_ops_add` rows for any auction or switch whose result was published in the window (row format of the
   2026-12-17 spec; the list is cumulative, so keep the earlier rows); `floaters_update` when a WZ coupon period starts;
   `index_portfolios` (file under `_inputs/<month>/`) when a GPWB communique takes effect at C; `hedge_note` if the
   hedge sentence no longer fits. A key that truly did not change goes into `"_unchanged": {"key": "reason"}`.
   Write the evidence (each fact with its publication time and URL, each market level with its source) to
   `data/snapshots/_inputs/<YYYY-MM>/research/daily/R.md`.
3. `python src/pit_day.py build R` with `PFI_S3_BUCKET`, `PFI_S3_PREFIX`, `PFI_CF_DIST`, `PFI_SITE` set (never written to
   the repository). It checks the spec (every `_refresh` key changed or explained; 1Y fallbacks present), builds the
   snapshot and its report, rebuilds the previous report's page and the archive, publishes R, the previous report and the
   archive (`publish_site.py --no-dashboard`: the live dashboard keeps its strategy card) and checks the live pages.
   Read `data/snapshots/R/dist/index.html` before publishing if anything in the build log looks odd (`--no-publish`).
4. Commit `data/snapshots/R/`, the spec, the research note and `data/snapshots/_archive_rows.json`; push.

Never publish a report whose market keys are copies of the previous day's. If a source for C is not out yet, stop and
retry later; if it cannot be found at all, use null with a note where the previous specs show that precedent (CDS,
spread, PRIBOR), otherwise skip the day and say so.
