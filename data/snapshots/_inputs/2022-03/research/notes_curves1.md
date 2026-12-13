# Working notes: March 2022 curves, part 1 (R 28 Feb seed, 1-4, 7-11, 14-15 Mar; C 25 Feb, 28 Feb, 1-4, 7-11, 14 Mar)
Output: curves_pap_1.json in this folder, keyed by R (12 R). Same schema as 2021-12/research/curves_pap_1.json. Top-level key order: C, irs, fra, cds5y,
pl_bund_10y, eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src, irs_gap_note, [flags], pap_table, pap_close. No alt-edition key.

**Schema check (schema_check.log): 0 errors.** scripts/schema_check.py checks the key order of every dict path (rows/bonds generalized) and leaf types
per path against 2021-12 curves_pap_1 + curves_pap_2. Only remarks: `pap_close.bonds` keys differ (expected, below) and the template-only optional
path `pap_table_1224_edition` (Christmas alt edition in 2021-12 part 2) is absent (not needed). Every R has flags (all 12).
- Expected 2022 deviation: `pap_close.bonds` keys are the 2022 PAP FX/FI benchmarks **PS0424 / PS0527 / DS0432** (values = y2/y5/y10), not DS1023/PS1026/DS0432
  (2021) nor OK0128/PS0131/DS1035 (2026).
- No POLSTR/WIRON fields exist in curves (nothing to omit). WIBOR (O/N..1Y) is in the Santander table but not in the curves schema (raw values in erste_raw.json).
- All 12 R: irs '7' null (not published); all other irs/fra/eur_irs/usd_irs/cds5y/pl_bund_10y/eurpln fields filled; every pap_close numeric field filled;
  every PAP row filled (13 rows, PL..US, HU with 3Y). build.py runs 282 asserts (build.log).

## Sources / access (all fetched 10 Dec 2026, HTTP 200)
**Santander Bank Polska daily (Codziennik), archived at erste.pl.** dl/erste_archiwum.html (https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum, 5.2 MB).
The 2022 group ids carry a leading zero: "02-2022" (20 items), "03-2022" (23 items) - not "3-2022". One item per Polish business day (erste_index.tsv).
Ids used: 24 Feb 163988 (chain base, table 23/02; dl/erste_extra), 25 Feb 164005 (chain base, table 24/02), 28 Feb 164013, 1 Mar 164025, 2 Mar 164026,
3 Mar 164028, 4 Mar 164034, 7 Mar 164041, 8 Mar 164046, 9 Mar 164048, 10 Mar 164054, 11 Mar 164055, 14 Mar 164057, 15 Mar 164061; 16 Mar 164066 (audit/chain end).
- Download https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (scripts/get.sh: curl -L, browser UA, retry). irs_src.url carries the
  archive's time<YYYYMMDDhhmmss> form; that stamp = HTTP Last-Modified + 1 h (CET), asserted every R.
- Layout identical to 2021 (3 pages): page-2 "Poprzednia sesja na rynku FX <C>", "Rynek stopy procentowej <C>" bonds DS1023 (2L) / DS0726 (5L) / DS0432 (10L),
  IRS PL/US/EZ 1,2,3,4,5,8,10L, WIBOR O/N,T/N,SW,2W,1M,3M,6M,1Y, FRA 1x4,3x6,6x9,9x12,3x9,6x12, "Miary ryzyka fiskalnego" CDS 5Y USD + 10Y spread to Bund.
  Footnote "**Informacje odnoszą się do stawek kupna na rynku międzybankowym na koniec dnia" = bid; "Źródło: Refinitiv, Datastream" (asserted every R).
  Header date = C in every R daily (asserted); dd/mm/yyyy and dd.mm.yyyy formats alternate.
- Every Erste EUR and USD fixing equals the NBP table A fixing of C (039/A ... 050/A/NBP/2022; dl/nbp), asserted.
- Chain (scripts/chain.py): 24/02 -> 25/02 -> 28/02 -> ... -> 15/03: every IRS PL/US/EZ, FRA, WIBOR, bond and CDS change column matches the level difference within
  1bp; no block repeats the previous table. Exceptions: the 10Y-spread change column of the 25/02 table (all countries; PL -8 vs level change -2; HU printed
  "0 (-496)") and of the 24/02 table (PL +10 vs +18 from 367); the 28/02 HU spread change (+26 vs 516 from the 0 misprint). From the 28/02 table on the spread block chains.
- Upload stamps (CET) are all after 09:00 in 2022 except 7 Mar (08:51). Rule kept from 2021-12: > 24 min late -> flagged (values used); 1-24 min -> irs_src.upload only.

**PAP/Bloomberg cross-country table.** 2021 URL form works: https://strefainwestorow.pl/wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw (R date).
19 editions fetched 24 Feb - 22 Mar (dl/si/tab), published 06:34-06:54 CET in scope (17 Mar: 07:44), header column = R date, cols current/1D/5D/1M/3M/12M,
13 rows (PL, HU 3Y, CZ, TR, IE, IT, PT, ES, DE, FR, UK, JP, US), Bloomberg/PAP Biznes footnote (asserted). **No stamp column in any edition.**
- Mapping (scripts/xcheck.py): with no market holidays on any C in the window, the EU mapping (current = C, 1D = C-1, 5D = C-5) and the live mapping
  (current = R, 1D = C, 5D = R-5) cannot be told apart by internal consistency alone (identical conflict counts, 102 each, all in TR/HU/JP/US).
  Resolved as in 2021: EU/CEE/TR/UK rows published 06:3x CET before any European open -> current = C close (PL..UK current col equals the next edition's
  1D col and the 5D col 6 weekdays later, 0 conflicts except the TR 10Y and HU copies below); JP/US: current col regularly differs from the next edition's
  1D col while the 1D col equals the later 5D col -> live (current = R morning, d1 = 1D col = C close).
- US d1 vs US Treasury par curve of C (dl/ust/ust2022.csv): 0-3bp on every C. After the 13 Mar US DST change the 21.03 edition's US 5D col equals the
  11.03 close instead of 14.03 (noted on R 15 Mar). JP 2Y occasionally 1bp off between 1D and later 5D cols (28 Feb, 15 Mar; noted).
- Copies (identical consecutive arrays): **TR 10Y [20.9, 20.83, 21.43, 22.68, 18.69, 12.58] frozen in every edition 24 Feb-22 Mar** (flag on every R);
  HU all tenors 14.03 -> 15.03 (flag on R 15 Mar; 15 Mar was a Hungarian holiday and the 16.03 edition repeats the arrays again); outside scope JP 18.03 -> 21.03.
- PL generics: no 2022 master/BondSpot fixings available in the checkout (2022-master absent), so constituents not identified. Bloomberg PL C close minus PAP
  last quote (PS0424/PS0527/DS0432, bp): 25.02 +6/+9/+4; 28.02 +4/+6/+3; 01.03 0/+2/-2; 02.03 +5/+6/+2; 03.03 +5/+5/+2; 04.03 +4/+6/+2; **07.03 +10/+14/+8**
  (16:18 quotes on the panic day; Santander bid DS1023/DS0726/DS0432 4.82/4.99/4.75 also well above); 08.03 +4/+7/+2; 09.03 +4/+7/+2; 10.03 +4/+6/-1; 11.03 0/+6/0; 14.03 +3/+9/0.
  BBG 5Y is consistently 5-9bp above PS0527 (longer generic); 10Y tracks DS0432 (0..+4bp).

**PAP "DZIEŃ NA FX/FI" (pap_close).** Two pieces per day on strefainwestorow.pl (listing pages p2690-2735 -> dl/si/list/all_links.txt; pieces in dl/si/fx).
Times are the strefainwestorow.pl article times (CET). The last piece of each C has a quote table; its quote time is confirmed by the next piece's
previous-session column ("<weekday> HH.MM") with identical yields (asserted within 0.005, morning pieces round PS0424 to 2 decimals).
- **2022 benchmarks (every piece 24 Feb - 16 Mar): 2Y PS0424 (3 decimals; 2 on 8 and 11 Mar), 5Y PS0527, 10Y DS0432.** Morning pieces of 25 Feb, 28 Feb and
  1 Mar label the 5Y line "PS1026" with values continuous with PS0527 (stale label, noted). No "zmiana benchmarku" footnote.
- Early pieces (quotes before 16:00): 25 Feb 15:58, 14 Mar 15:49 (noted in pap_close.note). Late quotes 8 Mar 17:45, 9 Mar 17:17.
- Out of scope for part 1 but relevant to curves2: both 16 Mar pieces print previous-session columns copied from 1 Mar, so C 15 Mar is not confirmable by the next piece.

| R | C | Erste id | header | created CET | upload CET | PAP table | FX/FI pub / quotes | PS0424/PS0527/DS0432 | PAP EUR/PLN | Erste close (pips) | BBG-PAP bp | spread Erste/BBG | CDS | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2022-02-28 | 2022-02-25 | 164013 | 25/02/2022 | 08:58 | 09:30:05 | 06:37 | 16:12/15:58 | 3.872/4.12/4.01 | 4.635 | 4.6448 (+98) | 6/9/4 | 383/382 | 45 | 5 |
| 2022-03-01 | 2022-02-28 | 164025 | 28/02/2022 | 08:42 | 09:18:47 | 06:40 | 16:49/16:11 | 4.001/4.23/4.07 | 4.6914 | 4.6867 (-47) | 4/6/3 | 396/396 | 80 | 2 |
| 2022-03-02 | 2022-03-01 | 164026 | 01/03/2022 | 08:44 | 09:25:12 | 06:40 | 16:29/16:08 | 3.913/4.16/3.99 | 4.7293 | 4.74 (+107) | 0/2/-2 | 412/404 | 80 | 4 |
| 2022-03-03 | 2022-03-02 | 164028 | 02.03.2022 | 08:48 | 09:25:26 | 06:37 | 16:35/16:20 | 3.939/4.18/4.03 | 4.7584 | 4.7347 (-237) | 5/6/2 | 406/402 | 80 | 4 |
| 2022-03-04 | 2022-03-03 | 164034 | 03.03.2022 | 09:29 | 10:12:03 | 06:54 | 17:02/16:41 | 4.002/4.26/4.10 | 4.7888 | 4.7927 (+39) | 5/5/2 | 413/410 | 80 | 3 |
| 2022-03-07 | 2022-03-04 | 164041 | 04/03/2022 | 08:17 | 08:51:23 | 06:34 | 16:53/16:33 | 4.238/4.49/4.34 | 4.8438 | 4.8459 (+21) | 4/6/2 | 448/443 | 80 | 2 |
| 2022-03-08 | 2022-03-07 | 164046 | 07.03.2022 | 08:30 | 09:12:25 | 06:38 | 16:38/16:18 | 4.666/4.85/4.66 | 4.9875 | 4.9865 (-10) | 10/14/8 | 476/476 | 80 | 2 |
| 2022-03-09 | 2022-03-08 | 164048 | 08.03.2022 | 08:58 | 09:46:46 | 06:37 | 17:58/17:45 | 4.78/4.95/4.76 | 4.9333 | 4.9298 (-35) | 4/7/2 | 472/467 | 80 | 3 |
| 2022-03-10 | 2022-03-09 | 164054 | 09.03.2022 | 08:37 | 09:09:37 | 06:34 | 17:37/17:17 | 5.02/5.09/4.84 | 4.7609 | 4.7678 (+69) | 4/7/2 | 467/464 | 80 | 3 |
| 2022-03-11 | 2022-03-10 | 164055 | 10.03.2022 | 09:03 | 09:15:35 | 06:40 | 16:33/16:20 | 5.245/5.31/5.00 | 4.7992 | 4.7845 (-147) | 4/6/-1 | 476/472 | 80 | 3 |
| 2022-03-14 | 2022-03-11 | 164057 | 11/03/2022 | 08:41 | 09:21:38 | 06:34 | 16:25/16:02 | 5.30/5.32/4.94 | 4.7892 | 4.7819 (-73) | 0/6/0 | 471/469 | 80 | 3 |
| 2022-03-15 | 2022-03-14 | 164061 | 14/03/2022 | 08:41 | 09:05:47 | 06:37 | 16:07/15:49 | 5.444/5.46/5.09 | 4.7175 | 4.7373 (+198) | 3/9/0 | 474/472 | 80 | 4 |

## Flags (by R) - strings start with "Erste" or "PAP table"
- Every R: PAP table TR 10Y frozen array (TR not used for PL analysis).
- **Every R: Erste CDS stale.** Poland 5Y USD CDS = 45 with change 0 in the 23/02, 24/02, 25/02 tables (through the invasion day), then 80 (+35, a round
  level) in the 28/02 table and 80 with change 0 in every table to 15/03 (Hungary frozen at 100 from 03.03) while ES/IT/PT/IE move. R 1 Mar flags the
  jump (with a post-R audit note); other R flag the frozen quote. Values kept as published; downstream should present CDS as indicative or drop it.
- Late uploads (> 24 min, values used): 28 Feb 09:30 (30 min), 2 Mar 09:25 (25), 3 Mar 09:25 (25), **4 Mar 10:12 (72)**, 9 Mar 09:46 (46).
- Erste EUR/PLN close vs last PAP quote >= 60 pips: 28 Feb +98, 2 Mar +107, 3 Mar -237, 10 Mar +69, 11 Mar -147, 14 Mar -73, 15 Mar +198. No FX block stale.
- 28 Feb (seed): spread change column inconsistent (level 383 kept; BBG PL10Y-DE10Y 382bp).
- 15 Mar: PAP table HU not refreshed (copy of 14.03 edition; post-R audit: values equal the 14.03 close by the 22.03 edition 5D col).

## Gaps
- IRS 7Y null for all R (not published). Nothing else null.
- No 2022 master in the checkout: PAP 2Y/5Y/10Y benchmarks and Bloomberg generics not cross-checked against BondSpot fixings.
- CDS 5Y: the published values are almost certainly stale prints (see flags); no alternative C-dated CDS source was sought.
- Original 2022 distribution times of the Santander daily unknown (archive upload stamps used).
- Nothing filled from memory. Later editions/pieces/dailies (to 22 Mar) were read only to confirm C-dated values (1D/5D cols, previous-session columns,
  change columns); no later commentary used.

## Files
- Raw parses: erste_raw.json, paptab_raw.json, fx_raw.json, xcheck_obs.json, build_log.json; logs build.log, schema_check.log; erste_index.tsv.
- Downloads: dl/erste_archiwum.html, dl/erste (PDF, .hdr, .txt), dl/erste_extra (163988), dl/si/list (+ all_links.txt), dl/si/tab, dl/si/fx, dl/nbp, dl/ust.
- Scripts: get.sh, erste.py, chain.py, paptab.py, xcheck.py, fxparse.py, build.py, schema_check.py.
  Run: python3 -I scripts/erste.py dl/erste erste_raw.json; python3 -I scripts/chain.py erste_raw.json; python3 -I scripts/paptab.py dl/si/tab paptab_raw.json;
  python3 -I scripts/xcheck.py paptab_raw.json xcheck_obs.json; python3 -I scripts/fxparse.py dl/si/fx fx_raw.json; python3 -I scripts/build.py;
  python3 -I scripts/schema_check.py curves_pap_1.json <2021-12 curves_pap_1/2>.

## Note for downstream (build_specs)
- src_label: "LSEG/Refinitiv end-of-day interbank bid rates in the Santander Bank Polska daily (Codziennik) of <R>, archived at erste.pl" (irs_src.publisher).
- PAP table URL without "-tabela". pap_close y2/y5/y10 = PS0424/PS0527/DS0432; bonds keyed by these.
- cds5y: stale on every R (see flags); consider nulling it in specs or labelling it "last printed, not refreshed".
