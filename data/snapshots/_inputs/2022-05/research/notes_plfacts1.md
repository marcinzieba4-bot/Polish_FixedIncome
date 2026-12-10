# PIT facts 28 Apr - 15 May 2022 (seed R 29 Apr + reports 2-16 May 2022) - working notes (agent plfacts1)

Outputs (this folder):
- `baseline.json` - state as of I = 28 Apr 2022 23:59 CEST for the seed report R 2022-04-29. Same structure as the Dec 2021 `baseline_poland.json` (every item has `value`, `published`, `basis`, `src`); month-relative keys renamed: `mpc_communication_to_28_apr`, `nbp_projection_mar2022`, `flash_cpi_expectation_apr`, `market_narrative_to_28_apr`, `calendar_upcoming_as_of_28_apr`, `ratings.value.calendar_remaining_2022_after_28_apr`; `mof` holds `borrowing_needs_2022`, `apr_auctions` (list, replaces `nov_switches`), `may_plan` (replaces `december_plan`), `budget_execution`, `holders_and_retail`, plus extra `new_lines_2022`; `nbp_asset_purchases.value` keys `status/reinvestment/liquidity/glapinski`.
- `facts.json` - schema of the Dec 2021 `facts_poland_1.json` (mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta). 85 facts, 11 digests (R 29 Apr ... 16 May).
- Builders: `scripts/baseline.py`, `scripts/build.py`. Validator: `scripts/validate.py`; URL check `scripts/checkurls.py`. Helpers: `wpfetch.sh`, `merge.py`, `grep.py`, `show.py` (ISBnews), `listfetch.sh`, `listparse.py`, `artfetch.sh`, `art2txt.py`, `parseall.py`, `pshow.py`, `day.py` (PAP).

## Validation (scripts/validate.py vs the 2021-12 template)
0 errors, 10 warnings, all expected:
- switch `lines_bought_back` keys renamed: `tendered_mn (A8 presented for buy-back)` (MoF results PDF, not the DB), `outstanding_before_mn (May plan)`, `outstanding_after_mn (A7 MoF)`; `db_nk_fields_raw` carries the A9 non-competitive buy-back bids.
- mof_ops `budget_2022_amendment` (no `published`, like the template's `budget_2022_draft`, matched by key overlap).
- gpwb `calendar_2022` replaces `calendar_2021`; `stats_as_of_2022_04_26` replaces `stats_as_of_2021_11_25` (null values: 2022 communiques print no statistics).
- meta `windows` / `facts_per_window` keys are the May 2022 dates by construction.
- facts `src` is a string as in the template (several URLs joined with " ; ").
- `data.consensus` null where no consensus exists. min_price = avg_price (uniform-price switch). avg_yield null for WZ floaters.
2022 deviations by construction: no POLSTR/NZ, no GPWB sub-indices (lists empty), WZ lines are WIBOR 6M floaters; no FPC/PFR operation in the windows.

## Windows (CEST, UTC+2 throughout)
| R | window |
|---|---|
| 2022-04-29 (seed) | 28 Apr |
| 2022-05-02 | 29 Apr-1 May |
| 2022-05-04 | 2-3 May |
| 2022-05-05 | 4 May |
| 2022-05-06 | 5 May |
| 2022-05-09 | 6-8 May |
| 2022-05-10 | 9 May |
| 2022-05-11 | 10 May |
| 2022-05-12 | 11 May |
| 2022-05-13 | 12 May |
| 2022-05-16 | 13-15 May |

## Sources and access (10 Dec 2026)
- **PAP Biznes via strefainwestorow.pl** (exact times). Listing `https://strefainwestorow.pl/wiadomosci?page=N`: in Dec 2026 p2575 = 19-20 May 2022, p2610 = 2 May, p2618 ~ 28 Apr, p2654 = 7 Apr, p2688 ~ 23 Mar (~2 pages/day). Listing pages carry titles only (no times); article pages carry `datetime` (date + HH:MM) and an ISO stamp. Body in `field--name-field-body`. Plain curl; some requests hang - use `-m 25` and retries, one stream (~2-3 articles/min). 187 articles fetched (dl/art). The free feed has DZIEN NA FX/FI (morning + afternoon, quote table EUR/PLN, USD/PLN, CHF/PLN, EUR/USD and **PS0424 / PS0527 / DS0432** = PAP's 2Y/5Y/10Y benchmarks in 2022), Skrot digests (evening 18:05-18:50, 06:0x repeats, weekend ~20:00-20:25), TYDZIEN W KRAJU weeklies (25 Apr, 2 May, 9 May, 16 May), MoF/GUS/NBP headlines, opinion pieces. It lacks the Glapinski 6 May conference pieces (ISBnews used) and the April auction 'opis' bodies.
- **ISBnews on inwestycje.pl** via WordPress REST `https://inwestycje.pl/wp-json/wp/v2/posts?after=...&before=...&per_page=100&page=N&_fields=id,date,link,title,content`; 1,287 posts 20 Apr-16 May (work/wp_win.json) and 2,350 posts 24 Feb-19 Apr (work/wp_base.json). **Time offset check: `date` is Warsaw local (CEST) in 2022** - GUS 10:00 CPI flash posted 10:02, final CPI 10:03, PMI 09:38 - no +2h correction. Caveat: the 5 May decision post is stamped 17:35 although PAP had it at 16:12 and ISBnews' own statement post is 16:45 (post later edited/re-stamped) - PAP time used.
- **Santander Bank Polska daily (Codziennik), archived at erste.pl** - PDFs/text already downloaded by agent curves1 (read-only from `agent_may_curves1/dl/erste`, ids 164192-164233); the download URL carries a file-server stamp (`time20220428091419` = 09:14) used as publication upper bound; PDF CreationDate now carries `+02'00'` (local, 07:34-08:22). No daily on 2 May (holiday bridge).
- **MoF documents**: May plan PDF (podaz_spw_05_2022.pdf via the PAP attachment, CreationDate 29 Apr 10:25); 12 May switch results PDF (`42436608_2022 05 12_t_bond_switch_results.pdf`, CreationDate 12 May 11:27) - per-line prices, yields, demand, non-competitive fills, buy-back switch prices, presented amounts and outstanding after. gov.pl: WZ coupon pages, Moody's/Fitch/S&P communiques (page dates).
- **GPW Benchmark**: Portfel_TBSP.Index_2022_04_27.pdf (CreationDate 11:54, Last-Modified 17:22 CEST) and _2022_03_29.pdf; TBSP.Index Rules consolidated 21.01.22 (Resolution 9/2022, in force 20 Feb 2022).
- Web search only to locate/date: gov.pl rating communiques (Fitch 18 Feb, S&P 1 Apr, Moody's 29 Apr 2022), GPWB rulebook, MoF switch results PDF. Post-window search hits (later S&P/Fitch reviews, later rulebooks) ignored.
- Not used: nbp.pl, bgk.pl, pfrsa.pl, PKO/Millennium/mBank dailies (views via PAP/ISBnews).

## Key findings
- **Baseline (I = 28 Apr)**: reference 4.50% (lombard 5.00, deposit 4.00, rediscount 4.55, discount 4.60) from 7 Apr after +100bp on 6 Apr (consensus +50bp); reserve ratio 3.5% (8 Feb), remunerated at the reference rate. March projection CPI 10.8/9.0/4.2 (ranges 9.3-12.2 / 7.0-11.0 / 2.8-5.7), GDP 4.4/3.0/2.7. QE suspended; Glapinski 7 Apr did not exclude reinvesting PS0422 (25 Apr) - no reinvestment communique found. March CPI 11.0%, core 6.9%, wages 12.4%, industry 17.3%, retail 9.6%, PMI 52.7; Q4 GDP 7.3%. Ratings: Fitch A- stable (18 Feb), S&P A- stable (1 Apr), Moody's A2 stable with a scheduled review on Fri 29 Apr after 22:00. MoF: Q2 plan 4-5 sales 20-35bn + 1-2 switches; April sales 12 Apr 4,000.7m (+583m) and 21 Apr 6,764.8m (+777.5m); 61% of 2022 needs financed end-March; March budget deficit 0.3bn; non-residents 127.1bn end-Feb. BGK: no FPC tender in 2022 (27 Apr cancelled), 2022 cap 22.2bn. TBSP: 27 Apr communique, change after 29 Apr (no entries/exits, PS0527/DS0432/PS1024 units up). WZ: May/Nov lines 2.02% to 25 May, Jan/Jul lines 3.21% from 25 Jan. Narrative: gas cut-off 27 Apr, EUR/PLN ~4.69-4.72, SPW 6.2-6.7%, market pricing 7-7.5% terminal; borrower-relief plan (25 Apr), APK deficit 4.3% GDP, new FinMin Rzeczkowska.
- **April flash CPI 12.3%** vs 11.5% (29 Apr 10:00, R 2022-05-02); final 12.4% (13 May 10:00, R 2022-05-16). Core April (16 May) and Q1 GDP flash (17 May) fall in part 2.
- **MoF May plan** first dated PAP 29 Apr 15:03 (R 2022-05-02): switch 12 May + one sale 26 May 3-7bn, no T-bills; Skuza: 66% financed, accounts ~87bn.
- **MPC 5 May** (PAP 16:12, R 2022-05-06): +75bp to 5.25% (lombard 5.75, deposit 4.75, rediscount 5.30, discount 5.35; effective 6 May) vs +100bp consensus (16/17). Statement 16:30. **Glapinski 6 May 15:00** (R 2022-05-09): not the end of the cycle, no target, 'not saying no 6%', cuts hoped end-2023, CPI peak June-July.
- **12 May switch** (offer PAP 10 May 15:02, R 2022-05-11; result ISBnews 12:20, R 2022-05-13): sold 5,209.315m / demand 6,120.571m vs 4,259.771m bought back:

  | Line | Sold (m) | Stop price | Yield |
  |---|---|---|---|
  | OK0724 | 75.516 | 86.40 | 6.888% |
  | PS0527 | 792.755 | 86.15 | 7.120% |
  | WZ1127 | 1,732.843 (78.855 NK) | 95.34 | - |
  | WS0428 | 1,060.833 (161.007 NK) | 79.95 | 6.980% |
  | WZ1131 | 20.463 | 93.00 | - |
  | DS0432 | 1,526.905 (194.062 NK) | 64.50 | 6.765% |

  Bought back: OK0722 1,454.948m at 99.078, WS0922 1,253.353m at 100.173, WZ1122 1,151.88m at 100.290, PS0123 354.59m at 97.676, OK0423 45m at 94.644.
- **Ratings**: Moody's affirmed A2 stable on 29 Apr (evening) -> R 2022-05-02; nothing else.
- **Government measures**: borrower-support bill 10 May (credit holidays 4+4 months, WIBOR replacement from 2023 with POLONIA fallback, FWK +1.4bn; bank cost ~8.9bn in 2022; adoption targeted 17 May); new retail bonds (1Y at the reference rate, 2Y floater) announced 11 May, terms 25 May; Sejm PIT cut to 12% and electricity-excise extension to 31 Jul (12 May); shields likely extended (Buda 4 May, Muller 13 May). KPO milestones agreed (Muller 13 May), approval pending.
- **NBP/MPC**: Glapinski re-appointed 12 May 18:03 (234-223); Kotecki 9 May (more hikes, NBP retail bonds idea); Litwiniuk Sat 14 May (hikes too fast) -> R 2022-05-16; Feb vote record (6 May): only Lon against.
- **Market path (PAP FX/FI afternoon quotes; PS0424 / PS0527 / DS0432, EUR/PLN)**: 27 Apr 6.474/6.64/6.19, 4.7058; 28 Apr 6.51/6.66/6.18, 4.6893; 29 Apr 6.582/6.86/6.37, 4.6768; 2 May 6.665/6.92/6.40, 4.6967; 4 May 6.704/7.05/6.56, 4.6863; 5 May (17:55) 6.597/7.03/6.55, 4.6925; 6 May (17:30) 6.65/7.24/6.79, 4.7033; 9 May 6.723/7.38/6.98, 4.6812; 10 May 6.694/7.33/6.95, 4.6739; 11 May 6.67/7.30/6.90, 4.6640; 12 May 6.52/7.11/6.74, 4.6674; 13 May 6.399/7.07/6.78, 4.6854. Intraday PAP quotes, not official closes (curves agents own closes).

## Flags
- Moody's 29 Apr: release time not captured; placed in the 29 Apr-1 May window from the gov.pl page date and the PAP weekly's 'after 22:00' slot (published field '22:00' is the slot, not an observed stamp).
- ISBnews MPC decision post re-stamped 17:35 (PAP 16:12 used); ISBnews 12 May switch item reports demand (6,120.571m) as the buy-back amount (PAP/PDF: 4,259.771m).
- PAP 2Y benchmark is PS0424 in 2022 (PAP 'DZIEN NA FX/FI' tables); MoF's 2Y auction line is OK0724.
- Santander 10 May: Council has two vacancies (Lon's Sejm seat and one more) - composition not re-verified.
- ON0724/ON0527/ON1127/ON1131/ON0432 (issue letters 28 Apr) - non-market issue, amounts and recipient not stated; fungible from 17 May.
- WZ1127 current coupon and PS0527 coupon not re-checked.
- Baseline `flash_cpi_expectation_apr` uses the PAP weekly 25 Apr range (11.3-11.5%); the formal PAP survey (11.5%) was first seen on 29 Apr 09:47 (in-window).
- NBP reinvestment of PS0422 (25 Apr): unknown at I (no communique found).

## Gaps
- April auction yields (12/21 Apr) not captured (MoF result PDFs / PAP 'opis' not retrieved).
- MoF switch offer PDF (10 May) not retrieved; no report of a post-switch cash purchase.
- Glapinski conference from ISBnews only; no PAP pieces in the free feed.
- Fitch and S&P H2 2022 review dates and the June MPC date not re-checked (not needed inside part 1).
- PKO/Millennium/mBank/ING/Pekao dailies not read directly - views via PAP/ISBnews.
