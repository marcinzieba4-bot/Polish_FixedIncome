# Working notes: April 2022 curves, part 2 (R 19-22, 25-29 Apr 2022; C 14, 19-22, 25-28 Apr)
Output: curves_pap_2.json in this folder, keyed by R (9 R). Schema = 2021-12/research/curves_pap_2.json. Top-level key order: C, irs, fra, cds5y, pl_bund_10y,
eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src, irs_gap_note, flags, pap_table, [pap_table_0415_edition], pap_close, [pap_extra].

**Schema check (scripts/schema_check.py: key order of every dict, generalized paths, leaf types).** Against 2021-12 curves_pap_1 + _2 and all 2026 curves_pap_1/2
(schema_all.log): **3 errors, 5 notices, all deliberate**: (1-3) `pap_close.bonds` keys are **PS0424 / PS0527 / DS0432** (the bonds of the April 2022 PAP FX/FI
quote table; Dec 2021 used DS1023/PS1026/DS0432, 2026 OK0128/PS0131/DS1035: same kind of deviation as Dec 2021). Notices: `pap_extra` (string, R 19 only, last key;
consumed by build_specs_dec.py-style builders as `v.get('pap_extra','')`); null leaves inside `c_close` (TR 10Y every R, US on R 29: see B); alt edition key placed
between pap_table and pap_close (2026-04 / 2021-12 precedent). Against the Dec part-2 file alone (schema.log) the extra differences are IE d1 (after_C IE rows: 2026
precedent). Every R has `flags` (TR 10Y flag is common to all). Builder replay (scripts/sim_builder.py, sim_builder.log): R 19 picks pap_table_0415_edition
(10 after_C rows > 3); **288 non-live row values = c_close, 0 mismatches**. build.py asserts 122 checks (headers = C, NBP fixings, footnotes, quote column re-found
in a later piece, PAP quote inside the Santander min-max, editions before 09:00 of R, benchmark tickers, stale-block tests).

Content summary
- **Santander dailies exist for every R; tables headed C for R 20, 21, 25-29.** Chain test (stale.log): every IRS PL/US/EZ, FRA, WIBOR, bond, CDS and spread change
  column matches the day-on-day difference within 1bp for 13/04 -> 14/04 and 18.04 -> 19.04 -> 20.04 -> [21 Apr] -> 22/04 -> 25/04 -> 26/04 -> 27/04 -> 28/04
  (53 checks per step, 0 misses).
- **R 19 (Easter, C = Thu 14 Apr): the R-dated daily is NOT headed 14.04.2022.** The 19 Apr daily (id 164161, URL stamp 09:41:47, PDF created 09:24:11 CEST, after the
  open) heads FX and IRS tables **18.04.2022** (Easter Monday): PL change columns 0 while PL IRS 1/3/4/8Y and FRA 1x4/6x12 differ by 1-2bp from the 14/04 table
  (12 chain misses vs 14/04), US/EZ moved, FX fixing column = NBP 074/A of **15 Apr** (4.6378; NBP fixed on Good Friday). Santander **did publish on Good Friday**:
  the 15 Apr daily (id 164157, "Dzisiaj szczegóły marcowej inflacji", URL stamp 2022-04-15 09:17:41, PDF 08:28:06 CEST, inside the 14-18 Apr window) has tables
  headed **14/04/2022 = C**, chain-clean vs 13/04, fixing = NBP 073/A 14 Apr. **All R 19 Santander fields come from the 15 Apr daily** (same pattern and decision as
  Easter 2026, R 2026-04-07). irs_src.publisher says "... of 15 Apr 2022 (Good Friday)".
- **R 22 (C 21 Apr): header misprint + stale FX block.** The 22 Apr daily (id 164172) heads both tables "20.04.2022", but its IRS/FRA/WIBOR/bond/CDS block is the 21 Apr
  table (changes vs the 20.04 table of the 21 Apr daily: 0 misses, PL IRS +19..+23bp; the 25 Apr daily headed 22/04 chains on from it; fixings = NBP 077/A 21 Apr
  EUR 4.6523 / USD 4.2596). IRS/FRA/CDS/spread used as C values. The FX session cells (EUR/PLN, USD/PLN, EUR/USD min/max/open/close) are a cell-for-cell copy of the
  20 Apr session: **eurpln_close and eurpln_session min/max/open/close NULL**, fixing kept.
- Archive item 164174 (22 Apr 17:23, "Wzrost gospodarczy i inflacja jeszcze wyżej") is the weekly **Tygodnik**, not a daily: not used.
- **Late uploads** (URL stamp after 09:00 CEST of R; stamps are Warsaw local time = PDF CreationDate +2h consistent): R 20 09:21:38, R 21 09:18:31 (**PDF created
  09:01:28, after the open**), R 22 09:10:43, R 25 09:13:43, R 26 09:26:23, R 27 09:28:26, R 28 09:14:19. R 29 08:40:38 on time. R 19 source uploaded 15 Apr.
  Flagged, values used (2021 curves2 rule: any stamp after 09:00; note: curves1 uses "> 24 min" for flags, so only R 26/27 would be flagged under its rule).
- **PAP/Bloomberg table** (strefainwestorow.pl, 2021 slug without "-tabela"): editions 06:34-06:49 every R; also 15 Apr (Good Friday, 06:38); 16-18 Apr 404.
  No stamp column. Same 13 rows. As-of model as in Dec 2021 (EU/CEE/TR current = previous weekday close; JP/US live, 1D = C close).
- **2022 PAP FX/FI benchmarks: PS0424 (2Y, 3 decimals in most afternoon pieces), PS0527 (5Y), DS0432 (10Y)** in every piece 14-29 Apr (curves1 confirms 29 Mar-14 Apr).
  Santander's bond table still labels DS1023 (2L) / DS0726 (5L) / DS0432 (10L) (not used).
- **TR 10Y row frozen** in every edition 13 Apr - 4 May (20.90/20.83/21.43/22.68/18.69/12.58): c_close 10Y null, flagged on every R.
- **R 29: US row 1D/5D cols copied from the 28 Apr edition** (1D = 27 Apr close): US c_close null, flagged (builder uses the Treasury curve for US anyway).
- **PAP afternoon quotes early (15:22-16:24)**: PL curve moved after the quote (BBG close minus PAP >= 7bp on some tenor) on C 21 Apr (+8/+9/+8), 26 Apr (+9/+8/+6),
  28 Apr (+15/+17/+16): flagged in R 22, 27, 29 (pap_close kept as published).
- **EUR/PLN Santander close vs last PAP quote >= 60 pips** (flagged, both kept, PAP quote always inside the Santander range): R 19 (-110), R 25 (+118), R 26 (+96),
  **R 27 (+523: zloty sold off late on 26 Apr; session max 4.7068)**.

## Sources / access (all fetched 10 Dec 2026)
- Erste archive https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum (200, own copy dl/erste_archiwum.html). Group id "04-2022" (leading zero), 21 items.
  Ids: 14-04 164150 (chain base), 15-04 164157, 19-04 164161 (rejected, headed 18.04), 20-04 164168, 21-04 164169, 22-04 164172 (+ 164174 Tygodnik), 25-04 164175,
  26-04 164181, 27-04 164189, 28-04 164192, 29-04 164198. Downloads https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (curl -L, browser UA,
  all 200 first try; dl/erste/fetch.log). irs_src.url carries the archive's time<YYYYMMDDhhmmss> form. PDFs 3 pages; page 2 tables; footnote "Informacje odnoszą się
  do stawek kupna na rynku międzybankowym na koniec dnia" (bid) and "Źródło: Refinitiv, Datastream" in every daily. Header formats dd/mm/yyyy or dd.mm.yyyy.
- Upload stamp / PDF CreationDate (CEST): 15 Apr 09:17:41 / 08:28:06; 19 Apr 09:41:47 / 09:24:11; 20 Apr 09:21:38 / 08:50:09; 21 Apr 09:18:31 / 09:01:28;
  22 Apr 09:10:43 / 08:36:16; 25 Apr 09:13:43 / 08:18:37; 26 Apr 09:26:23 / 08:36:14; 27 Apr 09:28:26 / 08:47:07; 28 Apr 09:14:19 / 08:22:26; 29 Apr 08:40:38 / 07:34:40.
- NBP table A (api.nbp.pl, dl/nbp): Santander EUR and USD fixing columns = NBP table of C on every R (asserted; R 22 = 077/A of 21 Apr).
- strefainwestorow.pl: PAP tables dl/si/tab (13-22, 25-29 Apr, 2 and 4 May; 16-18 Apr 404); FX/FI pieces dl/si/fx (23 pieces 14 Apr - 2 May, slugs dl/si/fx/fx_slugs.txt)
  from the listing https://strefainwestorow.pl/wiadomosci?page=N, pages 2612-2642 = 30 Apr..14 Apr 2022 on 10 Dec 2026 (dl/si/list/all_links.txt). Sequential
  fetches; a few proxy resets (retried). Piece count per C: 2 per day on every C (14 Apr: 10:08, 16:37; ... 28 Apr: 10:14, 16:04); 1 piece on 15 Apr (11:40, bond
  quotes marked "*"), 3 on 29 Apr.
- BondSpot fixing (www.bondspot.pl/fixing_obligacji?date=YYYYMMDD, dl/bondspot, bondspot_fix.json) for the 9 C: cross-check only.
- US Treasury par curve April 2022 (dl/ust/ust_202204.csv; rows <= C only; no 15 Apr row).

## A. Santander tables (main values)
- PL IRS 1/2/3/4/5/8/10Y by C: 14/04 6.50/6.42/6.15/5.91/5.76/5.43/5.30; 19.04 6.69/6.57/6.32/6.11/5.94/5.60/5.47; 20.04 6.70/6.52/6.27/6.03/5.89/5.57/5.47;
  21.04 6.93/6.71/6.45/6.21/6.03/5.75/5.59; 22/04 7.13/6.96/6.70/6.42/6.25/5.89/5.77; 25/04 7.03/6.86/6.60/6.35/6.16/5.80/5.68; 26/04 7.06/6.86/6.59/6.34/6.16/5.77/5.64;
  27/04 7.12/6.91/6.62/6.37/6.19/5.82/5.70; 28/04 7.26/7.05/6.78/6.53/6.35/5.99/5.85. IRS 7Y null (never published). FRA 1x4 6.41, 6.57, 6.51, 6.70, 6.86, 6.76, 6.78,
  6.82, 6.93. CDS 5Y PL 80, 80, 80, 82, 82, 82, 82, 82, 82. PL-Bund 10Y 511, 540, 525, 530, 540, 538, 532, 535, 542.
- PL-Bund Santander vs Bloomberg PL10Y-DE10Y (spreadcheck.log): 511/512, 540/535, 525/524, 530/526, 540/534, 538/536, 532/530, 535/537, 542/544 (-6..+5bp).

## B. PAP/Bloomberg tables
- R editions: 19 Apr 06:39 (+ alt 15 Apr 06:38), 20 06:35, 21 06:37, 22 06:37, 25 06:37, 26 06:34, 27 06:38, 28 06:49, 29 06:43 - all before 09:00 of R.
- Cross-check (scripts/asof.py, xcheck.log, 13 Apr - 4 May editions): EU/CEE rows 0 conflicts on any C except none-C dates around the holidays (HU 5D cols skip
  the Easter days; 3-4 May holiday 5D shifts); TR 2Y/5Y 1bp noise and TR 10Y frozen; JP/US "conflicts" are live current cols vs next-day 1D cols (expected).
- **R 19 Easter**: R edition rows PL, CZ, IE, IT, PT, ES, DE, FR, UK: current col = 18 Apr print = 1D col = 14 Apr close carried (their 5D cols differ from the 15 Apr
  edition's, so Bloomberg booked 15/18 Apr prints) -> after_C, d1 = C. HU: no holiday prints (19 Apr arrays identical to 15 Apr ones) -> current = C. TR: Turkish
  sessions 15 and 18 Apr -> after_C; d1 holds the C close from the 15 Apr edition current col (21.34/23.72; this edition's 1D col 21.14/23.40 is 15 Apr). JP/US live,
  1D = 18 Apr closes: c_close from the 15 Apr edition 1D col (US 2.45/2.79/2.83 vs Treasury 14 Apr 2.47/2.79/2.83). Alt `pap_table_0415_edition`: all 11 EU/CEE/TR
  current cols = 14 Apr closes. `pap_extra` explains the Easter source in the builder's date string.
- Identical consecutive closes (flat.log, not flagged): HU 3Y/5Y 21 Apr = 22 Apr (R 25); JP repeats (JGB 10Y pinned at 0.25). papcopy.log: JP 2Y/10Y arrays
  repeat on 22, 25, 29 Apr editions (live row, not used); US 1D/5D copy on 29 Apr (flagged, see above); TR 2Y/5Y identical arrays only in the 2 and 4 May editions (post).
- PL generics vs BondSpot fixing (~11:00): 2Y tracks PS0424 (+4..+13bp; DS1023 fixes 28-54bp lower), 5Y tracks PS0527 (0..+13bp), 10Y DS0432 (0..+12bp; intraday moves
  after the fixing). PL C closes (2Y/5Y/10Y): 14 Apr 6.22/6.50/5.96; 19 6.49/6.81/6.26; 20 6.38/6.66/6.10; 21 6.52/6.72/6.21; 22 6.60/6.81/6.31; 25 6.51/6.70/6.20;
  26 6.46/6.60/6.12; 27 6.50/6.65/6.17; 28 6.66/6.83/6.34.

## C. PAP Dzień na FX/FI (last piece on C)
Each quote column was re-found in a later piece (asserted). Only the quote tables were read.

| C | published | quotes | EURPLN | USDPLN | PS0424 | PS0527 | DS0432 | re-found in |
|---|---|---|---|---|---|---|---|---|
| 14.04 | 16:37 | 16:24 | 4.6430 | 4.2998 | 6.187 | 6.49 | 5.95 | 15.04 11:40 |
| 19.04 | 15:59 | 15:25 | 4.6482 | 4.3071 | 6.43 | 6.76 | 6.22 | 20.04 10:10 |
| 20.04 | 15:55 | 15:40 | 4.6351 | 4.2776 | 6.33 | 6.61 | 6.09 | 21.04 09:19 |
| 21.04 | 16:29 | 16:03 | 4.6309 | 4.2611 | 6.435 | 6.63 | 6.13 | 22.04 09:17 (BBG +8/+9/+8: flag R 22) |
| 22.04 | 15:40 | 15:22 | 4.6351 | 4.2818 | 6.62 | 6.82 | 6.34 | 25.04 09:17 |
| 25.04 | 16:18 | 15:58 | 4.6461 | 4.3337 | 6.486 | 6.67 | 6.20 | 26.04 10:04 |
| 26.04 | 16:14 | 15:40 | 4.6522 | 4.3566 | 6.37 | 6.52 | 6.06 | 27.04 09:33 (BBG +9/+8/+6: flag R 27) |
| 27.04 | 16:20 | 16:05 | 4.7058 | 4.4614 | 6.474 | 6.64 | 6.19 | 28.04 10:14 |
| 28.04 | 16:04 | 15:50 | 4.6893 | 4.4647 | 6.51 | 6.66 | 6.18 | 29.04 09:47 (BBG +15/+17/+16: flag R 29) |

## Flags (by R)
- 19 Apr: Santander source (R daily headed 18.04, 15 Apr daily used); EUR/PLN 110 pips; PAP table Easter (alt edition); TR 10Y.
- 20 Apr: late upload (09:21); TR 10Y. - 21 Apr: late upload (09:18, PDF after open); TR 10Y. - 22 Apr: late upload (09:10); header misprint + stale FX block (EUR/PLN
  session null); PAP close early quote; TR 10Y. - 25 Apr: late upload (09:13); EUR/PLN 118 pips; TR 10Y. - 26 Apr: late upload (09:26); EUR/PLN 96 pips; TR 10Y.
- 27 Apr: late upload (09:28); EUR/PLN 523 pips; PAP close early quote; TR 10Y. - 28 Apr: late upload (09:14); TR 10Y. - 29 Apr: PAP close early quote; US row copy; TR 10Y.
Flag strings start with "Santander", "PAP table" or "PAP close".

## Gaps
- IRS 7Y null everywhere (never published). R 22: eurpln_close + session min/max/open/close null (stale block). TR 10Y c_close null (frozen row) on every R;
  R 29 US c_close null. No value filled from memory; later-published pages used only to cross-check C-dated values (next editions' 1D/5D cols, later FX/FI pieces,
  later dailies' change columns, 2 and 4 May editions).

## Note for downstream (builder)
- **R 19**: the irs block must say the tables come from the Santander Codziennik **of 15 Apr 2022** (headed 14.04.2022), not "of 19 Apr" (build_specs_dec.py's
  SRC.format(d=dmy(R)) would mislabel it). PAP rows come from the 15 Apr edition (picked by the existing > 3 after_C rule); pap_extra carries the Easter remark.
- **R 22**: header_date shows the printed "20.04.2022 (sic ...)": use header 21.04.2022 in the spec; eurpln_close null.
- **TR 10Y**: the arrays are stale in every edition: drop TR 10Y from the cross-country table (the builder copies arrays of non-live rows as is).
- Benchmarks for every R: y2 PS0424, y5 PS0527, y10 DS0432 (pap_close.bonds keyed by these tickers).
- Scripts (scripts/): erste.py, stale.py, paptab.py, asof.py, fxparse.py, build.py, schema_check.py, sim_builder.py, fetch_tab.sh, fetch_list.sh. Run:
  `python3 -I scripts/erste.py dl/erste erste_raw.json; python3 -I scripts/stale.py erste_raw.json; python3 -I scripts/paptab.py dl/si/tab paptab_raw.json;
  python3 -I scripts/fxparse.py dl/si/fx fx_raw.json; python3 -I scripts/build.py .; python3 -I scripts/schema_check.py curves_pap_2.json <templates>;
  python3 -I scripts/sim_builder.py curves_pap_2.json` (pdfinfo.txt, bondspot_fix.json, dl/nbp, dl/ust are inputs).
