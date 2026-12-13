# Global PIT facts 30 Dec 2021 - 13 Jan 2022 (January part 1, R 3-14 Jan): working notes (agent global1)
Windows (Warsaw publication time, CET throughout; New York = Warsaw - 6h, so US 08:30 ET = 14:30, FOMC minutes 14:00 ET = 20:00): R0103 = 30 Dec-2 Jan; R0104 = 3 Jan (UK and Japan shut); R0105 = 4 Jan; R0107 = 5-6 Jan (6 Jan Polish holiday); R0110 = 7-9 Jan; R0111 = 10 Jan (Japan shut); R0112 = 11 Jan; R0113 = 12 Jan; R0114 = 13 Jan.
Outputs: facts.json (83 facts incl. 10 morning-table facts, 15 fed_pricing rows, 11 cb_decisions, 14 cpi rows, 9 per-R pricing/digest/glob entries, 9 yield tables) built by scripts/build.py; baseline.json (30 items as of 29 Dec 23:59) by scripts/baseline.py; checked by scripts/validate.py.
- Schema: identical to 2021-12 facts_global_1.json (top-level keys/order, row keys/order, value types; vote str|null, core float|null). Topics as in December (markets, sovereign, geopolitics, US data, Fed, EZ data, BoE, ECB, MNB, other CB, CEE). digest <= 450 (max 381), starts with the window dates ("30 Dec-2 Jan: ", "5-6 Jan: "); glob <= 60 with leading space (max 58).
- Baseline schema = baseline_global.json (as_of, for_report, items[topic,item,value,date,published,src,basis]). Deviation: the two "core closes" dicts carry UK2/UK10 (PAP table) and EURPLN instead of December's UK5/UK10 (BoE zero-coupon) and BRENT_EIA (EIA history blocked, see Access).
- Morning PAP/Bloomberg tables follow the December (global2) convention: each table is a fact in the window of its publication date (30 Dec ... 13 Jan tables). The 14 Jan table is used only for the 13 Jan levels.
- Yield tables = closes dated C only, keyed "DD.MM.YYYY close" (December global1 style, stamps = C): EU/UK/CZ/HU from the current column of the PAP table published the next morning (= C close); US = Treasury CMT; JP = MoF Japan. Exceptions: C 5 Jan uses the "1D" column of the 7 Jan table (no table on the 6 Jan Polish holiday; Bund -0.08 matches PAP 5 Jan 18:19); C 3 Jan UK2/UK10 null (UK holiday, table stale); JP null on 3 and 10 Jan (Tokyo shut).

## Big picture (as sourced, no hindsight)
Going in (29 Dec): Fed 0-0.25%, taper ends March, dots three 2022 hikes, March liftoff speculated; ECB DFR -0.50%, PEPP ends March, 2022 hike "very unlikely"; BoE 0.25% (16 Dec), up to four 2022 hikes seen; CNB 3.75%; MNB base 2.40%, one-week deposit 3.80%; NBR 1.75%. US CPI 6.8%, EZ HICP 4.9%, UK 5.1%. TTF ~EUR100 after a EUR180 record (21 Dec); Brent ~$79. Russia demands security guarantees; NATO-Russia Council proposed for 12 Jan.
- 30 Dec-2 Jan: thin trade; Holzmann: start exiting negative rates in 2022, Knot: hike possible early 2023; MNB deposit 4.00%; Biden-Putin call (30 Dec) before January talks; S&P +26.9% in 2021; Goldman: first Fed hike in March.
- 3 Jan: UST10 +11bp to 1.61%, Bund -0.13%; records on Wall St; EZ PMI 58.0; Turkey CPI 36.1%; Biden-Zelensky call (2 Jan, first dated in PAP 3 Jan).
- 4 Jan: ISM 58.7, JOLTS 10.6m; OPEC+ decision; RBC: three hikes priced, March not fully.
- 5-6 Jan: hawkish FOMC minutes (sooner/faster, early runoff); Nasdaq -3.3%; 75% for March; UST10 1.73% (10-month high); German CPI 5.3%; Kazakhstan unrest, CSTO troops; MNB deposit held at 4.00%.
- 7-9 Jan: EZ flash HICP 5.0% (record), core 2.6%; payrolls 199k, unemployment 3.9%, wages 4.7%; March plus up to three more priced; US offers missile/exercise talks; Ryabkov pessimistic.
- 10 Jan: Geneva talks (no breakthrough); >70% March, Goldman four hikes; NBR +25bp to 2.00%; OIS: first ECB hike October 2022; gas +5%.
- 11 Jan: Powell hearing (prevent entrenched inflation, QT possibly in 2022); March nearly fully priced, 84-86bp by end-2022; BoE 104bp (CS).
- 12 Jan: US CPI 7.0%/5.5%; ~90% for four hikes (JPM AM); NATO-Russia Council "real risk" of conflict; Czech CPI 6.6%; China CPI 1.5%; dollar weaker.
- 13 Jan: Brainard, Bullard (four hikes), Mester/Bostic (March); PPI 9.7%; Nasdaq -2.5%; Kremlin: talks unsuccessful; MNB deposit 4.00%.

## Access (as of 10 Dec 2026)
- **Trading Economics: blocked** (HTTP 403 from tradingeconomics.com for plain requests; not worked around). December's main source is therefore replaced by PAP and PSL; TE links appear only in carried pre-window rows.
- **strefainwestorow.pl (PAP Biznes)**: listing pages 2796-2840 (dl/list, all.tsv: 698 slugs 29 Dec-14 Jan); 209 of 214 selected articles downloaded (dl/art, parsed.json; article time = exact stamp on the page). All morning yield tables 29 Dec-14 Jan except none on 6 Jan (holiday); the 4 Jan table came from a probe file.
- **Pound Sterling Live** IDs 16330-16420 (29 Dec-14 Jan; JSON-LD datePublished/dateModified in UTC, +1h used). Pages with a later dateModified are flagged where used: 16402, 16409 (modified 13 Jan), 16381, 16418 not used for facts.
- **Official**: Fed (2022 FOMC schedule release 4 Jun 2021; minutes release 5 Jan; minutes text), Eurostat flash PDF (CreationDate 6 Jan 13:18 UTC), Destatis press release 005/2022, CZSO (csu.gov.cz, publication date 12 Jan), NATO transcript 12 Jan, BoE 2022 dates (23 Sep 2021), ECB 24 Sep 2021 decisions page, CNB 2022 calendar (10 Dec 2021), MNB 2022 schedule page (undated). bnr.ro page is JS-rendered (decision details from search snippets of the NBR release; flagged). hvg.hu (MNB 6 Jan) and axios.com (Geneva) located by search, page date only.
- **Data for closes**: US Treasury daily par yield CSV 2021/2022; MoF Japan jgbcme_all.csv; ECB eurofxref-hist.zip (dl/data/closes.json). EIA Brent history: xls not readable (no xlrd) and the HTML leaf page/API refused (403) - no Brent spot closes.

## Timing judgements
- Scheduled releases at official times: Eurostat 11:00, Destatis 14:00, US 14:30, CZSO 09:00 (page gives date only), FOMC minutes 20:00, China NBS 02:30, TurkStat 10:00. Otherwise the PAP/PSL time is used and noted as upper bound (MNB 30 Dec and 13 Jan tenders: PAP digest times; NBR: PAP 16:29).
- Combined PAP facts are stamped with the article that carries all stated items (Powell fact moved to PAP 18:13; PPI/claims in the 13 Jan 14:55 article).
- Biden-Zelensky call (Sun 2 Jan): first dated mention in my sources PAP 3 Jan 18:38 -> R0104 (may have been public on 2 Jan; conservative).
- Kazakhstan unrest (from 2 Jan; government resignation 5 Jan): first in my sources PAP 6 Jan 20:09 -> R0107 window (earlier PAP items not downloaded).
- OPEC+ 4 Jan: the 4 Jan window only has "after the OPEC+ decision" (PAP 18:08); the +400k b/d figure is first dated PAP 5 Jan 08:08 -> R0107.
- Kashkari essay (4 Jan) first dated PAP 5 Jan 08:35 -> R0107. Hawkish George/Mester/Bostic (11 Jan) first dated PSL 12 Jan 08:31 -> R0113. Bullard WSJ, Brainard testimony text (12 Jan US time) first dated PAP 13 Jan 08:38 -> R0114.
- Geneva talks (10 Jan): axios page dated 10 Jan; stamped 19:00 (evening press briefings; approximate). NATO-Russia Council press conference stamped 16:00 (page date only; meeting from ~10:00, delayed).
- MNB 6 Jan hold: hvg.hu page dated 6 Jan, 12:00 assumed.
- 3 Jan PAP week-ahead (06:33) is partly stale text (says the Biden-Putin call is "on Thursday"); used only for the payroll consensus and the Geneva date.

## Caveats / conflicts
- **Fed pricing**: strategist-quoted measures differ (hikes in calendar 2022: 75bp Scotia 10 Jan, 84bp Barclays, 86bp CS 11 Jan, 3.5 hikes ING 12 Jan; probabilities: 75% March PSL 6-7 Jan, >70% PAP 10-13 Jan (repeated text), ~90% for four JPM AM 12 Jan). No CME FedWatch snapshot dated in the windows.
- **ECB pricing**: only Scotiabank's OIS reading (first hike October 2022, ~50bp by end-2023; PSL 10 Jan); otherwise qualitative.
- **BoE pricing**: PSL 16409 (~75% February) was modified on 13 Jan; used for R0113 with this flag.
- **TTF**: PAP 3 Jan 09:55 (Feb contract -6.2% to EUR66, ninth fall) vs PAP 5 Jan 11:35 ("+10% on both Monday and Tuesday"): inconsistent; both quoted only as stated, digest avoids a cumulative number.
- **PAP typos**: WS-close articles of 3/4 Jan print the Dow as 35,585.06/35,799.65; the PAP Americas close tables (36,585.06; 36,799.65) are used. Slug of 13 Jan ECB fixing repeats 10 Jan figures - not used.
- **ECB 2022 dates after 3 Feb**, **MNB schedule**, **NBR 10 Jan date**: publication dates not established (flagged in baseline).
- US-Russia Geneva date (10 Jan): no dated source by 29 Dec retrieved; first in my sources the 3 Jan week-ahead text.

## Gaps
- No TE coverage (blocked): fewer intraday data points; no TTF closes; no Brent spot closes; UK gilts only from PAP tables (no BoE IADB).
- Not covered: MNB minutes content (5 Jan 14:00), Lagarde/de Guindos remarks of 13-14 Jan (none found in window sources), Waller/Harker/Evans January remarks, OSCE 13 Jan statements (only the Kremlin reaction via PAP), US Senate testimony texts (Powell, Brainard) themselves.
- HU and RO December CPI were published 14 Jan (part 2); UK December CPI 19 Jan.
- 5 of 214 selected PAP articles failed to download (Asian-session/copper items).

## Validation
scripts/validate.py against 2021-12 facts_global_1.json and baseline_global.json: top-level keys and order identical; row keys/order/types identical for facts, fed_pricing, cb_decisions, cpi, yield_tables; dict sections keyed by the 9 R dates; ASCII only; facts sorted; every fact/FP published inside its labelled window; in-window CB/CPI rows published by 13 Jan; baseline items published by 29 Dec 23:59 (or dated closes). 0 errors; 5 warnings = forward-scheduled dates (FOMC 25-26 Jan, MNB 25 Jan, UK CPI 19 Jan, EZ final HICP 20 Jan), intended.
