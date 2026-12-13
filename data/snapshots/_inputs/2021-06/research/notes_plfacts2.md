# PIT facts 14-29 Jun 2021 (report dates 15-30 Jun) - working notes (agent plfacts2)
Output: facts.json (keys mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta; schema of 2026-11 facts_poland_2.json, month keys renamed oct->may: changes_vs_may, may_official_stats, may_reference; unit_changes {may, jun, diff}; the switch row follows the 2026-11 facts_poland_1 switch shape).
Builder: scripts/build.py (+ facts_data.py = dated facts list, static_parts.py = MoF DB switch rows from 2021-master + GPWB PDF parser), validate.py (vs the 2026-11 part-1/part-2 and 2026-10 part-2 templates: 0 errors, 0 warnings; a negative test with wrong src type, missing key and wrong unit type gives 3 errors).
Helpers: wpidx.py (inwestycje.pl WP-API dump -> work/wp_all.json), art2txt.py (PAP pages -> work/art.json), sh.py/show.py (print items), skrot.py (Skrot sections), fxfi.py, fetch_seq.sh.
Raw downloads: dl/wp (inwestycje.pl REST API, all posts 13-30 Jun, 921 items), dl/list (strefainwestorow listing pages 3128-3176 = 2 Jul back to 10 Jun 2021), dl/art (169 PAP items 13-30 Jun), work/links.txt (1,017 PAP links 13-30 Jun).
Windows: R15=14 Jun, R16=15, R17=16, R18=17, R21=18-20, R22=21, R23=22, R24=23, R25=24, R28=25-27, R29=28, R30=29 Jun. CEST throughout.

## Sources and access (8 Dec 2026)
- PAP Biznes feed on strefainwestorow.pl. The 2021 listing is deep: `wiadomosci?page=N` with ~30 items per page.
  - 29 Jun = p3138-3141, 24 Jun = p3150-51, 18 Jun = p3159-60, 14 Jun = p3168-71.
  - The site is slow (10-20 s per page) and is shared with other agents. Parallel curl stalls, so fetch sequentially (scripts/fetch_seq.sh).
  - The 2021 feed is incomplete: it has no PAP headline for the 24 Jun switch result, no NBP outright-buy result, and no Glapinski interviews. Those come from ISBnews or the Skrot digests.
  - Article time = `<time datetime="HH:MM">`. The Skrot digests at 17:5x-19:1x are upper bounds, and the next-morning 06:0x Skrot copies them.
- ISBnews via the inwestycje.pl WordPress REST API: `/wp-json/wp/v2/posts?after=...&before=...&per_page=100&_fields=id,date,link,title,content`. The `date` field is Warsaw local time and is an upper bound. This is the main source for the switch result, the budget estimate, the FX account, the BGK offer, Glapinski's interviews, and the C/A consensus.
- MoF database rows come from 2021-master/mof_operations_master.json (session D). The 24 Jun totals equal ISBnews/PAP exactly: 4,113.091m sold and 3,929.801m bought back. The ZG leg is excluded, as in the MoF total.
- GPWB data: 2021-master/research/index_pdf (28_06_2021_GPWB_kom1_Portfel_TBS.index.pdf and Portfel_TBSP.Index_2021_05_27.pdf), parsed here with pdftotext. I re-checked the Last-Modified header with curl -I: Mon 28 Jun 2021 16:32:39 GMT, i.e. 18:32:39 CEST.
- Not used: biznes.pap.pl attachments (the switch-offer PDF returns an HTML stub), gov.pl (plans come from the master), and nbp.pl/gpwbenchmark.pl pages, apart from the header check.

## Key findings
- MoF supply in the windows: one switch, on 24 Jun (settled 28 Jun). There was no sale, buyback or T-bill auction.
  - Offer, first dated by PAP on 22 Jun at 15:03 (R 23 Jun): sells OK0423, PS1026, WZ1126, WZ1131 and DS0432; buys back PS0721, DS1021 and PS0422. These are the plan's lists.
  - Result, first dated by ISBnews on 24 Jun at 12:17 (R 25 Jun): 4,113.091m sold against 5,608.408m demand (cover 1.36), and 3,929.801m bought back from 5,362.801m tendered. Net supply was +183.29m.
  - Sale side:

    | Line | Sold | Price | Yield |
    |---|---|---|---|
    | OK0423 | 513.171m | 99.43 | 0.314% |
    | PS1026 | 1,508.277m | 93.76 | 1.476% |
    | DS0432 | 163.101m | 98.70 | 1.882% |
    | WZ1126 | 851.918m | 100.04 | - |
    | WZ1131 | 1,076.624m | 99.57 | - |

  - Buyback side: PS0721 2,711.801m at 100.129, DS1021 242m at 101.874, PS0422 976m at 101.854.
  - Yields rose 3-22bp against the 11 Jun switch.
  - MoF: about 75% of 2021 needs were financed after this auction (24 Jun 15:54).
- Other MoF items:
  - OP0423: 2,235m issued for CPK on 18 Jun (ISBnews 13:08). This is the master's 'OB' row, a non-market issue that becomes fungible with OK0423 on 6 Jul.
  - Debt in wholesale bonds was 760,367.424m as of 28 Jun (29 Jun 08:52).
  - State Treasury debt was about 1,125.5bn at end-May (21 Jun 15:14).
  - FX on budget accounts was EUR 12.12bn (15 Jun).
  - The budget surplus after May was 9.35bn (16 Jun 13:39).
  - The July savings-bond offer is unchanged (24 Jun).
  - Retail bond sales in May were 3.79bn (14 Jun).
- Q3 and July plans: not in any window. The gov.pl page date is 30.06 and PAP ran it on 30 Jun at 15:29. The PDFs were created on 29 Jun at 20:57/21:02 but were not public.
- Holders data (non-residents): the May data came on 30 Jun at 15:12, which is post-window. There is none in the windows.
- MPC:
  - Hawks: Hardt (15 Jun: a 15bp signalling hike now) and Gatnar (15 Jun; PAP interview 25 Jun).
  - Doves:
    - Ancyparowicz and Lon (14 Jun).
    - Kropiwnicki (14 and 17 Jun).
    - Kochalski (17 and 21 Jun).
    - Zyzynski (17 and 23 Jun).
    - Sura (22 Jun: no hike in July, the November projection is key).
    - Lon (21 and 28 Jun).
  - Glapinski:
    - 23 Jun: 'not yet the moment'.
    - 24 Jun, Gazeta Bankowa: the NBP will react to demand-driven inflation, but QE ends before any hikes.
    - 25 Jun, L'Opinion: exit must be gradual.
  - May voting records (17 Jun): the reserve-requirement motion was backed by Gatnar, Hardt and Zubelewicz. Kropiwnicki also voted for the cut in reserve remuneration.
  - Resolution 7/2021: the chairman alone presents the communique.
  - NBP outright buy on 16 Jun: 2.03bn bought of 5.64bn offered, against a 10bn limit. Pekao and mBank called it a 'silent taper'.
  - The May minutes (11 Jun) and the 9 Jun decision are part-1 context. The June minutes come in July, outside the windows.
- Data, actual vs PAP consensus:
  - CPI: 4.7 vs flash 4.8.
  - Core inflation: 4.0 vs 4.0.
  - C/A: +1,740 vs +1,260.5m EUR.
  - Wages: 10.1 vs 10.2.
  - Employment: 2.7 vs 2.5.
  - Industry: 29.8 vs 29.0.
  - PPI: 6.5 vs 5.9.
  - Retail sales: 13.9 vs 12.9.
  - Construction: 4.7 vs 0.7.
  - M3: 9.0 vs 9.1 (ISBnews consensus 9.2).
  - Unemployment: 6.1 vs the MRPiT estimate of 6.1.
  - Sentiment: ESI 106.9; EC consumer inflation expectations 54.4 (from 48.4); BWUK -14.8; GUS composite 103.2; BIEC WWK 166.8, WRP 67.5, WPI +2.
  - The June flash CPI (30 Jun, PAP median 4.6%) and the PMI (1 Jul) are outside the windows; only their consensus is recorded.
- Ratings: there was no sovereign action.
  - S&P rated PFR A-/A on 23 Jun.
  - S&P raised its GDP forecasts and sees the first NBP hikes in mid-2022 (28 Jun).
  - S&P bank actions on 24 Jun at 22:2x.
- Fiscal:
  - SRW escape clause extended to 2022, and a 2022 minimum wage of 3,000 (15 Jun).
  - Polski Lad: the PIT on pensions costs 11.3bn (17 Jun); coalition dispute (26-27 Jun).
  - KPO: Buda expects an EC decision within a month (18 Jun). There was no approval in the windows.
  - The tax on remitted PFR shield subsidies is waived, a 10bn cost (29 Jun).
- GPWB communique (28 Jun -> R 29 Jun; effective after the 30 Jun close):
  - TBSP.Index still has 17 bonds.
  - Unit changes: PS1026 +4,817,042, OK0423 +820,017, PS0422 -3,312,038.
  - These units reconcile exactly with the 11 and 24 Jun switches, including the ZG legs for PS1026.
  - Flag: the header reads 'wg stanu na 25 czerwca', yet the units include the 24 Jun switch, which settled on 28 Jun. OP0423 is excluded, and DS0432 is not a constituent.
  - No official statistics were published in 2021.
- BGK and PFR:
  - The BGK offer for the 30 Jun FPC auction (FPC0328/FPC0631, minimum 1bn) is dated 28 Jun at 15:10 (R 29 Jun). The result is on 30 Jun, which is post-window.
  - The NBP bought FPC0328 73m and FPC0630 276.54m on 16 Jun.
  - No PFR issue in the windows.
- wz_coupons: no notice. The May/Nov lines are at 0.25% from 25 May; the Jan/Jul lines are at 0.25% until 25 Jul.
- Market path (PAP FX/FI afternoon quotes):

  | Date | OK0423 | DS0726 | DS1030 | EUR/PLN |
  |---|---|---|---|---|
  | 14 Jun | 0.286 | 1.19 | 1.72 | 4.5143 |
  | 15 Jun | 0.282 | 1.20 | 1.73 | 4.5276 |
  | 16 Jun | 0.281 | 1.21 | 1.73 | 4.5111 |
  | 17 Jun | 0.301 | 1.28 | 1.78 | 4.5490 |
  | 18 Jun | 0.32 | 1.28 | 1.76 | 4.5522 |
  | 21 Jun | 0.350 | 1.30 | 1.75 | 4.5345 |
  | 22 Jun | 0.35 | 1.34 | 1.81 | 4.5202 |
  | 23 Jun | 0.346 | 1.34 | 1.79 | 4.5290 |
  | 24 Jun | 0.344 | 1.39 | 1.79 | 4.5235 |
  | 25 Jun | 0.357 | 1.42 | 1.82 | 4.5133 |
  | 28 Jun | 0.35* | 1.45 | 1.83* | 4.5015 |
  | 29 Jun | 0.344 | 1.42 | 1.81 | 4.5163 |

  \* = stale quote.

## Flags / gaps
- The PDF of the 24 Jun switch offer was not retrievable. The result has no PAP headline in the feed, so it rests on ISBnews 12:17 (an upper bound) and the Skrot at 18:00, plus the MoF DB rows.
- The switch lines have null `noncomp_sold_mn`/`noncomp_demand_mn` because the master rows carry no NK split, and `db_nk_fields_raw` is null.
- Upper bounds from the Skrot or ISBnews only: Kochalski, Zyzynski (Bloomberg), Lon (28 Jun), Glapinski (23/24/25 Jun), the budget estimate and the FX account. Glapinski's gala remarks may have been online on the evening of 22 Jun; I placed them at the first dated item, ISBnews 23 Jun 10:07, so R 24 Jun.
- M3 m/m sign: the PAP headline says +0.6% and ISBnews says -0.6%. Both are recorded.
- No MoF 2021 rating calendar was retrieved, and no sovereign review was found in June.
- The brief's member list includes names that were not on the MPC in June 2021 (Kotecki, Dabrowski, Wnorowski). No comment from Zubelewicz was found.
- The GUS consumer inflation-expectation balances (24 Jun) were not captured; only the direction is recorded.

## Not used / outside the windows
- 30 Jun:
  - Flash CPI.
  - MoF July and Q3 plans.
  - Holders data.
  - Skuza's statements (75%, reserve 148bn).
  - NBP July purchase plan.
  - BGK result and July calendar.
- July 2021 onwards (MPC 8 Jul, projection, minutes, BGK EUR deal 2 Jul) was not used. The listing pages for July were seen only while locating the window.
