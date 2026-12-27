# Working notes: December 2026 curves, part 2 (R 14-18, 21-23 Dec; C 11, 14-18, 21, 22 Dec)
Output: curves.json in this folder, keyed by R (8 R). Same schema as 2026-11/research/curves_pap_2.json. Top-level key order: C, irs, fra, cds5y,
pl_bund_10y, eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src, irs_gap_note, [flags], pap_table, pap_close. No alt-edition key, no pap_extra.

**Schema check (schema.log; scripts/schema_check.py: strict key order of every dict per generalized path, row codes/order, leaf types per path):**
- (A) vs the November part-2 file: 0 key/order errors; **1 type difference: `eurpln_session.fixing` null in R 18 Dec** (Erste "#N/A Stale"), a type the
  November part-2 file never needed. Precedents: Aug R 27 (same "#N/A Stale" case) and Nov part 1 R 12 (null session leaves).
- (B) vs November part 1+2: **0 errors**; 37 notices = template paths absent here (the R 12 Nov alt edition `pap_table_1111_edition`, and `d1.y3`).
- (C) vs all May-November curves_pap_1/2 files (14 files): **0 errors**; 110 notices, all template paths absent here (alt editions, list-valued `stamp`, `d1.y3`).

**Builder replay (sim_builder.log): ALL OK.** scripts/sim_builder.py executes the builder's own code. It reads 2026-11/tools/build_specs_nov.py, takes the
segment between `pt = v['pap_table']` and `pols = sorted(`, and runs it unchanged per R. ERSTE = {}, DERIVED_SPREAD = {}, and J = SP/dec, so the US curve
comes from the coordinator's SP/dec/raw/core_C.json. The replay covers:
- edition pick (no alt key, so the R edition is used for every R)
- PLN rows only, live JP/US rows dropped, the after_C path (unused), and row_stamps ("not stamped" everywhere)
- the US Treasury date: = C for all 8 R. The core_C UST values equal my own Treasury CSV for every C (ustcheck.log).
- the irs header rebuilt from C = the printed header in every R, so no ERSTE special case is needed
- fra/cds5y/pl_bund_10y/pap_close types

Result: 8 R, 88 PLN rows, 264 row/tenor values reaching the spec close column = c_close.

build.py asserts every value it writes (843 checks, build.log). The whole pipeline was rerun offline from the downloads: curves.json byte-identical.
Optional keys used: `flags` (R 14, 15, 16, 17, 18, 21), row `note` (every row), `pap_close.note` (every R).

## Content-level summary
- **Erste: every R has its own R-dated daily. Its "Rynek stopy procentowej" and "Poprzednia sesja na rynku FX" headers both equal C.** Direct reads,
  nothing derived or reprinted.
  - **There is no 11 Dec daily** (archive group 12-2026 jumps from 10 to 14 Dec). The unlisted ids 169949-169961 were probed: Erste TFI reports, broker
    regulations and tariffs, an insurance PDF and transaction confirmations, no Codziennik.
  - So the 14 Dec daily's change columns (vs the unprinted 10 Dec levels) cannot be chained. Its 11.12 table is confirmed as 11 Dec data by the bond levels
    (see A), by the 11 Dec NBP fixing in its FX block, and by the 15 Dec daily's clean change columns.
  - All other transitions chain cleanly (stale.log).
  - **No daily after 23 Dec is in the archive yet (27 Dec), so the 22.12 table has no forward control.** Its own change columns match the 21/12 table.
- **Late Erste uploads on 4 R** (URL stamp / PDF CreationDate, CET): R 14 09:04:16 / 08:50:23; **R 16 09:10:34 / 09:09:23 (created after the open)**;
  R 17 09:05:27 / 08:41:44; **R 18 09:34:13 / 09:18:38 (created after the open)**. Flagged as in November part 2; values used.
- **R 18 Dec (17/12 table): FX fixing cells "#N/A Stale".** eurpln_session.fixing = null (NBP 245/A 4.4504 exists, not filled; Aug R 27 precedent). Flagged.
  - The render (render/p2_20261218_fx-2.png) shows "#N/A Stale" in both the EURPLN and USDPLN fixing cells.
- **Erste EUR/PLN close far below the PAP 16:30 quote:**
  - 17/12: 4.4537 vs 4.4611, -74 pips (R 18).
  - 18.12: 4.4269 vs 4.4383, -114 pips (R 21).
  - Both PAP closes are 16:30 quotes (the earliest of this set). Both Erste closes lie inside the session range, and the next-morning openings
    (4.4506 / 4.4313) sit below the PAP quotes.
  - Kept as published and flagged (Nov R 5 73 pips / Sep R 29 66 pips precedent).
- **PAP tables: every edition 30 Nov - 24 Dec is unstamped** (no stamp column; header = edition date). Rows were dated with the as-of model of the
  September/November notes (scripts/xcheck.py), with no override needed for JP/US.
  - JP and US are live in every R edition, including the Mondays (14 and 21 Dec). US R 22: current col = 1D col, but the 5D col is the 15 Dec close (not
    14 Dec), so the row is live; row note.
  - All R editions are published 06:37-07:43, before 09:00 of R. No after_C row, no alt edition.
- **TR 10Y array repeated** (PAP not refreshed; Nov R 10 precedent):
  - The 15 and 16 Dec editions repeat the 14 Dec edition's TR 10Y array, so c_close 34.47 = the 11 Dec print for R 15 and R 16.
  - The 21 Dec edition repeats the 18 Dec array, so c_close 34.59 = the 17 Dec print for R 21.
  - Flagged. [Post-R, audit only: later editions give the same values for 14, 15 and 18 Dec, so Bloomberg may have printed no new TR 10Y close.]
- **Benchmarks: 2Y OK0129, 5Y PS1031, 10Y DS0436 everywhere** (PAP FX/FI pieces 10-23 Dec; Erste bond rows 2L OK0129 / 5L PS1031 / 10L DS0436 in every
  daily). Bloomberg PL generics: no roll in the window.
- **PAP FX/FI pieces changed title format in December.**
  - No "Dzień na FX/FI" prefix in title or slug. They were identified by their PAP quote table (EUR/PLN, USD/PLN, CHF/PLN, EUR/USD, OK0129, PS1031, DS0436).
  - **The 22 Dec afternoon piece (16:51, quotes 16:35) is missing from the listing pages.** It was found as Drupal node 167249 (the only id missing between
    167247, the 16:36 item, and 167251, the 17:00 news digest). /node/167249 redirects to its slug, and the table is identical on both URLs.
- No market holiday on any C (PL, US, UK, JP, CZ, HU, TR, euro area).

Raw parses and logs:
- Parses: erste_raw_all.json (dailies 10-23 Dec, page-2 tables), erste_meta.json (URL stamp, Last-Modified, CreationDate), paptab_raw.json (PAP tables
  30 Nov - 24 Dec), xcheck_obs.json (close observations per country/tenor/date), fx_raw.json (FX/FI pieces 10-23 Dec, quote tables only).
- Logs: erste_parse.log, meta.log, stale.log, paptab_parse.log, xcheck.log, fxparse.log, spreadcheck.log, ustcheck.log, build.log, schema.log,
  sim_builder.log.

Downloads (all fetched 27 Dec 2026, HTTP 200 unless noted):
- dl/erste_archiwum.html (5.26 MB, own fetch; groups 11-2026 and 12-2026 parsed to dl/ids_all.tsv; dl/ids_fetch.tsv = the 9 dailies fetched).
- dl/erste: 9 PDFs + .hdr + pdftotext -layout .txt, fetch.log.
- dl/probe: ids 169949-169961 (.hdr/.bin, probe.log).
- dl/si/tab: tYYYYMMDD = 200, xYYYYMMDD = 404 (weekends, 25-27 Dec). Two connection resets (9 and 24 Dec) were retried.
- dl/si/list: listing pages p1-p38 (+ probe/p10, p25, p40), all_links.txt, node_ids.tsv. p18 was retried once.
- dl/si/fx: FX/FI candidate pieces (24 files incl. two 22 Dec analyst pieces without a table and an 11 Dec / 18 Dec bond comment without a table), slug
  lists, fetch.log.
- dl/si/node: node 167249 (200; 167266 and 167235 connection reset, not needed).
- dl/nbp: NBP table A EUR/USD 8-23 Dec (api.nbp.pl).
- dl/ust/ust_202612.csv: US Treasury par curve, December. Only rows dated <= C are used for each R; the builder uses core_C.json, which is equal.
- render/p2_20261218_fx-2.png: the 18 Dec daily FX block with the "#N/A Stale" fixing cells.

Scripts (scripts/; all rebuilt from scratch, as the earlier ones were gone):
- ids.py, fetch_erste.sh, erste.py (page-2 tables; first N numbers per line, because chart-axis labels share the lines; "#N/A ..." cells -> null), meta.py,
  stale.py
- fetch_tab.sh, paptab.py, xcheck.py (as-of model; prints conflicts and identical arrays)
- fetch_list.sh, fetch_fx.sh, fxparse.py, spreadcheck.py
- build.py (all asserts, flags, notes), schema_check.py, sim_builder.py

Run (W = this folder, RAW = SP/dec/raw):
```
python3 -I scripts/ids.py dl/erste_archiwum.html 11-2026,12-2026 > dl/ids_all.tsv
scripts/fetch_erste.sh dl/ids_fetch.tsv dl/erste
scripts/fetch_tab.sh 2026-11-30 2026-12-27 dl/si/tab
scripts/fetch_list.sh 1 38 dl/si/list
scripts/fetch_fx.sh dl/si/fx/fx_slugs.txt dl/si/fx      # + extra17.txt, extra22.txt, extra22b.txt, retry.txt
python3 -I scripts/erste.py dl/erste erste_raw_all.json > erste_parse.log
python3 -I scripts/meta.py . > meta.log
python3 -I scripts/stale.py erste_raw_all.json > stale.log
python3 -I scripts/paptab.py dl/si/tab paptab_raw.json > paptab_parse.log
python3 -I scripts/xcheck.py paptab_raw.json xcheck_obs.json > xcheck.log
python3 -I scripts/fxparse.py dl/si/fx fx_raw.json > fxparse.log
python3 -I scripts/spreadcheck.py . RAW > spreadcheck.log
python3 -I scripts/build.py . RAW
python3 -I scripts/schema_check.py curves.json <templates> > schema.log
python3 -I scripts/sim_builder.py curves.json .../2026-11/tools/build_specs_nov.py SP/dec > sim_builder.log
```

## Sources / access
**Erste archive** (https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum; HTTP 200; browser UA).
- Ids: 10-12 169948 (chain base, table 09/12), 14-12 169962, 15-12 169976, 16-12 169979, 17-12 169981, 18-12 169983, 21-12 169985, 22-12 169990,
  23-12 169994.
- **There is no 11-12 item.** Other group 12-2026 items: 01-12 169931, 02-12 169932, 03-12 169934, 04-12 169936, 07-12 169939, 08-12 169945, 09-12 169946.
- Download URL: https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (curl -L). irs_src.url carries the archive's time<YYYYMMDDhhmmss> form.
- The URL stamp equals the HTTP Last-Modified + 1 h (asserted).
- Every PDF has 4 pages, Producer "Microsoft Word dla Microsoft 365", the bid footnote "Informacje odnoszą się do stawek kupna na rynku międzybankowym
  na koniec dnia" and "Źródło: LSEG, Datastream" (asserted). In the 15 and 22 Dec dailies pdftotext spaces some glyphs ("Inf ormacje ... ry nku"): same text.
- **URL stamp / PDF CreationDate (CET = UTC+1):** base 10 Dec 08:39:30 / 08:33:53; 14 Dec **09:04:16** / 08:50:23; 15 Dec 08:27:16 / 08:25:34;
  16 Dec **09:10:34 / 09:09:23**; 17 Dec **09:05:27** / 08:41:44; 18 Dec **09:34:13 / 09:18:38**; 21 Dec 08:46:01 / 08:32:32; 22 Dec 08:52:34 / 08:37:36;
  23 Dec 08:44:11 / 08:43:53. Bold = after the 09:00 open of R: irs_src.upload carries "(late: N min after the 09:00 open of R; PDF created HH:MM:SS
  CET)" and a flag.
- **Header formats** (rate header = FX header in every daily): 09/12, 14/12, 15/12, 17/12 and 21/12 are dd/mm/yyyy with decimal points; 11.12, 16.12,
  18.12 and 22.12 are dd.mm.yyyy with decimal commas.

**NBP API table A.**
- EUR: 241/A 4.4788 (11 Dec), 242/A 4.4621, 243/A 4.4595, 244/A 4.4677, **245/A 4.4504 (17 Dec)**, 246/A 4.4470, 247/A 4.4290, 248/A 4.4316 (22 Dec).
- **The Erste EUR/PLN and USD/PLN fixing = NBP of the header date for every C except 17 Dec ("#N/A Stale")** (asserted).
- The 17.12 FX block's min/max/open/close are fresh: they differ from the 16.12 block, and the session contains both PAP quotes of 17 Dec.

**strefainwestorow listing** (https://strefainwestorow.pl/wiadomosci?page=N, 27 Dec 2026).
- Dates by page: 23 Dec = 1-3; 22 Dec = 3-7; 21 Dec = 7-10; 18 Dec = 10-14; 17 Dec = 14-19; 16 Dec = 19-22; 15 Dec = 22-26; 14 Dec = 26-30;
  11 Dec = 30-33; 10 Dec = 33-37; 9 Dec = 37-38.
- Page 1 holds 23 Dec items only on 27 Dec, although a 24 Dec PAP table exists at its URL.
- Each teaser carries data-history-node-id (node_ids.tsv); per-day id gaps were used to find unlisted items (22 Dec: 167249).

**PAP table URL** /wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw-tabela.
- An edition exists for every weekday 30 Nov - 24 Dec. Weekends and 25-27 Dec are 404.
- R editions (published): 14 Dec 06:44, 15 Dec 06:55, 16 Dec 06:43, 17 Dec 06:37, 18 Dec 07:43, 21 Dec 06:39, 22 Dec 06:39, 23 Dec 06:43.
- Footer "Rentowności dla typowych obligacji, podane za agencją Bloomberg." (PAP Biznes).

**FX/FI pieces:** two per C (morning 09:09-09:58, afternoon 16:39-17:37). Only the quote tables (and their absent "*" footnotes) were read; titles and
commentary were not used for any value.

**BondSpot** fixing yields (OK0129, PS0728, PS1031, DS0436, plus WS0429 for the 2Y check) come from the coordinator's SP/dec/raw/bondspot_YYYYMMDD.json
(C-dated, read only).

## A. Erste tables (main values in curves.json)
- **Coverage:** for all 8 R the R-dated daily exists and both headers equal C; direct reads. IRS 7Y is not in the table (tenors 1,2,3,4,5,8,10): null,
  irs_gap_note (standard text) in every R.
- **Chain (stale.log):** 11.12 -> 14/12 -> 15/12 -> 16.12 -> 17/12 -> 18.12 -> 21/12 -> 22.12.
  - Every IRS (PL/US/EZ), FRA, WIBOR, bond and spread change column matches the day-on-day differences within +-1bp.
  - No block is an exact copy of the previous one and no FX cell repeats the previous day's; no reprinted table.
  - The CDS change column is always 0 (known; PL 60 -> 61 on 14/12 and 61 -> 60 on 21/12 print 0).
  - 09/12 -> 11.12 spans the missing 10 Dec table, so it mismatches by construction. Implied 10 Dec levels = 11.12 level - change: PL IRS
    4.07/4.17/4.21/4.25/4.31/4.50/4.66, bonds 2L/5L/10L 4.54/5.44/6.04.
  - The implied bond path 9 -> 10 -> 11 Dec (-5/-6/-6, then -2/0/0) reproduces Bloomberg PL (-5/-5/-6, -3/0/0), the PAP FX/FI closes (-6/-6/-7, -3/0/0) and
    the BondSpot fixings (-5/-7/-8, -4/+1/+1). The 11.12 FX block (min 4.4630) lies above the 10 Dec morning level (PAP 08:59 4.4482), so it is not the
    10 Dec session.
  - So the 11.12 table holds the 11 Dec closes.
- **US/EZ IRS** change columns vs UST/Bund moves (spreadcheck run, US 2/5/10 vs Treasury; EZ vs BBG DE): consistent every day, e.g. 17/12 US +10/+10/+10
  vs UST +10/+9/+9, EZ +9/+9/+7 vs DE +13/+11/+9. No not-updated or holiday block.
- **PL IRS 1/2/3/4/5/8/10Y by C:**

  | C | 1Y | 2Y | 3Y | 4Y | 5Y | 8Y | 10Y |
  |---|---|---|---|---|---|---|---|
  | 11.12 | 4.05 | 4.16 | 4.19 | 4.22 | 4.27 | 4.47 | 4.62 |
  | 14/12 | 4.03 | 4.13 | 4.15 | 4.18 | 4.22 | 4.43 | 4.57 |
  | 15/12 | 4.07 | 4.16 | 4.19 | 4.22 | 4.27 | 4.48 | 4.63 |
  | 16.12 | 4.09 | 4.19 | 4.22 | 4.25 | 4.29 | 4.48 | 4.63 |
  | 17/12 | 4.12 | 4.23 | 4.27 | 4.31 | 4.36 | 4.55 | 4.69 |
  | 18.12 | 4.14 | 4.28 | 4.32 | 4.37 | 4.41 | 4.60 | 4.75 |
  | 21/12 | 4.12 | 4.24 | 4.29 | 4.33 | 4.38 | 4.58 | 4.73 |
  | 22.12 | 4.09 | 4.23 | 4.28 | 4.32 | 4.38 | 4.57 | 4.72 |

  CDS 5Y PL: 60, 61, 61, 61, 61, 61, 60, 60. PL-Bund spread: 291, 289, 290, 290, 286, 288, 284, 283.
- **Erste PL-Bund spread vs the BBG PL10Y-DE10Y gap** (Erste/BBG): [09/12 292/289, base]; 11.12 291/288; 14/12 289/286; 15/12 290/286; 16.12 290/288;
  17/12 286/284; 18.12 288/286; 21/12 284/282; 22.12 283/280.
  - Erste is +2..+4bp above BBG every day (November +3..+5), from the PL leg: its 10L bid is +2..+6bp above the DS0436 fixing.
  - The implied Bund leg (10L - spread) is within 0-2bp of the BBG DE 10Y every day.
  - FR/IT/ES/IE spreads are within -1..+3bp of their BBG equivalents; PT 0..+4; HU +1..+10 (HU 10Y generic vs Erste's HU bond). Notes only.
- **EUR/PLN close, Erste vs the last PAP quote of C:**

  | C | Erste | PAP (time) | pips | treatment |
  |---|---|---|---|---|
  | 11.12 | 4.4676 | 4.4652 (16:50) | +24 | |
  | 14/12 | 4.4630 | 4.4657 (16:50) | -27 | open = close = 4.4630, also the 11.12 min; min/max/fixing differ, not a copy |
  | 15/12 | 4.4583 | 4.4571 (16:55) | +12 | |
  | 16.12 | 4.4706 | 4.4705 (16:55) | +1 | |
  | 17/12 | 4.4537 | 4.4611 (16:30) | **-74** | flag R 18 |
  | 18.12 | 4.4269 | 4.4383 (16:30) | **-114** | flag R 21 |
  | 21/12 | 4.4245 | 4.4288 (16:50) | -43 | note in pap_close |
  | 22.12 | 4.4419 | 4.4387 (16:35) | +32 | note in pap_close |

  Every PAP quote lies inside Erste's session min-max (asserted). eurpln_close is Erste's by convention.
- **Erste bond table (not used):** 2L OK0129, 5L PS1031, 10L DS0436 in every daily (asserted). Minus the BondSpot fixings: 2L +2..+8bp, 5L +7..+9, 10L +2..+6.

## B. PAP/Bloomberg tables
- **Columns:** date-headed current col (= edition date), 1D, 5D, 1M, 3M, 12M (HU 3Y). **No stamp column in any edition 30 Nov - 24 Dec** (stamp null,
  "not stamped" in the builder).
- **As-of model (scripts/xcheck.py):**
  - EU/CEE/TR: current = close of the previous weekday A (= C), 1D = close of the weekday before A, 5D = close of A - 7 days.
  - JP/US (live): current = quote on R (excluded), 1D = C close (d1), 5D = close of R - 7.
  - **xcheck.log: 5 conflicts, all TR 10Y, all explained by the repeated arrays below.** No JP/US override is needed: every JP/US 1D/5D col agrees with
    the live model, including the Monday editions. US 1D cols vs the Treasury curve: within -2..+2bp.
  - Every R row's c_close is asserted equal to every other observation of the C close (next edition's 1D col; the edition a week later, 5D col for EU
    rows / for live rows the edition dated C+7). Each row note names the confirming columns.
  - Confirming editions available: R 14-17 have both cols. R 18: only the 21 Dec 1D col for EU rows (the 24 Dec 5D col for JP/US). R 21-23: only the next
    edition's 1D col (the 25 Dec edition does not exist; 28-30 Dec are not out).
- **TR 10Y repeated arrays (papcopy part of xcheck.log):**
  - [34.47, 34.65, 34.76, 33.23, 31.72, 28.52] in the 14, 15 and 16 Dec editions.
  - [34.59, 34.68, 34.65, 33.75, 32.62, 28.49] in the 18 and 21 Dec editions.
  - R 15 and R 16: c_close 10Y 34.47 = the 11 Dec print. R 21: 34.59 = the 17 Dec print. Flagged. TR 2Y/5Y are fresh in all of them.
  - [Post-R, audit only: the 22 Dec 5D col (14 Dec), the 17 Dec 1D and 23 Dec 5D cols (15 Dec) and the 22 Dec 1D col (18 Dec) carry the same values, so
    the Bloomberg TR 10Y generic may simply have printed no new close (as in Nov R 10).]
  - R 14 and R 18 TR 10Y are fresh rows (1D/5D cols fit their as-of date), but their current col is not independently confirmed, because the following
    editions repeat the array. Row notes; not flagged.
- **Identical consecutive closes (all three tenors):**
  - PT 14 = 15 Dec (2.96/3.13/3.52; confirmed as the 15 Dec close by the 17 Dec 1D and 23 Dec 5D cols). Erste's PT-Bund spread 43 -> 44 on a +1bp
    Erste-Bund day is not conclusive. Row note R 16, not flagged (ES 23/24 Nov precedent).
  - HU 18 = 21 Dec (5.45/5.36/5.33). Consistent with Erste's HU spread -2 on a +2bp Bund day. Row note R 22.
- **BBG PL generic C close vs PAP last quote vs BondSpot fixing (OK0129/PS1031/DS0436):**

  | C | BBG | PAP last quote | BondSpot |
  |---|---|---|---|
  | 11.12 | 4.53/5.38/6.00 | 4.48/5.37/5.99 | 4.47/5.36/5.98 |
  | 14.12 | 4.47/5.33/5.95 | 4.45/5.32/5.94 | 4.44/5.32/5.95 |
  | 15.12 | 4.53/5.35/5.97 | 4.49/5.34/5.96 | 4.46/5.34/5.96 |
  | 16.12 | 4.54/5.37/5.99 | 4.50/5.36/5.98 | 4.47/5.36/5.97 |
  | 17.12 | 4.58/5.41/6.04 | 4.54/5.40/6.03 | 4.51/5.39/6.02 |
  | 18.12 | 4.62/5.41/6.04 | 4.56/5.40/6.03 | 4.53/5.41/6.02 |
  | 21.12 | 4.58/5.40/6.02 | 4.52/5.39/6.01 | 4.47/5.38/6.00 |
  | 22.12 | 4.58/5.40/6.03 | 4.53/5.39/6.02 | 4.52/5.40/6.02 |

  - BBG 2Y minus PAP OK0129 is +2..+6bp (November +3..+5). Minus the OK0129 fixing it is +2..+11bp; PS0728 fixes 28-44bp lower.
  - BBG 2Y is also within -4..+1bp of the WS0429 fixing on 11-22 Dec, but the PAP-quote gap is stable, so this is read as no roll.
  - 5Y vs PS1031 +0..+2, 10Y vs DS0436 +0..+2 on 11-22 Dec (+0..+4 / +0..+3 on 30 Nov-22 Dec). No roll inside the window.
  - PL row note: the 2Y 1M col (mid-November) is OK0129-based; the 3M/12M cols are PS0728 or older.
- **US C closes (BBG d1 / Treasury CMT 2Y/5Y/10Y):**

  | C | BBG d1 | Treasury |
  |---|---|---|
  | 11 Dec | 4.76/4.74/4.89 | 4.74/4.73/4.88 |
  | 14 Dec | 4.71/4.69/4.84 | 4.72/4.70/4.86 |
  | 15 Dec | 4.68/4.67/4.83 | 4.67/4.66/4.84 |
  | 16 Dec | 4.71/4.72/4.90 | 4.71/4.73/4.90 |
  | 17 Dec | 4.81/4.83/4.99 | 4.81/4.82/4.99 |
  | 18 Dec | 4.81/4.82/4.98 | 4.81/4.82/4.98 |
  | 21 Dec | 4.85/4.86/5.01 | 4.86/4.86/5.02 |
  | 22 Dec | 4.85/4.86/5.02 | 4.85/4.86/5.02 |

  The builder uses the Treasury curve (date = C every R).
- **JP:** published 14:37-15:43 JST; current differs from 1D in every R edition (live). d1 = C close.

## C. PAP FX/FI (last piece on C)
Each quote time is checked against the previous-session column of the next piece: build.py asserts the weekday label and time, and EUR/PLN, USD/PLN,
OK0129, PS1031 and DS0436 equal after rounding to the printed precision. Benchmarks in every piece 10-23 Dec: OK0129 / PS1031 / DS0436 (asserted). No
footnotes. pap_close.bonds (OK0128, PS0131, DS1035) is null as before.

| C | published | quotes | EURPLN | USDPLN | OK0129 | PS1031 | DS0436 | pieces on C | next piece | |
|---|---|---|---|---|---|---|---|---|---|---|
| 11.12 | 17:37 | 16:50 | 4.4652 | 4.1395 | 4.48 | 5.37 | 5.99 | 09:14, 17:37 | 14.12 09:30 "piątek 16:50" | |
| 14.12 | 17:04 | 16:50 | 4.4657 | 4.1562 | 4.45 | 5.32 | 5.94 | 09:30, 17:04 | 15.12 09:43 "pon. 16:50" | |
| 15.12 | 17:15 | 16:55 | 4.4571 | 4.1468 | 4.49 | 5.34 | 5.96 | 09:43, 17:15 | 16.12 09:58 "wtorek 16:55" | |
| 16.12 | 17:07 | 16:55 | 4.4705 | 4.1815 | 4.50 | 5.36 | 5.98 | 09:58, 17:07 | 17.12 09:09 "środa 16:55" | |
| 17.12 | 16:39 | 16:30 | 4.4611 | 4.1688 | 4.54 | 5.40 | 6.03 | 09:09, 16:39 | 18.12 09:29 "czwartek 16:30" | Erste 74 pips lower (flag R 18) |
| 18.12 | 16:50 | 16:30 | 4.4383 | 4.1576 | 4.56 | 5.40 | 6.03 | 09:29, 16:50 | 21.12 09:11 "piątek 16:30" | Erste 114 pips lower (flag R 21) |
| 21.12 | 17:04 | 16:50 | 4.4288 | 4.1360 | 4.52 | 5.39 | 6.01 | 09:11, 17:04 | 22.12 09:13 "poniedziałek 16:50" | Erste 43 pips lower (note) |
| 22.12 | 16:51 | 16:35 | 4.4387 | 4.1449 | 4.53 | 5.39 | 6.02 | 09:13, 16:51 | 23.12 09:23 "wtorek 16:35" | not in the listing; node 167249 |

- The 17 Dec morning piece (09:09) has no zloty or EUR/PLN keyword in its slug. It was added from the 17 Dec listing (dl/si/fx/extra17.txt) and
  identified by its quote table.
- **The 16:30 quotes of 17/18 Dec are inside the usual closing window**, not "early" pieces (the early-piece rule was used for 15:35/15:36 quotes).
  BBG - PAP is +4/+1/+1 and +6/+1/+1, the 2Y gap being structural. Notes only.
- Not used: the 11 Dec 15:37 and 18 Dec 15:10 bond comments and the 22 Dec 16:22/16:36 analyst pieces (no quote table). URLs are in curves.json under
  pap_close.url.

## Flags (by R)
- 14 Dec: Erste late upload (09:04). The flag also records: no 11 Dec daily, change columns not chainable, levels verified as 11 Dec.
- 15 Dec: PAP table TR 10Y not refreshed (11 Dec print).
- 16 Dec: Erste late upload (09:10; PDF created 09:09). PAP table TR 10Y not refreshed (11 Dec print).
- 17 Dec: Erste late upload (09:05).
- 18 Dec: Erste late upload (09:34; PDF created 09:18). Erste EUR/PLN close 74 pips below PAP 16:30 (kept). Erste FX fixing cells "#N/A Stale" (fixing
  null).
- 21 Dec: Erste EUR/PLN close 114 pips below PAP 16:30 (kept). PAP table TR 10Y not refreshed (17 Dec print).
- 22 Dec: none (row notes: HU 18 = 21 Dec closes; US current = 1D col, live).
- 23 Dec: none.

Flag strings start with "Erste", "Erste FX block" or "PAP table", as before.

## Gaps
- IRS 7Y: null for all R (Erste does not publish it).
- R 18: eurpln_session.fixing null (Erste "#N/A Stale"). The C-dated alternative is NBP 245/A 4.4504, not filled in.
- Not C-dated (labelled and flagged; they do reach the spec's PAP table, as in Nov R 10): TR 10Y c_close R 15 and R 16 (11 Dec print), R 21 (17 Dec
  print).
- Not independently confirmable from later sources (yet): the 22.12 Erste table (no later daily); the US/JP d1 of R 21-23 and the EU rows' 5D check of
  R 18-23 (editions not out).
- Nothing derived, nothing filled from memory. No commentary or article titles used for any value. Later editions, pieces and dailies were read only to
  cross-check C-dated table values (marked "post-R, audit only" where cited).

## Note for downstream (build_specs_dec.py, part 2 days)
- **No ERSTE special case and no DERIVED_SPREAD entry is needed for R 14-23.** Every R reads its own daily headed C ("read from the Erste Codziennik of R
  (table headed C)" is correct as printed; dd/mm/yyyy or dd.mm.yyyy varies, and the builder rebuilds it from C).
  - R 14's change column refers to 10 Dec (no 11 Dec daily), but only levels are used.
- pap_table is the R edition for every R (no after_C rows, no alt key); all row stamps print "not stamped". Live JP/US rows are dropped, and US comes from
  core_C.json with the Treasury date = C for all 8 R.
- The TR 10Y values of R 15, 16 and 21 are earlier prints (flagged); the builder passes them into the spec's PAP table, as in Nov R 10.
- Benchmarks for every R: y2 **OK0129**, y5 PS1031, y10 DS0436.
- R 18 and R 21: if a C EUR/PLN close is quoted from eurpln_close, note the 74/114-pip gap to the PAP 16:30 quote. pap_close.eurpln is the PAP 16:30 quote.
- The 28 Dec report (C = 23 Dec) is out of scope: no 24 Dec or later daily is in the archive.
