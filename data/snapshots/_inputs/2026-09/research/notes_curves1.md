# Working notes: September 2026 curves, part 1 (R 1-4, 7-11, 14, 15 Sep; C 31 Aug, 1-4, 7-11, 14 Sep)
Output: curves.json in this folder, keyed by R (11 R). Same schema as 2026-08/research/curves_pap_1.json (top-level key order C, irs, fra, cds5y, pl_bund_10y,
eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src, irs_gap_note, [flags], pap_table, pap_close; asserted identical, incl. pap_table/pap_close/bonds/rows
order). Schema checks (schema_check.log): scripts/schema_check.py (strict key order and leaf types) **0 key/order errors** against the August curves_pap_1.json
alone; the only notices are null leaves the August part-1 file never needed (irs 1-10Y null in R 1 Sep, cds5y/pl_bund_10y null in R 11 Sep); against
August part 1+2: irs nulls only; **against all May-Aug curves_pap_1/2 (83 R): 0 errors** (precedents: May R 5 May all-null irs, Aug R 17 null cds/spread).
scripts/schema_check_c1.py vs May-Aug: 0 errors (123 of 125 template paths present; absent: `pap_table.why` (alt edition) and list-type row stamps).
scripts/sim_builder.py replays the PAP part of build_specs_aug.py (edition pick, live rows dropped, d1 for after_C rows): values reaching the spec = c_close for
every row of all 11 R (sim_builder.log). No FRA value is null anywhere (write_facts formats fra['9x12'] etc.).
Optional keys used: `flags`, row `note`, `pap_close.note`. **No alt edition and no after_C row**: every R edition was published 06:34-07:30, before the open,
and no edition falls between C and R (29-30 Aug, 5-6 Sep, 12-13 Sep return 404).

**Content-level summary**
- **R 1 Sep (C 31 Aug, UK Summer bank holiday): Erste PL IRS STALE -> irs all null**, flagged (May R 5 May precedent; not reconstructible). FRA/CDS/spread/US/EZ fresh.
- **R 2 Sep: PL IRS fresh, but its change column (+10..+15) is measured against the stale 31.08 print** (two-session change), flagged as an Erste note (May R 6 May).
- **R 11 Sep (C 10 Sep): every rate table of the 11 Sep daily (IRS PL/US/EZ, FRA, bonds, CDS/spread) is an exact copy of the 09/09 tables** under a 10/09/2026 header
  (WIBOR and FX fresh). Per the coordinator's mid-run note (April R 9/R 14 precedent): **irs/fra/eur_irs/usd_irs DERIVED** = 14 Sep daily (11.09) level minus
  change column (+-1bp), irs_src = the 14 Sep daily; **cds5y and pl_bund_10y NULL**; EUR/PLN read directly from the R daily's fresh FX block. Flagged.
- **R 8 Sep (C 7 Sep, US Labor Day): Erste US IRS = 4 Sep levels (1-5Y identical, 0 change; 8Y/10Y 0/+1)** kept, flagged (May R 26 May precedent); PAP US d1 =
  4 Sep close carried, flagged.
- **Benchmarks: 5Y switch PS0731 -> PS1031 on C = 14 Sep (R 15 Sep)** in PAP FX/FI (14 Sep 10:00 piece, "* zmiana benchmarku") and in the Bloomberg PL 5Y
  generic (same day); Erste's bond table keeps PS0731 through the 16 Sep daily (15.09 table); BondSpot fixing list: no PS1031 up to C (first in the coordinator's
  28 Sep file, part 2). 2Y PS0728 and 10Y DS0436 unchanged in all sources. Flagged in R 15.
- R 4 Sep: no 3 Sep afternoon FX/FI piece on the listing -> pap_close = "czwartek 16:35" column of the 4 Sep 09:25 piece (June R 3 Jun precedent), flagged; Erste
  03.09 EUR/PLN close (4.3228) and NBP fixing lie below the printed session min (4.3245), flagged (values kept as printed).
- R 10 Sep: Bloomberg PL 9 Sep closes high vs PAP/BondSpot/Erste (10Y ~5bp; 2Y late move), flagged (PAP table).
- R 1 Sep: PAP UK row = 28 Aug close (UK holiday), flagged. R 15 Sep: PAP HU row stamped 11.09 (no 14 Sep HU close), flagged.
- Late Erste uploads (coordinator: record): 3 Sep 09:05:25 and 15 Sep 09:01:47 CEST (URL stamps; PDFs created 08:50:14 / 08:49:26 CEST): recorded in
  irs_src.upload with a "(late: ...)" suffix, not flagged (a few minutes, as 6 Aug 09:11 and the June/July cases). (Outside part 1: 17 Sep 09:11, 30 Sep 09:24.)
Raw parses: erste_raw_all.json (dailies 31 Aug to 16 Sep), paptab_raw.json (PAP tables 24 Aug to 22 Sep), fx_raw.json (FX/FI pieces 28 Aug to 15 Sep),
xcheck_obs.json. Logs: erste_parse.log, stale.log, paptab_parse.log, xcheck.log, papcopy.log, fxparse.log, spreadcheck.log, benchcheck.log, ps1031.log, build.log,
schema_check.log, sim_builder.log.
Renders: render/p2_20260831-2.png, p2_20260901-2.png, p2_20260910-2.png, p2_20260911-2.png (page 2). Checked by eye: the 1 Sep page (PL IRS column 4,07 (-1),
4,27 (0), 4,36 (0), 4,44 (0), 4,57 (4), 4,75 (-1), 4,91 (0)) and the 11 Sep page (headed 10/09/2026, every rate table identical to the 10 Sep page) match the parse.

Downloads (all fetched 7 Dec 2026):
- dl/ids_all.tsv: ids from SP/dl/erste_archiwum.html, groups 08-2026 and 09-2026 (scripts/ids.py); dl/ids.tsv: 31 Aug to 16 Sep.
- dl/erste: PDFs + pdftotext -layout (31 Aug base, 1-15 Sep set, 16 Sep audit). The 31 Aug and 1 Sep PDFs are byte-identical to SP/agent_aug_curves2/dl/erste.
- dl/si/tab: tYYYYMMDD = HTTP 200, xYYYYMMDD = 404 page (fetch.log; 3 connection resets, retried by curl). dl/si/fx: pieces + fx_slugs.txt + fetch.log.
  dl/si/list: p158-186 + probe150/160 + fetch.log + all_links.txt. dl/nbp: NBP table A EUR/USD 27 Aug-16 Sep. dl/bondspot: copies of the coordinator's
  SP/sep/raw/bondspot_*.json (31 Aug-29 Sep) and SP/aug/raw 27/28 Aug.
Scripts (scripts/):
- From SP/agent_aug_curves1/scripts: ids.py, stale.py, paptab.py, fxparse.py, xcheck.py (part-1 version: 'curL' excluded), papcopy.py, show.py, tabdump.py,
  schema_check.py, schema_check_c1.py, sim_builder.py, fetch_tab.sh, fetch_list.sh, fetch_fx.sh, benchcheck.py (now also PS1031 and the PAP 5Y label);
  build_aug_c1.py = the August build kept for reference (build_jul_c1.py, build_c2.py, finalize_c2.py, xcheck_c2.py likewise).
- From SP/agent_aug_curves2/scripts (copies in scripts/aug2/): erste.py ('#N/A' cells), fetch_erste.sh, spreadcheck.py (5Y label PS1031-aware).
- erste.py extended: **the 16 Sep daily has English table headings** ("Last session in the FX market", "Interest rate market", "IRS on the interbank market",
  "WIBOR rates", "FRA rates on the interbank market", "CDS rates and 10Y yield spread vs. German Bund", English country names, footnote "Information shows
  bid levels on the interbank market at the end of the trading day", "Source: LSEG, Datastream"). All set dailies (31 Aug-15 Sep) are Polish.
- New: build.py (September; all asserts, flags, notes), ps1031_yield.py (yield from BondSpot bid/ask mids for PS1031 4.75% 25 Oct 2031 and PS0731 4.00%
  25 Jul 2031, T+2 settlement; audit only: identifies the bond behind the Bloomberg/PAP 5Y).
Run (from this folder): `python3 -I scripts/ids.py ../dl/erste_archiwum.html 08-2026,09-2026 | sort > dl/ids_all.tsv; scripts/fetch_erste.sh dl/ids.tsv dl/erste`
(+ pdftotext -layout); `python3 -I scripts/erste.py dl/erste erste_raw_all.json; python3 -I scripts/stale.py erste_raw_all.json`;
`scripts/fetch_tab.sh 2026-08-24 2026-09-22 dl/si/tab; python3 -I scripts/paptab.py dl/si/tab paptab_raw.json; python3 -I scripts/xcheck.py paptab_raw.json xcheck_obs.json;
python3 -I scripts/papcopy.py paptab_raw.json`; `scripts/fetch_list.sh 158 186 dl/si/list; scripts/fetch_fx.sh dl/si/fx/fx_slugs.txt 20260828 20260915 dl/si/fx;
python3 -I scripts/fxparse.py dl/si/fx fx_raw.json`; `python3 -I scripts/spreadcheck.py .; python3 -I scripts/benchcheck.py . dl/bondspot; python3 -I
scripts/ps1031_yield.py dl/bondspot; python3 -I scripts/build.py .`, then schema_check*.py and sim_builder.py.

## Sources / access (all fetched 7 Dec 2026, HTTP 200 unless noted)
- **Erste archive:** SP/dl/erste_archiwum.html, group "09-2026" (21 items, one per weekday 1-30 Sep) + "08-2026" for the base. Ids by publication date:
  31-08 169696 (chain base, C 28 Aug), 01-09 169705, 02-09 169707, 03-09 169710, 04-09 169711, 07-09 169715, 08-09 169718, 09-09 169719, 10-09 169721,
  11-09 169723, 14-09 169726, 15-09 169730; 16-09 169732 audit only. **A daily exists for every R.** URL https://www.erste.pl/regulation_file_server/download?id=<id>
  &lang=pl_PL (curl -L); irs_src.url carries the archive's time<YYYYMMDDhhmmss> form. Every PDF: 4 pages, Erste Bank Polska, Producer "Microsoft Word dla
  Microsoft 365", bid footnote and "Źródło: LSEG, Datastream" (asserted; 16 Sep in English).
- **PDF CreationDate (UTC) / URL upload stamp (CEST):** base 31 Aug 06:46:50Z / 08:48:18; 1 Sep 06:33:15Z / 08:55:28; 2 Sep 06:33:46Z / 08:49:22;
  **3 Sep 06:50:14Z / 09:05:25 (late, 5 min)**; 4 Sep 06:22:17Z / 08:37:43; 7 Sep 06:31:02Z / 08:46:17; 8 Sep 06:14:48Z / 08:38:25; 9 Sep 06:29:05Z / 08:38:58;
  10 Sep 06:25:13Z / 08:42:10; 11 Sep 06:41:46Z / 08:55:21; 14 Sep 06:48:37Z / 08:59:34; **15 Sep 06:49:26Z / 09:01:47 (late, 1 min)**; (16 Sep 06:23:45Z /
  08:37:11 audit). All created on the morning of their date before 09:00 CEST.
- **Header formats:** dd.mm.yyyy + decimal commas in the 31 Aug-4 Sep, 14, 15 and 16 Sep dailies (headed 28.08, 31.08, 01.09-03.09, 11.09, 14.09, 15.09);
  dd/mm/yyyy + decimal points in the 7-11 Sep dailies (headed 04/09-10/09). Both the rate-table header and the FX "Poprzednia sesja" header equal C in every R
  daily (asserted; for R 11 Sep the printed header 10/09/2026 sits over copied 09/09 rate tables, see A).
- **NBP API table A** (api.nbp.pl): EUR 168/A 4.3264 (31 Aug), 169/A 4.3328, 170/A 4.3311, 171/A 4.3211, 172/A 4.3179 (4 Sep), 173/A 4.3100, 174/A 4.3155,
  175/A 4.3171, 176/A 4.3180, 177/A 4.3228 (11 Sep), 178/A 4.3391 (14 Sep). **Every Erste "fixing" equals the NBP fixing of C** (asserted; incl. the 11 Sep
  daily's fresh FX block = 10 Sep fixing).
- **strefainwestorow listing** (https://strefainwestorow.pl/wiadomosci?page=N, 7 Dec 2026): probes p150 = 22 Sep, p160 = 15/16 Sep. Pages 158-186 fetched in
  ascending order (all 200, 60 links; resets on p171/p181 retried). Dates by page: 28 Aug = 185-186; 31 Aug = 183-185; 1 Sep = 181-183; 2 Sep = 179-181;
  3 Sep = 177-179; 4-6 Sep = 175-177; 7 Sep = 173-174; 8 Sep = 171-173; 9 Sep = 169-171; 10 Sep = 167-169; 11-13 Sep = 165-167; 14 Sep = 162-165;
  15 Sep = 160-162; 16 Sep = 158-160.
- **PAP table:** /wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw-tabela. Editions for every weekday 24 Aug-22 Sep **except 18 Sep (404; part 2)**;
  weekends 404.
- **FX/FI pieces:** two per C except **3 Sep (only the 09:25 morning piece is listed; its afternoon piece, whose 16:35 quotes the 4 Sep 09:25 piece shows as
  "czwartek 16:35", is on no listing page and was not found by web search)**. 31 Aug: 09:18 and 14:12 (14:00 quotes; early). 11 Sep: the morning piece
  was published at 10:06, 14 Sep at 10:00. Only the quote tables (and the '*' footnote) were read; the 1 Sep Erste commentary sentence on IRS was read only
  for the staleness test. The 15 Sep 09:15 piece labels its column "9:10" (one-digit hour; handled).
- **BondSpot** (coordinator's SP/sep/raw/bondspot_YYYYMMDD.json, C-dated): fixing yields used only to identify the bond behind the Bloomberg generic / PAP /
  Erste rows; PS1031 is in the `quotes` list from 31 Aug (bid/ask; 'last'/'volume' 96.45/100000 on 1 Sep and 96.27/20000 on 3 Sep), not in the `fixing`
  list until the 28 Sep file (part 2). (Coordinator: first Catalyst trade 14 Sep; not checked here.)

## A. Erste tables (main values in curves.json)
- For all 11 R the R-dated daily exists and both headers equal C. Direct reads except: R 1 Sep irs (null), R 11 Sep irs/fra/eur_irs/usd_irs (derived) and
  cds5y/pl_bund_10y (null). IRS 7Y not in the table: null and irs_gap_note every R (extended in R 1 and R 11).
- **Chain and change columns** (stale.log): 28.08 -> 31.08 -> 01.09 -> 02.09 -> 03.09 -> 04/09 -> 07/09 -> 08/09 -> 09/09 -> [10/09 copy] -> 11.09 -> 14.09 (-> 15.09
  audit). Every IRS (PL/US/EZ), FRA, WIBOR, bond, spread and FX change column matches the day-on-day level difference within +-1bp, **except** the copied 10/09
  table (all its blocks print the 09/09 changes) and 10/09 -> 11.09 (measured against the unprinted true 10 Sep levels: PL IRS diffs +6..+8 vs changes 0/+1,
  US +12..+20 vs +1..+5, EZ +6..+12 vs -1..+1, FRA +3..+8, bonds -1/+9/+9 vs +1/+2/+3, FR/HU/ES/IT/PT spreads). Exact-copy test: no block is a copy except the
  10/09 rate tables (all) and the CDS block 28.08 -> 31.08 -> 01.09 (double repeat; spread column moved; CDS values hardly move, PL 51/50; not flagged).
  The CDS change column is always 0 (PL 51 -> 50 on 09/09 and 50 -> 51 on 11.09 print 0). cds5y: 51 every R except R 10 Sep (50) and R 11 Sep (null).
- **R 1 Sep (C 31 Aug, UK Summer bank holiday): PL IRS STALE -> irs null (flag).** PL IRS 4.07 (-1) / 4.27 (0) / 4.36 (0) / 4.44 (0) / 4.57 (+4) / 4.75 (-1) /
  4.91 (0): 2Y/3Y/4Y/10Y identical to 28.08, 1Y/5Y/8Y -1/+4/-1. Same day: BBG PL 2Y/5Y/10Y +9/+9/+8, BondSpot PS0728/PS0731/DS0436 +6/+11/+8, Erste bonds
  +9/+10/+8, PAP 15:17 -> 14:00 +9/+9/+9, FRA 0/-1/+8/+9/+6/+8, EZ IRS +3..+4, US IRS 0..+4; the daily's own commentary: IRS curve up ~6-7bp, bonds +8-11bp.
  IRS-bond spreads (IRS 2Y - BBG 2Y; IRS 10Y - BBG 10Y): -11/-107 (28.08), -20/-115 (31.08), -10/-105 (01.09). [Post-R] the 01.09 change columns
  (+11/+13/+15/+14/+10/+13/+13) are measured from the printed stale levels (level minus change = 31.08 print within 1bp), so no 31 Aug value can be backed out
  (two-day +9..+15 vs BBG +12/+13/+11). Not an exact copy (3 tenors moved), unlike 5 May, but 4 tenors are copies and the other 3 contradict every market
  move of the day; the whole block is nulled (printed values in the flag). Coordinator's mid-run note (four tenors identical, text says +6-7bp): confirmed.
  Kept fresh: fra, eur_irs, usd_irs, cds5y 51, pl_bund_10y 276 (BBG gap 274), FX.
- **R 2 Sep (C 1 Sep): fresh**; PL IRS change column = two-session change vs the stale 31.08 print (flag "Erste note"); 1 Sep alone: BBG +3/+4/+3, Erste bonds
  +3/+3/+2.
- **R 8 Sep (C 7 Sep, US Labor Day):** US IRS 4.41/4.50/4.52/4.52/4.54 (1-5Y identical to 04/09, change 0), 8Y/10Y 4.62/4.68 (0/+1): the 4 Sep levels, kept,
  flagged (May R 26 May kept identical US IRS on Memorial Day). PL IRS +2/+2/+1/+2/+2/+4/+3, EZ +2..+5, FRA, CDS/spread, FX fresh. Coordinator note: confirmed.
- **R 11 Sep (C 10 Sep): STALE RATE TABLES -> derived / null (flag).** The 11 Sep daily (headed 10/09/2026) repeats every value and change of the 09/09 IRS PL/US/EZ,
  FRA, bond and CDS/spread tables (render p2_20260911 vs p2_20260910); WIBOR (O/N 3.60 (+1) etc.) and FX (min 4.3120 ... close 4.3235, fixing 4.3180 = NBP
  176/A) are fresh. No daily prints a 10.09 rate table. Derived 10 Sep levels = 14 Sep daily (headed 11.09) level minus change column:
  PL IRS 4.28/4.53/4.66/4.76/4.84/5.08/5.23 (+5..+7 vs 9 Sep); FRA 3.88/4.05/4.39/4.55/4.12/4.49; US IRS 4.59/4.72/4.74/4.74/4.75/4.80/4.82 (+10..+15; UST
  +16/+14/+12 on 10 Sep); EZ IRS 3.21/3.42/3.45/3.46/3.46/3.50/3.53 (+5..+13; Bund +17/+11/+6). Validation: the same method reproduces every printed previous
  level of every other transition 31 Aug-16 Sep within 1bp (build.py asserts). cds5y null (change column always 0); pl_bund_10y null as instructed ("keep
  cds/spread null if not quoted"); the method would give 278 vs the BBG gap 275 (reference only, in the flag). irs_src = the 14 Sep daily (header_date "derived
  10.09.2026 (...)"); fx_header_date names the R daily from which EUR/PLN is read. Coordinator note (whole IRS/FRA/bond/spread block identical, rebuild per
  April): done for IRS/FRA/EUR/USD; spread/CDS null. If only direct reads are acceptable, null irs/fra/eur_irs/usd_irs (but write_facts formats FRA values).
- **R 14 Sep (C 11 Sep):** fresh; its change columns are one-session changes vs the true (unprinted) 10 Sep levels, i.e. consistent with the derived R 11 values;
  not flagged.
- **Erste PL-Bund spread vs BBG PL10Y-DE10Y gap** (spreadcheck.log; Erste/BBG (diff)): [28.08 273/270 (+3) base]; 31.08 276/274 (+2); 01.09 277/275 (+2); 02.09 280/278
  (+2); 03.09 278/277 (+1); 04/09 279/276 (+3); 07/09 278/278 (0); 08/09 281/277 (+4); **09/09 277/280 (-3: the BBG PL 10Y is high, see B; implied Bund leg 3.44 =
  BBG DE 10Y)**; [10/09 copy 277 vs 275; FR/IT/ES/PT copies 4-5bp off their BBG gaps]; 11.09 280/278 (+2); 14.09 290/289 (+1); [15.09 289/286 audit]. Implied
  Bund leg within 1bp of BBG DE 10Y every fresh day; FR/IT/ES/PT/IE within 0-2bp. build.py asserts 0..+4 except R 10 Sep.
- **EUR/PLN close, Erste vs the last PAP quote of C:** 31.08 4.3301/4.3279 (14:00, early); 01.09 4.3290/4.3294 (17:48); 02.09 4.3281/4.3298 (16:35);
  **03.09 4.3228/4.3257 (16:35 via 4 Sep piece; Erste close and NBP fixing 4.3211 below the printed min 4.3245: flagged R 4)**; 04/09 4.3119/4.3160 (16:55, 41 pips;
  inside min-max; 7 Sep Erste open 4.3130, PAP 09:06 4.3131; note only); 07/09 4.3112/4.3102; 08/09 4.3112/4.3129; 09/09 4.3137/4.3144; 10/09 4.3235/4.3255
  (16:50); 11.09 4.3239/4.3234; **14.09 4.3414/4.3468 (16:50, 54 pips; inside min-max 4.3228-4.3487; 15 Sep Erste opening 4.3440, PAP 09:10 4.3439; note only,
  as the 47-pip 20 Aug case)**. Every PAP last quote lies inside Erste's min-max except 03.09 (min misprint). eurpln_close is Erste's.
- Erste opening rate ("Dzisiejsze otwarcie") is 4.3110 in both the 8 and 9 Sep dailies (not an output field).
- Erste bond table (not used): labels PS0728 (2L) / PS0731 (5L) / DS0436 (10L) in every daily 31 Aug-16 Sep (asserted for R dailies). 2L 1-3bp below the BBG 2Y,
  5L 7-9bp above the BBG 5Y, 10L 1-2bp above the BBG 10Y, except 07/09 (2L +7 / 5L -4 vs BBG +4/+5: 2L 1bp above, 5L = BBG, 10L = BBG), 08/09 (2L -8 / 5L +7
  vs BBG -4/-2) and 09/09 (10L 3bp below BBG); 14.09: 2L 2bp above BBG; from 14.09 the 5L sits only 2-3bp above the BBG 5Y (the generic rolled to PS1031).
- HU spread (not used): 03.09 224 (-15), 04/09 213 (-11).

## B. PAP/Bloomberg tables
- Columns current, 1D, 5D, 1M, 3M, 12M (HU 3Y). R editions: 1 Sep 06:34, 2 Sep 06:35, 3 Sep 06:35, **4 Sep 07:20 (unstamped)**, 7 Sep 06:37, 8 Sep 06:34,
  9 Sep 06:41, 10 Sep 07:28, **11 Sep 07:30 (unstamped)**, 14 Sep 06:34, 15 Sep 06:36. All before 09:00; no after_C row; intraday_on_C false everywhere.
- Stamped editions: every EU/CEE/TR row stamped C except **UK 28.08 in the 1 Sep edition (UK bank holiday on C; row identical to the 31 Aug edition; flagged)**
  and **HU 11.09 in the 15 Sep edition (row identical to the 14 Sep edition, no 14 Sep HU close; flagged)**. JP/US clock-stamped 06:00-07:26 on R (live, d1);
  the 7 Sep US row is stamped 06:00 (= 00:00 New York on Labor Day; current = 1D = 4 Sep close).
- **Unstamped 4 Sep (07:20) and 11 Sep (07:30) editions:** EU/CEE/TR current = C close (4 Sep: = 7 Sep edition 1D col, 11 Sep edition 5D col; 11 Sep: = 14 Sep
  edition 1D col only; the 17 Sep edition 5D col covers 9 Sep and the 18 Sep edition is 404); JP live (14:20/14:30 JST; current differs from 1D); US live (current differs from 1D in at least one tenor;
  1D = C close, 5D = R-7 close). Row notes.
- **US Labor Day (C 7 Sep, R 8 Sep):** US d1 4.37/4.54/4.78 = the 4 Sep close carried (7 Sep edition 1D, 11 Sep 5D for 4 Sep; 14 Sep 5D for 7 Sep). Flagged.
- **9 Sep closes (R 10 Sep):** BBG PL 4.59/5.59/6.24 (+9/+4/+10) vs PAP 16:55 4.52/5.57/6.17 (+5/+3/+4), BondSpot 4.49/5.56/6.16 (+2/+2/+4), Erste end-of-day
  4.56/5.67/6.21 (+8/+3/+4): 2Y late-session rise confirmed by Erste; the 10Y ~5bp high vs every other source (Erste spread 3bp below the BBG gap). Flagged (PAP table);
  R 11 PL row note: the 10Y 1D change on 10 Sep is +1 vs PAP +6, fixing +8.
- **5Y roll on C 14 Sep (R 15):** BBG PL 5Y 5.67 -> 5.93 (+26) vs 2Y/10Y +16/+13; BBG minus PS0731 fixing +13 (+1..+4 on 28 Aug-11 Sep; [post-R] +14 on 15 Sep),
  BBG minus Erste PS0731 -3 (normally -7..-9), BBG minus PAP PS1031 +3. PS1031 vs PS0731 from BondSpot mids (ps1031.log): +7/+7/+10/+7/+9/+9/+6/+6/+5/+7/+10bp on
  31 Aug-14 Sep. Before C: BBG 5Y +1..+4 above the PS0731 fixing every C (incl. 11 Sep +3), so no earlier roll. 2Y/10Y bases on 14 Sep +8/+2 (intraday sell-off
  after the fixing; PAP 09:50 -> 16:50 +12/+12/+11). The 5Y 1D col of the 15 Sep edition (5.67) is the PS0731-based 11 Sep close. Flagged.
- **PL generics otherwise:** 2Y = PS0728 (since 12 Jun), 10Y = DS0436; BBG minus fixing 2Y +1..+5, 10Y +1..+4 on the calmer days (9 Sep +10/+8, 14 Sep +8 2Y);
  OK0129 fixes 15-25bp above the 2Y generic, DS0432 7-10bp above the 5Y until 11 Sep. Per-R ranges are in each PL row note (computed only up to C).
- Identical consecutive rows (papcopy.log, 24 Aug-22 Sep): UK 31 Aug -> 1 Sep (holiday), HU 14 -> 15 -> 16 Sep (part 2 for 16 Sep), JP 21 -> 22 Sep (part 2).
- Cross-check (scripts/xcheck.py, editions 24 Aug-22 Sep): **0 conflicts**. Every C in scope has >= 2 close observations for every series except JP 11 Sep (only the
  14 Sep edition 1D col: the 11 Sep edition is unstamped/live and the 18 Sep edition is 404; row note R 14) and HU 14 Sep (only the 22 Sep edition 5D col,
  5.60/5.64/5.69 - not used; R 15 uses the 11 Sep close as printed). build.py asserts every c_close against the consensus.
- **BBG PL generic vs PAP last quote (2Y/5Y/10Y):** 31.08 4.47/5.46/6.06 vs 4.45/5.44/6.04 (14:00); 01.09 4.50/5.50/6.09 vs 4.48/5.48/6.07; 02.09 4.55/5.57/6.16 vs
  4.52/5.54/6.14; 03.09 4.53/5.52/6.11 vs 4.50/5.51/6.09 (16:35); 04.09 4.50/5.52/6.10 vs 4.48/5.50/6.08; 07.09 4.54/5.57/6.17 vs 4.51/5.56/6.15; 08.09 4.50/5.55/6.14
  vs 4.47/5.54/6.13; **09.09 4.59/5.59/6.24 vs 4.52/5.57/6.17**; 10.09 4.57/5.65/6.25 vs 4.53/5.63/6.23; 11.09 4.57/5.67/6.28 vs 4.55/5.65/6.27; 14.09 4.73/5.93/6.41 vs
  4.70/5.90 (PS1031)/6.40.
- **US C closes (d1; builder uses the Treasury curve):** 31 Aug 4.34/4.50/4.75; 1 Sep 4.40/4.56/4.80; 2 Sep 4.37/4.53/4.78; 3 Sep 4.34/4.51/4.77; 4 Sep 4.37/4.54/4.78;
  7 Sep = 4 Sep (Labor Day); 8 Sep 4.39/4.56/4.79; 9 Sep 4.43/4.62/4.84; 10 Sep 4.59/4.76/4.96; 11 Sep 4.63/4.78/4.97; 14 Sep 4.66/4.82/4.99.

## C. PAP Dzień na FX/FI (last piece on C)
Each quote time checked against the previous-session column of the next piece (build.py asserts EUR/PLN and the three bond yields, matched by row position because the
5Y label changes in the 14 Sep 10:00 piece). Early quotes (< 16:00) flagged when >= 5bp off BBG (none).

| C | published | quotes | EURPLN | USDPLN | 2Y PS0728 | 5Y | 10Y DS0436 | |
|---|---|---|---|---|---|---|---|---|
| 31.08 | 14:12 | 14:00 | 4.3279 | 3.7320 | 4.45 | 5.44 (PS0731) | 6.04 | early; 1 Sep 09:47 prev col "poniedziałek 14:00"; 2/2/2bp below BBG, not flagged |
| 01.09 | 17:54 | 17:48 | 4.3294 | 3.7351 | 4.48 | 5.48 | 6.07 | |
| 02.09 | 16:46 | 16:35 | 4.3298 | 3.7350 | 4.52 | 5.54 | 6.14 | |
| 03.09 | (4 Sep 09:25) | 16:35 | 4.3257 | 3.7227 | 4.50 | 5.51 | 6.09 | afternoon piece not on the listing; read from the 4 Sep morning piece "czwartek 16:35" (flag R 4); 3 Sep 09:25 piece: 09:16 quotes |
| 04.09 | 17:16 | 16:55 | 4.3160 | 3.7156 | 4.48 | 5.50 | 6.08 | |
| 07.09 | 17:16 | 16:55 | 4.3102 | 3.7055 | 4.51 | 5.56 | 6.15 | |
| 08.09 | 17:27 | 16:55 | 4.3129 | 3.7090 | 4.47 | 5.54 | 6.13 | |
| 09.09 | 17:17 | 16:55 | 4.3144 | 3.7042 | 4.52 | 5.57 | 6.17 | BBG 7/2/7bp higher (flag R 10) |
| 10.09 | 17:13 | 16:50 | 4.3255 | 3.7207 | 4.53 | 5.63 | 6.23 | next piece 11 Sep 10:06 |
| 11.09 | 17:13 | 16:55 | 4.3234 | 3.7225 | 4.55 | 5.65 (PS0731) | 6.27 | next piece 14 Sep 10:00 shows 5.65 under the new PS1031 label |
| 14.09 | 17:07 | 16:50 | 4.3468 | 3.7661 | 4.70 | 5.90 (PS1031) | 6.40 | 5Y benchmark switch (flag R 15); 15 Sep 09:15 prev col "pon. 16:50" |
URLs in curves.json under pap_close.url. pap_close.bonds (OK0128/PS0131/DS1035) null for every R (key set kept; PS1031 is not a key of the schema).

## Flags (by R)
- 1 Sep: Erste stale PL IRS (irs null); PAP table UK = 28 Aug close (UK holiday).
- 2 Sep: Erste note: PL IRS change column spans 28 Aug-1 Sep (values fresh, used).
- 3 Sep: none (late upload 09:05 recorded in irs_src.upload only).
- 4 Sep: PAP close from the next morning piece (16:35); Erste FX min above close/fixing.
- 7 Sep: none. 9 Sep: none. 14 Sep: none.
- 8 Sep: Erste US IRS = 4 Sep levels (Labor Day); PAP table US d1 = 4 Sep close.
- 10 Sep: PAP table: Bloomberg PL 9 Sep closes high (10Y ~5bp).
- 11 Sep: Erste stale rate tables: irs/fra/eur_irs/usd_irs DERIVED from the 14 Sep daily, cds5y/pl_bund_10y null.
- 15 Sep: 5Y benchmark switch PS0731 -> PS1031 (PAP + Bloomberg); PAP table HU = 11 Sep close. (Late upload 09:01 recorded only.)
- Flag strings start with "Erste", "PAP table" or "PAP close note".
- Not flagged (notes only): CDS double repeat 28.08-31.08-01.09; EUR/PLN 41 pips (4 Sep) and 54 pips (14 Sep); 31 Aug early PAP piece (2bp); unstamped 4/11 Sep
  editions; JP 11 Sep single observation; Erste bond-table oddities 07/09-08/09; R 14 change columns vs unprinted 10 Sep.

## Gaps
- IRS 7Y null for all R. irs 1-10Y null in R 1 Sep (stale, not reconstructible). cds5y and pl_bund_10y null in R 11 Sep.
- Derived (not directly read; from a daily published after R): R 11 Sep irs/fra/eur_irs/usd_irs (+-1bp).
- Not C-dated (labelled, flagged): UK c_close R 1 Sep (28 Aug), HU c_close R 15 Sep (11 Sep), US d1 R 8 Sep (4 Sep); usd_irs R 8 Sep (4 Sep levels).
- PAP close of 3 Sep only via the next morning piece (published 4 Sep 09:25, after the open of R). PAP close of 31 Aug only as 14:00 quotes.
- Nothing filled from memory; no post-window commentary used (the 16 Sep daily and later editions/pieces were read only for C-dated table values).

## Note for downstream (build_specs / write_facts)
- ERSTE special-case entries needed (wording suggestions):
  - R 2026-09-01: "PL IRS not available: the 1 Sep issue's PL IRS block (headed 31.08, UK bank holiday) repeated the 28 Aug levels (feed not updated); FRA/CDS/spread
    read directly". irs pillars all None (as R 2026-05-05): the spec/report must handle an empty IRS curve.
  - R 2026-09-11: "LSEG bid levels of 10 Sep derived from the Erste Codziennik of 14 Sep (11.09 levels minus change column, +-1bp): the 11 Sep issue reprinted the
    9 Sep rate tables; CDS and the 10Y spread not quoted". cds5y/pl_bund_10y are already null (write_facts drops the sentence). DERIVED_SPREAD not needed.
- R 2026-09-02: do not describe the printed 10-15bp PL IRS change as a 1 Sep move (two sessions).
- R 2026-09-08: US IRS (Erste) and US yields = 4 Sep levels (Labor Day); the builder takes US from the Treasury curve anyway.
- R 2026-09-10: if the report quotes the BBG PL 10Y change on 9 Sep (+10bp), qualify it; PAP/Erste/BondSpot show about +4bp.
- R 2026-09-15: pap_close.y5 is PS1031 (new 5Y benchmark); the Bloomberg 5Y row also refers to PS1031 from C, so 5Y day/5D changes mix PS0731 and PS1031.
  PS1031 (PL0000119426, 4.75%, 25 Oct 2031) is not in the BondSpot fixing list until 28 Sep: a candidate for the static bond universe (fix agent / coordinator).
- pap_close.y2 = PS0728, y10 = DS0436 for every R; y5 = PS0731 for R 1-14 Sep, PS1031 for R 15 Sep.

## Coordinator mid-run note (checked)
- 1 Sep issue PL IRS copy of 28 Aug (four tenors identical, zero change; text says +6-7bp): confirmed; irs null + flag (5 May precedent); FRA/US/EZ/bonds fresh.
- 8 Sep issue US rows carried from 4 Sep: confirmed (1-5Y identical, 8Y/10Y +1); kept with flag (26 May precedent), not nulled.
- 11 Sep issue whole IRS/FRA/bond/spread block identical to the 9 Sep issue: confirmed (CDS too; WIBOR/FX fresh). Rebuilt from the 14 Sep issue (level minus
  change, April precedent), marked DERIVED in flags/irs_src/irs_gap_note; cds/spread null.
- 3 and 15 Sep issues posted after 09:00: URL stamps 09:05:25 and 09:01:47 (PDF created 08:50:14 / 08:49:26 CEST); recorded in irs_src.upload.
- PS1031: PAP 5Y benchmark from the 14 Sep 10:00 piece; Bloomberg 5Y generic from 14 Sep; Erste no switch through 15.09; first BondSpot fixing 28 Sep (file).
