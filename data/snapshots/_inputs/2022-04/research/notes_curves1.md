# Working notes: April 2022 curves, part 1 (R 31 Mar seed, 1, 4-8, 11-14 Apr; C 30-31 Mar, 1, 4-8, 11-13 Apr)
Output: curves_pap_1.json in this folder, keyed by R (11 R). Same schema as 2021-12/research/curves_pap_1.json. Top-level key order: C, irs, fra, cds5y,
pl_bund_10y, eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src, irs_gap_note, [flags], pap_table, pap_close. No alternate-edition key and no
pap_extra (no holiday in this window; the 15 Apr Good Friday edition belongs to curves2's R 19 Apr).

**Schema check (schema_check.log): 0 errors** against 2021-12 curves_pap_1 + curves_pap_2 (scripts/schema_check.py: key order of every dict path, rows
generalised, leaf types per path, flags position after irs_gap_note, PAP row order PL..US; mutation test caught 3 of 3 planted errors).
- Expected deviation (notice only): `pap_close.bonds` keys are the April 2022 PAP FX/FI benchmarks **PS0424 / PS0527 / DS0432** (values = y2/y5/y10),
  not DS1023/PS1026/DS0432 (Dec 2021) or OK0128/PS0131/DS1035 (2026). The builder does not read `bonds`.
- No POLSTR/WIRON fields exist in the curves schema. WIBOR (O/N..1Y) is in the Santander table (raw values in erste_raw.json), not part of this schema.
- All 11 R: irs '7' null (not published); every other irs/fra/eur_irs/usd_irs/cds5y/pl_bund_10y/eurpln field filled; every pap_close field filled;
  all 13 PAP rows filled (HU with 3Y). build.py runs 165 asserts (build.log).

## Sources / access (all fetched 10 Dec 2026, HTTP 200)
**Santander Bank Polska daily (Codziennik), archived at erste.pl.** dl/erste_archiwum.html (https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum).
Group ids are "MM-2022" with leading zero ("03-2022" 23 items, "04-2022" 21 items); full list archive_list_mar_apr_2022.tsv. One item per Polish business
day (plus 15 Apr, Good Friday, and a second 22 Apr item at 17:23). Ids used: 29 Mar 164096 (chain base), 31 Mar 164101, 1 Apr 164116, 4 Apr 164122, 5 Apr 164127,
6 Apr 164129, 7 Apr 164132, 8 Apr 164139, 11 Apr 164141, 12 Apr 164145, 13 Apr 164147, 14 Apr 164150; 30 Mar 164100 (chain), 15 Apr 164157 (audit, chain end).
- Download https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (scripts/fetch_erste.sh). irs_src.url carries the archive's
  time<YYYYMMDDhhmmss> form; that stamp = HTTP Last-Modified + 2 h = Warsaw CEST (asserted; it was +1 h CET in Dec 2021).
- Layout unchanged from 2021 (Word 2016, 3 pages): "Poprzednia sesja na rynku FX <C>", "Rynek stopy procentowej <C>" with bonds **still DS1023 (2L) /
  DS0726 (5L) / DS0432 (10L)** (no benchmark change in the daily by mid-April 2022), IRS PL/US/EZ 1,2,3,4,5,8,10L, WIBOR O/N,T/N,SW,2W,1M,3M,6M,1Y,
  FRA 1x4..6x12, "Miary ryzyka fiskalnego" CDS 5Y USD + 10Y spread to Bund (Polska, Węgry). Bid footnote and "Źródło: Refinitiv, Datastream" asserted
  every R; header = C every R (formats dd.mm.yyyy and dd/mm/yyyy alternate).
- Publisher label: "Santander Bank Polska daily (Codziennik) of D Mon 2022, archived at erste.pl".
- Every Erste EUR and USD fixing equals the NBP table A fixing of C (062/A ... 072/A/NBP/2022; dl/nbp), asserted.
- Chain (scripts/chain.py, chain.log): 28.03 -> 29.03 -> 30.03 -> 31.03 -> 01/04 -> 04/04 -> ... -> 13/04 -> 14/04: every IRS PL/US/EZ, FRA, WIBOR and bond change
  column matches the level difference within 1bp. **Exception: the CDS/spread block headed 31.03 (R 1 Apr) is an exact copy of the 30.03 block** (see flags).
  Coincidences only: EUR/PLN min 4.6238 in 07/04 and 08/04; EUR/PLN close 4.6384 in 12/04 and 13/04 (other cells differ).
- CDS: PL 5Y CDS moves rarely (81 on 28-31 Mar, 76 from 04/04, 78 from 11/04, 80 from 13/04; change col consistent), HU CDS 97 (0) in every daily (HU not
  used). cds5y kept (not stale in the 2021-02 sense: it does move); note only.

**Upload stamps (all R uploaded after 09:00 CEST; PDFs created 08:17-08:57 CEST).** Late > 24 min flagged (2021/2026 rule): R 31 Mar (09:25:25, 25 min;
PDF 08:57), R 1 Apr (09:30:18, 30 min). 1-24 min recorded in irs_src.upload only: 4 Apr 18, 5 Apr 21, 6 Apr 17, 7 Apr 20, 8 Apr 5, 11 Apr 15, 12 Apr 7, 13 Apr 16,
14 Apr 11 min. (For curves2: 30 Mar 10:01:43 = 61 min, chain only; 19 Apr 09:41:47 = 41 min would be flagged.) Caveat: the archive stamp is erste.pl's;
the original 2022 distribution time by Santander is unknown. Values used in every R (R-dated issue, tables headed C; 2026 Aug R 11 / Nov R 13 precedent).

**PAP/Bloomberg cross-country table.** 2021-style slug works in 2022: https://strefainwestorow.pl/wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw
("-tabela" form 404). Editions 17 Mar - 22 Apr fetched (dl/si/tab; 26 editions incl. 15 Apr), published 06:34-06:55 CEST in scope (17 Mar 07:44), header col =
R date, cols current/1D/5D/1M/3M/12M, rows PL, HU(3Y), CZ, TR, IE, IT, PT, ES, DE, FR, UK, JP, US, footnote "Rentowności dla typowych obligacji, podane za
agencją Bloomberg.(PAP Biznes)" (asserted). **No stamp column** (all rows stamp null).
- Listing https://strefainwestorow.pl/wiadomosci?page=N: p2640-2677 = 15 Apr back to 28 Mar 2022 (dl/si/list, all_links.txt); two pages needed a retry.
- Mapping (scripts/xcheck.py): EU/CEE/TR rows current = C close (current col equals the next edition's 1D col and the 5D col of the edition 5 weekdays later);
  JP/US live (current = R morning, 1D = C close). In scope the EU mapping has 0 conflicts for PL, CZ, IE, IT, PT, ES, DE, FR, UK; exceptions: TR 10Y (frozen,
  below) and HU R 12 Apr vs the 19 Apr edition 5D col (that HU row is a copy of 15 Apr: Easter holidays). PL 1D chain continuous across all 26 editions
  (no generic roll visible). JP/US d1 confirmed by the 5D col of the edition at C+5 weekdays except R 12 Apr (no 18 Apr edition) and R 14 Apr (stale, below);
  US d1 vs US Treasury par curve (dl/ust/ust2022.csv): within -3..+5bp (R 1 Apr 2Y +5; R 14 Apr +4/+3/+2 with the stale d1).
- papcopy.log: **TR 10Y array [20.9, 20.83, 21.43, 22.68, 18.69, 12.58] identical in every edition 17 Mar - 22 Apr** (dead row; flagged on every R).
  **14 Apr edition: JP and US 1D and 5D cols repeat the 13 Apr edition** (JP 10Y whole array identical), so d1 = 12 Apr closes (flagged; c_close_src says so).
  Other JP 1D+5D repeats are 1-tick JP moves (not flagged). Out of scope (for curves2): 19 Apr edition HU rows = copies of 15 Apr; 22 Apr JP 2Y copy.

**PAP "DZIEŃ NA FX/FI" (pap_close).** Two pieces per C on strefainwestorow.pl (dl/si/fx; 26 pieces 29 Mar - 14 Apr). Times = strefainwestorow article times
(CEST). The last piece of each C carries the quote table (cols: current "<weekday> HH.MM", same-day morning, previous-session); its quotes are confirmed by
the next piece's previous-session column (label identical, yields within 0.005 because 3-decimal PS0424 quotes are rounded; EUR/PLN identical; asserted).
- **April 2022 benchmarks (every piece 29 Mar - 14 Apr): 2Y PS0424 (sometimes 3 decimals), 5Y PS0527, 10Y DS0432.** No "zmiana benchmarku" note.
- 31 Mar piece: the text cites 16.20 for EUR/PLN, table labelled 16.03 (noted). 7 Apr piece published 17:39 with 17.26 quotes (late, but complete).

| R | C | Erste id | header | created (UTC) | upload CEST | PAP table | FX/FI pub / quotes | PS0424/PS0527/DS0432 | PAP EUR/PLN | Erste close | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2022-03-31 | 2022-03-30 | 164101 | 30.03.2022 | 06:57Z | 09:25:25 | 06:34 | 16:38 / 16:26 | 5.51/5.59/5.18 | 4.6525 | 4.6400 | 3 |
| 2022-04-01 | 2022-03-31 | 164116 | 31.03.2022 | 06:52Z | 09:30:18 | 06:44 | 16:19 / 16:03 | 5.48/5.56/5.17 | 4.6543 | 4.6435 | 4 |
| 2022-04-04 | 2022-04-01 | 164122 | 01/04/2022 | 06:28Z | 09:18:58 | 06:42 | 16:10 / 15:57 | 5.59/5.70/5.30 | 4.6496 | 4.6430 | 3 |
| 2022-04-05 | 2022-04-04 | 164127 | 04/04/2022 | 06:34Z | 09:21:42 | 06:52 | 16:09 / 15:59 | 5.604/5.78/5.35 | 4.6295 | 4.6185 | 3 |
| 2022-04-06 | 2022-04-05 | 164129 | 05/04/2022 | 06:36Z | 09:17:46 | 06:48 | 15:45 / 15:33 | 5.62/5.80/5.36 | 4.6314 | 4.6436 | 3 |
| 2022-04-07 | 2022-04-06 | 164132 | 06/04/2022 | 06:34Z | 09:20:20 | 06:48 | 16:02 / 15:48 | 5.855/6.06/5.59 | 4.6414 | 4.6426 | 1 |
| 2022-04-08 | 2022-04-07 | 164139 | 07/04/2022 | 06:17Z | 09:05:00 | 06:37 | 17:39 / 17:26 | 6.116/6.32/5.80 | 4.6377 | 4.6394 | 1 |
| 2022-04-11 | 2022-04-08 | 164141 | 08/04/2022 | 06:33Z | 09:15:29 | 06:55 | 16:22 / 16:10 | 6.37/6.61/6.06 | 4.6373 | 4.6342 | 1 |
| 2022-04-12 | 2022-04-11 | 164145 | 11/04/2022 | 06:41Z | 09:07:50 | 06:42 | 16:13 / 16:01 | 6.583/6.80/6.22 | 4.6489 | 4.6524 | 1 |
| 2022-04-13 | 2022-04-12 | 164147 | 12/04/2022 | 06:42Z | 09:16:55 | 06:35 | 16:17 / 16:00 | 6.52/6.70/6.11 | 4.6503 | 4.6384 | 2 |
| 2022-04-14 | 2022-04-13 | 164150 | 13/04/2022 | 06:24Z | 09:11:14 | 06:38 | 16:30 / 16:06 | 6.24/6.40/5.84 | 4.6423 | 4.6384 | 2 |

## Cross-checks (notes)
- **Bloomberg PL C close minus PAP last quote** (2Y/5Y/10Y bp, different bonds): 30.03 -1/-5/-1; 31.03 +5/+9/+5; **01.04 +8/+9/+7 (15:57, CPI flash day)**;
  **04.04 +9/+10/+6 (15:59)**; **05.04 +12/+17/+12 (15:33)**; 06.04 +4/+4/+1 (15:48); 07.04 +3/+5/+2; 08.04 +4/+1/-1; 11.04 +7/+4/+3;
  12.04 +4/+5/+3; 13.04 -1/-2/-2. Flag rule (early piece before 16:00 AND >= 5bp) met on C 1, 4 and 5 Apr (R 4, 5, 6 Apr).
- **Erste EUR/PLN close minus last PAP quote** (pips): **30.03 -125; 31.03 -108; 01.04 -66; 04.04 -110; 05.04 +122**; 06.04 +12; 07.04 +17; 08.04 -31;
  11.04 +35; **12.04 -119**; 13.04 -39. Flagged >= 60 pips (6 R). No FX block stale (fixings = NBP of C; no cell repeats except the coincidences above).
  eurpln_close kept as published (2026 / Dec 2021 convention); C-dated alternative = pap_close.eurpln.
- **Erste PL-Bund spread vs BBG PL10Y-DE10Y** (Erste/BBG bp): 456/452, **456/467 (stale block)**, 482/481, 491/490, 487/487, 495/495, 516/514, 539/534,
  547/543, 539/535, 508/505 (C 30 Mar .. 13 Apr).

## Flags (by R) - strings start with "Erste", "STALE", "PAP table" or "PAP close note"
- Every R: PAP table TR 10Y row frozen (identical array since >= 17 Mar).
- 31 Mar (seed): Erste late upload 09:25 (25 min); Erste EUR/PLN -125 pips.
- 1 Apr: Erste late upload 09:30; STALE CDS/spread block (31.03 = copy of 30.03: PL spread 456(-3), CDS 81(0); kept; BBG gap 467; next daily implies 469);
  Erste EUR/PLN -108 pips.
- 4 Apr: Erste EUR/PLN -66 pips; PAP close early piece (15:57) +8/+9/+7bp.
- 5 Apr: Erste EUR/PLN -110 pips; PAP close early piece (15:59) +9/+10/+6bp.
- 6 Apr: Erste EUR/PLN +122 pips; PAP close early piece (15:33) +12/+17/+12bp.
- 7, 8, 11, 12 Apr: TR only.
- 13 Apr: Erste EUR/PLN -119 pips.
- 14 Apr: PAP table JP/US 1D/5D cols not refreshed (d1 = 12 Apr closes; US Treasury curve used by the builder anyway).

## Gaps
- IRS 7Y null for all R (not published). Nothing else null.
- No BondSpot fixings for 2022 in the repo (2022 master not used), so PAP/Santander benchmarks and Bloomberg PL generics are not checked against fixings.
- Original 2022 distribution times of the Santander daily unknown (archive upload stamps used; all after 09:00).
- Nothing filled from memory. Later editions/pieces/dailies (to 22 Apr) were read only to confirm C-dated values (1D/5D cols, previous-session columns,
  change columns); no later commentary used.

## Files
- Raw parses: erste_raw.json, paptab_raw.json, fx_raw.json, xcheck_obs.json; logs build.log, chain.log, papcopy.log, schema_check.log.
- Downloads: dl/erste_archiwum.html, dl/erste (PDF, .hdr, .txt), dl/si/list, dl/si/tab, dl/si/fx, dl/nbp, dl/ust.
- Scripts: archlist.py, fetch_erste.sh, erste.py, chain.py, fetch_list.sh, fetch_urls.sh, htmltext.py, paptab.py, xcheck.py, papcopy.py, fxparse.py, build.py,
  schema_check.py. Run (from this folder): python3 -I scripts/erste.py dl/erste erste_raw.json; python3 -I scripts/paptab.py dl/si/tab paptab_raw.json;
  python3 -I scripts/fxparse.py dl/si/fx fx_raw.json; python3 -I scripts/build.py; python3 -I scripts/schema_check.py curves_pap_1.json <2021-12 curves files>.

## Note for downstream (build_specs)
- src_label must say Santander Bank Polska: "Refinitiv/Datastream end-of-day interbank bid rates in the Santander Bank Polska daily (Codziennik) of <R>,
  archived at erste.pl". pap_close y2/y5/y10 = PS0424/PS0527/DS0432 (PAP), while the daily's bond table is DS1023/DS0726/DS0432.
