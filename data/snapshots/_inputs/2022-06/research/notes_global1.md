# Global PIT facts 30 May - 14 Jun 2022 (June part 1, seed R 31 May + R 1-15 Jun): working notes
Windows (Warsaw publication time, CEST throughout; New York = Warsaw - 6h, so US 08:30 ET = 14:30, FOMC 14:00 ET = 20:00; UK BST = Warsaw - 1h): R0531 = 30 May (seed); R0601 = 31 May; R0602 = 1 Jun; R0603 = 2 Jun; R0606 = 3-5 Jun; R0607 = 6 Jun; R0608 = 7 Jun; R0609 = 8 Jun; R0610 = 9 Jun; R0613 = 10-12 Jun; R0614 = 13 Jun; R0615 = 14 Jun.
Outputs: facts_global_1.json (75 facts, 9 fed_pricing rows, 14 cb_decisions, 14 cpi rows, 12 per-R pricing/digest/glob entries, 12 yield tables) built by scripts/build.py; baseline_global.json (25 items as of 30 May 23:59) by scripts/baseline.py; closes by scripts/closes.py (dl/data/closes.json); checked by scripts/validate.py (validate_out.txt).
- Schema: identical to 2021-12 facts_global_1.json / baseline_global.json (top-level keys and order, row keys/order, value types). Topics as in 2021-12 plus "ECB" (the 2021 file had no ECB-specific topic). digest <= 450 chars (max 356) starting with the window dates; glob <= 60 with leading space (max 57).
- cb_decisions: carried pre-window rows ECB 14 Apr, MNB 26 Apr, Fed 4 May, BoE 5 May, CNB 5 May, NBR 10 May; in-window MNB +50bp to 5.90% (31 May), BoC +50bp to 1.50% (1 Jun), MNB 1W deposit 6.75% (2 Jun), NBU 10% -> 25% (2 Jun), RBA +50bp to 0.85% (7 Jun 06:30), BCCh +75bp to 9.00% (7 Jun 18:00 Santiago = 8 Jun 00:00 Warsaw), RBI +50bp to 4.90% (8 Jun), ECB hold / APP end 1 Jul / July +25bp signalled (9 Jun). NBP is in the Poland file.
- cpi: EA, DE, US, UK, CZ, HU, RO. In-window: DE May flash 7.9% (HICP 8.7%; 30 May 14:00, seed window), EA May flash 8.1%/core 3.8% (31 May), HU 10.7% (8 Jun), US 8.6%/6.0%, CZ 16.0%, RO 14.49% (all 10 Jun), DE final 7.9% (14 Jun). UK May CPI (22 Jun) and EA final (17 Jun) fall in part 2.

## Big picture (as sourced, no hindsight)
Going in (by 30 May 23:59): ECB DFR -0.50%, APP to end early Q3, Lagarde blog (23 May): lift-off in July, out of negative rates by end-Q3; Fed 0.75-1.00% after +50bp on 4 May (unanimous), QT from 1 Jun, minutes: 50bp at the next couple of meetings; BoE 1.00% (6-3, three for 50bp); CNB 5.75%; MNB base 5.40% (1W deposit 6.45%); NBR 3.75%; SNB -0.75%. Pricing: Fed 50bp in June and July "well-flagged", talk of a September pause; ECB July lift-off, 50bp talk; BoE 2.00% by end-2022 / 2.50% mid-2023. War: EU summit agreed late on 30 May to ban seaborne Russian oil; Brent spot $123.
- 30 May: DE flash CPI 7.9%; Lane: 25bp July and September; Waller: 50bp for several meetings; US holiday.
- 31 May: EA flash 8.1% (core 3.8%); MNB +50bp to 5.90%; oil rallies on the EU deal; Biden-Powell meeting.
- 1 Jun: QT starts; ISM 56.1, JOLTS 11.4m; BoC +50bp; OIS ~70% for a 50bp ECB July hike.
- 2 Jun: ~120bp ECB hikes priced for 2022, Bund 10Y highest since 2014; MNB 1W 6.75%; NBU 25%; OPEC+ 648k b/d; UK holiday.
- 3-5 Jun: payrolls 390k; Brainard/Mester/Waller hawkish; OIS ~2.75% year-end FF.
- 6 Jun: UST10 above 3%; ECB 35bp July / 118-125bp 2022 priced; Johnson survives (211-148).
- 7 Jun: RBA +50bp; Barclays/MS ECB calls.
- 8 Jun: Chile, India hikes; HU CPI 10.7%; ECB preview (135bp priced); Brent spot $129.
- 9 Jun: ECB decision and press conference; ~140bp priced; BTP spread widens.
- 10-12 Jun: US CPI 8.6%; UST2 3.06%; CZ 16.0%, RO 14.49%; MUFG: 75bp for July-Sept priced; 50bp Fed still the base case (CR preview).
- 13 Jun: S&P -3.9% (bear market), UST2 3.40%; WSJ 75bp; Refinitiv 20% -> 69%; UK GDP -0.3%; BoE 33bp priced.
- 14 Jun: FedWatch 89% for 75bp; Goldman 75bp; PPI; DE final CPI; Kazimir 50bp Sept; Gazprom Nord Stream cut; GBP ~$1.22.

## Access (as of 10 Dec 2026)
- **Trading Economics**: blocked for scripted fetches in this run (HTTP 403 to curl; a browser-UA retry was refused by the session's permission classifier and NOT pursued). WebFetch reached single TE items (calibration: ID 341650 = 2 May 2022 13:47 UTC, ID 345000 = 7 Jun 02:23 UTC, ~93 items/day, so 30 May - 15 Jun ~ 344250-345750), but item-by-item fetching was too slow to index; no TE item is cited. This is the main difference from the December 2021 method.
- **Pound Sterling Live** IDs 17010-17140 (24 May - 23 Jun) fetched with curl (dl/psl, text in dl/psltxt); JSON-LD datePublished in BST (+01:00), converted +1h. Main source for ECB/BoE/Fed pricing quotes and UK items.
- **Calculated Risk** Blogger feed (published 27 May - 15 Jun, 83 posts; dl/cr/feed.json, times ET -> +6h): US data, Sunday futures, FOMC preview, Goldman 75bp note.
- **Official**: ECB 14 Apr and 9 Jun press releases + 9 Jun press conference; Lagarde blog 23 May; Fed 4 May statement, 25 May minutes, Waller 30 May speech; BoE May 2022 summary; MNB 26 Apr and 31 May releases (Monetary Council list shows meetings 26 Apr, 31 May, 28 Jun - the brief's "MNB 21 Jun" is wrong); CNB repo-rate history; BoC 1 Jun; Destatis (Nos. 196, 221, 245 via search); Eurostat May flash PDF (CreationDate 30 May 12:18 UTC = prepared before embargo); ONS April CPI; CZSO April/May; KSH April/May.
- **Other dated pages**: Al Jazeera (UTC timestamps: OPEC+ 2 Jun 13:53Z; EU oil ban 31 May 02:10Z), investing.com/Reuters (MNB 1W 2 Jun; FedWatch 14 Jun), Dukascopy news IDs 144570-144780 (UTC; payrolls, CPI reaction, Kazimir), Lipper Alpha (Refinitiv 75bp odds, 13 Jun page date), WSJ URL (timestamp 1655147927 = 13 Jun 19:18 UTC), RBI, BCCh, NBU pages via search.
- **Data for closes** (read only for values dated C): US Treasury daily par yield CSV 2022; Bundesbank BBSIS Svensson 2Y/10Y; BoE IADB IUDSNZC (5Y)/IUDMNZC (10Y); MoF Japan jgbcme_all.csv; ECB eurofxref-hist; EIA Brent spot via FRED DCOILBRENTEU (EIA xls unreadable without xlrd); FRED SP500, NASDAQCOM, DJIA, VIXCLS, DCOILWTICO.
- Blocked/unusable: tradingeconomics (curl 403), theguardian (JS challenge; WebFetch refused), sharecast (Cloudflare), zacks (Incapsula), forexlive, cnbc, apnews, malaymail, bbj.hu, business-standard (403), insse.ro (tunnel closed), opec.org (403), RTHK (old items removed), cbr.ru (JS only).

## Timing judgements
- Scheduled releases at official times: Destatis 14:00 flash / 08:00 final, Eurostat 11:00, US 14:30 / 16:00, CZSO 09:00, KSH 08:30, MNB 14:00, BoC 16:00, ECB 13:45 (press conference 14:30), RBA 06:30, RBI 06:30, BCCh 00:00 (8 Jun), NBU 13:00 (14:00 Kyiv).
- EU oil-embargo agreement: Michel's tweet "at the end of the first day" of the summit (Mon 30 May; von der Leyen: "tonight"); exact minute not verified - placed in the seed window at 23:00 (approx). If a strict reading requires a timestamp, move it to R0601 (PSL 31 May 06:49 BST is the first retrieved dated report).
- Waller 30 May: speech page date only (Frankfurt lecture); 19:00 assumed - in the seed window either way. Lane interview: published Mon 30 May (per PSL), 09:00 assumed.
- Johnson confidence vote result (6 Jun ~21:00 BST): event time used (R0607); first retrieved report PSL 7 Jun 07:13 BST.
- MNB 1W deposit 2 Jun: Reuters item 03:45 (investing.com, time zone not shown, ET assumed = 09:45 Warsaw). FedWatch 89%: investing.com 14 Jun 07:31 (ET assumed = 13:31; either way inside R0615).
- Refinitiv 75bp odds (Lipper Alpha): page date 13 Jun only; 22:00 placeholder in R0614.
- RO May CPI (INS 10 Jun) and RO April CPI (11 May): release time assumed 09:00 Warsaw (INS site unreachable).
- Gazprom Nord Stream cap: reports dated 14 Jun; 18:00 placeholder (not verified).
- CR "FOMC Preview: 50bp Hike" (12 Jun 09:41 ET): the post carries a later "Update" with the 13 Jun Goldman 75bp call - only the original body (50bp expected) is used for R0613; Goldman's call is placed at CR's 13 Jun 20:48 ET post (R0615).

## Caveats / conflicts
- PSL pages with a later dateModified (used only for content that matches the original story): 17041 (SocGen FF peak 2.90% as of 27 May; modified 16 Jun), 17052 (modified 7 Jun), 17088 (CPI reaction; modified 15 Jun - its UMich sentiment line is NOT used, it may have been added later), 17096 (modified 15 Jun).
- ECB pricing quotes measure different things (OIS probability of 50bp in July; bp for July; bp by year-end 118-140bp; bp through end-2023). Recorded as quoted.
- Fed pricing: no CME FedWatch series; numbers are strategist/press quotes (OIS 2.75% year-end; 2.80-2.85% year-end; Refinitiv 69%; FedWatch 89%).
- Hungary May core 12.2% is from secondary sources (not read from KSH). Hungary April core 10.3% from the MNB 31 May statement.
- NBU vote split (7-2) exists only in a later-published summary - not used (vote null).
- Yield tables are not PAP tables: DE = Bundesbank Svensson fit (benchmark Bund a few bp higher), UK10 = BoE zero-coupon (UK5 in `use`; UK10 null on 02.06 and 03.06, Jubilee holidays), US = Treasury CMT (30.05 = 27.05 close, Memorial Day), JP = MoF. FR10/IT10/ES10/CZ10/HU10/UK2 null - to be taken from the curves agents' PAP tables.
- Brent: closes = EIA spot (FRED); no EIA value for 2 Jun (UK holiday). Facts quote CR futures levels on Sundays.
- Baseline MNB 1W deposit 6.45%: read from the Reuters 2 Jun item ("raised 30bp to 6.75%") - a later page used only for the prior level, as in the 2021 template.
- SNB 24 Mar hold at -0.75%: SNB page not text-extractable; level as published.

## Gaps
- No Trading Economics coverage: European equity closes, Bund benchmark quotes, intraday market colour, gas prices (TTF) and war news (Severodonetsk) are thin or missing; Gazprom cuts to the Netherlands/Denmark (30 May - 1 Jun) and the 3 Jun formal adoption of the EU sixth package not filed (no dated source retrieved).
- Not filed: Bank of Russia 10 Jun cut (page not extractable), NBS Serbia 9 Jun, US UMich sentiment (10 Jun), ISM services (3 Jun), euro-area Q1 GDP revision (8 Jun), OECD outlook (8 Jun), CNB 5 May vote split.
- No numeric BoE pricing between 30 May and 13 Jun.

## Validation
scripts/validate.py against the 2021-12 templates: top-level keys and order identical; row keys/order/types identical for facts, fed_pricing, cb_decisions, cpi, yield_tables and baseline items; dict sections keyed by the 12 R dates; ASCII only; facts sorted; every fact/fed_pricing row published inside its labelled window; carried CB/CPI rows published before 30 May, in-window rows inside 30 May - 14 Jun. 0 errors; 10 warnings, all schedule mentions known at the time (next meetings 16/22/28 Jun, data due 17/22 Jun). Max fact text 362.
