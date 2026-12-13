# Global PIT facts 29 Dec 2020 - 14 Jan 2021 (January 2021 part 1, plus the R1230 entry report): working notes
Windows (Warsaw publication time, CET = UTC+1 throughout; US 08:30 ET releases = 14:30 Warsaw, 10:00 ET = 16:00): R1230 = 29 Dec (+ baseline = everything before); R0104 = 30 Dec-3 Jan (31 Dec and 1 Jan no Polish session); R0105 = 4 Jan; R0107 = 5-6 Jan (6 Jan Polish holiday); R0108 = 7 Jan; R0111 = 8-10 Jan; R0112 = 11 Jan; R0113 = 12 Jan; R0114 = 13 Jan; R0115 = 14 Jan.
Output: facts.json (84 facts incl. 11 morning-table facts, 6 fed_pricing rows, 8 cb_decisions, 17 cpi rows, 13 yield tables, plus the extra key `baseline`), built by build/make_json.py from dl/te.tsv and dl/ytab.json; checked by scripts/validate.py.
- facts / fed_pricing / cb_decisions / cpi rows: same keys, order and types as 2026-11 facts_global_1.json. Topics as in 2026 (geopolitics, markets, sovereign, Fed, ECB, BoE, US data, EZ data, CNB, MNB, NBR, other CB).
- fed_pricing_by_R, ecb_pricing, boe_pricing, digest (<= 450 chars, max 347), glob (<= 60, leading space): dicts keyed by the 10 R dates.
- cb_decisions: only carried pre-window decisions (no Fed/ECB/BoE/CNB/MNB/NBR/BoJ decision fell in 29 Dec-14 Jan): Fed 16 Dec (10-0), ECB 10 Dec, BoE 17 Dec (9-0), CNB 17 Dec (7-0), MNB 15 Dec, NBR 12 Nov 2020, BoJ 18 Dec (8-1), PBoC LPR 21 Dec. NBR's 15 Jan cut is in the sibling (global2) window.
- cpi: previous prints (pre-window) for EA, US, UK, JP, CZ, HU, RO; in-window: ES flash (30 Dec), FR and DE flash (6 Jan), EA and IT flash (7 Jan), CN (11 Jan), CZ and US (13 Jan), RO and HU (14 Jan).
- `baseline` (Task A; not in the 2026 template, appended as the last key): as_of; central_banks (7 rows: policy rate, last decision with vote/measures, next meeting); cpi (pointer to the pre-window cpi rows); market_pricing (Fed/ECB/BoE, with sources); core_yields (UST10, Bund10, others, from the 29 Dec PAP table); macro (6 dated items: COVID second wave/new variant and vaccine approvals, Brexit deal, US $900bn package, US election/Georgia runoffs, oil/OPEC+, FX). All baseline items are published by 29 Dec 23:59 (validated).
- Next meetings checked against 2021-master/calendar_2021.json: FOMC 26-27 Jan, ECB 21 Jan, BoE 4 Feb, CNB 4 Feb, MNB 26 Jan (all match). NBR and BoJ are not in the calendar file: NBR kept its calendar suspended (first 2021 slot had been 8 Jan, profit.ro); BoJ 20-21 Jan (TE 14 Jan: "next week").

## Big picture (as sourced, no hindsight)
Going in (by 29 Dec): Fed at 0-0.25% with outcome-based QE guidance and dots flat through 2023; ECB topped up PEPP to EUR1.85tn (to March 2022); BoE on hold at 0.1% with negative rates debated (TE expected -0.1% in 2021); CNB 0.25%, MNB 0.60%, NBR 1.50%; EA HICP -0.3% (core 0.2%), US CPI 1.2% (core 1.6%), UK 0.3%, CZ 2.7%, HU 2.7%, RO 2.1%. COVID second wave with a new UK variant; vaccinations under way in the US, UK and (since 27 Dec) the EU; Brexit trade deal on 24 Dec; $900bn US package signed 27 Dec; Georgia runoffs 5 Jan; Brent ~$51; UST10 0.94%, Bund -0.57%.
- 29 Dec: UK record cases; McConnell blocks $2,000 checks; DAX/FTSE highs; table UST10 0.94%.
- 30 Dec-3 Jan: UK approves AstraZeneca and ratifies the Brexit deal; dollar index 32-month low; Wall St ends 2020 at records; China PMI 51.9; Brent ~$51 into OPEC+.
- 4 Jan: strong PMIs; Scotland lockdown, Johnson's England lockdown (21:00); OPEC+ talks unfinished; Bostic: QE could be trimmed in 2021; NBR keeps calendar suspended.
- 5-6 Jan: Democrats win both Georgia seats; UST10 >1%; OPEC+ rollover with a Saudi 1m b/d cut (WTI >$50); ISM 60.7; Capitol stormed; FOMC minutes; Moderna approved in the EU.
- 7 Jan: Biden certified; EZ flash HICP -0.3%; BoE sub-zero cut priced from May; Hebei outbreak.
- 8-10 Jan: payrolls -140k; Biden "trillions"; Brent >$56; Mester dovish.
- 11 Jan: UST10 1.13%, eurodollars price >1 hike by Sep 2023 (Reuters); Tenreyro on negative rates; impeachment article.
- 12 Jan: taper talk (Kaplan, Bostic), UST10 peak 1.187%; Bailey against negative rates; Brent >$57.
- 13 Jan: strong 10Y auction; Fed pushback (Bullard, Rosengren); US CPI 1.4%/core 1.6%; Lagarde, Villeroy; CZ CPI 2.3%; Italian political crisis.
- 14 Jan: Trump impeached; Powell: no taper soon; claims 965k; ECB accounts; BoE pricing pushed to June; HU 2.7%, RO 2.1%; Biden's $1.9tn plan (TE 23:49).

## Access (as of 8 Dec 2026)
- **Trading Economics**: IDs 133000-136250 (8 Dec 2020 11:13 - 19 Jan 2021 00:41 Warsaw) fetched with no gaps (scripts/tefetch.py, 8 threads; 3,147 pages with content, 103 genuine 404s re-checked). datePublished is UTC (checked against US 09:45/10:00 ET release items) and converted to Warsaw (+1h). Unlike 2026 there is **no re-versioning**: datePublished is monotonic over the whole range, so publication time = datePublished.
- **strefainwestorow.pl (PAP Biznes)**: listing pages 3436-3491 (10 Dec - 19 Jan; 1,648 items in dl/sil_all.tsv). The site was slow and the proxy dropped many connections; 117 articles fetched (priority: all "Rentowności obligacji wybranych państw" tables 11 Dec-15 Jan, the three "TYDZIEŃ NA RYNKACH" week-aheads, part of the "DZIEŃ NA RYNKACH" pieces). The 14 Jan table is missing from the listing (listing pages 3440/3443 failed repeatedly) but was fetched by its slug. Article time = `<time>` tags (date + HH:MM).
- **Official/other**: federalreserve.gov (16 Dec statement and vote), bls.gov (December CPI release, to fix core y/y), gov.uk (PM address 4 Jan 20:00 GMT), Investing.com/Reuters (Bostic 4 Jan), lincolndailynews.com archive of Reuters (11 Jan eurodollar story), profit.ro (NBR calendar; HTTP 403 - read via search snippet only), CNB minutes record (7-0 vote, via search result summary). bnr.ro pages returned only navigation through WebFetch.
- Scripts: scripts/ (te1.sh, tefetch.py, teretry.py, sil.py, getart.sh, ext.py, ytab.py, dos.py, dw.py, heads.py, ids.py, validate.py); per-window TE dossiers dl/dos/te_*.txt.

## Yield tables (PAP/Bloomberg "Rentowności obligacji wybranych państw")
The 2021 PAP table exists daily on strefainwestorow.pl (same 6 columns as 2026: current/1D/5D/1M/3M/12M; PL, HU, CZ, TR, IE, IT, PT, ES, DE, FR, UK, JP, US, 2/5/10Y). The header carries only the publication date (no close stamps), so stamp_EU/stamp_US are null. EU/CEE "current" values are previous-day closes: they equal the next table's 1D column in every pair except UK/HU on 31 Dec->4 Jan (UK half-day) and around the 6 Jan table (published 13:18 on the Polish holiday with intraday values). US and JP rows are live (they do not match the next 1D). 13 tables kept (29 Dec-15 Jan); each is "levels only" for its own R and a fact in the window it falls in (29 Dec table = R1229 levels, fact in R1230; 15 Jan table = R0115 levels, not a fact). PL rows are not stored (template keys kept); they are in dl/ytab.json if needed.

## Timing judgements
- Release times: US data 14:30 (BLS/DoL), ISM 16:00, Eurostat 11:00, Destatis CPI flash 14:00, CZSO 09:00, FOMC minutes 20:00, ECB accounts 13:30, ECB decision 13:45, BoE 13:00, CNB 14:30, MNB 14:00. Where not known (KSH, INS, BoJ, NBR, PBoC, Istat in one case) the TE time is used and called an upper bound.
- England lockdown: placed at the PM's address (4 Jan 20:00 GMT = 21:00 Warsaw, gov.uk) in R0105; TE's first item is 5 Jan 02:25.
- Bostic (4 Jan): Investing.com stamp "4:35 PM" read as ET (22:35 Warsaw) = upper bound; PAP's calendar had the speech at 16:00 Warsaw. Either way in R0105.
- Georgia: Warnock's win in TE 6 Jan 10:35, both seats/Senate control in TE 6 Jan 23:26 - both R0107. Biden certification first in TE 7 Jan 07:29 ("on track") / 10:25 ("certified") - R0108.
- Kaplan/Bostic (spoke Monday 11 Jan US time) first seen in TE 12 Jan 06:48 - R0113; Bullard/Rosengren (Tuesday) first seen TE 13 Jan 09:36 - R0114; Clarida first seen TE 11 Jan 04:37 - R0112.
- Trump's second impeachment (House vote Wednesday 13 Jan, US afternoon) is filed at its first in-sample mention, TE 14 Jan 08:02 (R0115); TE 13 Jan 21:01 already says "impeached twice" before the vote time and was not used for it. The 25th-Amendment vote is in TE 13 Jan 09:18 (R0114).
- Biden's $1.9tn plan: TE 14 Jan 23:49 (details released before the formal speech, which was after the cut-off) - R0115.
- NBR calendar suspension: profit.ro says the measure was published on 4 Jan; placed in R0105 at 23:59 (upper bound) - flagged.
- Reuters 11 Jan eurodollar story: page date only (archive), placed at 11 Jan 23:59 (upper bound) in R0112.

## Caveats / conflicts
- **US December core CPI**: TE (13 Jan 14:32) writes core +1.4% y/y; BLS says 1.6%. cpi row uses 1.6% (BLS) and says so.
- **TE "Germany 10Y all-time low -3.437%"** (31 Dec 08:30) is an obvious data glitch; ignored. The 29-31 Dec PAP tables show Bund 10Y -0.57%.
- **UST10 crossing 1%**: TE 6 Jan 11:52 ("first time since March") vs TE 6 Jan 02:25 (four-week high 0.983%); CNBC dates the first 1% print to the night of 5/6 Jan (US evening). Filed in R0107 either way.
- **US claims (31 Dec) consensus**: 833k (TE) vs 828k (TE close wrap) vs 835k (PAP title).
- **Germany lockdown extension**: TE 4 Jan 17:49 says federal and state authorities "agreed" to extend to 31 Jan; TE 5 Jan items still say "expected to announce". Wording kept cautious.
- **BoE pricing**: TE 7 Jan says markets moved the first sub-zero cut to May "compared with an August estimate made last month"; the baseline BoE line uses TE 17 Dec ("cut to -0.1% next year") as the dated pre-window source.
- **NBR corridor (1.00%/2.00%)** inferred from TE's 15 Jan report of the cut to 0.75%/1.75% (a later page read only for the pre-existing levels); not re-verified on bnr.ro.
- **HU November CPI (2.7%)**: released 8 Dec, before the TE range fetched; value taken from TE 14 Jan ("same as in the previous month"), time = usual KSH slot, not verified.
- TE's Brent items sometimes name the wrong weekday (e.g. "on Thursday" in a Tuesday item); levels used, weekday ignored.

## Gaps
- **Fed funds futures / ECB / BoE market pricing before 11 Jan**: no dated quote found in TE or the PAP items fetched; fed_pricing_by_R and ecb_pricing say "no quote" and fall back on guidance and yields. ECB pricing has no market quote in any window.
- **MNB and CNB comments** in the windows: none found in TE; PAP CEE items not fetched (slow site). CNB/MNB facts are limited to CPI prints.
- **Core CPI** for UK, CZ, HU, RO not in the sources used (null). DE/FR/IT/ES November finals not filed (only the in-window December flashes).
- ECB, MNB, NBR votes not published; BoJ dissenter not named in the source.
- Japan's 7 Jan state of emergency (Tokyo area) not filed separately (only Kuroda's 14 Jan reference to the expansion); US-China items limited to TE wraps.
- PAP "DZIEŃ NA RYNKACH" and "KORONAWIRUS" digests were only partly fetched and not used as sources; facts rely on TE plus the PAP tables and week-aheads.

## Validation
scripts/validate.py against 2026-11 facts_global_1.json: top-level keys and order identical (plus `baseline` appended); row key order and types identical for facts, fed_pricing, cb_decisions (vote str|null), cpi (core float|null) and yield_tables; dict sections keyed by the same 10 R dates; ASCII only; facts sorted; every fact/FP published inside its labelled window; carried CB/CPI rows published by 14 Jan; baseline macro items published by 29 Dec 23:59. 0 errors. Warnings: extra key `baseline`; one fed_pricing text (256 chars) longer than the template's max (245).
