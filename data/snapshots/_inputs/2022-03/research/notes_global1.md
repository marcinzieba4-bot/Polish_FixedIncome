# Global PIT facts 25 Feb - 14 Mar 2022 (March part 1, seed R 28 Feb + R 1-15 Mar): working notes (agent global1)
Windows (Warsaw publication time, CET throughout; New York = Warsaw - 6h until US DST on Sun 13 Mar, so US 08:30 releases = 14:30 and FOMC 14:00 = 20:00 up to 11 Mar; from 14 Mar New York = Warsaw - 5h, FOMC statement 16 Mar = 19:00 Warsaw): R0228 = 25-27 Feb (seed); R0301 = 28 Feb; R0302 = 1 Mar; R0303 = 2 Mar; R0304 = 3 Mar; R0307 = 4-6 Mar; R0308 = 7 Mar; R0309 = 8 Mar; R0310 = 9 Mar; R0311 = 10 Mar; R0314 = 11-13 Mar; R0315 = 14 Mar.
Outputs: baseline_global.json (24 items as of 27 Feb 23:59, scripts/baseline.py); facts_global_1.json (86 facts, 9 fed_pricing rows, 13 cb_decisions, 10 cpi rows, 12 per-R pricing/digest/glob entries, 12 yield tables; scripts/build.py); scripts/validate.py.
- Schema: identical to 2021-12 facts_global_1.json / baseline_global.json (top-level keys and order, row keys/order, value types; vote str|null, core float|null). validate.py: 0 errors (keys/types, 12 R keys in every dict section, facts sorted, every fact/fed_pricing row published inside its labelled window, carried CB/CPI rows before 14 Mar 23:59, baseline items published by 27 Feb 23:59 except the 25 Feb close table, ASCII only). Max fact text 368, digest 413 (<=450, starts with window dates), glob 55 (<=60, leading space).
- Topics: markets, energy, sanctions, sovereign, geopolitics, Fed, ECB, BoE, MNB, CNB, other CB, US data, EZ data, CEE (CZ CPI + MNB 10 Mar). "sanctions" and "energy" are new topic labels vs 2021 (downstream code does not key on topic - check).

## Big picture (as sourced, no hindsight)
Going in (by 27 Feb): Fed 0-0.25%, lift-off signalled for 16 Mar, ~87% for 25bp (13% 50bp) after the invasion; ECB DFR -0.50%, PEPP ends March, OIS ~40bp of 2022 hikes (24 Feb), Lagarde data-dependent (25 Feb), next meeting 10 Mar; BoE 0.50% (5-4, four for 50bp), 135bp priced for rest of 2022, next 17 Mar; CNB 4.50% (3 Feb, 5-2), next monetary meeting 31 Mar per its Dec-2021 calendar; MNB base 3.40% (22 Feb), 1W deposit 4.60% (24 Feb), next 22 Mar. US CPI Jan 7.5%/6.0%, PCE 6.1%/5.2%; EA HICP Jan 5.1%/2.3%; CZ 9.9%, HU 7.9%. Invasion 24 Feb; Brent $105.79 high, TTF >EUR134; 25 Feb rebound (S&P 4,384.65, UST10 1.97%, Bund ~0.23%). Ratings: Moody's review, Fitch Ukraine CCC, S&P Russia BB+. 26 Feb 23:10 joint SWIFT/CBR statement; 27 Feb nuclear alert, EU airspace/arms, German EUR100bn fund.
- 28 Feb: CBR 20%, rouble ~110, MOEX shut; US/UK/JP/CA ban CBR dealings; Sberbank Europe FOLTF; ECB Sept hike priced, ~30bp by year-end; UST10 1.83% close.
- 1 Mar: risk-off, Bund negative, UST10 1.72%; German HICP 5.5%; ECB 27bp priced; Fed 50bp odds 6.5%; IEA release (not separately sourced); RBA hold.
- 2 Mar: EA HICP 5.8%/2.7%; Powell backs 25bp; BoC +25bp; EU SWIFT list (7 banks); OPEC+ +400k; TTF record EUR165; Brent ~$113.
- 3 Mar: Fitch B / Moody's B3 (Russia); MNB 1W 5.35%; ~5 Fed hikes priced.
- 4-6 Mar: Zaporizhzhia fire; payrolls 678k; S&P CCC-; CNB FX intervention; worst European week since Mar 2020; Blinken oil-ban talks; Visa/MC exit; Moody's Ca, Ukraine Caa2.
- 7 Mar: Brent ~$140, TTF >EUR345, EUR/USD 1.0859; S&P -2.95%.
- 8 Mar: US oil/LNG/coal ban, UK phase-out, REPowerEU; MNB corridor; nickel >$100k.
- 9 Mar: Fitch C; Brent -13%; Stoxx +4.2%, S&P +2.6%; EU joint-bond reports.
- 10 Mar: ECB faster taper, hikes "some time after" APP end, projections 5.1/2.1/1.9; US CPI 7.9%/6.4%; MNB 1W 5.85%; CZ CPI 11.1%; Antalya talks fail.
- 11-13 Mar: MFN revocation; Versailles; UMich 59.7; Yavoriv strike; Siluanov ~$300bn frozen, FX debt in roubles.
- 14 Mar: Shenzhen lockdown; talks paused; UST10 2.14%, UST2 1.87%; 6+ Fed hikes priced.

## Access (as of 10 Dec 2026)
- **Trading Economics is blocked** (HTTP 403 from TE itself for /news/<id>); the 2021 TE-by-ID method could not be used. Not worked around.
- **strefainwestorow.pl (PAP Biznes)**: listing pages /wiadomosci?page=2695-2745 (17 Feb-17 Mar 2022 as of Dec 2026; dl/pap/slugs.txt, 1,530 slugs); 236 selected articles downloaded (dl/pap/art; ~10-20 s per page, sequential). Article time on the page = exact publication time (Warsaw). Main source for market wraps, sanctions, ratings, oil, MNB 3 Mar, Powell, yield tables.
- **Pound Sterling Live** IDs 16560-16705 (14 Feb-17 Mar 2022): JSON-LD datePublished in UTC (+1h = Warsaw); main source of BoE/ECB/Fed OIS quotes. Several items carry a later dateModified (16606, 16607, 16616, 16627, 16634, 16653, 16662, 16670, 16671, 16683): stamps use datePublished; 16670 (BoE 152bp) was modified next morning - flag.
- **Official**: Fed 26 Jan statement and 2 Mar testimony; ECB 10 Mar press release and monetary policy statement (projections); MNB 22 Feb and 8 Mar releases; CNB 4 Mar intervention release and 2022 meeting calendar (published 10 Dec 2021: monetary meetings 3 Feb, 31 Mar, 5 May...); White House archive 26 Feb joint statement (page time 17:10 EST); EC presscorner API (STATEMENT/22/1441, 27 Feb 16:30); Eurostat PDFs 23 Feb, 2 Mar; CZSO January page. BLS (403), KSH, IEA (Cloudflare) not readable - cited by URL with values from secondary dated sources.
- **Data for closes** (read only for values dated C): US Treasury par-yield CSV 2022; ECB eurofxref-hist; EIA Brent spot (RBRTE, HTML leaf page); PAP/Bloomberg morning yield tables 24 Feb-15 Mar (dl/pap/tabs.json).
- **Web search / WebFetch** only to locate/date: BBJ 24 Feb 14:00 (MNB 1W 4.60%), Economx 3 Mar 09:15 (MNB 5.35%), MNI 10 Mar 08:25 (MNB 5.85%, time zone not stated), Yahoo Finance 24 Feb (CME 87%), Euronews/Reuters 28 Feb, Natural Gas World 25 Feb (TTF), Axios 27 Feb (nuclear alert), KSH/CNB/MNB CPI confirmations.

## Timing judgements
- Yield tables: key "DD.MM.YYYY close" = C. EU/UK/CZ/HU/JP values = 'current' column of the PAP table published the next morning ~06:35 (verified: that column equals the prior European close, e.g. Bund 0.17% for 24 Feb, quoted by PAP 25 Feb 15:09 as "+6bp to 0.23%"); US values = Treasury CMT for C (the PAP US column is an overnight quote). The table for 14 Mar closes is the 15 Mar table (levels only). UK5 given in `use`.
- Baseline "core closes 2022-02-25" is read from the PAP table of 28 Feb 06:37 (published after I; read for the dated close only).
- Powell 2 Mar: prepared text stamped 14:30 (Fed posting 08:30 EST assumed; hearing 10:00 EST = 16:00 Warsaw); Q&A ("inclined to support 25bp", larger later if needed) from PAP 17:37.
- Biden SOTU 21:00 EST 1 Mar = 03:00 Warsaw 2 Mar -> R0303.
- Fitch (B) and Moody's (B3) on Russia: agency releases late 2 Mar US time; first timed source PAP 3 Mar 07:22 -> R0304 (they may have been public just before 23:59 on 2 Mar: flag). S&P CCC- (3 Mar US time) -> first timed source PAP 4 Mar 15:09 -> R0307 (same flag). Fitch C (8 Mar US time) -> PAP 9 Mar 14:57 -> R0310 (same flag). S&P BB+ (25 Feb US evening) -> PAP 26 Feb 15:38 (seed window either way).
- CBR 20% (28 Feb): announced on the Moscow morning; stamped with the first PAP mention 15:14 (upper bound; same window).
- Putin nuclear alert (27 Feb): televised Sunday; Axios page date only, 14:00 assumed. EC statement 27 Feb: presscorner metadata 16:30.
- CNB intervention (4 Mar): CNB page date only, 12:00 assumed. MNB 8 Mar corridor: page date only, 14:00 assumed. REPowerEU (8 Mar): 13:00 assumed. MNB 10 Mar: tender 09:00 assumed (MNI 08:25, zone not stated).
- Biden oil ban 8 Mar: remarks ~10:45 EST = 16:45 Warsaw (Bloomberg flagged it before the US open, PAP 16:43); cited PAP 18:48.
- Reuters 28 Feb pricing via Euronews: page stamp 13:45 CET, but the Fed 50bp odds of 6.5% are described as "late Monday" (text updated later) -> the 6.5% is placed in R0302 (1 Mar window, stamp 06:00), the rest of the item (ECB 30bp, BoE) in R0301.
- Shenzhen lockdown was announced Sunday 13 Mar; the fact is the 14 Mar market reaction (PAP 08:37) -> R0315; the announcement itself is mentioned only there (no timed 13 Mar source).
- Hungary February CPI: release date 8 Mar 08:30 assumed (January was released late, 11 Feb) - flag.

## Caveats / conflicts
- **Fed pricing**: quoted numbers measure different things (CME March 25 vs 50bp odds; "five"/"six" 25bp hikes in 2022 from PAP; "up to 160bp" from PSL). No CME FedWatch snapshot read directly.
- **ECB pricing**: 40bp (PSL 24 Feb) -> 30bp (Reuters 28 Feb) -> 27bp (PSL 1 Mar) -> 33bp into the 10 Mar meeting (ING via PSL); no post-meeting number.
- **BoE pricing**: PSL numbers 135bp (24 Feb), 126bp (end-Feb), 111bp (1 Mar), ~100bp (2 Mar), 127bp (3 Mar, different article/data source), ~152bp (10 Mar) - not a consistent series.
- **PAP errors**: 14 Mar 22:28 gives the S&P level as 12,581.22 (Nasdaq's) - only the -0.74% change is used; 9 Mar text says Fitch acted "on Thursday" - the Fitch C action was 8 Mar.
- TTF levels are reported intraday/front-month quotes, not settlements.
- CNB March meeting: the Dec-2021 calendar says 31 Mar; the brief's lead said 30 Mar - baseline carries 31 Mar (as published by I); global2 should check for a later date change.

## Gaps
- No TE; no Bloomberg/Reuters originals (paywalled/blocked); IEA 60mb release (1 Mar) and Russia's 5 Mar decree on rouble payments to "unfriendly" creditors not covered by a timed source; China military-aid reports (13 Mar evening) not covered.
- No ECB account (3 Mar) facts; no UK data except via pricing texts; no NBR (Romania) items; no Ukraine NBU items.
- PAP Wall St close of 28 Feb not downloaded (UST/CMT used in digest); Europe close tables used only via wrap articles.
- BLS, KSH, IEA pages could not be fetched; values taken from PAP or confirmed via secondary sources.
