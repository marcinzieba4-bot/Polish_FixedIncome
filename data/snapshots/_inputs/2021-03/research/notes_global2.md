# Global PIT facts, March 2021 part 2 (R 16-31 Mar, windows 15-30 Mar): working notes

Windows (Warsaw publication time; CET until Sun 28 Mar 02:00, CEST after; New York-Warsaw gap 5h from 14 Mar): R0316 = 15 Mar; R0317 = 16; R0318 = 17; R0319 = 18; R0322 = 19-21; R0323 = 22; R0324 = 23; R0325 = 24; R0326 = 25; R0329 = 26-28; R0330 = 29; R0331 = 30 Mar.

Output: facts.json (99 facts, 9 fed_pricing rows, 16 cb_decisions, 17 cpi rows, 12-key dicts fed_pricing_by_R / ecb_pricing / boe_pricing / digest / glob, plus optional yield_tables), built by scripts/make_json.py from scripts/data.py.
- Schema = the 2026-11 and 2026-09 facts_global_2.json (keys, key order, row keys and value types): scripts/schema_check.py prints SCHEMA OK for both. The one extra top-level key is `yield_tables` (asked for as optional; not in the template).
- The build checks: every cited TE item and PAP article was downloaded; a fact's published time equals the TE item's first-version time (UTC->Warsaw) or the PAP article time; the source's window equals the fact's window; CB/CPI rows published by 30 Mar 23:59; dict key sets = the 12 R dates; digest <= 450 characters, glob <= 60 with a leading space. Result: no warnings except the hindsight/date scan, whose hits were all reviewed and are contemporaneous (December/March dots, "lockdown to 18 April", "limits end after 30 June", "most since 4 December").
- Topics: markets 55, Fed 13, US data 9, EZ data 8, geopolitics 6, BoE 3, ECB 3, MNB 1, CNB 1. Sources: TE 66, PAP 28, official 5 (FOMC statement, SEP, SLR release, bank dividend release, Turkish Official Gazette).
- glob kept at the template limit (<= 60 characters, about 8-10 words) rather than 10-15 words.

## Access (8 Dec 2026)
- **Trading Economics news**: IDs are sequential by time; 2021 range found by probing (140000 = 26 Feb, 142000 = 22 Mar, 143000 = 1 Apr; many IDs 404). Fetched 140300-143150 (3 Mar-5 Apr) plus pre-window ranges 136400-136600, 136950-137100, 137800-138000, 138900-139100, 139500-139720, 139900-140299 (for pre-window CB/CPI rows). Any category URL redirects to the item (scripts/te_get.sh, te_ext.py -> dl/te*.jsonl; index dl/te_idx.tsv with Warsaw times). In 2021 items, datePublished = dateModified (no re-versioning seen). Weekend coverage almost nil (3 items 20-21 Mar, 1 item 27-28 Mar).
- **strefainwestorow (PAP Biznes)**: listing pages p3305-p3346 = 12 Mar-1 Apr (copied p3305-3338 from agent_mar_plfacts2's listing, fetched the missing 3311-3314, 3319, 3328-3329, 3339-3345 myself; deep pages are slow, 60-90 s timeouts). 1,018 node ids (dl/all.tsv); 222 articles fetched (dzien-na-rynkach, rentownosci tables, tydzien-na-rynkach, skrot-wiadomosci, koronawirus digests, dzien-na-fxfi, oil); text/time extraction scripts/ext.py (body = `field--name-field-body`).
- **Official**: Fed press releases (statement, SEP table, SLR 19 Mar, bank dividends 25 Mar, January statement); CBRT press releases ANO2021-09 (18 Feb hold 17%) and ANO2021-13 (18 Mar hike to 19%); Turkish Official Gazette 20 Mar 2021 index and atama PDF (image-only text).
- Not reachable/used: ECB weekly PEPP breakdown for March 2021 (only current tables on the PEPP page), ECB speeches index (404), CNB/MNB/NBR/BoJ statements (TE summaries used).

## Placement decisions and flags
- **FOMC** 17 Mar 2:00 pm EDT = 19:00 Warsaw -> R0318 (statement, SEP dots: 4 of 18 for a 2022 hike, 7 by 2023, from the official Figure 2 counts). Powell's press conference via PAP 21:16.
- **SLR** 19 Mar 9:00 am EDT = 14:00 -> R0322. **Bank dividend/buyback** release 25 Mar 4:30 pm EDT = 21:30 -> R0326.
- **Agbal's dismissal**: decree in the Official Gazette no. 31429 dated Sat 20 Mar (published just after midnight; atama PDF ModDate 19 Mar 23:44 UTC = 20 Mar 00:44 CET) -> R0322, stamped 00:44. The PDF text is image-only, so the content (Agbal -> Kavcioglu) is attested only by PAP/TE on 22 Mar; no in-window press item was found (TE has no weekend items; the PAP weekend digest of 21 Mar does not mention it). The lira crash is first reported by TE 22 Mar 00:35 -> R0323.
- **Suez**: the Ever Given grounded on Tue 23 Mar, but the first dated source found is TE 24 Mar 08:21 / PAP 08:31 -> R0325. Flag: a 23 Mar evening mention may exist elsewhere.
- **Archegos**: block trades on Fri 26 Mar appear only as "Discovery -20%" (PAP 26 Mar 18:26); the fund is named first in my sources on Mon 29 Mar 08:38 (PAP) -> R0330. Weekend 27-28 Mar reporting (Bloomberg/WSJ) not captured: gap for R0329.
- **EU vaccine export controls**: "EU considers banning exports to Britain" TE 23 Mar 13:54 (R0324); summit backing tighter criteria TE 26 Mar 08:50 (R0329). The Commission's 24 Mar regulation itself not read.
- **PEPP data**: the official 22 Mar weekly figure was not retrieved; TE 23 Mar 11:46 quotes "EUR 28bn last week, +48% w/w, most since 4 December" (TE's figure; likely the combined purchase total, not PEPP alone) and PAP 23 Mar 09:50 (Millennium) -> R0324. The 29 Mar weekly figure was not found.
- **Biden infrastructure**: NYT report of up to $3tn via TE 22 Mar 21:03 (R0323); >$3tn plan due Wed 31 Mar in Pittsburgh, partly funded by tax increases, PAP 29 Mar 06:31 (R0330).
- **BoJ** 19 Mar: TE 04:42 (upper bound) -> R0322; vote not retrieved (null).
- **NBR** 15 Mar: TE 17:32 (upper bound) -> R0316; it is in force for all part-2 windows, so no pre-window NBR row is needed.
- **CB pre-window rows** (latest decision in force at 15 Mar): BoJ 21 Jan (7-1), Fed 27 Jan (official), BoE 4 Feb (unanimous), CNB 4 Feb, CBRT 18 Feb (official), MNB 23 Feb, ECB 11 Mar. Extra in-window rows beyond the eight requested banks: BCB (17 Mar, +75bp) and CBR (19 Mar, +25bp).
- **CPI release times**: official schedule times (Eurostat 11:00, ONS 08:00 CET, KSH 08:30, CZSO 09:00, INS 08:00 CET, INSEE 08:45, Istat 10:00, Destatis flash 14:00, INE 09:00, BEA 13:30 in the 5h-gap weeks; US CPI 10 Mar 14:30 since the clock change was 14 Mar); TE time in the note. CZ/HU/RO March CPI fall in April, so the February prints (pre-window) are the latest. UK January core and HU/CZ/RO core not recorded (null).

## Pricing (what is in sources, nothing quantified for ECB/BoE)
- Fed: ING (PAP 15 Mar) says markets already price a scenario with half the FOMC seeing a hike before end-2023; PAP week ahead (22 Mar) says markets price the first hike earlier than the Fed assumes. No fed funds or eurodollar strip levels in window sources (TE 2021 items carry no FedWatch figures).
- ECB: no quantified rate pricing found; the dicts record the PEPP signal, Lagarde (18 Mar), purchase data and Bund levels.
- BoE: TE (15 Mar) expected a signal of faster QE from May, which did not come on 18 Mar; no quantified Bank Rate pricing found.
- CEE: Santander via PAP 22 Mar: markets price MNB and CNB hikes before year-end (Hungary within 3-4 months) - in the 22 Mar Fed fact.

## yield_tables (optional key)
C-dated values from the PAP/Bloomberg morning table "Rentowności obligacji wybranych państw" of the next session (published ~07:30): EU/CEE rows = previous close; US and JP rows are early-morning levels, not closes. No table was published on 29 Mar, so the 26 Mar values come from the 1D column of the 30 Mar table. Checked: each table's current column equals the next table's 1D column for Bund, OAT, BTP, gilt, CZ, HU 10Y on consecutive pairs. UST levels: PAP European-close quotes are in the facts (e.g. 1.61% on 15 Mar, 1.68% on 17 Mar, 1.73% on 18 Mar, 1.69% on 29 Mar, 1.72% on 30 Mar).

## Gaps
- No ECB speech texts (Lagarde 17-18 and 22-25 Mar, Lane, Schnabel) beyond the TE/PAP summaries; no Powell BIS remarks (22 Mar) or testimony Q&A beyond TE.
- No CNB/MNB statements, votes or forecasts beyond TE; no NBR statement.
- Weekend coverage thin (19-21 and 26-28 Mar): only PAP digests; Archegos reporting of 27-28 Mar missing.
- US Conference Board confidence (30 Mar, 16:00) not captured (TE item outside the fetched set).
- Polish items deliberately left to the plfacts agents (only PL10 appears in the tables source, not in output).
