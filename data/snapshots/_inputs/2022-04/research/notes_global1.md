# Global PIT facts 30 Mar - 13 Apr 2022 (April 2022 part 1, seed R 31 Mar + R 1-14 Apr): working notes
Windows (Warsaw publication time, CEST throughout; New York = Warsaw - 6h, so US 08:30 ET releases = 14:30 Warsaw, FOMC/minutes 14:00 ET = 20:00): R0331 = 30 Mar (seed); R0401 = 31 Mar; R0404 = 1-3 Apr; R0405 = 4 Apr; R0406 = 5 Apr; R0407 = 6 Apr; R0408 = 7 Apr; R0411 = 8-10 Apr; R0412 = 11 Apr; R0413 = 12 Apr; R0414 = 13 Apr.
Outputs: facts_global_1.json (73 facts, 14 fed_pricing rows, 14 cb_decisions, 14 cpi rows, 11 per-R pricing/digest/glob entries, 11 yield tables) built by scripts/build.py; baseline_global.json (26 items as of 30 Mar 23:59 CEST) built by the same script; checked by scripts/validate.py.
- Schema: identical to 2021-12 facts_global_1.json / baseline_global.json (top-level keys and order, row keys/order, value types; vote str|null, core float|null; yield-table nulls for FR/IT/ES/CZ/HU/UK2 as in the template). Topics as in 2021-12 plus "energy" and "UK data" (downstream write_facts_dec.py reads only digest, glob, fed_pricing_by_R).
- digest (<= 450 chars, max 404) starts with the window label ("30 Mar: ", "1-3 Apr: ", "8-10 Apr: "); glob (<= 60, leading space, max 55).
- cb_decisions: carried pre-window rows ECB 10 Mar, Fed 16 Mar, BoE 17 Mar, CNB 3 Feb, NBR 9 Feb, MNB 22 Mar (base 4.40%) and 24 Mar (1W deposit 6.15%); in-window: CNB +50bp to 5.00% 5-2 (31 Mar), MNB 1W held 6.15% (31 Mar, 7 Apr - the latter a surprise), RBA hold/drops 'patient' (5 Apr), NBR +50bp to 3.00% (5 Apr), RBNZ +50bp to 1.50% and BoC +50bp to 1.00% with QT (13 Apr). NBP covered by the Poland files.
- cpi: EA, DE, US, UK, CZ, HU (previous prints carried) + RO March. In-window: DE March flash 7.3% (30 Mar 14:00, seed window), EA flash 7.5%/core 3.0% (1 Apr), HU 8.5%/9.1% (8 Apr), CZ 12.7% (11 Apr), DE final 7.3%, US 8.5%/6.5%, RO 10.15% (12 Apr), UK 7.0%/5.7% (13 Apr).

## Big picture (as sourced, no hindsight)
Going in (sources dated by 30 Mar): Fed hiked 25bp to 0.25-0.50% on 16 Mar (Bullard for 50bp), dots 1.9% end-2022 / 2.8% end-2023, QT "at a coming meeting"; Powell (21 Mar) open to 50bp moves. ECB 10 Mar: DFR -0.50%, APP 40/30/20bn Apr-Jun, Q3 end data-dependent, hikes "some time after". BoE 17 Mar +25bp to 0.75% (8-1), softer guidance; Bailey 28 Mar dovish. CNB 4.50%, MNB base 4.40% with 1W deposit 6.15%, NBR 2.50%. Pricing: Fed May 50bp highly probable, ~2.5% by year-end; ECB June/July not fully priced; BoE May hike near-certain, ~2% by year-end. War: Istanbul talks 29 Mar, de-escalation claims doubted; gas-for-roubles standoff, German gas early warning (30 Mar). Brent spot $115.6; UST10 2.35%, UST2 2.31%; Bund 10Y 0.61% (Svensson).
- 31 Mar: US SPR 1m b/d for six months; Putin's rouble decree; CNB +50bp; ING: >2 ECB hikes priced for 2022, UST 2s10s near inversion.
- 1-3 Apr: EA HICP 7.5%; payrolls 431k, 3.6%; UST 2s10s inverted at the close; Bucha.
- 4 Apr: sanctions calls; Fed ~3% by late 2023 priced.
- 5 Apr: Brainard (rapid QT from May); EU 5th package proposal (coal); Commission triggers conditionality vs Hungary; RBA, NBR.
- 6 Apr: FOMC minutes (50bp moves, $60bn+$35bn caps); US blocks Sberbank/Alfa; IEA 120m barrels.
- 7 Apr: May 50bp fully priced; ECB account hawkish; Bullard 3.5%; MNB surprise hold; UN HRC suspension.
- 8-10 Apr: bond rout (UST10 2.72%); HU CPI; EU adopts package; S&P SD on Russia; French first round.
- 11 Apr: CZ CPI 12.7%; UK GDP +0.1%; UST10 2.79%, Bund 2Y positive.
- 12 Apr: US CPI 8.5% (core soft), UST2 -11bp; EUR curve 8 hikes / US 11 by end-2023 (ING); oil rebounds on EU embargo talk.
- 13 Apr: UK CPI 7.0%; RBNZ, BoC +50bp; US PPI 11.2%; ECB spread-tool report.

## Access (as of 10 Dec 2026)
- **Trading Economics: 403 (site-side bot block) in this run** - the 2021 method (TE news-ID crawl) could not be used; no attempt was made to work around it. Replacement main source:
- **Pound Sterling Live** IDs 16700-16806 (17 Mar - 14 Apr 2022) fetched (dl/psl/, index psl.json via scripts/pslparse.py): JSON-LD datePublished/dateModified (+01:00 BST) converted to CEST (+1h). Main numeric source for Fed/BoE pricing and daily colour. Pages with a later dateModified: 16719, 16771, 16777, 16791, 16804 (updated 20 Apr; 16791 used only for its 12 Apr facts, flagged here), 16755 (updated 1 Apr 08:31, used for 31 Mar content).
- **ING THINK** Rates Spark notes of 31 Mar, 6 Apr, 7 Apr, 12 Apr (page date only; 08:00 assumed - they are morning notes). The listing is JS-rendered; slugs found via search.
- **Official**: Fed (16 Mar statement, 6 Apr minutes, Brainard 5 Apr, Powell 21 Mar), St. Louis Fed (Bullard 7 Apr), ECB (10 Mar decision, 7 Apr account), BoE (17 Mar), CNB (31 Mar), MNB (22 Mar), Eurostat (1 Apr flash PDF, CreationDate 31 Mar 14:53 UTC = prepared before the embargo; 17 Mar final page), Destatis (11 Mar, 30 Mar, 12 Apr), ONS (Feb, Mar bulletins), CZSO, KSH, BMWK (30 Mar), US Treasury (6 Apr), UN News (7 Apr, JSON-LD 12:33 ET), White House archive (31 Mar SPR), EC statement 22/2281 (5 Apr), EU Council (8 Apr; host returns 403 to curl, URL from search), S&P research update 9 Apr. BLS pages return 403 to curl (cited by archive URL; values cross-checked in PSL).
- **MNB weekly 1W deposit**: Penzcentrum 24 Mar (raise to 6.15%), Bankmonitor 31 Mar (hold), Economx 7 Apr 09:03 and Infostart 7 Apr 10:19 (surprise hold vs 30bp expected). The mnb.hu tender notices themselves were not retrieved.
- **Data for closes** (read only for values dated C): Treasury CMT 2022 CSV; Bundesbank BBSIS Svensson 2Y/5Y/10Y; BoE IADB IUDSNZC/IUDMNZC (5Y/10Y zero-coupon); MoF Japan jgbcme_all.csv; ECB eurofxref-hist; EIA Brent spot (RBRTE). dl/data/closes.json (28 Mar - 14 Apr; 14 Apr not used in this part).
- Blocked/unusable: tradingeconomics.com (403), theguardian.com (JS challenge), apnews.com, forexlive, fxstreet, investing.com, cnbc (403). No CME FedWatch quote found.

## Timing judgements
- Scheduled releases at official times: Eurostat 11:00, Destatis 14:00 flash / 08:00 final, ONS 07:00 BST = 08:00 CEST (pre-window February print 07:00 GMT = 08:00 CET), BLS 14:30 (pre-window 10 Mar print 08:30 EST = 14:30 CET), CZSO 09:00, KSH 08:30, FOMC minutes 20:00, ECB account 13:30, BoC 16:00, RBNZ 04:00, RBA 06:30. Fed 16 Mar statement 19:00 CET (5h gap, US DST from 13 Mar, Europe from 27 Mar); Powell 21 Mar NABE 17:00 CET.
- Assumed times (page date only): BMWK 30 Mar (10:00), Lagarde 30 Mar Nicosia speech (18:00; ING 31 Mar says "just yesterday"), SPR fact sheet 31 Mar (12:00), Putin rouble decree 31 Mar (18:00), CNB 31 Mar (14:30), MNB tenders 31 Mar (10:00), Bucha (3 Apr 12:00; first reports 2 Apr), EC 5th package statement and Hungary conditionality (5 Apr 12:00), NBR 5 Apr (14:00), Brainard 5 Apr (10:05 ET = 16:05), US Treasury and IEA/NPR 6 Apr (18:00), Bullard 7 Apr (19:00), EU Council adoption 8 Apr (14:00), S&P SD (dated 9 Apr; time unknown, 08:00 set - either way inside the 8-10 Apr window), French exit polls 10 Apr 20:00, Romania CPI 12 Apr (07:00 CEST = INS 08:00 local).
- Wunsch's "zero deposit rate by year-end" (6 Apr) enters only via ING 7 Apr (R0408); Bloomberg's ECB spread-tool report ("earlier this week") enters via PSL 13 Apr 16:04 (R0414) - the original Bloomberg time was not established.
- EU 5th package: ambassadors agreed on 7 Apr evening (reports); only the formal 8 Apr adoption is filed (R0411).
- Payrolls: PSL 1 Apr 18:10 prints 413k (typo); BLS 431k used.
- Fed funds futures 2.50-2.75% by end-2022 is Reuters' 7 Apr report on Bullard (via investing.com/Yahoo; page date); filed with the St. Louis Fed release as src.

## Caveats / conflicts
- **Pricing**: no timestamped OIS/FedWatch/SONIA/ESTR curves; quotes are strategist or journalist statements (different measures: hikes in calendar 2022, terminal by late 2023, OIS for a meeting). ECB: "more than two hikes before end-2022" (ING 31 Mar) vs "June/July not fully priced" (BMO 30 Mar) vs "eight hikes by end-2023" (ING 12 Apr) vs a priced July hike (Nomura 12 Apr). BoE: "~2% by year-end" and "5+ hikes" and "140bp in 2022" are consistent in magnitude.
- **Yield tables are not PAP tables**: DE = Bundesbank Svensson (e.g. 30 Mar 0.61% vs ING "10Y testing 0.7%" on 31 Mar), UK10 = BoE zero-coupon, JP = MoF Tokyo close, US = Treasury CMT. FR10/IT10/ES10/CZ10/HU10 and UK2 null (ING 7 Apr: Italy-Bund near 170bp).
- UST 2s10s: CMT close inverted only on 1 Apr (2.44/2.39) and 4 Apr (2.43/2.42); ING 6 Apr refers to a brief intraday inversion "a week ago" (29 Mar) - not filed as a dated fact.
- Brent: EIA spot used throughout; PSL quotes futures (~$100 on 12 Apr intraday).
- NBR 9 Feb and CNB 3 Feb carried rows: levels confirmed by the later in-window releases; dates/times not re-read from primary pages.

## Gaps
- No Kramatorsk (8 Apr), Russian Eurobond payment block (4-5 Apr), OPEC+ 31 Mar decision, ISM, jobless claims, US PCE (31 Mar), ZEW, Sentix values: no accessible dated source retrieved in time (TE blocked). The Moskva incident (late 13 Apr / 14 Apr) is left to global2: its first publication time could not be fixed before 13 Apr 23:59.
- Fed speakers other than Brainard/Bullard/Powell (Daly, Waller, Williams, George, Evans) not filed. RBI 8 Apr hold not filed (no source retrieved).
- RO February CPI only in a note (8.53%).

## Validation
scripts/validate.py against 2021-12 facts_global_1.json and baseline_global.json: top-level keys and order identical; row keys/order/types identical for facts, fed_pricing, cb_decisions, cpi, yield_tables, baseline items; dict sections keyed by the 11 R dates; ASCII only; facts sorted; every fact/fed_pricing row published inside its labelled window; carried CB/CPI rows published before 30 Mar, in-window rows inside 30 Mar - 13 Apr; no ISO date after 14 Apr; baseline items published by 30 Mar. 0 errors. Max fact text 408 (template 431), fed_pricing 158, pricing-dict 140 (template 139), digest 404.
Dates after the window appear only as scheduled items (EA final CPI 20 Apr, French run-off 24 Apr, BoC QT start 25 Apr, MNB 26 Apr, BoJ 27-28 Apr, DE flash 28 Apr, FOMC 3-4 May, BoE/CNB 5 May, NBR 10 May, ECB 9 Jun), all published/scheduled before the relevant cut-off.
