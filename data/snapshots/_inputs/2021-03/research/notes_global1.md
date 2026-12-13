# Global PIT facts 25 Feb - 14 Mar 2021 (March part 1 + seed): working notes (agent global1)

Windows (Warsaw publication time; CET throughout, US clocks changed 14 Mar so all US 08:30 releases = 14:30 Warsaw): R0226 = 25 Feb (seed); R0301 = 26-28 Feb; R0302 = 1 Mar; R0303 = 2 Mar; R0304 = 3 Mar; R0305 = 4 Mar; R0308 = 5-7 Mar; R0309 = 8 Mar; R0310 = 9 Mar; R0311 = 10 Mar; R0312 = 11 Mar; R0315 = 12-14 Mar.

Output: facts.json = 84 facts (incl. 12 morning-table facts), 9 fed_pricing rows, 12 cb_decisions, 16 cpi rows, 13 yield tables, plus the extra key `baseline` (state of knowledge at 25 Feb 2021 23:59). Built by scripts/make_json.py from scripts/data.py (F facts, FP Fed-pricing rows; each cites one PAP item, one TE item or an official/other URL) and scripts/extra.py (pricing dicts, CB decisions, CPI, digests, one-liners, baseline); checked by scripts/validate.py.

## Schema check
validate.py compares with 2026-11/research/facts_global_1.json: top-level keys and order (baseline excluded), item keys/order and value types for facts, fed_pricing, cb_decisions, cpi; dict keys = the 12 report dates for fed_pricing_by_R, ecb_pricing, boe_pricing, digest, glob; yield-table subkeys/types; each fact's window from its published time; every PAP/TE source's first-publication time in the same window as the fact; no CB/CPI row after 14 Mar 23:59. Result: **0 errors**. A date-mention scan flags only the scheduled FOMC (17 Mar).
- Differences vs template: extra top-level key `baseline` (requested). Digest max 360 chars, glob max 66 chars (template ~56; brief asked 10-15 words). Topics as in 2026 (sovereign = tables, US/UK fiscal; geopolitics = also vaccines/COVID; other CB = RBA/BoC/BoJ/China/Turkey).
- yield_tables keyed by the PAP/Bloomberg morning table time ("rentownosci-obligacji-wybranych-panstw"); EU/CEE rows = previous-session closes (cross-checked: e.g. 3 Mar table Bund -0.35 = PAP 2 Mar close -0.35), US/JP rows live in Asian hours; no stamps on the 2021 tables, so stamp_EU/stamp_US = null. 25 Feb table = levels for R0225 (= baseline 24 Feb closes) and a fact in R0226; 15 Mar table = levels for R0315 (12 Mar closes), not a fact (falls in R0316, part 2).

## Sources and access (8 Dec 2026)
- **strefainwestorow (PAP feed)**: listing pages ?page=3336-3396 (11 Feb-18 Mar; ~30 items/page; page numbers shift as new items arrive - recheck before reuse); 1,889 URLs; 336 global/markets articles 24 Feb-15 Mar fetched (dl/art, text in dl/art.json via scripts/ext.py; time from `<time>` tags). Main pieces: evening "DZIEŃ NA RYNKACH" (EU close ~18:20 with RYNKI OBLIGACJI / DANE sections; Wall St close ~22:10), "TYDZIEŃ NA RYNKACH" (Mondays 06:31), oil pieces, koronawirus digests (~00:30), daily yield tables (~07:30). Weekend items are almost absent (27-28 Feb: only COVID counts), so Saturday events were sourced officially (see timing).
- **Trading Economics**: in 2021 the news IDs are ~137300-141700 (139500 = 23 Feb, 141699 = 17 Mar), not the 5xxxxx range of 2026. Fetched 137300-141700 (dl/te/te*.jsonl; index dl/te/te_all.json, datePublished UTC +1h = CET; effective time = running max, no re-versioning issue found in this range). A later attempt (Jan IDs 136050+) got HTTP 403 - TE rate-limited the session; Jan items were not needed.
- **Official**: FOMC statement 27 Jan (federalreserve.gov), ECB press releases 21 Jan and 11 Mar (ecb.europa.eu, text read), ECB March staff projections (URL located by search; HICP 1.5/1.2/1.4%, core path 0.7%->1.3%; GDP 4.0/4.1%, 2023 2.1% from memory of the same release - flag). Congress.gov (H.R.1319 actions) and FDA EUA release cited for weekend events.
- **Other**: Reuters analysis via Investing.com (26 Feb 00:19, eurodollars), CNBC 26 Feb 15:55 ET (Powell WSJ summit), S&P Global Platts 7 Mar 21:29 UTC (Ras Tanura), romania-insider (NBR 15 Jan cut) - located with web search, used only for dated content.

## Timing judgements
- Saturday events: House passage of H.R.1319 (27 Feb, early hours ET) and FDA J&J EUA (27 Feb evening ET) placed in R0301 at approximate Warsaw times (official records, no PAP/TE weekend item); Senate passage 50-49 (6 Mar, midday ET) in R0308 at an approximate 19:00. The House vote count 219-212 and Senate details are from the official record/knowledge of the record, not a fetched page (congress.gov page not fetched - flag).
- Ras Tanura attack (7 Mar): first dated item S&P Global 7 Mar 21:29 UTC -> R0308; PAP/TE coverage from 8 Mar 01:30.
- Panetta's Tuesday (2 Mar) remark first seen in PAP 3 Mar 12:08 -> R0304. Stournaras (Fri 26 Feb) first seen TE 1 Mar 10:10 -> R0302. Biden's end-May vaccine pledge (Tue evening) first seen PAP 3 Mar 22:24 -> R0304. Senate 51-50 procedural vote (Thu 4 Mar) first seen PAP 5 Mar -> R0308. OBR forecast first seen TE 4 Mar -> R0305. Yellen on payments first seen TE 12 Mar -> R0315. Denmark's AstraZeneca suspension (Thu 11 Mar) first seen PAP 12 Mar 00:16 -> R0315; Germany/France/Italy suspensions (15 Mar) are part 2.
- Reuters eurodollar analysis: Investing.com timestamp 26 Feb 00:19 assumed ET (= 06:19 Warsaw) -> R0301; it may have run on Reuters on 25 Feb (would be R0226) - flag.
- CPI rows for CZ/HU/RO use the TE item time as an upper bound (official release times not verified); EZ/DE/US at official release times. UK February CPI (24 Mar) is part 2; UK core for January not in the cited item (null).
- In-window CB decisions: RBA (2 Mar), BoC (10 Mar), ECB (11 Mar). No Fed/BoE/BoJ/CNB/MNB/NBR decision in part 1 (NBR held 1.25% on 15 Mar = R0316; CNB 24 Mar, MNB 23 Mar, BoE 18 Mar, BoJ 18-19 Mar, FOMC 16-17 Mar, CBRT 18 Mar: part 2).

## Key series (closes; PAP/Bloomberg morning tables, EU rows = previous close)
Columns = tables of 25 Feb, 26 Feb, 1, 2, 3, 4, 5, 8, 9, 10, 11, 12, 15 Mar (closes 24 Feb ... 12 Mar).
- Bund 10Y: -0.30, -0.23, -0.26, -0.33, -0.35, -0.29, -0.31, -0.30, -0.28, -0.30, -0.31, -0.33, -0.31.
- UST10 (table, live): 1.40, 1.47, 1.40, 1.42, 1.41, 1.47, 1.56, 1.59, 1.56, 1.54, 1.52, 1.58, 1.63. PAP closes: 25 Feb ~1.5 (1.61 intraday), 26 Feb 1.46, 1 Mar 1.44, 2 Mar 1.42, 3 Mar 1.49, 4 Mar 1.54, 5 Mar 1.56, 8 Mar 1.60, 9 Mar 1.55, 10 Mar ~1.52, 11 Mar 1.53, 12 Mar ~1.62-1.64.
- Gilt 10Y: 0.73, 0.78, 0.82, 0.76, 0.69, 0.78, 0.73, 0.76, 0.75, 0.73, 0.71, 0.74, 0.82. CZ10: 1.69 ... 1.95. HU10: 2.55, 2.72, 2.65 ... 2.84 (9 Mar table) ... 2.69.

## Caveats / gaps
- **Fed/ECB/BoE pricing**: no dated eurodollar/FF quote besides Reuters 26 Feb (hike by March 2023); later windows rely on qualitative TE/PAP lines and yield levels. No OIS-based ECB or BoE pricing found; BoE dict uses gilt levels and BoE speakers.
- Brainard's 2 Mar speech (yield moves "caught my eye") not found in PAP/TE - gap. Fed speakers Williams/Bostic/Daly/Evans (1-3 Mar) not captured. 7-year auction (25 Feb) and 30-year auction (11 Mar) not filed (no dated source read).
- Tenreyro (4 Mar): TE sentence truncated - quoted as cut.
- ECB 2023 GDP 2.1% and House vote 219-212 not re-read from a fetched page (from the official releases by memory) - verify if load-bearing.
- BoJ January vote and exact release time, NBR 15 Jan release time: not verified (rows say so). CBRT next meeting 18 Mar from the CBRT calendar, not re-verified in a dated source.
- Romania February CPI: TE 3.2% (INS 3.16%).
- Not filed: Polish items (plfacts agents), US-China, Bitcoin record (13 Mar), Hungarian/Czech activity data beyond CPI/PMI.

## Coordinator edits (M03 session)
- Removed the House vote count "219-212" (27 Feb) and the ECB 2023 GDP projection "2.1%": the agent reported both as recalled from memory, not read from a fetched dated page.
