# Working notes: December 2021 curves, part 1 (R 30 Nov seed, 1-3, 6-10, 13-15 Dec; C 29-30 Nov, 1-3, 6-10, 13-14 Dec)
Output: curves.json in this folder, keyed by R (12 R). Same schema as 2026-11/research/curves_pap_1.json. Top-level key order: C, irs, fra, cds5y,
pl_bund_10y, eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src, irs_gap_note, [flags], pap_table, pap_close. No alt-edition key.

**Schema check (schema_check.log): 0 errors.** scripts/schema_check.py checks key order of every dict path (rows generalized), leaf types per path and
flags position, against 2026-11 curves_pap_1+2 and all Jan-Oct 2026 curves_pap files (for precedents). Run against Nov 2026 alone it reports 12 type
"errors", all `pap_close.bonds` numeric where Nov 2026 has nulls (Jan-Mar 2026 hold numbers: precedent).
- Expected 2021 deviation (12 notices): `pap_close.bonds` keys are the 2021 PAP FX/FI benchmarks **DS1023 / PS1026 / DS0432** (values = y2/y5/y10),
  not OK0128/PS0131/DS1035 (those lines did not exist in 2021). If the consumer needs the old key set, replace bonds with the three old keys = null.
- No POLSTR/WIRON fields exist in curves.json (nothing to omit). WIBOR (O/N, T/N, SW, 2W, 1M, 3M, 6M, 1Y) is in the Santander table but, as in 2026,
  not part of the curves schema (raw values in erste_raw.json).
- All 12 R: irs '7' null (not published), all other irs/fra/eur_irs/usd_irs/cds5y/pl_bund_10y/eurpln fields filled; every pap_close numeric field filled;
  every PAP row filled (13 rows, PL..US, HU with 3Y). build.py runs 204 asserts (build.log).

## Sources / access (all fetched 8 Dec 2026, HTTP 200 unless noted)
**Santander Bank Polska daily (Codziennik), archived at erste.pl.** dl/erste_archiwum.html (https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum,
5.2 MB). Groups "11-2021" (19 items) and "12-2021" (17 items; 1-23 Dec). One item per Polish business day; ids used:
29 Nov 163745 (chain base), 30 Nov 163748, 1 Dec 163752, 2 Dec 163755, 3 Dec 163757, 6 Dec 163762, 7 Dec 163769, 8 Dec 163773, 9 Dec 163784,
10 Dec 163787, 13 Dec 163790, 14 Dec 163794, 15 Dec 163799; 16 Dec 163800 (audit only, chain end).
- Download https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (curl -L, browser UA; scripts/fetch_erste.sh, retry). irs_src.url
  carries the archive's time<YYYYMMDDhhmmss> form; that stamp = HTTP Last-Modified + 1 h (CET), asserted.
- 2021 layout is the same as 2026 (3 pages, Word 2016): page-2 tables "Poprzednia sesja na rynku FX <C>" (min/max/otwarcie/zamkn./fixing for EURPLN,
  USDPLN, EURUSD), "Rynek stopy procentowej <C>" with bonds DS1023 (2L) / DS0726 (5L) / DS0432 (10L), IRS PL/US/EZ 1,2,3,4,5,8,10L, WIBOR O/N..1Y,
  FRA 1x4,3x6,6x9,9x12,3x9,6x12, "Miary ryzyka fiskalnego" CDS 5Y USD + 10Y spread to Bund. Footnote "**Informacje odnoszą się do stawek kupna na
  rynku międzybankowym na koniec dnia" = **bid**, interbank, end of day; "Źródło: Refinitiv, Datastream" (asserted every R). Header date = C in every
  R daily (asserted); formats dd.mm.yyyy (decimal comma) or dd/mm/yyyy (decimal point) alternate.
- publisher label: "Santander Bank Polska daily (Codziennik) of D Mon 2021, archived at erste.pl".
- Every Erste fixing equals the NBP table A fixing of C (EUR and USD; NBP API, dl/nbp; 230/A ... 241/A), asserted.
- Chain (scripts/chain.py, erste_raw.json): 26.11 -> 29.11 -> 30/11 -> 01.12 -> 02.12 -> 03/12 -> 06/12 -> 07/12 -> 08/12 -> 09/12 -> 10/12 -> 13/12 ->
  14/12 -> 15/12: every IRS PL/US/EZ, FRA, WIBOR, bond, CDS and spread change column matches the level difference within 1bp; no block is a copy of
  the previous table. Only exception: HU spread in the 06/12 table prints "0 (-494)" (Erste misprint; not used).
**PDF CreationDate (raw +01'00', stored as UTC) / upload stamp (CET):** see table below. Seven R were uploaded after 09:00: 30 Nov (40 min), 2 Dec (35),
3 Dec (27), 13 Dec (27) -> flagged (values used, 2026 Aug R 11 / Nov R 13 precedent); 1 Dec (2 min), 14 Dec (12), 15 Dec (1) -> recorded in irs_src.upload
only (2026: 1-24 min not flagged). Caveat: in 2021 the daily was distributed by Santander; the erste.pl stamp is the archive upload time, the original
distribution time is unknown.

**PAP/Bloomberg cross-country table (2021 equivalent found).** In 2021 strefainwestorow.pl carried the same PAP Biznes table "Rentowności obligacji
wybranych państw" under the slug WITHOUT "-tabela": https://strefainwestorow.pl/wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw (the 2026
URL form returns 404 for 2021). One edition every weekday 22 Nov - 23 Dec (24 fetched, dl/si/tab), published 06:32-06:54 CET, header column = R date
(e.g. "2021-11-30"), cols current/1D/5D/1M/3M/12M, rows PL, HU(3Y), CZ, TR, IE, IT, PT, ES, DE, FR, UK, JP, US, footnote "Rentowności dla typowych
obligacji, podane za agencją Bloomberg.(PAP Biznes)". **No stamp column in any 2021 edition** (all unstamped, as 2026 from 6 Nov).
- Listing: https://strefainwestorow.pl/wiadomosci?page=N; pages 2815-2872 = 29 Dec back to 24 Nov 2021 (dl/si/list, all_links.txt). Sequential fetch only
  (parallel requests caused proxy resets).
- Mapping and cross-check (scripts/xcheck.py over the 24 editions): EU/CEE/TR rows current = C close, 1D = C-1, 5D = C-5 weekdays; JP/US rows are live
  (current = R morning, 1D = C close, 5D = R-5 weekdays): the live mapping gives 8 JP/US conflicts (all around the 23 Nov JP and 25 Nov US holidays,
  outside scope) vs 90 for the EU mapping. **0 in-scope conflicts** except the TR copies below. Conflicts outside scope: the 26 Nov edition's current col
  (25 Nov, US Thanksgiving) is 1bp off later editions for several EU rows; JP/US around 22-25 Nov.
- Every row note names the later editions (1D / 5D cols) that confirm c_close; JP/US d1 confirmed by the 5D col of the edition 5 weekdays later.
- US d1 vs US Treasury par curve (dl/ust/ust2021.csv, C-dated): within 0-3bp except 30 Nov 2Y (BBG 0.57 vs UST 0.52; Powell testimony day). The
  builder uses the Treasury curve for US anyway.
- papcopy.log (identical consecutive arrays, 22 Nov-23 Dec): in scope TR 2Y 30 Nov -> 1 Dec and 9 -> 10 Dec (flagged), JP 2Y 8 -> 9 Dec (all -0.11,
  note only); outside scope JP 22->23 Nov, 25->26 Nov (holidays), US 25->26 Nov (Thanksgiving).
- PL generics (vs master BondSpot fixings): 5Y tracks PS1026 (-1..+5bp), 2Y between OK0423 and DS1023, 10Y 0..+10bp above DS1030; DS0432 (PAP and
  Santander 10Y benchmark) has no BondSpot fixing in the 2021 master file (gap in the master, not investigated). No generic roll visible 22 Nov-23 Dec.

**PAP "DZIEŃ NA FX/FI" (pap_close).** Two pieces per day on strefainwestorow.pl (/wiadomosci/YYYYMMDD/dzien-na-fxfi-...; dl/si/fx; 2 Dec has a third,
09:25, without a quote table); the afternoon piece is also reprinted on forsal.pl (e.g. 6 Dec, forsal 8307860, datePublished 17:34 vs strefa 16:13).
Times are the strefainwestorow.pl article times (CET). The last piece of each C has a quote table; its quote time is confirmed by the next piece's
previous-session column ("<weekday> HH.MM") with identical yields (asserted; DS1023 within 0.005 because the morning piece sometimes rounds).
- **2021 benchmarks (verified in every piece 26 Nov - 16 Dec): 2Y DS1023 (3 decimals), 5Y PS1026, 10Y DS0432.** The brief's OK0724/PS1026/DS1031 guess
  is wrong for 2Y/10Y; no "*zmiana benchmarku" footnote in the window.

| R | C | Erste id | header | created | upload CET | PAP table | FX/FI pub / quotes | DS1023/PS1026/DS0432 | PAP EUR/PLN | Erste close | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021-11-30 | 2021-11-29 | 163748 | 29.11.2021 | 07:55Z | 09:40:22 | 06:43 | 16:36 / 15:58 | 2.801/3.27/3.16 | 4.6876 | 4.6849 | 1 |
| 2021-12-01 | 2021-11-30 | 163752 | 30/11/2021 | 07:30Z | 09:02:03 | 06:37 | 16:50 / 16:37 | 2.752/3.14/3.04 | 4.6805 | 4.6626 | 2 |
| 2021-12-02 | 2021-12-01 | 163755 | 01.12.2021 | 08:11Z | 09:35:27 | 06:48 | 16:47 / 16:14 | 2.89/3.28/3.16 | 4.6266 | 4.6164 | 2 |
| 2021-12-03 | 2021-12-02 | 163757 | 02.12.2021 | 07:55Z | 09:27:51 | 06:49 | 16:43 / 16:24 | 3.02/3.38/3.25 | 4.6008 | 4.6004 | 1 |
| 2021-12-06 | 2021-12-03 | 163762 | 03/12/2021 | 07:43Z | 08:46:02 | 06:48 | 16:50 / 16:20 | 2.997/3.36/3.24 | 4.5931 | 4.6018 | 1 |
| 2021-12-07 | 2021-12-06 | 163769 | 06/12/2021 | 07:44Z | 08:46:11 | 06:54 | 16:13 / 15:50 | 2.951/3.29/3.17 | 4.5984 | 4.5958 | 0 |
| 2021-12-08 | 2021-12-07 | 163773 | 07/12/2021 | 07:53Z | 08:57:54 | 06:48 | 15:50 / 15:35 | 2.867/3.2/3.11 | 4.5943 | 4.5814 | 1 |
| 2021-12-09 | 2021-12-08 | 163784 | 08/12/2021 | 07:42Z | 08:44:48 | 06:45 | 15:48 / 15:33 | 2.816/3.17/3.07 | 4.5926 | 4.6142 | 1 |
| 2021-12-10 | 2021-12-09 | 163787 | 09/12/2021 | 07:48Z | 08:50:20 | 06:52 | 16:48 / 16:28 | 2.839/3.17/3.09 | 4.5971 | 4.6066 | 2 |
| 2021-12-13 | 2021-12-10 | 163790 | 10/12/2021 | 08:14Z | 09:27:36 | 06:32 | 15:24 / 15:17 | 2.899/3.22/3.19 | 4.6176 | 4.6165 | 1 |
| 2021-12-14 | 2021-12-13 | 163794 | 13/12/2021 | 07:37Z | 09:12:57 | 06:48 | 15:28 / 15:10 | 2.799/3.17/3.15 | 4.6249 | 4.6373 | 1 |
| 2021-12-15 | 2021-12-14 | 163799 | 14/12/2021 | 07:36Z | 09:01:37 | 06:39 | 16:28 / 16:15 | 2.805/3.24/3.17 | 4.6268 | 4.6231 | 0 |

## Cross-checks (notes)
- **Bloomberg PL C close minus PAP last quote** (2Y/5Y/10Y bp, different bonds): 29.11 +3/+1/+3; **30.11 +10/+9/+6** (16:37 quotes; Powell testimony
  late on 30 Nov; BondSpot fixing DS1023 2.80 also above the 2.752 quote); 01.12 +6/+5/+6; 02.12 +3/+2/+2; 03.12 +3/+1/0; 06.12 +3/+1/+2;
  07.12 +1/+1/-1; 08.12 -1/-3/-1; 09.12 +6/+3/+5; 10.12 +1/+1/+1 (early 15:17); 13.12 +2/+2/+1 (early 15:10); 14.12 +4/+7/+6.
  PAP close flag rule (early piece AND >= 5bp) not met on any R: the >= 5bp days are full-afternoon pieces (16:14-16:37). Early pieces (before 16:00):
  29 Nov 15:58, 6 Dec 15:50, 7 Dec 15:35, 8 Dec 15:33, 10 Dec 15:17, 13 Dec 15:10 (noted in pap_close.note).
- **Erste EUR/PLN close minus last PAP quote** (pips): 29.11 -3; **30.11 -179**; **01.12 -102**; 02.12 -4; **03.12 +87**; 06.12 -26; **07.12 -129**;
  **08.12 +216**; **09.12 +95**; 10.12 -11; **13.12 +124**; 14.12 -37. Flagged when >= 60 pips (7 R). No FX block is stale (no cell repeats the previous
  table; fixings = NBP of C). The Erste close is a later end-of-day print; on 6 of 7 flagged days the next-morning PAP quote lies on the Erste side.
  eurpln_close kept as published (2026 convention). C-dated alternative: pap_close.eurpln.
- **Erste PL-Bund spread vs BBG PL10Y-DE10Y** (bp): 351/353, 345/345, 356/355, 364/355 (-9), 363/367, 358/358, 348/357 (+9), 337/344 (+7), 349/348,
  355/358, 354/359, 360/356 (BBG/Erste, C 29 Nov..14 Dec). Erste's 10L is DS0432; note only.

## Flags (by R) - strings start with "Erste", "PAP table" or "PAP close note"
- 30 Nov: Erste late upload 09:40 (values used).
- 1 Dec: PAP table TR 2Y row = copy of the 30 Nov edition (c_close 19.84 equals the 30 Nov close by later 5D col); Erste EUR/PLN close 179 pips below PAP.
- 2 Dec: Erste late upload 09:35; Erste EUR/PLN -102 pips.
- 3 Dec: Erste late upload 09:27.
- 6 Dec: Erste EUR/PLN +87 pips.
- 7 Dec: none.
- 8 Dec: Erste EUR/PLN -129 pips.
- 9 Dec: Erste EUR/PLN +216 pips (C = MPC decision day 8 Dec; PAP quote 15:33).
- 10 Dec: PAP table TR 2Y row = copy of the 9 Dec edition (c_close 20.03 = 8 Dec print, equals the 9 Dec close by value); Erste EUR/PLN +95 pips.
- 13 Dec: Erste late upload 09:27.
- 14 Dec: Erste EUR/PLN +124 pips.
- 15 Dec: none.

## Gaps
- IRS 7Y null for all R (not published). Nothing else null.
- DS0432 has no BondSpot fixing in the 2021 master file, so the PAP/Santander 10Y benchmark cannot be cross-checked against a fixing.
- Original 2021 distribution times of the Santander daily unknown (archive upload stamps used).
- Nothing filled from memory. Later editions/pieces/dailies (to 23 Dec) were read only to confirm C-dated values (1D/5D cols, previous-session columns,
  change columns); no later commentary used.

## Files
- Raw parses: erste_raw.json, paptab_raw.json, fx_raw.json, xcheck_obs.json; logs build.log, papcopy.log, schema_check.log.
- Downloads: dl/erste_archiwum.html, dl/erste (PDF, .hdr, .txt), dl/si/list (listing pages + all_links.txt), dl/si/tab, dl/si/fx, dl/nbp, dl/ust, dl/forsal.
- Scripts: fetch_erste.sh, erste.py, chain.py, fetch_list.sh, fetch_urls.sh, paptab.py, xcheck.py, papcopy.py, fxparse.py, build.py, schema_check.py.
  Run: python3 -I scripts/erste.py dl/erste erste_raw.json; python3 -I scripts/paptab.py dl/si/tab paptab_raw.json; python3 -I scripts/fxparse.py dl/si/fx
  fx_raw.json; python3 -I scripts/build.py; python3 -I scripts/schema_check.py curves.json <2026 curves_pap files>.

## Note for downstream (build_specs)
- src_label must say Santander Bank Polska (not Erste/LSEG): "Refinitiv/Datastream end-of-day interbank bid rates in the Santander Bank Polska daily
  (Codziennik) of <R>, archived at erste.pl". irs_src.publisher carries that label.
- PAP table URL has no "-tabela" suffix in 2021. pap_close y2/y5/y10 = DS1023/PS1026/DS0432.
