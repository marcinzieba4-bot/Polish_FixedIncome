# PIT facts 15-28 Jan 2021 (report dates 18-29 Jan 2021) - working notes (agent plfacts2)
Output: facts.json (keys mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta + requested nbp_purchases, pfr).
Schema: 2026-11 facts_poland_2.json; month-relative keys renamed oct->dec (gpwb.indices.TBSP.Index.changes_vs_dec, dec_official_stats, gpwb.dec_reference; unit_changes {dec, jan, diff}).
- gpwb holds TBSP.Index only (no 2021 sub-indices; official stats null - 2021 communiques have no statistics page).
- new_series = [] (no new MoF line in the windows; PS1026 appears only in the 29 Jan February plan).
- Extra fact topics: quasi, covid, politics (template set otherwise).
- scripts/validate.py vs the template: 0 errors, 19 warnings (2 extra top-level keys; facts src str vs list - the template mixes both; new_series empty). Negative test (wrong type, missing key, wrong R) caught.
- build.py asserts: 22 Jan totals = ISBnews/PAP (8,000.8 / 15,615.7 / 1,137); GPWB PDF parse = master; unit changes = MoF DB rows settled 24 Dec-27 Jan (exact). All strefainwestorow URLs cross-checked with the listing.
Builder: scripts/build.py (single file; python3 -I). Helpers: listparse.py, fetch_art.sh, art2txt.py, wp2txt.py, skrot.py, validate.py.

## Windows (CET)
R18=15-17 Jan, R19=18, R20=19, R21=20, R22=21, R25=22-24, R26=25, R27=26, R28=27, R29=28 Jan.

## Sources and timestamps
- PAP Biznes via strefainwestorow.pl: listing `wiadomosci?page=N`, 15-28 Jan = p3418-3441 (Dec 2026; ~43 items/day, a subset of the PAP feed).
  - Article fetch very slow (~4-20/min). 518 of 644 window items fetched; all FX/FI, Skrot, TYDZIEN, data, MPC and MoF items present.
  - Times exact. Skrot in 2021 = 18:xx evening + 06:01 morning repeat + weekend 20:xx (upper bounds).
  - No PAP headline for the MoF offer/result, the WZ notice or the GPWB communique in this feed.
- ISBnews via inwestycje.pl WP REST API (`/wp-json/wp/v2/posts?after=...&before=...`; 620 posts 15-28 Jan, work/wp.json). Post times = upper bounds.
- Santander Bank Polska daily (Codziennik), archived at erste.pl: PDFs copied from SP/agent_jan_curves2/dl/erste (ids 162090-162120). CreationDate +01 = local, upper bound. Calendar table = market consensus / Santander / actual.
- gov.pl WZ notice page + PDF (attachment 0fc28b31...; Last-Modified 12:01:47 GMT; CreationDate 18 Jan 16:12 = template).
- GPWB: PDF and communique page cmn_id=1403 re-fetched (cookies + Referer + Accept-Language).
- Master files (2021-master): mof_operations_master.json (22 Jan lines), floaters_master.json, quasi_master.json, index_portfolios_*.json, supply_plans.json.
- Not reachable: nbp.pl pages (JS bot check), so NBP operation communiques are missing. PKO 2021 dailies not located; Millennium daily21MMDD = 404.

## Key findings
- MoF supply (the only auction in the windows): sale 22 Jan, settled 26 Jan. Plan 5-9bn; offer 6-8bn (ISBnews 20 Jan 15:12, R21); five plan lines, no WS/IZ.
  - Results 8,000.8m on 15,615.7m demand (cover 1.95). MoF announced a technical delay at 12:10; ISBnews result 13:51 (R25).
  - DS1030 4,276.8m at 1.20%, a record 10Y amount; PS0425 3,025m at 0.362%; WZ1131 348m; WZ1126 251m; OK0423 100m at 0.013%.
  - Additional sale 1,137m of a 1,324m offer. January total 15.6bn incl. additional. ~42% of 2021 needs financed (PAP 16:56).
  - February plan not out by 28 Jan (gov.pl 29.01).
- NBP purchase op no. 17 (20 Jan, settled 22 Jan; R21): offer max 3bn in PS0425/WS0428/DS1030/PFR0827.
  - Bought 1,494m of 2,946m demand: PFR0827 929m (1.39%), PS0425 312m (0.34%), DS1030 253m (1.15%), WS0428 0.
  - Programme 108.6bn nominal (POLGB 54.1bn, BGK 34.7bn, PFR 19.8bn).
  - Date known from 18 Jan (CA via PAP); size/lines first dated by the 14:01 result.
- PFR0827 5.25bn 7Y at 1.375% / 99.876, issued 15 Jan (ISBnews 12:55 / 15:07; R18); ~68bp over SPW (Santander). No BGK FPC activity in the windows.
- WZ0124/WZ0126 coupon 0.25% for 25 Jan-25 Jul (fixings 0.25 x3), PLN 1.25/1,000; R21. WZ0121 (~9.43bn) matured 25 Jan, with no in-window mention.
- GPWB 27 Jan (18:47; R28): TBSP.Index unit changes PS0425 +5,815,920 and DS1030 +7,853,265; 16 bonds; effective after 29 Jan.
- MPC/NBP:
  - Glapinski 15 Jan: cuts/negative rates admissible only in a radical deterioration; ready for large-scale QE and FX intervention.
  - December minutes 15 Jan.
  - Lon 18/25 Jan; Hardt 18/21 Jan; Kightley and Gatnar 20 Jan; Kochalski (Reuters 20 Jan); Sura 21 Jan; Ancyparowicz; Zubelewicz 26 Jan.
- Data (actual vs PAP consensus):

  | Release | Actual | Consensus |
  |---|---|---|
  | CPI | 2.4 | 2.3 flash |
  | Core | 3.7 | 3.6-3.7 |
  | Wages | 6.6 | 4.7 |
  | Employment | -1.0 | -1.2 |
  | Retail | -0.8 | -1.2 |
  | Construction | 3.4 | -1.7 |
  | PPI | 0.0 | -0.1 |
  | Industry | 11.2 | 8.6 |
  | M3 | 16.4 | 16.1-16.3 |
  | Unemployment | 6.2 | 6.2 |

  ESI 82.3; EC consumer inflation expectations 53.9. GDP 2020 flash: 29 Jan (post-window), consensus -2.7.
- Fiscal and politics:
  - State Treasury debt 1,097.5bn at end-2020 (20 Jan); Jan-Nov deficit 13.2bn final; FX accounts EUR 8.82bn.
  - Sejm rejected most Senate budget amendments (21 Jan); President signed the 2021 budget (28 Jan).
  - Fitch analyst webinar (26 Jan) - no rating action. TK abortion ruling published 27 Jan.
  - Restrictions extended to 14 Feb, malls reopen 1 Feb (28 Jan).
- Market path (PAP FX/FI afternoon table):

  | Date (time) | EUR/PLN | PS0123 | 5Y | DS1030 |
  |---|---|---|---|---|
  | 15 Jan (18:40) | 4.5384 | 0.023 | DS0725 0.35 | 1.19 |
  | 18 Jan | 4.5378 | 0.05 | 0.33 | 1.18 |
  | 19 Jan | 4.5352 | 0.03 | 0.34 | 1.16 |
  | 20 Jan | 4.5322 | 0.03 | 0.36 | 1.18 |
  | 21 Jan | 4.5326 | 0.03 | 0.39 | 1.20 |
  | 22 Jan | 4.5389 | 0.043 | 0.39 | 1.21 |
  | 25 Jan | 4.5397 | 0.01 | 0.38 | 1.18 |
  | 26 Jan | 4.5478 | 0.02 | DS0726 0.53 | 1.15 |
  | 27 Jan | 4.5521 | 0.00 | 0.53 | 1.15 |
  | 28 Jan | 4.5477 | 0.011 | 0.54 | 1.17 |

## Flags for other agents
- PAP 5Y benchmark rolls DS0725 -> DS0726 on 26 Jan (0.38 -> 0.53): a roll, not a move.
- strefainwestorow carries 'Rentownosci obligacji wybranych panstw' daily in Jan 2021 (07:3x-07:5x), relevant to the curves/xc agents.
- Santander 21 Jan lists WS0428 instead of PFR0827 among the NBP purchases (wrong).
- Santander 18 Jan calendar shows a retail consensus of 1.3 (25 Jan table: -1.2).
- ISBnews 22 Jan says 'six series 2022-2047' (typo; five series 2023-2031).

## Gaps
- NBP operation communique/announcement time (nbp.pl blocked).
- MoF offer/result communiques not retrieved (ISBnews upper bounds; DB lines); non-competitive splits null.
- Kochalski/Ancyparowicz placed by first dated mention (Santander) - possibly one window early.
- No preliminary 2020 budget deficit in the windows; no GUS inflation-expectations index level; 126 PAP items (mostly company news) not fetched.
