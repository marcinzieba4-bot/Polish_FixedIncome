# Global PIT facts 15-29 Dec 2021: working notes (agent global2)
Windows (Warsaw publication time, CET throughout; New York = Warsaw - 6h): R1216 = 15 Dec; R1217 = 16 Dec; R1220 = 17-19 Dec; R1221 = 20 Dec; R1222 = 21 Dec; R1223 = 22 Dec; R1227 = 23-26 Dec (24 Dec: no Polish session, US/NYMEX shut, euro-area cash markets shut, UK half-day); R1228 = 27 Dec (UK bank holiday); R1229 = 28 Dec (UK bank holiday); R1230 = 29 Dec.
Output: facts.json (133 facts incl. 12 morning-table facts, 5 fed_pricing rows, 18 cb_decisions, 13 cpi rows, 12 yield tables), built by build/make_json.py from build/data_te.py (TE + official items), build/data_pap.py (PAP Biznes via strefainwestorow.pl), build/extra.py (pricing dicts, CB decisions, CPI) and build/digest.py (digest, glob). Schema = 2026-11 facts_global_1.json (which has `yield_tables`; facts_global_2.json has the same keys minus `yield_tables`): top-level keys/order and row keys/types identical; scripts/schema_check.py: SCHEMA OK. digest <= 450 chars (max 390), glob <= 60 chars with leading space (max 57).
- facts: published / window_report_date / topic / text / src. Topics: markets 52, sovereign 25, Fed 12, other CB 10, US data 7, BoE 6, EZ data 6, ECB 5, geopolitics 4, UK data 3, MNB 2, CNB 1. Per window: R1216 16, R1217 19, R1220 15, R1221 14, R1222 11, R1223 13, R1227 15, R1228 12, R1229 7, R1230 11.
- yield_tables: PAP/Bloomberg "Rentownosci obligacji wybranych panstw" tables 15-30 Dec (the 2021 table exists under the same slug, without the 2026 "-tabela" suffix). Values = current column; 2021 tables carry ONE date header (the publication date), no per-row stamps -> stamp_EU/stamp_US null; `use` says which closes they hold. The 2021 table also has PL/HU(3/5/10Y)/CZ/TR/IE/PT/2Y-5Y rows: not in the template schema, kept in dl/tabs.json; PL10 and TR10 are quoted in the table facts.
- cb_decisions: pre-window ECB 28 Oct (official), CNB 3 Nov (size per TE 22 Dec recap, CNB release not retrieved), Fed 3 Nov (official), BoE 4 Nov (official, 7-2 Saunders/Ramsden), MNB 14 Dec (TE; global1's window). In-window: Fed 15 Dec, SNB/Norges/CBRT/MNB-depo/BoE/ECB/Banxico 16 Dec, BoJ/CBR 17 Dec, PBoC 20 Dec, CNB 22 Dec, MNB-depo 23 Dec. MNB weekly one-week deposit-rate moves are rows of their own (decision = "one-week deposit rate +Xbp").
- cpi: pre-window US Oct PCE (as quoted by TE 15 Dec), HU/DE final/CZ/US/RO November; in-window UK, FR, ES, IT (15 Dec), EZ final (17 Dec), US PCE (23 Dec), JP (24 Dec).

## Big picture (as sourced, no hindsight)
Going in: Fed funds 0-0.25% with taper at $15bn/month since November; US November CPI 6.8%/core 4.9% (10 Dec); markets priced the end of QE around March and 1-2 (TE) or ~3 (Reuters) hikes in 2022; ECB DFR -0.50%, PEPP to end March 2022; BoE 0.10% after a 7-2 hold on 4 Nov; MNB base 2.40% (14 Dec), deposit 3.30%; CNB 2.75%; TTF record EUR128 (14 Dec); Omicron spreading since 26 Nov.
- 15 Dec: UK CPI 5.1% (4.7% exp.); FR/ES/IT final CPI; US retail sales +0.3%; FOMC doubles taper (end March), dots three 2022 hikes (0.9%), unanimous; futures: May fully priced, ~50% March; Wall St +1.6%.
- 16 Dec: BoE surprise +15bp to 0.25% (8-1); ECB PEPP end March, APP 40/30/20bn, Lagarde "very unlikely" 2022 hike; SNB hold, Norges +25bp, CBRT -100bp to 14%, MNB deposit 3.60%, Banxico +50bp; flash PMIs weak in Europe.
- 17-19 Dec: BoJ hold/taper of corporate debt; CBR +100bp; EZ HICP 4.9% final; Ifo 94.7; Waller: hike shortly after March; TTF record EUR142.76 (16 Dec) then lower; Dutch lockdown (18 Dec); Manchin no to Build Back Better (19 Dec).
- 20 Dec: risk-off (Omicron, Manchin), Goldman cuts US GDP; TTF record ~EUR147; PBoC LPR cut; lira record low 18.4; CZ10 9.5-year high.
- 21 Dec: lira rebound on Erdogan deposit scheme; TTF record >EUR152; equities rebound; UST10 1.48%.
- 22 Dec: CNB +100bp to 3.75% (75bp exp.); US GDP 2.3%, Conference Board 115.8; TTF ~EUR176 after a EUR180.27 record (21 Dec close, first reported 22 Dec).
- 23-26 Dec: milder-Omicron studies; core PCE 4.7%; S&P 500 record; MNB deposit 3.80%; TTF EUR110 on US LNG; Japan CPI 0.6%.
- 27-29 Dec: TTF EUR91-100; Brent $78-79; yields up into year-end (UST10 1.5375%, Bund -0.175%, gilt ~1%, CZ10 2.97%); TE 29 Dec: BoE seen hiking up to four times in 2022, Fed from March.

## Access (as of 8 Dec 2026)
- **Trading Economics** news IDs 326300-328959 (29 Nov-31 Dec 2021), 2,200+ items (scripts/te_fetch.py -> dl/te/*.jsonl; idx.tsv with Warsaw time = JSON-LD datePublished UTC +1h). In-window range 327584 (15 Dec) to ~328770 (29 Dec). Pre-window items used only for CB/CPI rows.
- **strefainwestorow.pl (PAP Biznes)**: listing pages 2805-2846 (8 Dec 2021-5 Jan 2022; dl/list/all.txt, 988 slugs); 104 of 187 selected articles downloaded (site very slow, ~10 s per page with other agents fetching in parallel): all 12 yield tables (15-30 Dec), Wall St/Europe closes 15-17, 20-22, 27-28 Dec, ECB fixings 15-17, 22-23, 27, 29 Dec, oil items, week-ahead 20 and 27 Dec, Covid weekly review 27 Dec. Missing (not fetched in time): PAP Wall St close articles of 23 Dec (the 27 Dec 14:57 recap is used instead) and 29 Dec (TE used), Europe close tables 17, 21, 23, 27-29 Dec, ECB fixing 20, 21, 28 Dec, several intraday items. Times = article time on the page (exact).
- **Official**: FOMC statement and SEP 15 Dec (federalreserve.gov), Waller speech 17 Dec (Fed speech feed: 1:00 pm ET = 19:00), Fed statement 3 Nov; ECB press releases 16 Dec and 28 Oct; BoE MPS/minutes December and November 2021 (votes). ECB staff projections page URL not found (projections not used). manchin.senate.gov unreachable (proxy 502).
- **Other dated web sources** (located by search, page date as basis): NPR 19 Dec (Manchin; Fox News Sunday aired 10:00 ET = 16:00 Warsaw); Dutch government news 18 Dec (lockdown, press conference evening; 19:00 stamp approximate); BBJ 16 Dec 12:55 (MNB deposit 3.60%); GlobalSource/ING brief 23 Dec (MNB deposit 3.80%; time not established, stamped 10:00 on the tender day); Investing.com/Reuters 15 Dec 3:44 pm (ET assumed = 21:44 Warsaw; fed funds futures).

## Timing judgements
- Morning tables: each table is a fact in the window of its publication date (2026 convention) and the levels-only source for its own R; the 15 Dec table (R1215 levels, global1) is the R1216-window fact; the 24 Dec table (no Polish session) is an R1227-window fact; the 30 Dec table = levels only for R1230 (not a fact). 27 Dec table EU/CZ/PL/HU rows = 24 Dec table (no 24 Dec closes); UK rows in the 28 and 29 Dec tables = 24 Dec close (UK holidays 27-28 Dec).
- FOMC 15 Dec 2:00 pm ET = 20:00 -> R1216. BoE 16 Dec noon UK = 13:00; ECB 13:45 -> R1217. Waller 17 Dec 19:00 -> R1220. Dutch lockdown 18 Dec and Manchin 19 Dec -> R1220 (both first published in the 17-19 Dec window; TE/PAP report them only from 20 Dec).
- Erdogan's lira-deposit scheme was announced on Monday evening 20 Dec (US/Turkish time); my first dated source is TE 21 Dec 08:06 -> R1222 (it may have been public before 23:59 on 20 Dec; flag).
- TTF record EUR180.27 (21 Dec close) first appears in TE 22 Dec 11:02 -> R1223; the R1222 window only has ">EUR152" (TE 21 Dec 11:05).
- CNB 22 Dec: TE 15:23 used as the stamp (CNB announces ~14:30; upper bound).
- Combined TE facts are stamped and sourced with the latest item they use (e.g. flash PMIs at the UK item 10:44; IP/PMIs at 15:54; Ifo at 10:11).
- Russia troop pull-back reports (25 Dec weekend) first seen in TE 27 Dec 09:54 -> R1228.

## Caveats / conflicts
- **Fed pricing**: the only quantified in-window figure is Reuters 15 Dec (May fully priced, ~50% March, 3 hikes in 2022); TE gives "75bp priced in 2022" (15 Dec) and qualitative March speculation after Waller (20 Dec), "as early as March" (29 Dec). No CME FedWatch snapshots dated in the windows were found; DailyFX 30 Dec (63% March) is post-window and not used.
- **ECB/BoE pricing**: no quantified market pricing found in window sources; ecb_pricing/boe_pricing carry the qualitative signals (Lagarde, Holzmann, Kazimir; TE 29 Dec "up to four BoE hikes in 2022").
- **TE re-versioning**: some TE bodies were re-edited later (e.g. 328608 and 328623, dated 28 Dec but saying "first week of January") - not used. 328689 (29 Dec 09:33, gilt 1%, "up to four hikes") reads like a same-day text but carries the same risk; flagged.
- **US equity closes**: PAP 15 Dec 22:17 first version repeated Tuesday's closes; the corrected 22:44 version is cited. TE 22:01 (intraday) vs PAP close (S&P +1.63%).
- **Italy core CPI**: TE gives 1.3% (ex energy and unprocessed food) - kept as TE states it.
- **EZ/UK core CPI** not in cited items: null.
- **BoE preview (TE 16 Dec 11:42)** saw a hold as base case - in R1217 window only; not used in R1216.

## Gaps
- PAP Europe-close tables for 17, 21, 23, 27-29 Dec and ECB fixings 20, 21, 28 Dec not downloaded; Wall St close 23 Dec only via the 27 Dec recap.
- No ECB staff projection numbers (page not located), no Lagarde press-conference transcript beyond PAP quotes.
- MNB: weekly deposit-rate moves from BBJ/GlobalSource (MNB pages not read); CNB vote split not retrieved; NBR (no meeting in window) and Romanian politics not covered.
- Geopolitics (Russia-Ukraine security demands 17 Dec, Putin press conference 23 Dec, US-Russia talks scheduling) only where reflected in TE gas items; no dedicated facts.
- No exchange settlements for Brent/TTF; TTF levels are TE intraday quotes.
