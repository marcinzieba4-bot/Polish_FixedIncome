# PIT Polish facts 28 Jan - 14 Feb 2021 (report dates 29 Jan seed .. 15 Feb) - working notes (plfacts1)

Output: `facts.json` (this folder). Schema = 2026-11 `facts_poland_1.json` (keys mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta).
Month-relative key names: `outstanding_before_mn (February plan)`, `stats_as_of_2021_01_27`, `calendar_2021`.
Builders: `scripts/build_a.py` (MoF ops, new series, BGK/PFR, GPWB, WZ -> part_a.json), `scripts/build_b.py` (facts, digest, mpc, data, meta -> facts.json).
`scripts/validate.py`: top-level order, per-entry key lists/order (matched by key list / type), value types, window placement. Result: **0 errors**, 39 warnings (all nullable
fields: WZ avg_yield, PFR demand/additional sale, GPWB stats null, data consensus null).

Deviations (documented, schema kept): GPWB sub-index keys (b1y3y.., stats B1Y3Y..) kept but EMPTY/null - those indices did not exist in 2021 (TBSP.Index only).
`db_nk_fields_raw` = [] (not in the master). Digests are 77-117 words (dense, numbers-heavy), slightly below the 120-200 template range.

## Windows (CET, UTC+1 throughout)
| R | window | facts |
|---|---|---|
| 2021-01-29 (seed) | 28 Jan | 6 |
| 2021-02-01 | 29-31 Jan | 11 |
| 2021-02-02 | 1 Feb | 8 |
| 2021-02-03 | 2 Feb | 5 |
| 2021-02-04 | 3 Feb | 9 |
| 2021-02-05 | 4 Feb | 6 |
| 2021-02-08 | 5-7 Feb | 9 |
| 2021-02-09 | 8 Feb | 6 |
| 2021-02-10 | 9 Feb | 4 |
| 2021-02-11 | 10 Feb | 6 |
| 2021-02-12 | 11 Feb | 6 |
| 2021-02-15 | 12-14 Feb | 5 |

## Sources / access (8 Dec 2026)
- **ISBnews via inwestycje.pl WordPress API** (`/wp-json/wp/v2/posts?after=2021-01-27T23:00:00&before=2021-02-15T00:00:00&per_page=100&page=N`): 731 posts, list in `wp_titles.txt`, bodies in `dl/wpc/<id>.json`. `date` = Warsaw post time (upper bound). Fast and reliable - best source for MoF/NBP/MPC/BGK/PFR items in 2021.
- **PAP Biznes via strefainwestorow.pl**: listing pages `?page=3383..3426` cover 25 Jan - 22 Feb 2021 (two passes merged, 1,320 items, `stref_titles.txt`). Article pages are SLOW (~25 s each, frequent 502/"unexpected error" - retry). ~110 articles in `dl/art/`. The 2021 feed is a subset of PAP Biznes: NO MoF auction communique items (offer/result) - those came from ISBnews and the PAP Skrot.
  Useful: DZIEN NA FX/FI (twice daily, with quote tables PS0123/DS0726/DS1030 = 2Y/5Y/10Y and EUR/PLN), Skrot wiadomosci (17:xx-19:xx), TYDZIEN W KRAJU (Mon 06:31), Przewidywane wydarzenia (07:01 calendar), "Rentownosci obligacji wybranych panstw" tables EXIST in 2021 (for curves agents).
- **Santander Bank Polska daily (Codziennik), archived at erste.pl**: in-window PDFs ids 162119 (28 Jan), 162123 (1 Feb), 162131 (3 Feb), 162144 (5 Feb), 162147 (8 Feb), 162153 (10 Feb), 162154 (11 Feb); none on 29 Jan, 2, 4, 9, 12 Feb. CreationDate UTC (+1h). Text in `dl/erste/*.raw.txt`; IRS/bond paragraphs extracted to `san_paras.txt`.
- **gov.pl komunikaty-dlug** page 37 (Feb 2021): in-window only 29.01 (February plan); 20.01 WZ notice pre-window, 15.02 FX-account notice outside.
- **2021 master**: supply_plans.json (Feb plan, financing), mof_operations_master.json (4 Feb switch lines), quasi_master.json (PFR/BGK), floaters_master.json (WZ 0.25%), index_portfolios_2021-01-29.json.

## Key findings
- February plan (gov.pl 29.01; ISBnews 15:20; R 2021-02-01): switch 4 Feb (sell OK0423/PS0425/WZ1126/DS1030/WZ1131; buy back PS0421 14,332m, OK0521 11,132m, PS0721 24,586m, DS1021 14,247m); sale 18 Feb 4-7bn (OK0423/PS1026/WZ1126/DS1030/WZ1131); no T-bills. Skuza: ~95bn liquid reserve, 42% financed.
- Switch offer: first dated mention PAP Skrot 2 Feb 18:40 (R 2021-02-03). Result ISBnews 4 Feb 12:43 (R 2021-02-05): sold 4,511.834m (demand 5,710.552m), bought back 4,522.121m; OK0423 at par = first 0% yield ever (Skuza 14:34); PS0425 0.378%, DS1030 1.206%; WZ1126 100.584, WZ1131 99.99. ~51% financed after it (MoF to PAP). PKO had expected ~4bn.
- NBP: Feb OMO schedule (ISBnews 29 Jan 17:27): single outright purchase 17 Feb (settle 19 Feb) - NO NBP purchase in these windows. MPC 3 Feb hold (0.10%), statement unchanged incl. FX-intervention line. Minutes 5 Feb 14:00. Glapinski 5 Feb: stability most likely, cuts not excluded, hikes not excluded either (seen as less dovish) -> 2Y/FRA/IRS repricing 5-10 Feb.
- MPC members: Lon (8 Feb), Ancyparowicz (8 Feb), Kochalski (10 Feb), Hardt (11 Feb).
- BGK: no FPC tenders in February (29 Jan 15:02); Cieszynski: no plans (5 Feb). PFR: PFR0228 EIB up to 1bn (letter 29 Jan, payment 5 Feb), PFR0330B 1.25bn (3 Feb), another EIB 7y up to 1bn on 12 Feb (letter 5 Feb).
- Data: 2020 GDP -2.8% (29 Jan), PMI 51.9 vs 51.2 (1 Feb), Q4 wages +5.0% (9 Feb), 2020 budget deficit 85bn (10 Feb), Q4 GDP flash -2.8% vs -3.0% (12 Feb). **January CPI: no end-January flash (basket re-weighting); first January print Mon 15 Feb 10:00 (part 2)** - PAP weekly 1 Feb / Santander 1 Feb; PAP calendar 11 Feb.
- Non-residents (29 Jan): +1.4bn in December to 133.8bn (17.1%).
- Market path (PAP afternoon tables): DS1030 1.17% (28 Jan) -> 1.14% (1 Feb) -> 1.20% (3 Feb) -> 1.26% (5 Feb) -> 1.25% (9 Feb) -> 1.27% (11 Feb) -> 1.32% (12 Feb); PS0123 0.01% -> 0.11% (8 Feb) -> 0.08% (12 Feb); EUR/PLN 4.5477 -> 4.4791 (2 Feb low ~4.475) -> 4.50 (11-12 Feb).
- Pandemic: restrictions extended to 14 Feb, malls open 1 Feb; easing from 12 Feb (hotels/cinemas 50%, slopes) announced 5 Feb 11:33. KPO: EP approved RRF 10 Feb; KPO consultations in ~2 weeks (12 Feb). CHF: KNF settlement proposal debate (mBank cost 4.7-5.4bn, Citi on NBP role, IMF).
- Ratings: no sovereign action found in the windows.

## Flags for other agents
- PAP FX/FI tables give 15:xx quotes of PS0123/DS0726/DS1030 every session (cross-check C closes). Santander 1/3/5/8/10/11 Feb have IRS levels (2Y 0.28-0.31%, 5Y 0.72-0.85%+, 10Y 1.21-1.35%+).
- PS0123 is the PAP "2Y" (OK0423 not yet on the fixing until 22 Feb).

## Gaps
See `meta.gaps`: switch offer exact time; rating calendar; Supreme Court CHF developments not captured; PFR EIB placements' execution; PKO/ING/Pekao/Millennium dailies only via PAP quotes; nbp.pl/bgk.pl/pfrsa.pl not used (403).
