# Working notes: July 2026 curves, part 2 (R 16, 17, 20-24, 27-31 Jul; C 15-17, 20-24, 27-30 Jul)
Output: curves.json in this folder, keyed by R. The schema is the same as 2026-06/research/curves_pap_2.json. scripts/finalize.py checks it against every
June part-2 R (top-level key order with the optional `flags` right after `irs_gap_note`; key order of irs, fra, eur_irs, usd_irs, eurpln_session, irs_src,
pap_table, pap_close and pap_close.bonds; row codes; every row's keys with the optional `note` last; leaf value types): 0 errors (finalize.log).
scripts/schema_check.py checks it more strictly against all 39 June and May R of curves_pap_1/2.json (alt-edition R skipped, as in June): 0 errors (schema.log).
scripts/sim_builder.py replays the PAP part of build_specs_jun.py / build_specs_jul.py (edition pick, live rows dropped, d1 for after_C rows) and asserts that
the values reaching the spec equal c_close (sim_builder.log: OK for all 12 R).
Optional keys used: `flags`, row `note`, `pap_close.note`. No alt edition key: no R edition has a row stamped after C, and no edition falls between C and R.
One shape detail: in R 2026-07-20 the US row is date-stamped (NOT live), so its `d1` is null and `c_close_src` is "current column" (May R 2026-05-25 precedent).
Content-level summary:
- **Benchmarks unchanged: 2Y PS0728, 5Y PS0731, 10Y DS0436 for every C** (PAP FX/FI tables 14 Jul to 3 Aug; Bloomberg PL generics vs BondSpot fixings; Erste
  bond-table labels PS0728 (2L) / PS0731 (5L) / DS0436 (10L) in every daily from 15 Jul). No new 2Y/5Y/10Y line appears anywhere; no switch to OK0129.
  DS0726 (matures 25 Jul) is in none of these tables. `pap_close.bonds` (OK0128/PS0131/DS1035) stays all null; the key set is kept.
- **Erste PL-Bund spread STALE in the tables headed 17/07 and 24/07 -> pl_bund_10y NULL in R 20 and R 27 Jul** (exact copies of the previous column, levels and
  change columns; CDS columns of the same tables updated, so cds5y kept). Both are Friday tables published on Monday, both in the dd/mm/yyyy point format.
- **Erste CDS block identical in the 21.07, 22.07 and 23.07 tables** (R 23, R 24 flagged as possibly stale; values kept).
- **Bloomberg PL 2Y close of 22 Jul (4.44, +16bp) ~8bp out of line** with PAP PS0728 (4.35), the BondSpot fixing (4.34) and IRS 2Y (+9). Flagged R 23 and R 24.
- Holidays: Turkey 15 Jul (TR row = 14 Jul close in R 16, flagged); Japan 20 Jul, Marine Day (R 20 JP row = holiday-morning quote, US row date-stamped 17.07;
  R 21 JP d1 = 17 Jul close carried, flagged). TR 10Y stamped 29.07 in the 31 Jul edition (flagged R 31).
- Two unstamped PAP editions: 17 Jul (07:34) and 24 Jul (07:44). Both follow the June 19/26 Jun pattern (EU/CEE/TR current = C close, US/JP live -> d1),
  verified across editions. Row notes only.
Raw parses: erste_raw_all.json (dailies 15 Jul to 3 Aug), paptab_raw.json (PAP tables 13 Jul to 7 Aug), fx_raw.json (FX/FI pieces 14 Jul to 3 Aug),
xcheck_obs.json (observations per series and date), curves_stage1.json (intermediate). Logs: stale.log, xcheck.log, build.log, finalize.log, schema.log,
sim_builder.log.
Downloads: dl/ids_all.tsv (July + August ids from SP/dl/erste_archiwum.html, groups 07-2026 and 08-2026) and dl/ids.tsv (15 Jul to 3 Aug), dl/erste (PDFs +
pdftotext -layout), dl/si/tab (PAP tables; x*.html = 404 pages), dl/si/fx (FX/FI pieces + fx_slugs.txt), dl/si/list (listing pages 222-258, re/ = refetch of
229-231 and 249-251, all_links.json), dl/nbp (NBP table A EUR 14-31 Jul).
Scripts (copied from SP/agent_jun_curves2/scripts and adapted; sim_builder.py from agent_jun_curves1): erste.py, stale.py, paptab.py (unchanged),
xcheck.py (date-stamped JP/US rows now count as closes, label 'curD'), fxparse.py (unchanged), build.py (July R/C list; date-stamped JP/US rows not live;
clock stamps later than the publication time left for a special note; previous-session column matched by values when its time label differs), finalize.py
(July notes and flags, stale-spread nulls with asserts, schema check), schema_check.py, sim_builder.py.
Run: `python3 -I scripts/erste.py dl/erste erste_raw_all.json; python3 -I scripts/stale.py erste_raw_all.json; python3 -I scripts/paptab.py dl/si/tab
paptab_raw.json; python3 -I scripts/xcheck.py paptab_raw.json xcheck_obs.json; python3 -I scripts/fxparse.py dl/si/fx fx_raw.json; python3 -I scripts/build.py <W>;
python3 -I scripts/finalize.py <W> <June curves_pap_2.json>; python3 -I scripts/schema_check.py curves.json <June/May curves_pap_1/2.json>;
python3 -I scripts/sim_builder.py curves.json`.
Renders: render/p2_20260717-2.png, p2_20260720-2.png, p2_20260727-2.png (page 2). FX, IRS PL/US/EZ, WIBOR, FRA, CDS/spread and bond tables match the parse,
including the copied spread column (PL 242 (3) / 266 (13)) next to the updated CDS column (HU 68 / 66).

## Sources / access (all fetched 7 Dec 2026, HTTP 200 unless noted)
- Erste archive: the copy already downloaded to SP/dl/erste_archiwum.html (ids from data-item-group-id/data-item-id + "Data publikacji"; issue titles not used).
  Ids by publication date: 15-07 169583 (chain base, C 14 Jul), 16-07 169589, 17-07 169597, 20-07 169604, 21-07 169609, 22-07 169611, 23-07 169613,
  24-07 169614, 27-07 169616, 28-07 169619, 29-07 169620, 30-07 169635, 31-07 169642 (03-08 169645: a cross-check of the 30/07 -> 31.07 change columns only).
  **A daily exists for every R.** Fetched with https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (curl -L); irs_src.url carries the
  archive's time<YYYYMMDDhhmmss> form. All PDFs are 4 pages with Erste Bank Polska branding. Only the page-2 tables were read.
- PDF CreationDate (UTC) / URL upload stamp (CEST), all on the morning of R: 16 Jul 06:29:59Z / 08:57:41; 17 Jul 06:28:00Z / 08:41:27; 20 Jul 07:08:06Z /
  09:08:57; 21 Jul 06:57:42Z / 08:58:06; 22 Jul 06:56:20Z / 09:09:08; 23 Jul 06:54:49Z / 09:03:14; 24 Jul 07:03:13Z / 09:03:38; 27 Jul 06:41:28Z / 08:52:30;
  28 Jul 06:41:10Z / 08:52:52; 29 Jul 06:30:15Z / 08:47:36; 30 Jul 06:39:27Z / 09:33:09; 31 Jul 06:23:07Z / 09:42:56 (base 15 Jul 06:41:10Z / 08:44:41).
  Several uploads fall a few minutes after 09:00 (30/31 Jul ~09:35-09:45), but every PDF was created before 09:10 CEST on R; as in June (3 Jun 09:21),
  not flagged.
- Header formats: dd.mm.yyyy with decimal commas in the 15, 16, 17, 21, 22, 23, 24, 28 Jul and 3 Aug dailies (headed 14.07-16.07, 20.07-23.07, 27.07, 31.07);
  dd/mm/yyyy with decimal points in the 20, 27, 29, 30, 31 Jul dailies (headed 17/07, 24/07, 28/07, 29/07, 30/07). The bid footnote "Informacje odnoszą się do
  stawek kupna na rynku międzybankowym na koniec dnia" and "Źródło: LSEG, Datastream" appear in every daily (the check ignores whitespace).
- EUR/PLN fixing in the Erste FX block = NBP table A of C for every C (135/A 4.3275 on 15 Jul ... 146/A 4.3097 on 30 Jul; api.nbp.pl, fetched today, C-dated).
- strefainwestorow listing (https://strefainwestorow.pl/wiadomosci?page=N, 7 Dec 2026). Probes: p.230 = 30 Jul, p.250 = 16 Jul. Dates by page: 14 Jul =
  p.253-255; 15 Jul = 251-253; 16 Jul = 249-251; 17 Jul = 247-249; 20 Jul = 245-247; 21 Jul = 243-245; 22 Jul = 241-243; 23 Jul = 239-241; 24 Jul = 237-239;
  27 Jul = 235-237; 28 Jul = 233-235; 29 Jul = 231-233; 30 Jul = 228-231; 31 Jul = 225-228; 3 Aug = 224-225. Pages 222-258 fetched in ascending order
  (one connection reset, retried by curl); the probe pages and their neighbours (229-231, 249-251) refetched afterwards and merged, so there is no gap.
- PAP table URL /wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw-tabela. Editions exist for every weekday from 13 Jul to 7 Aug. 18, 19, 25, 26 Jul and
  1, 2 Aug return 404 (no weekend editions). 30 Jul failed once (connection reset) and returned 200 on curl's retry.
- FX/FI pieces: two per C for every C. The 29 Jul 08:52 morning piece has no quote table (no other 29 Jul piece missing). The 28 Jul 16:40 piece failed once
  (connection reset) and returned 200 on curl's retry. Slugs in dl/si/fx/fx_slugs.txt.
  Only the quote tables (and the '*' footnotes under them) were used; no commentary.
- BondSpot fixing yields (PS0728, OK0129, PS0731, DS0432, DS0436, ...) come from the coordinator's SP/jul/raw/bondspot_YYYYMMDD.json. They are C-dated values,
  used only to identify which bond a generic or table row tracks.

## A. Erste tables (main values in curves.json)
- For all 12 R the R-dated daily exists, and both its "Rynek stopy procentowej" header and its FX "Poprzednia sesja" header equal C. All values are direct
  reads; nothing is derived or reconstructed. Two values are nulled (stale spread, R 20 and R 27).
- IRS 7Y is not in the table (tenors 1,2,3,4,5,8,10), so it is null and `irs_gap_note` is set for every R.
- **Chain base (15 Jul daily, headed 14.07) and change columns** (stale.log). For every transition 14.07 -> 15.07 -> 16.07 -> 17/07 -> 20.07 -> ... -> 30/07
  (-> 31.07 control), the IRS (PL/US/EZ), FRA, WIBOR and FX blocks match the day-on-day level differences within +-1bp, and none is an exact copy.
  Misses: the CDS change column (always 0; FR 13 -> 15 on 15.07, HU 66 -> 68 on 17/07), unreliable as before; the spread column at 16.07 -> 17/07 and
  23.07 -> 24/07 (copies, below) and 17/07 -> 20.07 and 24/07 -> 27.07 (changes measured against the unprinted true levels, below); the 10L at 27.07 -> 28/07
  (5.63 -> 5.71 = +8 vs printed +6; bond table not used).
- **R 2026-07-20 (C 17 Jul): PL-Bund spread STALE -> pl_bund_10y NULL, flagged.** The spread column of the table headed 17/07 (PL 242 (+3), FR 79 (+1), HU 232
  (+4), ES 46 (0), IT 81 (+2), PT 36 (0), IE 16 (-1)) is identical to the 16.07 column, while PL IRS moved +5..+7bp, FRA +2..+8, the Erste 10L +4 (5.55 -> 5.59)
  and the BBG PL10Y-DE10Y gap +4 (240 -> 244). The CDS column updated (HU 66 -> 68, DE 4 -> 3): cds5y 51 kept. Last valid print 242 (16 Jul).
  [Post-R: the 20.07 PL change -1 to 246 implies a 17 Jul level of ~247, 3bp above the BBG gap, the usual basis.]
- **R 2026-07-27 (C 24 Jul): PL-Bund spread STALE -> pl_bund_10y NULL, flagged.** The 24/07 spread column (PL 266 (+13), FR 82 (+2), HU 246 (+12), ES 48 (+1),
  IT 86 (+3), PT 39 (+2), IE 17 (0)) is identical to the 23.07 column while PL IRS fell 7-12bp, the 10L -8 (5.87 -> 5.79) and the BBG gap -6 (265 -> 259). The CDS
  column updated (HU 67 -> 66, IE 8 -> 9): cds5y 52 kept. The 23 Jul print 266 must not be carried. [Post-R: the 27.07 PL change -11 to 251 implies a 24 Jul
  level of ~262, 3bp above the BBG gap.]
- **CDS block:** identical 15.07 -> 16.07 (single repeat, R 17; not flagged, as the single repeats in June) and **21.07 -> 22.07 -> 23.07** (all eight countries,
  through the 23 Jul sell-off: PL IRS +15..+22bp, spread +13): flagged in R 23 (possibly stale) and R 24 (third daily in a row). Values kept (52). Outside the set:
  30/07 -> 31.07 identical.
- **Erste PL-Bund spread vs BBG PL10Y-DE10Y gap** (Erste/BBG): [14.07 239/232, base daily]; 15.07 239/236; 16.07 242/240; **17/07 242 (copy)/244**; 20.07 246/244;
  21.07 250/248; 22.07 253/253; 23.07 266/265; **24/07 266 (copy)/259**; 27.07 251/249; 28/07 260/259; 29/07 265/262; 30/07 262/260 [31.07 258/255].
  Apart from the two copies, Erste sits 0-3bp above the BBG gap every day (the usual basis); the Bund leg implied by Erste (10L minus spread) is within 1bp of the
  BBG DE 10Y (e.g. 22.07 3.18/3.17, 30/07 3.17/3.16). The FR/IT/PT/ES/IE spreads are within 0-3bp of their BBG equivalents. No Bund-leg distortion as in June.
  [Base daily only, C 14 Jul (part 1): 239 vs 232, +7bp, implied Bund 3.07 vs BBG 3.11; not in this set.]
- EUR/PLN close, Erste vs the PAP last quote: 15.07 4.3190/4.3217 (17:48); 16.07 4.3305/4.3329 (15:57); 17/07 4.3383/4.3456 (14:55, early); 20.07 4.3356/4.3309
  (15:10, early); 21.07 4.3265/4.3299 (16:40); 22.07 4.3280/4.3274 (16:45); 23.07 4.3322/4.3323 (17:00); 24/07 4.3144/4.3147 (17:00); 27.07 4.3212/4.3217 (17:16);
  28/07 4.3221/4.3272 (16:25); 29/07 4.3271/4.3298 (16:55); 30/07 4.3045/4.3066 (17:00). Within 27 pips for quotes at or after 16:45; 24-73 pips for the
  earlier quotes (15:57 24, 16:40 34, 15:10 47, 16:25 51, 14:55 73), and every PAP quote lies inside Erste's session min-max. OK; eurpln_close is Erste's.
- Erste bond table (not requested, not used):
  - Labels PS0728 (2L), PS0731 (5L), DS0436 (10L) in every daily from 15 Jul (the 1 Jul daily, seen in the June download, still had WS0428/PS0731/DS1035).
  - **'2L' outlier on 21.07: 4.42 (+21)** while BBG PL 2Y 4.28 (+5), PAP PS0728 4.26 (16:40), BondSpot PS0728 fixing 4.26 (OK0129 4.37), IRS 2Y +7. Next day 4.42
    (-1). Otherwise the 2L runs within -3..+1bp of the BBG 2Y generic (= PS0728; mostly 1-3bp below) every day; it is PS0728 (24/07: 4.46 vs fixings PS0728 4.46 / OK0129 4.61).
  - '10L' (DS0436) runs 0-3bp above the BBG 10Y; 28/07 chain break of 2bp (above).
  - '5L' PS0731 runs 9-12bp above PAP PS0731 every day, as in May/June.

## B. PAP/Bloomberg tables
- Columns: current, 1D, 5D, 1M, 3M, 12M (arrays in that order; HU uses 3Y). R editions: 16 Jul (06:34), 17 (07:34, unstamped), 20 (06:34), 21 (06:35),
  22 (06:34), 23 (06:34), 24 (07:44, unstamped), 27 (06:37), 28 (06:39), 29 (06:35), 30 (06:32), 31 (06:43).
- Stamped editions: all EU/CEE/TR rows stamped exactly C, except TR in the 16 Jul edition (14.07) and TR 10Y in the 31 Jul edition (29.07), below. JP/US are
  clock-stamped 06:29-06:40 on the morning of R (live, d1 used), stored as lists where tenors differ (21 Jul US, 22 Jul JP/US, 27 Jul JP/US, 31 Jul JP).
  Exceptions in the 20 Jul edition (below). No row is stamped after C (after_C false everywhere) and none is intraday on C.
- **16 Jul edition (C 15 Jul, Turkish holiday, Democracy and National Unity Day):** TR stamped 14.07.2026, row identical to the 15 Jul edition's TR row:
  c_close = 14 Jul close 37.69/35.44/31.85. Flagged (R 16).
- **17 Jul edition (07:34, unstamped):** EU/CEE/TR current = 16 Jul close (20 Jul edition 1D col, 24 Jul edition 5D col). JP live (14:34 JST; current differs
  from 1D; 1D = 16 Jul close, 5D = 10 Jul close). US live (1D = 16 Jul close, 5D = 10 Jul close; the 9 Jul close differs). Row notes, no flag.
- **20 Jul edition (C 17 Jul; R = Marine Day in Japan):** US stamped **17.07.2026** (date stamp, NOT live): current col 4.18/4.28/4.55 = 17 Jul close (24 Jul
  edition 5D col), 1D = 16 Jul close: live false, d1 null, c_close = current col (May R 25 May precedent). JP stamped **10:30:00**, later than the 06:34
  publication time (so not a morning-of-R time), current col = 1D col = 17 Jul close (24 Jul edition 5D col), 5D = 13 Jul close: a holiday-morning quote with no
  JGB trading; treated as live with d1 = C close (June R 19 US precedent). Row notes, no flag (c_close is C-dated for both).
- **21 Jul edition (C 20 Jul = Marine Day):** JP live (06:33), d1 = 1.44/1.92/2.70 = the 17 Jul close carried (20 Jul edition 1D/current cols, 24 Jul edition
  5D col): not C-dated. Flagged (R 21). US d1 = 20 Jul close.
- **22 Jul Bloomberg PL 2Y close 4.44 (+16bp):** PAP FX/FI PS0728 4.35 at 16:45 (+9), BondSpot PS0728 fixing 4.34 (+8), Erste IRS 2Y +9; BBG 2Y minus IRS 2Y
  30bp vs 22-27bp on 15-21 Jul; BBG 5Y/10Y in line (+12/+6 vs PAP +10/+4, IRS +9/+7). Only the Erste 2L agrees (4.42), but that row already printed 4.42 on 21 Jul
  (outlier). No switch to OK0129 (fixing 4.47) is indicated: up to 21 Jul the generic sits 2-3bp above PAP PS0728 and 2-4bp above the fixing [Post-R: from 23 Jul
  back within 1-7bp of PS0728]. The series is internally consistent across editions (23 Jul current, 24 Jul 1D, 30 Jul 5D all 4.44). Flagged R 23 (level) and
  R 24 (1D col, so the +13bp 2Y change on 23 Jul understates PAP +20 / IRS +21). Row notes in both.
- **24 Jul edition (07:44, unstamped):** EU/CEE/TR current = 23 Jul close (27 Jul edition 1D col, 31 Jul edition 5D col). JP live (14:44 JST; 1D = 23 Jul close,
  5D = 17 Jul close), US live (1D = 23 Jul close, 5D = 17 Jul close = the 20 Jul edition current col). Row notes, no flag.
- **31 Jul edition: TR 10Y stamped 29.07.2026** (2Y/5Y 30.07). The tenor is identical to the 30 Jul edition's (32.30 = 29 Jul close). c_close 10Y = the 29 Jul close.
  Flagged (R 31). (The builder's row_stamps uses stamp[0] for list stamps, so it labels TR "30.07", same limitation as June R 23.)
- Identical consecutive rows (13 Jul to 7 Aug editions): TR 15 -> 16 Jul (holiday, above); TR 10Y 30 -> 31 Jul (above); US 10Y 17 -> 20 Jul (the 17 Jul live
  morning 10Y equals the 17 Jul close and the 16 Jul close; coincidence, other tenors differ). No stale edition.
- Cross-check (scripts/xcheck.py, editions 13 Jul to 7 Aug; as-of model: 1D = previous weekday of the row date, 5D = row date - 7; unstamped editions dated
  EU/CEE/TR = previous weekday, JP/US = edition date; date-stamped JP/US rows count as closes): **0 conflicts** across all 39 series. Every C in scope has at least
  2 close observations for every series. build.py asserts every row's c_close against this consensus.
- BBG PL generic vs PAP last quote (2Y/5Y/10Y): 15.07 4.16/4.87/5.48 vs 4.13/4.86/5.47; 16.07 4.18/4.92/5.53 vs 4.16/4.91/5.52 (15:57); 17.07 4.20/4.96/5.57 vs
  4.17/4.93/5.53 (14:55); 20.07 4.23/4.99/5.59 vs 4.20/4.96/5.57 (15:10); 21.07 4.28/5.06/5.64 vs 4.26/5.04/5.64; **22.07 4.44/5.18/5.70 vs 4.35/5.14/5.68**;
  23.07 4.57/5.34/5.85 vs 4.55/5.32/5.84; 24.07 4.47/5.26/5.76 vs 4.46/5.25/5.76; 27.07 4.34/5.13/5.62 vs 4.33/5.12/5.61; 28.07 4.40/5.20/5.69 vs 4.35/5.16/5.66
  (16:25; later starred 28 Jul quotes 4.37/5.18/5.68); 29.07 4.48/5.28/5.78 vs 4.45/5.27/5.77; 30.07 4.37/5.21/5.76 vs 4.36/5.19/5.75.
  BBG 5Y vs BondSpot PS0731 fixing +1..+6bp and BBG 10Y vs DS0436 fixing 0..+3bp every C: no 5Y/10Y roll (DS0432, the next 5Y-area line, fixes 6-9bp higher).
- US C closes (d1 / c_close): 15 Jul 4.13/4.26/4.55; 16 Jul 4.14/4.27/4.55; 17 Jul 4.18/4.28/4.55 (date-stamped current col); 20 Jul 4.21/4.32/4.59; 21 Jul
  4.26/4.37/4.63; 22 Jul 4.30/4.40/4.65; 23 Jul 4.35/4.45/4.69; 24 Jul 4.33/4.43/4.68; 27 Jul 4.32/4.40/4.65; 28 Jul 4.29/4.37/4.61; 29 Jul 4.27/4.41/4.68;
  30 Jul 4.25/4.39/4.67. (US is later taken from the Treasury curve; no US holiday in this set.)

## C. PAP Dzień na FX/FI (last piece on C)
Each quote time was checked against the matching column of the next FX/FI piece (build.py asserts that EUR/PLN, PS0728, PS0731 and DS0436 are identical). Only the
quote tables were used. Benchmarks: 2Y PS0728, 5Y PS0731, 10Y DS0436 for every C (also in the 31 Jul and 3 Aug pieces). Early pieces (quotes before 16:00) are
flagged when any of 2Y/5Y/10Y is >= 5bp off the Bloomberg PL C close (April rule): none is.

| C | published | quotes | EURPLN | USDPLN | PS0728 | PS0731 | DS0436 | |
|---|---|---|---|---|---|---|---|---|
| 15.07 | 18:02 | 17:48 | 4.3217 | 3.7793 | 4.13 | 4.86 | 5.47 | 08:51 piece's bonds are 14 Jul quotes ("* notowanie z 14.07.") |
| 16.07 | 16:04 | 15:57 | 4.3329 | 3.7836 | 4.16 | 4.91 | 5.52 | early by 3 min; 2/1/1bp vs BBG, not flagged |
| 17.07 | 15:00 | 14:55 | 4.3456 | 3.8024 | 4.17 | 4.93 | 5.53 | early; 20 Jul 09:18 prev col "piątek 14:55"; 3/3/4bp, not flagged |
| 20.07 | 15:22 | 15:10 | 4.3309 | 3.7927 | 4.20 | 4.96 | 5.57 | early; 21 Jul 09:44 prev col "pon. 15:10"; 3/3/2bp, not flagged |
| 21.07 | 16:53 | 16:40 | 4.3299 | 3.7958 | 4.26 | 5.04 | 5.64 | |
| 22.07 | 16:54 | 16:45 | 4.3274 | 3.7922 | 4.35 | 5.14 | 5.68 | 9/4/2bp below BBG (BBG 2Y suspect, flag R 23) |
| 23.07 | 17:12 | 17:00 | 4.3323 | 3.8091 | 4.55 | 5.32 | 5.84 | |
| 24.07 | 17:13 | 17:00 | 4.3147 | 3.7919 | 4.46 | 5.25 | 5.76 | |
| 27.07 | 17:27 | 17:16 | 4.3217 | 3.8001 | 4.33 | 5.12 | 5.61 | |
| 28.07 | 16:40 | 16:25 | 4.3272 | 3.8038 | 4.35 | 5.16 | 5.66 | next piece with a table (29 Jul 17:17) prints these quotes as "wt. 16:30"; 5/4/3bp below BBG, not early, not flagged |
| 29.07 | 17:17 | 16:55 | 4.3298 | 3.8039 | 4.45 | 5.27 | 5.77 | 08:52 morning piece has no quote table |
| 30.07 | 17:13 | 17:00 | 4.3066 | 3.7443 | 4.36 | 5.19 | 5.75 | |
The '*' marks in morning pieces mean "notowania z <previous day>" (bond quotes carried from the previous session). URLs are in curves.json under pap_close.url.

## Flags (by R)
- 16 Jul: PAP table TR = 14 Jul close (Turkish holiday on C).
- 17 Jul: none (unstamped edition, row notes; Erste CDS single repeat, note only).
- 20 Jul: Erste spread stale -> pl_bund_10y null. (US date-stamped and JP holiday-morning rows: row notes only.)
- 21 Jul: PAP table JP d1 = 17 Jul close (Marine Day on C).
- 22 Jul: none.
- 23 Jul: PAP table / PAP close note: BBG PL 2Y close 4.44 ~8bp out of line; Erste CDS block unchanged (2nd daily).
- 24 Jul: Erste CDS possibly stale (3rd identical daily); PAP table PL 2Y 1D col (22 Jul value) understates the 23 Jul 2Y move.
- 27 Jul: Erste spread stale -> pl_bund_10y null.
- 28, 29, 30 Jul: none. 31 Jul: PAP table TR 10Y stamped 29.07.
- Not flagged (notes only): Erste 2L outlier on 21.07 and 10L chain break on 28/07 (bond table not used); unstamped PAP editions; early PAP pieces within 4bp;
  the 28 Jul 16:25 piece 5bp off BBG (not early); EUR/PLN gaps of 24-73 pips vs PAP quotes taken before 16:45.

## Gaps
- IRS 7Y: null for all R (Erste does not publish it).
- pl_bund_10y: null in R 2026-07-20 and R 2026-07-27 (stale copied spread column). Nothing else null; nothing derived, reconstructed or filled from memory.
- Not C-dated, labelled and flagged: TR c_close in R 16 (14 Jul close); JP d1 in R 21 (17 Jul close); TR 10Y c_close in R 31 (29 Jul close).
- Possibly stale: cds5y 52 in R 23 and R 24 (kept, flagged). Suspect level: BBG PL 2Y of 22 Jul (R 23 current col, R 24 1D col).
- The PAP close for 17 and 20 Jul exists only as early quotes (14:55, 15:10), within 2-4bp of BBG.

## Note for downstream (build_specs)
- No ERSTE special-case entries are needed: every irs_src is the R-dated daily with the table headed C. DERIVED_SPREAD stays empty: the R 20 and R 27 nulls are
  real gaps; write_facts drops the CDS/spread sentence when either value is null. Do not carry 242 (R 20) or 266 (R 27).
- No alt pap_table edition and no after_C rows. Live rows (JP/US) are dropped by the builder; the non-live US row of R 20 is skipped too (US not in PLN), and US
  comes from the Treasury curve (17 Jul exists).
- If the report quotes the PL 2Y Bloomberg level or change: R 23 (4.44, +16bp) is suspect by ~8bp (PAP PS0728 4.35, pap_close.y2); R 24's 2Y 1D change
  (+13bp) understates the 23 Jul move (PAP +20bp). 5Y/10Y are fine.
- Benchmarks for every R: y2 PS0728, y5 PS0731, y10 DS0436; no new line to add to the static bond universe from these tables.
- Flag strings start with "Erste" or "PAP table" (R 23's first flag starts "PAP table / PAP close note").

## Coordinator mid-run note (checked)
- Erste issues of 20 and 27 Jul: Poland-Bund spread row stale - confirmed (whole spread column of the tables headed 17/07 and 24/07 copied, levels and change
  columns; CDS columns updated). pl_bund_10y null + flag in R 20 and R 27; cds5y kept.
- Issue of 29 Jul: DS0436 2bp chain break - confirmed (10L 5.63 -> 5.71 = +8 vs printed +6). Bond table not used; no effect on curves.json.
- Bond-row label switch (WS0428/DS1035 -> PS0728/DS0436 from the 3 Jul issue): the 1 Jul issue (June download) still shows WS0428/PS0731/DS1035 and every issue
  from 15 Jul shows PS0728/PS0731/DS0436; the exact switch date (3 Jul) lies in part 1 and was not re-checked here. Benchmarks 2Y PS0728, 5Y PS0731, 10Y DS0436
  confirmed for this set.
