# Working notes: August 2026 curves, part 1 (R 3-7, 10-14 Aug; C 31 Jul, 3-7, 10-13 Aug)
Output: curves.json in this folder, keyed by R. It uses the same schema as 2026-07/research/curves_pap_1.json and was checked programmatically
(schema_check.log): scripts/schema_check.py (strict key order and leaf types) reports **0 errors** against the July curves_pap_1.json alone and against all
43 non-alt R of the July + June curves_pap_1/2.json. scripts/schema_check_c1.py (against July/June/May curves_pap_1/2) also reports **0 errors**: 124 of 125
template paths present, the only absent one is `pap_table.why` (alt-edition key, not needed here). The top-level key order of every R equals the July
template's, with `flags` right after `irs_gap_note` when present. scripts/sim_builder.py replays the PAP part of build_specs_jul.py (edition pick, live rows
dropped, d1 for after_C rows) and asserts that the values reaching the spec equal c_close for every row (sim_builder.log: OK for all 10 R).
Optional keys used: `flags`, row `note`, `pap_close.note`. **No alt edition key**: no edition falls between C and R (1-2, 8-9 Aug return 404). One R
(10 Aug) has **10 after_C rows** in its main table (the R edition was published at 10:08 with EU/CEE rows clock-stamped on R); with no alt edition the
builder uses d1 for them, which gives the C closes (asserted). Detail: in that table the TR row has mixed stamps and its `d1` holds the C close per tenor
(2Y from the 1D col, 5Y/10Y from the current col, which is stamped C); see B.
**Benchmarks: no switch in August up to C = 13 Aug (checked to 17 Aug): 2Y PS0728, 5Y PS0731, 10Y DS0436.**
- PAP FX/FI tables: PS0728 / PS0731 / DS0436 in every piece from 30 Jul to 17 Aug (asserted for every C piece). No "*nowy benchmark" / "zmiana benchmarku"
  marker; the only '*' footnote is "* Dane z godz. 14:50" (7 Aug, see C).
- Erste bond table: labels PS0728 (2L) / PS0731 (5L) / DS0436 (10L) in every daily from 31 Jul to 17 Aug (asserted). 2L = BBG 2Y -1..-4bp, 5L +8/+9bp,
  10L +1..+3bp every day (as in June/July).
- Bloomberg PL 2Y/5Y/10Y generics (benchcheck.log) move in line with the BondSpot fixings of PS0728/PS0731/DS0436 (BBG minus fixing 2Y +3..+7bp, 5Y
  +2..+4bp, 10Y 0..+3bp every C, no jumps); OK0129 fixes 14-19bp above the 2Y generic and DS0432 3-8bp above the 5Y generic, so no roll.
- BondSpot fixing list (coordinator's SP/aug/raw/bondspot_*.json): identical from 28 Jul to 24 Aug (31 lines incl. floaters/IZ; WZ1126 drops out on 25 Aug,
  part 2). No new fixed-rate 2Y/5Y/10Y line appears in August.
- `pap_close.bonds` (OK0128/PS0131/DS1035) is null for every R; the key set is kept.
Content-level novelties:
- **R 10 Aug: the PAP R edition was published at 10:08** (after the open of R), with PL/CZ/IE/IT/PT/ES/DE/FR/UK and TR 2Y clock-stamped 09:48-09:54 on R:
  after_C, d1 = 7 Aug close (confirmed by the 11 Aug edition 1D col and the 17 Aug edition 5D col). Flagged.
- **R 10 Aug: PAP close bond yields are 14:50 quotes** ("* Dane z godz. 14:50") in a piece whose FX quotes are 16:50; 5/5/7bp below BBG. Flagged.
- **R 11 Aug: the Erste daily was uploaded at 10:40 (created 10:33 CEST), after the open of R.** Values used (R-dated issue, tables headed C); flagged on the
  coordinator's request (earlier late issues were noted but not flagged).
- **R 6 Aug: Erste PL IRS/FRA (headed 05.08) tested for staleness** after the daily's commentary claimed a 3-6bp fall: not stale, kept, flagged with the
  evidence (see A).
- Japanese holiday 11 Aug (Mountain Day): 11 Aug edition JP/US date-stamped 10.08 (not live, current col used; note only); R 12 Aug JP d1 = 10 Aug close
  carried (flagged, as Marine Day in July).
- PAP TR: 13 Aug edition TR 10Y stamped 11.08 (flagged); 11 Aug edition TR 5Y/10Y unchanged vs 7 Aug although stamped 10.08 (flagged, possibly carried).
- Two unstamped PAP editions: 7 Aug (07:31) and 14 Aug (06:09); both follow the usual pattern (EU/CEE/TR current = C close, JP/US live -> d1). Row notes.
- Erste spreads: no Bund-leg distortion; PL-Bund 1-4bp above the BBG gap every C. No stale Erste block in the set.
Raw parses: erste_raw_all.json (dailies 31 Jul to 17 Aug), paptab_raw.json (PAP tables 27 Jul to 21 Aug), fx_raw.json (FX/FI pieces 30 Jul to 17 Aug),
xcheck_obs.json. Logs: stale.log, xcheck.log, papcopy.log, spreadcheck.log, benchcheck.log, build.log, schema_check.log, sim_builder.log.
Downloads (all fetched 7 Dec 2026):
- dl/ids_all.tsv: ids extracted by scripts/ids.py from SP/dl/erste_archiwum.html, groups 07-2026 and 08-2026 (identical to SP/agent_jul_curves2/dl/ids_all.tsv).
- dl/erste: PDFs + pdftotext -layout (31 Jul base to 17 Aug audit). The 31 Jul and 3 Aug PDFs are byte-identical to the July curves2 downloads, and their
  parses are identical to SP/agent_jul_curves2/erste_raw_all.json.
- dl/si/tab: tYYYYMMDD = HTTP 200, xYYYYMMDD = 404 page (fetch.log). dl/si/fx: pieces (full-slug file names; the 7 Aug "-popr" slug would collide with a
  40-char cut) + fx_slugs.txt + fetch.log. dl/si/list: p205-230 + fetch.log + all_links.txt (+ probe205/225).
- dl/nbp: NBP table A EUR and USD 29 Jul-17 Aug. dl/fx_alt/ecb_pln.csv: ECB EUR/PLN reference rates (cross-check only). dl/bondspot: copies of the
  coordinator's bondspot files (30 Jul from SP/jul/raw, 31 Jul-28 Aug from SP/aug/raw).
Scripts:
- Copied from SP/agent_jul_curves1/scripts: erste.py (header regex tightened: the 7 Aug daily has a commentary line starting "Rynek stopy procentowej był"),
  stale.py, paptab.py, fxparse.py, papcopy.py, spreadcheck.py (live filter now 'curL'), tabdump.py, show.py, schema_check.py, schema_check_c1.py,
  sim_builder.py, fetch_list.sh, fetch_fx.sh (full slug in file names). build_jul_c1.py = the July build kept for reference; build_c2.py, finalize_c2.py,
  xcheck_c2.py from SP/agent_jul_curves2 (reference only).
- xcheck.py: rewritten. Labels: 'cur' (close), 'curD' (date-stamped JP/US = close), 'curL' (any clock-stamped row and unstamped JP/US = live, excluded from the
  consensus). Needed for the 10 Aug edition, whose EU rows are R-morning quotes.
- New: ids.py, fetch_tab.sh, benchcheck.py (BBG generics vs BondSpot fixings vs Erste bond table vs PAP), build.py (August; asserts headers, footnote, Erste
  fixing = NBP, benchmark labels, every c_close vs the consensus, the next-piece quote match, and the numbers quoted in flags).
Run (from this folder):
- `python3 -I scripts/ids.py ../dl/erste_archiwum.html 07-2026,08-2026 > dl/ids_all.tsv` (sorted), fetch with curl -L (see below)
- `python3 -I scripts/erste.py dl/erste erste_raw_all.json; python3 -I scripts/stale.py erste_raw_all.json`
- `scripts/fetch_tab.sh 2026-07-27 2026-08-21 dl/si/tab; python3 -I scripts/paptab.py dl/si/tab paptab_raw.json; python3 -I scripts/xcheck.py paptab_raw.json xcheck_obs.json`
- `scripts/fetch_list.sh 205 230 dl/si/list; scripts/fetch_fx.sh dl/si/fx/fx_slugs.txt 20260730 20260817 dl/si/fx; python3 -I scripts/fxparse.py dl/si/fx fx_raw.json`
- `python3 -I scripts/spreadcheck.py .; python3 -I scripts/benchcheck.py . dl/bondspot; python3 -I scripts/build.py .`, then schema_check*.py and sim_builder.py.
Renders: render/p2_20260807-2.png, p2_20260811-2.png, p2_20260814-2.png (page 2). The 11 Aug page (tables headed 10.08) was checked by eye against the
parse: FX (4.2966/4.3044/4.2979/4.2997/4.3037), bonds (4.28/5.25/5.79, +13), IRS PL/US/EZ, WIBOR, FRA and CDS/spread (PL 51/261 (+8)) all match.

## Sources / access (all fetched 7 Dec 2026, HTTP 200 unless noted)
- **Erste archive:** SP/dl/erste_archiwum.html. Ids from data-item-group-id/data-item-id + "Data publikacji" (issue titles not used; they do not belong to
  the issue dates). One item per weekday in August (21 items).
  - Ids by publication date: 31-07 169642 (chain base, C 30 Jul), 03-08 169645, 04-08 169649, 05-08 169650, 06-08 169653, 07-08 169654, 10-08 169657,
    11-08 169662, 12-08 169664, 13-08 169665, 14-08 169669; 17-08 169671 audit only.
  - **A daily exists for every R.** Fetched with https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (curl -L); irs_src.url carries the
    archive's time<YYYYMMDDhhmmss> form. Every PDF: 4 pages, Erste Bank Polska branding, Producer "Microsoft Word dla Microsoft 365", the bid footnote
    "Informacje odnoszą się do stawek kupna na rynku międzybankowym na koniec dnia" and "Źródło: LSEG, Datastream" (asserted).
- **PDF CreationDate (UTC) / URL upload stamp (CEST):** base 31 Jul 06:23:07Z / 09:42:56; 3 Aug 06:23:50Z / 08:48:10; 4 Aug 06:43:34Z / 08:47:28;
  5 Aug 06:23:56Z / 08:27:53; 6 Aug 06:58:52Z / 09:11:09; 7 Aug 06:07:31Z / 08:21:58; 10 Aug 06:16:21Z / 08:41:42; **11 Aug 08:33:54Z / 10:40:12 (late)**;
  12 Aug 06:34:05Z / 08:58:00; 13 Aug 06:21:44Z / 08:46:18; 14 Aug 06:40:10Z / 08:46:17; (17 Aug 06:15:34Z / 08:39:49 audit).
  All created on the morning of their date. 6 Aug was uploaded 11 min after 09:00 (not flagged, as in June/July). **11 Aug: created 10:33 and uploaded
  10:40 CEST, after the open**; irs_src.upload carries the suffix "(late: after the 09:00 open of R; PDF created 10:33:54 CEST)"; flagged (see Flags).
- **Header formats:** dd/mm/yyyy with decimal points in the base daily (headed 30/07) and the 17 Aug audit daily (14/08); dd.mm.yyyy with decimal commas in
  every daily of the set (headed 31.07, 03.08-07.08, 10.08-13.08). Recorded as printed. Both the "Rynek stopy procentowej" header and the FX "Poprzednia
  sesja" header equal C in every R daily (asserted).
- **NBP API table A** (api.nbp.pl): EUR 147/A 4.3128 (31 Jul), 148/A 4.3013, 149/A 4.3118, 150/A 4.3050, 151/A 4.2982, 152/A 4.3010 (7 Aug), 153/A 4.3037,
  154/A 4.2996, 155/A 4.3033, 156/A 4.3058 (13 Aug). **Every Erste "fixing" equals the NBP fixing of C** (asserted).
- **ECB EUR/PLN reference** (data-api.ecb.europa.eu; C-dated, cross-check only): 31 Jul 4.3135, 3 Aug 4.3033, 4 Aug 4.3063, 5 Aug 4.3060, 6 Aug 4.2990,
  7 Aug 4.2983, 10 Aug 4.2993, 11 Aug 4.2965, 12 Aug 4.3043, 13 Aug 4.3048.
- **strefainwestorow listing** (https://strefainwestorow.pl/wiadomosci?page=N, 7 Dec 2026): probes p205 = 17 Aug, p225 = 3 Aug. Pages 205-230 fetched in
  ascending order (no reset, all 60 links). Dates by page: 30 Jul = p228-230; 31 Jul = 226-228; 3 Aug = 224-226; 4 Aug = 222-224; 5 Aug = 220-222;
  6 Aug = 218-220; 7 Aug = 216-218; 10 Aug = 214-216; 11 Aug = 212-214; 12 Aug = 210-212; 13 Aug = 208-210; 14 Aug = 206-208; 17 Aug = 205-206.
- **PAP table:** URL /wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw-tabela. Editions for every weekday from 27 Jul to 21 Aug; 1-2, 8-9, 15-16 Aug
  return 404 (no weekend editions).
- **FX/FI pieces:** two per C, three on 7 Aug (09:51 morning piece, re-issued as a corrected version "-popr" at 10:40 with the same 09:37 quote table, and
  the 17:04 afternoon piece). No fetch errors. Only the quote tables and the '*' footnote under them were used, plus (for the coordinator's 5 Aug IRS check
  only) one sentence of the 5 Aug 16:54 piece. Slugs in dl/si/fx/fx_slugs.txt (30 Jul to 17 Aug).
  - The 4 Aug 09:47 morning piece prints PS0728 4.257, PS0731 5.1219, DS0436 5.657 (odd precision; the 17:11 piece's previous-session column shows
    4.26/5.12/5.66). Not used.
  - The 5 Aug 16:54 piece labels its 16:40 column "wtorek" (typo for Wednesday; the 6 Aug 09:41 piece uses "środa 16:40").
- **BondSpot fixing yields** come from the coordinator's bondspot_YYYYMMDD.json (C-dated), used only to identify the bonds behind the generic, table and
  Erste rows. The coordinator's reference values (PS0728/PS0731/DS0436: 31 Jul 4.33/5.21/5.76, 5 Aug 4.20/5.03/5.63, 6 Aug 4.19/5.04/5.64, 10 Aug
  4.26/5.15/5.75) match these files.

## A. Erste tables (main values in curves.json)
- For all 10 R the R-dated daily exists, and both headers equal C. All values are direct reads; nothing is derived, reconstructed or nulled except IRS 7Y.
- IRS 7Y is not in the table (tenors 1,2,3,4,5,8,10), so it is null and `irs_gap_note` is set for every R.
- **Chain base and change columns** (stale.log). The chain runs 30/07 (31 Jul daily) -> 31.07 -> 03.08 -> 04.08 -> 05.08 -> 06.08 -> 07.08 -> 10.08 ->
  11.08 -> 12.08 -> 13.08 (-> 14/08 audit).
  - For every transition in the set, all IRS (PL/US/EZ), FRA, WIBOR, bond, PL-spread and CDS change columns match the day-on-day level differences within
    +-1bp (0 misses), and no IRS, FRA, FX, WIBOR, bond or spread block is an exact copy of the previous daily's.
  - The CDS block is identical 30/07 -> 31.07 (R 3 Aug) and 04.08 -> 05.08 (R 6 Aug): single repeats, normal for CDS (June/July precedent), not flagged.
  - The CDS change column is always 0 (PL 52 -> 51 on 04.08, 51 -> 50 on 11.08, 50 -> 51 on 12.08, 51 -> 50 on 13.08 all print 0): unreliable as before.
    cds5y: 52 (R 3-4 Aug), 51 (R 5-11, 13 Aug), 50 (R 12, 14 Aug).
  - **[Audit, part 2] 13.08 -> 14/08 (17 Aug daily, R 17 Aug): the whole spread column (PL 268 (-5), FR 82 (0), HU 229 (-3), ES 44, IT 78 (-1), PT 35 (-1),
    IE 14 (-2)) and the CDS column are exact copies of the 13.08 table, while PL IRS +1..+3, the 10L +4 (5.82 -> 5.86) and the BBG gap 267 -> 264.** Same
    pattern as the July 17/07 and 24/07 stale spreads (Friday table, dd/mm point format): pl_bund_10y for R 17 Aug should be null (for curves2).
- **R 6 Aug (C 5 Aug): PL IRS/FRA checked for staleness (coordinator note), not stale, kept, flagged.**
  - The 6 Aug daily's commentary says "rynkowe stopy IRS i FRA ... obniżyły się o ok. 3-6pb", while the tables headed 05.08 print PL IRS
    3.92/4.03/4.11/4.18/4.24/4.47/4.61 with changes +1/0/0/0/0/0/0 and FRA 3.80/3.78/3.88/3.96/3.81/3.92 with changes +1/+3/0/0/+2/0.
  - Not a copy: 3 of 7 IRS levels (1Y +2, 2Y -1, 5Y -1) and 4 of 6 FRA levels (+1/+3/+1/+2) differ from 04.08; change columns match the level differences.
  - [Post-R audit] The 06.08 table measures its changes (IRS 0/+2/+2/+3/+3/+4/+4) from the printed 05.08 levels; in July the copied spread columns left a
    mismatch in the next day's change column, which is absent here.
  - Market on C: BBG PL 2Y/5Y/10Y -1/-1/+2bp; BondSpot PS0728/PS0731/DS0436 0/-2/+2; PAP 16:40 vs 4 Aug 17:00 -2/-2/+1 (the 09:25 morning quotes were
    4-5bp lower, so an intraday dip is possible; the 16:54 PAP piece says the fall in yields "wyhamował"); Erste EZ IRS 0/+1, US IRS 0 to -2. PL IRS-bond
    spreads 2Y -21bp / 10Y -104bp vs -21/-102 on 04.08 and -17/-101 on 06.08: no 3-6bp gap opened.
  - The commentary's "3-6pb" matches the 04.08 table's changes (IRS -2..-4, FRA -3..-6), i.e. the 4 Aug move. Values kept; the flag tells downstream not to
    describe a 3-6bp fall in PLN swaps on 5 Aug.
- **R 11 Aug (C 10 Aug): late upload** (above). Chain checks clean (all blocks fresh: PL IRS +7..+10, FRA +1..+10, bonds +13, spread +8, FX fresh,
  fixing = NBP 153/A). Flagged per the coordinator's instruction.
- **Erste PL-Bund spread vs BBG PL10Y-DE10Y gap** (spreadcheck.log; Erste/BBG (difference); Bund leg implied by Erste = 10L minus spread vs BBG DE 10Y):
  [30/07 262/260 (+2) base]; 31.07 258/255 (+3); 03.08 254/252 (+2); 04.08 254/252 (+2); 05.08 257/254 (+3); 06.08 256/252 (+4); 07.08 253/252 (+1);
  10.08 261/259 (+2); 11.08 269/267 (+2); 12.08 273/270 (+3); 13.08 268/267 (+1); [14/08 268 copy/264 (+4), audit].
  The implied Bund leg is within 2bp of the BBG DE 10Y every day; FR/IT/PT/ES/IE spreads within -1..+3bp of their BBG equivalents. No Bund-reference
  distortion as in June/early July; none flagged (build.py asserts 0..+4bp). HU spread: 31.07 prints 236 (0) vs BBG HU-DE 226 (+10); 06.08 +7, 10.08 +7
  (HU leg noise; not an output field).
- **EUR/PLN close, Erste vs the last PAP quote of C:** 31.07 4.3064/4.3098 (16:30); 03.08 4.3103/4.3079 (16:30); **04.08 4.2951/4.2988 (17:00, 37 pips;
  Erste close at its session low 4.2950, and the 05.08 open is 4.2923, so a late-session slide is consistent; ECB 14:15 4.3063; not flagged)**; 05.08
  4.3006/4.2989 (16:40); 06.08 4.2998/4.2988 (16:50); 07.08 4.2986/4.2975 (16:50); 10.08 4.2997/4.3003 (16:50); 11.08 4.2991/4.3004 (17:00); 12.08
  4.3046/4.3049 (16:55); 13.08 4.3082/4.3061 (16:50). Every PAP quote lies inside Erste's session min-max; eurpln_close is Erste's.
- Erste bond table (not used): 10.08 prints +13/+13/+13 (BBG +10/+12/+12, fixings +12/+13/+11): the 10 Aug sell-off, not a chain break.
- WIBOR O/N 3.88 (+23) on 07.08, back to 3.78 (-10) on 10.08: money-market context only.

## B. PAP/Bloomberg tables
- Columns: current, 1D, 5D, 1M, 3M, 12M (arrays in that order; HU uses 3Y).
- R editions: 3 Aug (06:36), 4 Aug (06:37), 5 Aug (06:41), 6 Aug (06:41), **7 Aug (07:31, unstamped)**, **10 Aug (10:08, clock-stamped on R)**,
  11 Aug (06:41), 12 Aug (06:41), 13 Aug (06:40), **14 Aug (06:09, unstamped)**.
- Stamped editions (3-6, 11-13 Aug): every EU/CEE/TR row stamped C except TR 10Y in the 13 Aug edition (11.08). JP/US clock-stamped 06:33-06:38 on R (live, d1)
  except in the 11 Aug edition (date-stamped 10.08, below). No date stamp after C; intraday_on_C false everywhere.
- **10 Aug edition (published 10:08; C = 7 Aug):** listed on strefainwestorow after the 09:12 FX/FI morning piece and the WIG20 opening item; no earlier 10 Aug
  edition exists. PL 09:54, CZ 09:53, IE/DE (09:53/09:54 by tenor), IT/PT/ES/FR/UK 09:54, TR 2Y 09:48: live 10 Aug quotes -> `after_C` true, `live` false,
  d1 = 1D col = 7 Aug close, c_close = d1 (consensus: 11 Aug edition 1D col, 17 Aug edition 5D col; 0 conflicts). HU stamped 07.08 (current col). TR stamps
  ['09:48:00', '07.08.2026', '07.08.2026']: after_C true; d1 = {y2 37.74 (1D col), y5 35.75 and y10 32.20 (current cols, stamped C)} so that the builder's
  `[d1, None] + arr[2:]` gives the C close for every tenor (sim_builder asserts it); the 5Y/10Y 1D cols (35.65/32.34) are 6 Aug closes and must not be used.
  JP 09:53 (= 16:53 JST, a 10 Aug close) and US 09:54: live, d1 = 7 Aug close. Flagged (R 10).
  - Caveat (builder): for these 10 rows the 5D col (3 Aug) etc. are relative to the 10 Aug row date, not to C (same as the Jan/Apr/May/Jun after_C cases);
    the builder sets 1D to None for after_C rows.
- **7 Aug edition (07:31, unstamped):** EU/CEE/TR current = 6 Aug close (14 Aug edition 5D col; for HU and TR 5Y/10Y also the 10 Aug edition 1D col, those tenors being stamped 07.08).
  JP live (14:31 JST; current differs from 1D). US: current col = 1D col = 4.25/4.40/4.68 (6 Aug close) in all three tenors, while the 5D col is the 31 Jul
  close: a live 7 Aug quote with no move yet at 01:31 New York time; d1 = 6 Aug close. Row notes.
- **14 Aug edition (06:09, unstamped):** EU/CEE/TR current = 13 Aug close (17 Aug edition 1D col, 21 Aug edition 5D col). JP live (13:09 JST; 10Y current
  differs from 1D), US live; 1D = 13 Aug close, 5D = 7 Aug close. Row notes.
- **11 Aug edition (R = Mountain Day in Japan):** JP and US date-stamped **10.08.2026** (not live, d1 null, c_close = current col): JP = 1.62/2.09/2.83 =
  the 10 Aug close (identical to the 10 Aug edition's 16:53 JST row; 17 Aug edition 5D col); US = 4.24/4.41/4.71 = the 10 Aug close (17 Aug edition 5D col);
  their 5D col is 3 Aug. Feb R 2026-02-11 precedent (JP holiday on R, JP and US both date-stamped C). Row notes only (c_close is C-dated).
  - TR 5Y/10Y (stamped 10.08) = 1D col = 35.75/32.20 (7 Aug close) while TR 2Y moved 37.74 -> 37.99; consistent across editions (12 Aug 1D, 18 Aug 5D).
    Both unchanged to the bp is rare for TR: possibly no fresh Bloomberg print. Kept, flagged (R 11).
- **12 Aug edition (C 11 Aug = Mountain Day):** JP live (06:38), d1 = 1.62/2.09/2.83 = the 10 Aug close carried (11 Aug edition current col, 18 Aug edition
  5D col): not C-dated. Flagged (R 12), as Marine Day in July. US d1 = 11 Aug close.
- **13 Aug edition: TR 10Y stamped 11.08.2026** (2Y/5Y 12.08). The tenor is identical to the 12 Aug edition's TR 10Y (32.35 = 11 Aug close; 1D 32.20);
  c_close 10Y = 32.35 (11 Aug close; the 14 Aug edition 1D and 20 Aug edition 5D give 32.35 for 12 Aug). Flagged (R 13).
- 3 Aug edition: TR 10Y 1D col (32.30) = Bloomberg's 30 Jul value = the 29 Jul close carried (the 31 Jul edition stamped TR 10Y 29.07; July R 31 flag), so
  its 1D change spans 29-31 Jul. Row note only.
- **PL row notes:** Bloomberg PL 2Y generic = PS0728 since 12 Jun; the 1M col is post-roll for every R here, the 3M and 12M cols predate the roll. No roll
  of the 2Y/5Y/10Y generics up to C.
- Identical consecutive rows/tenors (papcopy.log, 27 Jul to 21 Aug editions): TR 10Y 30 -> 31 Jul (July set), JP 10 -> 11 Aug (Mountain Day, above), TR 10Y
  12 -> 13 Aug (above); outside the set HU 20 -> 21 Aug (21 Aug edition HU stamped 19.08: Hungarian holiday 20 Aug, part 2). No stale edition.
- Cross-check (scripts/xcheck.py, editions 27 Jul to 21 Aug): **0 conflicts** across all 39 series. Every series has at least 2 close observations for every C,
  except JP and US for C = 4 Aug (only the 5 Aug edition d1, because the 11 Aug edition's JP/US rows are dated 10.08 and their 5D col covers 3 Aug): row notes
  in R 5 Aug; not used by the builder. build.py asserts every row's c_close against the consensus.
- **BBG PL generic vs PAP last quote (2Y/5Y/10Y):** 31.07 4.38/5.23/5.76 vs 4.35/5.21/5.75 (16:30); 03.08 4.30/5.14/5.67 vs 4.27/5.12/5.66 (16:30);
  04.08 4.25/5.07/5.63 vs 4.23/5.06/5.62; 05.08 4.24/5.06/5.65 vs 4.21/5.04/5.63; 06.08 4.22/5.07/5.66 vs 4.20/5.05/5.65; **07.08 4.20/5.05/5.65 vs
  4.15/5.00/5.58 (14:50 bond quotes, flagged)**; 10.08 4.30/5.17/5.77 vs 4.28/5.16/5.75; 11.08 4.36/5.24/5.83 vs 4.34/5.22/5.81; 12.08 4.40/5.29/5.86 vs
  4.36/5.27/5.84; 13.08 4.35/5.23/5.80 vs 4.32/5.21/5.79.
- **US C closes (d1 / consensus; builder uses the Treasury curve):** 31 Jul 4.29/4.45/4.73; 3 Aug 4.24/4.39/4.68; 4 Aug 4.19/4.33/4.61 (single obs);
  5 Aug 4.18/4.33/4.61; 6 Aug 4.25/4.40/4.68; 7 Aug 4.20/4.35/4.65; 10 Aug 4.24/4.41/4.71 (date-stamped current col); 11 Aug 4.21/4.39/4.69;
  12 Aug 4.20/4.38/4.69; 13 Aug 4.14/4.32/4.64. No US holiday in the set.

## C. PAP Dzień na FX/FI (last piece on C)
Each quote time was checked against the previous-session column of the next FX/FI piece (build.py asserts EUR/PLN and all three bond yields identical).
Benchmarks asserted as PS0728/PS0731/DS0436. Early quotes (before 16:00) are flagged when any of 2Y/5Y/10Y is >= 5bp off the Bloomberg PL C close.

| C | published | quotes | EURPLN | USDPLN | PS0728 | PS0731 | DS0436 | |
|---|---|---|---|---|---|---|---|---|
| 31.07 | 16:44 | 16:30 | 4.3098 | 3.7545 | 4.35 | 5.21 | 5.75 | 3 Aug 09:37 prev col "piątek 16:30" |
| 03.08 | 16:44 | 16:30 | 4.3079 | 3.7404 | 4.27 | 5.12 | 5.66 | |
| 04.08 | 17:11 | 17:00 | 4.2988 | 3.7304 | 4.23 | 5.06 | 5.62 | |
| 05.08 | 16:54 | 16:40 | 4.2989 | 3.7224 | 4.21 | 5.04 | 5.63 | piece labels the column "wtorek" (typo); 6 Aug 09:41 "środa 16:40" |
| 06.08 | 17:16 | 16:50 | 4.2988 | 3.7275 | 4.20 | 5.05 | 5.65 | |
| 07.08 | 17:04 | 16:50 (bonds 14:50*) | 4.2975 | 3.7199 | 4.15* | 5.00* | 5.58* | "* Dane z godz. 14:50"; 5/5/7bp below BBG, **flagged**; 3 pieces on C |
| 10.08 | 17:02 | 16:50 | 4.3003 | 3.7221 | 4.28 | 5.16 | 5.75 | |
| 11.08 | 17:15 | 17:00 | 4.3004 | 3.7255 | 4.34 | 5.22 | 5.81 | |
| 12.08 | 17:14 | 16:55 | 4.3049 | 3.7297 | 4.36 | 5.27 | 5.84 | |
| 13.08 | 17:05 | 16:50 | 4.3061 | 3.7311 | 4.32 | 5.21 | 5.79 | 14 Aug 09:42 prev col "czwartek 16:50" |
pap_close.quote_time for 7 Aug is "16:50" (the column time, matched by the next piece); the 14:50 bond time is in pap_close.note and the flag.
URLs are in curves.json under pap_close.url.

## Flags (by R)
- 3, 4, 5 Aug: none.
- 6 Aug: Erste PL IRS/FRA staleness check (commentary says -3-6bp, tables ~0; not stale, kept).
- 7 Aug: none.
- 10 Aug: PAP table R edition published 10:08 with R-morning clock stamps (after_C, d1); PAP close note: 14:50 bond quotes, 5/5/7bp below BBG.
- 11 Aug: Erste daily uploaded 10:40 (after the open); PAP table TR 5Y/10Y unchanged vs 7 Aug (possibly carried).
- 12 Aug: PAP table JP d1 = 10 Aug close (Mountain Day on C).
- 13 Aug: PAP table TR 10Y stamped 11.08.
- 14 Aug: none.
- Flag strings start with "Erste", "PAP table" or "PAP close note".
- Not flagged (notes only): unstamped 7/14 Aug editions; 11 Aug JP/US date-stamped rows; 7 Aug US current = 1D; CDS single repeats (31.07, 05.08); 6 Aug upload
  09:11; the 04.08 EUR/PLN close 37 pips below PAP 17:00; JP/US 4 Aug single observation; Erste spread +4 on 06.08.

## Gaps
- IRS 7Y: null for all R (Erste does not publish it). Nothing else is null. Nothing is derived, reconstructed or filled from memory.
- Not C-dated (labelled and flagged): JP d1 in R 12 Aug (10 Aug close); TR 10Y c_close in R 13 Aug (11 Aug close); possibly TR 5Y/10Y c_close in R 11 Aug.
- PAP close for 7 Aug: bond yields only as 14:50 quotes.
- Publication after the pre-open cut-off of R (C-dated values used): Erste daily of 11 Aug (10:40), PAP table of 10 Aug (10:08).
- JP/US 4 Aug closes observed once (5 Aug edition d1); not used by the builder.

## Note for downstream (build_specs)
- No ERSTE special-case entries are needed: every irs_src is the R-dated daily with tables headed C. DERIVED_SPREAD stays empty.
- **R 10 Aug: 10 after_C rows and no alt edition** -> the builder keeps the main table and uses d1 (C closes), as asserted by sim_builder. The spec's pap
  date string will read "published 2026-08-10 10:08"; it may be worth an explicit `pap_extra` remark there (e.g. "rows clock-stamped 10 Aug 09:48-09:54;
  7 Aug closes from the 1D column"). row_stamps will label those rows "09:54:00" etc. (stamp[0] for lists; TR "09:48:00"); cosmetic.
- R 11 Aug: JP/US rows are not live but are not in the PLN set either, so they are skipped; US comes from the Treasury curve.
- If the report quotes PLN swap moves for C = 5 Aug (R 6 Aug): use the table (about 0bp), not the Erste commentary's 3-6bp.
- R 11 Aug: the Erste daily was published at 10:40 on R; the levels are C closes, but strictly the report's pre-open reader could not have seen them.
- pap_close for R 10 Aug: its bond yields are 14:50 quotes; do not call them the 7 Aug close (BBG close 4.20/5.05/5.65).
- pap_close.y2 is PS0728 for every R; 5Y PS0731, 10Y DS0436. No new line to add to the static bond universe from these sources.

## Coordinator mid-run note (checked)
- "Issue of 6 Aug (C 5 Aug): PLN IRS and FRA near-zero changes while its text says -3-6bp, possibly stale": checked. Not an exact copy (3/7 IRS and 4/6 FRA
  levels differ, change columns consistent, next-day change column consistent with the printed levels) and consistent with a flat bond market on 5 Aug;
  the "3-6pb" matches the 4 Aug changes. Kept (not nulled) and flagged in R 6 Aug with the evidence.
- "Issue of 11 Aug posted 10:40, after the open: record the upload time and flag": confirmed (CreationDate 08:33:54Z = 10:33:54 CEST, URL stamp 10:40:12).
  Recorded in irs_src.upload with a "(late: ...)" suffix and flagged in R 11 Aug; values kept (C-dated closes, clean chain).
- BondSpot reference fixings (31 Jul, 5, 6, 10 Aug): identical to the coordinator's bondspot files used here.
