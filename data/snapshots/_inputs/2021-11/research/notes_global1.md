# Global PIT facts 28 Oct - 15 Nov 2021 (November 2021 part 1): working notes
Windows (Warsaw publication time; CEST until Sun 31 Oct 03:00, CET after; US clocks changed on 7 Nov, so US 08:30 ET releases = 14:30 Warsaw on 28-29 Oct, 13:30 on 1-5 Nov, 14:30 from 8 Nov; FOMC 3 Nov 14:00 ET = 19:00 Warsaw): R1029 (seed) = 28 Oct; R1102 = 29 Oct-1 Nov (Fri, weekend, Polish holiday Mon); R1103 = 2 Nov; R1104 = 3 Nov (FOMC); R1105 = 4 Nov (BoE, CNB, Norges, OPEC+); R1108 = 5-7 Nov (payrolls, House infrastructure vote); R1109 = 8 Nov; R1110 = 9 Nov; R1112 = 10-11 Nov (US CPI; 11 Nov Polish holiday and US Veterans Day - no US cash bond session); R1115 = 12-14 Nov; R1116 = 15 Nov.
Output: facts.json (86 facts incl. 12 PAP/Bloomberg yield-table facts, 11 fed_pricing rows, 18 cb_decisions, 16 cpi rows, 13 yield tables), built by scripts/make_json.py (all texts inline, tables parsed from dl/siw/tables.json by scripts/tab.py), checked by scripts/validate.py.
- facts: published / window_report_date / topic / text / src; fed_pricing rows: published / text / src / window_report_date. Topics as in the 2026 file (geopolitics, markets, sovereign, Fed, ECB, BoE, US data, EZ data, CNB, MNB, NBR, other CB); China/Japan data filed under markets.
- fed_pricing_by_R, ecb_pricing, boe_pricing, digest, glob: dicts keyed by the 11 R dates (2021-10-29 ... 2021-11-16). Digest <= 450 chars (max 393), starts with the window dates (gen_wk.py strip regex checked); glob <= 60 chars with a leading space.
- yield_tables: 13 PAP/Bloomberg morning tables (28 Oct - 16 Nov), keyed "DD.MM.YYYY HH:MM", values = the table's current column, stamp_EU/stamp_US null (the 2021 tables carry no stamp columns), with a `use` note.

## Big picture (as sourced, no hindsight)
Going in (seed R1029): Fed at 0-0.25% with a taper signalled for November; ECB 28 Oct held (DFR -0.50%), PEPP at a 'moderately lower pace', Lagarde: inflation lasts longer than expected but eases in 2022, market lift-off pricing (~20bp by end-2022) not supported by the analysis; BoJ held; US Q3 GDP 2.0%; German flash CPI 4.5%, Spain 5.5%; TTF -10% on Putin's storage-refill order; UST10 1.57%, Bund -0.14%, Brent $84.3, EUR/USD 1.1593 (ECB fix).
- 29 Oct-1 Nov: EZ flash HICP 4.1% (core 2.1%), Q3 GDP +2.2%; US PCE 4.4%/3.6%; two ECB hikes priced by end-2022, Bund 29-month high (> -0.1% intraday); FedWatch >65% for a June 2022 hike; Evergrande paid a coupon; TTF EUR64.9; ISM 60.8.
- 2 Nov: RBA scrapped its yield target but pushed back on 2022 hikes; gas rebounded (Mallnow flows zero); Dow > 36,000.
- 3 Nov: FOMC tapering $15bn a month (unanimous), 'transitory' kept; futures: first hike by July 2022, ~58bp in 2022 (CNBC); Lagarde: 2022 hike 'very unlikely'.
- 4 Nov: BoE held 7-2 against ~100% pricing; ~2/3 for December; CNB +125bp to 2.75% (5-2); Norges held, December flagged; OPEC+ kept +400k bpd; global bond rally.
- 5-7 Nov: payrolls +531k, 4.6% unemployment, yet UST10 1.45%; BTP biggest weekly drop since May 2020; House passed the infrastructure bill.
- 8 Nov: Clarida (liftoff conditions met by end-2022), Bullard (two hikes 2022); NY Fed 1y expectations 5.7%.
- 9 Nov: HU CPI 6.5%; Lane: tightening counterproductive; UST10 1.42% low on the Brainard report; NBR +25bp to 1.75%.
- 10-11 Nov: US CPI 6.2% / core 4.6%; UST2 0.51%, DXY ~95; CZ CPI 5.8% (core 6.6%), RO 7.94%; Evergrande paid overdue coupons; UK Q3 GDP 1.3%; EC forecast.
- 12-14 Nov: first Fed hike priced by July 2022, another by December (TE); UMich 66.8; Lukashenko gas-transit threat.
- 15 Nov: Lagarde: tightening now 'far more harm than good'; Bailey 'very uneasy', near-100% priced for a December BoE hike; Japan GDP -3.0% ann.

## Sources and access (8 Dec 2026)
- **Trading Economics news by ID**: IDs 323000-325250 fetched (dl/te, 2,090 pages with content; 2021 IDs ~323000 = 25 Oct, ~325250 = 17 Nov; IDs 320000-322999 mostly 404). Index dl/te.tsv (id, datePublished converted from UTC to Warsaw, running-max effective time, dateModified, URL path, title, body); per-window dossiers dl/dos_<R>.txt. Unlike 2026 no re-versioning was seen (datePublished = dateModified). Citations use the generic /united-states/interest-rate/news/<id> URL as in the 2026 file; every cited ID exists and its time falls in the row's window (checked).
- **strefainwestorow.pl (PAP Biznes)**: the 2021 yield table exists under the slug `rentownosci-obligacji-wybranych-panstw` (no `-tabela`), one per Polish working day plus 11 Nov (09:54); 1 Nov: 404. The site was flaky (many proxy resets; curl retries needed). Publication time from the page `datetime` attribute. Polish-language PAP news listing was not used (time).
- **Official pages fetched**: ECB 28 Oct press-conference transcript, FOMC 3 Nov statement, BoE November Monetary Policy Summary/minutes (dl/cb). CNB, CZSO, Eurostat, BLS, ONS, ECB/Fed September items cited by URL (CNB vote, CZ CPI and core via search results and CNB comment page).
- **Web searches** used only to locate/date: Reuters 1 Nov (FedWatch >65% June 2022; via lincolndailynews archive), CNBC 3 Nov 15:03 ET, Reuters 4 Nov BoE (investing.com copy, 12:03 UK time), Reuters 8 Nov Fed speakers (Yahoo copy, page date only), Axios 6 Nov (House vote), Bloomberg 10 Nov (Evergrande, page date only), Euronews/Reuters 15 Nov 13:00 (Lagarde) and 15:50 (Bailey), Bloomberg 29 Oct (ECB 20bp hike to October 2022 - headline only), IHS Markit/S&P Global blog 28 Oct and ING 29 Oct (BoE November pricing).
- ECB euro reference rates (eurofxref-hist, read only for values dated C): EUR/USD 1.1593 (28 Oct), 1.1645 (29 Oct), 1.1603 (2 Nov), 1.1578 (3 Nov), 1.1569 (4 Nov), 1.1519 (5 Nov), 1.1579 (8 Nov), 1.1577 (9 Nov), 1.1558 (10 Nov), 1.1460 (11 Nov), 1.1448 (12 Nov), 1.1444 (15 Nov).
- UST closes from SP/raw/core_*.json (Treasury par curve, dated C): UST10/UST2 1.57/0.50 (28 Oct), 1.55/0.48 (29 Oct), 1.56/0.46 (2 Nov), 1.60/0.47 (3 Nov), 1.53/0.41 (4 Nov), 1.45/0.39 (5 Nov), 1.51/0.45 (8 Nov), 1.46/0.41 (9 Nov), 1.56/0.51 (10 Nov), none 11 Nov, 1.58/0.53 (12 Nov), 1.63/0.53 (15 Nov). The core files' Bund curve is the Bundesbank estimate (e.g. 10Y -0.21 on 28 Oct vs market -0.14); Bund levels in texts use the PAP/Bloomberg tables (market closes).

## Key series (C closes from the PAP/Bloomberg tables published the next Polish morning)
- Bund 10Y: -0.18 (27 Oct), -0.14 (28 Oct), -0.11 (29 Oct), -0.10 (1 Nov), -0.17 (2 Nov), -0.17 (3 Nov), -0.22 (4 Nov), -0.28 (5 Nov), -0.24 (8 Nov), -0.30 (9 Nov), -0.25 (10 Nov), -0.23 (11 Nov), -0.26 (12 Nov), -0.23 (15 Nov).
- BTP 10Y: 1.05 (28 Oct), 1.17 (29 Oct), 1.21 (1 Nov), 1.07, 1.05, 0.93 (4 Nov), 0.88 (5 Nov), 0.89, 0.84 (9 Nov), 0.96 (11 Nov), 0.95 (12 Nov), 1.00 (15 Nov). BTP-Bund 119bp (28 Oct) -> 131bp (1 Nov) -> 113-116bp (5-9 Nov) -> 121bp (12 Nov).
- Gilt 10Y: 1.01, 1.03, 1.06, 1.04, 1.08 (3 Nov), 0.94 (4 Nov), 0.85, 0.86, 0.82 (9 Nov), 0.92 (11 Nov), 0.91, 0.96 (15 Nov); gilt 2Y 0.70 (3 Nov) -> 0.50 (4 Nov).
- Oil/gas (TE): Brent $84.32 settle (28 Oct), ~$84.4 (29 Oct), $84.71 (1 Nov), ~$84 (2 Nov), <$82 (3 Nov), <$81 (4 Nov), ~$82-83 (5 Nov), >$83 (8 Nov), >$84 (9 Nov), <$83 (10 Nov), ~$81-82 (12-15 Nov). TTF EUR77.7 (28 Oct), 64.9 (29 Oct), >70 (2 Nov), >80 (8 Nov), 68 (10 Nov), >78 (12 Nov), 79 (15 Nov).

## Timing judgements
- Pre-announced decisions and data are placed at the official release time (ECB 13:45, Fed 19:00, BoE 13:00, Norges 10:00, CNB 14:30, RBA 04:30, US data 14:30/13:30, Eurostat/Istat 11:00, INSEE 08:45, INE 09:00, Destatis 14:00 flash / 08:00 final, KSH 08:30, CZSO 09:00, INS 08:00, NBS China 02:30, UK GDP 08:00, EC forecast 11:00); otherwise TE time = upper bound (BoJ, NBR 9 Nov, NBS Serbia, Banxico).
- CNB decided on Thu 4 Nov (not 3 Nov) and NBR on Tue 9 Nov (not 8 Nov) - the brief's dates corrected.
- Page-date-only items are stamped 23:59 of the page date (Reuters 8 Nov Fed speakers; Bloomberg 10 Nov Evergrande; NBR 5 Oct carried). The House infrastructure vote is stamped 6 Nov 05:30 (vote ~23:30 ET Fri; approximate, safely inside the 5-7 Nov window).
- China October trade data (released Sunday 7 Nov) is placed at its first dated mention in my sources (TE 8 Nov 03:37, R1109), and Lane's Monday 8 Nov remark at TE 9 Nov 10:31 (R1110); Lukashenko's 11 Nov gas threat at TE 12 Nov 10:27 (R1115); Kashkari (Sun 14 Nov) at TE 15 Nov 04:26 (R1116); Iran's 29-Nov talks date at TE 4 Nov 04:15 (R1105).
- Morning tables: each table is "levels only" for its own R and a fact in the window it falls in; the 2 Nov table (06:52) holds 1 Nov closes, so the C=29 Oct levels for R1102 are its 1D column (noted). The 11 Nov holiday table (09:54) is live EU morning levels; fact in R1112 only. The 16 Nov table = levels for R1116, not a fact.

## Caveats / conflicts
- **Romania October CPI**: TE 08:18 prints 7.04%; INS says 7.9% and ASF 7.94% (m/m 1.78% from 6.29% only fits ~7.9%). Recorded 7.94 with the note.
- **BoE pricing before 4 Nov**: IHS Markit/S&P Global (28 Oct) OIS >50% for 15bp in November; ING (29 Oct) 'fully priced'; Reuters (4 Nov) speaks of ~100%. Recorded as sourced per window.
- **Fed probabilities**: no dated numeric FedWatch quote found for 28 Oct, 4-9 Nov or 15 Nov; the dicts say so and use TE qualitative statements.
- **HU rows in PAP tables** look stale 8-11 Nov (HU3 2.60, HU5 3.25 repeated), HU3 jumps to 3.23 on 12 Nov; HU10 3.87 repeated 9-11 Nov.
- **ECB 28 Oct**: 'markets price 20bp of hikes by end-2022' is a journalist's statement in the ECB transcript, not an ECB view; Bloomberg 29 Oct moved the 20bp hike to October 2022 (headline only).
- **CNB vote**: 5-2 with two members for no change (CNB statement as quoted in search results; the statement page was not fetched directly).
- **Bund**: TE intraday levels (e.g. -0.28% on 15 Nov morning) differ from table closes (-0.23% on 15 Nov); dicts state which.

## Gaps
- Not filed: Malaysia (3 Nov hold), Colombia (+50bp, 29 Oct), Peru (+50bp, 11 Nov), Brazil (27 Oct carried), RBA SoMP (5 Nov), NBP (Poland file), MNB weekly one-week deposit-rate moves (not checked), BoE speakers other than Bailey (Saunders, Ramsden, Broadbent), Fed speakers other than those listed (Powell's 3 Nov press conference quoted only via TE), US debt ceiling (no in-window development found in the sources; Biden signed the infrastructure law and the Biden-Xi summit happened after I of R1116).
- CPI not in windows or not captured: UK October (17 Nov), euro-area and Italy October finals (17/16 Nov), France October final (15 Nov, not verified), Germany/Czech/Hungary/Romania September prints (only quoted as 'previous' inside notes), US October PCE.
- Spain/Italy/France core for some prints, CNB/MNB September votes, Norges and ECB votes not retrieved.
- No Polish-language PAP market commentary used (only PAP tables).

## Validation
scripts/validate.py against 2026-11/research/facts_global_1.json: top-level keys and order identical; row key order and value types identical for facts, fed_pricing, cb_decisions (vote str|null), cpi (value float, core float|null); yield-table key set/order identical (13 floats + stamps null + use); dict sections keyed by the 11 R dates; ASCII only; facts and fed_pricing sorted and inside their windows; cb/cpi rows published before 16 Nov; every cited TE ID exists with its time inside the row's window; leak-term scan (Omicron, retire, accelerate, renomination) clean. 0 errors. Max lengths: fact 493 (template 530), fed_pricing 244 (245), ecb_pricing 169 (169), boe_pricing 147 (143, slightly longer), digest 393.
