# Working notes: June 2022 curves, part 1 (R 31 May seed, 1-3, 6-10, 13-15 Jun 2022; C 30-31 May, 1-3, 6-10, 13-14 Jun)
Output: curves_pap_1.json in this folder, keyed by R (12 R), same schema as 2021-12/research/curves_pap_1.json. Top-level key order: C, irs, fra, cds5y,
pl_bund_10y, eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src, irs_gap_note, [flags], pap_table, pap_close. No alt-edition key.

**Schema check (schema_check.log): 0 errors, 1 notice** vs 2021-12 curves_pap_1+2 (scripts/schema_check.py: key order of every dict path, rows/bonds
generalized, leaf types, flags position). Against 2021-12 curves_pap_1 alone: 0 errors, 7 notices = null leaves with precedent in 2021-12 curves_pap_2 (R 27-30 Dec):
pl_bund_10y null (R 1 Jun), eurpln_close + eurpln_session min/max/open/close null (R 8 Jun).
- Deliberate 2022 deviation: `pap_close.bonds` keys = the 2022 PAP FX/FI benchmarks: **PS0424 / PS0527 / DS0432** for C 30 May-9 Jun (R 31 May-10 Jun),
  **OK0724 / PS0527 / DS0432** for C 10-14 Jun (R 13-15 Jun) (2Y benchmark switch, see below). Two key sets within the file; values = y2/y5/y10.
- IRS 7Y null for all R (not published). WIBOR (O/N,T/N,SW,2W,1M,3M,6M,1Y; no 9M) in erste_raw.json only (not part of the schema).
- build.py runs 599 asserts (build.log): headers = C (except R 8 Jun, see flags), every IRS PL/US/EZ, FRA, CDS change column chains from the previous daily
  (within 1bp), bid footnote + "Refinitiv, Datastream" in every daily, NBP fixings, next-piece previous-session column, PAP table header = R, c_close confirmation.

## Sources / access (all fetched 10 Dec 2026, HTTP 200)
**Santander Bank Polska daily (Codziennik), archived at erste.pl.** dl/erste_archiwum.html (5.2 MB). Groups "05-2022" (20 items) and "06-2022" (22 items).
Ids: 27 May 164270 (chain base, tables 26.05), 30 May 164273, 31 May 164276, 1 Jun 164278, 2 Jun 164279, 3 Jun 164282, 6 Jun 164284, 7 Jun 164291,
8 Jun 164294, 9 Jun 164296, 10 Jun 164299, 13 Jun 164303, 14 Jun 164320, 15 Jun 164326 (+164327 = 11:43 CPI comment, 2 pages, no tables), 17 Jun 164329
(audit only; headed 16/06/2022 and NOT chaining from 164326: left to curves2).
- Download https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (scripts/fetch_erste.sh). irs_src.url carries the archive's time<stamp> form;
  stamp = HTTP Last-Modified + 2 h (CEST), asserted. PDF CreationDate raw +02'00' (stored as UTC). Layout identical to Dec 2021 (3 pages, Word 2016):
  bonds DS1023 (2L) / DS0726 (5L) / DS0432 (10L); IRS PL/US/EZ 1,2,3,4,5,8,10L; WIBOR; FRA 1x4..6x12; CDS 5Y USD + Spread 10L. Bid footnote, Refinitiv/Datastream.
- publisher label: "Santander Bank Polska daily (Codziennik) of D Mon 2022, archived at erste.pl".
- Chain (chain.log): every IRS/FRA/WIBOR/bond/CDS change column matches the level difference except the "Spread 10L" column: stale in 164273 (C 27 May,
  out of scope) and 164278 (C 31 May -> R 1 Jun: identical values AND change column to the 30 May table; pl_bund_10y null, flagged).
- NBP fixings (api.nbp.pl table A, dl/nbp/a.json): equal to every Erste fixing except R 6 Jun (C 3 Jun table prints the 2 Jun fixings 4.5876/4.2931;
  NBP 107/A = 4.5908/4.2689; eurpln_session.fixing set to NBP, flagged).
- **R 8 Jun (164294)**: both tables headed "06/06/2022" but the rate block is the 7 Jun block (chain-consistent with 164291 and 164296, all levels differ);
  FX min/max/open/close are a copy of the 6 Jun session (fixings = NBP 7 Jun). Rates used as C levels; eurpln_close and session min/max/open/close null. Flagged.
- Upload times (CEST): late > 24 min flagged: R 31 May (30 min), 14 Jun (25), 15 Jun (38). Recorded in irs_src.upload only: 2 Jun (20), 7 Jun (15),
  9 Jun (17), 13 Jun (21). Caveat: the erste.pl stamp is the archive upload; Santander's original distribution time is unknown.

**PAP/Bloomberg cross-country table.** 2021 slug without "-tabela" still used in 2022: https://strefainwestorow.pl/wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw
(29 editions 24 May-1 Jul fetched, dl/si/tab; one per weekday incl. 16 Jun). Header col = R date, cols current/1D/5D/1M/3M/12M, rows PL, HU(3Y), CZ, TR, IE, IT,
PT, ES, DE, FR, UK, JP, US, footnote "Rentowności dla typowych obligacji, podane za agencją Bloomberg.(PAP Biznes)". No stamp column in any edition.
- Listing https://strefainwestorow.pl/wiadomosci?page=N (as of 10 Dec 2026): p2503-2506 = 30 Jun ... p2557-2560 = 27 May 2022; fetched p2480-2570
  (15 Jul back to 23 May), dl/si/list/all_links.txt. Sequential fetches only.
- Published 06:37-06:57 CEST except **7 Jun 08:55** (late; EU rows CZ/IE/IT/PT/ES/DE/FR live = after_C, d1 = 1D col; PL and UK C closes; HU holiday copy;
  TR mixed, d1 = C closes) and 16 Jun 12:04 (curves2).
- Mapping (classify.log): EU/CEE/TR current = C close, confirmed by the next edition's 1D col and/or a later 5D col (row notes name them). Bloomberg 1D/5D
  cols are counted in the market's own trading days (holiday skips), so a plain weekday mapping (xcheck.log) shows conflicts only around holidays and
  the two late editions. JP/US live (current = R morning; d1 = 1D col = C close, confirmed by the 5D col of a later edition where possible).
- US d1 vs US Treasury par curve (dl/ust/ust2022.csv): 0-3bp, except R 14 Jun (C 13 Jun sell-off: BBG 3.35/3.48/3.36 vs UST 3.40/3.56/3.43, -5/-8/-7bp);
  R 31 May: C 30 May Memorial Day, US 1D = 27 May close. Builder uses the Treasury curve anyway.
- Holidays: UK 2-3 Jun (UK arrays copied in the 03.06 and 06.06 editions: 1 Jun close carried, flagged), HU 6 Jun (07.06 edition HU copy, flagged),
  IE 6 Jun bank holiday (row note), DE/FR Whit Monday 6 Jun (markets open). TR 10Y not refreshed 03.06-07.06 (flagged); TR 2Y array copy in 30.05 edition (out of scope).

**PAP "DZIEŃ NA FX/FI" (pap_close).** Two pieces per day on strefainwestorow.pl 27 May-15 Jun (dl/si/fx; none on 16 Jun). Times = strefainwestorow article
times (CEST). Last piece of C has the quote table; its quote time and values confirmed by the next piece's previous-session column (asserted, 2Y within 0.005).
- **2022 benchmarks: 2Y PS0424 (3 decimals) to the 10 Jun 09:33 piece, then OK0724 from the 10 Jun 16:35 piece** (row relabelled incl. history columns,
  no footnote); 5Y PS0527; 10Y DS0432. The 3 Jun 09:14 piece stars its morning yields "*notowania z 02.06.2022 r." (not used).
- Early pieces (< 16:00 quotes) with Bloomberg-minus-PAP >= 5bp flagged ("PAP close note"): R 2 Jun (15:55, +10/+6/+5), 3 Jun (15:59, +5/+4/+5),
  6 Jun (15:39, +5/+4/+4), 13 Jun (15:55, +8/+7/+7), 15 Jun (15:52, +11/+10/+9).

| R | C | Erste id | header | created | upload CEST | PAP table | FX/FI pub / quotes | PAP 2Y/5Y/10Y | PAP EUR/PLN | Erste close | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2022-05-31 | 2022-05-30 | 164276 | 30/05/2022 | 06:45Z | 09:30:26 | 06:37 | 16:52 / 16:16 | 6.414/6.86/6.62 | 4.5821 | 4.5847 | 1 |
| 2022-06-01 | 2022-05-31 | 164278 | 31/05/2022 | 06:29Z | 08:54:28 | 06:47 | 16:14 / 16:03 | 6.588/6.92/6.59 | 4.5688 | 4.5811 | 2 |
| 2022-06-02 | 2022-06-01 | 164279 | 01/06/2022 | 06:52Z | 09:20:03 | 06:53 | 16:20 / 15:55 | 6.526/6.82/6.47 | 4.5895 | 4.5898 | 1 |
| 2022-06-03 | 2022-06-02 | 164282 | 02/06/2022 | 05:48Z | 08:07:53 | 06:57 | 16:15 / 15:59 | 6.651/6.93/6.56 | 4.5767 | 4.5711 | 3 |
| 2022-06-06 | 2022-06-03 | 164284 | 03/06/2022 | 06:11Z | 08:59:25 | 06:38 | 15:52 / 15:39 | 6.707/7.04/6.63 | 4.5946 | 4.5907 | 4 |
| 2022-06-07 | 2022-06-06 | 164291 | 06/06/2022 | 06:39Z | 09:15:39 | 08:55 | 16:30 / 16:22 | 6.723/7.01/6.6 | 4.5843 | 4.5859 | 3 |
| 2022-06-08 | 2022-06-07 | 164294 | 06/06/2022 | 06:24Z | 08:59:23 | 06:54 | 16:30 / 16:15 | 6.744/6.99/6.56 | 4.5864 | None | 2 |
| 2022-06-09 | 2022-06-08 | 164296 | 08/06/2022 | 06:25Z | 09:17:27 | 06:53 | 16:30 / 16:19 | 6.842/7.09/6.75 | 4.5833 | 4.5849 | 0 |
| 2022-06-10 | 2022-06-09 | 164299 | 09/06/2022 | 06:29Z | 08:55:46 | 06:45 | 17:28 / 17:11 | 6.878/7.17/6.91 | 4.5999 | 4.5974 | 0 |
| 2022-06-13 | 2022-06-10 | 164303 | 10.06.2022 | 06:43Z | 09:21:15 | 06:47 | 16:35 / 15:55 | 7.279/7.35/7.12 | 4.6112 | 4.6167 | 1 |
| 2022-06-14 | 2022-06-13 | 164320 | 13.06.2022 | 06:50Z | 09:25:24 | 06:43 | 16:28 / 16:02 | 7.699/7.83/7.59 | 4.6507 | 4.6524 | 1 |
| 2022-06-15 | 2022-06-14 | 164326 | 14.06.2022 | 06:57Z | 09:38:32 | 06:49 | 16:22 / 15:52 | 7.765/7.92/7.67 | 4.6569 | 4.6551 | 2 |
## Cross-checks (notes)
- Erste EUR/PLN close minus last PAP quote (pips): 30.05 +26; **31.05 +123 (flagged)**; 01.06 +3; 02.06 -56; 03.06 -39; 06.06 +16; 07.06 n/a (stale block);
  08.06 +16; 09.06 -25; 10.06 +55; 13.06 +17; 14.06 -18.
- Erste PL-Bund spread vs Bloomberg PL10Y-DE10Y (bp, Erste/BBG): 557/554, null/550, 533/533, 538/537, 541/540, 529/529, 531/530, 541/540, 551/550,
  574/567, 606/603, 606/600.
- Bloomberg PL generics vs Santander bid DS1023/DS0726/DS0432: in PL row notes.

## Flags (by R) - strings start with "Erste", "PAP table" or "PAP close note"
- 31 May: Erste late upload 09:30. - 1 Jun: Erste 10Y spread stale (null); Erste EUR/PLN +123 pips. - 2 Jun: PAP close early 15:55.
- 3 Jun: PAP close early; UK holiday copy; TR 10Y stale. - 6 Jun: PAP close early; Erste fixing stale (NBP used); UK holiday copy; TR 10Y stale.
- 7 Jun: PAP table late edition 08:55 (7 rows after_C); HU holiday copy; TR 10Y stale / TR mixed. - 8 Jun: Erste header misprint (06/06 for 7 Jun rates); Erste FX stale (nulls).
- 9, 10 Jun: none. - 13 Jun: PAP close early 15:55. - 14 Jun: Erste late upload 09:25. - 15 Jun: PAP close early 15:52; Erste late upload 09:38.

## Gaps
- IRS 7Y null (never published). pl_bund_10y null for R 1 Jun; eurpln_close/session (except fixing) null for R 8 Jun. Nothing filled from memory.
- No BondSpot fixings available (2022 master not built yet), so the Bloomberg generics are compared only with Santander bid and PAP quotes.
- Later editions/pieces/dailies (to 1 Jul) were read only to confirm C-dated values (1D/5D cols, previous-session columns, change columns).

## Files
- Raw: erste_raw.json, paptab_raw.json, fx_raw.json, xcheck_obs.json; logs build.log, chain.log, classify.log, xcheck.log, schema_check.log.
- Downloads: dl/erste_archiwum.html, dl/erste (PDF, .hdr, .txt), dl/si/list, dl/si/tab, dl/si/fx, dl/nbp, dl/ust.
- Scripts: fetch_erste.sh, erste.py, chain.py, fetch_list.sh, fetch_urls.sh, paptab.py, xcheck.py, classify.py, fxparse.py, build.py, schema_check.py.
  Run: python3 -I scripts/erste.py dl/erste erste_raw.json; python3 -I scripts/paptab.py dl/si/tab paptab_raw.json; python3 -I scripts/fxparse.py dl/si/fx fx_raw.json;
  python3 -I scripts/build.py; python3 -I scripts/schema_check.py curves_pap_1.json <2021-12 curves_pap_1/2>.

## Note for downstream (build_specs)
- src_label: "LSEG/Refinitiv end-of-day interbank bid rates in the Santander Bank Polska daily (Codziennik) of <R>, archived at erste.pl".
- R 8 Jun: the daily's header reads 06/06/2022; the builder's header string (from C) should say 07.06.2022 with a "(misprinted 06/06/2022 in the daily)" remark.
- pap_close y2/y5/y10 = PS0424|OK0724 / PS0527 / DS0432 (see bonds keys). After_C rows on R 7 Jun: builder replaces cur with d1 (7 rows; no alt edition).
