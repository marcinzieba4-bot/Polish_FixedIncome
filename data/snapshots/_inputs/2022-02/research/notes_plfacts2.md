# PIT facts 14-27 Feb 2022 (report dates 15-28 Feb) - working notes (agent plfacts2)
Output: facts_poland_2.json in the schema of _inputs/2021-12/research/facts_poland_2.json (keys mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta). Month-relative keys renamed nov->jan: changes_vs_jan, jan_official_stats, jan_reference; unit_changes {jan, feb, diff}.
Builder: scripts/build.py (+ facts_data.py = facts list, arttext.py / skrot.py / fxfi.py = PAP article parsers, show.py = ISBnews dump). validate.py vs the template (key sets, order, value types; data-keyed maps checked by value type; window placement of every fact): 0 errors, 0 warnings. Negative test (wrong type, extra key, missing key) caught (missing key in a list item = warning).
Windows: R15=14 Feb, R16=15, R17=16, R18=17, R21=18-20, R22=21, R23=22, R24=23, R25=24, R28=25-27 Feb. 71 facts (4-9 per window).

## Sources and access (10 Dec 2026)
- PAP Biznes feed on strefainwestorow.pl: listing `https://strefainwestorow.pl/wiadomosci?page=N`, ~2.5 pages/day in Feb 2022; 14-28 Feb = pages ~2724-2754 (p2750 = 15 Feb, p2730 = 25-28 Feb; p2748-2754 copied from agent_feb_plfacts1). Slow (20-60 s/page) and articles often time out (retry pass needed). 2022 feed is partial (no PAP item for the 22 Feb MoF offer, Fitch's release, M3/unemployment wires). 82 articles fetched (dl/art). Article pages carry exact date+time in `<time datetime>`.
  - Afternoon 'DZIEN NA FX/FI' tables: PAP benchmarks in Feb 2022 = PS0424 (2Y), PS1026 (5Y) until 18 Feb, **PS0527 (5Y) from 21 Feb** ("Nastapila zmiana benchmarku z PS1026 na PS0527"), DS0432 (10Y).
  - Skrot wiadomosci: evening edition (18:xx-19:xx) and a next-morning recompiled edition (06:0x, dated next day) - the latter is an upper bound only.
- ISBnews via inwestycje.pl: WordPress REST API `https://inwestycje.pl/wp-json/wp/v2/posts?after=D&before=D+1&per_page=100&_fields=id,date,date_gmt,link,title,content,categories` (method from agent_feb_plfacts1) - 658 posts 13-28 Feb (none on weekends). `date` = site local time (CET), `date_gmt` = -1h. Note: the Dec 2021 notes treated the HTML datePublished (UTC) - the REST `date` field is already local, no +1h.
- Santander Bank Polska daily (Codziennik), archived at erste.pl, group `02-2022`: ids 163939 (14 Feb), 163944, 163946, 163948, 163953, 163957 (21), 163963, 163965, 163988 (24), 164005 (25); 164013 = 28 Feb (post-window). CreationDate 08:18-08:54 CET (+01'00') = upper bound. Page 3 calendar: columns RYNEK (market consensus) / SANTANDER / REALIZACJA / previous.
- MoF auction result PDFs (PAP attachments): 41700604_2022.02.24_t_bond_auction_results.pdf (CreationDate 24 Feb 11:14:45), ..._additional_sale.pdf (14:18:46).
- GPWB: Portfel_TBSP.Index_2022_02_24.pdf (CreationDate 24 Feb 15:14:17, Last-Modified 17:04:22 GMT) and _2022_01_27.pdf fetched directly (HTTP 200); communique pages (cmn_id) return 8 bytes to plain curl. Rulebook TBSP.Index_Regulamin_21.01.22.pdf (resolution 9/2022 of 21 Jan, in force 20.02.2022, PDF 27 Jan) + KN_WRK communique 1/2022 (20 Jan).
- gov.pl: WZ 25.01-25.07.2022 notice (page 20.01.2022: 3.21%, fixings 3.19/3.21/3.22); March 2022 supply plan (EN page date 28 Feb - post-window); radio/TV compensation bonds EN page (transfer 21 Mar 2022 - post-window).
- Web searches used only to locate/date documents (Fitch affirmation, TBSP rulebook, radio/TV bonds, MPC minutes).

## Key findings
- MoF: only operation in the windows = 24 Feb sale auction (offer first dated ISBnews 22 Feb 15:58; Santander 23 Feb). Held on invasion day: sold 3,445.2m on 4,512.2m demand (OK0724 214m 3.809%; WZ1126 954.4m @983.00; PS0527 997m 4.047%; WZ1131 131m @971.00; DS0432 1,148.8m 4.005%), PAP 11:35; additional sale 31m (PAP 15:14). MoF to PAP: 2022 needs ~55% financed (Skrot 24 Feb 18:43). FX accounts EUR 5.85bn end-Jan (15 Feb 15:04). January budget surplus 22.29bn (25 Feb 15:37). March retail rates unchanged + POS premium bond (22 Feb). March plan = 28 Feb (post-window).
- GPWB: change of 28 Feb published 24 Feb (PDF 15:14, served 18:04) -> R25: DS0432 enters (5,649,677 units = pre-auction outstanding), WS0922 leaves (maturity rule), PS0123 -637,900 units (11 Feb switch buyback, part 1, not reconciled to the MoF DB). Rulebook amendment in force 20 Feb: publication time 17:20 + governance; eligibility unchanged; no official stats.
- Data vs consensus (PAP unless noted): C/A Dec -3,957m (-2,037.5m); CPI flash Jan 9.2% (9.3%) m/m 1.9 (1.9); GDP Q4 flash 7.3 (7.1); wages 9.5 (10.6 PAP weekly / 10.1 Santander 'market'); employment 2.3 (1.7); industry 19.2 (13.6); PPI 14.8 (14.3); construction 20.8 (4.6); retail 10.6 (10.9); M3 7.7 (8.6); unemployment 5.5 (5.6); BWUK -27.7; HICP 8.7; ESI 100.3. Core CPI for January not published in the windows (needs the re-weighted CPI, mid-March).
- MPC/NBP: Kotecki hawkish (14 Feb); Glapinski Super Express (17 Feb 08:19): CPI down until July thanks to shields, >3.5% all year; Dabrowski & Wnorowski appointed 18 Feb (from 21 Feb); Sura (23 Feb 08:49): +50bp March then 25bp; Litwiniuk (23 Feb 11:23): gradual 50bp; Janczyk sworn in (23 Feb 10:15), Wnorowski/Janczyk dovish on CPI path; Duda's motion to reappoint Glapinski published by the Sejm (23 Feb 12:33); NBP swap line for NBU up to PLN 4bn (24 Feb 16:18); NBP cash statement (25 Feb 13:47); NBP fine-tuning bills 5.135bn (22 Feb). Next MPC 8 Mar. No MPC minutes and no NBP PLN FX-intervention statement found by 27 Feb 23:59.
- Ratings: Fitch A- stable affirmed Fri 18 Feb evening (first dated PAP Skrot 20 Feb 20:04; R21). Moody's (21 Feb 09:52): CJEU ruling credit negative. Russia/Ukraine actions by Moody's/Fitch (25 Feb 23:47) and S&P (26 Feb 15:38) - R28.
- Geopolitics (Polish side, each in its first window): 14 Feb US invasion warnings (Santander/PAP); 15 Feb partial Russian pull-back claims -> PLN/SPW rally; 17-18 Feb renewed tension; 20 Feb weekend warnings, Polish OSCE initiative; 21 Feb evening recognition of DPR/LPR (PAP compiled Skrot 22 Feb 06:03 = upper bound; event after the Polish close; placed in R22); 22 Feb cyber alert CHARLIE-CRP, troops into Donbas, Nord Stream 2 halted, first sanctions; 23 Feb US warning of attack within 48h; 24 Feb invasion: NATO Art. 4 request (09:11), EUR/PLN ~4.69-4.70, SPW 2Y +20bp+, WIG20 -10.9%, NBP-NBU swap; 25 Feb EU second package, airspace closure, NBP cash; 26-27 Feb SWIFT/CBR measures announced (PAP 27 Feb 14:31).
- Market path (PAP FX/FI afternoon quote on C):

  | C | time | EUR/PLN | PS0424 | 5Y | DS0432 |
  |---|---|---|---|---|---|
  | 14 Feb | 16:05 | 4.5323 | 3.717 | PS1026 4.07 | 4.04 |
  | 15 Feb | 16:40 | 4.4953 | 3.602 | PS1026 3.95 | 3.95 |
  | 16 Feb | 15:49 | 4.4986 | 3.57 | PS1026 3.90 | 3.90 |
  | 17 Feb | 16:04 | 4.5240 | 3.56 | PS1026 3.88 | 3.88 |
  | 18 Feb | 15:48 | 4.5310 | 3.519 | PS1026 3.83 | 3.83 |
  | 21 Feb | 16:25 | 4.5290 | 3.530 | PS0527 3.90 | 3.83 |
  | 22 Feb | 15:52 | 4.5468 | 3.589 | PS0527 3.96 | 3.89 |
  | 23 Feb | 16:03 | 4.5607 | 3.637 | PS0527 4.00 | 3.96 |
  | 24 Feb | 15:20 | 4.6893 | 3.83 | PS0527 4.13 | 4.05 |
  | 25 Feb | 15:58 | 4.6350 | 3.872 | PS0527 4.12 | 4.01 |

  (The 21 Feb table re-labels Friday 18 Feb's 5Y quote 3.83 under PS0527; the 18 Feb article itself shows PS1026 3.83.)

## Point-in-time hygiene applied
- Santander dailies are morning (08:xx) publications: their recaps of the previous day sit in the NEXT window (e.g. Santander 25 Feb's 24 Feb bond moves, 10Y spread 390bp, FRA 5% and 'surprisingly high' auction prices -> R28, not R25). Later commentary was stripped from earlier-timestamped items.
- PAP afternoon FX/FI items predate the WSE close: WIG20 closes quoted only from the evening Skrot.
- Duda's address on the invasion: first dated item found ISBnews 25 Feb 08:53 -> R28 (likely spoken 24 Feb; flagged).

## Not used / outside the windows
- 28 Feb+: March supply plan, Skuza 55%/110bn, BGK no FPC in March, Q4 GDP detail, January foreign holdings of SPW, Santander 28 Feb, NBP FX interventions (March), Glapinski vote, 8 Mar decision, re-weighted January CPI and core CPI, radio/TV compensation bonds (21-22 Mar), TBSP March portfolio.
- Part 1/context: February plan, 11 Feb switch, 8 Feb MPC decision and 9 Feb conference, Koscinski resignation, 2021 central deficit 26.3bn, January TBSP portfolio and the 21 Jan rulebook text, WZ January reset (3.21%).

## Gaps / flags
- strefainwestorow 2022 feed partial; Fitch hour not seen; recognition (21 Feb) only via PAP morning compilation.
- No State Treasury debt estimate for January and no MPC minutes found in the windows.
- GPWB communique page not readable; PS0123 unit change not reconciled with the MoF DB (2022 master unavailable).
- Wage consensus ambiguous (PAP weekly 10.6% vs Santander 'market' 10.1%).
- WZ0124/WZ0126 record day 2022-07-20 derived, not read from the notice.
