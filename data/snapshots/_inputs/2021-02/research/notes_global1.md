# Global PIT facts, February 2021 part 1 (R 29 Jan seed .. 15 Feb; windows 28 Jan - 14 Feb): working notes
Windows (Warsaw publication time, CET throughout; New York = Warsaw - 6h, so US 08:30 ET = 14:30, FOMC/minutes 14:00 ET = 20:00): R0129 = 28 Jan (seed); R0201 = 29-31 Jan; R0202 = 1 Feb; R0203 = 2 Feb; R0204 = 3 Feb; R0205 = 4 Feb; R0208 = 5-7 Feb; R0209 = 8 Feb; R0210 = 9 Feb; R0211 = 10 Feb; R0212 = 11 Feb; R0215 = 12-14 Feb. Windows taken from _inputs/2021-master/calendar_2021.json (reports).
Output: facts_global_1.json (58 facts incl. 12 morning-table facts, 4 fed_pricing rows, 10 cb_decisions, 15 cpi rows, 13 yield tables, 12 digests/globs). Built by scripts/build.py from scripts/data.py (facts F, Fed rows) and scripts/extra.py (pricing dicts, CB decisions, CPI, digest, glob); checked by scripts/validate.py. Same build writes part 2 (see notes_global2.md).
Schema: identical to _inputs/2026-11/research/facts_global_1.json (top-level keys and order; row keys/order/types for facts, fed_pricing, cb_decisions, cpi; dicts keyed by R; yield_tables keyed "DD.MM.YYYY HH:MM" with DE2..US10, stamp_EU, stamp_US, use).

## Sources and access (8 Dec 2026)
- **PAP Biznes via strefainwestorow.pl** (main source): listing https://strefainwestorow.pl/wiadomosci?page=N, pages p3350-p3450 (2 Mar back to 8 Jan 2021; ~1 page per day in 2021, 30 items/page); dl/list/all.tsv (3,026 items). 456 global/macro items 27 Jan-26 Feb downloaded (dl/art, text in dl/art/txt with the article stamp DD.MM.YYYY HH:MM). Used: "DZIEŃ NA RYNKACH" (Asia/Europe/US opens and closes), "DZIEŃ NA FX/FI", "Skrót wiadomości" (evening digests: MAKROEKONOMIA, WALUTY, TOWARY, WYDARZENIA Z ZAGRANICY), "TYDZIEŃ NA RYNKACH" (Monday week-ahead), single data flashes, ECB EUR/USD fixings, and the PAP/Bloomberg morning table "Rentowności obligacji wybranych państw" (exists in 2021, ~07:30 daily). Two downloads failed (1 Feb employment forecast; 2 Feb 16:xx Wall Street item) - not needed. The 2021 PAP feed on the site is a subset (~60 items/day): no US politics wire, few CB flashes (no MNB January item, no NBR, no RBNZ/BoK).
- **Trading Economics** news IDs for 2021 are not reachable (probes 160000-280000 return 404 or redirect to unrelated later items; ID 200000 = Aug 2021): not used. Odaily not used (no 2021 coverage of this kind).
- **Official**: Fed (27 Jan statement 14:00 ET, 17 Feb minutes release, Powell 10 Feb speech and 23 Feb testimony texts), ECB (21 Jan decision, 18 Feb account, 22 Feb Lagarde speech; time from an FXStreet stamp 14:38 UTC), BoE (Dec 2020 and 4 Feb 2021 MPS/minutes), CNB 4 Feb statement (via search summary + PAP), MNB 26 Jan / 23 Feb press releases, CZSO/KSH January CPI pages (both dated 12 Feb), INS via Romanian press (12 Feb).
- **Dated closes (used only for values dated C)**: US Treasury par yield curve and real yield curve CSVs (Jan/Feb 2021; 5Y breakeven = nominal 5Y - TIPS 5Y), Bundesbank Svensson 2Y/10Y (cross-check only), BoE par yields IUDMNPY/IUDSNPY, MoF Japan JGB curve (cross-check). Files in dl/off.
- Scripts: scripts/getlist.py, mkidx.py, getart.py, ext.py, dossier.py, theme.py (sentence search by regex and date), tab.py (tables -> dl/tables.json + cross-checks), teprobe.sh, data.py, extra.py, build.py, validate.py.

## Big picture (as sourced, no hindsight)
Going in (sources dated by 27 Jan): Fed held 0-0.25% on 27 Jan (QE >= $120bn/month until "substantial further progress"; recovery "moderated"; Powell: exit talk premature); ECB held DFR -0.50% on 21 Jan (PEPP EUR1,850bn to at least March 2022); BoE 0.1% (17 Dec, £895bn); CNB 0.25% (16 Dec); MNB 0.60% (26 Jan); NBR cut to 1.25% (15 Jan). US Dec CPI 1.4%, EZ Dec HICP -0.3%. Biden's $1.9tn plan in Congress; Conte resigned (26 Jan); GameStop squeeze; EU-AstraZeneca vaccine row.
- 28 Jan: Wall Street rebounds after the worst day in three months; US Q4 GDP +4.0%; DE HICP 1.6% (VAT reset); UST10 1.07%, Bund -0.54%.
- 29-31 Jan: US PCE 1.3%; worst week for equities since October; EMA backs AstraZeneca; EU export controls.
- 1-3 Feb: silver squeeze; ISM 58.7; EZ Q4 GDP -0.7%; EZ flash HICP 0.9% / core 1.4% (big upside surprise); Draghi given the mandate, BTP spread 104bp; Biden-GOP talks ($618bn counteroffer), budget resolution debate.
- 4 Feb: BoE hold, banks to prepare for negative rates within six months (not a signal); CNB hold with hikes in the forecast; gilt 2Y -0.08% -> -0.03%.
- 5-8 Feb: Senate budget resolution (reconciliation); payrolls +49k, unemployment 6.3%; Yellen: full employment 2022 with the package; Brent > $60 (first since Jan 2020); UST10 1.19%.
- 9-11 Feb: US CPI 1.4%/1.4% (soft); Powell: "very far from a strong labor market"; EC winter forecast; Riksbank hold.
- 12-14 Feb: UK Q4 GDP +1.0%; CZ CPI 2.2% (above the CNB's ~1.7%), HU 2.7%, RO 2.99%; UST10 1.20%; Trump acquitted.

## Timing judgements
- Morning tables: the R-morning table is a levels-only source for R (EU/UK/CEE rows = C closes, matching PAP's own C-evening quotes, e.g. Bund -0.54% on 28 Jan); it is a fact in the window it falls in (28 Jan table = fact in R0129; 15 Feb table = fact in R0216, file 2). The table header date is the table date, not a close stamp, so stamp_EU/stamp_US are null. US/JP rows are live Asia quotes; their 1D column is the previous close. The UK2 row looks stale on several days (-0.03% from 5 to 11 Feb); flagged, kept as printed.
- Pre-announced events at the official time (Warsaw): BoE 13:00, CNB 14:30 (calendar time), Eurostat 11:00, Destatis flash 14:00, US data 14:30, Fed 20:00, RBA 04:30, Riksbank 09:30, ONS 08:00, KSH 08:30, CZSO 09:00, INS 08:00 (09:00 local). Otherwise the PAP item time.
- Weekend items (30-31 Jan, 6-7 Feb, 13-14 Feb) folded into the first weekend item (Sunday PAP digest) or the following item.
- Conservative placement where my sources' first mention is later than the event: Democrats' vote to open the budget-resolution debate (Tue 2 Feb) sits at PAP 3 Feb 16:38 (R0204); Mattarella's summons of Draghi (Tue evening) at PAP 3 Feb 09:48 (R0204); Yellen's Sunday interviews (7 Feb) at PAP 8 Feb 08:44 (R0209); Draghi's swearing-in (Sat 13 Feb) at PAP 15 Feb 10:28 (R0216, file 2) - no in-window PAP item names it.
- The FOMC decision (27 Jan 20:00) is pre-window for the seed; it is carried in cb_decisions and summarised in the first R0129 fact via PAP's 28 Jan items.

## Pricing objects
- No dated futures/OIS quote exists in the window sources (no TE in 2021; PAP gives no probabilities). fed_pricing_by_R therefore uses dated proxies: Treasury UST2 close and 5Y breakeven (nominal - TIPS) at C, plus PAP commentary (December dots: first hikes 2024; Aberdeen 11 Feb; PAP FX/FI 16-17 Feb "investors discount US hikes"). ecb_pricing uses Schatz/Bund closes from the PAP table; boe_pricing uses gilt 2Y/10Y closes (PAP table) and BoE par yields. Each label names its date. Treat them as proxies, not probabilities.
- A Reuters piece (11 Jan, pre-window) had eurodollars pricing >1 hike by Sept 2023; an investing.com/Reuters analysis dated 26 Feb 00:19 (post-window) was found and NOT used.

## Caveats / gaps
- Germany January CPI 1.0% (national) is from Destatis; PAP's in-window item gives HICP 1.6% only.
- US core PCE 1.5% (December) is from BEA; PAP gives the headline only.
- Hungary core CPI for January: first seen in window sources in the MNB 23 Feb release (file 2 row); part-1 row has core null.
- Pre-window release dates not re-read: CNB 16 Dec decision time, NBR 15 Jan time (both day-end upper bounds), KSH/INS December CPI dates.
- France/Spain/Italy January flash CPI not in the PAP subset (PAP 1 Feb notes a Spanish surprise); not filed. No figures for EZ/US PMIs beyond those cited. RBA's QE extension (2 Feb) not in the PAP item, not filed.
- CNB "three hikes in 2021" is Reuters' reading of the forecast (search summary), the CNB statement says rates rise gradually from mid-year.
- Poland-specific items (MPC 3 Feb, NBP, CHF loans, MoF) are for the plfacts files and not filed here.

## Validation
scripts/validate.py against _inputs/2026-11/research/facts_global_1.json: top-level keys/order identical; row keys/order/types identical (None allowed where the template has None); every fact and fed_pricing row has published inside its R window (calendar_2021.json); every PAP src path exists in the listing; digest <= 450 chars (max 416), glob <= 60 with a leading space (max 52). Result: OK for both files.
