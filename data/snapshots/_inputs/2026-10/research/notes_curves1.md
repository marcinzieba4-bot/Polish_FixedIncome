# Working notes: October 2026 curves, part 1 (R 1, 2, 5-9, 12-15 Oct; C 30 Sep, 1, 2, 5-9, 12-14 Oct)
Output: curves.json in this folder, keyed by R (11 R). Same schema as 2026-09/research/curves_pap_1.json (top-level key order C, irs, fra, cds5y, pl_bund_10y,
eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src, irs_gap_note, [flags], pap_table, pap_close; key order of every nested dict, row codes PL..US, row keys
with the optional `note` last, pap_close.bonds keys). Schema checks (schema_check.log; scripts/schema_check.py, strict key order and leaf types per path):
(A) vs the September curves_pap_1.json alone: 4 errors + 8 notices, all precedented elsewhere: list-type `stamp` (TR in R 12 Oct, mixed 08.10/09.10/08.10; JP in
R 14 Oct, mixed clock stamps 06:36/06:36/06:35; precedents Sep part 2 TR R 24 / CZ R 29, May-Jul JP/US clock lists), JP `d1` null in R 12 Oct (date-stamped JP row,
precedent Sep R 22), and the null eurpln_close/eurpln_session/fx_header_date of R 14 Oct (precedent Sep R 25); (B) vs September part 1+2: 2 errors (the JP
clock-stamp list only); **(C) vs all May-Sep curves_pap_1/2 (107 R): 0 errors, 0 notices.**
scripts/sim_builder.py replays build_specs_sep.py itself (source loaded and executed with October paths/DAYS, fixings stubbed, specs written to sim/specs/): for all
11 R the 11 PLN rows reach the spec with values = c_close (0 mismatches), irs/fra/cds5y/pl_bund_10y/pap_close pass through unchanged, USA comes from the Treasury
curve (sim_builder.log). The coordinator's draft SP/oct/tools/build_specs_oct.py has the same consumption code (checked by reading; not run).
Optional keys used: `flags`, row `note`. No alt edition, no after_C row, no `pap_extra`.

**Content-level summary**
- **R 14 Oct (C 13 Oct): the R-dated Erste daily is a reprint -> irs/fra/eur_irs/usd_irs DERIVED from the 15 Oct daily (level - change, +-1bp); cds5y,
  pl_bund_10y, eurpln_close, eurpln_session NULL** (Sep R 25 / Apr R 14, R 23 precedent). The 14 Oct daily (id 169821, created 07:51 CEST, uploaded 08:45) has new
  pages 1 and 3 but pages 2 and 4 text-identical to the 13 Oct daily (tables headed 12.10.2026, every value and change column identical, FX block included).
- **R 13 Oct (C 12 Oct, US Columbus Day): Erste US IRS = 9 Oct levels** (2/3/5/8/10Y identical, 1Y/4Y -1bp; change col -1/0/0/-1/0/0/0): kept, flagged (Labor Day
  R 8 Sep precedent). PAP table: US d1 and JP d1 (Japan: Sports Day) = 9 Oct closes carried, flagged.
- **Late Erste uploads: 9 Oct 10:57:35 (PDF created 10:55:11 CEST) and 12 Oct 11:02:34 (created 11:01:02 CEST)**, ~2 h after the open of R: used (April
  precedent), recorded in irs_src.upload and flagged (coordinator: flag late uploads). 2 Oct 09:13:12 (created 08:57:31 CEST, 13 min): recorded only (Sep 3/15/17 Sep
  practice). All other dailies uploaded 08:42-08:57.
- **R 12 Oct: PAP TR 2Y/10Y stamped 08.10** (8 Oct prints carried; Bloomberg TR generics not updated on 9 Oct): flagged. JP date-stamped 09.10 (R = JP holiday;
  not live), US stamped 06:00 (Columbus Day midnight NY): row notes.
- **Benchmarks: no change in part 1.** PAP FX/FI: PS0728 / PS1031 / DS0436 in every piece 29 Sep - 19 Oct; Bloomberg PL generics 2Y PS0728, 5Y PS1031, 10Y DS0436
  (BBG minus BondSpot fixing +3..+6 / +2..+6 / +1..+5bp on 30 Sep-14 Oct, no roll); Erste bond table still labels its 5L row PS0731 (as since 14 Sep); BondSpot fixing
  list unchanged 30 Sep-15 Oct (no new line). PS1026 (matures 25 Oct) appears only in the BondSpot quotes list (no fixing) and in no PAP/Erste table; no label change.
- Three PAP editions are unstamped: 1 Oct (06:07) and 2 Oct (07:47) in the raw Bloomberg-ticker layout (no header row; `columns` as in the June 5 Jun edition),
  9 Oct (07:36) with a header row but no stamp column. EU/CEE/TR current col = C close (verified against later editions), JP/US live (d1). Row notes, not flagged.
- 2 Oct Erste daily: page 2 in English (as 16 Sep): parsed, side_note quotes the English footnote.
Raw parses: erste_raw_all.json (dailies 30 Sep - 16 Oct), paptab_raw.json (PAP editions 24 Sep - 23 Oct), fx_raw.json (FX/FI pieces 29 Sep - 19 Oct), xcheck_obs.json,
derived_1013.json. Logs: erste_parse.log, stale.log, paptab_parse.log, xcheck.log, papcopy.log, fxparse.log, spreadcheck.log, derive.log, build.log, schema_check.log,
sim_builder.log. Renders: render/p2_20261013-2.png, p2_20261014-2.png (page 2; checked by eye: the 14 Oct page is headed 12.10.2026 with the 13 Oct page's values).

Downloads (all fetched 7 Dec 2026): dl/erste_archiwum.html (the shared SP/dl copy is a CloudFront 504 page; refetched here with a browser UA: 200, 5.2 MB, groups
09-2026 22, 10-2026 22 items), dl/ids_all.tsv (09/10-2026 ids), dl/ids.tsv (30 Sep - 16 Oct), dl/erste (PDFs + pdftotext -layout, meta.tsv = CreationDate UTC,
fetch.log), dl/probe (unlisted ids 169812-169820, 169822-169823), dl/si/tab (tYYYYMMDD = 200, xYYYYMMDD = 404 page; fetch.log), dl/si/list (p105-140, all_links.txt,
probe/), dl/si/fx (pieces, fx_slugs.txt, fetch.log), dl/nbp (NBP table A EUR/USD 28 Sep - 16 Oct). BondSpot and core (UST/Bund) data: the coordinator's SP/raw files
(read only). sim/ = builder replay output (sim/raw -> SP/raw symlink).
Scripts (scripts/, all rebuilt from the notes' descriptions): ids.py (archive items; titles not printed), fetch_erste.sh, erste.py (page-2 parser, Polish and English
labels, both number formats, `#N/A`/`-` cells, p2/p4 md5), stale.py (chain: level difference vs change column per block, exact-copy test), fetch_tab.sh, paptab.py
(stamped, unstamped-with-header and ticker layouts), xcheck.py (as-of consensus: stamped date row S: cur=S, 1D=prev weekday, 5D=S-7; live/unstamped JP/US: 1D, 5D;
unstamped EU: cur = prev weekday of R), papcopy.py, fetch_list.sh, fxparse.py, spreadcheck.py, derive.py (R 14 derivation + validation), build.py (all asserts, flags,
notes), schema_check.py, sim_builder.py.
Run (from this folder): `python3 -I scripts/ids.py dl/erste_archiwum.html 09-2026,10-2026 | sort > dl/ids_all.tsv; scripts/fetch_erste.sh dl/ids.tsv dl/erste`
(+ pdftotext -layout, meta.tsv); `python3 -I scripts/erste.py dl/erste erste_raw_all.json; python3 -I scripts/stale.py erste_raw_all.json`; `scripts/fetch_tab.sh
2026-09-24 2026-10-23 dl/si/tab; python3 -I scripts/paptab.py dl/si/tab paptab_raw.json; python3 -I scripts/xcheck.py paptab_raw.json xcheck_obs.json; python3 -I
scripts/papcopy.py paptab_raw.json`; `scripts/fetch_list.sh 105 140 dl/si/list` (+ fx slugs, curl); `python3 -I scripts/fxparse.py dl/si/fx fx_raw.json; python3 -I
scripts/spreadcheck.py . SP/raw; python3 -I scripts/derive.py . SP/raw; python3 -I scripts/build.py . SP/raw`, then schema_check.py and sim_builder.py.

## Sources / access (all fetched 7 Dec 2026, HTTP 200 unless noted)
- **Erste archive** (https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum; data-item-group-id / data-item-id / "Data publikacji" / time<YYYYMMDDhhmmss>
  in the href). Ids by publication date: 30-09 169761 (chain base, C 29 Sep), 01-10 169783, 02-10 169787, 05-10 169789, 06-10 169794, 07-10 169796, 08-10 169800,
  09-10 169802, 12-10 169808, 13-10 169811, 14-10 169821, 15-10 169824 (R 15 and derivation source for R 14), 16-10 169826 (audit only). **A daily exists for every R.**
  URL https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (curl -L); irs_src.url carries the archive's time-stamped form. Every PDF: 4 pages,
  Erste Bank Polska, Producer "Microsoft Word dla Microsoft 365", bid footnote and "Źródło: LSEG, Datastream" (asserted; 2 Oct in English). Only page-2 tables were
  read; archive titles (which list later issues) were not used. Unlisted ids 169812-169820 / 169822-169823: weekly comment (12 Oct 13:06), brokerage forms, a
  Makroskop deck (13 Oct), two "Erste Group Research" notes (14 Oct 13:21 and 16:30 CEST) - none carries LSEG tables, so there is no second 14 Oct daily.
- **PDF CreationDate (UTC) / URL upload stamp (CEST):** base 30 Sep 06:59:24Z / 09:24:52; 1 Oct 06:41:29Z / 08:54:06; **2 Oct 06:57:31Z / 09:13:12 (late, 13 min)**;
  5 Oct 06:47:01Z / 08:47:45; 6 Oct 06:55:56Z / 08:57:49; 7 Oct 06:48:10Z / 08:49:21; 8 Oct 06:32:04Z / 08:42:39; **9 Oct 08:55:11Z / 10:57:35 (late, ~2 h)**;
  **12 Oct 09:01:02Z / 11:02:34 (late, ~2 h)**; 13 Oct 06:12:55Z / 08:43:34; **14 Oct 05:51:53Z / 08:45:02 (reprint)**; 15 Oct 06:00:36Z / 08:09:31; (16 Oct 06:00:14Z /
  08:08:04 audit). All created on the morning of their date.
- **Header formats:** dd.mm.yyyy with decimal commas in the 30 Sep, 2 Oct (English), 5 Oct, 12-16 Oct dailies (headed 29.09, 01.10, 02.10, 09.10, 12.10 [x2], 14.10,
  15.10); dd/mm/yyyy with decimal points in the 1 and 6-9 Oct dailies (headed 30/09, 05/10-08/10). Rate-table and FX headers equal C in every R daily except the 14 Oct
  reprint (both 12.10.2026). The 2 Oct EUR/PLN fixing prints "4,377" (= 4.3770).
- **NBP API table A** (api.nbp.pl): EUR 190/A 4.3672 (30 Sep), 191/A 4.3770, 192/A 4.3745, 193/A 4.3855, 194/A 4.3699, 195/A 4.3797, 196/A 4.3789, 197/A 4.3775 (9 Oct),
  198/A 4.3889 (12 Oct), 199/A 4.3806 (13 Oct), 200/A 4.3706 (14 Oct). **Every Erste EUR/PLN and USD/PLN "fixing" equals the NBP fixing of C** (asserted; the 14 Oct
  reprint carries 198/A).
- **strefainwestorow listing** (https://strefainwestorow.pl/wiadomosci?page=N, 7 Dec 2026): probes p95 = 23 Oct, p110 = 15 Oct, p125 = 6-7 Oct, p137 = 29-30 Sep.
  Pages 105-140 fetched in ascending order (36 x 200). Dates by page: 29 Sep = 137-140; 30 Sep = 135-137; 1 Oct = 132-135; 2 Oct = 130-132; 3-4 Oct = 129; 5 Oct = 127-129;
  6 Oct = 125-127; 7 Oct = 123-125; 8 Oct = 120-123; 9 Oct = 119-120; 10-11 Oct = 118; 12 Oct = 116-118; 13 Oct = 114-116; 14 Oct = 111-114; 15 Oct = 109-111;
  16 Oct = 106-109; 19 Oct = 105-106.
- **PAP table:** /wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw-tabela. Editions for every weekday 24 Sep - 23 Oct; weekends 404 (26-27 Sep, 3-4, 10-11,
  17-18 Oct). Published time from `<time class="pr-1">` (= og:updated_time in every edition).
- **FX/FI pieces** ("Dzień na FX/FI"): two per C (30 in total 29 Sep - 19 Oct), plus a duplicate on 13 Oct (the 10:05 morning piece re-posted at 10:21 under a "-0"
  slug, identical table). Only the quote tables (and asterisk footnotes) were read; commentary/titles not used for any value.
- **BondSpot** (SP/raw/bondspot_YYYYMMDD.json, C-dated): fixing yields only to identify the bonds behind the Bloomberg/PAP/Erste rows and to size day moves
  (13 Oct). Fixing list identical 30 Sep - 15 Oct (no new line; PS1031 fixes throughout); PS1026, WZ1126, IZ0831, WS0437, WS0447, WZ0533 quotes-only.
- **Core** (SP/raw/core_YYYYMMDD.json): UST and Bund only for plausibility of US/EZ IRS moves (R 13, R 14) - no 12 Oct UST point (Columbus Day).

## A. Erste tables (main values in curves.json)
- 10 of 11 R: R-dated daily with both headers = C, direct reads. IRS 7Y not in the table: null and irs_gap_note every R (extended in R 14).
- **Chain and change columns** (stale.log): 29.09 -> 30/09 -> 01.10 -> 02.10 -> 05/10 -> 06/10 -> 07/10 -> 08/10 -> 09.10 -> 12.10 -> [12.10 reprint] -> 14.10 -> 15.10.
  Every IRS (PL/US/EZ), FRA, WIBOR, bond and spread change column matches the day-on-day level difference within +-1bp, **except** the reprint (all blocks repeat the
  12.10 changes) and 12.10 -> 14.10 (measured against the unprinted 13 Oct levels: 7 of 27 IRS/FRA cells off by > 1bp, e.g. PL 10Y -2 vs 0, US 1Y +5 vs +3, EZ 10Y
  -4 vs -2; bond 2L -29 vs +1; HU spread -11 vs -6). The CDS change column is always 0 (PL 55 -> 56 -> 57 -> 57 -> 59 -> 58 -> 57 prints 0). No other exact copy.
  WIBOR: the 2 Oct daily prints O/N and SW as 0.00 (changes -353/-380); from the 6 Oct daily only 1M/3M/6M are listed (not used here; fix agent's domain).
- **R 14 Oct (C 13 Oct): NO TABLE HEADED C; DERIVED (flagged).** Derived 13 Oct levels = 15 Oct daily (headed 14.10) level minus change column (derive.log):
  **PL IRS 4.48/4.76/4.88/4.97/5.03/5.22/5.34** (implied C moves 0/0/0/+1/0/-1/-2 vs the 12.10 print), FRA 4.01/4.28/4.67/4.84/4.37/4.78, US IRS 4.76/4.93/4.97/4.98/
  5.00/5.07/5.08 (+2/+1/0/0/0/+1/-3; UST 2Y/5Y/10Y vs 9 Oct -1/-2/-3), EZ IRS 3.23/3.40/3.44/3.46/3.47/3.50/3.54 (+1/-1/0/-1/-1/-2/-2; BBG Bund -1/0/-1). C was quiet:
  BBG PL +1/+2/+1, BondSpot PS0728/PS1031/DS0436 +2/+3/+1, PAP 17:00->17:00 +1/0/0. Validation: the same method reproduces every printed previous level of the 10
  clean transitions 29 Sep - 15 Oct (270 IRS/FRA cells, 0 misses > 1bp). cds5y null (change column always 0; CDS 57 in both neighbours), pl_bund_10y null (method
  would give 293 vs BBG gap 288, in the flag only), eurpln_close/session null (C-dated alternatives: pap_close 4.3712 at 17:00, NBP 199/A 4.3806). irs_src = the
  15 Oct daily, header_date "derived 13.10.2026 (...)", fx_header_date null.
- **R 13 Oct (C 12 Oct, Columbus Day):** US IRS 4.74/4.92/4.97/4.98/5.00/5.06/5.11 vs 09.10 4.75/4.92/4.97/4.99/5.00/5.06/5.11 -> kept, flagged. PL IRS +3/+5/+5/+5/+5/
  +4/+3 (BBG PL +2/+3/+3, BondSpot +4/+4/+5), FRA +3..+6, EZ -1..+3, CDS/spread/FX fresh.
- **R 9 / R 12 Oct:** late uploads (see Sources), content fresh and consistent; flagged with "Erste LATE UPLOAD (values used)".
- **Erste PL-Bund spread vs BBG PL10Y-DE10Y gap** (Erste/BBG): [29.09 284/282 base]; 30/09 278/275; 01.10 284/280; 02.10 284/282; 05/10 284/280; 06/10 281/277;
  07/10 285/281; 08/10 286/281; 09.10 286/283; 12.10 291/286; [13.10 none; derivable 293/288]; 14.10 293/288. Erste +2..+5bp above BBG every day; implied Bund leg
  (10L - spread) within 1bp of the BBG DE 10Y.
- **EUR/PLN close, Erste vs the last PAP quote of C** (pips): 30/09 4.3635/4.3609 (16:50, +26); 01.10 4.3745/4.3766 (-21); 02.10 4.3778/4.3797 (17:20, -19); 05/10
  4.3809/4.3797 (+12); 06/10 4.3715/4.3723 (-8); 07/10 4.3779/4.3791 (-12); 08/10 4.3804/4.3804 (0); 09.10 4.3871/4.3888 (-17); 12.10 4.3845/4.3842 (+3); [13.10 none];
  14.10 4.3720/4.3731 (-11). Every PAP quote lies inside Erste's session min-max (asserted). eurpln_close is Erste's.
- Erste bond table (not used): labels PS0728 (2L) / PS0731 (5L) / DS0436 (10L) in every daily 30 Sep - 16 Oct. 2L erratic on 30/09 (5.19, +29 vs BBG 2Y) and 12.10
  (5.04, +28), within 3bp of BBG otherwise; 5L 7-14bp above the PS1031 fixing (17-24bp above PS0731): an unlabelled PS1031-ish line, as noted in September; 10L 1-5bp
  above BBG 10Y.

## B. PAP/Bloomberg tables
- Columns current, 1D, 5D, 1M, 3M, 12M (HU 3Y). R editions: **1 Oct 06:07 (ticker layout, unstamped)**, **2 Oct 07:47 (ticker, unstamped)**, 5 Oct 06:38, 6 Oct 06:34,
  7 Oct 06:34, 8 Oct 06:35, **9 Oct 07:36 (unstamped)**, 12 Oct 06:39, 13 Oct 06:41, 14 Oct 06:41, 15 Oct 06:41. All before 09:00; no weekend editions; no row stamped
  later than C; no after_C row; intraday_on_C false everywhere; no alt edition.
- Stamped editions: every EU/CEE/TR row stamped C except **TR 2Y/10Y 08.10 in the 12 Oct edition** (arrays identical to the 9 Oct edition; flagged). JP/US
  clock-stamped 06:32-06:38 on R (live, d1), except the 12 Oct edition: JP date-stamped 09.10 (JP holiday on R; current = 9 Oct close; not live; note) and US
  stamped 06:00:00 (Columbus Day midnight NY; current = 1D = 9 Oct close; d1). JP mixed clock stamps in the 14 Oct edition (list).
- **Unstamped editions (1, 2, 9 Oct):** EU/CEE/TR current = C close, each confirmed by the next edition's 1D col and the 5D col a week later (row notes; TR 9 Oct:
  per-tenor confirmation, the 16 Oct edition's 5D col shows 32.68 for TR 10Y vs 32.83 elsewhere). JP/US live (current differs from 1D in 1-3 tenors); d1 = C close,
  confirmed by later editions.
- **Columbus Day / Sports Day (C 12 Oct, R 13):** US d1 4.79/5.02/5.24 and JP d1 1.92/2.36/3.02 = 9 Oct closes carried (flagged). The builder's USA row comes from the
  Treasury curve (last point up to C = 9 Oct).
- **R 15 Oct:** PL current = 1D (4.77/5.94/6.35 on 13 and 14 Oct) - flat Bloomberg session consistent with PAP/BondSpot/Erste (-2..+2bp): row note, not flagged.
- Identical consecutive rows (papcopy.log, 24 Sep - 23 Oct): CZ 2Y 28->29 Sep (Sep), TR 2Y/10Y and JP 2Y/10Y 9->12 Oct (explained above), TR 10Y 15->16 Oct (part 2).
- Cross-check (xcheck.py, editions 24 Sep - 23 Oct): **2 conflicts, both TR 10Y** (8 Oct: 32.83 in the 9/12 Oct editions vs 32.68 in the 16 Oct 5D col; 14 Oct: 32.76 vs
  32.78 in the 16 Oct 1D col); build.py asserts every c_close against the observations of its stamped/carried date.
- **BBG PL generic vs PAP last quote (2Y/5Y/10Y):** 30.09 4.90/5.97/6.34 vs 4.86/5.94/6.32; 01.10 4.87/5.92/6.31 vs 4.84/5.90/6.29; 02.10 4.77/5.85/6.28 vs 4.74/5.82/6.26;
  05.10 4.79/5.87/6.29 vs 4.74/5.84/6.27; 06.10 4.72/5.82/6.25 vs 4.69/5.80/6.25; 07.10 4.75/5.86/6.29 vs 4.72/5.83/6.27; 08.10 4.75/5.89/6.31 vs 4.72/5.87/6.30; 09.10
  4.74/5.89/6.31 vs 4.71/5.86/6.30; 12.10 4.76/5.92/6.34 vs 4.73/5.90/6.33; 13.10 4.77/5.94/6.35 vs 4.74/5.90/6.33; 14.10 4.77/5.94/6.35 vs 4.74/5.92/6.34 (usual
  +0..+5bp basis). BBG vs BondSpot fixings: 2Y-PS0728 +3..+6, 5Y-PS1031 +2..+6, 10Y-DS0436 +1..+5bp (no roll); OK0129 24-34bp above the 2Y generic.
- **US C closes (d1; builder uses the Treasury curve):** 30 Sep 4.89/5.09/5.28; 1 Oct 4.79/5.01/5.24; 2 Oct 4.82/5.05/5.27; 5 Oct 4.81/5.06/5.30; 6 Oct 4.80/5.03/5.28;
  7 Oct 4.77/5.03/5.28; 8 Oct 4.76/4.99/5.23; 9 Oct 4.79/5.02/5.24; 12 Oct = 9 Oct (Columbus Day); 13 Oct 4.79/5.00/5.21; 14 Oct 4.80/4.99/5.19 (Treasury: within 0-3bp).
- PL row note in every R: generics/benchmarks, BBG-BondSpot basis ranges up to C; 5Y 1M/3M/12M cols predate the 14 Sep PS1031 roll (R 15: 1M = 14 Sep = first
  PS1031-based close).

## C. PAP Dzień na FX/FI (last piece on C)
Each quote time checked against the first previous-session column of the next piece (build.py asserts EUR/PLN and the three bond yields). Benchmarks PS0728 / PS1031 /
DS0436 in every piece 29 Sep - 19 Oct. No early piece (all quotes 16:30-17:20).

| C | published | quotes | EURPLN | USDPLN | PS0728 | PS1031 | DS0436 | |
|---|---|---|---|---|---|---|---|---|
| 30.09 | 17:10 | 16:50 | 4.3609 | 3.8407 | 4.86 | 5.94 | 6.32 | next 1 Oct 09:54 "środa 16:50" |
| 01.10 | 17:27 | 16:55 | 4.3766 | 3.8860 | 4.84 | 5.90 | 6.29 | |
| 02.10 | 17:41 | 17:20 | 4.3797 | 3.8891 | 4.74 | 5.82 | 6.26 | |
| 05.10 | 16:55 | 16:35 | 4.3797 | 3.9117 | 4.74 | 5.84 | 6.27 | |
| 06.10 | 16:48 | 16:35 | 4.3723 | 3.8869 | 4.69 | 5.80 | 6.25 | |
| 07.10 | 17:06 | 16:50 | 4.3791 | 3.9131 | 4.72 | 5.83 | 6.27 | |
| 08.10 | 17:34 | 17:10 | 4.3804 | 3.9076 | 4.72 | 5.87 | 6.30 | 9 Oct 09:20 piece labels prev cols by day only ("czwartek"); its 09:35 EUR/PLN 4.4817 typo (= 4.3817) not used |
| 09.10 | 17:09 | 16:55 | 4.3888 | 3.9185 | 4.71 | 5.86 | 6.30 | |
| 12.10 | 17:16 | 17:00 | 4.3842 | 3.9236 | 4.73 | 5.90 | 6.33 | |
| 13.10 | 17:13 | 17:00 | 4.3712 | 3.9050 | 4.74 | 5.90 | 6.33 | morning piece posted twice (10:05, 10:21 "-0") |
| 14.10 | 16:55 | 16:30 | 4.3731 | 3.9301 | 4.74 | 5.92 | 6.34 | next 15 Oct 09:09 "środa 16:30" |
URLs in curves.json under pap_close.url. pap_close.bonds (OK0128/PS0131/DS1035) null for every R (key set kept). y2 = PS0728, y5 = PS1031, y10 = DS0436 for every R.

## Flags (by R)
- 1, 2, 5, 6, 7, 8, 15 Oct: none.
- 9 Oct: Erste late upload (10:57; values used).
- 12 Oct: Erste late upload (11:02; values used); PAP table TR 2Y/10Y = 8 Oct prints (JP/US holiday stamps described in the same flag).
- 13 Oct: Erste US IRS = 9 Oct levels (Columbus Day); PAP table US/JP d1 = 9 Oct closes carried (Columbus Day / Sports Day).
- 14 Oct: Erste reprint -> irs/fra/eur_irs/usd_irs derived from the 15 Oct daily; cds5y, pl_bund_10y, eurpln_close, eurpln_session null.
- Flag strings start with "Erste" or "PAP table".
- Not flagged (notes only): 2 Oct late upload (13 min) and English page 2; unstamped/ticker editions 1, 2, 9 Oct; R 15 PL flat Bloomberg row; TR 10Y xcheck conflicts;
  EUR/PLN Erste-PAP differences (max 26 pips); Erste 2L/5L oddities; WIBOR O/N/SW 0.00 then dropped in Erste.

## Gaps
- IRS 7Y null for all R. cds5y, pl_bund_10y, eurpln_close and eurpln_session null in R 14 Oct.
- Derived (not directly read; from a daily published after R): R 14 Oct irs/fra/eur_irs/usd_irs (+-1bp).
- Not C-dated (labelled, flagged): TR 2Y/10Y c_close R 12 Oct (8 Oct prints); US and JP d1 R 13 Oct (9 Oct closes); usd_irs R 13 Oct (9 Oct levels).
- R 9 and R 12 Oct Erste values were not public before the 09:00 open of R (uploaded ~11:00); if strictly pre-open is required, the previous R's Erste table is the
  last available one.
- Nothing filled from memory; no post-window commentary used (the 15/16 Oct dailies and later PAP editions/pieces were read only for C-dated table values).

## Note for downstream (build_specs / write_facts)
- ERSTE special case needed for R 2026-10-14, e.g. `_d('15 Oct 2026', " (the 14 Oct issue reprinted the 13 Oct issue's tables headed 12.10 and no issue carries a
  table headed 13.10: 13 Oct levels = the 15 Oct issue's 14.10 levels minus its change column, +-1bp; CDS and the 10Y spread not quoted)")` (used in sim_builder.py).
  The builder otherwise prints "table headed 13.10.2026". cds5y/pl_bund_10y already null (no DERIVED_SPREAD entry needed). Do not carry the 12.10 values.
- R 2026-10-13: US IRS (Erste) and the PAP US/JP d1 are 9 Oct levels (Columbus Day / Sports Day). The builder's USA row uses the latest Treasury point <= C = 9 Oct but
  labels it "US Treasury 12 Oct 2026 curve": consider pap_extra (e.g. "; US: no Treasury session on 12 Oct (Columbus Day), 9 Oct curve").
- R 2026-10-12: the builder's row_stamps takes st[0] for list stamps, so all three TR tenors are labelled 08.10.2026 (TR 5Y is 09.10).
- R 2026-10-09 / 2026-10-12: Erste dailies uploaded ~10:57 / 11:02 (after the open); consider a published-time remark in the spec's irs line.
- Benchmarks for every R: y2 PS0728, y5 PS1031, y10 DS0436; no bonds_static_add (no new line in the BondSpot fixing 30 Sep - 15 Oct).

## Coordinator items (checked)
- Columbus Day (C of R 13 Oct): Erste US IRS holiday quote confirmed (kept, flagged); PAP US row live with d1 = 9 Oct close (flagged); no UST point on 12 Oct.
- Benchmark changes: none in PAP FX/FI, Bloomberg generics, Erste labels or the BondSpot fixing list within part 1; PS1031 is the PAP 5Y throughout.
- PS1026 (matures 25 Oct): no label change in any table up to 16 Oct; quotes-only on BondSpot.
- Late uploads: 9 Oct and 12 Oct flagged; 2 Oct recorded. Stale/reprinted tables: 14 Oct (derived/null). Holiday tables: 13 Oct (US). No mislabelled header otherwise.
