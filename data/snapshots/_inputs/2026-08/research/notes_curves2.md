# Working notes: August 2026 curves, part 2 (R 17-21, 24-28, 31 Aug; C 14, 17-21, 24-28 Aug)
Output: curves.json in this folder, keyed by R. The schema is the same as 2026-07/research/curves_pap_2.json. scripts/finalize.py checks it against every
July part-2 R (top-level key order with the optional `flags` right after `irs_gap_note`; key order of irs, fra, eur_irs, usd_irs, eurpln_session, irs_src,
pap_table, pap_close and pap_close.bonds; row codes; every row's keys with the optional `note` last; leaf value types): 0 errors (finalize.log).
scripts/schema_check.py checks it more strictly (schema.log): (A) against all May-Jul R of curves_pap_1/2.json: 0 key/order errors, 4 type notices, all
nulls that those months never needed: pap_close.y2/y5/y10 null in R 18 (bond quotes "b.d.") and eurpln_session.fixing null in R 27 ("#N/A Stale");
(B) against all Feb-Jul R (adds the Feb R 3/10 null-pap_close and Apr R 14/23 null-session precedents): 0 errors. Alt-edition R skipped, as before.
scripts/sim_builder.py replays the PAP part of build_specs_jul.py (edition pick, live rows dropped, d1 for after_C rows) and asserts that the values reaching
the spec equal c_close (sim_builder.log: OK for all 11 R, 11 PLN rows each).
Optional keys used: `flags`, row `note`, `pap_close.note`. No alt edition key: no R edition has a row stamped after C, and no edition falls between C and R
(15/16, 22/23, 29/30 Aug return 404).
Content-level summary:
- **Benchmarks unchanged: 2Y PS0728, 5Y PS0731, 10Y DS0436 for every C** (PAP FX/FI tables 13 Aug to 1 Sep; Erste bond-table labels PS0728 (2L) / PS0731 (5L) /
  DS0436 (10L) in every daily 14 Aug to 1 Sep; Bloomberg PL generics vs BondSpot fixings). No new line in any table. The new 5Y line **PS1031** is only
  mentioned in PAP commentary as offered at the 26 Aug auction (25 Aug 16:50 and 26 Aug 09:11 FX/FI pieces); it is in no quote table, no Erste table and no
  BondSpot fixing up to C 28 Aug, and the BBG 5Y generic keeps its +1..+4bp basis to the PS0731 fixing through 28 Aug. `pap_close.bonds` stays all null.
- **R 17 Aug (C 14 Aug): Erste CDS/spread table STALE (exact copy of the 13.08 table) -> cds5y and pl_bund_10y NULL**, flagged (June R 1 Jun precedent).
  Friday table published on Monday in the dd/mm/yyyy point format, as the two stale July spread columns (17/07, 24/07).
- **R 18 Aug (C 17 Aug): PAP afternoon FX/FI bond quotes "b.d." -> pap_close.y2/y5/y10 NULL**, flagged (EUR/PLN, USD/PLN kept).
- **Hungary: 20 Aug St Stephen's Day and 21 Aug bridge rest day** (2026 schedule: worked off on Sat 8 Aug). PAP table HU row stamped 19.08 in the R 21 and R 24
  editions (c_close = 19 Aug close, flagged both); R 25 HU 1D col = 19 Aug close (row note). Erste prints the HU 10Y spread as 0 (-227 / -228) in the tables
  headed 20/08 and 21.08 (HU not used).
- **R 27 Aug (C 26 Aug): Erste FX fixing cells "#N/A Stale" -> eurpln_session.fixing NULL; EUR/PLN close 4.3145 = session max, 98 pips above the PAP 16:50
  quote**: kept, flagged. Rate tables of the same daily fine.
- R 28 Aug PAP edition unstamped (07:54); its US current col equals the 1D col (row note). R 31 Aug PAP close only as early quotes (15:17), 2-3bp from BBG.
Raw parses: erste_raw_all.json (dailies 14 Aug to 1 Sep), paptab_raw.json (PAP tables 10 Aug to 8 Sep), fx_raw.json (FX/FI pieces 13 Aug to 1 Sep),
xcheck_obs.json (observations per series and date), curves_stage1.json (intermediate). Logs: erste_parse.log, paptab_parse.log, fxparse.log, stale.log,
spreadcheck.log, xcheck.log, build.log, finalize.log, schema.log, sim_builder.log.
Downloads: dl/ids_all.tsv (July + August ids from SP/dl/erste_archiwum.html, groups 07-2026 and 08-2026, plus 01-09-2026 169705 from group 09-2026), dl/ids.tsv
(14 to 31 Aug), dl/ids_ctrl.tsv (1 Sep control), dl/erste (PDFs + pdftotext -layout), dl/si/tab (PAP tables; x*.html = 404 pages), dl/si/fx (FX/FI pieces,
fx_slugs.txt, fetch.log), dl/si/list (probe pages + listing pages 178-212, all_links.txt, fetch.log), dl/nbp (NBP table A EUR/USD 13-31 Aug).
Scripts (copied from SP/agent_jul_curves2/scripts and SP/agent_jul_curves1/scripts, adapted): erste.py ("#N/A ..." fixing cells -> null, `na_cells` list),
stale.py (unchanged), paptab.py (unchanged), xcheck.py (EU/CEE rows clock-stamped, as in the 10 Aug 10:08 edition, labelled 'curT' and kept out of the consensus),
fxparse.py (unchanged), build.py (August R/C list; 'b.d.' bond cells -> null with a note; one-digit hour labels such as "9:45" accepted; 'curT' excluded),
finalize.py (August flags and notes, stale-table nulls and the #N/A fixing with asserts, schema check vs the July template; finalize_jul_orig.py.txt = the
July original for reference), schema_check.py, sim_builder.py, spreadcheck.py (new: Erste spreads vs BBG gaps, bond table vs BBG/PAP), fetch_erste.sh,
fetch_tab.sh, fetch_list.sh, fetch_fx.sh.
Run: `python3 -I scripts/erste.py dl/erste erste_raw_all.json; python3 -I scripts/stale.py erste_raw_all.json; python3 -I scripts/paptab.py dl/si/tab
paptab_raw.json; python3 -I scripts/xcheck.py paptab_raw.json xcheck_obs.json; python3 -I scripts/fxparse.py dl/si/fx fx_raw.json; python3 -I scripts/spreadcheck.py <W>;
python3 -I scripts/build.py <W>; python3 -I scripts/finalize.py <W> <July curves_pap_2.json>; python3 -I scripts/schema_check.py curves.json <templates>;
python3 -I scripts/sim_builder.py curves.json` (finalize reads the BondSpot files in SP/aug/raw for its asserts).
Renders: render/p2_20260817-2.png, p2_20260827-2.png (page 2). FX, IRS PL/US/EZ, WIBOR, FRA, CDS/spread and bond tables match the parse, including the copied
CDS/spread table (PL 50 / 268 (-5)) and the "#N/A Stale" fixing cells.

## Sources / access (all fetched 7 Dec 2026, HTTP 200 unless noted)
- Erste archive: the copy already downloaded to SP/dl/erste_archiwum.html (ids from data-item-group-id/data-item-id + "Data publikacji"; issue titles not used).
  Ids by publication date: 14-08 169669 (chain base, C 13 Aug), 17-08 169671, 18-08 169674, 19-08 169676, 20-08 169679, 21-08 169682, 24-08 169684,
  25-08 169688, 26-08 169689, 27-08 169690, 28-08 169691, 31-08 169696 (01-09 169705: a cross-check of the 28.08 -> 31.08 change columns only).
  **A daily exists for every R.** Fetched with https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (curl -L); irs_src.url carries the
  archive's time<YYYYMMDDhhmmss> form. All PDFs are 4 pages with Erste Bank Polska branding. Only the page-2 tables were read.
- PDF CreationDate (UTC) / URL upload stamp (CEST), all on the morning of R and before 09:00 CEST: 17 Aug 06:15:34Z / 08:39:49; 18 Aug 06:28:26Z / 08:42:15;
  19 Aug 06:20:01Z / 08:36:12; 20 Aug 06:24:59Z / 08:44:03; 21 Aug 06:31:18Z / 08:44:30; 24 Aug 06:20:37Z / 08:21:25; 25 Aug 06:29:27Z / 08:30:43;
  26 Aug 06:35:03Z / 08:37:54; 27 Aug 06:26:27Z / 08:27:47; 28 Aug 06:43:13Z / 08:44:07; 31 Aug 06:46:50Z / 08:48:18 (base 14 Aug 06:40:10Z / 08:46:17;
  control 1 Sep 06:33:15Z / 08:55:28).
- Header formats: dd/mm/yyyy with decimal points in the 17, 18, 19, 20, 21 and 28 Aug dailies (headed 14/08, 17/08, 18/08, 19/08, 20/08, 27/08); dd.mm.yyyy with
  decimal commas in the 14, 24, 25, 26, 27, 31 Aug and 1 Sep dailies (headed 13.08, 21.08, 24.08, 25.08, 26.08, 28.08, 31.08). The bid footnote "Informacje odnoszą
  się do stawek kupna na rynku międzybankowym na koniec dnia" and "Źródło: LSEG, Datastream" appear in every daily (the check ignores whitespace).
- EUR/PLN fixing in the Erste FX block = NBP table A of C for every C (157/A 4.3100 on 14 Aug ... 167/A 4.3328 on 28 Aug; api.nbp.pl, fetched today, C-dated),
  except 26 Aug: "#N/A Stale" (NBP 165/A 4.3014). USD/PLN fixing likewise = NBP except 26 Aug ("#N/A Stale").
- strefainwestorow listing (https://strefainwestorow.pl/wiadomosci?page=N, 7 Dec 2026). Probes: p.175 = 4 Sep, p.190 = 26 Aug, p.205 = 17 Aug. Dates by page:
  12 Aug = p.210-212; 13 Aug = 208-210; 14 Aug = 206-208; 17 Aug = 204-206; 18 Aug = 202-204; 19 Aug = 200-202; 20 Aug = 198-200; 21 Aug = 196-198;
  24 Aug = 194-196; 25 Aug = 191-194; 26 Aug = 189-191; 27 Aug = 187-189; 28 Aug = 185-187; 31 Aug = 182-185; 1 Sep = 180-182. Pages 178-212 fetched in
  ascending order (new items can only cause duplicates, not gaps); one connection reset on p.194, retried by curl (200, 60 links).
- PAP table URL /wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw-tabela. Editions exist for every weekday from 10 Aug to 8 Sep (all 200 at first try).
  15, 16, 22, 23, 29, 30 Aug return 404 (no weekend editions).
- FX/FI pieces: two per C for every C (and 13 Aug, 31 Aug, 1 Sep), all 200 with a quote table at first try. Slugs in dl/si/fx/fx_slugs.txt.
  Only the quote tables were used; commentary was read only to locate the PS1031 mention (see the summary), not for any value.
- BondSpot fixing yields (PS0728, OK0129, PS0731, DS0432, DS0436, ...) come from the coordinator's SP/aug/raw/bondspot_YYYYMMDD.json. They are C-dated values,
  used only to identify which bond a generic or table row tracks (and quoted as a cross-check in the R 18 flag).

## A. Erste tables (main values in curves.json)
- For all 11 R the R-dated daily exists, and both its "Rynek stopy procentowej" header and its FX "Poprzednia sesja" header equal C. All values are direct
  reads; nothing is derived or reconstructed. Three values are nulled: cds5y and pl_bund_10y in R 17 (stale table), eurpln_session.fixing in R 27 (#N/A).
- IRS 7Y is not in the table (tenors 1,2,3,4,5,8,10), so it is null and `irs_gap_note` is set for every R.
- **Chain base (14 Aug daily, headed 13.08) and change columns** (stale.log). For every transition 13.08 -> 14/08 -> 17/08 -> ... -> 28.08 (-> 31.08 control),
  the IRS (PL/US/EZ), FRA, WIBOR, bond and FX blocks match the day-on-day level differences within +-1bp, and none is an exact copy. Misses: only the spread
  column at 13.08 -> 14/08 (copy, below), 14/08 -> 17/08 (PL +5, HU +2, IT +1, PT +2, IE 0 measured against the unprinted true 14 Aug levels: printed diffs +3, -3,
  +3, 0, +2) and the HU spread at 20/08 -> 21.08 (0 (-228) after 0 (-227)) and 21.08 -> 24.08 (232 (+5), measured against 227) (Hungarian holidays, below). The CDS change column is always 0 (PL 50 -> 51 on 21.08
  prints 0): unreliable as before.
- **R 2026-08-17 (C 14 Aug): CDS/spread table STALE -> cds5y and pl_bund_10y NULL, flagged.** The table headed 14/08 is identical to the 13.08 table in all
  eight CDS values/changes and all seven spreads/changes (PL 50 (0) / 268 (-5), FR 16/82 (0), HU 65/229 (-3), ES 16/44 (0), IT 13/78 (-1), PT 7/35 (-1),
  IE 9/14 (-2), DE 4), while PL IRS moved +1..+3bp, FRA -1..+1, bonds +3/+3/+4, and the BBG PL10Y-DE10Y gap fell 267 -> 264 (PL 10Y +4, Bund +7). Last valid
  prints (13 Aug): CDS 50, spread 268. [Post-R: the 17/08 table prints PL 271 (+5), implying a 14 Aug level of ~266 (BBG gap 264, usual basis); its CDS
  column changed (IE 9 -> 8, DE 4 -> 3), PL CDS 50.] The CDS values alone barely move in August (FR 16 and HU 65 all month; PL 50 to 20 Aug, 51 from 21 Aug), so
  an identical CDS column is not evidence by itself; here the copied spread column shows the whole table was not updated (as on 1 Jun).
- **CDS block single repeats:** 21.08 -> 24.08 (R 25) and 25.08 -> 26.08 (R 27) identical in all eight countries; single repeats, not flagged (as in June/July);
  values kept (51). Outside the set: 28.08 -> 31.08 identical.
- **HU spread 0:** the tables headed 20/08 and 21.08 print the HU 10Y spread as 0 (-227) and 0 (-228): no HU 10Y yield on the Hungarian holiday/rest day. 24.08 HU
  232 (+5, measured against the 19/08 227). HU is not used.
- **Erste PL-Bund spread vs BBG PL10Y-DE10Y gap** (Erste/BBG): [13.08 268/267, base daily]; **14/08 268 (copy)/264**; 17/08 271/266; 18/08 270/268; 19/08 266/264;
  20/08 270/268; 21.08 269/266; 24.08 270/267; 25.08 267/266; 26.08 266/263; 27/08 269/267; 28.08 273/270 [31.08 276/274]. Apart from the copy, Erste sits 1-5bp
  above the BBG gap every day (the usual basis); the Bund leg implied by Erste (10L minus spread) is within 1bp of the BBG DE 10Y (e.g. 19/08 3.26/3.26, 28.08
  3.27/3.28). The FR/IT/PT/ES/IE spreads are within 0-3bp of their BBG equivalents.
- **26.08 rates block nearly unchanged but not a copy:** FRA identical to 25.08 except 9x12 4.08 -> 4.09 (0), PL IRS 0/-1/0/0/0/+1/0; same-day market moves were small
  (BBG PL 5Y/10Y -2/0, PAP PS0731/DS0436 -1/+1, US/EZ IRS +1..+7 updated). Not flagged.
- EUR/PLN close, Erste vs the PAP last quote: 14/08 4.3056/4.3049 (16:55); 17/08 4.3096/4.3097 (16:55); 18/08 4.3237/4.3238 (16:50); 19/08 4.3149/4.3159 (16:35);
  20/08 4.3183/4.3136 (16:45); 21.08 4.3101/4.3114 (16:50); 24.08 4.3055/4.3069 (16:55); 25.08 4.3017/4.3018 (16:40); **26.08 4.3145/4.3047 (16:50)**; 27/08
  4.3334/4.3323 (16:45); 28.08 4.3408/4.3358 (15:17, early). Within 1-14 pips for 8 of the 10 late quotes; 47 pips on 20 Aug (note only, inside Erste's min-max,
  next Erste open 4.3162); **98 pips on 26 Aug** (close = session max, fixing "#N/A Stale"; flagged R 27; [post-R: next Erste open 4.3115, 30 pips lower]);
  50 pips vs the early 15:17 quote on 28 Aug (note only). Every PAP quote lies inside Erste's session min-max. eurpln_close is Erste's.
- Erste bond table (not requested, not used):
  - Labels PS0728 (2L), PS0731 (5L), DS0436 (10L) in every daily 14 Aug to 1 Sep: no label change, no PS1031.
  - '2L' runs 0-3bp below the BBG 2Y generic (= PS0728) every day; '10L' (DS0436) 1-4bp above the BBG 10Y; '5L' PS0731 7-9bp above the BBG 5Y and 9-11bp
    above PAP PS0731 every day, as in May-July. No chain break in the bond block.

## B. PAP/Bloomberg tables
- Columns: current, 1D, 5D, 1M, 3M, 12M (arrays in that order; HU uses 3Y). R editions: 17 Aug (06:47), 18 (06:36), 19 (06:34), 20 (06:37), 21 (05:48),
  24 (06:46), 25 (06:34), 26 (06:48), 27 (06:35), 28 (07:54, unstamped), 31 (06:34).
- Stamped editions: all EU/CEE/TR rows stamped exactly C, except HU in the 21 and 24 Aug editions (19.08, below). JP/US clock-stamped on the morning of R
  (05:44-06:44; 26 Aug JP 06:42 / US 06:43): live, d1 used. No list stamps, no row stamped after C (after_C false everywhere), none intraday on C.
- **21 Aug edition (C 20 Aug = St Stephen's Day, Hungary):** HU stamped 19.08.2026, row identical to the 20 Aug edition's HU row: c_close = 19 Aug close
  5.36/5.42/5.52. Flagged (R 21).
- **24 Aug edition (C 21 Aug = Hungarian bridge rest day):** HU stamped 19.08.2026 again (identical to the 20 and 21 Aug editions): c_close = 19 Aug close.
  Flagged (R 24). Bloomberg carries the 19 Aug close in the 1D/5D cols for 20 and 21 Aug (28 Aug edition 5D, 25 Aug edition 1D, 31 Aug edition 5D).
- **25 Aug edition:** HU 1D col = 19 Aug close (row note: the 1D change spans 20-24 Aug).
- **26 Aug edition (C 25 Aug):** PL 2Y 4.35 (-1bp) sits 6bp above PAP PS0728 (4.29) and 7bp above the PS0728 fixing (4.28) vs +2..+5bp on the other days, while
  PAP, the fixing and IRS 2Y fell 4-5bp: the BBG 2Y may be ~3bp high on 25 Aug. Row note, not flagged (July flagged an 8bp gap). [27 Aug edition 1D col 4.35.]
- **28 Aug edition (07:54, unstamped):** EU/CEE/TR current = 27 Aug close (31 Aug edition 1D col, 4 Sep edition 5D col). JP live (14:54 JST; current differs
  from 1D; 1D = 27 Aug close, 5D = 21 Aug close). US: 1D = 27 Aug close (the 26 Aug close was 4.21/4.36/4.65), 5D = 21 Aug close (20 Aug was 4.19/4.39/4.70),
  so the row refers to 28 Aug, i.e. live, although its current col equals the 1D col (4.23/4.40/4.68; 01:54 ET). Row notes, no flag.
- Other editions fetched for cross-checks only: 10 Aug (published 10:08, EU rows clock-stamped 09:48-09:54 = intraday on R, kept out of the consensus as 'curT'),
  14 Aug (06:09) and 4 Sep (07:20) unstamped, 13 Aug TR 2Y stamped 11.08, 1 Sep UK stamped 28.08 (UK bank holiday 31 Aug), 7 Sep US stamped 06:00.
- Identical consecutive rows: HU 20 -> 21 -> 24 Aug (holidays, above). No stale edition.
- Cross-check (scripts/xcheck.py, editions 10 Aug to 8 Sep; as-of model: 1D = previous weekday of the row date, 5D = row date - 7; unstamped editions dated
  EU/CEE/TR = previous weekday, JP/US = edition date): **0 conflicts** across all 39 series. Every C in scope has at least 2 close observations for every
  series, except HU on 20 Aug (1: the 28 Aug edition 5D col = 19 Aug value carried; no HU close exists). build.py asserts every row's c_close against this consensus.
- BBG PL generic vs PAP last quote (2Y/5Y/10Y): 14.08 4.38/5.26/5.84 vs 4.35/5.24/5.82; 17.08 4.41/5.29/5.88 vs b.d.; 18.08 4.42/5.34/5.94 vs 4.39/5.32/5.91;
  19.08 4.39/5.31/5.90 vs 4.36/5.30/5.89; 20.08 4.43/5.35/5.94 vs 4.40/5.33/5.92; 21.08 4.39/5.33/5.92 vs 4.37/5.31/5.91; 24.08 4.36/5.33/5.92 vs 4.34/5.32/5.91;
  **25.08 4.35/5.28/5.86 vs 4.29/5.25/5.84**; 26.08 4.31/5.26/5.86 vs 4.26/5.24/5.85; 27.08 4.37/5.31/5.92 vs 4.34/5.30/5.92; 28.08 4.38/5.37/5.98 vs 4.36/5.35/5.95 (15:17).
  BBG vs BondSpot fixings: 2Y vs PS0728 +2..+5bp (25 Aug +7; OK0129 fixes 23-29bp higher), 5Y vs PS0731 +1..+4bp (DS0432 9-11bp higher; no PS1031 fixing),
  10Y vs DS0436 +1..+3bp every C: no roll.
- US C closes (d1 / c_close): 14 Aug 4.17/4.36/4.69; 17 Aug 4.18/4.37/4.72; 18 Aug 4.17/4.37/4.70; 19 Aug 4.16/4.34/4.65; 20 Aug 4.19/4.39/4.70; 21 Aug
  4.24/4.42/4.73; 24 Aug 4.23/4.40/4.70; 25 Aug 4.17/4.34/4.63; 26 Aug 4.21/4.36/4.65; 27 Aug 4.23/4.40/4.68; 28 Aug 4.34/4.48/4.72. (US is later taken from
  the Treasury curve; no US holiday in this set.)

## C. PAP Dzień na FX/FI (last piece on C)
Each quote time was checked against the matching column of the next FX/FI piece (build.py asserts that EUR/PLN, PS0728, PS0731 and DS0436 are identical). Only the
quote tables were used. Benchmarks: 2Y PS0728, 5Y PS0731, 10Y DS0436 in every piece 13 Aug to 1 Sep. Early pieces (quotes before 16:00) are flagged when any of
2Y/5Y/10Y is >= 5bp off the Bloomberg PL C close (April rule): none is.

| C | published | quotes | EURPLN | USDPLN | PS0728 | PS0731 | DS0436 | |
|---|---|---|---|---|---|---|---|---|
| 14.08 | 17:09 | 16:55 | 4.3049 | 3.7179 | 4.35 | 5.24 | 5.82 | |
| 17.08 | 17:05 | 16:55 | 4.3097 | 3.7187 | b.d. | b.d. | b.d. | bond cells "b.d." here and in the 18 Aug 09:53 piece: y2/y5/y10 null, flagged R 18 |
| 18.08 | 17:01 | 16:50 | 4.3238 | 3.7322 | 4.39 | 5.32 | 5.91 | |
| 19.08 | 16:47 | 16:35 | 4.3159 | 3.6977 | 4.36 | 5.30 | 5.89 | |
| 20.08 | 17:02 | 16:45 | 4.3136 | 3.6926 | 4.40 | 5.33 | 5.92 | |
| 21.08 | 17:02 | 16:50 | 4.3114 | 3.6923 | 4.37 | 5.31 | 5.91 | |
| 24.08 | 17:10 | 16:55 | 4.3069 | 3.6922 | 4.34 | 5.32 | 5.91 | |
| 25.08 | 16:50 | 16:40 | 4.3018 | 3.6862 | 4.29 | 5.25 | 5.84 | 6/3/2bp below BBG (BBG 2Y ~3bp high, row note R 26) |
| 26.08 | 17:06 | 16:50 | 4.3047 | 3.6966 | 4.26 | 5.24 | 5.85 | Erste close 98 pips higher (flag R 27) |
| 27.08 | 17:02 | 16:45 | 4.3323 | 3.7177 | 4.34 | 5.30 | 5.92 | |
| 28.08 | 15:27 | 15:17 | 4.3358 | 3.7234 | 4.36 | 5.35 | 5.95 | early; 31 Aug 09:18 prev col "piątek 15:17"; 2/2/3bp, not flagged |
The 18 Aug 09:53 morning piece labels its own column "9:45" (one-digit hour). URLs are in curves.json under pap_close.url.

## Flags (by R)
- 17 Aug: Erste CDS/spread table stale -> cds5y and pl_bund_10y null.
- 18 Aug: PAP afternoon FX/FI bond quotes "b.d." -> pap_close y2/y5/y10 null.
- 19, 20 Aug: none.
- 21 Aug: PAP table HU = 19 Aug close (St Stephen's Day on C).
- 24 Aug: PAP table HU = 19 Aug close (Hungarian bridge rest day on C).
- 25, 26 Aug: none (R 25 HU 1D col and R 26 PL 2Y: row notes).
- 27 Aug: Erste FX fixing "#N/A Stale" -> eurpln_session.fixing null; EUR/PLN close 98 pips above the PAP 16:50 quote (kept).
- 28, 31 Aug: none (R 28 unstamped edition and the US current = 1D: row notes; R 31 early PAP piece: pap_close note).
- Not flagged (notes only): CDS single repeats (R 25, R 27); 26.08 near-flat IRS/FRA block; EUR/PLN 47 pips on 20 Aug; BBG 2Y ~3bp high on 25 Aug.

## Gaps
- IRS 7Y: null for all R (Erste does not publish it).
- cds5y and pl_bund_10y: null in R 2026-08-17 (stale copied table; last valid 50 / 268 from 13 Aug must not be carried).
- pap_close.y2/y5/y10: null in R 2026-08-18 (PAP published no afternoon bond quotes on 17 Aug).
- eurpln_session.fixing: null in R 2026-08-27 (Erste "#N/A Stale"; NBP 165/A 4.3014 exists but was not filled in).
- Not C-dated, labelled and flagged: HU c_close in R 21 and R 24 (19 Aug close). Nothing derived, reconstructed or filled from memory.

## Note for downstream (build_specs)
- No ERSTE special-case entries are needed: every irs_src is the R-dated daily with the table headed C. DERIVED_SPREAD stays empty: the R 17 nulls are real
  gaps; write_facts drops the CDS/spread sentence when either value is null. Do not carry 50 / 268 into R 17.
- No alt pap_table edition and no after_C rows. Live rows (JP/US) are dropped by the builder; US comes from the Treasury curve.
- HU row in R 21 and R 24 = 19 Aug close (holidays); if the report quotes HU, say it is the last close before the Hungarian holidays. R 25's HU 1D change spans
  20-24 Aug.
- Benchmarks for every R: y2 PS0728, y5 PS0731, y10 DS0436; no new line to add to the static bond universe from these tables up to C 28 Aug. PS1031 (new 5Y, first
  offered at the 26 Aug auction per PAP commentary) is not in any quote/fixing table up to 28 Aug: the plfacts/fix agents own it.
- If the report quotes the PAP close for 17 Aug: there is none for bonds (EUR/PLN 4.3097 at 16:55 only); use the Bloomberg PL row (4.41/5.29/5.88).
- Flag strings start with "Erste" or "PAP" ("PAP table ...", "PAP afternoon FX/FI note ...").

## Coordinator mid-run note (checked)
- Issue of 17 Aug (C 14 Aug): Poland-Bund spread repeats the previous issue - confirmed, and the whole CDS/spread table (all CDS values and changes too) is a copy
  of the 13.08 table: pl_bund_10y null + flag, and cds5y null as well (June R 1 Jun precedent for a fully copied table).
- Issues of 21 and 24 Aug: HU spread 0 - confirmed (tables headed 20/08: 0 (-227); 21.08: 0 (-228)); HU not used. PAP table HU rows carried (19.08) in the 21 and
  24 Aug editions, flagged. 21 Aug confirmed as a Hungarian rest day (bridge day, worked off on Sat 8 Aug; published 2026 working-day schedule).
- Issue of 27 Aug: "#N/A Stale" in the fixing column (EUR/PLN and USD/PLN) - confirmed; rate tables fine (change columns chain). Additionally the EUR/PLN close
  4.3145 (= session max) is 98 pips above the PAP 16:50 quote: kept, flagged.
- PS1031: in no PAP FX/FI quote table (through 1 Sep), no Erste bond table (through 1 Sep) and no BondSpot fixing (through 28 Aug); BBG 5Y basis to PS0731
  unchanged through 28 Aug. No benchmark change before or at C 28 Aug.
- BondSpot reference fixings match the files used here: 14 Aug 4.34/5.24/5.81, 20 Aug 4.39/5.33/5.92, 28 Aug 4.36/5.34/5.96 (PS0728/PS0731/DS0436).
