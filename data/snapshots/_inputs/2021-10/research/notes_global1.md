# Global PIT facts 30 Sep - 14 Oct 2021 (October part 1): working notes (agent gl1)
Windows (Warsaw publication time; CEST throughout, New York = Warsaw - 6h): R1001 = 30 Sep; R1004 = 1-3 Oct; R1005 = 4 Oct; R1006 = 5 Oct; R1007 = 6 Oct; R1008 = 7 Oct; R1011 = 8-10 Oct; R1012 = 11 Oct (US Columbus Day, no cash Treasury session); R1013 = 12 Oct; R1014 = 13 Oct; R1015 = 14 Oct.
Output: facts.json (51 facts, 6 fed_pricing rows, 9 cb_decisions, 17 cpi rows, 12 yield tables), built by scripts/build.py and checked by scripts/validate.py against 2026-11/research/facts_global_1.json.
- facts: published / window_report_date / topic / text / src; fed_pricing rows: published / text / src / window_report_date. Topics as in the template (geopolitics, markets, Fed, ECB, BoE, US data, EZ data, CNB, MNB, NBR, other CB).
- fed_pricing_by_R, ecb_pricing, boe_pricing, digest, glob: dicts keyed by the 11 R dates (1, 4, 5, 6, 7, 8, 11, 12, 13, 14, 15 Oct). Digest <= 450 chars (max 370), glob <= 60 chars with a leading space (max 52); digests start with the window dates.
- cb_decisions: carried pre-window (Fed 22 Sep, ECB 9 Sep, BoE 23 Sep, MNB 21 Sep); in-window CNB 30 Sep (+75bp to 1.50%), RBA 5 Oct (hold), NBR 5 Oct (+25bp to 1.50%), RBNZ 6 Oct (+25bp to 0.50%), BCCh 13 Oct (+125bp to 2.75%).
- cpi: EA, DE, FR, IT, ES, US (CPI and PCE), UK, CZ, HU, RO; previous prints marked "previous print (pre-window)".
- yield_tables: one table per C (29 Sep ... 14 Oct), keyed "DD.MM.2021 23:59" (= close of C; there is no 2021 PAP morning table), `use` names R and the source of each column.

## Big picture (as sourced, no hindsight)
Going in (by 29 Sep): Fed held 21-22 Sep, taper "may soon be warranted", dots split 9-9 on a 2022 hike; BoE held 0.10% on 23 Sep (QE 7-2), hike priced by Feb 2022; ECB transitory line (Sintra 28-29 Sep); UST10 ~1.55% after the late-September sell-off (UK led); Evergrande; gas and power crunch; US debt ceiling X-date 18 Oct; Spain September flash 4.0%.
- 30 Sep: CNB +75bp to 1.50% (50bp expected); DE flash CPI 4.1%, FR 2.1%; UST10 1.52-1.54%, Bund -0.18%; stopgap funding to 3 Dec; Bostic sees 2022 lift-off.
- 1-3 Oct: EZ flash HICP 3.4% (core 1.9%), IT 2.6%; US PCE +0.4% m/m, ISM 61.1; TTF record EUR100; ING: one Fed hike priced for 2022; Virag: series of 15bp hikes.
- 4 Oct: OPEC+ +400k bpd only, Brent >$81; Nasdaq >-2%; Evergrande halted in HK.
- 5 Oct: oil at 7Y high, UK-led sell-off, UST10 1.54%; NBR surprise +25bp, Romanian government falls; RBA hold; ISM services 61.9.
- 6 Oct: RBNZ +25bp; TTF EUR162 intraday then ~EUR116 after Putin; ADP 568k; German orders -7.7%; McConnell debt-limit offer; MNB minutes.
- 7 Oct: ECB account (upside risks, persistence); debt-limit deal; DE IP -4.0%; UST10 1.58%.
- 8-10 Oct: Senate passes debt-limit rise; payrolls 194k (500k exp.), UST10 1.61%; futures fully price a Dec 2022 hike; HU CPI 5.5%; Saunders (BoE): Feb priced, Dec half; Czech election: Spolu+PirStan majority.
- 11 Oct: US bonds shut; Brent ~$84; Bund -0.12% (highest since May); 10bp ECB hike by end-2022 fully priced; BoE first hike almost fully priced by end-2021; CZ CPI 4.9%.
- 12 Oct: ZEW down; EU EUR12bn green bond; IMF WEO 5.9%/4.9%; Clarida/Bostic: November taper on track; RO CPI 6.29%.
- 13 Oct: US CPI 5.4% (core 4.0%); FOMC minutes (taper from mid-Nov/mid-Dec to mid-2022); Sep 2022 Fed hike fully priced (ING); House passes debt-limit rise; Chile +125bp.
- 14 Oct: US PPI 8.6%, claims 293k; yields ease (UST10 1.52%); ING: EUR OIS +10bp by end-2022, +19bp in 2023.

## Access (as of 8 Dec 2026)
- Santander Bank Polska Codziennik (erste.pl archive, SP/txt): front pages and calendar tables (consensus/actual) for 30 Sep - 15 Oct; used for closes and data prints. A daily dated D is a fact source for its own window only; it is cited here as evidence of the previous day's events, which are placed at their own (earlier) release times.
- ING THINK Rates Spark PDFs (think.ing.com/downloads/pdf/article/<slug>; page date only, published in the European morning, time set to 08:00 as an assumption): 28 Sep, 29 Sep, 1, 6, 7, 12, 13, 14 Oct. Not found: 30 Sep, 4, 5, 8, 11 Oct. Later-dated notes downloaded by the slug probe (15 Oct+) were deleted unread.
- Web (WebSearch to locate, WebFetch to read): CNBC (13 Oct bond story), Reuters copies on investing.com / euronews / brecorder (8 Oct fed funds futures, 11 Oct BoE CME odds, 11 Oct ECB pricing), Bloomberg via investing.com (11 Oct BoE), INSEE, Eurostat, Istat, CNB, BNR, RBNZ (rnz), RBA (theadviser), BCCh, Agerpres, Washington Times, NPR, Euronews, Caixin, Bloomberg headline (TTF 1 Oct), CNBC (6 Oct gas).
- Blocked: investing.com historical data (403/current only), MarketWatch and WSJ CSV (401/bot wall), stooq (JS wall), ECB data API FM benchmark series (no daily benchmark series / 503), BoE IADB CSV (error page), Trading Economics news IDs for 2021 unknown (2026 ID range only), cnbc.com via curl (403; WebFetch works).
- Yield data files (dl/): US Treasury daily par yield curve 2021 CSV; MoF Japan jgbcme_all.csv; Bundesbank BBSIS zero-coupon 2Y/10Y (R02XX, R10XX); BoE glcnominalddata.zip (sheet "4. spot curve", 2Y and 10Y).

## Timing judgements
- Pre-announced data/decisions at official release times (US 14:30, ISM 16:00, Eurostat 11:00, Destatis 08:00/14:00, INSEE 08:45, Istat 11:00, KSH 08:30, CZSO 09:00, CNB 14:30, RBA 05:30, RBNZ 03:00, FOMC minutes 20:00, ECB account 13:30). Assumed times flagged: NBR 5 Oct 14:00, INS 12 Oct 08:00, MNB minutes 6 Oct 14:00, BCCh 13 Oct 23:00, stopgap bill 30 Sep 22:00, Bostic 30 Sep 16:00, Lagarde 8 Oct 18:00, IMF WEO 12 Oct 15:00, Clarida/Bostic 12 Oct 18:00.
- US Senate debt-limit vote (evening 7 Oct ET) placed at 8 Oct 01:30 Warsaw (R1011); House vote (evening 12 Oct ET) at 13 Oct 01:00 (R1014). The Schumer-McConnell deal (7 Oct, US morning) sits in R1008.
- Saunders' Telegraph interview (Sat 9 Oct, Reuters same day) in R1011; Bloomberg's BoE pricing story (11 Oct, page time 05:24, zone unstated) and Reuters CME odds (11 Oct 09:25) in R1012.
- Bostic's 30 Sep remarks and the 5 Oct ECB remarks (Holzmann, Villeroy) are known from ING notes dated the next morning; they are placed on the day they were made (first publication), with the ING note as the source read.
- Evergrande trading halt at 09:00 HKT 4 Oct = 03:00 Warsaw (R1005).

## Caveats / conflicts
- **Bund 10Y in the yield tables is the benchmark close as quoted in words by the Santander daily** (rounded, "~" for "near"): 30 Sep -0.18% is inconsistent with "-0.23% (29 Sep) +3bp"; 6 Oct and 12 Oct are derived from neighbouring statements; 1 Oct and 14 Oct are null. The Bundesbank fitted zero-coupon 10Y (in each `use` note) is 2-7bp lower and moves differently (e.g. 5 Oct -0.25% vs -0.18% benchmark) - it is not a substitute for the benchmark. DE2 is the Bundesbank zero-coupon 2Y (no benchmark Schatz source).
- **UK2/UK10 are BoE fitted nominal zero-coupon yields**, not benchmark gilt closes (10Y close to benchmark levels, e.g. 1.17% on 8 Oct).
- **US**: Treasury CMT (~15:30 ET) vs CNBC/Santander 16:00-17:00 closes differ by up to 2bp (13 Oct CMT 1.56% vs CNBC 1.542%; 30 Sep CMT 1.52% vs Santander 1.54%). No 11 Oct row (Columbus Day): US2/US10 null, stamp_US null.
- FR10, IT10, ES10, CZ10, HU10: null for all C dates (no accessible dated source).
- German September flash: Santander's calendar gives the previous print as 3.4% (HICP); Destatis CPI was 3.9%. The cpi row carries CPI 4.1%.
- France: ING (1 Oct) says French CPI "came in at 2.8%", INSEE provisional is CPI 2.1% / HICP 2.7%; INSEE used.
- BoE pricing: Saunders (9 Oct) "Feb fully, Dec half"; Bloomberg (11 Oct) "first hike almost fully priced by end-2021"; CME (11 Oct) Dec 45% - different instruments, recorded as sourced.
- ECB pricing: ING 7 Oct "first hike in the course of 2023" vs Reuters 11 Oct "10bp hike by end-2022 fully priced" (Eonia futures) - both recorded; ING 14 Oct reconciles (+10bp overnight by end-2022).

## Gaps
- Not retrieved/verified, left out: Spain September final CPI (14 Oct), UK August GDP (13 Oct) and labour data (12 Oct), JOLTS, China PMI/CPI/PPI, Evergrande missed coupons (11 Oct), Fantasia default, BoK (12 Oct), MAS (14 Oct), Peru, Iceland, NBS, Banxico/BanRep (30 Sep), CBRT personnel changes, MNB weekly one-week deposit tenders (7 and 14 Oct), Kishida taking office (4 Oct), UK CPI/Japan CPI previous prints other than UK August.
- Fed pricing for R1001 carried from the September SEP and ING 29 Sep (no numeric futures quote dated 30 Sep).
- Oil/gas closes are only those quoted in words (Santander, CNBC, Bloomberg); no settlement series.

## Validation
scripts/validate.py vs 2026-11/research/facts_global_1.json: top-level keys and order identical; row key order and types identical for facts, fed_pricing, cb_decisions (vote str|null), cpi (core float|null), yield_tables (13 yields + stamp_EU, stamp_US, use); dict sections keyed by the 11 R dates; ASCII only; facts and fed_pricing sorted and inside their labelled windows; cb/cpi rows published by 14 Oct. 0 errors. 1 warning: "3 Dec" mentioned (the stopgap funding/debt-limit horizon known at the time - not hindsight).
