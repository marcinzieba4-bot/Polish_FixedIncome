# PIT facts 15-29 Jun 2022 (report dates 17-30 Jun) - working notes (agent plfacts2)
Output: `facts_poland_2.json` in the schema of `_inputs/2021-12/research/facts_poland_2.json` (keys mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta). Month-relative keys renamed nov->may: `changes_vs_may`, `may_official_stats`, `may_reference`; unit_changes `{may, jun, diff}`.
Builder: `scripts/build.py` (+ `sections.py` = mof_ops/new_series/bgk/wz_coupons, `facts_data.py` = 81 facts, `common.py` = windows/sources, `gpwb_parse.py` = TBSP PDF parser). Helpers: `fetch.sh`, `art2txt.py`, `wpmerge.py`, `show.py`.
Validation (`scripts/validate.py` vs the template; key sets, key order, value types; data-keyed maps by value type): **0 errors, 27 warnings**, all expected: null `consensus` where none exists; GPWB PDF `Creator` null / `Title` present (Print-To-PDF export); the 23 Jun sale validated against the template's switch shape minus buyback keys (`min_price` = stop price filled, `avg_yield` null for WZ floaters, `additional_sale.offer_mn` null - MoF states no amount); new mof_ops type `foreign_loan` validated in the budget_fx_account shape. Negative test (wrong type, missing key, extra key) caught.
Windows (CEST): R17=15-16 Jun (16 Jun Corpus Christi, no session), R20=17-19, R21=20, R22=21, R23=22, R24=23, R27=24-26, R28=27, R29=28, R30=29 Jun.

## Sources and access (10 Dec 2026)
- PAP Biznes via strefainwestorow.pl: listing `https://strefainwestorow.pl/wiadomosci?page=N`; June 2022 = pages ~2505 (30 Jun) to ~2531 (13-14 Jun), ~30 items/page, fast this session. 2022 feed again partial (14-85 items/day). 272 articles fetched sequentially (dl/art, work/arts.json); `<time datetime>` gives exact date+time. PAP 2Y/5Y/10Y benchmarks in June 2022 FX/FI tables: **OK0724 / PS0527 / DS0432** (+ EUR/USD/CHF-PLN). Attachments under `/sites/default/files/zalaczniki/` (23 Jun offer and results PDFs retrieved; the results file is mislabelled `kalendarze-przetargow.pdf`).
- ISBnews via inwestycje.pl WP REST API (`/wp-json/wp/v2/posts?after=&before=&per_page=100&page=N&_fields=id,date,date_gmt,link,title,content`): 712 posts 14-30 Jun + 900 posts 25 May-13 Jun (context). In June 2022 the `date` field is Warsaw local (= date_gmt + 2h; GUS CPI 10:00 -> 10:03): used as-is, upper bound. (Differs from the Dec-2021 plfacts2 note, which used a UTC datePublished.)
- Santander Bank Polska daily (Codziennik), archived at erste.pl (group `06-2022`): ids 164326 (15 Jun) ... 164360 (29 Jun), plus 164327 CPI comment (15 Jun). pdfinfo shows CreationDate in UTC -> +2h. Santander tables use DS1023 / DS0726 / DS0432 (2L/5L/10L). Page-3 calendar: market / Santander / actual / previous.
- GPWB: `Portfel_TBSP.Index_2022_06_28.pdf` and `_2022_05_27.pdf` fetched directly (pdf URL works with plain curl); listing `komunikaty-i-uchwaly-gpw?ph_main1_offset=500` shows the 28.06.2022 TBSP entry (cmn_id=1832); the communique page itself returned 9 bytes.
- gov.pl WZ notices: 25.05-25.11.2022 (page 20.05, 6.68%) and 25.01-25.07.2022 (page 20.01, 3.21%) used; 25.07.2022-25.01.2023 page dated 20.07.2022 = post-window, opened only to date it (value not used anywhere).
- Not used: 2022 master (not available), nbp.pl/bgk.pl, bank dailies other than Santander (views via PAP quotes).

## Key findings
- **MoF 23 Jun sale** (only auction in the windows): offer PAP 21 Jun 15:07 (-> R22; 3-4bn, six lines incl. PS1024 added to the plan list); result PAP 23 Jun 11:35 (-> R24): 4,023.5m on 6,892m (cover 1.71; 329m non-competitive): OK0724 229.5m @85.790 / 7.649%, PS1024 471m @89.50 / 7.299%, PS0527 1,853m @85.70 / 7.314%, WZ1127 236m @95.50, WZ1131 215m @92.032, DS0432 1,019m @63.955 / 6.921%. Additional sale (ISB 16:16): 541m = PS1024 54.8, PS0527 267.0, DS0432 **219.2** (ISBnews typo "21.92"; confirmed by totals and outstanding amounts). Settlement 27 Jun.
- **Non-market**: 29 Jun 5bn bonds to BGK statutory fund (PAP 12:14; OK0724 0.5, PS0527 1.5, WZ1127 1.5, WZ1131 0.5, DS0432 1.0) -> R30.
- **July plan / Q3 plan: NOT in the windows** - first dated ISBnews 30 Jun 16:15 (PAP 30 Jun 09:55 FX/FI still "waiting for the afternoon Q3 supply information"). BGK July FPC tenders also 30 Jun.
- Financing/budget: FX accounts EUR 6.66bn end-May (15 Jun); ST debt ~1,168.4bn (20 Jun, ISB); budget surplus ~12.1bn after May (24 Jun 16:37 -> R27); NBP profit 10.43bn paid 15 Jun; July retail ROR 6.00%/DOR 6.25% (24 Jun); CEB EUR 450m loan for BGK Aid Fund (24 Jun).
- **GPWB**: communique 28 Jun (PDF 13:30:22 CEST, Last-Modified 18:00:44 CEST) -> R29; effective after 30 Jun session; holdings as of 27 Jun. PS0123 leaves (16 bonds); units PS0527 +4,991,492, DS0432 +4,115,646, OK0724 +1,049,523, DS1030 +855,635, PS1024 +525,800, WS0428 +116,000, OK0423 -50,000. Reconciles with 26 May sale(+add.), 1 Jun PGG/Tauron transfer, 10 Jun switch and 23 Jun sale(+add.): exact for OK0724/PS1024/WS0428/OK0423; residuals PS0527 +0.254m, DS0432 +0.784m, DS1030 +1.14m (likely switch ZG fills not in ISBnews). 29 Jun BGK transfer not included.
- **WZ**: no notice in the windows. May/Nov lines (incl. WZ1127) 6.68% from 25 May; Jan/Jul lines (WZ0124, WZ0126) 3.21% to 25 Jul - the new Jan/Jul coupon is fixed ~18-20 Jul (post-window).
- **MPC/NBP**: context 8 Jun +75bp to 6.00% (lombard 6.50, deposit 5.50, rediscount 6.05, discount 6.10); Glapinski 9 Jun "closer to the end", cuts possible Q4 2023 (via PAP quotes). In windows: NIK report (15 Jun), Glapinski OF interview (20 Jun 17:18), Wnorowski (21 Jun: ~7% end, 2x 50-75bp), Glapinski oath (22 Jun), Kotecki (22 Jun no quick end; 28 Jun 16:03 >=100bp in July), Kightley (22 Jun). Next meeting 7 Jul. June minutes not published by cut-off. No NBP purchases.
- **Data vs consensus** (PAP unless noted): CPI 13.9 (flash 13.9); core 8.5 (8.5); wages 13.5 (14.7); employment 2.4 (2.6); industry 15.0 (16.7); PPI 24.7 (24.7); retail 8.2 (8.1; ISB/Santander 8.8); construction 13.0 (9.0); M3 7.6 (8.2 ISB/Santander); unemployment 5.1 (5.1); BWUK -43.8; GUS composite 95.4; ESI 96.0. No C/A release in the windows.
- Ratings: no action; Fitch 29 Jun note (rating unlikely hit by a gas cut-off; next review 22 Jul); Coface country-risk A4 (not a rating).
- **Market path (PAP FX/FI afternoon quote on C)**:

  | C | time | EUR/PLN | OK0724 | PS0527 | DS0432 |
  |---|---|---|---|---|---|
  | 15 Jun | 15:44 | 4.6708 | 7.942 | 8.12 | 7.85 |
  | 17 Jun | 16:06 | 4.6939 | 8.019 | 8.15 | 7.82 |
  | 20 Jun | 16:16 | 4.6491 | 8.344 | 8.41 | 8.02 |
  | 21 Jun | 16:28 | 4.6419 | 8.182 | 8.06 | 7.65 |
  | 22 Jun | 15:33 | 4.6986 | 7.84 | 7.60 | 7.20 |
  | 23 Jun | 15:47 | 4.7083 | 7.546 | 7.21 | 6.86 |
  | 24 Jun | 15:57 | 4.7067 | 7.694 | 7.32 | 6.99 |
  | 27 Jun | 15:25 | 4.6916 | 7.94 | 7.64 | 7.29 |
  | 28 Jun | 15:52 | 4.6817 | 8.09 | 7.68 | 7.32 |
  | 29 Jun | 15:45 | 4.6786 | 7.91 | 7.49 | 7.08 |

  Intraday PAP quotes, not official closes (curves agents own closes).

## Not used / outside the windows
- 30 Jun+: July/Q3 MoF plans, BGK July FPC calendar, Wnorowski 30 Jun, Senate vote on credit holidays, Q1 BoP/IIP, Pengab, Santander 30 Jun, June flash CPI (1 Jul), later MPC decisions/minutes, Jan/Jul WZ coupon from 25 Jul.
- Part-1 context only: June plan (31 May), 26 May sale, 1 Jun transfer, 10 Jun switch, 8 Jun decision, 9 Jun conference, 13 Jun FPC cancellation, May retail sales.

## Gaps / flags
- Partial PAP feed (no PAP item for the ST debt estimate, the additional sale or M3 consensus - ISBnews used).
- 10 Jun switch PDF not retrieved (TBSP residuals above).
- GPWB exact publication time unknown within 13:30-18:00 CEST 28 Jun (window unaffected).
- Consensus mix (PAP vs ISBnews vs Santander 'RYNEK'); PAP budget note "May VAT -25.8% y/y" vs Santander "indirect taxes +22.2%" (not resolved).
- MNB: Santander/PAP show a +50bp 1W-deposit move on 16 Jun and +185bp base-rate move on 28 Jun - the brief's "MNB 21 Jun" looks wrong (global agents' domain).
- S&P/Moody's 2022 review calendars not re-checked here (only Fitch 22 Jul seen in window).
