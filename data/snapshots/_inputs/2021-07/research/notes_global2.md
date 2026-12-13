# Global PIT facts 15-29 Jul 2021: working notes (agent global2)
Windows (Warsaw publication time, CEST throughout): R0716 = 15 Jul; R0719 = 16-18 Jul; R0720 = 19 Jul; R0721 = 20 Jul; R0722 = 21 Jul; R0723 = 22 Jul; R0726 = 23-25 Jul; R0727 = 26 Jul; R0728 = 27 Jul; R0729 = 28 Jul; R0730 = 29 Jul. No US/UK/EU holiday in the windows (Japan: Marine Day 22 Jul and Sports Day 23 Jul, Tokyo closed).
Output: facts.json (71 facts incl. 10 morning-table facts, 4 fed_pricing rows, 20 cb_decisions, 13 cpi rows, 11 yield tables), built by build/make_json.py from the PAP texts in txt/ (dl/idx.tsv = id, time, path, title) and the official pages in dl/off/. Schema = September facts_global_2.json plus `yield_tables` as the last key (as in the November facts_global_1.json, requested by the coordinator):
- facts: published / window_report_date / topic / text / src. fed_pricing rows: published / text / src / window_report_date.
- fed_pricing_by_R, ecb_pricing, boe_pricing, digest (<= 450 chars, max 390), glob (<= 60, leading space, max 59): dicts keyed by the 11 R dates.
- cb_decisions {bank, date, decision, rate, vote, published, note, src}; cpi {country, period, value, core, published, note, src}.
- yield_tables: PAP/Bloomberg morning tables 15-30 Jul keyed "DD.MM.YYYY HH:MM", current column, stamp_EU/stamp_US null (the 2021 tables carry only a header date equal to the publication date, no row stamps), with a `use` note.
scripts/schema_check.py compares key order and value types with the September global2 and November global1 templates, checks every fact/FP window, CB/CPI rows published by 29 Jul 23:59 and ASCII: SCHEMA OK.
Topics: markets (closes, oil, Asia/other CBs: BoK, BoJ, PBoC, CBR), Fed, ECB, BoE, EZ data, US data, geopolitics (China regulation, Delta, US-China talks), sovereign (morning tables), CNB (board comments; no meeting), MNB (27 Jul hike).

## Big picture (as sourced, no hindsight)
- 15 Jul: Powell's Senate leg of the testimony: substantial further progress still a ways off; UST10 1.30%. China Q2 GDP 7.9%. Saunders hawkish, a May 2022 BoE hike priced. BoK held with a hike vote (Koh).
- 16-18 Jul: BoJ hold; EZ June HICP 1.9% / core 0.9% final; US retail +0.6% vs -0.3% exp.; UMich 80.8; UK cases at a six-month high; OPEC+ deal Sunday 18 Jul (+0.4m b/d per month from August, framework to end-2022, higher baselines from May 2022).
- 19 Jul: Delta rout (Stoxx 600 -2.4%, Dow -2.1%), UST10 -11bp to 1.19% (lowest since February), Brent -6.8% to $68.62.
- 20-21 Jul: rebound; PBoC LPR unchanged; UST10 1.17% intraday (20 Jul) then 1.29% (21 Jul); Brent back to $72.
- 22 Jul: ECB new forward guidance (official text read), Lagarde: calibration not unanimous; EUR/USD 3-month low 1.177.
- 23-25 Jul: flash PMIs (EZ mfg 62.6, services 60.4; DE 65.6/62.2; UK 60.4/57.8; US composite 59.7); CBR +100bp to 6.50%; Benda (CNB) open to >25bp; China tutoring ban (Reuters Fri, Xinhua Sat); US records.
- 26-27 Jul: China/HK rout (Tencent antitrust order, education stocks -30%+, HSI -4.1% on 26 Jul, HS Tech record low); Ifo 100.8; MNB +30bp to 1.20% (20bp expected); US durables +0.8%.
- 28 Jul: FOMC hold, 'progress' wording, standing repo facilities; Powell: some ground to cover, hikes 'clearly a ways away' (statement and transcript read); Nidetzky (CNB) backs a hike next week.
- 29 Jul: US Q2 GDP 6.5% vs 8.5%; German July HICP 3.1% (CPI 3.8%); EUR/USD 1.188 3-week high; Stoxx 600 record.

## Access (8 Dec 2026)
- **strefainwestorow listing**: 2021 pages are deep: p3110 = 16 Jul, p3080 = 30 Jul-2 Aug, p3140 = 29-30 Jun (30 items/page, ~2 pages per weekday). Pages p3074-3122 fetched (scripts/getlist.sh), 1,468 items indexed (dl/list/all.tsv, scripts/idx.py). 215 articles selected by slug (dzien-na-rynkach, fx/fi, ceny ropy, tables, week ahead, data releases; dl/sel.tsv) and fetched (scripts/getart.sh; slow, ~10-20 s per page). Article text: scripts/ext.py (body = `field--name-field-body`; time from the two <time> tags). Readers: scripts/brief.py, day.py, show.sh.
- **Yield tables**: the PAP "Rentowności obligacji wybranych państw" table existed in 2021 under the same slug (no "-tabela" suffix), 39 rows: PL/DE/FR/IT/ES/PT/IE/UK/US/JP/CZ 2-5-10Y, HU 3-5-10Y, TR 2-5-10Y; columns current/1D/5D/1M/3M/12M (scripts/tab.py -> dl/tabs.json, tabv.py -> dl/tabvals.json). Tables found: 14 (global1), 15, 16, 19, 20, 21, 22, 23, 26, 27, 29, 30 Jul. **No 28 Jul table** in the listing. Publication times 08:06-11:44, i.e. several AFTER the 09:00 Warsaw open (19 Jul 09:20, 20/21 Jul 09:18, 22 Jul 09:44, 23 Jul 11:44, 26 Jul 09:28, 27 Jul 09:20, 29 Jul 10:06, 30 Jul 09:22): for "levels for R" use with care; the current column looks like an early-morning/previous-close mix (no row stamps). Each table is a fact in the window of its publication date; the 30 Jul table is levels only.
- **Trading Economics**: NOT usable for July 2021: news IDs below ~199500 return 404 (first live ID found 199503 = 13 Aug 2021; 199900-200000 = 18-19 Aug). Probes 180000-199483 all 404. No TE facts in this file.
- **Odaily**: not relevant for 2021 (not used).
- **Official**: Fed statement monetary20210728a.htm and FOMCpresconf20210728.pdf (pdftotext), Fed 16 Jun statement; ECB press release ecb.mp210722 and press conference ecb.is210722 (read); MNB 27 Jul press release (read); CNB reprints of the Reuters Benda interview (23 Jul) and Bloomberg Nidetzky interview (28 Jul). cnb.cz decision URL guess 404, boj.or.jp PDF 404, cbr.ru JS-only: BoJ/PBoC from PAP, CBR from Interfax.
- **Other dated web sources**: asiae.co.kr (BoK, 15 Jul 13:05 KST), Parkiet/Bloomberg (15 Jul 15:30, BoE pricing), ING THINK (21 Jul, BoE pricing; fetched), Allianz (22 Jul, ECB pricing; fetched), FXStreet (18 Jul, ECB OIS; 403, read via search summary), DailyFX (20 Jul, Fed futures; 403/timeout, read via search summary), opec.org PR 209 (18 Jul; time from Shana 17:37 Tehran = 15:07 CEST), Euronews 24 Jul (tutoring ban).

## Timing judgements
- Each PAP item at its article time. Official: ECB 22 Jul 13:45 (presser 14:30), MNB 27 Jul 14:00, FOMC 28 Jul 20:00 (presser 20:30 -> R0729), CBR 23 Jul 12:30 (CB row; fact at Interfax 12:55).
- **Powell testimony**: House 14 Jul (global1 window); Senate 15 Jul (PAP 18:16 summary) -> R0716.
- **OPEC+ deal** (Sunday 18 Jul): opec.org release, time from Shana -> R0719 (PAP first mentions it 19 Jul 08:58).
- **China tutoring ban**: Reuters report Friday 23 Jul, Xinhua confirmation Saturday 24 Jul; Euronews page dated 24 Jul, time placeholder 23:00 -> R0726. Tencent antitrust order and market rout first in PAP 26 Jul 08:50 -> R0727. HSI -4.1% close of 26 Jul first quantified 27 Jul 08:50 -> R0728.
- **Benda** (Reuters "on Friday" 23 Jul) and **Nidetzky** (interview "Tuesday", Bloomberg 28 Jul): CNB reprint page dates only, placeholder 23:00 -> R0726 and R0729.
- **BoK**: release ~10:00 KST (03:00 CEST) 15 Jul; asiae 13:05 KST cited -> R0716. **BoJ** 16 Jul: release time approximated 05:00 CEST; PAP 08:46 -> R0719. **PBoC** LPR 20 Jul: PAP 08:52 -> R0721.
- Pricing items: FXStreet URL stamp 13:56 (taken as GMT -> 15:56 CEST, 18 Jul -> R0719); DailyFX 20 Jul and Allianz 22 Jul page dates only (12:00 placeholder for DailyFX).

## Caveats / conflicts / brief corrections
- **UK CPI**: the brief lists UK CPI on 21 Jul; the June print was released 14 Jul (pre-window, global1) and July's is due 18 Aug: no UK CPI in these windows. PAP (15 Jul 18:16) quoted 2.4% (= CPIH); the cpi row uses ONS CPI 2.5% (core 2.3%) from memory of the ONS bulletin (not downloaded) - flagged.
- **UST10 low**: the brief cites ~1.13%; my sources give 1.19% close on 19 Jul (lowest since February) and 1.17% midday 20 Jul (PAP). No dated source for an intraday 1.13% was found; not used.
- **EZ flash HICP July** is 30 Jul (out of scope); Germany July flash HICP 3.1% (PAP) in-window; national CPI 3.8% is from Destatis (not downloaded), flagged.
- **CPI rows not downloaded** (values from the official series, publication times = usual release slots): EA June flash, DE June final, FR, IT, US CPI/PCE, UK, JP, RO. Spain omitted (June final / July flash timing and values not verified).
- **CB rows pre-window** (SNB, Norges, Fed June, ECB June, BoE June, Riksbank, NBR, RBA, BoC, RBNZ, CBRT) carry official landing URLs/known release slots; only Fed June, MNB, CNB (vote 4-1-2 per CNB minutes via search), CBRT (PAP 14 Jul 14:42) checked against a source in this session. NBR: no meeting in the windows (next 5 Aug). CNB: no meeting (next 5 Aug), comments only.
- **Fed pricing**: no FedWatch-style daily series for July 2021 in the sources; the only quantified point is DailyFX 20 Jul (December 2022 liftoff at 68%), read via search summary; other rows are qualitative (PAP-quoted bank notes).
- **PAP stale lines**: some European-close articles repeat earlier intraday levels (e.g. 19 Jul 18:44 shows UST10 1.32% +2.3bp, contradicting the 1.19-1.21% elsewhere); not used.

## Gaps
- No TE/Odaily coverage; US claims, Philly Fed, consumer confidence (27 Jul), US new/pending home sales not captured; no BoE speaker texts read (Ramsden, Vlieghe, Broadbent).
- No EUR/USD ECB fixings collected as series (available in the PAP "Euro w EBC" items: 1.1809 15 Jul ... 1.1873 29 Jul).
- Gilt/Bund closes only from the morning tables and PAP European-close lines; no exchange settlements for Brent/WTI.
- 28 Jul morning table missing (R0728 levels).
