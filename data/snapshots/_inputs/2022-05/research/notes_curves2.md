# Working notes: May 2022 curves, part 2 (R 17-20, 23-27, 30, 31 May 2022; C 16-20, 23-27, 30 May)
Output: curves.json in this folder, keyed by R (11 R). Schema = 2021-12/research/curves_pap_2.json (itself = the 2026 schema). Top-level key order: C, irs, fra, cds5y,
pl_bund_10y, eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src, irs_gap_note, [flags], pap_table, pap_close. No alt PAP edition was needed (no after_C rows).

**Schema check (schema.log; scripts/schema_check.py: key order of every dict, generalized paths, leaf types) vs Dec 2021 curves_pap_1 + curves_pap_2: 0 errors,
5 notices.** Notices: (1) **deliberate 2022 deviation: `pap_close.bonds` keys are PS0424 / PS0527 / DS0432** (the bonds of the 2022 PAP FX/FI quote table; the Dec
2021 keys DS1023/PS1026/DS0432 were the 2021 table's); (2-4) template paths absent here: d1.y2/y5/y10 of non-live rows (no after_C row in May) and (5) the Dec-only
`pap_table_1224_edition`. Vs curves_pap_2 alone (schema_strict.log): same result. One null leaf, `pl_bund_10y` for R 30 May (Dec 2021 precedent R 27-30 Dec).
Builder replay (scripts/sim_builder.py = PAP/IRS pass-through part of 2021-12/tools/build_specs_dec.py; sim_builder.log): no alt edition picked, live JP/US dropped,
**363 PLN row values = c_close, 0 mismatches**; irs pillars all non-null (no "carried" case). build.py asserts 99 checks, 0 failed (build.log): IR and FX headers = C,
Santander EUR fixing = NBP table A of C (api.nbp.pl), URL stamp = HTTP Last-Modified + 2h, PAP table page date/current col = R and published before 09:00, PAP close
quote column re-found in the R morning piece, PAP EUR/PLN quote inside the Santander session min-max.

Content summary
- **Santander dailies exist for every R (11/11), tables headed C, change-column chain clean** for IRS PL/US/EZ, FRA, WIBOR, bonds and CDS (stale.log: 53 checks per
  step, 13.05 -> 16.05 ... 27/05 -> 30/05). The only chain misses are in the **10Y-spread-to-Bund column**: (a) the R 16 May daily (part 1) repeats the 12/05 spread
  cells, so the 16.05 table's change col (PL 578, -11) implies 589 for 13 May - the R 17 value 578 itself is fresh; (b) **R 30 May: the spread column of the table headed
  27/05/2022 is a cell-for-cell copy of the 26.05 table (PL 567, +7; HU 618 +17, ES, IT, PT, IE identical)** -> pl_bund_10y = null for R 30, flagged; Bloomberg PL10-DE10
  C close = 573bp (and the 31 May daily's change col implies 574). CDS column of that table is fresh (ES 53->52, IT 63->60, PT 43->42) and used (PL 116).
- **Late uploads on 10 of 11 R** (URL stamp after 09:00 CEST; Dec 2021 part-2 rule = any minute after 09:00 flagged; curves1 uses > 24 min - say which rule the
  builder wants): 17 May 09:35:16, 18 May 09:51:12, 19 May 09:16:43, 20 May 09:20:59, 24 May 09:06:32, 25 May 09:16:46, **26 May 09:57:18 (PDF created 09:40:00
  CEST, after the open)**, 27 May 09:20:54, 30 May 09:05:26, 31 May 09:30:26. On time: 23 May 08:55:57. Values used (2026/Dec 2021 precedent).
- **PAP/Bloomberg table**: same slug as 2021 (/wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw; "-tabela" = 404), same 13 rows/6 cols, no stamp column,
  editions every weekday (weekends 404). R editions 06:35-06:53, all before 09:00; current col = C close for every EU/CEE/TR row; JP/US live.
- **2022 PAP FX/FI benchmarks: PS0424 (2Y, 3 decimals), PS0527 (5Y), DS0432 (10Y)** in every piece 16 May - 1 Jun; no "zmiana benchmarku" / asterisk anywhere.
  Santander's bond table still labels DS1023 (2L) / DS0726 (5L) / DS0432 (10L) (not used for values; quoted in notes).
- **US Memorial Day (C 30 May, R 31)**: live US row 1D col = 27 May close carried (2.48/2.72/2.74, = the R 30 edition 1D col); Treasury par curve has no 30 May row
  (27 May 2.47/2.71/2.74). Flagged in R 31.
- **Turkish holiday 19 May (C of R 20)**: all three TR arrays of the 20 May edition are identical to the 19 May edition (current = 18 May close). Flagged.
- **TR row copies** (array identical to the previous edition): R 17 TR 5Y, R 18 TR 5Y, R 24 TR 2Y, R 26 TR 2Y, R 27 TR 2Y + 10Y, R 30 TR 2Y. Flagged (TR not used for PL).
  **JP 2Y** array identical to the previous edition in R 23 (live row; its d1 -0.06 equals the 20 May close in the 27.05 5D col). Flagged.
- **Santander EUR/PLN close vs last PAP quote >= 60 pips (flagged, kept)**: C 18 May +63 (4.6426 vs 4.6363 at 16:23), C 19 May +123 (4.6504 vs 4.6381 at 15:15),
  **C 27 May -130 (4.5628 vs 4.5758 at 15:49; the Santander close equals its session min)**. Others: 16 May +44, 17 +16, 20 -18, 23 +1, 24 +34, 25 -40, 26 +36, 30 +26.
- **PAP close early quote**: one flag, C 26 May (R 27): BBG close minus PAP +7/+5/+5bp (quote 16:14). On all other C |BBG - PAP| <= 6bp; BBG 2Y runs +2..+6bp above
  PS0424 every day (generic-vs-line basis; the BBG 2Y sits between PS0424 and Santander's DS1023 bid).

## Sources / access (all fetched 10 Dec 2026, Warsaw times = CEST, UTC+2)
- Erste archive https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum (200, own copy dl/erste_archiwum.html, 5.2 MB). Group 05-2022 ids used: 13-05 164230
  (context: headed 11/05/2022, part 1), 16-05 164233 (chain base, headed 13.05.2022), 17-05 164240, 18-05 164241, 19-05 164242, 20-05 164244, 23-05 164249,
  24-05 164259, 25-05 164268, 26-05 164269, 27-05 164270, 30-05 164273, 31-05 164276. Downloads https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL
  (curl -L, browser UA; all 200 first try; dl/erste/fetch.log). irs_src.url carries the archive's time<YYYYMMDDhhmmss> form. PDFs: 3 pages, Word 2016, page 2 tables
  identical in layout to 2021 (FX "Poprzednia sesja", bonds, IRS PL/US/EZ 1,2,3,4,5,8,10L, WIBOR O/N..1Y (no 9M), FRA 6 tenors, CDS 5Y USD + spread 10L). Bid footnote
  "Informacje odnoszą się do stawek kupna ... na koniec dnia" and "Źródło: Refinitiv, Datastream" in every daily (31 May text layer letter-spaced: "Inf ormacje", "Źró dł o").
  Headers dd.mm.yyyy or dd/mm/yyyy. Labelled "Santander Bank Polska daily (Codziennik), archived at erste.pl".
- Upload stamp (CEST) / PDF CreationDate (CEST): 17 May 09:35:16 / 08:55:20; 18 May 09:51:12 / 08:46:44; 19 May 09:16:43 / 08:31:45; 20 May 09:20:59 / 08:49:09;
  23 May 08:55:57 / 08:16:12; 24 May 09:06:32 / 08:11:48; 25 May 09:16:46 / 08:27:24; 26 May 09:57:18 / 09:40:00; 27 May 09:20:54 / 08:51:49; 30 May 09:05:26 / 08:42:22;
  31 May 09:30:26 / 08:45:37. URL stamp = HTTP Last-Modified (GMT) + 2h on all 11.
- NBP table A (api.nbp.pl, dl/nbp/a_may.json, 13-31 May; 093/A ... 103/A for C 16-30 May): Santander fixing column = NBP EUR mid on all 11 C.
- strefainwestorow.pl: PAP tables dl/si/tab (every calendar day 13 May - 10 Jun via scripts/fetch_tab.sh; x*.html = 404 weekends); FX/FI pieces dl/si/fx (26 pieces
  16 May - 1 Jun, 2 per day; slugs dl/si/fx/fx_slugs.txt). Listing pages ?page=2546-2574 fetched here (= 3 Jun .. 20 May as of 10 Dec 2026); p2575-2588 (19-16 May)
  copied from curves1 (dl/si/list/c1copy). Connection resets on ~8 requests, all recovered by the retry loop (sequential fetches only).
- US Treasury par curve May 2022 (dl/ust/ust_202205.csv; rows <= C only; no 30 May row).
- **No 2022 BondSpot fixing file** (2022-master not in the checkout): the PL generics could not be tied to lines via fixings as in Dec; the PL row note quotes the
  Santander bid DS1023/DS0726/DS0432 and the last PAP PS0424/PS0527/DS0432 instead.

## A. Santander tables (main values)
- PL IRS 1/2/3/4/5/8/10Y by C: 16.05 7.28/7.03/6.74/6.52/6.38/6.18/6.12; 17.05 7.23/6.99/6.71/6.50/6.35/6.15/6.11; 18.05 7.26/7.02/6.73/6.50/6.35/6.16/6.10;
  19.05 7.21/6.96/6.64/6.41/6.25/6.04/5.99; 20/05 7.29/7.02/6.65/6.39/6.19/5.93/5.86; 23/05 7.35/7.10/6.75/6.46/6.27/6.00/5.95; 24/05 7.39/7.13/6.78/6.48/6.28/5.99/5.94;
  25.05 7.49/7.23/6.87/6.58/6.39/6.10/6.03; 26.05 7.61/7.36/7.02/6.73/6.54/6.24/6.17; 27/05 7.64/7.39/7.06/6.79/6.60/6.31/6.24; 30/05 7.65/7.40/7.07/6.81/6.63/6.35/6.27.
  IRS 7Y never published: null; irs_gap_note set. FRA 1x4: 6.85, 6.84, 6.88, 6.86, 6.90, 6.94, 6.98, 7.01, 7.08, 7.11, 7.09. CDS 5Y PL: 110, 115, 115, 115, 115, 115,
  116, 116, 116, 116, 110. PL-Bund 10Y: 578, 557, 563, 563, 555, 552, 562, 560, 567, null (stale 567), 557.
- PL-Bund spread Santander vs BBG PL10Y-DE10Y (spreadcheck.log): 578/573, 557/557, 563/560, 563/561, 555/554, 552/551, 562/555, 560/561, 567/567, (567 stale)/573, 557/554.
- EUR/PLN Santander close vs last PAP quote: see summary; every PAP quote inside the Santander session min-max (asserted). FX blocks never repeat the previous table.
- 13 May daily (part 1, context only): headed 11/05/2022 (curves1: misprint, stale FX block); the 16 May daily (chain base) repeats the 12/05 spread cells.

## B. PAP/Bloomberg tables
- R editions: 17 May 06:35, 18 06:37, 19 06:53, 20 06:45, 23 06:35, 24 06:52, 25 06:53, 26 06:37, 27 06:44, 30 06:38, 31 06:37 - all before 09:00 of R.
- As-of model (scripts/asof.py, xcheck.log) as in Dec: EU/CEE/TR rows current = close of previous weekday, 1D = the weekday before, 5D = current - 7 days; JP/US live
  (current = R quote, 1D = C close, 5D = R - 7). Editions 13 May - 10 Jun read; the **7 Jun edition (published 08:55) is shifted** (current = 7 Jun intraday, 1D = 6 Jun
  for every row; its 5D col fits no single date) and is modelled separately (post-R, audit only). Residual conflicts: TR rows (copies, holiday), UK around the 2-3 Jun
  Jubilee holidays and HU/PL/IT/PT around 31 May-6 Jun (post-R editions; none changes a c_close used here except TR, which is flagged). Each row note lists the editions in
  which its C close reappears (and any differing print).
- Identical consecutive closes ("same current", not flagged): e.g. PL 5Y 17 = 18 May (6.84), HU 10Y 16 = 17 = 18 May (7.42), several EU rows 26/27 May.
- PL C closes (BBG 2Y/5Y/10Y): 16 May 6.27/6.92/6.67; 17 6.24/6.84/6.62; 18 6.23/6.84/6.63; 19 6.18/6.76/6.56; 20 6.20/6.70/6.48; 23 6.26/6.75/6.53; 24 6.27/6.73/6.52;
  25 6.26/6.79/6.56; 26 6.35/6.88/6.67; 27 6.43/6.90/6.69; 30 6.46/6.86/6.60.
- US c_close (BBG) minus Treasury par curve: within -3..+2bp on every C and tenor (row notes).

## C. PAP Dzień na FX/FI (last piece on C)
Each quote column was re-found in the R morning piece (asserted). Only the quote tables were read. CHF/PLN and EUR/USD are recorded in pap_close.note (no schema key).

| C | published | quotes | EURPLN | USDPLN | CHFPLN | PS0424 | PS0527 | DS0432 | re-found in |
|---|---|---|---|---|---|---|---|---|---|
| 16.05 | 16:50 | 16:21 | 4.6570 | 4.4710 | 4.4510 | 6.248 | 6.91 | 6.68 | 17.05 09:55 |
| 17.05 | 16:05 | 15:48 | 4.6484 | 4.4144 | 4.4427 | 6.18 | 6.80 | 6.58 | 18.05 10:02 |
| 18.05 | 16:45 | 16:23 | 4.6363 | 4.4103 | 4.4402 | 6.202 | 6.82 | 6.63 | 19.05 09:47 |
| 19.05 | 15:32 | 15:15 | 4.6381 | 4.3965 | 4.5171 | 6.12 | 6.71 | 6.51 | 20.05 09:15 |
| 20.05 | 17:12 | 16:39 | 4.6245 | 4.3780 | 4.4935 | 6.157 | 6.69 | 6.50 | 23.05 09:23 |
| 23.05 | 16:19 | 16:11 | 4.6077 | 4.3226 | 4.4778 | 6.211 | 6.72 | 6.50 | 24.05 09:23 |
| 24.05 | 15:49 | 15:42 | 4.5970 | 4.2920 | 4.4643 | 6.25 | 6.75 | 6.54 | 25.05 09:22 |
| 25.05 | 16:25 | 16:04 | 4.6117 | 4.3222 | 4.4920 | 6.199 | 6.76 | 6.54 | 26.05 09:38 |
| 26.05 | 16:29 | 16:14 | 4.5988 | 4.2917 | 4.4736 | 6.283 | 6.83 | 6.62 | 27.05 09:49 (BBG close +7/+5/+5: flag R 27) |
| 27.05 | 16:23 | 15:49 | 4.5758 | 4.2623 | 4.4566 | 6.407 | 6.91 | 6.70 | 30.05 09:30 |
| 30.05 | 16:52 | 16:16 | 4.5821 | 4.2529 | 4.4360 | 6.414 | 6.86 | 6.62 | 31.05 09:27 |

## Flags (by R)
- 17 May: late upload (09:35); TR 5Y copy. - 18 May: late upload (09:51); TR 5Y copy. - 19 May: late upload (09:16); Santander EUR/PLN +63 pips vs PAP.
- 20 May: late upload (09:20); TR holiday print (19 May); EUR/PLN +123 pips. - 23 May: JP 2Y copy. - 24 May: late upload (09:06); TR 2Y copy. - 25 May: late upload (09:16).
- 26 May: late upload (09:57; PDF created 09:40, after the open); TR 2Y copy. - 27 May: late upload (09:20); TR 2Y/10Y copy; PAP close early quote.
- 30 May: late upload (09:05); **stale 10Y spread -> null**; TR 2Y copy; EUR/PLN -130 pips. - 31 May: late upload (09:30); US Memorial Day (US d1 = 27 May close).
Flag strings start with "Santander", "PAP table" or "PAP close".

## Gaps
- IRS 7Y null everywhere (never published). R 30 pl_bund_10y null (stale cell; BBG alternative 573bp stated in the flag). No BondSpot 2022 fixings to tie BBG generics
  to lines. Nothing filled from memory; later-published material (next dailies, later PAP editions/pieces) used only to cross-check C-dated values and marked "audit only".

## Note for downstream (builder)
- Benchmarks for every R: y2 PS0424, y5 PS0527, y10 DS0432 (pap_close.bonds keyed by these). irs pillars never null (no carry case needed). R 30: pl_bund_10y None.
- Scripts (scripts/): fetch_erste.sh, fetch_tab.sh, fetch_list.sh, fetch_fx.sh, erste.py, stale.py, paptab.py, asof.py, fxparse.py, build.py, schema_check.py, sim_builder.py.
  Run: `python3 -I scripts/erste.py dl/erste erste_raw.json; python3 -I scripts/stale.py erste_raw.json; python3 -I scripts/paptab.py dl/si/tab paptab_raw.json;
  python3 -I scripts/asof.py paptab_raw.json; python3 -I scripts/fxparse.py dl/si/fx fx_raw.json; python3 -I scripts/build.py .; python3 -I scripts/schema_check.py curves.json <templates>;
  python3 -I scripts/sim_builder.py curves.json`.
