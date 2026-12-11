# Global PIT facts 14-30 Jan 2022 (January part 2, R 17-31 Jan): working notes (agent global2)
Windows (Warsaw publication time, CET throughout; New York = Warsaw - 6h): R0117 = 14-16 Jan; R0118 = 17 Jan (US MLK holiday); R0119 = 18 Jan; R0120 = 19 Jan; R0121 = 20 Jan; R0124 = 21-23 Jan; R0125 = 24 Jan; R0126 = 25 Jan; R0127 = 26 Jan (FOMC 20:00, Powell 20:30); R0128 = 27 Jan; R0131 = 28-30 Jan.
Output: facts.json (102 facts incl. 11 morning-table facts, 11 fed_pricing rows, 17 cb_decisions, 8 cpi rows, 11 per-R fed_pricing_by_R/ecb_pricing/boe_pricing/digest/glob entries, 11 yield tables). Built by scripts/build.py from dl/arts.json (PAP Biznes via strefainwestorow.pl), dl/psl (Pound Sterling Live), dl/off (official), dl/data (closes) and dl/tabs.json (PAP/Bloomberg yield tables). Checked by scripts/validate.py.
- Schema = 2021-12 facts_global_2.json (which, unlike the older note says, has `yield_tables`): top-level keys/order, row keys/order and value types identical; dict sections keyed by the 11 R dates. validate.py: 0 errors. digest max 349 chars (<=450, each starts with the window dates), glob max 56 (leading space), max fact text 325. ASCII only; facts sorted by published; every fact/fed_pricing row inside its labelled window; in-window CB/CPI rows published by 30 Jan. Only later dates mentioned are scheduled events (BoE/ECB/CNB 3 Feb, NBR 9 Feb).
- Topics: markets 25, Fed 19, geopolitics 17, sovereign 13, BoE 7, ECB 6, other CB 4, US data 3, EZ data 3, MNB 3, UK data 2. Per window 7-11.

## Big picture (as sourced, no hindsight)
Going in: Fed 0-0.25%, purchases end March, Brainard (13 Jan) open to a March hike, 3-4 hikes priced; US Dec CPI 7.0%/5.5% (12 Jan); ECB DFR -0.50% with 2022 hike "very unlikely"; BoE 0.25% (8-1, 16 Dec); MNB base 2.40%, 1W deposit 4.00%; CNB 3.75%; NBR 2.00% (10 Jan).
- 14-16 Jan: Fed hawks weigh; US retail sales -1.9%, IP -0.1%, Michigan 68.8; UK Nov GDP +0.9%; UST10 1.78%; Brent ~$85; BoK +25bp; RO Dec CPI 8.19%; CNN pretext-plot report, Lavrov "red line", EU gas up.
- 17 Jan: US holiday; China Q4 GDP 4.0%, PBoC MLF cut; four Fed hikes "in the price" (ANZ).
- 18 Jan: UST2 >1%, UST10 1.87%; S&P -1.8%; Brent 7-year high; BoJ hold.
- 19 Jan: UK CPI 5.4%/core 4.2%, Bailey ready to act, Feb hike ~90%; DE CPI 5.3% final; Bund 10Y >0 first since 2019; UST10 1.91% intraday.
- 20 Jan: EZ HICP 5.0%/core 2.6%; ECB account ("higher for longer" not ruled out); PBoC LPR 3.70%; Norges hold; MNB 1W 4.00%; Biden "minor incursion".
- 21-23 Jan: Nasdaq worst week since 2020; Blinken-Lavrov Geneva; Lagarde (France Inter 20 Jan) no hike implied before 2024; BoE 90%, Mann hawkish; weekend UK/US claim on a Kremlin-friendly leader plan.
- 24 Jan: US embassy families ordered out (23 Jan); Europe -4%; Wall St intraday reversal (S&P +0.3%); March hike + four 2022 hikes fully priced.
- 25 Jan: MNB +50bp to 2.90%; IMF 2022 growth 4.4%; 8,500 US troops on alert; DB sees ECB hikes from Dec 2022.
- 26 Jan: FOMC hold, "soon be appropriate" to hike, QE ends early March, balance-sheet principles; Powell "of a mind" to hike in March; Brent $90; BoC hold; US written reply to Russia.
- 27 Jan: five Fed hikes priced; US Q4 GDP 6.9% saar; MNB 1W 4.30%; SARB 4.00%; Lavrov: no answer on main question.
- 28-30 Jan: US PCE 5.8%; DE Q4 GDP -0.7% q/q; S&P +2.4% Friday; US seeks UNSC meeting; Stoltenberg: no NATO combat troops to Ukraine.

## Access (as of 10 Dec 2026)
- **Trading Economics: BLOCKED** (HTTP 403 from CloudFront for every news ID; not a proxy denial). Unlike December, no TE item is cited. The main dated source is therefore PAP Biznes.
- **strefainwestorow.pl (PAP Biznes)**: listing pages 2774-2803 (dl/list; 2800 = 14-17 Jan, 2778 = 28-31 Jan; numbering drifts as the site adds articles). The listing only shows part of the PAP output (~40-60 items/day; e.g. the European gas-price item of 14 Jan quoted in the evening summary is not listed). 265 articles downloaded (dl/art, parsed to dl/arts.json): DZIEN NA RYNKACH, DZIEN NA FX/FI, oil, evening "Skrot wiadomosci", week-ahead, Europe close tables and all 12 yield tables 14-31 Jan. Times = article time on the page (exact).
- **Pound Sterling Live**: IDs 16405-16498 (dl/psl, idx.txt; 14 Jan = 16418, 30 Jan = 16484). JSON-LD datePublished is UTC (+1h used). Several pages carry a later dateModified (16418, 16428, 16432, 16434, 16436, 16437, 16439 modified 21 Jan, 16443, 16450, 16461, 16465, 16471, 16477); used values are consistent with publication-day context but flagged here.
- **Official**: FOMC statement and balance-sheet principles 26 Jan (federalreserve.gov, 2:00 pm EST); MNB 25 Jan press release; Eurostat 20 Jan PDF (CreationDate 19 Jan 14:57 UTC = prepared before release; release 11:00 CET used); Destatis 19 Jan; ONS December CPI bulletin (19 Jan); ECB account of 15-16 Dec (published 20 Jan, read via WebFetch, 13:30 used). INS Romania unreachable (tunnel closed); RO 8.19% from BNR/secondary sources (INS headline 8.2%). BBJ pages returned empty (MNB weekly tender levels via PAP + BBJ search snippets).
- **Closes**: US Treasury par yield CSV (dl/data/ust2022.csv), MoF Japan jgbcme_all.csv; European/CZ/HU closes from PAP/Bloomberg tables.

## Yield tables (closes dated C only)
Keyed "DD.MM.YYYY close" for C = 14, 17-21, 24-28 Jan (global1 style), one per R. DE/FR/IT/ES/UK/CZ/HU = current column of the PAP/Bloomberg table published the next Warsaw morning (= European close of C; Bloomberg benchmarks, not Bundesbank Svensson), US2/US10 = Treasury CMT dated C, JP2/JP10 = MoF Japan Tokyo close of C. **17 Jan: US market holiday, US rows = 14 Jan CMT (stale), stamp_US "14.01.2022"**. The morning tables themselves are also facts in their publication window ("10Y closes ..."), with PL10/TR10 quoted; the 31 Jan table only feeds the 28 Jan close row. The PAP "Live" UST/JGB values in table facts are at table time.

## Timing judgements
- FOMC 2:00 pm EST = 20:00 Warsaw -> R0127; Powell press conference 20:30 (PAP 22:10 used for quotes).
- MNB 1W tenders (20 Jan unchanged 4.00%, 27 Jan +30bp to 4.30%): stamped with the PAP evening summaries (18:39, 18:29), upper bounds; BBJ confirms the 4.0 -> 4.3% levels (time not retrieved).
- MNB 25 Jan: 14:00 (scheduled release). BoC 26 Jan: 16:00 scheduled, PSL 17:47. SARB/BoK/BoJ/PBoC/Norges: source times, upper bounds.
- UK CPI: ONS 07:00 UK = 08:00 CET; Destatis 08:00; Eurostat 11:00; US data 14:30.
- Biden's "minor incursion" remark (press conference 19 Jan, ~16:00 ET = 22:00 Warsaw) is first dated in my sources by PAP 20 Jan 18:39 -> R0121 window; it may belong to R0120 (window 19 Jan). Flag.
- Lagarde's France Inter interview (Thursday 20 Jan morning) first appears in PSL 21 Jan 15:14 -> R0124 window; could have been placed in R0121 with a direct source. Flag.
- UK/US claims of a Russian plan to install a friendly leader (UK FCDO statement Saturday 22 Jan evening) first in the PAP weekend summary 23 Jan 20:42 -> R0124 (same window either way).
- US written reply to Russia (delivered 26 Jan evening) first in PAP 27 Jan 11:39 -> R0128 (Blinken spoke on the evening of 26 Jan US time; whether before 23:59 Warsaw not established, so kept out of R0127).
- Combined facts are stamped with the source article time (latest item used).

## Caveats / conflicts
- **Fed pricing** numbers are strategist/press statements, not CME FedWatch: four hikes (PSL 14-17 Jan, PAP 24 Jan, TD, CA CIB), March 25bp "fully priced" (24-25 Jan), five hikes after the FOMC (PAP 27-28 Jan, Millennium "FRA"), PSL 28 Jan "fourth hike >100%". These measure slightly different things.
- **ECB pricing**: no quantified market pricing; only Julius Baer (24 Jan) "markets started to price a first euro-area hike this year", DB call, Lagarde/Lane/de Guindos remarks, ECB account.
- **BoE pricing**: ~90% for 3 Feb (PSL 19 and 21 Jan), "Bank Rate to 1.25%"/four hikes (PSL 21, 26 Jan), "25bp + three more" (27-28 Jan).
- PAP week-ahead (17 Jan) misdated the FOMC as 24-25 Jan and a 20 Jan FX/FI item as 26-27 Jan; the Fed calendar (25-26 Jan, statement 26 Jan 20:00) is used.
- PBoC 17 Jan: PAP gives the 10bp cut; the 2.85% MLF level in cb_decisions is not in the cited item (noted in the row).
- Pre-window CPI rows: US Dec (BLS archive URL), CZ Dec 6.6% (CZSO URL) were not re-fetched here - verify against global1; HU 7.4%/core 6.4% from the MNB 25 Jan release. NBR 10 Jan row from bnr.ro (time not established, 14:00 placeholder).
- Brent levels are PAP intraday futures quotes; no settlements or EIA spot used. TTF: no numeric gas price found in window sources (only qualitative "gas prices rose sharply" 14 Jan; ABN Amro, Goldman outlooks).
- 24 Jan Wall St: PAP close (S&P +0.28%) after a steep intraday fall; intraday low not quantified in the cited items.

## Gaps
- No TE coverage (blocked); no CME FedWatch/SONIA/ESTR quotes with timestamps.
- CNB and NBR: no in-window commentary found (CNB board meeting 3 Feb; NBR minutes of 10 Jan meeting date not established). CZ/HU/RO had no CPI print in the windows except RO (14 Jan).
- No Japan CPI (21 Jan), Canada CPI (19 Jan), Australia Q4 CPI (25 Jan), Spain January flash CPI (28 Jan) rows: not found in downloaded PAP items.
- Flash PMIs (24 Jan) only via PSL title; not filed.
- Omicron covered only qualitatively (PAP weekly COVID review 17 Jan, BA.2 23 Jan); not separate facts.
