# Global PIT facts 16-30 Aug 2021 (R 17-31 Aug): working notes (agent global2)
Windows (Warsaw publication time, CEST = UTC+2; New York = Warsaw - 6h): R0817 = 16 Aug; R0818 = 17; R0819 = 18; R0820 = 19; R0823 = 20-22 Aug; R0824 = 23; R0825 = 24; R0826 = 25; R0827 = 26; R0830 = 27-29 Aug; R0831 = 30 Aug (UK Summer Bank Holiday, London shut).
Output: facts.json (120 facts, 12 fed_pricing rows, 12 cb_decisions, 10 cpi rows, 11 entries each in fed_pricing_by_R / ecb_pricing / boe_pricing / digest / glob, 12 yield_tables). Built by scripts/make_json.py from scripts/data.py (facts F, Fed-pricing rows FP) and scripts/extra.py (pricing dicts, CB, CPI, digest, glob); yield tables parsed by scripts/tab.py.
Checks (scripts/make_json.py, scripts/check.py): every src resolves to a downloaded item; every fact/FP time falls in its window; explicit stamps are never earlier than the cited item; CB/CPI rows published by 30 Aug 23:59; dict key sets = the 11 R dates; digest <= 450 chars, glob <= 60 chars; hindsight-phrase scan: "no warnings". Schema vs the 2026 facts_global_2.json template (key order, entry keys, value types): SCHEMA OK; one extra top-level key, yield_tables, mirrors facts_global_1.json (entry keys checked).
Topics: markets 44, Fed 17, sovereign 17, US data 11, EZ data 8, geopolitics 5, CB (other central banks) 5, China 4, BoE 4, ECB 2, MNB 2, CNB 1.

## Sources and access (8 Dec 2026)
- **PAP Biznes via strefainwestorow.pl**: 2021 items live under /wiadomosci/YYYYMMDD/slug; listing pages ?page=3027-3057 cover 13-31 Aug 2021 (page 3000 = 16 Sep 2021 on 8 Dec 2026). 930 slugs listed (dl/list/all.txt), 244 market/macro articles fetched (dl/art; many timeouts, refetched; all 244 parsed). Time = the article's `<time class="pr-1">` (Warsaw). Useful 2021 series: "Dzień na rynkach" (Asia ~08:40, Europe ~09:50/11:50, US open ~14:30/16:30, European close ~18:20, Wall St close ~22:15), "Tydzień na rynkach" (Mon 06:32), "Skrót wiadomości", "Euro w EBC" (ECB reference rate), oil morning reports, and **"Rentowności obligacji wybranych państw"** (PAP/Bloomberg table, ~07:00 daily, 2Y/5Y/10Y for PL, HU (3/5/10), CZ, TR, IE, IT, PT, ES, DE, FR, UK, JP, US with 1D/5D/1M/3M/12M) — all 12 tables 16-31 Aug found.
- **Trading Economics news**: IDs 198800-202780 scanned (curl -L of /united-states/interest-rate/news/ID; ~35% of IDs exist, the rest 404). 1,233 items 13 Aug 10:13 - 31 Aug (dl/te_idx.tsv: id, datePublished+2h, dateModified+2h, url, headline, body). Gaps: IDs 201606-202604 do not exist (27 Aug 22:19 -> 27 Aug 22:28 jump), weekend thin. No re-versioning seen for cited items (datePublished = dateModified). TE bodies are read as published now; later silent edits cannot be excluded.
- **Official**: FOMC minutes of 27-28 Jul (press release 18 Aug 2:00 pm EDT = 20:00; policy section read); Powell, "Monetary Policy in the Time of COVID", 27 Aug (10:00 am MDT = 16:00 Warsaw, per PAP week-ahead 16:00; read); ECB account of 21-22 Jul **published 26 Aug 13:30** (not 19 Aug as in the task: the account is dated 26 August 2021 on ecb.europa.eu; read); Fed statement 28 Jul, ECB decision 22 Jul and BoE August MPS pages (pre-window; BoE vote read); US Treasury daily par-yield CSV (2021) for UST closes at each C.
- **Santander Bank Polska daily (Codziennik), archived at erste.pl** (read-only copies in SP/dl/santander): used only for pre-window CPI/CNB rows (11, 12 Aug, 6 Aug) and cross-checks; the daily of R is published on R morning (after I), so not used for R's own window.
- Not reachable/used: RBNZ site (403), MNB English press-release URL guess (404), CNB, CZSO, BLS (403). MNB/RBNZ/BoK/BI/PBoC/Norges decisions from TE/PAP (times = upper bounds).

## Big picture (as sourced, no hindsight)
Going in: Fed 0-0.25%, $120bn/month QE, July statement noted progress; ECB DFR -0.50% with the new (July) forward guidance; BoE 0.10% with "some modest tightening" guidance; CNB hiked to 0.75% (5 Aug), MNB to 1.20% (27 Jul); US July CPI 5.4% (core 4.3%); UMich sentiment 70.2, lowest since 2011 (13 Aug); Taliban took Kabul 15 Aug.
- 16 Aug: China July data miss; Afghanistan/Delta risk-off in Europe; UST10 1.26%, Bund -0.47%; Brent ~$69.
- 17 Aug: US retail sales -1.1% (IP +0.9%), NAHB 75 eased early-taper bets; NZ lockdown; China internet-platform rules; UK jobless 4.7%.
- 18 Aug: RBNZ hold (lockdown); UK CPI 2.0%; EZ HICP 2.2%; FOMC minutes: most see a 2021 start possible.
- 19 Aug: DXY 93.6 (9-month high), euro 10-month low; Europe's worst day in a month ("common prosperity", minutes); WTI lowest since May; claims 348k; Norges signals September; BI holds.
- 20-22 Aug: PBoC LPR hold; UK retail -2.5%; Kaplan softer on Delta; weekly oil slump.
- 23 Aug: softer flash PMIs; FDA approves Pfizer; Brent +5.5%.
- 24 Aug: MNB +30bp to 1.50%; new home sales 708k; S&P/Nasdaq records.
- 25 Aug: Ifo 99.4; UST10 1.35%, Bund 4-week high; taper-start bets drift to late autumn.
- 26 Aug: BoK hike; George/Bullard hawkish; ECB account; Kabul airport blasts.
- 27-29 Aug: Powell: taper start this year likely appropriate, decoupled from liftoff; dollar and yields lower; PCE 4.2%/core 3.6%; Brent +11.5% w/w on Ida shut-ins; Ida cat 4.
- 30 Aug: German CPI 3.9% (HICP 3.4%), Spain 3.3%; DXY 2-week low; records on Wall St.

## Key series
- **UST (Treasury par curve closes, date = C)**: 10Y 1.29 (13 Aug), 1.26 (16), 1.26 (17), 1.27 (18), 1.24 (19), 1.26 (20), 1.25 (23), 1.29 (24), 1.35 (25), 1.34 (26), 1.31 (27), 1.29 (30); 2Y 0.23, 0.21, 0.23, 0.23, 0.22, 0.23, 0.23, 0.24, 0.23, 0.25, 0.22, 0.20.
- **PAP/Bloomberg tables (current column; EU rows = previous close, US/JP early quotes)**: Bund 10Y -0.47 (16 Aug table), -0.47 (17), -0.47 (18), -0.48 (19), -0.49 (20), -0.50 (23), -0.48 (24), -0.48 (25), -0.42 (26), -0.41 (27), -0.42 (30), -0.44 (31); full rows in yield_tables. CZ10 1.83-1.86, HU10 2.79-2.94 (rising late month), PL10 1.69-1.81.
- **Bund (PAP intraday/close)**: -0.48 (16 Aug pm), -0.47 (17), -0.49 (19), -0.474 (24), -0.418 (25), -0.41 (26), -0.42 (27, 30). TE: -0.424, four-week high (25 Aug).
- **Gilt 10Y (TE)**: ~0.55 (19 Aug), 0.56 (23), 0.604 (25, PAP), >0.6 five-week high (26), <0.6 (27).
- **EUR/USD ECB fixings**: 1.1772 (16), 1.1767, 1.1723, 1.1696, 1.1671 (20), 1.1718 (23), 1.1740, 1.1736, n/a 26 Aug (no PAP item found), 1.1761 (27), 1.1801 (30).
- **DXY**: ~93.1 (18 Aug), 93.6 (19, 9-month high), 93.5 (20), ~93 (23-27), 92.7 after Powell (27), <93 (30).
- **Brent October**: ~69.0-69.8 (16 Aug), <69.5 (17), ~69.45-69.9 (18), 67.33 morning / 66.46 (19), 65.66 (20), 68.75 settle (23, +5.5%), ~71 (24), 71.85 (25), 71.5 (26), 72.70 settle (27, +11.5% w/w), ~72.1-73 (30).
- **Gold**: 1,786.6 (16), 1,783 (17), 1,785 (18-20), 1,807.6 (23), 1,808.9 (24), 1,791.9 (25), 1,795 (26), 1,814 (27).

## Timing judgements
- FOMC minutes 18 Aug 20:00 -> R0819; Powell 27 Aug 16:00 -> R0830; ECB account 26 Aug 13:30 -> R0827.
- RBNZ: decision 14:00 NZST 18 Aug = 04:00 Warsaw; TE 04:10 used -> R0819. PAP Asia 18 Aug 08:40. NZ lockdown: announced 17 Aug NZ time; TE 17 Aug 09:30 -> R0818.
- MNB 24 Aug 14:00 (TE 14:09; PAP 18:26 adds the 3% guidance) -> R0825. BoK 26 Aug: PAP 08:38 (upper bound) -> R0827.
- Kaplan (Delta caveat) 20 Aug: TE 21:48 -> R0823 (PAP repeated it 23 Aug 11:46). George/Bullard 26 Aug (PAP 14:58) -> R0827. Kaplan/Bostic/Mester 27 Aug pre-Powell -> R0830.
- Jackson Hole moved online: announced Friday 20 Aug per PAP, but first dated mention found is PAP 23 Aug 06:32 -> R0824.
- Powell town hall (17 Aug, US evening): PAP 18 Aug 08:40 -> R0819.
- Combined facts are stamped with the latest item they use (explicit stamps in data.py); src = the main item.
- Pre-window rows: US July CPI (11 Aug 14:30), CZ/HU July CPI (10 Aug), DE July final (12 Aug), EZ July flash (30 Jul), ECB 22 Jul, Fed 28 Jul, MNB 27 Jul, BoE/CNB 5 Aug — at official release times, sources Santander dailies/official pages.
- **Not published by 30 Aug 23:59 (excluded)**: EZ August flash HICP (31 Aug 11:00: 3.0%), Knot/Holzmann PEPP remarks (31 Aug), China August PMIs (31 Aug), the 31 Aug yield table except as levels for R0831, Polish items (Polish files).

## Caveats / gaps
- **ECB account date**: the task brief put it on 19 Aug; the ECB page dates it 26 Aug 2021 -> placed in R0827.
- **No quantified rate pricing** (fed funds / €STR / SONIA futures) found in 2021 sources for these days; fed/ecb/boe pricing lines are qualitative (taper timing, guidance) with UST/Bund/gilt levels. In August 2021 no Fed, ECB or BoE hike was a market topic; pricing lines say so rather than inventing numbers.
- **ECB speakers**: none found in PAP/TE for 16-30 Aug (holiday period); 31 Aug Knot/Holzmann are post-window.
- **CNB**: no decision in the windows (next 30 Sep); only Czech confidence data (TE). No Czech August CPI yet (due 10 Sep).
- **US housing starts**: PAP 1.534m vs TE 1.543m (TE typo); PAP used.
- **US Q2 GDP second estimate (26 Aug)**: no number in fetched items (PAP: "practically in line"); not quantified.
- **Philadelphia Fed**: PAP 19.4 (21.9 prior); Empire State August only qualitatively (TE: moderated from a record).
- **PAP 16 Aug European close** quotes UST10 "-5bp to 1.28%" vs 1.24% at 16:44 and Treasury close 1.26%; not used.
- **23 Aug table**: US2 1D column 0.16 inconsistent with the 20 Aug table (0.23); flagged in yield_tables.
- **Yield tables** carry no EU/US stamps in 2021 (stamp_EU/US null); EU rows match previous-session closes (e.g. 26 Aug table Bund -0.42 = TE's 25 Aug four-week high), US rows are early-morning quotes.
- **Afghanistan**: included only where PAP tied it to market moves (16 Aug Europe, 26 Aug Kabul blasts) plus weekend digests.
- TE item times for central-bank decisions are upper bounds; TE news bodies may have been edited after first publication.
