# Working notes: March 2022 curves, part 2 (R 16-18, 21-25, 28-31 Mar 2022; C 15-18, 21-25, 28-30 Mar)
Output: curves_pap_2.json in this folder, keyed by R (12 R). Same schema as 2021-12/research/curves_pap_2.json (and as the March part-1 file
2022-03/research/curves_pap_1.json). Top-level key order: C, irs, fra, cds5y, pl_bund_10y, eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src,
irs_gap_note, [flags], pap_table, pap_close. No alt-edition key (no holiday on a PL C needed one).

**Schema check (schema_check.log, schema_check_all.log; scripts/schema_check.py: key order of every dict path with rows/bonds generalized, leaf types per path)
vs 2021-12 curves_pap_2 alone and vs 2021-12 curves_pap_1 + curves_pap_2 + 2022-03 curves_pap_1: 0 errors.** Notices only: the template-only optional key
`pap_table_1224_edition` (2021 Christmas alt edition) is absent. Every R has flags (12 of 12).
- Expected 2022 deviation (as in part 1): `pap_close.bonds` keys are the 2022 PAP FX/FI benchmarks **PS0424 / PS0527 / DS0432** (values = y2/y5/y10).
- Nulls: irs '7' on every R (not published); **pl_bund_10y null on R 28 Mar** (stale spread block, see A). Everything else filled.
- build.py runs 480 asserts (build.log): headers = C, archive pub date = R, URL stamp = Last-Modified + 1 h (CET) / + 2 h (CEST from 28 Mar), bid footnote and
  "Refinitiv, Datastream" present, change-column chain clean for IRS/FRA, Erste EUR and USD fixing = NBP table A of C, PAP columns/footer/rows, EU rows' current
  col = next edition's 1D col, TR 10Y frozen array, US d1 (or current col on R 21) within 3bp of the US Treasury par curve, 2 FX/FI pieces per C.

## Sources / access (all fetched 10 Dec 2026, HTTP 200 unless stated)
**Santander Bank Polska daily (Codziennik), archived at erste.pl.** dl/erste_archiwum.html (5.2 MB); group ids with a leading zero ("03-2022": 23 items, one per
PL business day; "04-2022"). Item list: erste_items_mar.txt. Ids used (pub date = R): 15 Mar 164061 (chain base, table 14/03), 16 164066, 17 164068, 18 164070,
21 164074, 22 164079, 23 164080, 24 164082, 25 164083, 28 164090, 29 164096, 30 164100, 31 164101; 1 Apr 164116 (chain end/audit only, no value used).
Control (CDS history only, no value used): 1 Mar 164025, 7 Mar 164041, 8 Mar 164046, 10 Mar 164054, 14 Mar 164057 (dl/erste_ctl).
- Download https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (scripts/fetch_erste.sh: curl -L, browser UA, retry; all first try).
  irs_src.url carries the archive href time<YYYYMMDDhhmmss> form. HEAD .hdr files saved: the stamp = Last-Modified + 1 h through 25 Mar, + 2 h from 28 Mar
  (i.e. the stamp is Warsaw local time on both sides of the 27 Mar CET->CEST switch; asserted).
- Layout identical to 2021/part 1: page 2 "Poprzednia sesja na rynku FX <C>", "Rynek stopy procentowej <C>" (dd/mm/yyyy to 28/03, dd.mm.yyyy for 29.03, 30.03),
  bonds DS1023 (2L)/DS0726 (5L)/DS0432 (10L), IRS PL/US/EZ 1,2,3,4,5,8,10L, WIBOR, FRA 1x4..6x12, "Miary ryzyka fiskalnego" CDS 5Y USD + Spread 10L.
  Footnote "**Informacje odnoszą się do stawek kupna na rynku międzybankowym na koniec dnia" (bid) and "Źródło: Refinitiv, Datastream" in every daily.
- NBP table A (api.nbp.pl, dl/nbp eur.json/usd.json): every Erste EUR and USD fixing = NBP 051/A ... 062/A/NBP/2022 of C (asserted).
- **PAP/Bloomberg table**: https://strefainwestorow.pl/wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw (no "-tabela": that slug 404s). Every calendar
  day 8 Mar - 5 Apr fetched (scripts/fetch_tab.sh; weekends 404 = x*.html; 31 Mar/1 Apr needed a retry after proxy resets). Same 13 rows, cols <R date>/1D/5D/1M/3M/12M,
  no stamp column, "Rentowności dla typowych obligacji, podane za agencją Bloomberg.(PAP Biznes)". R editions published 06:34-06:52 (17 Mar: 07:44); the
  strefainwestorow time is Warsaw local (06:3x both before and after 27 Mar).
- **PAP "DZIEŃ NA FX/FI"**: listing https://strefainwestorow.pl/wiadomosci?page=N, pages 2650-2720 fetched sequentially (10-s responses; 2651/2665/2682/2705
  needed retries; 2651 = 8-11 Apr not needed) -> dl/si/list/all_links.txt (2070 links, 3 Mar-11 Apr). p2700 = 15 Mar, p2666 = 31 Mar/1 Apr (~5 pages/day now).
  dl/si/fx: 28 pieces 15 Mar-1 Apr (2 per day, every day; fx_slugs.txt).
- Cross-check data (C-dated values only): US Treasury par curve 2022 (dl/ust/ust_2022.csv -> ust_mar.json); BondSpot fixing yields from the repo file
  2021-12/hindsight_fixings_2022-01-03_2022-04-08.json (PS0424, PS0527, DS0432, DS1023, DS0726 by C; read only to cross-check C-dated levels).
  The 2022-master is still absent from the checkout.

## A. Santander tables (main values)
- Every R daily: both headers = C; change-column chain (stale.log, 42 checks per step: PL/US/EZ IRS, FRA, CDS and 10Y spreads of 7 countries)
  14/03 -> 15/03 -> ... -> 30/03 -> 31/03: **IRS and FRA chain clean every step**. Misses only in the spread block:
  - **25/03 table (28 Mar daily): the 10Y-spread column is a copy of the 24/03 column** (PL 488/+17, HU 613/+10, ES 89/-2, PT 78/-2; FR/IT/IE also unchanged level)
    -> **pl_bund_10y null for R 28** (2021 precedent: stale spread -> null), flagged. The 29 Mar daily (28/03) prints PL 493 with change +7 (implying ~486 at 25/03;
    audit only, not used). Bloomberg PL10Y-DE10Y at C 25 Mar = 484bp (pap_table rows).
  - 31/03 table (1 Apr daily, outside scope) repeats the 30/03 spread column the same way (not used; R 31's 30/03 value 456 is fresh: chain 29.03 -> 30.03 clean).
  - HU spread 0 in the 15/03 table (misprint as in Feb; not used).
- PL IRS 2/5/10Y and FRA 1x4 by C: see table below. IRS 7Y not published: null; irs_gap_note set.
- PL-Bund 10Y Erste vs Bloomberg PL10Y-DE10Y (pap_table c_close, bp): 15/03 463/460, 16/03 437/435, 17/03 437/435, 18/03 437/433, 21/03 450/445, 22/03 457/457,
  23/03 471/470, 24/03 488/486, 25/03 null(stale 488)/484, 28/03 493/492, 29.03 458/459, 30.03 456/452 (asserted within 6bp). The 437 three days running (16-18/03)
  chains (changes -26, 0, 0) and matches BBG (435/435/433), so not treated as stale.
- **CDS 5Y PL**: 80 with change 0 in every table 28/02-18/03, 83 (change +2; level diff +3) on 21/03, 83/0 to 25/03, 81 (change -1; diff -2) on 28/03, 81/0 to 30/03;
  Hungary 100/0 since 03.03 while ES/IT/PT/IE move. Part 1 flagged it stale on every R; it does move here, but only three times in five weeks with change columns
  that do not match the level steps. Kept as published (int), **flagged on every R** ("Erste CDS stale" when change 0, "Erste CDS low-frequency" on R 22 and R 29).
  Flag texts reference only tables up to C (no later levels).
- EUR/PLN: Erste close vs last PAP quote (pips): 15/03 -95, 16/03 -247, 17/03 -124, 18/03 -60, 21/03 -36, 22/03 -29, 23/03 -40, 24/03 +84, 25/03 -162, 28/03 -43,
  29.03 +84, 30.03 -125: flagged when >= 60 pips (part-1 rule; 9 R). No FX block repeats the previous table. On 23/03 the PAP 15:53 quote 4.714 is 9 pips above
  the Erste session max 4.7131 (flagged R 24 as a feed difference).
- Santander bond table (DS1023/DS0726/DS0432) used only in pap_close notes. NB its 25/03 DS1023 and DS0726 cells repeat 24/03 with change 0 (DS0432 moves): not used.
- **Upload stamps (all after 09:00, Warsaw time)**: 16 09:09:19, 17 09:08:52, 18 09:14:08, 21 09:06:25, 22 09:20:25, 23 09:18:24, 24 09:17:36 (recorded in irs_src.upload);
  **flagged (> 24 min, part-1/2021 rule): 25 Mar 09:26:15, 28 Mar 09:24:55 (24 min 55 s; PDF created 09:03:24 CEST, after the open), 30 Mar 10:01:43 (PDF created
  09:01:20 CEST, after the open), 31 Mar 09:25:25.** PDF CreationDate (UTC in irs_src.created) 06:39-07:43Z.

## B. PAP/Bloomberg tables
- As-of model (scripts/xcheck.py -> xcheck.log; 148 OK checks): EU/CEE/TR/UK rows current = C close (equals the next edition's 1D col and the 5D col of the edition
  7 days later); JP/US live (current = R morning quote, d1 = 1D col = C close; 1D col = the 5D col 6 days later). Conflicts only: TR 10Y (frozen), HU 15.03/16.03
  copies (holidays), and the 15.03 JP/US vs 21.03 5D col (part-1 note).
- **TR 10Y array [20.9, 20.83, 21.43, 22.68, 18.69, 12.58] frozen in every edition 24 Feb - 5 Apr**: flag on every R; TR 2Y/5Y fresh.
- **R 16 (C 15 Mar): HU has no C print** - 14 Mar 2022 was a Hungarian bridge rest day and 15 Mar the national holiday; the 16.03 edition repeats the 14.03/15.03 HU
  arrays (current = 11 Mar close 6.23/6.17/5.89; the 17.03 edition 1D col confirms it). Kept (latest HU close available at C), flagged. R 17: HU current = 16 Mar
  close, 1D col = the 11 Mar close (noted).
- **R 21 (C 18 Mar, R = Japanese holiday)**: JP arrays are a copy of the 18.03 edition and the US row is not yet live (06:37 CET = 01:37 New York, Tokyo shut):
  US current col 1.94/2.14/2.15 = the 18 Mar close (UST par 1.97/2.14/2.14; = 25.03 edition 5D col), US 1D col 1.91/2.14/2.17 = the 17 Mar close (= 18.03 edition 1D col).
  **JP and US marked live=false, c_close = current col** (JP current -0.02/0.04/0.21 = 18 Mar close). Both flagged. The builder replaces US with the UST curve anyway;
  with live=false it now keeps the JP row (current col = C close).
- **R 22 (C 21 Mar, Japanese holiday)**: JP live, d1 = 1D col = the 18 Mar JGB close carried; flagged.
- US d1 minus UST par (bp, 2Y/5Y/10Y): 15/03 0/+1/-1, 16/03 -1/0/-1, 17/03 -3/-3/-3, 18/03 (current col) -3/0/+1, 21/03 -2/-1/-3, 22/03 -2/+1/0, 23/03 -3/-2/-3,
  24/03 +1/+3/+3, 25/03 -3/0/-1, 28/03 -2/+2/0, 29/03 +1/+1/-2, 30/03 0/0/0. Times in US notes use New York = Warsaw - 5 h for 14-25 Mar editions, - 6 h from 28 Mar.
- PL generics vs BondSpot fixing of C (PL row notes, bp, 2Y-PS0424/5Y-PS0527/10Y-DS0432): 15/03 +15/+15/+8, 16/03 +7/+10/+4, 17/03 +3/+9/+5, 18/03 -1/+8/+3,
  21/03 +7/+8/+5, 22/03 +11/+2/+6, 23/03 +8/+4/+5, 24/03 +4/+4/+3, 25/03 +6/+8/+5, 28/03 +3/+5/+4, 29/03 +11/+4/+4, 30/03 +1/-5/-1 (BBG 5Y usually above PS0527,
  a longer generic as noted in part 1; 10Y tracks DS0432). Constituents not identified; no roll seen.
- No UK, DE, FR, IT, ES, PT, IE, CZ, PL, TR or US market holidays on a C in the window (verified via table continuity); 15 Mar HU (and 14 Mar bridge), 21 Mar JP.

## C. PAP Dzień na FX/FI (last piece on C)
Benchmarks in every piece 15 Mar-1 Apr: PS0424 (2Y; 3 decimals, sometimes 2), PS0527 (5Y), DS0432 (10Y). Quote tables only were read.

| C | published | quotes | EURPLN | USDPLN | PS0424 | PS0527 | DS0432 | re-found in | BBG-PAP bp |
|---|---|---|---|---|---|---|---|---|---|
| 15.03 | 16:19 | 15:55 | 4.7152 | 4.2913 | 5.32 | 5.30 | 4.88 | **not re-found** (16.03 pieces carry a 1 Mar column) | +7/+10/+5 |
| 16.03 | 16:27 | 16:01 | 4.6864 | 4.2533 | 5.162 | 5.07 | 4.72 | 17.03 09:47 | +4/+10/+2 |
| 17.03 | 16:12 | 15:52 | 4.6864 | 4.2294 | 5.138 | 5.04 | 4.69 | 18.03 09:57 | +2/+8/+5 |
| 18.03 | 16:07 | 15:40 | 4.7097 | 4.2715 | 5.13 | 5.03 | 4.68 | 21.03 09:48 (2-decimal rounding) | 0/+7/+2 |
| 21.03 | 16:18 | 16:04 | 4.6984 | 4.2550 | 5.303 | 5.23 | 4.86 | 22.03 09:37 | +7/+10/+6 |
| 22.03 | 16:29 | 16:14 | 4.6820 | 4.2445 | 5.48 | 5.43 | 5.04 | 23.03 09:49 | +4/+3/+4 |
| 23.03 | 16:22 | 15:53 | 4.7140 | 4.2918 | 5.40 | 5.48 | 5.11 | 24.03 10:24 | +6/+6/+6 |
| 24.03 | 16:54 | 16:26 | 4.7399 | 4.3073 | 5.67 | 5.73 | 5.37 | 25.03 09:55 | +3/+3/+2 |
| 25.03 | 16:08 | 15:58 | 4.7201 | 4.2846 | 5.663 | 5.75 | 5.38 | 28.03 10:13 | +6/+9/+5 |
| 28.03 | 16:18 | 16:07 | 4.7090 | 4.2927 | 5.786 | 5.89 | 5.49 | 29.03 09:58 | +1/+4/+1 |
| 29.03 | 16:40 | 16:04 | 4.6551 | 4.1863 | 5.522 | 5.59 | 5.20 | 30.03 10:15 | +4/+2/+2 |
| 30.03 | 16:38 | 16:26 | 4.6525 | 4.1686 | 5.51 | 5.59 | 5.18 | 31.03 09:47 | -1/-5/-1 |

- **C 15 Mar (R 16)**: both 16 Mar pieces print previous-session columns copied from 1 Mar ("wtorek 16.08": EUR/PLN 4.7293, 3.91/4.16/3.99), so the 15:55 quote
  cannot be confirmed by the next piece; kept from the 15 Mar piece (its text also gives "O godzinie 15.55"), consistent with Bloomberg/BondSpot; flagged.
- Early pieces (quotes before 16:00) noted in pap_close.note: 15, 17, 18, 23, 25 Mar. No large BBG-PAP gap (max +10bp on the 5Y, the longer BBG generic).

| R | C | Erste id | header | created | upload | PAP table | FX/FI pub/quotes | PS0424/PS0527/DS0432 | PAP EUR/PLN | Erste close | BBG PL 2/5/10 | IRS PL 2/5/10 | FRA 1x4 | spread | CDS | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2022-03-16 | 2022-03-15 | 164066 | 15/03/2022 | 08:35:08 CET | 09:09:19 | 06:42 | 16:19/15:55 | 5.32/5.3/4.88 | 4.7152 | 4.7057 | 5.39/5.4/4.93 | 5.6/4.95/4.53 | 5.06 | 463 | 80 | 5 |
| 2022-03-17 | 2022-03-16 | 164068 | 16/03/2022 | 08:30:57 CET | 09:08:52 | 07:44 | 16:27/16:01 | 5.162/5.07/4.72 | 4.6864 | 4.6617 | 5.2/5.17/4.74 | 5.53/4.87/4.47 | 5.12 | 437 | 80 | 3 |
| 2022-03-18 | 2022-03-17 | 164070 | 17/03/2022 | 08:43:28 CET | 09:14:08 | 06:37 | 16:12/15:52 | 5.138/5.04/4.69 | 4.6864 | 4.674 | 5.16/5.12/4.74 | 5.55/4.9/4.51 | 5.14 | 437 | 80 | 3 |
| 2022-03-21 | 2022-03-18 | 164074 | 18/03/2022 | 08:26:04 CET | 09:06:25 | 06:37 | 16:07/15:40 | 5.13/5.03/4.68 | 4.7097 | 4.7037 | 5.13/5.1/4.7 | 5.56/4.92/4.52 | 5.16 | 437 | 80 | 5 |
| 2022-03-22 | 2022-03-21 | 164079 | 21/03/2022 | 08:34:43 CET | 09:20:25 | 06:52 | 16:18/16:04 | 5.303/5.23/4.86 | 4.6984 | 4.6948 | 5.37/5.33/4.92 | 5.67/5.03/4.64 | 5.2 | 450 | 83 | 3 |
| 2022-03-23 | 2022-03-22 | 164080 | 22/03/2022 | 08:22:14 CET | 09:18:24 | 06:52 | 16:29/16:14 | 5.48/5.43/5.04 | 4.682 | 4.6791 | 5.52/5.46/5.08 | 5.81/5.22/4.83 | 5.29 | 457 | 83 | 2 |
| 2022-03-24 | 2022-03-23 | 164082 | 23/03/2022 | 08:12:43 CET | 09:17:36 | 06:37 | 16:22/15:53 | 5.4/5.48/5.11 | 4.714 | 4.71 | 5.46/5.54/5.17 | 5.84/5.27/4.9 | 5.29 | 471 | 83 | 3 |
| 2022-03-25 | 2022-03-24 | 164083 | 24/03/2022 | 08:36:25 CET | 09:26:15 | 06:38 | 16:54/16:26 | 5.67/5.73/5.37 | 4.7399 | 4.7483 | 5.7/5.76/5.39 | 5.89/5.41/5.05 | 5.33 | 488 | 83 | 4 |
| 2022-03-28 | 2022-03-25 | 164090 | 25/03/2022 | 09:03:24 CEST | 09:24:55 | 06:38 | 16:08/15:58 | 5.663/5.75/5.38 | 4.7201 | 4.7039 | 5.72/5.84/5.43 | 5.94/5.46/5.08 | 5.4 | null | 83 | 5 |
| 2022-03-29 | 2022-03-28 | 164096 | 28/03/2022 | 08:39:37 CEST | 09:11:53 | 06:35 | 16:18/16:07 | 5.786/5.89/5.49 | 4.709 | 4.7047 | 5.8/5.93/5.5 | 6.0/5.46/5.05 | 5.47 | 493 | 81 | 2 |
| 2022-03-30 | 2022-03-29 | 164100 | 29.03.2022 | 09:01:20 CEST | 10:01:43 | 06:38 | 16:40/16:04 | 5.522/5.59/5.2 | 4.6551 | 4.6635 | 5.56/5.61/5.22 | 5.8/5.21/4.8 | 5.42 | 458 | 81 | 4 |
| 2022-03-31 | 2022-03-30 | 164101 | 30.03.2022 | 08:57:15 CEST | 09:25:25 | 06:34 | 16:38/16:26 | 5.51/5.59/5.18 | 4.6525 | 4.64 | 5.5/5.54/5.17 | 5.77/5.16/4.74 | 5.42 | 456 | 81 | 4 |

## Flags (by R) - strings start with "Erste", "PAP table" or "PAP close" (part-1 style)
- Every R: Erste CDS stale / low-frequency; PAP table TR 10Y frozen.
- 16 Mar: PAP table HU no C print (HU holidays 14-15 Mar); PAP close not re-found (16.03 pieces carry a 1 Mar column); Erste FX close -95 pips vs PAP.
- 17 Mar: Erste FX -247 pips. - 18 Mar: Erste FX -124 pips.
- 21 Mar: PAP table JP not live (holiday, copy of 18.03), US not live (current col = C close); Erste FX -60 pips.
- 22 Mar: Erste CDS moves (+2, low-frequency); PAP table JP no C print (holiday). - 23 Mar: none besides every-R flags.
- 24 Mar: PAP close EUR/PLN 9 pips above the Erste session max. - 25 Mar: late upload 09:26; Erste FX +84 pips.
- 28 Mar: late upload 09:24:55 (PDF created 09:03 CEST); **Erste spread block stale -> pl_bund_10y null**; Erste FX -162 pips.
- 29 Mar: Erste CDS moves (-1). - 30 Mar: **late upload 10:01:43** (PDF created 09:01 CEST); Erste FX +84 pips. - 31 Mar: late upload 09:25; Erste FX -125 pips.

## Gaps
- IRS 7Y null for all R (not published). pl_bund_10y null for R 28 (stale column; no other C-dated Refinitiv spread source sought; BBG PL10Y-DE10Y 484bp in pap_table).
- CDS 5Y is a low-frequency/frozen print throughout (kept, flagged); no alternative C-dated CDS source sought.
- Original 2022 distribution times of the Santander daily unknown (archive upload stamps used; all after 09:00).
- C 15 Mar PAP quote is single-source (not confirmable by the next piece).
- Nothing filled from memory. Later editions/pieces/dailies (to 5 Apr) and the hindsight fixing file were read only to confirm C-dated values (1D/5D cols,
  previous-session columns, change columns, BondSpot fixings of C); no later commentary used. Post-R facts inside flags/notes are marked "[post-R, audit only]"
  or are later-edition column references in the 2021 "C close equal in ..." style.

## Files
- Raw parses: erste_raw.json, erste_ctl_raw.json, paptab_raw.json, fx_raw.json, ust_mar.json, erste_items_mar.txt; logs stale.log, xcheck.log, build.log,
  schema_check.log, schema_check_all.log.
- Downloads: dl/erste_archiwum.html, dl/erste (PDF, .txt, .hdr, fetch.log), dl/erste_ctl, dl/si/list (+ all_links.txt), dl/si/tab, dl/si/fx (+ fx_slugs.txt), dl/nbp, dl/ust.
- Scripts: fetch_erste.sh, fetch_tab.sh, fetch_list.sh, erste.py, stale.py, paptab.py, xcheck.py, fxparse.py, build.py, schema_check.py.
  Run: python3 -I scripts/erste.py dl/erste erste_raw.json; python3 -I scripts/stale.py erste_raw.json; python3 -I scripts/paptab.py dl/si/tab paptab_raw.json;
  python3 -I scripts/xcheck.py paptab_raw.json; python3 -I scripts/fxparse.py dl/si/fx fx_raw.json; python3 -I scripts/build.py $PWD;
  python3 -I scripts/schema_check.py curves_pap_2.json <2021-12 curves_pap_2.json> [more templates].

## Note for downstream (build_specs)
- src_label as part 1 (irs_src.publisher "Santander Bank Polska daily (Codziennik) of DD Mon 2022, archived at erste.pl"; Refinitiv bid).
- R 28: pl_bund_10y null -> the spread line needs the null case (or use BBG PL10Y-DE10Y from pap_table, labelled).
- R 21: JP/US live=false (current col = C close). The builder's US comes from the UST curve; JP row now kept for R 21 only.
- cds5y: consider presenting as "last printed, not refreshed" (see flags).
