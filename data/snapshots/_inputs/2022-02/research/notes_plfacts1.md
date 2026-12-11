# PIT facts 28 Jan - 13 Feb 2022 (seed R 31 Jan + reports 1-14 Feb 2022) - working notes (agent plfacts1, February 2022)

Outputs (this folder):
- `baseline_poland.json` - state as of I = 30 Jan 2022 23:59 CET for the seed report R 2022-01-31 (C 2022-01-28). Structure of `_inputs/2021-12/research/baseline_poland.json` (every item `value`, `published`, `basis`, `src`), month-relative keys renamed (`mpc_communication_to_30_jan`, `flash_cpi_expectation_jan`, `market_narrative_to_30_jan`, `calendar_upcoming_as_of_30_jan`, `mof.borrowing_needs_2022`, `mof.jan_auctions`, `mof.february_plan`, `ratings.calendar_2022_after_30_jan`) plus two extra sections asked for in the task: `anti_inflation_shield_2_0`, `geopolitics_russia_ukraine_to_30_jan`.
- `facts_poland_1.json` - schema of `_inputs/2021-12/research/facts_poland_1.json` (mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta). 81 facts, 11 digests (R 2022-01-31 ... 2022-02-14).
- Builders: `scripts/facts_data.py` (facts list), `scripts/build_facts.py`, `scripts/build_baseline.py`, `scripts/common.py` (windows, URL lookups). Validator `scripts/validate.py`. Fetch/parse helpers: `wpfetch.sh`, `wp.py`, `silist.sh`, `silist_parse.py`, `siart.sh`, `art2txt.py`, `fxfi.py`.

## Validation (scripts/validate.py vs the December 2021 templates: key sets, key order, value types)
- facts: 0 errors, 33 warnings - all `null` where the template has numbers: 11 Feb switch per-line buyback (tendered, bought_back, switch_price, outstanding_after), non-competitive fills, `total_tendered_for_buyback_mn`, avg_yield of WZ floaters. Renames: `calendar_2022`, `stats_as_of_2022_01_26`, `outstanding_before_mn (February plan)`.
- baseline: 0 errors, 9 warnings - the two extra sections, `note` in the January decision (the template's second decision also has one), null consensus/time in a few calendar/data rows.
- Negative test (removed key, wrong type, extra key) caught.

## Windows (CET, UTC+1 throughout)
| R | window |
|---|---|
| 2022-01-31 (seed) | 28-30 Jan |
| 2022-02-01 | 31 Jan |
| 2022-02-02 | 1 Feb |
| 2022-02-03 | 2 Feb |
| 2022-02-04 | 3 Feb |
| 2022-02-07 | 4-6 Feb |
| 2022-02-08 | 7 Feb |
| 2022-02-09 | 8 Feb |
| 2022-02-10 | 9 Feb |
| 2022-02-11 | 10 Feb |
| 2022-02-14 | 11-13 Feb |

## Sources and access (10 Dec 2026)
- **ISBnews republished on inwestycje.pl**: WordPress REST API `https://inwestycje.pl/wp-json/wp/v2/posts?after=...&before=...&per_page=100&_fields=id,date,link,title,content,categories`, one request per day, 1 Dec 2021 - 14 Feb 2022 (dl/wp, ~25-70 posts/weekday, none at weekends). `date` = Warsaw local time (GUS 10:00 releases posted 10:0x) = upper bound.
- **PAP Biznes via strefainwestorow.pl**: listing `https://strefainwestorow.pl/wiadomosci?page=N` - p2750 = 15 Feb 2022, p2782 = 28 Jan, p2812 = 4 Jan, p2821 = 30 Dec 2021 (~2 pages/day; slow 20-60 s/page). Index of 2,000+ titles in work/si_index.json. 357 articles fetched (dl/si/art; ~2-10 s each, two sequential streams). Article pages carry `datetime="DD.MM.YYYY"` and `datetime="HH:MM"` (exact). The listing is not complete (no PAP result headline for the 11 Feb switch, no PAP MPC-survey or Koscinski article) - PAP Skrot digests (evening 18:10-19:03, weekend 20:03-20:22) used as upper bounds there. 'DZIEN NA FX/FI' quote tables: PAP 2Y/5Y/10Y benchmarks in Jan-Feb 2022 were **PS0424 / PS1026 / DS0432** (DS1023 still in some morning tables); afternoon quotes listed in the facts.
- **PAP attachments**: `strefainwestorow.pl/sites/default/files/zalaczniki/` - February plan (`41467453_podaz_spw_02_2022.pdf`, CreationDate 29 Jan 21:31 CET), switch offers 13 Jan and 11 Feb (`41298233_...`, `41548668_...`, created 11 Jan 11:29 / 9 Feb 09:06 CET).
- **Santander Bank Polska daily (Codziennik), archived at erste.pl**: ids from agent_feb_curves1's archive list (dl/erste_items.txt); 28 Jan-14 Feb PDFs copied from agent_feb_curves1/dl/erste, 3-27 Jan downloaded (dl/san). CreationDate 07:24-08:42 UTC = 08:24-09:42 CET. Used for narrative, the closes table (DS1023/DS0726/DS0432 - curves agents own closes) and the page-3 calendar (market consensus / Santander / actual).
- **gov.pl**: WZ notice `stopa-procentowa-obligacji-serii-wz-25012022---25072022` (page date 20.01.2022): WZ0124/WZ0126 3.21% for 25 Jan-25 Jul 2022.
- **GPW Benchmark**: `Portfel_TBSP.Index_2022_01_27.pdf` fetched directly (CreationDate 27 Jan 11:20:31 CET, Last-Modified 17:17:59 CET); communique page not fetched (needs listing cookies).
- **2021-master** (read-only): index_portfolios_2021-12-30.json (diff base), quasi_master.json (FPC amounts). December 2021 research files for pre-2022 items (8 Dec decision, rating calendars from notes_plfacts2).
- Not used: nbp.pl, bgk.pl (403 per master notes), PKO/Pekao/ING/Millennium dailies (views via PAP/ISBnews quotes), web search (not needed).

## Key findings
- **Baseline**: NBP reference 2.25%, lombard 2.75%, deposit 1.75%, rediscount 2.30%, discount 2.35% from 5 Jan (4 Jan +50bp, in line); reserve ratio 2.0%; purchases suspended since 9 Dec 2021. Glapinski 5 Jan: one more 50bp, 3% harmless, maybe 4%; 21 Jan evening (Bloomberg, first dated Santander 24 Jan 09:16): rates must rise more than the market prices - yields +12-24bp on 24 Jan. Next MPC one-day **Tue 8 Feb** (confirmed). Kotecki/Litwiniuk (Senate) from 26 Jan; Sejm seats of Ancyparowicz/Lon end 9 Feb; Ostrowska withdrew 25 Jan.
- **January MoF**: 13 Jan switch sold 4,067.258m (incl. **PS0527**, new 3.75% May-2027 5Y line - first sale 914.3m) vs 3,859.2m bought back; 27 Jan sale 5,999.5m on 7,320m demand (OK0724 3.425%, PS0527 3.998%, DS0432 4.007%, WZ1126 3,790m at 98.81, WZ1131 200m at 97.25) + 275m additional = 6,274.5m.
- **WZ0124/WZ0126 reset 25 Jan to 3.21%** (from 0.25%; notice 20 Jan). **TBSP** change of 31 Jan (communique 27 Jan): no entries/exits, 15 bonds, only WS0922 -487,000 units.
- **February plan** (PAP 31 Jan 15:03, R 2022-02-01): one sale 24 Feb 3-6bn (OK0724/WZ1126/PS0527/WZ1131/DS0432, possibly WS/IZ), one switch 11 Feb buying back PS0422/OK0722/WS0922/WZ1122 and **PS0123** (new on the buyback list); no T-bills; ~117bn on accounts, 51% of 2022 gross needs financed. BGK: no FPC tenders in February.
- **11 Feb switch** (offer PAP 9 Feb 15:03 -> R 2022-02-10; result ISBnews 11 Feb 13:06 -> R 2022-02-14): sold 3,352.116m on ~3.78bn (OK0724 25.0m 3.66%; WZ1126 1,542m at 98.87; PS0527 387.8m 4.023%; WZ1131 55.8m at 97.551; DS0432 1,340.8m 3.999%) vs 3,065.846m bought back (total only, PAP Skrot 18:38).
- **MPC 8 Feb** (PAP 15:55, R 2022-02-09): +50bp - ref 2.75, lombard 3.25, deposit 2.25, rediscount 2.80, discount 2.85 from 9 Feb; **reserve ratio 3.5%** (from 2.0%; effective 31 Mar per Santander); new sentence on PLN appreciation being consistent with policy. **Glapinski 9 Feb 15:00** (R 2022-02-10): continue same pace in March, 4% 'asphalt road', >4% possible; strong PLN wanted, may stop converting MoF EU euros at NBP; vote 'almost unanimous'. EUR/PLN < 4.50 (4.4924). Sejm elected **Janczyk** 9 Feb; Borowski rejected, Maslowska withdrew -> one vacancy.
- **Data**: 2021 GDP 5.7% vs 5.5% (31 Jan); PMI Jan 54.5 vs 56.2 (1 Feb); MRiPS unemployment 5.6% (4 Feb); EC ESI 102.0, consumer inflation expectations 56.5 (28 Jan); EC winter forecast PL 2022 GDP 5.5%, HICP 6.8% (10 Feb); 2021 budget deficit 26.3bn (11 Feb). **No January CPI flash**: PAP FX/FI 31 Jan 16:35 (Santander's Ogonek) 'GUS does not publish a January flash'; the 15 Feb release date (with Q4 GDP flash) first dated PAP FX/FI 11 Feb 16:23 (R 2022-02-14).
- **Ratings**: no action; 2022 calendar Fitch 18 Feb / S&P 1 Apr / Moody's 29 Apr (Santander 28 Jan; calendars published Dec 2021). Moody's 27 Jan: EU-funds withholding 'credit negative' (baseline). Fitch analyst 26 Jan: EU relations key (baseline).
- **Government**: shield 2.0 VAT cuts in force 1 Feb (signed 27 Jan); 2022 budget signed 2 Feb; FinMin Koscinski resigned 7 Feb (PM acting); pensions +7% and 14th pension (11 Feb); President's SN bill and Turow deal 3 Feb (PLN rally); EC offsets Turow fines (8 Feb).
- **Russia-Ukraine (Polish angle, by first publication)**: 24-25 Jan panic sell-off/PLN weakest EM (baseline); 28 Jan NSC 'no direct military threat'; 1 Feb Morawiecki in Kyiv (ammunition); 2 Feb 3,000 US troops to PL/DE/RO; 3 Feb ~30k Russian troops in Belarus; 5-6 Feb first US troops in Rzeszow, Sullivan 'any moment'; 8-9 Feb Weimar declaration; 10 Feb Johnson in Warsaw (+350 UK troops); 11 Feb evening US warnings (Biden/Blinken) and equity sell-off; 12-13 Feb MFA travel warning, MSWiA refugee scenarios.
- **Market path (PAP FX/FI afternoon quotes; PS0424 / PS1026 / DS0432, EUR/PLN)**: 28 Jan 16:08 3.392/3.98/4.04, 4.5907; 31 Jan 16:24 3.61/4.06/4.08, 4.5848; 1 Feb 15:48 3.657/4.06/4.03, 4.5686; 2 Feb 16:50 3.65/4.02/3.97, 4.5503; 3 Feb 15:28 3.697/4.09/4.03, 4.5308; 4 Feb 14:55 3.507/3.86/3.83, 4.5517; 7 Feb 16:31 3.538/3.90/3.87, 4.5369; 8 Feb 16:50 3.510/3.88/3.86, 4.5321; 9 Feb 16:34 3.515/3.91/3.93, 4.4924; 10 Feb 16:06 3.535/3.94/3.96, 4.4963; 11 Feb 15:50 3.547/3.95/3.99, 4.5277. Intraday PAP quotes, not official closes (curves agents own closes).

## Flags
- **January CPI timing**: no source dated <=30 Jan states when GUS publishes January CPI; baseline says 'not confirmed' (the 15 Feb date is in the facts only from 11 Feb).
- **'51% financed'**: MoF said it after the 27 Jan auction but the first dated mention found is PAP weekly 31 Jan 06:33 -> kept out of the baseline, in R 2022-02-01.
- **Glapinski 'tools to support PLN if the East deteriorates'** (Reuters, 31 Jan) first dated Santander 1 Feb 08:51 -> R 2022-02-02; the rest of the Reuters interview dated by PAP Skrot 31 Jan 18:53 (R 2022-02-01).
- **Ancyparowicz / Moody's**: first dated 27 Jan (PAP 13:12 / 09:52) -> baseline; Santander 28 Jan restates them (R 2022-01-31 fact says so).
- **ISBnews errors**: 11 Feb switch labelled 'przetarg glowny', demand '3,78 mln' (= 3.78bn); 7 Jan minutes item says '4 January' (they were the 8 Dec minutes); 27 Jan PS0527 'cena minimalna 988,1' duplicates WZ1126. Santander 10-11 Feb call the 10 Feb minutes 'December' (PAP: 4 Jan meeting).
- **PAP weekly 7 Feb** prints 10Y '-21bp to 4.04%' - level looks stale (FX/FI 4 Feb: 3.83%).
- Koscinski's resignation accepted by the President per a 'Thursday' (10 Feb) MoF communique first seen in PAP Skrot 11 Feb -> R 2022-02-14.
- President's SN bill 3 Feb: dated by PAP 14:35 (Hardt tweet article, 'after the President's morning declaration'); ISBnews/Santander later.
- Weimar Triangle declaration of 8 Feb (evening) first seen in PAP Skrot 9 Feb -> R 2022-02-10.
- Santander 14 Feb daily (Sullivan, EUR/PLN 4.55, weak switch demand) is post-I for R 14 Feb - not used.

## Gaps
- 11 Feb switch: per-line buyback amounts, switch prices (published 10 Feb by 15:00), ZG fills - not found (no PAP result article; gov.pl results page not retrieved; 2022 MoF DB not available).
- 13 Jan switch prices/yields and buyback prices (baseline) not retrieved.
- Exact times of the Glapinski-Reuters interview, BGK February communique, PAP MPC survey (7 Feb) - digest times used.
- Bank dailies other than Santander not read directly.
- GPWB communique page (cmn_id) not fetched - PDF only; no check whether the TBSP rulebook changed on 19 Feb 2022 (master D).
- Holders end-November 2021 not re-read (in the December research).
