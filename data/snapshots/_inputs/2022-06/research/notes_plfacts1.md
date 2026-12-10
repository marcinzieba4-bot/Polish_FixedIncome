# PIT facts 30 May - 14 Jun 2022 (seed R 31 May + reports 1-15 Jun 2022) - working notes (agent plfacts1, June 2022)

Outputs (this folder):
- `baseline_poland.json`: state as of I = 30 May 2022 23:59 CEST for the seed report R 2022-05-31. It uses the 2021-12 baseline structure. Every item has `value`, `published`, `basis` and `src`. Month-relative keys are renamed: `mpc_communication_to_30_may`, `nbp_projection_mar2022`, `flash_cpi_expectation_may`, `market_narrative_to_30_may`, `calendar_upcoming_as_of_30_may`, `ratings.calendar_remaining_2022_after_30_may`. In `mof`: `borrowing_needs_2022`, `may_auctions` (replaces `nov_switches`; it holds the 12 May switch and the 26 May sale) and `june_plan`. In `bgk_pfr`: `june` (replaces `december`) and an extra `fwsz` key.
- `facts_poland_1.json`: exact 2021-12 schema (mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta). It holds 81 facts and 12 digests.
- Scripts: `scripts/baseline.py`, `scripts/build.py` (mof_ops/new_series/bgk/gpwb/wz to work/part_a.json), `scripts/build2.py` (facts/digest/mpc/data/meta, writes the final file), `scripts/validate.py`. Helpers: `wpfetch.py`, `wp.py`, `listparse.py`, `kw.py`, `art2txt.py`, `arts2json.py`, `show.py`, `quotes.py`, `fetcharts.sh`, `common.py`.

## Validation (scripts/validate.py vs the 2021-12 templates)
Result: 0 errors and 117 warnings. All warnings are expected:
- `meta.windows` / `facts_per_window`: the date keys differ by construction (about 56 warnings).
- The 10 Jun switch lines have `min_price` filled (the 2021 template had null). For a single-price switch, min = avg, taken from the MoF DB. `avg_yield` is null for the WZ floaters.
- `lines_bought_back` key `outstanding_before_mn (June plan)` replaces `(December plan)`.
- The mof_ops item `sale (PLAN ONLY ...)` for 23 Jun has no 2021-12 counterpart. It uses the plan-only sale variant of the 2021-06/2026 templates (keys date, type, settlement, offer_mn, planned_offer_in_monthly_plan_mn, monthly_plan_published, announced, announced_window_report_date, series_offered, results_published, window_report_date, comment, src).
- `budget_2023_assumptions` matches the template's `budget_2022_draft` by its key list.
- gpwb: `calendar_2022` and `stats_as_of_2022_05_26` (null values) replace the 2021 keys.
- Baseline: the renamed month-relative keys listed above. In `nbp_asset_purchases`, `fine_tuning` replaces `nbp_29_nov_communique`. `data_latest` consensus is null where there is no consensus.

## Windows (CEST, UTC+2 throughout)
| R | window |
|---|---|
| 2022-05-31 (seed) | 30 May |
| 2022-06-01 | 31 May |
| 2022-06-02 | 1 Jun |
| 2022-06-03 | 2 Jun |
| 2022-06-06 | 3-5 Jun |
| 2022-06-07 | 6 Jun |
| 2022-06-08 | 7 Jun |
| 2022-06-09 | 8 Jun |
| 2022-06-10 | 9 Jun |
| 2022-06-13 | 10-12 Jun |
| 2022-06-14 | 13 Jun |
| 2022-06-15 | 14 Jun |

## Sources and access (10 Dec 2026)
- **PAP Biznes via strefainwestorow.pl** (exact times):
  - Listing `https://strefainwestorow.pl/wiadomosci?page=N`. p2450 = 4 Aug 2022, p2520 = 21 Jun, p2560 = 26 May, p2625 = 25 Apr, about 1.5 pages per day. Pages 2522-2625 were fetched (-P 2 to 4; some fetches failed and were retried).
  - 3,120 titles were parsed (work/list.json) and 352 articles fetched (dl/art, work/arts.json).
  - Article time is in `<time class="pr-1" datetime="HH:MM">`. The body is in `field--name-field-body` (the 2021 body selector no longer works).
  - Feeds: 'DZIEN NA FX/FI' morning and afternoon quote tables, Skrot digests (evening about 18:15-18:55, plus 06:0x repeats and weekend editions 5 Jun 20:17 and 12 Jun 21:10) and the 'TYDZIEN W KRAJU' weeklies of 30 May, 6 Jun and 13 Jun.
  - **PAP 2Y/5Y/10Y benchmarks** were PS0424 / PS0527 / DS0432 until 10 Jun 09:23. From the 10 Jun 15:55 table the 2Y line is **OK0724**: earlier columns were relabelled, and OK0724 at 9:23 shows 7.120 = the PS0424 value.
- **ISBnews on inwestycje.pl**, via the WordPress API (`after`/`before`, `per_page=100`, `_fields=id,date,link,title,content`):
  - 832 posts for 29 May-15 Jun (work/wp_win.json) and 4,122 posts for 1 Mar-28 May (work/wp_base.json).
  - A `search=` query was used to look for sovereign-rating posts.
- **Santander Bank Polska daily (Codziennik), archived at erste.pl**:
  - Archive group ids are `"05-2022"` and `"06-2022"` (MM-YYYY).
  - 15 PDFs were read (25 May-14 Jun). CreationDate is 05:48-07:40 UTC, i.e. 07:48-09:40 CEST.
  - Its 2L/5L/10L table uses **DS1023 / DS0726 / DS0432**, which differ from PAP's lines.
  - There are two 15 Jun files (part 2, not used).
- **MoF**:
  - The gov.pl June plan page (date 31.05) and its attachment PDF (CreationDate 30 May 12:41 UTC).
  - The WZ coupon pages: 20.05.2022, 6.68%; 20.01.2022, 3.21%.
  - The current **Obligacje_Hurtowe.xlsm** (gov.pl/attachment/d12c559c-...; work/mofdb_2022.json, rows Mar-Jun 2022). It was used ONLY for per-line demand, non-competitive amounts and prices of the 12 May, 26 May and 10 Jun operations and for the OB transfer rows; every total equals a same-day dated report.
- **GPWB**: Portfel_TBSP.Index_2022_05_27.pdf (Last-Modified 27 May 17:28 CEST) and _2022_04_27.pdf for the comparison.
- **Web search**, used only for dating:
  - Fitch affirmation 18 Feb 2022 and S&P 1 Apr 2022 (gov.pl/web/finance notices).
  - The 2022 MPC schedule (8 Jun, 7 Jul; one-day meetings; schedule of 3 Nov 2021) from a bankier.pl table and an NBP letter.
  - Moody's 29 Apr comes from the PAP weekly of 2 May.
- Not used: nbp.pl, bgk.pl, pfrsa.pl. PKO, Millennium, ING and Pekao dailies were not used; their views come through PAP FX/FI.

## Key findings
- **NBP rates (baseline)**:
  - Reference 5.25%, lombard 5.75%, deposit 4.75%, rediscount 5.30%, discount 5.35%, from 6 May. This was a one-day meeting on 5 May; PAP 16:12 against a +100bp consensus. Glapinski held his conference on Fri 6 May.
  - The reserve ratio is 3.5%, decided 8 Feb 2022. Its remuneration was not verified.
  - March projection: CPI 9.3-12.2% in 2022, 7-11% in 2023 and 2.8-5.7% in 2024 (central path 10.8 / 9.0 / 4.2, peak 12.1% in Q3). GDP 3.4-5.3%, 1.9-4.1% and 1.4-4.0%.
  - Asset purchases have been suspended since Dec 2021. Szpunar said on 10 Jun: no active QT; hold to maturity.
- **The June MPC was ONE day, Wed 8 Jun** (not 7-8 Jun):
  - PAP 15:35, R 2022-06-09: +75bp to reference 6.00%, lombard 6.50%, deposit 5.50%, rediscount 6.05%, discount 6.10%, effective 9 Jun. This matched all 17 PAP-surveyed centres.
  - The statement says inflation will fall "only gradually".
  - The conference date was first announced 6 Jun 09:30 (R 06-07).
  - Glapinski's conference was on 9 Jun 15:00 (R 06-10): "gradually approaching the end of the cycle", cuts possible in Q4 2023. It was read as dovish: PLN weaker and yields higher.
  - Kochalski (10 Jun): 50-75bp in July and probably September. Kotecki (13 Jun): the end of the cycle is very unlikely. The 5 May minutes were published 10 Jun 14:03.
- **MoF**:
  - The June plan was first dated PAP 31 May 15:03 (R 06-01). The PDF was created 30 May, so it is NOT baseline. The plan has a switch on 10 Jun, a sale on 23 Jun of 3-7bn, and no T-bills.
  - **10 Jun switch**: offer PAP 8 Jun 15:02 (R 06-09; DS1030 added vs the plan); result ISBnews 10 Jun 12:08 (R 06-13). Sold 4,419.614m (+2.435m ZG) on 6,276.648m demand; bought back 3,414.964m.

  | Line | Sold (m) | Price | Yield |
  |---|---|---|---|
  | OK0724 | 343.353 | 86.55 | 7.068% |
  | PS0527 | 1,057.728 | 86.15 | 7.169% |
  | WZ1127 | 785.531 | 96.05 | - |
  | DS1030 | 854.495 | 65.035 | 6.881% |
  | WZ1131 | 83.913 | 93.585 | - |
  | DS0432 | 1,294.594 | 63.825 | 6.928% |

  Bought back: WZ1122 2,237.264m, OK0722 855.7m, WS0922 252m, OK0423 50m, PS0123 20m.
  - Baseline May operations: 12 May switch sold 5,209.315m and bought back 4,259.771m. 26 May sale sold 5,529.328m on 7,027.328m demand, plus 253.028m additional sale.
  - On 1 Jun MoF made a non-market transfer of 1,006.7m to PGG/Tauron.
  - Accounts were 109.2bn at end-May; about 76% of 2022 needs were financed.
  - New retail ROR/DOR floaters went on sale from June. The ROR offer was raised to 7bn on 10 Jun.
- **WZ**: the May/Nov lines pay 6.68% from 25 May (notice 20 May). The Jan/Jul lines pay 3.21% until 25 Jul.
- **GPWB**: the 27 May communique (baseline) takes effect after 31 May. OK0724 enters, giving 17 bonds. There were no sub-indices in 2022.
- **BGK/PFR/FWSZ**:
  - Optional 15 Jun FPC tender announced 31 May 15:04 and cancelled 13 Jun 15:22 (R 06-14).
  - Baseline 18 May tender: 1,258.5m plus 56.15m additional.
  - No PFR bond. **No FWSZ bond** was issued or announced by 14 Jun.
- **Data**:
  - CPI flash May 13.9% vs 13.8% consensus.
  - Q1 GDP 8.5%, with consumption 6.6% vs 7.5% expected.
  - PMI 48.5 vs 52.0 consensus (April 52.4; the PAP headline "vs 52.0 w IV" mislabels the consensus).
  - MRiPS unemployment 5.1%, in line.
  - C/A April -3,924m vs -2,265m.
- **Ratings**: spring cycle done (Fitch 18 Feb, S&P 1 Apr, Moody's 29 Apr; all stable). Moody's 'credit positive' note (PAP 30 May 14:10). No action in the windows; Fitch's 14 Jun item contains forecasts only.
- **Market path** (PAP quotes; 2Y PS0424 then OK0724 / PS0527 / DS0432; EUR/PLN):

  | Date | 2Y | 5Y | 10Y | EUR/PLN |
  |---|---|---|---|---|
  | 30 May | 6.41 | 6.86 | 6.62 | 4.5821 |
  | 31 May | 6.59 | 6.92 | 6.59 | 4.5688 |
  | 1 Jun | 6.53 | 6.82 | 6.47 | 4.5895 |
  | 2 Jun | 6.65 | 6.93 | 6.56 | 4.5767 |
  | 3 Jun | 6.71 | 7.04 | 6.63 | 4.5946 |
  | 6 Jun | 6.72 | 7.01 | 6.60 | 4.5843 |
  | 7 Jun | 6.74 | 6.99 | 6.56 | 4.5864 |
  | 8 Jun | 6.84 | 7.09 | 6.75 | 4.5833 |
  | 9 Jun (17:11) | 6.88 | 7.17 | 6.91 | 4.5999 |
  | 10 Jun (OK0724) | 7.28 | 7.35 | 7.12 | 4.6112 |
  | 13 Jun | 7.70 | 7.83 | 7.59 | 4.6507 |
  | 14 Jun | 7.77 | 7.92 | 7.67 | 4.6569 |

  These are intraday PAP quotes, not official closes; the curves agents own the closes.

## Flags
- ISBnews typos:
  - 12 May switch buyback total "6,120.571" (the lines and PAP give 4,259.771).
  - BGK 18 May additional sale "156,150" (the lines give 56.15m) and demand "1 464 300 mln".
  - 31 May plan buyback list "OK0432" (should be OK0423).
- The Kotecki interview (Business Insider/TVN24) is first dated 13 Jun 07:23. An earlier online release cannot be excluded; the weekend Skrot of 12 Jun does not mention it.
- Sura's "July could be 50bp" is first dated by the Santander daily of 14 Jun 08:50 (R 06-15). No PAP item was found.
- The Jan-Apr budget surplus of 9.2bn is first dated by Santander 25 May 08:27. The MoF release time was not captured.
- Glapinski conference facts use ISBnews times (15:19-16:33, upper bounds). The conference started at 15:00.
- The 10 Jun switch has no PAP result headline in the listing. The ISBnews time of 12:08 is used.
- The brief's "MPC 7-8 Jun" is wrong: it was a one-day meeting on 8 Jun. The next meeting is Thu 7 Jul.

## Gaps
- MoF offer/result attachments (PDF) were not retrieved; per-line data come from the MoF DB.
- Autumn 2022 rating review dates were not established. Exact times of the Fitch and S&P affirmations are not captured.
- The required-reserve remuneration rate in 2022 was not verified. The NBP March projection GDP central path was not captured.
- 2022 gross borrowing-needs amount (PLN bn) and the BGK 2022 FPC cap were not captured.
- Bank dailies other than Santander were not read directly.
