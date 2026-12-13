# Global PIT facts, baseline to 30 Mar 2021 + windows of the 20 April 2021 reports (session M04): working notes
Windows (Warsaw publication time; CEST throughout, US-Warsaw gap 6h, so US 08:30 ET = 14:30 Warsaw, FOMC 14:00 ET = 20:00): R0331 (seed) = 30 Mar; R0401 = 31 Mar; R0406 = 1-5 Apr (Good Friday, Easter Monday); R0407 = 6 Apr; R0408 = 7 Apr; R0409 = 8 Apr; R0412 = 9-11 Apr; R0413 = 12 Apr; R0414 = 13 Apr; R0415 = 14 Apr; R0416 = 15 Apr; R0419 = 16-18 Apr; R0420 = 19 Apr; R0421 = 20 Apr; R0422 = 21 Apr; R0423 = 22 Apr; R0426 = 23-25 Apr; R0427 = 26 Apr; R0428 = 27 Apr; R0429 = 28 Apr; R0430 = 29 Apr.
Output: facts_global.json (124 facts, 3 fed_pricing rows, 16 cb_decisions, 15 cpi rows, 23 yield tables, 21-key by-R dicts, plus a top-level `baseline` object), built by scripts/build.py from scripts/d_base.py (baseline), d_w1.py (R0331-R0409) and d_w2.py (R0412-R0430).
- Schema mirrors 2026-11 facts_global_1.json: same top-level keys and key order (plus `baseline`), same item keys/types for facts, fed_pricing, cb_decisions, cpi, yield_tables (DE2...US10, stamp_EU, stamp_US, use); digests <= 450 chars (max 385), glob <= 60 chars with leading space (max 53). Checked programmatically (key sets, types, every fact/pricing row published inside its window and before R).
- 2021 deviations: topic set adds "covid" and "commodities"; the time basis is written inside `text` in brackets (as in 2026); `baseline` (as_of, core_policy rows for Euro area/US/UK/Czechia/Hungary/Romania in the F0 core_policy format, core_cpi, fed, ecb, boe, cee_other_cb, markets, us_fiscal, risk_events, covid, next_dates) is new.

## Big picture (as sourced, no hindsight)
Baseline (to 30 Mar): Fed 0-0.25%, QE $120bn/month; 17 Mar SEP: GDP 6.5%, PCE 2.4%, median dot flat through 2023 (4 see 2022, 7 of 18 by 2023); Powell: no hike in sight, inflation rise transitory; PAP (22 Mar): markets price the first hike earlier than the Fed signals. ECB DFR -0.50%, PEPP EUR1.85tn with a 'significantly higher pace' in Q2 (11 Mar). BoE 0.10% (18 Mar, 9-0). CNB 0.25% (24 Mar), MNB 0.60% (23 Mar), NBR 1.25% (15 Mar). CBRT +200bp to 19% then Agbal fired (20 Mar), lira -10%. Q1 sell-off: UST10 0.92% -> 1.74% (14-month high 1.76% on 30 Mar), Bund -0.57% -> ~-0.29%. $1.9tn ARP signed 11 Mar; Biden infrastructure plan due 31 Mar; Archegos (Credit Suisse), Suez blockade 23-29 Mar; Europe's third wave and AZ clot worries.
April: EZ flash HICP 1.3% (31 Mar); Biden $2.25tn plan (published to us 1 Apr); ISM 64.7, payrolls +916k, ISM services record; UST10 drifted from ~1.74% to 1.53-1.56% (21-22 Apr) despite US CPI 2.6% (13 Apr) and retail sales +9.8% (15 Apr), then back to 1.66-1.68% on 29 Apr (GDP 6.4%, ESI 110.3). FOMC minutes (7 Apr) and Powell (8, 11, 14 Apr): no taper soon, taper well before hikes. ECB held 22 Apr (taper "premature"); Knot (Q3 PEPP phase-out) and "some members" (Santander 28 Apr). MNB held 27 Apr, QE envelope +HUF1tn. FOMC held 28 Apr, no taper talk. J&J pause 13-23 Apr. Russia-Ukraine build-up from early April, US sanctions (15 Apr; first dated mention 16 Apr 06:01), Czech-Russian expulsions (17-18 Apr), troops' return to bases announced 22-23 Apr. Biden capital-gains tax report (22 Apr evening), $1.8tn families plan (28 Apr evening US).

## Access (as of 8 Dec 2026)
- strefainwestorow.pl listing pages 3255-3345 (12 Mar-2 May 2021; dl/all.tsv, 2,728 items). Article downloads were very slow (server shared with other agents, ~25 s per request): 391 own files plus pl1/pl2 copies read in place (read-only). Used: "DZIEN NA RYNKACH" (evening pieces), "Skrot wiadomosci" evening digests, "TYDZIEN NA RYNKACH", oil, data flashes, "Rentownosci obligacji wybranych panstw" (exists in 2021, ~07:30 daily).
- Santander Bank Polska Codziennik PDFs (erste.pl archive, 15 Mar-30 Apr; url time = upload time): left-column text (pdftotext -W 385) and the release calendar (scripts/cal.py -> work/cal.txt: time, country, consensus, actual, previous).
- Official: federalreserve.gov (17 Mar, 28 Apr statements, 7 Apr minutes, SEP), ecb.europa.eu (11 Mar, 22 Apr), bankofengland.co.uk (18 Mar), ONS March CPI bulletin, US Treasury daily par yields and Bundesbank BBSIS (cross-check of C closes only). BLS returned 403; MNB press-release URLs 404; BNR page unusable; Trading Economics 2021 news IDs not reachable (old IDs return 404), so no TE items.
- Scripts: scripts/ (mklist.py, ext.py, dossier.py, skrot.py, tab.py, cal.py, mkdos.sh, build.py); per-window dossiers dl/dos_*.txt, work/skrot_all.txt.

## Timing judgements
- Morning tables: each R-morning PAP/Bloomberg table = levels for that R (EU rows = previous close, unstamped; US/JP live) and a fact in the next window; the 30 Mar table is baseline context; the 2 Apr (Good Friday) table is a fact in R0406; 30 Apr table = levels only.
- Santander daily published on day D (08:40-09:30) sits in the window containing D; its content about D-1 is NOT back-dated.
- Pre-announced data/decisions are placed at the official release time (Warsaw): Eurostat 11:00, US 14:30/16:00, ECB 13:45, FOMC 20:00, MNB 14:00, CBRT 13:00 (14:00 Istanbul), CZSO/KSH 09:00, ONS 08:00; where only a later page gives the value (Santander calendar for EZ unemployment, HU/CZ CPI, Ifo, durables, Conference Board, MNB outcome) this is said in the text.
- Biden infrastructure plan: details first in our sources 1 Apr (Santander 09:22, PAP 14:44) -> R0406; on 31 Mar only "awaited".
- US sanctions on Russia (15 Apr): first dated mention PAP digest 16 Apr 06:01 -> R0419 (not R0416); flagged.
- Russian troop pullback (announced 22 Apr): first dated mention Santander 23 Apr 08:58 / PAP 23 Apr 18:40 -> R0426.
- Powell CBS interview aired 11 Apr US evening (= 12 Apr ~01:00 Warsaw) -> R0413. Biden's Congress speech 28 Apr US evening (~03:00 Warsaw 29 Apr) -> R0430.
- BoJ 27 Apr: placed at 05:00 (Tokyo morning estimate; first seen PAP 16:48).

## Caveats / conflicts
- ISM services March: PAP 63.4 (used), Santander calendar 63.7.
- UMich April prelim: PAP digest 86.5 (used) vs PAP evening piece 83.
- Payrolls: PAP gives February revised to +558k from +379k (used as sourced).
- UK CPI core and Feb core not extracted (null). Romania March CPI not captured. PBOC LPR level 3.85% not in the source (flagged in note).
- Fed pricing: no CME FedWatch/eurodollar probability quotes found in 2021 window sources; fed_pricing has only 3 qualitative rows; by-R texts say "no quote" and give UST10 context. No BoE pricing quotes at all. ECB pricing = qualitative (no hike priced; PEPP debate).
- CBR 23 Apr decision outcome not in window sources (only "expected +25bp", Santander 23 Apr). OPEC+ 1 Apr decision first seen in Santander 6 Apr (R0407 fact).
- German April flash HICP not read (CPI 2.0% from the Destatis release title); German government growth-forecast line in Santander 28 Apr garbled - not used.

## Gaps
- No Fed speeches read in full (Powell via PAP/Santander only); no ECB account text (PAP digest + Santander); no MNB/CNB statements read (Santander summaries).
- No exchange settlements for Brent/WTI (PAP quotes at article time); no gold/FX closes beyond PAP intraday levels; DXY only from PAP.
- Covid/geopolitics captured from PAP digests (evening) - weekend coverage thin; Putin's 21 Apr address not captured.
