# Global PIT facts 29 Nov - 14 Dec 2021 (December part 1, seed R 30 Nov + R 1-15 Dec): working notes
Windows (Warsaw publication time, CET throughout; New York = Warsaw - 6h, so US 08:30 ET releases = 14:30 Warsaw, FOMC 14:00 ET = 20:00): R1130 = 29 Nov (seed); R1201 = 30 Nov; R1202 = 1 Dec; R1203 = 2 Dec; R1206 = 3-5 Dec; R1207 = 6 Dec; R1208 = 7 Dec; R1209 = 8 Dec; R1210 = 9 Dec; R1213 = 10-12 Dec; R1214 = 13 Dec; R1215 = 14 Dec.
Outputs: facts.json (51 facts, 11 fed_pricing rows, 16 cb_decisions, 14 cpi rows, 12 per-R pricing/digest/glob entries, 12 yield tables) built by scripts/build.py; baseline_global.json (25 dated items as of 29 Nov 23:59) by scripts/baseline.py; checked by scripts/validate.py.
- Schema: identical to 2026-11 facts_global_1.json (top-level keys and order, row keys/order, value types; vote str|null, core float|null). Topics as in 2026 plus "CEE" for HU/CZ/RO CPI facts (2026 had no CEE CPI facts; downstream code does not key on topic - check if it matters).
- digest (<= 450 chars, max 387) starts with the window dates (gen_wk.py strip regex matches "29 Nov: " and "3-5 Dec: "); glob (<= 60, leading space, max 56).
- cb_decisions: carried pre-window rows (ECB 28 Oct, Fed 3 Nov, BoE and CNB 4 Nov, NBR 9 Nov, MNB 16 Nov) from official pages/TE; in-window: MNB corridor widening (30 Nov), MNB 1W deposit 3.10% (2 Dec) and 3.30% (9 Dec), RBA hold 0.10% (7 Dec), RBI hold 4.00%, BoC hold 0.25%, BCB +150bp to 9.25% (8 Dec), NBU +50bp to 9% (9 Dec), MNB +30bp to 2.40% (14 Dec), Chile +125bp to 4.00% (14 Dec). NBP 8 Dec mentioned only in a fact text (Poland file).
- cpi: EA, DE, US, UK, CZ, HU, RO; previous prints carried ("previous print (pre-window ...)"). In-window: DE Nov flash (29 Nov 14:00), EA Nov flash 4.9%/core 2.6% (30 Nov 11:00), HU 7.4%/5.3% (8 Dec), DE final 5.2% and CZ 6.0% and US 6.8%/4.9% (10 Dec), RO 7.8% (13 Dec).

## Big picture (as sourced, no hindsight)
Going in (sources dated by 29 Nov): ECB DFR -0.50%, PEPP EUR1,850bn to at least end-March 2022 at a moderately lower pace, APP EUR20bn/month (28 Oct); Fed 0-0.25% with taper of $15bn/month from November (3 Nov, unanimous), Powell renominated 22 Nov, FOMC minutes (24 Nov) open to faster taper; BoE surprise hold 0.10% (4 Nov, 7-2: Ramsden, Saunders for 0.25%); CNB +125bp to 2.75% (4 Nov); NBR +25bp to 1.75% (9 Nov); MNB +30bp to 2.10% (16 Nov) with the one-week deposit rate set above the base rate (2.90% at the 25 Nov tender). Omicron: UK travel ban 25 Nov, WHO variant of concern 26 Nov; 26 Nov rout (Stoxx 600 -3.7%, S&P -2.3%, Brent -10%+, UST10 1.64% -> 1.48%). Pricing: Fed lift-off pushed from June to September 2022, <2 hikes in 2022 (CIBC, 29 Nov); ECB: no 2022 hike priced (TE 29 Nov; 100% a week earlier); BoE: December odds cut, February fully priced.
- 29 Nov: partial rebound; DE flash CPI 5.2% (HICP 6.0%); Powell's prepared text (embargo 16:30 ET = 22:30 Warsaw): Omicron poses downside risks.
- 30 Nov: Moderna CEO doubts vaccines (Brent 12-week low $70.5); EA flash HICP 4.9% (core 2.6%); Powell drops "transitory", faster taper to be discussed in December - S&P -1.9%, UST10 1.43%; MNB widened the corridor.
- 1 Dec: ING: USD OIS just over two 2022 hikes; OIS: a hike not fully priced before November 2022; first US Omicron case reversed a rally (S&P -1.2%); ISM 61.1, ADP 534k.
- 2 Dec: OPEC+ kept +400k b/d; Bund 13-week low; BoE December 33%, February 90% (PSL); UST2 +7bp to 0.63%.
- 3-5 Dec: payrolls 210k (550k), unemployment 4.2%, ISM services 69.1; Daly, Barkin, Bostic, Bullard hawkish; Saunders prefers to wait; Lagarde: inflation may have peaked, 2022 hike very unlikely; UST10 1.35%.
- 6 Dec: milder-Omicron reports; taper end seen ~March, Barclays March lift-off; PBoC RRR -50bp.
- 7 Dec: RBA hold; Biden-Putin call (sanctions threat); risk rally (Nasdaq +3%); EZ Q3 GDP 2.2% q/q.
- 8 Dec: Pfizer booster neutralises Omicron; UK Plan B; HU CPI 7.4%; BoC, RBI hold; BCB +150bp; BoE December ~33%.
- 9 Dec: BoE December odds 0% after Plan B; MNB 1W 3.30%; NBU +50bp.
- 10-12 Dec: US CPI 6.8%/4.9%; CZ CPI 6.0%; DE 5.2% final; UK Oct GDP +0.1% m/m; BoE odds ~10%.
- 13 Dec: UK "tidal wave" warning; Goldman: 2.6 Fed hikes priced for 2022; RO CPI 7.8%.
- 14 Dec: MNB +30bp to 2.40%; US PPI 9.6% y/y; first UK Omicron death reported; IEA cut demand; Chile +125bp.

## Access (as of 8 Dec 2026)
- **Trading Economics** news IDs 324000-327750 (1 Nov - 16 Dec 2021) fetched (scripts/tefetch.sh, teparse.py; index dl/te/te.tsv: id, datePublished converted UTC->CET, effective time = running max, category, title, body). TE "Z" times are UTC (European open items at 08:15Z), so +1h. Daily coverage 97-190 items per weekday; very few weekend items.
- **Pound Sterling Live** (poundsterlinglive.com/eur/<id> redirects to the article) IDs 16180-16330 (15 Nov - 17 Dec 2021): JSON-LD datePublished/dateModified in UTC; main numeric source for BoE odds and some Fed pricing. Several pages carry a later dateModified (flagged where used: 16297, 16308).
- **ING THINK** Rates Spark 1 Dec ("Omicron inversion"; page date only, 08:00 assumed). No ING archive listing could be crawled; other notes found by search were outside the window.
- **Official**: Fed (3 Nov statement, 30 Nov testimony), ECB (28 Oct), BoE (4 Nov summary/minutes), CNB (page fetched, body not extractable; TE used), MNB (16 Nov, 30 Nov, 14 Dec press releases), WHO (26 Nov), Eurostat PDFs (17 Nov final, 30 Nov flash German version - CreationDate 29 Nov 15:52 UTC, i.e. prepared before the embargo), CZSO (10 Nov, 10 Dec), ONS series DKO8 (UK core), BBJ (MNB tenders, article times +01:00).
- **Data for closes** (read only for values dated C): US Treasury daily par yield CSV; Bundesbank BBSIS Svensson 2Y/10Y; BoE IADB IUDSNZC (5Y) and IUDMNZC (10Y) zero-coupon; MoF Japan jgbcme_all.csv; ECB eurofxref-hist.zip; EIA Brent spot (RBRTE). dl/data/closes.json.
- Blocked/unusable: reuters.com (401), cnbc (403), marketwatch (401), dailyfx/fxstreet/investing (403), web.archive.org (tunnel closed), strefainwestorow.pl (tunnel closed in this run), euronews (empty). No CME FedWatch quote found for the windows.

## Timing judgements
- Official release times used for scheduled data/decisions: Eurostat 11:00, Destatis 14:00 (flash) / 08:00 (final), US 14:30, CZSO 09:00, KSH 08:30, RBA 04:30, BoC 16:00, MNB 14:00, BoE 13:00, CNB 14:30, ECB 13:45, FOMC 20:00 (19:00 on 3 Nov, US still on EDT). Otherwise the TE effective time is used and marked "upper bound" (RBI, BCB, Chile, NBR, INS Romania).
- Powell's prepared testimony: Senate Banking PDF "for release at 4:30 p.m. EST November 29" (= 22:30 Warsaw) -> seed window R1130; Calculated Risk posted it 16:42 ET. TE first covered it 30 Nov 11:21.
- Powell's "retire transitory" (Q&A, hearing from 16:00 Warsaw): PSL 16:37 GMT = 17:37 Warsaw used; TE 18:46.
- MNB 30 Nov corridor decision: page date only; 14:00 assumed. ING 1 Dec: page date only; 08:00 assumed.
- Daly/Barkin/Bostic Thursday (2 Dec) remarks first seen in TE 3 Dec 08:36 -> R1206 window.
- Biden-Putin call (7 Dec): TE 7 Dec 10:41 (pre-call White House briefing) used; the call outcome is only in 8 Dec items.
- First UK Omicron death (announced 13 Dec): first in window sources TE 14 Dec 05:41 -> R1215.
- BoE odds: "~33%" first dated PSL 2 Dec 06:51 GMT and 8 Dec 06:51 GMT; "0%" PSL 9 Dec 07:09 GMT (page updated 15 Dec); "~10% (Thursday), 33% (Monday)" PSL 11 Dec 08:20 GMT (updated 15 Dec) and 13 Dec. The later "33% on Monday 6 Dec" statement is NOT used for R1207 (no 6 Dec source).
- MNB one-week deposit rate 2.90% on 25 Nov (baseline) is read from BBJ 2 Dec ("+20bp from the tender a week earlier" to 3.10%); the 25 Nov notice itself was not retrieved.

## Caveats / conflicts
- **ECB pricing**: TE 29 Nov-2 Dec "money markets no longer expect a deposit-rate increase in 2022" vs Pantheon (via PSL 6 Dec, Friday note) "market expectations for at least one rate hike next year". Both recorded.
- **Fed pricing**: only qualitative or strategist-quoted numbers (CIBC <2 hikes, ING just over two, OIS not fully priced before November 2022, Goldman 2.6 hikes). These measure different things (hikes in calendar 2022 vs first fully priced hike).
- **Yield tables are not PAP tables**: built from official end-of-day series keyed "DD.MM.YYYY close". DE = Bundesbank Svensson fit (e.g. 26 Nov -0.37% vs TE benchmark -0.32% intraday; 29 Nov -0.37% vs TE -0.31% morning), UK10 = BoE zero-coupon (UK2 null; UK5 given in `use`), JP = Tokyo close of C, US = Treasury CMT. FR10/IT10/ES10/CZ10/HU10 null - to be taken from the curves agents' pap_table if they find dated closes.
- **Romania October CPI**: first published 7.04% (TE 10 Nov), shown as 7.94% in the 13 Dec release; correction date not established. cpi row carries 7.94 with the note; the baseline carries 7.04.
- **UK core**: ONS series DKO8 (read Dec 2026; ONS does not revise CPI).
- **Brent**: facts quote TE futures levels; EIA spot used for closes (e.g. 26 Nov spot $72.37 vs TE "below $74" intraday).
- US 3 Dec equities: TE 22:02 gives S&P -0.9% intraday-to-close wording; no official close used.

## Gaps
- No CME FedWatch / SONIA / ESTR forward quotes with timestamps; no numeric ECB pricing after 2 Dec.
- CNB 4 Nov vote split, NBR next meeting date, NBP not covered (Poland file).
- CPI not in windows: UK November (15 Dec), EA final (17 Dec), US PCE October (24 Nov, not filed).
- FR/IT/ES/CZ/HU 10Y closes not built.

## Validation
scripts/validate.py against 2026-11 facts_global_1.json: top-level keys and order identical; row keys/order/types identical for facts, fed_pricing, cb_decisions, cpi, yield_tables; dict sections keyed by the 12 R dates; ASCII only; facts sorted; every fact/FP published inside its labelled window; every cited TE item exists and its effective time falls in the row's window; carried CB/CPI rows published before 29 Nov, in-window rows inside; no date after 15 Dec in texts. 0 errors, 0 warnings. Max fact text 431, fed_pricing 147, cpi note 145.
