# PIT facts 14-30 Jan 2022 (report dates 17-31 Jan) - working notes (agent plfacts2)
Output: `facts.json` in the schema of `_inputs/2021-12/research/facts_poland_2.json` (keys mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta). Month-relative keys renamed: gpwb `changes_vs_dec`, `dec_official_stats`, `dec_reference`; unit_changes `{dec, jan, diff}`.
96 facts, 11 digests (one per R), 17 mpc items, 24 data rows, 9 mof_ops, 2 wz_coupons.
Builder: `scripts/build.py` (all content); helpers `wpmerge.py`, `listparse.py`, `art2txt.py`, `fxfi.py`. Validator: `scripts/validate.py` (key sets, order, value types; data-keyed maps by value type; renamed month keys): **0 errors, 0 warnings**; negative test (wrong type, missing key, extra key) caught all 3.
New mof_ops `type` values (not schema changes): `sale_offer`, `sale_result` (December had no auction).

Windows: R17 = 14-16 Jan, R18 = 17, R19 = 18, R20 = 19, R21 = 20, R24 = 21-23, R25 = 24, R26 = 25, R27 = 26, R28 = 27, R31 = 28-30 Jan.

## Sources and access (10 Dec 2026)
- PAP Biznes on strefainwestorow.pl: listing `https://strefainwestorow.pl/wiadomosci?page=N`, Jan 2022 = pages ~2776 (31 Jan) to ~2801 (14 Jan), ~2 pages/day, feed partial (~60-120 items/day kept). 163 articles fetched (`dl/art`, `work/arts.json`). NOTE: the article body is in `field--name-field-body` (the first `field--name-body` div is an ad block). Article pages carry exact date+time.
  - FX/FI tables: PAP's 2Y benchmark switched **DS1023 -> PS0424 from 27 Jan** (footnote on the 26 Jan column "*Notowania dla benchmarku DS1023"); 5Y PS1026, 10Y DS0432 unchanged (relevant for curves/global agents).
  - MoF offer/result PDFs are PAP attachments: `https://strefainwestorow.pl/sites/default/files/zalaczniki/41418611_2022.01.27_t_bond_auction_offer.pdf` (CreationDate 25 Jan 12:32 CET) and `.../41436848_2022.01.27_t_bond_auction_results.pdf` (27 Jan 11:19 CET).
- ISBnews on inwestycje.pl: WP REST API (`/wp-json/wp/v2/posts?after=...&before=...`), 644 posts 13-31 Jan (`work/wp.json`). REST `date` = Warsaw local, `date_gmt` = UTC (1h earlier): check GUS CPI 10:00 -> `date` 10:17. So the REST `date` needs NO +1h (the December note's +1h applied to the HTML `datePublished` in UTC).
- Santander Bank Polska daily (Codziennik), archived at erste.pl: archive items `data-item-group-id="01-2022"`; ids 163863 (14 Jan) ... 163893 (28 Jan) (31 Jan = 163901, post-window). pdfinfo shows CreationDate in UTC: +1h -> 08:41-09:42 CET. 17 Jan issue fetched but not used separately (content duplicated by PAP).
- gov.pl WZ notice page fetched with plain curl (200); attachment `https://www.gov.pl/attachment/395d6a9f-7413-4f76-806f-179c3b4d0654`.
- GPWB: `Portfel_TBSP.Index_2022_01_27.pdf` fetched directly (plain curl, 200); 25/26/28 Jan names returned nothing (timeouts/none). Communique page not fetched.
- bankier.pl 403 (curl and WebFetch). Web search used only to locate the Glapinski/Bloomberg item and to check whether a 2021 budget estimate existed in the window (11 Feb - post-window).

## Key findings
- **CPI/core**: final Dec CPI 8.6% = flash (14 Jan 10:00); core 5.3% vs 5.2% cons (17 Jan 14:00). NBP SPF (17 Jan 10:09): 2022 CPI 7.4%, ref rate 3.0%.
- **Dec real data** (21 Jan 10:00, PAP consensus): wages 11.2 (9.0), employment 0.5 (0.6), industry 16.7 (13.0; the 17 Jan weekly said 13.8), PPI 14.2 (13.5), construction 3.1 (9.0); retail (24 Jan) 8.0 (9.6); unemployment 5.4 (5.4); M3 8.9 (ISB 10.0); BWUK -29.2; GUS inflation expectations 46.8; ESI 102.0.
- **NBP/MPC**: Glapinski (Bloomberg, 21 Jan; dated by PAP Skrot 18:38) - rates should rise more than markets expect -> 2Y +30bp on 24 Jan open. Doves: Lon (17, 24 Jan). Hawks/new: Kotecki (25-26 Jan: double-digit Jan CPI, "until it works"), Gatnar (25 Jan: slightly >3%), Ancyparowicz (27 Jan: +50bp in Feb). Hardt/Gatnar strategy-review article (18 Jan); Hardt on MPC marginalisation (25 Jan). Sejm candidates Janczyk/Ostrowska (19 Jan); Ostrowska withdrew (25 Jan, published 26 Jan); Janczyk vote moved to 8-9 Feb. Kotecki/Litwiniuk in office from 26 Jan. Duda nominated Glapinski for a 2nd term (29 Jan 09:08). Next MPC 8 Feb. NBP bills 244.29bn (14 Jan), 2-day fine-tuning 8.62bn (19 Jan), 244.25bn (21 Jan), 227.96bn (28 Jan). No minutes of the 4 Jan meeting found in the windows.
- **MoF**: 27 Jan sale - offer PAP 25 Jan 15:02 (R26); result PAP 27 Jan 11:39 (R28): 5,999.5m sold / 7,320.0m demand; OK0724 244.0 @3.425%, WZ1126 3,790.0 @988.10, PS0527 701.0 @3.998%, WZ1131 200.0 @972.50, DS0432 1,064.5 @4.007%; additional sale WZ1126 270m + PS0527 5m (ISB 16:05). ~51% of 2022 needs financed (MoF to PAP, Skrot 27 Jan). Retail bonds +50bp from Feb (25 Jan 14:32). FX accounts EUR 6.13bn (17 Jan), ST debt ~1,138.1bn (20 Jan). **February plan: 31 Jan 15:03 = post-window** (not by 30 Jan).
- **WZ0124/WZ0126**: 25 Jan-25 Jul 2022 coupon **3.21%** (WIBOR 6M 18/19/20 Jan 3.19/3.21/3.22%), PLN 16.05/1000; gov.pl page dated 20 Jan, PDF created 20 Jan 11:43:51 CET, Last-Modified 13:45:39 CET -> **R 21 Jan**. Published on the day of the third fixing, not ~3 business days before.
- **GPWB TBSP 31 Jan change**: PDF created 27 Jan 11:20:31 CET, Last-Modified 17:17:59 CET -> **R 28 Jan**; holdings as of 26 Jan; 15 bonds, no entries/exits; WS0922 -487,000 units (13 Jan switch buyback). R 31 Jan (C 28 Jan) still on the 30 Dec portfolio.
- **Shield 2.0 / VAT**: Senate committee 18 Jan, Senate with amendments 20 Jan (ISB 21 Jan 09:39), Sejm rejected them 26 Jan, President signed 27 Jan (ISB 09:56): 0% food/gas, 8% fuel, 5% power/heat, 1 Feb-31 Jul. 2022 budget: Sejm rejected all Senate amendments 27 Jan.
- **Ratings**: no sovereign action by the big three; Scope A+ outlook to negative (18 Jan, Skrot); Fitch analyst webinar (26 Jan); Moody's credit-negative note (27 Jan). Calendar: Fitch 18 Feb, S&P 1 Apr, Moody's 29 Apr.
- **BGK/PFR**: no FPC/PFR bond operation found.
- **Banks' views**: CA (+50 Feb, +25 Mar), GS (peak 4%), Pekao (4% by mid-year), PKO (+100-125bp Feb-Mar), Fitch Solutions (3%, upside risk), mBank (GDP 4.1%), NN IP (underweight SPW).
- **Market path (PAP FX/FI afternoon)**:

  | C | time | EUR/PLN | 2Y | PS1026 | DS0432 |
  |---|---|---|---|---|---|
  | 14 Jan | 16:28 | 4.5391 | DS1023 3.13 | 3.86 | 4.00 |
  | 17 Jan | 16:15 | 4.5264 | 3.072 | 3.88 | 4.04 |
  | 18 Jan | 15:30 | 4.5283 | 3.073 | 3.93 | 4.09 |
  | 19 Jan | 16:06 | 4.5257 | 2.984 | 3.88 | 4.02 |
  | 20 Jan | 16:17 | 4.5218 | 2.931 | 3.81 | 3.90 |
  | 21 Jan | 15:52 | 4.5378 | 2.904 | 3.75 | 3.82 |
  | 24 Jan | 15:36 | 4.5650 | 3.147 | 3.94 | 3.91 |
  | 25 Jan | 16:00 | 4.5919 | 3.118 | 3.84 | 3.88 |
  | 26 Jan | 15:46 | 4.5860 | 3.134 | 3.85 | 3.92 |
  | 27 Jan | 15:48 | 4.5545 | PS0424 3.332 | 3.96 | 4.01 |
  | 28 Jan | 16:08 | 4.5907 | PS0424 3.392 | 3.98 | 4.04 |

## Not used / outside the windows
- 31 Jan items (Feb supply plan 15:03, Skuza 15:13, SPW holders, GDP 2021 flash, EU transfers, Lon, FX/FI, Santander 31 Jan).
- Part-1 items only as context: 4 Jan MPC (+50bp to 2.25%), 13 Jan switch, shield-2.0 announcement 11 Jan and Sejm vote 13 Jan, Senate MPC appointments 12 Jan, Koscinski ~35bn 2021 deficit (10 Jan), Nov C/A.

## Gaps / flags
- Glapinski's Bloomberg interview: no PAP stand-alone article in the partial feed; dated by PAP Skrot 21 Jan 18:38 (upper bound; Bloomberg article dated 21 Jan). Same R (24 Jan) either way.
- No MoF 2021/December budget estimate in the windows (the 26.3bn estimate is 11 Feb).
- 13 Jan switch per-line buyback amounts not captured (WS0922 487.0m only implied by TBSP).
- Ancyparowicz/Zyzynski Rzeczpospolita article first dated by Santander 26 Jan 09:06; Scope outlook cut dated by Skrot 18 Jan 18:24 only.
- Consensus sources differ (PAP vs ISBnews vs Santander table); Credit Agricole's report text cites an 8.3% December consensus although the flash was 8.6% (reported as stated).
- GPWB communique page not fetched; no PAP/ESPI copy of the TBSP communique.
