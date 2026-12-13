# Global PIT facts 29 Apr - 30 May 2021 (session M05, agent "global"): working notes
Windows (Warsaw publication time, CEST throughout; New York -6h, London -1h): R0430 (seed) = 29 Apr; R0504 = 30 Apr-3 May (3 May Polish and UK holiday); R0505 = 4 May; R0506 = 5 May; R0507 = 6 May; R0510 = 7-9 May; R0511 = 10 May; R0512 = 11 May; R0513 = 12 May; R0514 = 13 May (Ascension); R0517 = 14-16 May; R0518 = 17 May; R0519 = 18 May; R0520 = 19 May; R0521 = 20 May; R0524 = 21-23 May; R0525 = 24 May (Whit Monday: DE/HU holiday); R0526 = 25 May; R0527 = 26 May; R0528 = 27 May; R0531 = 28-30 May.
Output: facts_global.json = 93 facts (23 of them PAP/Bloomberg morning tables), 12 fed_pricing rows, fed_pricing_by_R / ecb_pricing / boe_pricing / digest / glob for all 21 R, 21 cb_decisions, 28 cpi rows, 23 yield_tables (29 Apr - 31 May tables), plus an extra top-level key `baseline` (state at I = 29 Apr 23:59 for the entry seed). Built by scripts/make.py from scripts/data.py (+ scripts/baseline.json, dl/tabs.json); checked by scripts/validate.py.

## Schema
- Same as the 2026-11 facts_global_1.json: top-level keys in template order (facts, fed_pricing, fed_pricing_by_R, ecb_pricing, boe_pricing, cb_decisions, cpi, digest, glob, yield_tables) + `baseline` appended. Row key order and value types identical (vote str|null, core float|null). validate.py: 0 errors.
- `baseline`: {info_cutoff, note, core_policy{country: bank, rate, rate_disp, last, last_date, last_gist, last_published, next, stance, tone, pricing, src}, core_cpi{country: v, m, core, published, src}, markets_29Apr, next_releases}. core_policy/core_cpi follow the facts.json `core_policy`/`core_cpi` fields (extra keys last_date/last_gist/last_published/src/core/published added). Countries: Poland (minimal, defer to plfacts), Euro area, United States, United Kingdom, Czechia, Hungary, Romania.
- yield_tables: keyed by PAP table time "DD.MM.YYYY HH:MM", values = the table's current column; stamp_EU/stamp_US null (2021 tables carry no stamps); `use` says which R it gives levels for and in which window it is a fact. The 31 May table = levels only for R0531 (not a fact). The 3 May table (Polish holiday) is a fact in R0504 only.
- Facts that combine several same-day items are stamped with the latest item quoted (make.py re-stamps automatically; 44 re-stamps, all same-day).

## Big picture (as sourced, no hindsight)
Going in (baseline, sources dated by 29 Apr): Fed held 0-0.25% and $120bn/month on 28 Apr (11-0); Powell: not yet time to talk tapering, inflation rise transitory. ECB held DFR -0.50% on 22 Apr, PEPP EUR1.85trn at a higher Q2 pace, June review. BoE 0.1% / GBP895bn (18 Mar), MPC 6 May. CNB 0.25% (24 Mar), MNB 0.60% (27 Apr, Q2 CPI seen at 5%), BNR 1.25% (15 Mar). CPI: EA Mar 1.3% (core 0.9), US Mar 2.6% (core 1.6), UK Mar 0.7% (core 1.1), CZ 2.3, HU 3.7, RO 3.05, PL 3.2. Pricing: no futures quote; ING/mBank notes (PAP 28 Apr) see a first Fed hike in 2023 (risk Dec 2022), mBank: "the market increasingly prices hikes".
- 29 Apr: US Q1 GDP 6.4%, claims 553k; DE flash CPI 2.0%, ES 2.2%; Bund touched -0.20% (13-month high), UST10 1.68%; EUR/USD 1.2141; S&P record.
- 30 Apr-3 May: EZ Q1 -0.6% (double dip), EZ flash HICP 1.6% (core 0.8%); US PCE 2.3% (core 1.8%); ISM mfg 60.7 (65 expected); Yellen: Fed can handle inflation; ether >$3,000.
- 4-5 May: Yellen "rates may have to rise somewhat", walked back next day; Nasdaq -1.9%; ADP 742k, ISM services 62.7; BCB +75bp.
- 6 May: BoE hold, gilt target 8-1 (Haldane for GBP825bn), purchases slowed to GBP3.4bn/week (operational); 15bp priced by Sep 2022 (TE). CNB hold, open to 2021 hikes. Norges: hike likely H2.
- 7-9 May: payrolls 266k (978k expected), UR 6.1%; DXY worst week since November; Colonial Pipeline ransomware.
- 10-13 May: Lane: PEPP could still rise in June; Gaza escalation; CZ CPI 3.1%, HU 5.1%; US CPI 4.2% (core 3.0%), UST10 1.69%, Bund -0.10% (two-year high), gilt 0.9%; NBR hold 1.25%; Tesla drops bitcoin; Waller dovish.
- 14-18 May: ECB account (June PEPP reassessment); US retail sales flat, UMich 1Y expectations 4.6%; Virag: June MNB hike should be considered; Kaplan: taper talk 'healthy'; Brent >$70; DXY <90.
- 19-20 May: UK CPI 1.5%, EZ HICP 1.6% (core 0.7%); China bars crypto services, bitcoin briefly ~$30,000; FOMC minutes: taper discussion possible at upcoming meetings; Bund -0.074% intraday.
- 21-23 May: record flash PMIs (EZ 56.9, UK 62.0, US 68.1); Lagarde: too early to discuss PEPP exit; Brent $64.6; Gaza ceasefire in force; Ryanair diverted to Minsk.
- 24-27 May: Bund back to ~-0.2%; Brainard/Bostic/Bullard/Clarida: inflation temporary, Clarida and Quarles open to taper talk soon; MNB hold 0.60% with proactive-hike signal; RBNZ projects hikes from 2022; Panetta: no case to cut PEPP; Vlieghe: 2022 BoE hike could come sooner; DXY 89.54, EUR 1.226, gold $1,900.
- 28-30 May: US core PCE 3.1% (headline 3.6%); EZ ESI 114.5; FR May CPI 1.4%; Biden $6trn budget.

## Access (as of 8 Dec 2026)
- **Trading Economics** news IDs 142000-149099 (22 Mar - 8 Jun 2021) fetched via /united-states/interest-rate/news/<id> (any path resolves): 6,915 items, dl/te/te.jsonl, index dl/te/idx.json (datePublished UTC +2h = Warsaw; effective time = running maximum, used for windows). 2021 coverage: ~110-150 items per weekday, almost nothing at weekends. No ID re-versioning across days was seen in cited items.
- **strefainwestorow.pl** (PAP Biznes feed): listing pages 3186-3270 (?page=N; 26 Apr - 4 Jun 2021 as of 8 Dec 2026), 2,530 links (dl/sw/all.txt); 341 articles downloaded (dl/art, idx.tsv with page date/time): all 28 "Rentowności obligacji wybranych państw" tables 26 Apr - 31 May, every "Skrót wiadomości" digest incl. weekend ones, "Dzień na rynkach", "Tydzień na rynkach". The 2021 tables have the same layout as 2026 (current, 1D, 5D, 1M, 3M, 12M) but no row stamps. Parsed by scripts/tab.py into dl/tabs.json.
- **Official**: Fed statement 28 Apr (monetary20210428a) and FOMC minutes (fomcminutes20210428, released 19 May 14:00 ET = 20:00) read; BoE May MPS page and minutes PDF read (Haldane dissent, GBP3.4bn/week operational slowdown). CNB/MNB English pages not reachable at the guessed URLs (TE used). BNR: March decision (15 Mar, 1.25%, next 12 May) located via web search of bnr.ro (prid=19057), page not read.
- Market data cross-checks (values dated C only): US Treasury par-yield CSV 2021 (dl/ust2021.csv), ECB EUR/USD reference rates (dl/eurusd.csv), Bundesbank curve in SP/raw/core_*.json (estimated par curve, differs from the Bloomberg benchmark by a few bp - not used in facts).

## Timing judgements
- Official release times used where standard (CEST): Eurostat 11:00, Destatis 08:00 (final) / 14:00 (flash), INE 09:00, INSEE 08:45, Istat 10:00/11:00, ONS 08:00, CZSO 09:00, KSH 08:30, BLS/BEA/DOL 14:30, ISM 16:00, FOMC statement/minutes 20:00, BoE 13:00, CNB 14:30, MNB 14:00, Norges 10:00, ECB account 13:30. Otherwise TE time = upper bound (INS Romania, BNR, BCB, Banxico, BoK, BoJ, CBR).
- FOMC 28 Apr and Powell's presser: pre-window (R 29 Apr) -> baseline/cb_decisions; reaction items of 29 Apr are in R0430.
- Yellen: "rates may have to rise somewhat" (TE 4 May 18:35) -> R0505; her walk-back first in TE 5 May 02:04 -> R0506.
- Powell's 3 May remarks first seen TE 4 May 08:09 -> R0505. Lane (Le Monde) first TE 10 May 08:32 -> R0511.
- Kaplan/Clarida/Bostic (Monday 17 May US time): first in TE 18 May 09:44 -> R0519. Brainard/Bostic/Bullard/George (24 May US time): first 25 May (TE 02:06, PAP 08:36) -> R0526. Bailey's 24 May remarks: TE 25 May 08:35 -> R0526. Bailey's 18 May remarks: TE 19 May 08:53 -> R0520.
- Gaza ceasefire (announced Thursday 20 May evening): no 20 May window source mentions it; first dated mention PAP 21 May 19:16 -> R0524.
- Tesla bitcoin tweet (12 May ~22:06 UTC) first TE 13 May 08:47 -> R0514. Bitcoin Sunday low $31,107 (23 May) first TE 24 May 09:21 -> R0525.
- 1.469% UST10 low of 7 May is quoted only in a 10 May TE item -> used in no 7 May fact.
- PAP morning tables: each is a fact in its publication-day window and "levels" for the R of that morning (2026 convention).

## Caveats / conflicts
- **Fed/ECB/BoE pricing is thin**: no CME FedWatch, OIS or SONIA quotes were found in window sources (zero-rate regime; FedWatch was not quoted by TE/PAP). Labels are TE/PAP characterisations ("bets of tapering before year-end, hike in 2023", "hike as early as December 2022", "15bp by September 2022") with their dates; ECB labels describe the PEPP-pace debate rather than rate pricing.
- US April core CPI y/y 3.0% and UK core CPI (Mar 1.1%, Apr 1.3%) are not in the TE texts read; taken from the BLS/ONS releases of the same day (official values). Spain May flash CPI (28 May) and German May flash were not found in window sources.
- BoE March 2021 row: vote/QE details from the BoE schedule and standard figures, the March minutes were not re-read (flagged in the note).
- HU10 in the PAP tables jumps from ~2.8% to 3.08-3.22% from 14 May (benchmark change or genuine move, not verified); the 25 May table repeats the 24 May HU values (Hungarian holiday).
- The 13 May table (09:04) shows Bund -0.13% with a 1D of -0.12%; TE says -0.10% intraday on 13 May. Recorded as published.
- TE item 145473 calls Brent "Friday" on Thursday 29 Apr (TE wording slip); not used.
- Bundesbank estimated curve (core files) differs from Bloomberg benchmark levels (e.g. 13 May -0.11 vs -0.12/-0.13); not mixed into facts.

## Gaps
- No ECB, Fed, BoE speech texts read in full; no ECB speakers other than Lane, Lagarde, Panetta, Knot (PAP mention) captured; Schnabel/Weidmann/Villeroy not found in window sources.
- CNB vote split and MNB statement text not retrieved (TE only); BNR 12 May statement not read.
- Japan April CPI (21 May) and China data only partly covered; no cpi rows for Japan.
- No Odaily/crypto-native sources (crypto via TE/PAP only). No exchange settlements for Brent/gold.
- NBP items (5 May decision, Glapinski 6 May) are left to the Poland files.
