# Working notes: January 2022 curves, part 2 (R 17-21, 24-28, 31 Jan 2022; C 14, 17-21, 24-28 Jan)
Output: curves.json in this folder, keyed by R (11 R). Schema = 2021-12/research/curves_pap_2.json. Top-level key order: C, irs, fra, cds5y, pl_bund_10y,
eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src, irs_gap_note, [flags], pap_table, pap_close. No alt-edition key (none needed).

**Schema check (schema.log; scripts/schema_check.py: key order of every dict, generalized row/bond paths, leaf types) vs 2021-12 curves_pap_2.json: 0 errors,
1 notice**; same result vs curves_pap_1+2 together (schema_both.log). The notice: **`pap_close.bonds` keys are PS0424 / PS1026 / DS0432 for R 28 and R 31**
(PAP changed its 2Y benchmark on 27 Jan, see C); R 17-27 keep DS1023 / PS1026 / DS0432 as in December. No null Santander field except IRS 7Y (never published).
build.py runs 584 asserts (build.log).

Content summary
- **Santander dailies exist for every R, tables headed C (both FX and "Rynek stopy procentowej" headers asserted), change-column chain clean**
  (stale.log: 13/01 -> 14/01 -> ... -> 31/01, 40 checks per step (IRS PL/US/EZ, FRA, WIBOR, bonds, CDS, spread), 480 checks, 0 misses; no FX row repeats).
  13/01 base (14 Jan daily, id 163863) and the 1 Feb daily (id 163910, headed 31/01) used only for the chain test.
- **Every January daily was uploaded after 09:00** (archive URL stamps 09:13-09:48 CET). Following METHOD_curves (flag > 24 min; shorter delays recorded in
  irs_src.upload only): **flagged R 21 (09:40), 24 (09:31), 25 (09:25), 26 (09:41), 27 (09:48; PDF created 09:42:39 CET, i.e. after the open), 28 (09:34)**;
  R 17, 18, 19, 20, 31 recorded only (13-17 min). Values used in all cases (2026/Dec precedent). Note Dec part 2 flagged every delay > 0: the downstream
  may want to align the threshold.
- **PAP/Bloomberg table** on strefainwestorow.pl (2021-style slug without "-tabela"), one edition every weekday, all published 06:33-06:54 CET of R,
  header col = R date, cols current/1D/5D/1M/3M/12M, 13 rows (PL, HU 3Y, CZ, TR, IE, IT, PT, ES, DE, FR, UK, JP, US), no stamp column, Bloomberg footnote.
- **US holiday 17 Jan (MLK)**: R 18 US row 1D col 0.97/1.56/1.78 = the 14 Jan close carried (flagged). No other holiday in the part-2 window (UK/TARGET/JP open).
- **PAP FX/FI 2Y benchmark changed from DS1023 to PS0424 on 27 Jan 2022** (first in the 27 Jan 10:12 piece); 5Y PS1026 and 10Y DS0432 unchanged all month.

## Sources / access (all fetched 10 Dec 2026, HTTP 200 unless noted)
- Erste archive https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum (dl/erste_archiwum.html, 5.2 MB). Group "01-2022" = 19 items (3 Jan - 31 Jan; part-1 ids
  are part 1's business); ids used here: 14-01 163863 (chain base), 17-01 163868,
  18-01 163871, 19-01 163872, 20-01 163875, 21-01 163876, 24-01 163881, 25-01 163890, 26-01 163891, 27-01 163892, 28-01 163893, 31-01 163901; 01-02 163910
  (group 02-2022, chain end only). Downloads https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (scripts/fetch_erste.sh; all 200 first try;
  dl/erste/fetch.log). irs_src.url carries the archive's time<YYYYMMDDhhmmss> form (= HTTP Last-Modified + 1 h, CET). PDFs: 3 pages, page 2 = tables, same
  layout as Dec 2021; footnote "**Informacje odnoszą się do stawek kupna na rynku międzybankowym na koniec dnia" (bid) and "Źródło: Refinitiv, Datastream"
  asserted in every daily. Headers dd/mm/yyyy (14/01, 28/01) or dd.mm.yyyy (17-27 Jan).
- publisher label: "Santander Bank Polska daily (Codziennik) of D Jan 2022, archived at erste.pl" (as the January brief asks; Dec part 2 omitted the date).
- Santander EUR/PLN and USD/PLN fixing column = NBP table A of C on every C (asserted; api.nbp.pl, dl/nbp; 009/A ... 019/A/NBP/2022).
- strefainwestorow.pl PAP tables: dl/si/tab, every calendar day 10 Jan - 8 Feb 2022 (scripts/fetch_tab.sh; x*.html = 404 on weekends). Publication time =
  page <time> = og:updated_time (asserted equal).
- PAP "DZIEŃ NA FX/FI": listing pages https://strefainwestorow.pl/wiadomosci?page=2766..2806 (= 4 Feb back to 11 Jan 2022 on 10 Dec 2026; dl/si/list, 4 pages
  needed a retry after proxy resets); 26 pieces 14 Jan - 1 Feb (dl/si/fx, slugs in fx_slugs.txt), **exactly 2 per day** (morning ~09:40-10:30, afternoon
  15:43-16:52). Sequential fetching only.
- US Treasury par yield curve 2022 (dl/ust/ust_202201.csv; rows <= C only used).
- **Gap: no BondSpot fixing file for January 2022** (the 2022 master is not available to me); PL generics are cross-checked against Santander's Refinitiv bid
  bond table (DS1023/DS0726/DS0432) instead.

## A. Santander tables (main values)
Direct reads for every R. IRS 7Y not published: null; irs_gap_note set.

| C | PL IRS 1/2/3/4/5/8/10Y | FRA 1x4 | CDS 5Y | PL-Bund | EURPLN close | fixing (NBP) | PDF created CET | upload CET | flag |
|---|---|---|---|---|---|---|---|---|---|
| 14/01 | 3.69/3.91/3.91/3.88/3.86/3.78/3.78 | 3.15 | 41 | 411 | 4.5334 | 4.5372 | 08:45:58 | 09:16:59 | - |
| 17.01 | 3.73/3.91/3.92/3.90/3.90/3.86/3.88 | 3.14 | 42 | 412 | 4.5206 | 4.5201 | 08:41:17 | 09:13:24 | - |
| 18.01 | 3.76/3.95/3.96/3.93/3.94/3.90/3.91 | 3.16 | 42 | 417 | 4.5320 | 4.5275 | 08:59:36 | 09:17:18 | - |
| 19.01 | 3.72/3.88/3.88/3.86/3.86/3.83/3.84 | 3.16 | 43 | 408 | 4.5215 | 4.5279 | 08:59:42 | 09:16:20 | - |
| 20.01 | 3.68/3.83/3.83/3.81/3.80/3.76/3.78 | 3.16 | 43 | 397 | 4.5176 | 4.5201 | 09:24:20 | 09:40:38 | late |
| 21.01 | 3.70/3.82/3.81/3.78/3.77/3.75/3.75 | 3.13 | 43 | 391 | 4.5383 | 4.5303 | 09:16:09 | 09:31:47 | late |
| 24.01 | 4.01/4.10/4.05/3.99/3.95/3.84/3.83 | 3.42 | 43 | 407 | 4.5735 | 4.5358 | 09:02:33 | 09:25:57 | late; EURPLN +85 pips |
| 25.01 | 4.00/4.11/4.07/4.01/3.97/3.87/3.87 | 3.39 | 43 | 402 | 4.5887 | 4.5821 | 09:06:24 | 09:41:00 | late |
| 26.01 | 4.05/4.21/4.14/4.05/4.00/3.88/3.89 | 3.46 | 42 | 399 | 4.5808 | 4.5920 | 09:42:39 | 09:48:07 | late (created after open) |
| 27.01 | 4.20/4.36/4.28/4.17/4.10/3.97/3.97 | 3.59 | 43 | 411 | 4.5551 | 4.5713 | 08:59:38 | 09:34:10 | late |
| 28/01 | 4.19/4.38/4.30/4.23/4.15/4.05/4.03 | 3.59 | 43 | 409 | 4.5886 | 4.5697 | 08:58:17 | 09:15:56 | - |

(C 14/01 -> R 17 ... C 28/01 -> R 31.) Note: several PDFs were created after 09:00 CET (20, 21, 24, 25, 26 Jan dailies); creation times are in irs_src.upload.
- 26.01 EUR/PLN session open = close = 4.5808 (min 4.5797, max 4.5963): printed so; not a copy (chain and other cells move); noted only.
- PL-Bund spread Santander vs BBG PL10Y-DE10Y (spreadcheck.log): 411/406, 412/410, 417/412, 408/403, 397/394, 391/391, 407/405, 402/399, 399/399, 411/409,
  409/410 (within -1..+5bp).
- US IRS for 17.01 (US holiday): changes +4/+4/+4/+2/0/-2/0 bp (thin marks); noted in the R 18 flag.

## B. PAP/Bloomberg tables
- R editions: 17 Jan 06:37, 18 06:47, 19 06:47, 20 06:44, 21 06:44, 24 06:42, 25 06:54, 26 06:45, 27 06:34, 28 06:44, 31 06:33 - all before 09:00 of R.
- As-of model (scripts/xcheck.py, xcheck.log, 1047 dated observations 10 Jan - 8 Feb editions): EU/CEE/TR rows current = C close, 1D = previous weekday, 5D = C - 5
  weekdays; JP/US live (current = R quote, not used; 1D = C close, 5D = R - 5 weekdays). **0 conflicts in scope**; the only 6 residual conflicts are the JP/US
  values for 7 Jan (10 Jan edition 1D col vs 14 Jan edition 5D col: part-1 territory, cause not investigated; no part-2 c_close affected).
  Monday editions (17, 24, 31 Jan): 1D col = the Friday close (confirmed by the 5D col four editions later).
- Every row note lists the later editions whose 1D/5D col re-prints its C close (asserted equal). No EU/CEE/TR row has all three closes equal to the previous
  session (no copy rows, unlike TR in Dec).
- **US 17 Jan**: R 18 US d1 = c_close = 0.97/1.56/1.78 = 14 Jan close (17 Jan edition 1D col; 24 Jan edition 5D col confirms the same "17 Jan" value). Flagged.
- US c_close (BBG) minus Treasury par curve: -6..+3bp (largest 20 Jan 2Y: 1.02 vs 1.08), in each US row note.
- PL generics vs Santander bid (BBG minus Santander, 2Y vs DS1023 / 5Y vs DS0726 / 10Y vs DS0432) in each PL row note: mostly -5..+5bp. 2Y: BBG 3.35 / 3.44 on
  27 / 28 Jan vs Santander DS1023 3.30 / 3.49 and PAP PS0424 3.332 / 3.392: which bond the Bloomberg 2Y generic tracks after the PAP switch cannot be pinned
  down without BondSpot fixings (gap). PL C closes 2Y/5Y/10Y: 14 Jan 3.14/3.87/4.01; 17 3.11/3.92/4.07; 18 3.09/3.95/4.10; 19 3.00/3.89/4.02; 20 2.96/3.82/3.92;
  21 2.94/3.77/3.84; 24 3.16/3.94/3.94; 25 3.14/3.85/3.91; 26 3.16/3.88/3.92; 27 3.35/3.96/4.03; 28 3.44/3.99/4.05.

## C. PAP Dzień na FX/FI (last piece on C)
Each quote column was re-found in the next piece's previous-session column (same weekday + time; EUR/PLN, USD/PLN, 3 bonds within 0.005, asserted). Only the
quote tables were read. Every PAP EUR/PLN quote lies inside the Santander session min-max (asserted).

| C | published | quotes | EURPLN | USDPLN | 2Y (ticker) | PS1026 | DS0432 | BBG - PAP bp | Santander close - PAP (pips) | re-found in |
|---|---|---|---|---|---|---|---|---|---|---|
| 14.01 | 16:52 | 16:28 | 4.5391 | 3.9730 | 3.13 (DS1023) | 3.86 | 4.00 | +1/+1/+1 | -57 | 17.01 10:22 |
| 17.01 | 16:30 | 16:15 | 4.5264 | 3.9693 | 3.072 (DS1023) | 3.88 | 4.04 | +4/+4/+3 | -58 | 18.01 09:42 |
| 18.01 | 15:43 | 15:30 | 4.5283 | 3.9848 | 3.073 (DS1023) | 3.93 | 4.09 | +2/+2/+1 | +37 | 19.01 09:39 |
| 19.01 | 16:47 | 16:06 | 4.5257 | 3.9882 | 2.984 (DS1023) | 3.88 | 4.02 | +2/+1/0 | -42 | 20.01 09:42 |
| 20.01 | 16:29 | 16:17 | 4.5218 | 3.9906 | 2.931 (DS1023) | 3.81 | 3.90 | +3/+1/+2 | -42 | 21.01 09:48 |
| 21.01 | 16:14 | 15:52 | 4.5378 | 4.0012 | 2.904 (DS1023) | 3.75 | 3.82 | +4/+2/+2 | +5 | 24.01 09:59 |
| 24.01 | 15:48 | 15:36 | 4.5650 | 4.0420 | 3.147 (DS1023) | 3.94 | 3.91 | +1/0/+3 | **+85** | 25.01 09:42 |
| 25.01 | 16:29 | 16:00 | 4.5919 | 4.0731 | 3.118 (DS1023) | 3.84 | 3.88 | +2/+1/+3 | -32 | 26.01 09:45 |
| 26.01 | 16:08 | 15:46 | 4.5860 | 4.0608 | 3.134 (DS1023) | 3.85 | 3.92 | +3/+3/0 | -52 | 27.01 10:12 (row labelled PS0424) |
| 27.01 | 16:32 | 15:48 | 4.5545 | 4.0810 | 3.332 (PS0424) | 3.96 | 4.01 | +2/0/+2 | +6 | 28.01 10:34 |
| 28.01 | 16:22 | 16:08 | 4.5907 | 4.1170 | 3.392 (PS0424) | 3.98 | 4.04 | +5/+1/+1 | -21 | 31.01 09:48 (row labelled DS1023, 3,39) |

- **Benchmark change**: the 27 Jan 10:12 piece is the first to label the 2Y row PS0424 (its older columns 3,134/3,124 are the 26 Jan DS1023 quotes); the 27 Jan
  16:32 piece footnotes its 26 Jan column "*Notowania dla benchmarku DS1023". The 31 Jan 09:48 and 1 Feb 09:42 morning pieces still print the label "DS1023" but
  with PS0424 values (template carry-over); the afternoon pieces print PS0424. No other benchmark note in the window. pap_close.y2 = the 2Y line PAP quoted
  on C (DS1023 for C <= 26 Jan, PS0424 for C 27-28 Jan); bonds keyed by the actual ticker.
- PAP close flag rule (quote before 16:00 AND BBG - PAP >= 5bp): never met (early quotes 18 Jan 15:30, 21 Jan 15:52, 24 Jan 15:36, 26 Jan 15:46, 27 Jan 15:48
  all within 0-4bp). 28 Jan +5bp on 2Y is a 16:08 quote on a different bond: noted only.
- Santander EUR/PLN close vs PAP quote: flagged when >= 60 pips (part-1/METHOD rule): only R 25 (C 24 Jan, +85 pips; the zloty weakened into the close,
  Santander max 4.5747). -57/-58 (R 17/18) just below the threshold.

## Flags (by R) - strings start with "Santander" or "PAP table"
- 17 Jan: none (upload 17 min late, recorded only). - 18 Jan: PAP table US 17 Jan holiday (14 Jan close carried). - 19, 20 Jan: none (13-17 min, recorded).
- 21 Jan: Santander late upload 09:40. - 24 Jan: late upload 09:31. - 25 Jan: late upload 09:25; Santander EUR/PLN +85 pips vs PAP. - 26 Jan: late upload 09:41.
- 27 Jan: late upload 09:48 (PDF created 09:42 CET, after the open). - 28 Jan: late upload 09:34. - 31 Jan: none (15 min, recorded).

## Gaps
- IRS 7Y null everywhere (never published). Nothing else null.
- No BondSpot fixings for January 2022 (2022 master not available): PL generic / PAP benchmark cross-check is against Santander's Refinitiv bid table only.
- Original Santander distribution times unknown (archive upload stamps and PDF CreationDate used).
- Nothing filled from memory. Later editions/pieces/dailies (to 8 Feb tables, 1 Feb pieces, 1 Feb daily) were read only to confirm C-dated values (1D/5D cols,
  previous-session columns, change columns); no later commentary used.

## Note for downstream (builder)
- Benchmarks: y2 DS1023 for R 17-27, **PS0424 for R 28 and R 31**; y5 PS1026, y10 DS0432 throughout. pap_close.bonds keyed by these tickers.
- src_label: "Santander Bank Polska Codziennik (archived at erste.pl), Refinitiv bid"; irs_src.publisher carries the dated label.
- Late-upload flag threshold here = METHOD (> 24 min); Dec part 2 flagged any delay. Every January upload is 13-48 min after 09:00.

## Files
- Raw parses: erste_raw.json, paptab_raw.json, fx_raw.json, xcheck_obs.json; logs build.log, stale.log, xcheck.log, spreadcheck.log, schema.log, schema_both.log.
- Downloads: dl/erste_archiwum.html, dl/erste (PDF, .hdr, .txt), dl/si/list, dl/si/tab, dl/si/fx, dl/nbp, dl/ust.
- Scripts: fetch_erste.sh, fetch_tab.sh, fetch_list.sh, fetch_fx.sh, erste.py, stale.py, paptab.py, xcheck.py, fxparse.py, build.py, schema_check.py.
  Run (in this folder, W=$PWD): python3 -I scripts/erste.py dl/erste erste_raw.json; python3 -I scripts/stale.py erste_raw.json; python3 -I scripts/paptab.py
  dl/si/tab paptab_raw.json; python3 -I scripts/xcheck.py paptab_raw.json xcheck_obs.json; python3 -I scripts/fxparse.py dl/si/fx fx_raw.json;
  python3 -I scripts/build.py $W; python3 -I scripts/schema_check.py curves.json <2021-12 curves_pap_2.json>.
