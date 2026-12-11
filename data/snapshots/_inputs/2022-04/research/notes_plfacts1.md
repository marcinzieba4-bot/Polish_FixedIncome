# PIT facts 30 Mar - 13 Apr 2022 (seed R 31 Mar + reports 1-14 Apr 2022) - working notes (agent plfacts1)

Outputs (this folder):
- `baseline_poland.json` - state as of I = 30 Mar 2022 23:59 CEST for the seed report R 2022-03-31. Schema of `_inputs/2021-12/research/baseline_poland.json`, sections month-renamed (mpc_communication_to_30_mar, nbp_projection_mar2022, flash_cpi_expectation_mar, market_narrative_to_30_mar, calendar_upcoming_as_of_30_mar; mof.borrowing_needs_2022 / q1_auctions / april_plan / budget_execution / holders_and_retail). Added section `nbp_fx_interventions` (asked for in the task).
- `facts_poland_1.json` - schema of `_inputs/2021-12/research/facts_poland_1.json` (mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta). 64 facts, 11 digests.
- Builders `scripts/baseline.py`, `scripts/facts.py`; validator `scripts/validate.py`; helpers `wpfetch.sh`, `wpmerge.py`, `listparse2.py`, `fetch_arts.sh`, `art2txt.py` (text + quote tables), `skrot.py`, `g.py`, `show.py`. Raw data in `dl/` (untrusted), parsed in `work/` (wp_win.json 791 ISBnews posts 29 Mar-13 Apr, wp_base.json 3,493 posts 28 Dec-28 Mar, list.json PAP listing, arts.json 264 PAP articles).

## Validation (scripts/validate.py vs the 2021-12 templates)
0 errors. Warnings, all expected:
- Month-relative key names (renames mapped in the validator); digest/meta.windows/facts_per_window/gpwb.calendar_2022 keys are the 2022 dates.
- Projection years 2022-2024 (template 2021-2023); `nbp_fx_interventions` extra; mpc_decisions[2].note extra; bgk_pfr.new_funds extra; q1_auctions items carry extra keys (type, offer, demand_mn, additional_sale_mn) for sale auctions.
- 12 Apr auction: avg_price/min_price null (PAP table gives one yield/price per line), WZ1127 isin and yield null, WZ1131 yield null (price 93.50), additional_sale.offer_mn null, additional_sale.lines filled (template had none). noncomp_* = 0.0 placeholders (unknown).
- `data.consensus` / calendar `time` null where none exists.

## Windows (CEST, UTC+2 throughout)
| R | window |
|---|---|
| 2022-03-31 (seed) | 30 Mar |
| 2022-04-01 | 31 Mar |
| 2022-04-04 | 1-3 Apr |
| 2022-04-05 | 4 Apr |
| 2022-04-06 | 5 Apr |
| 2022-04-07 | 6 Apr |
| 2022-04-08 | 7 Apr |
| 2022-04-11 | 8-10 Apr |
| 2022-04-12 | 11 Apr |
| 2022-04-13 | 12 Apr |
| 2022-04-14 | 13 Apr |

## Sources and access (10 Dec 2026)
- PAP Biznes via strefainwestorow.pl: listing `?page=N` (p2640-2700 = 11 Apr back to 15 Mar; ~1.5 pages/day), articles fetched sequentially (exact times in `<time datetime>`). FX/FI pieces carry a quote table (EUR/PLN, USD/PLN, CHF/PLN, EUR/USD, **PS0424 / PS0527 / DS0432 = PAP's 2Y/5Y/10Y benchmarks in 2022**). Skrot digests (~17:20-19:10, next-morning repeats ~06:00). The proxy slowed to ~1 article/10-30 s at times.
- ISBnews via inwestycje.pl WP REST API (post time = upper bound). Thinner than 2021 (~40-80 posts/day); misses some GUS headlines.
- gov.pl/web/finance rating pages (page dates only): Fitch affirmation 18.02.2022, S&P affirmation 01.04.2022. gov.pl WZ notice 20.01.2022 (3.21%).
- gpwbenchmark.pl communique list (offset 520-560 = Dec 2021-May 2022) and cmn_id 1772 + PDF (29 Mar).
- Web search used only to locate the gov.pl rating pages.

## Key findings
- **Baseline**: reference 3.50% (lombard 4.00, deposit 3.00, rediscount 3.55, discount 3.60) since 9 Mar; reserve ratio 3.5% (8 Feb). 2022 decisions: 4 Jan +50 (2.25), 8 Feb +50 (2.75), 8 Mar +75 (3.50). March projection CPI 9.3-12.2% / 7-11% / 2.8-5.7% (central 10.8/9.0/4.2), GDP 3.4-5.3 / 1.9-4.1 / 1.4-4.0. NBP sold FX on 1, 2, 4 Mar; ECB EUR 10bn swap line 28 Mar. Feb CPI 8.5%, core 6.7%, wages 11.7%, industry 17.6%, PMI 54.7. Ratings: S&P A- stable (review Fri 1 Apr - known from PAP weekly 28 Mar), Fitch A- stable (18 Feb), Moody's A2 stable (29 Apr date - FLAG). MoF Q1: sales 27 Jan, 11 Feb, 24 Feb, 24 Mar; switches 13 Jan, 11 Mar. TBSP change 29 Mar: PS0527 enters (16 bonds) after 31 Mar.
- **April plan** PAP 31 Mar 15:02 (R 1 Apr): 12 Apr 2-4bn, 21 Apr 3-8bn; Q2 4-5 auctions 20-35bn.
- **CPI flash March 10.9%** vs 10.1% (R 4 Apr). **S&P affirmed A-/stable** Fri 1 Apr (R 4 Apr).
- **MPC 6 Apr +100bp to 4.50%** (PAP 14:52, R 7 Apr) vs 50bp consensus; **Glapinski 7 Apr**: not pre-emptive, CPI peak ~June, cuts possibly end-2023, may reinvest PS0422 (R 8 Apr).
- **12 Apr auction** (offer PAP 8 Apr 15:02 -> R 11 Apr; result 11:39 -> R 13 Apr): 4,000.697m / 5,765.227m; OK0724 36m 6.750%, PS1024 622.341m 6.728%, PS0527 1,748m 6.868%, WZ1131 30m at 93.50, DS0432 1,564.356m 6.261%, WZ1127 unsold; additional sale 583m (PS0527 43, DS0432 540).
- Market path (PAP intraday quotes PS0424/PS0527/DS0432, EUR/PLN): 30 Mar 5.51/5.59/5.18, 4.6525; 31 Mar 5.48/5.56/5.17; 1 Apr 5.59/5.70/5.30; 4 Apr 5.60/5.78/5.35; 5 Apr 5.62/5.80/5.36; 6 Apr 5.86/6.06/5.59; 7 Apr 6.12/6.32/5.80; 8 Apr 6.37/6.61/6.06; 11 Apr 6.58/6.80/6.22; 12 Apr 6.52/6.70/6.11; 13 Apr 6.24/6.40/5.84, 4.6423. Intraday, not closes.

## Flags
- S&P 1 Apr affirmation: gov.pl page date only (Friday-evening release, time assumed ~23:00); first dated text PAP 4 Apr 06:32 - placed R 2022-04-04 (strict alternative: R 2022-04-05).
- PAP results table of the 24 Mar auction prints Feb-24 yields (copy error) - not used; 24 Mar yields not captured.
- MRiPS 5.4% unemployment: PAP title dated 5 Apr (time not captured) -> R 6 Apr; ISBnews 6 Apr 09:34.
- The 6 Apr decision came at ~14:52 (earlier than the usual ~16:00 slot).
- Moody's 29 Apr review date taken from the agency calendar via the later gov.pl page - not seen in a pre-I source.
- ISBnews says the January reserve-ratio vote was 3-7; PAP names the 3 (Gatnar, Hardt, Zubelewicz) - consistent.
- No TBSP rulebook-change communique found in Jan-Apr 2022 (rule text not re-read; D session owns it).

## Gaps
- MoF offer/result PDFs not retrieved; no MoF DB (2022 master not available): noncompetitive fills, settlement (T+2 assumed), avg/min prices unknown; WZ1127 ISIN not established.
- Bank dailies (Santander/PKO/ING) not read directly; weekend 9-10 Apr digest has no Polish macro.
- MPC April voting record not yet published in the windows; remaining PS0422 outstanding not captured.
- nbp.pl/bgk.pl/pfrsa.pl not used.
