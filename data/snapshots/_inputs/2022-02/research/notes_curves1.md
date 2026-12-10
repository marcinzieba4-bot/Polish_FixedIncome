# Working notes: February 2022 curves, part 1 (R 31 Jan seed, 1-4, 7-11, 14 Feb; C 28 Jan, 31 Jan, 1-4, 7-11 Feb)
Output: curves_pap_1.json in this folder, keyed by R (11 R). Same schema as 2021-12/research/curves_pap_1.json. Top-level key order: C, irs, fra, cds5y,
pl_bund_10y, eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src, irs_gap_note, [flags], pap_table, pap_close. No alt-edition key.

**Schema check (schema_check.log, schema_check_wide.log): 0 errors.** scripts/schema_check.py checks key order of every dict path (rows generalized), leaf
types per path and flags position against 2021-12 curves_pap_1 (and, wide run, 2021-12 curves_pap_2 + 2021-01/2021-02 curves_pap_1). Notices only:
- Expected 2022 deviation (all 11 R): `pap_close.bonds` keys are the Feb 2022 PAP FX/FI benchmarks **PS0424 / PS1026 / DS0432** (values = y2/y5/y10), not
  DS1023/PS1026/DS0432 (Dec 2021). PAP rolled its 2Y line DS1023 -> PS0424 on 27 Jan 2022 (below). If the consumer needs fixed keys, map by y2/y5/y10.
- `pl_bund_10y` = null on R 2 Feb (stale Santander spread column, flagged). Null has precedent (2021-01 curves_pap_1, R 2020-12-30); write_facts_dec.py
  then drops the CDS/spread sentence for that R (its `good` test needs both).
- No POLSTR/WIRON fields exist in curves.json (nothing to omit). WIBOR (O/N, T/N, SW, 2W, 1M, 3M, 6M, 1Y; no 9M in the Santander table) is not part of the
  curves schema (raw values in erste_raw.json).
- All 11 R: irs '7' null (not published); all other irs/fra/eur_irs/usd_irs/cds5y/eurpln fields filled; pl_bund_10y filled except R 2 Feb; every pap_close
  numeric field filled; every PAP row filled (13 rows PL..US, HU with 3Y). build.py runs 692 asserts (build.log).

## Sources / access (all fetched 10 Dec 2026, HTTP 200)
**Santander Bank Polska daily (Codziennik), archived at erste.pl.** dl/erste_archiwum.html (https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum,
5.2 MB). Groups spelled "01-2022" (19 items) and "02-2022" (20 items, every Polish business day 1-28 Feb). Ids used: 28 Jan 163893 (chain base),
31 Jan 163901, 1 Feb 163910, 2 Feb 163911, 3 Feb 163919, 4 Feb 163921, 7 Feb 163924, 8 Feb 163929, 9 Feb 163931, 10 Feb 163934, 11 Feb 163935,
14 Feb 163939; 15 Feb 163944 (audit only, chain end). Full Dec 2021-Mar 2022 item list: erste_items_2022.txt.
- Download https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (scripts/fetch_erste.sh). irs_src.url carries the archive's
  time<YYYYMMDDhhmmss> form; that stamp = HTTP Last-Modified + 1 h (CET), asserted. PDF CreationDate raw "+01'00'" (pdfinfo -isodates), stored as UTC.
- Layout as in 2021 (3 pages; 2 Feb has 4): page-2 tables "Poprzednia sesja na rynku FX <C>", "Rynek stopy procentowej <C>" with bonds DS1023 (2L) /
  DS0726 (5L) / DS0432 (10L) (Santander had not rolled its 2Y line), IRS PL/US/EZ 1,2,3,4,5,8,10L, WIBOR O/N..1Y, FRA 1x4,3x6,6x9,9x12,3x9,6x12, "Miary
  ryzyka fiskalnego" CDS 5Y USD + Spread 10L to Bund. Footnote "**Informacje odnoszą się do stawek kupna na rynku międzybankowym na koniec dnia" = bid;
  "Źródło: Refinitiv, Datastream" (asserted every R). Header date = C in every R daily (asserted); format dd/mm/yyyy except 27.01.2022 (chain base).
- Every Erste EUR and USD fixing equals the NBP table A fixing of C (dl/nbp; 019/A ... 029/A/NBP/2022), asserted.
- Chain (scripts/chain.py, chain.log): 27.01 -> 28/01 -> 31/01 -> 01/02 -> ... -> 11/02 -> 14/02: every IRS PL/US/EZ, FRA, WIBOR, bond and CDS change column
  matches the level difference within 1bp; no FX cell repeats the previous table (EUR/USD fixing is "-" throughout). Exceptions, all in the spread column:
  (a) table 01/02/2022 (daily of 2 Feb): the "Spread 10L" column repeats the 31/01 table cell for cell, level and change (PL 410/+1, HU 495/-5, IT 135/-4,
  IE 50/-2) while DS0432 fell 6bp and the Bund rose ~3bp -> stale, pl_bund_10y = null for R 2 Feb (flag; BBG PL10Y-DE10Y 403 is the C-dated alternative);
  its CDS column did refresh and is used; (b) table 03/02/2022 (daily of 4 Feb): PL spread 385 matches BBG 385 but its change (-13) is inconsistent with the
  02/02 level 402 (implies 398); the level is used, note only. HU/IT spread changes in the same table are also inconsistent (not used).
**Upload stamps: every Feb 2022 archive upload is after 09:00 (09:02-09:34).** Dec 2021 rule applied: > 24 min late flagged (R 1 Feb 34 min, 11 Feb 28,
14 Feb 31; values used); 2-21 min recorded in irs_src.upload only. Caveat as in 2021: the stamp is the erste.pl archive upload time; the bank's own 2022
distribution time is unknown.

**PAP/Bloomberg cross-country table.** https://strefainwestorow.pl/wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw (no "-tabela"), one edition
every weekday 26 Jan - 22 Feb (20 fetched, dl/si/tab), published 06:32-06:57 CET (in scope 06:33-06:49), header column = R date, cols current/1D/5D/1M/3M/12M,
rows PL, HU(3Y), CZ, TR, IE, IT, PT, ES, DE, FR, UK, JP, US, footnote "Rentowności dla typowych obligacji, podane za agencją Bloomberg.(PAP Biznes)"
(asserted). **No stamp column in any edition** (all unstamped). Article time = `<time class="pr-1" datetime=...>`.
- Listing https://strefainwestorow.pl/wiadomosci?page=N (10 Dec 2026): p2745-2785 = 18 Feb back to 25 Jan 2022 (dl/si/list, all_links.txt; page map in
  METHOD_curves.md). Sequential fetch only (one proxy reset at ~4 req/s; --max-time 40 + sleep).
- Mapping and cross-check (scripts/xcheck.py, xcheck.log; build check xcheck_build.log): EU/CEE/TR rows current = C close, 1D = C-1, 5D = C-5 weekdays;
  JP/US live (current = R morning, 1D = C close, 5D = R-5 weekdays), **except the 11 Feb edition (Japanese holiday), whose JP and US rows are laid out as
  closes** (current = 10 Feb close, 1D = 9 Feb, 5D = 3 Feb; US current 1.58/1.95/2.03 vs UST 10 Feb 1.61/1.96/2.03): JP/US set live = false, c_close =
  current col, flagged. With that, 0 conflicts in EU/CEE rows and JP/US; the plain live mapping gives 4 JP/US (cc,date) conflicts, all from the 11 Feb edition,
  vs 28 for the EU mapping. TR: 11 conflicts, all from post-R editions (TR 10Y array frozen [20.9, 20.83, 21.43, 22.68, 18.69, 12.58] in the 15, 16, 17, 18,
  21, 22 Feb editions; TR 5Y 17 -> 18 Feb copy), so later 5D cols do not confirm the 8-11 Feb TR closes; in-scope TR current cols are confirmed by the next
  edition's 1D col (noted in each TR row). curves2: flag the TR copies in its R.
- C 4 Feb JP/US d1 is repeated in no other edition (the 11 Feb edition, whose 5D col would carry it, is laid out as closes); not contradicted; US d1 1.31/1.77/1.91
  vs UST 1.31/1.78/1.93.
- papcopy.log (identical consecutive arrays): in scope only JP 2Y 2 -> 3 Feb and 8 -> 9 Feb (flat JGB 2Y, note only, d1 not affected) and JP 2Y/5Y 10 -> 11 Feb
  (holiday, inside the 11 Feb flag). FR 2Y -0.64 three days in a row (31 Jan-2 Feb editions, 1M+ cols differ): genuine flat print, not a copy.
- US d1 vs US Treasury par curve (dl/ust/ust2022.csv, C-dated): within 0-3bp on every C. The builder uses the Treasury curve for US anyway.
- PL generics (no 2022 BondSpot fixing file available to this agent): BBG minus Santander DS1023/DS0726/DS0432 = 2Y -6..-5, 5Y -7..0, 10Y -2..+1 bp
  (BBG 10Y tracks DS0432; BBG 2Y sits ~5bp below DS1023, consistent with a shorter line such as PS0424/OK0424); BBG minus PAP last quote (PS0424/PS1026/
  DS0432) 2Y -1..+8, 5Y -5..+9, 10Y -4..+7. Constituents not identified; no generic roll visible 26 Jan-22 Feb.

**PAP "DZIEŃ NA FX/FI" (pap_close).** Two pieces per day on strefainwestorow.pl (dl/si/fx; 27 Jan - 15 Feb; plus 21 and 26 Jan in dl/si/fx_pre for the roll).
The last piece of each C has a quote table; its quote time is confirmed by the next piece's previous-session column ("<weekday> HH.MM") with identical yields
and FX (asserted; 2Y within 0.005 where the morning piece rounds to 2 decimals).
- **2022 benchmarks: 2Y PS0424 (from 27 Jan 2022), 5Y PS1026, 10Y DS0432.** Pieces to 26 Jan quote DS1023; the 27 Jan 10:12 piece is the first with PS0424;
  the 27 Jan 16:32 piece stars the 26 Jan 15.46 value ("3,134*", footnote "*Notowania dla benchmarku DS1023"). Every afternoon piece 27 Jan-15 Feb
  labels PS0424. **Trap:** the morning pieces of 31 Jan (09:48) and 1 Feb (09:42) still print the label "DS1023", but their values are PS0424's (previous-session
  cols 3,39 and 3,61 = PS0424 3,392 / 3,61 of the previous afternoon; Santander DS1023 was 3.49 / 3.70). PS0424 quoted to 3 decimals except some morning pieces.
  The brief's guess (DS1023/PS1026/DS0432 may have rolled) is right for 2Y only.

| R | C | Erste id | header | created | upload CET | PAP table | FX/FI pub / quotes | PS0424/PS1026/DS0432 | PAP EUR/PLN | Erste close | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2022-01-31 | 2022-01-28 | 163901 | 28/01/2022 | 07:58Z | 09:15:56 | 06:33 | 16:22 / 16:08 | 3.392/3.98/4.04 | 4.5907 | 4.5886 | 0 |
| 2022-02-01 | 2022-01-31 | 163910 | 31/01/2022 | 07:51Z | 09:34:23 | 06:42 | 16:35 / 16:24 | 3.61/4.06/4.08 | 4.5848 | 4.5827 | 1 |
| 2022-02-02 | 2022-02-01 | 163911 | 01/02/2022 | 07:38Z | 09:02:37 | 06:33 | 16:22 / 15:48 | 3.657/4.06/4.03 | 4.5686 | 4.5689 | 1 |
| 2022-02-03 | 2022-02-02 | 163919 | 02/02/2022 | 07:31Z | 09:13:17 | 06:48 | 17:17 / 16:50 | 3.65/4.02/3.97 | 4.5503 | 4.5434 | 1 |
| 2022-02-04 | 2022-02-03 | 163921 | 03/02/2022 | 07:57Z | 09:21:30 | 06:37 | 16:03 / 15:28 | 3.697/4.09/4.03 | 4.5308 | 4.5344 | 1 |
| 2022-02-07 | 2022-02-04 | 163924 | 04/02/2022 | 07:27Z | 09:15:22 | 06:33 | 15:04 / 14:55 | 3.507/3.86/3.83 | 4.5517 | 4.5587 | 2 |
| 2022-02-08 | 2022-02-07 | 163929 | 07/02/2022 | 07:35Z | 09:09:51 | 06:34 | 16:48 / 16:31 | 3.538/3.90/3.87 | 4.5369 | 4.5374 | 0 |
| 2022-02-09 | 2022-02-08 | 163931 | 08/02/2022 | 07:47Z | 09:14:25 | 06:35 | 17:05 / 16:50 | 3.510/3.88/3.86 | 4.5321 | 4.5316 | 0 |
| 2022-02-10 | 2022-02-09 | 163934 | 09/02/2022 | 07:30Z | 09:17:15 | 06:48 | 17:03 / 16:34 | 3.515/3.91/3.93 | 4.4924 | 4.4943 | 0 |
| 2022-02-11 | 2022-02-10 | 163935 | 10/02/2022 | 08:22Z | 09:28:45 | 06:43 | 16:33 / 16:06 | 3.535/3.94/3.96 | 4.4963 | 4.4987 | 2 |
| 2022-02-14 | 2022-02-11 | 163939 | 11/02/2022 | 07:54Z | 09:31:51 | 06:49 | 16:23 / 15:50 | 3.547/3.95/3.99 | 4.5277 | 4.5243 | 1 |

## Cross-checks (notes)
- **Bloomberg PL C close minus PAP last quote** (2Y/5Y/10Y bp; 2Y different bonds): 28.01 +5/+1/+1; 31.01 +4/+2/+2; 01.02 +4/+3/+4 (15:48 quotes);
  02.02 +3/+2/+2; **03.02 -1/-5/-4 (early, 15:28)**; **04.02 +8/+9/+7 (early, 14:55: piece published 15:04, after the 14:30 US payrolls; the later closes are
  8-9bp higher)**; 07.02 +4/+3/+2; 08.02 +1/-1/+2 (MPC decision day; 16:50 quotes); 09.02 +4/+2/+1; 10.02 +5/+1/+3 (16:06 quotes, after the
  14:30 US CPI); 11.02 +3/+1/+1 (15:50 quotes). Flag rule (early piece AND >= 5bp) met on 03.02 (R 4 Feb) and 04.02 (R 7 Feb): "PAP close note" flags.
  Early pieces (quotes before 16:00): 01.02 15:48, 03.02 15:28, 04.02 14:55, 11.02 15:50.
- **Erste EUR/PLN close minus last PAP quote** (pips): 28.01 -21; 31.01 -21; 01.02 +3; **02.02 -69**; 03.02 +36; **04.02 +70**; 07.02 +5; 08.02 -5;
  09.02 +19; 10.02 +24; 11.02 -34. Flagged when >= 60 pips (R 3 Feb, R 7 Feb). No FX block is stale; fixings = NBP of C. On both flagged days the next-morning
  PAP quote lies on the Erste side (4.5429 at 9:51; 4.5532 at 9:28). eurpln_close kept as published (convention); C-dated alternative: pap_close.eurpln.
- **Erste PL-Bund spread vs BBG PL10Y-DE10Y** (Erste/BBG bp, C 28.01..11.02): 409/410, 410/409, **410 (stale)/403**, 402/395 (+7), 385/385, 371/369, 368/366,
  363/361, 374/373, 370/371, 373/370. Erste's 10L is DS0432; note only except the stale 01.02 cell.
- Santander 2Y DS1023 +21bp on 31 Jan (3.49 -> 3.70), consistent with the BBG 2Y (3.44 -> 3.65) and PAP PS0424 (3.392 -> 3.61); not an anomaly.

## Flags (by R) - strings start with "Erste", "PAP table" or "PAP close note"
- 31 Jan: none.
- 1 Feb: Erste late upload 09:34 (values used).
- 2 Feb: Erste spread STALE -> pl_bund_10y = null (BBG alternative 403).
- 3 Feb: Erste EUR/PLN 69 pips below PAP (16:50 quote).
- 4 Feb: PAP close note (early 15:28 quotes; BBG -1/-5/-4).
- 7 Feb: Erste EUR/PLN +70 pips (PAP quote 14:55); PAP close note (early 14:55; BBG +8/+9/+7).
- 8, 9, 10 Feb: none.
- 11 Feb: Erste late upload 09:28; PAP table JP/US rows of the 11 Feb edition are closes, not live (Japanese holiday), live = false.
- 14 Feb: Erste late upload 09:31.

## Gaps
- IRS 7Y null for all R (not published). pl_bund_10y null for R 2 Feb (stale). Nothing else null.
- No 2022 BondSpot fixings available to this agent (2022 master being built elsewhere): Bloomberg PL generics compared only with PAP quotes and Santander
  bonds; constituents not identified.
- Original 2022 distribution times of the Santander daily unknown (archive upload stamps used; all after 09:00).
- Nothing filled from memory. Later editions/pieces/dailies (to 22 Feb) were read only to confirm C-dated values (1D/5D cols, previous-session columns,
  change columns); no later commentary used.

## Files
- Raw parses: erste_raw.json, paptab_raw.json, fx_raw.json, fx_pre_raw.json, xcheck_obs.json; logs build.log, chain.log, xcheck.log, xcheck_build.log,
  papcopy.log, schema_check.log, schema_check_wide.log.
- Downloads: dl/erste_archiwum.html, dl/erste (PDF, .hdr, .txt), dl/si/list (listing pages + all_links.txt), dl/si/tab, dl/si/fx, dl/si/fx_pre, dl/nbp, dl/ust.
- Scripts: fetch_erste.sh, fetch_list.sh, fetch_urls.sh, erste.py, chain.py, paptab.py, xcheck.py, papcopy.py, fxparse.py, build.py, schema_check.py.
  Run: python3 -I scripts/erste.py dl/erste erste_raw.json; python3 -I scripts/paptab.py dl/si/tab paptab_raw.json; python3 -I scripts/fxparse.py dl/si/fx
  fx_raw.json; python3 -I scripts/xcheck.py; python3 -I scripts/build.py; python3 -I scripts/schema_check.py curves_pap_1.json <template files>.
  build.py: change RC (and EU_LAYOUT_JPUS, the 4 Feb special case) for part 2; it needs erste_items_2022.txt.

## Note for downstream (build_specs)
- src_label must say Santander Bank Polska: "Refinitiv/Datastream end-of-day interbank bid rates in the Santander Bank Polska daily (Codziennik) of <R>,
  archived at erste.pl". irs_src.publisher carries that label.
- pap_close y2/y5/y10 = PS0424/PS1026/DS0432 (bonds keyed by these). PAP table URL has no "-tabela" suffix.
- R 2 Feb: pl_bund_10y null (write_facts then omits both CDS and spread for that R; CDS 43 is valid if a separate sentence is wanted).
