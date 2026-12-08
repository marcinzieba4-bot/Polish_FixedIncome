# Global PIT facts 15-28 Jan 2021 (agent global2): working notes
Windows (Warsaw publication time, CET = UTC+1 throughout; New York +6h): R0118 = 15-17 Jan; R0119 = 18 Jan (US MLK holiday: no UST curve, no US cash session); R0120 = 19 Jan; R0121 = 20 Jan; R0122 = 21 Jan; R0125 = 22-24 Jan; R0126 = 25 Jan; R0127 = 26 Jan; R0128 = 27 Jan (FOMC 20:00); R0129 = 28 Jan. Nothing published after 28 Jan 23:59 is used.
Output: facts.json (93 facts + 6 fed_pricing rows, 11 cb_decisions, 9 cpi rows), built by scripts/build.py from scripts/data.py (facts F, Fed-pricing rows FP) and scripts/extra.py (fed_pricing_by_R, ecb_pricing, boe_pricing, CB decisions, CPI, digest, glob). `yield_tables` = {} (allowed by the task; no 2021 PAP/Bloomberg morning table was found; daily closes are carried as "markets" facts instead, see below).
Schema: scripts/schema_check.py compares with 2026-11 facts_global_1.json (top-level keys and order, incl. yield_tables) and facts_global_2.json (row key order and value types for facts, fed_pricing, cb_decisions, cpi; dict sections keyed by the 10 R dates): SCHEMA OK. build.py checks: ASCII only, every fact/FP row published 15 Jan 00:00 - 28 Jan 23:59, CB/CPI rows published by 28 Jan 23:59, dict key sets = the 10 R dates, glob <= 60 chars with leading space (max 53), digest <= 450 (max 392), max fact text 393: no errors.
Topics: markets 33, geopolitics 13, Fed 10, sovereign 8, US data 8, ECB 7, EZ data 6, BoE 3, other CB 3, MNB 1, NBR 1. No CNB topic (no CNB decision in the windows; next CNB meeting 4 Feb).

## Sources and access (8 Dec 2026)
- **Trading Economics: NOT usable for 2021.** News IDs below ~199,600 (Aug 2021) return "PAGE NOT FOUND" (probes 160000-199850); the 2026 TE workflow cannot be reproduced for January 2021.
- **strefainwestorow (PAP Biznes)**: no 2021 items located; not used.
- **money.pl archive** (https://www.money.pl/archiwum/wiadomosci/?strona=N, 25 items/page, pages 100-165 fetched; p150 = 15 Jan, p140 = 21 Jan, p130 = 26 Jan, p120 = 29 Jan): index dl/mp_idx.tsv (scripts/mplist.py; listing `datetime` attributes are **UTC**, +1h applied). 71 articles fetched (scripts/mpget.sh, mpart.py); mostly ISBnews wires (Eurostat, Destatis, ZEW, Markit PMIs, US claims/GDP/durables, ECB and Fed decisions, IMF WEO, Ebury, BOS Bank, Superfund, Tickmill) and money.pl FX columns. Article JSON-LD datePublished equals the listing time.
- **XTB "wiadomosci-rynkowe"** (https://www.xtb.com/pl/analizy-rynkowe/wiadomosci-rynkowe?page=N; p1701 = 29 Jan-1 Feb ... p1712 = 14-15 Jan): 239 article URLs; 145 priority articles fetched (403 rate limiting; 2 workers then 1), 1 missing (wykres-dnia-usdjpy-27-01-2021, not needed). Page time "HH:MM · D stycznia 2021" = Warsaw time and equals JSON-LD datePublished (UTC) + 1h. Some XTB articles are paywalled after the lead (only the visible lead used). Readers: scripts/xtbtxt.py, xtbsel.py.
- **Official/primary**: FOMC statement monetary20210127a (2:00 pm EST = 20:00; text and 11-0 vote read); Eurostat HICP release 2-20012021-AP (DE version; core 0.2% read from the aggregates table); ONS CPI bulletin December 2020 (release 20 Jan; CPI 0.6%, CPIH 0.8%); MNB press release 26 Jan 2021 (via search snippet: base rate unchanged, O/N deposit -0.05%, lending 1.85%); US Senate roll call vote 117-1 #6 (Yellen, 25 Jan 2021 5:30 PM ET); Treasury press page (84-15 tally).
- **Dated third-party**: Al Jazeera (Conte Chamber vote 18 Jan 20:33Z; resignation 26 Jan 12:34Z), ANSA (Senate vote 19 Jan 23:00; resignation 26 Jan 13:20), Reuters via Yahoo (Bild AstraZeneca shortfall 22 Jan 16:45Z; EU presses AZ 25 Jan 16:56Z), City A.M. (60% AZ cut, 22 Jan 20:31Z), Portfolio.hu (HU CPI 14 Jan 09:00), ING/CZSO (CZ CPI 13 Jan), SeeNews (RO CPI, Thursday 14 Jan).
- **Close series (values dated C, read later; allowed by the brief)**: US Treasury daily par yield curve 2021 (CSV), Bundesbank 10Y Bund par yield (BBSIS ...R10XX, estimate), FRED SP500, VIXCLS, DCOILBRENTEU (EIA spot), DCOILWTICO, ECB EUR/USD reference rate (data-api.ecb.europa.eu). Built into dl/closes.json (scripts/closes.py). Each "Closes DD Jan" fact is stamped 22:15 of that day (after the US close) and says the values are dated that day; no commentary from later pages used.

## Timing judgements
- Biden's $1.9tn plan: speech 14 Jan 7:15 pm ET (= 15 Jan 01:15 Warsaw); first dated mention used = XTB 15 Jan 07:51 (R0118). Pre-speech leaks on 14 Jan belong to global1's window.
- Powell's 14 Jan Princeton remarks are pre-window (global1); only referenced through the money.pl 15 Jan 07:56 column.
- Yellen: released testimony first seen XTB 19 Jan 07:48 (R0120; WSJ leak of 18 Jan evening not dated here); hearing live comments XTB 19 Jan 17:14. Senate confirmation vote 25 Jan 5:30 pm ET (= 23:30 Warsaw, result after that, possibly after 23:59): placed on the first dated mention, XTB 26 Jan 07:48 (R0127), per "if unsure, leave it out".
- Italy: Chamber vote result 18 Jan (Al Jazeera 21:33) -> R0119; Senate 19 Jan 23:00 (ANSA) -> R0120; "Conte may resign" reports in XTB 25 Jan 07:51 -> R0126; resignation 26 Jan (ANSA 13:20, Al Jazeera 13:34) -> R0127.
- AstraZeneca: Bild/Reuters 22 Jan 17:45 and the 60% cut (City A.M. 21:31) -> R0125; EU pressure 25 Jan 17:56 -> R0126; "no solution" (XTB 28 Jan 07:44) -> R0129.
- ECB 21 Jan: decision 13:45 (XTB 13:46, ISBnews 13:55); Lagarde 14:30 statement (XTB 14:43) and Q&A (15:14) -> R0122. 27 Jan report that officials see a cut as possible: XTB 15:42 -> R0128.
- Fed 27 Jan: statement 20:00 (official), ISBnews 20:13, Powell presser 20:30 (XTB 20:40, 21:22) -> R0128 (the window of R 28 Jan, as the task notes).
- BoJ 21 Jan: statement released overnight; stamped at the XTB morning brief 07:49 (upper bound) -> R0122.
- NBR 15 Jan cut: only page dates found (BNR press release, ING snap, Bloomberg/BNN 15 Jan); stamped 15 Jan 23:59 (time unknown) -> R0118 in any case.
- MNB 26 Jan: official 14:00 slot (MNB calendar) -> R0127.
- UK CPI 20 Jan 08:00 (ONS 07:00 GMT) -> R0121; Eurostat HICP final 11:00 (ISBnews 11:04) -> R0121.
- Fact stamps use the time of the cited item; facts combining items use the latest one (e.g. US data 21 Jan stamped 14:39 when the claims number appeared).

## Caveats / flags
- US December CPI row: core 1.6% confirmed (XTB 13 Jan 14:32); headline 1.4% not re-read in a dated source (BLS blocks automated access) - flag.
- UK core CPI not read: core = null. Japan December CPI (22 Jan) not retrieved: no row.
- NBR row: vote unknown (null); time unknown (23:59 stamp).
- CNB and BoE: no decision in the windows; carried pre-window rows (BoE 17 Dec 0.10%, CNB 16 Dec 0.25%, Fed 16 Dec, ECB 10 Dec, MNB 15 Dec) are from general knowledge of the official releases at their official times, not re-read in this pass - flag (global1 owns the baseline).
- US Q4 GDP consensus: XTB 4.2% vs ISBnews 4.0%; both quoted.
- Bund 10Y levels are Bundesbank yield-curve estimates (par yields), not exchange closes; they may differ by 1-2bp from Bloomberg generic closes.
- Brent is the EIA Europe Brent spot (FRED), not ICE front-month settlement.
- Fed/ECB/BoE pricing: no FedWatch, OIS or SONIA-forward numbers were found in dated in-window sources; the pricing dicts are qualitative (expectations stated by XTB, BOS Bank, Ebury, Bloomberg via XTB). BoE dict rows are mostly data-driven context (no pricing).
- GameStop: first fact 25 Jan 19:46 (record $159.65 intraday then reversal); 27 Jan squeeze and 28 Jan broker restrictions (TD Ameritrade 27 Jan, Robinhood 28 Jan) per XTB.

## Gaps
- No Trading Economics/PAP equivalents: Fed speakers before the 16 Jan blackout (15 Jan) not captured; no fed funds futures/FedWatch numbers.
- Other CB decisions in the windows not filed (not verified in a dated source): Bank of Korea (15 Jan), PBoC LPR (20 Jan), Norges Bank, CBRT, SARB, Bank Indonesia (all 21 Jan; XTB listed Norges/CBRT/ECB as due 21 Jan, outcomes not read).
- Not captured: EZ ESI (28 Jan), German GfK, US existing home sales (22 Jan), Philly Fed level (26.5 not read), housing starts level, UK retail sales (22 Jan), Japan CPI, Spanish/French data, Netherlands curfew riots (23-25 Jan), Navalny arrest/protests, Biden travel ban signing (only the Reuters "may" report in XTB 25 Jan).
- Bailey speeches (18, 20, 25 Jan): scheduled per XTB, content not captured.
- No gilt, BTP/OAT spread or CEE 10Y yields (no 2021 morning table found).
