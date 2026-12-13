# PIT facts 29 Nov - 14 Dec 2021 (seed R 30 Nov + reports 1-15 Dec 2021) - working notes (agent plfacts1)

Outputs (this folder):
- `baseline.json` - state as of I = 29 Nov 2021 23:59 CET for the seed report R 2021-11-30. Own structure (no template): every item has `value`, `published`, `basis`, `src`. Sections: NBP rates in force, Oct/Nov MPC decisions, MPC communication to 29 Nov, November projection, asset-purchase status, latest data with next releases, Nov CPI expectation, ratings and 2021 review calendar, MoF (2021 needs, Nov switches, December plan status, budget execution, holders/retail), BGK/PFR, GPWB TBSP, WZ coupons, market narrative, upcoming calendar.
- `facts.json` - schema of `_inputs/2026-11/research/facts_poland_1.json` (keys mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta). 103 facts, 12 digests.
- Builders: `scripts/build.py`, `scripts/baseline.py`. Validator: `scripts/validate.py`. Helpers: `wpmerge.py`, `wpshow.py`, `listparse.py`, `art2txt.py`, `show.py`.

## Validation (scripts/validate.py vs the 2026-11 template)
0 errors, 21 warnings, all expected:
- `min_price` null on the 5 switch lines - the 2021 master (MoF DB) has avg price only; `avg_yield` null for WZ floaters.
- `lines_bought_back` key `outstanding_before_mn (December plan)` replaces `(November plan)` (month-relative name, as the 2026 notes did); `db_nk_fields_raw` = [] (not in the master).
- gpwb `calendar_2021` replaces `calendar_2026`; `stats_as_of_2021_11_25` replaces `stats_as_of_2026_10_28` with null values (2021 communiques print no statistics).
- mof_ops `budget_2022_draft` matched by key list to `budget_2027_draft`; bgk `calendar_and_cancellation` matched to `cooperation_and_funds`.
- `data.consensus` null where no consensus exists.
2021 deviations by construction: no POLSTR/NZ, no GPWB sub-indices (B1Y3Y...BWZ lists empty, TBSP only), WZ1126/WZ1131 are WIBOR 6M floaters, PFR lines exist but had no operations. Facts topics reuse the template vocabulary; Omicron/Covid-restriction and Russia-Ukraine items are filed under `geopolitics`.

## Windows (CET, UTC+1 throughout)
| R | window |
|---|---|
| 2021-11-30 (seed) | 29 Nov |
| 2021-12-01 | 30 Nov |
| 2021-12-02 | 1 Dec |
| 2021-12-03 | 2 Dec |
| 2021-12-06 | 3-5 Dec |
| 2021-12-07 | 6 Dec |
| 2021-12-08 | 7 Dec |
| 2021-12-09 | 8 Dec |
| 2021-12-10 | 9 Dec |
| 2021-12-13 | 10-12 Dec |
| 2021-12-14 | 13 Dec |
| 2021-12-15 | 14 Dec |

## Sources and access (8 Dec 2026)
- **PAP Biznes via strefainwestorow.pl** (exact times). 2021 listing pages: `https://strefainwestorow.pl/wiadomosci?page=N`, p2830 = 17 Dec 2021, p2863 = 29 Nov, p2900 = 9 Nov (~1.6 pages/day). Plain curl; many pages time out under parallel load (retry with -P 5). 244 articles fetched (dl/art, work/arts.json). The 2021 feed is thinner than 2026: there IS a 'DZIEN NA FX/FI' morning+afternoon piece with a quote table (EUR/PLN, USD/PLN, CHF/PLN, EUR/USD, DS1023 / PS1026 / DS0432 = PAP's 2Y/5Y/10Y benchmarks in Dec 2021), Skrot digests (evening ~18:00-19:15 and 06:0x repeats), 'TYDZIEN W KRAJU' weeklies (29 Nov, 13 Dec) and 'Rentownosci obligacji wybranych panstw' tables (not used here - curves/global agents). No PAP headline for the 9 Dec switch result was found (ISBnews used). No weekend Skrot for 11-12 Dec in the listing (404 on the guessed URL).
- **ISBnews republished on inwestycje.pl**: WordPress REST API `https://inwestycje.pl/wp-json/wp/v2/posts?after=...&before=...&per_page=100&page=N&_fields=id,date,link,title,content`; `date` = Warsaw time (upper bound). 930 posts 26 Nov-15 Dec (work/wp_dec.json) and 2,913 posts 27 Sep-25 Nov (work/wp_base.json, baseline). Gives GUS/NBP data with consensus, MPC/BGK/MoF items.
- **Santander Bank Polska daily (Codziennik), archived at erste.pl** (`data-item-group-id="12-2021"`/`"11-2021"` on the archive page; download URLs `/regulation_file_server/timeYYYYMMDDhhmmss/download?id=...`). 14 PDFs 26 Nov-15 Dec, CreationDate 07:30-08:14 UTC (= 08:30-09:14 CET). Page 1 has the 2L/5L/10L table (DS1023 / DS0726 / DS0432 closes of the previous session) - NOTE the 3 Dec table repeats 2 Dec values (stale; text says 10Y 3.27%).
- **2021-master** (repo, read-only): supply_plans.json (December plan PDF CreationDate 29 Nov 14:22, page 30.11; MoF Informacja 6 Dec PDF 14:56), mof_operations_master.json (9 Dec switch AZ/ZG/O rows, 8 Dec OB), quasi_master.json (BGK/NBP events), floaters_master.json (WZ coupons), index_portfolios_2021-11-30.json, calendar_2021.json (MPC schedule: one-day meeting 8 Dec).
- Web search only to date the 2021 rating calendar (Fitch 27 Aug, S&P 1 Oct affirmations; Moody's 29 Oct non-update) - no later information used.
- Not used: nbp.pl, bgk.pl, pfrsa.pl (403 per master notes); PKO BP and Millennium PDFs (their views come via PAP FX/FI quotes); bankier.pl, money.pl, parkiet.com (not needed; bankier 403 per master notes).

## Key findings
- **Baseline corrections to the brief**: NBP deposit rate is 0.75% (not 1.15%) after 3 Nov; rediscount 1.30%, discount 1.35%, lombard 1.75%, reference 1.25% confirmed; reserve ratio 2.0% from the maintenance period starting 30 Nov. The November decision and Glapinski's conference were BOTH on 3 Nov (one-day meeting; conference 16:00), not 4 Nov. December meeting: ONE day, Wed 8 Dec (not 7-8 Dec).
- **MPC 8 Dec** (ISBnews 16:19, PAP 16:24, R 2021-12-09): +50bp all rates (ref 1.75, lombard 2.25, deposit 1.25, rediscount 1.80, discount 1.85), effective 9 Dec; in line with PAP consensus; new medium-term guidance paragraph. PAP's decision article misprints the deposit rate as 1.75% (ISBnews/Skrot: 1.25%).
- **Glapinski 9 Dec 15:00** (R 2021-12-10): current pace maintained if conditions unchanged; CPI in band Q4 2023; **asset purchases suspended** ("no further structural operation announced... we stop bond purchases", can restart). NBP 29 Nov 15:38 communique (seed): purchases only if market conditions require; 144.03bn bought since 2020; last op 17 Nov 366.5m.
- **MoF December plan** first dated PAP 30 Nov 15:03 (R 2021-12-01) - not baseline. **9 Dec switch**: offer PAP 7 Dec 15:03 (R 2021-12-08); result ISBnews 9 Dec 13:17 (R 2021-12-10): competitive sale 4,021.754m (+2.188m ZG) on 5,000.424m demand vs 3,645.211m bought back (tendered 4,510.331m):

  | Line | Sold (m) | Price | Yield |
  |---|---|---|---|
  | OK0724 | 847.221 | 92.95 | 2.834% |
  | PS1026 | 1,871.639 (+0.306 ZG) | 87.507 | 3.050% |
  | WZ1126 | 970.352 | 98.85 | - |
  | WZ1131 | 51.547 (+0.95 ZG) | 97.80 | - |
  | DS0432 | 280.995 (+0.932 ZG) | 89.00 | 2.998% |

  Bought back: PS0422 1,436.4m at 100.265; OK0722 25m at 99.05; WS0922 329m at 103.11; WZ1122 1,854.811m at 100.225. Totals match the master DB and ISBnews/PAP. Yields 33-44bp below the 25 Nov switch.
- **OT0724** 3bn non-market issue to the Reprivatisation Fund (8 Dec; into OK0724 on 21 Dec).
- **MoF financing**: 6 Dec Informacja - accounts 154.4bn end-Nov, 2021 needs fully financed, domestic market debt 753.9bn; 2022 prefinancing ~9% (30 Nov). Budget: Jan-Oct surplus 51.89bn (26 Nov, baseline); Koscinski 14 Dec: 2021 deficit ~20bn.
- **Data**: CPI flash Nov 7.7% vs 7.4% (30 Nov); Q3 GDP 5.3% (flash 5.1); PMI 54.4 vs 53.9; MRiPS unemployment 5.4% vs 5.5%; C/A Oct -1,791m vs -1,187m (PAP). Final CPI (7.8%, 15 Dec) and core (16 Dec) are part 2.
- **Ratings**: no sovereign action or scheduled review after 29 Oct 2021; S&P (30 Nov webinar, 1 Dec forecasts), Fitch GEO (8 Dec) and Fitch LG watch (6 Dec) only.
- **BGK/PFR**: optional 15 Dec FPC tender announced 30 Nov, cancelled 13 Dec; no FPC/PFR operation in the windows; PFR bought BGK housing-fund certificates (2.2bn, 9-10 Dec).
- **GPWB**: TBSP change effective after 30 Nov (no entries/exits, 16 bonds; communique 26 Nov pre-window). No communique 29 Nov-14 Dec.
- **WZ**: no reset; May/Nov lines 2.02%, Jan/Jul lines 0.25%.
- **Market path (PAP FX/FI ~16:00 quotes; DS1023 / PS1026 / DS0432, EUR/PLN)**: 29 Nov 2.80/3.27/3.16, 4.6876; 30 Nov 2.75/3.14/3.04, 4.6805; 1 Dec 2.89/3.28/3.16, 4.6266; 2 Dec 3.02/3.38/3.25, 4.6008; 3 Dec 3.00/3.36/3.24, 4.5931; 6 Dec 2.95/3.29/3.17, 4.5984; 7 Dec 2.87/3.20/3.11, 4.5943; 8 Dec (pre-decision) 2.82/3.17/3.07, 4.5926; 9 Dec 2.84/3.17/3.09, 4.5971; 10 Dec 2.90/3.22/3.19, 4.6176; 13 Dec 2.80/3.17/3.15, ~4.62; 14 Dec 2.81/3.24/3.17, 4.6268. These are intraday PAP quotes, not official closes (curves agents own closes).

## Flags
- Hardt's "+50bp in January" interview: first dated 13 Dec (Santander 09:14, PAP 09:17) -> R 2021-12-14; a weekend release (11-12 Dec) cannot be excluded (no weekend PAP digest found).
- Hardt's ">=50bp in December": first dated Santander 3 Dec -> R 2021-12-06 (statement made 2 Dec).
- Glapinski's "not transitory but burdensome" (1 Dec) dated by PAP 2 Dec 09:55 ("yesterday") - same window as the Gazeta Polska quotes (R 2021-12-02).
- Sura/Gatnar 30 Nov PAP interviews: timed by the FX/FI 16:50 piece (upper bound).
- CPI/GDP/PMI release times = GUS/Markit slots (10:00/09:00); ISBnews post times are upper bounds.
- ISBnews typos noted: 4 Nov switch PS0422 "534.465" (DB 524.465), 25 Nov WZ1126 "972.047" (DB 972.044); GDP domestic demand "5.3%" (PAP: 8.6%).
- C/A October consensus differs by source (PAP -1,187m, ISBnews -970m, PAP weekly ~-1bn).
- Santander 3 Dec PDF table is stale (same as 2 Dec).

## Gaps
- MoF offer/result attachments not retrieved (per-line data from the master DB); no PAP result headline.
- PKO/Millennium/mBank/ING/Pekao dailies not read directly - views via PAP/ISBnews quotes.
- Glapinski's 2 Dec morning remark (moved EUR/PLN -0.7% per Santander) - content not captured.
- Exact times of the 2021 Fitch/S&P affirmations not captured (dates only, baseline).
- 2022 rating calendars not seen (normally published late December).
