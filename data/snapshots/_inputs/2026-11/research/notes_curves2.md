# Working notes: November 2026 curves, part 2 (R 17-20, 23-27, 30 Nov; C 16-20, 23-27 Nov)
Output: curves.json in this folder, keyed by R. The schema is the same as 2026-09/research/curves_pap_2.json. scripts/schema_check.py checks top-level key order
(optional `flags` right after `irs_gap_note`), the key order of every dict (irs, fra, eur_irs, usd_irs, eurpln_session, irs_src, pap_table, rows with the optional
`note` last, pap_close, pap_close.bonds), row codes/order and every leaf type (schema.log): **(A) vs the 11 September part-2 R: 0 errors, 0 notices; (B) vs
September part 1+2: 0/0; (C) vs all May-Sep R of curves_pap_1/2.json (107 R): 0/0.** Template paths absent here: only the after_C `d1` dicts and list-valued
stamps (no after_C row, no stamped row in this set). build.py asserts every value it writes (529 checks, build.log). scripts/sim_builder.py replays the PAP part and
the pass-through part of build_specs_sep.py and of SP/nov/tools/build_specs_nov.py (edition pick, live rows dropped, after_C d1 path, row stamps incl. the
per-tenor stamp variant, US from the Treasury curve of the coordinator's SP/nov/raw/core_C.json, irs/fra/cds5y/pl_bund_10y/pap_close types): OK for all 10 R,
11 PLN rows each = c_close, 220 rows (sim_builder.log). Optional keys used: `flags` (8 R), row `note`, `pap_close.note`. No alt-edition key.
Content-level summary:
- **Erste: every R has its own R-dated daily with FX and interest-rate tables headed C; the change-column chain is clean** (16 Nov daily headed 13/11 as base,
  1-2 Dec dailies as control). Nothing reprinted, nothing derived, nothing nulled except IRS 7Y (not published). No ERSTE special case, no DERIVED_SPREAD.
- **Holidays**: Czech 17 Nov (R 18: PAP CZ row = Bloomberg holiday prints, flagged); Japanese 23 Nov (R 24: PAP JP d1 = 20 Nov close carried, flagged); **US
  Thanksgiving 26 Nov (R 27: PAP US d1 = 25 Nov close carried, flagged; Erste US IRS block = holiday quotes, flagged; Treasury curve has no 26 Nov print, the
  builder takes 25 Nov)**; Veterans Day 11 Nov (R 18 US 5D col only, row note).
- **Erste US IRS block of 19/11 (R 20) not updated** (change column 0 in every tenor while UST fell 3-4bp; flagged; usd_irs is not used downstream).
- **PAP tables: every edition 9 Nov - 7 Dec is unstamped** (no stamp column; header = edition date). Rows were dated with the as-of model of the September notes
  and confirmed against the 1D col of the next edition and the 5D col of the edition a week later (build.py asserts each C close). **25 Nov edition: JP and US rows
  as of 24 Nov, US = intraday 24 Nov snapshot (flagged)**; 23 Nov edition US row = 20 Nov close (not live; note).
- **Benchmarks: 2Y = OK0129 everywhere.** PAP FX/FI switched PS0728 -> OK0129 in the 28 Oct 09:28 piece ("OK0129*", footnote "*zmiana benchmarku"); the Bloomberg
  PL 2Y generic switched between 27 and 30 Oct (30 Nov edition 1M col 4.69 = 27 Oct close vs 1 Dec edition 1M col 5.03 = 30 Oct close; BBG - OK0129 fixing
  +2..+8bp vs PS0728 fixing +30..+46bp). 5Y PS1031 (since 14 Sep), 10Y DS0436, unchanged. **Erste relabels its bond rows 2L PS0728 -> OK0129 and 5L PS0731 ->
  PS1031 in the 25 Nov daily (24.11 table)**; its 2L/5L levels tracked OK0129/PS1031 before the relabel too (not used).
- **Late Erste uploads on 7 R** (18, 19, 20, 23, 25, 26, 27 Nov: URL stamps 09:01:04-09:16:23 CET; on 19 and 20 Nov the PDF itself was created after 09:00).
  Flagged as the task asks; values used as usual (June-September precedent).
- WZ1126 (matures 25 Nov) is not in any of these tables: no effect here (floater reset belongs to the fixings/facts side).
Raw parses: erste_raw_all.json (dailies 16 Nov - 2 Dec), paptab_raw.json (PAP tables 9 Nov - 7 Dec), fx_raw.json (FX/FI pieces 13 Nov - 2 Dec), fx_oct_raw.json
(late Oct - early Nov pieces, only to date the OK0129 switch), xcheck_obs.json (observations per series and date). Logs: erste_parse.log, stale.log,
paptab_parse.log, xcheck.log, fxparse.log, spreadcheck.log, build.log, schema.log, sim_builder.log.
Downloads: dl/erste_archiwum.html (own copy: SP/dl/erste_archiwum.html is a CloudFront 504 page), dl/ids_all.tsv (groups 11-2026 and 12-2026), dl/ids_fetch.tsv
(16 Nov - 2 Dec), dl/erste (13 PDFs + pdftotext -layout, fetch.log), dl/si/tab (PAP tables, every calendar day 9 Nov - 7 Dec; x*.html = 404 weekend pages),
dl/si/list (listing pages 5-56, probe/ p20/p40/p60, all_links.txt, fetch.log), dl/si/list2 (pages 57-92, late October, fx_slugs.txt), dl/si/fx (29 FX/FI pieces
13 Nov - 2 Dec, fx_slugs.txt, fetch.log), dl/si/fx_oct (23 pieces 26 Oct - 10 Nov), dl/nbp (NBP table A EUR/USD 13 Nov - 1 Dec), dl/ust/ust_202611.csv (US
Treasury par curve, November; only rows dated <= C are used for each R).
Scripts (all rebuilt; the earlier parsers are gone): ids.py, erste.py, stale.py, paptab.py, xcheck.py (as-of model with three per-edition overrides, see B),
fxparse.py, spreadcheck.py, build.py (writes curves.json, asserts, flags and notes), schema_check.py, sim_builder.py, fetch_erste.sh, fetch_tab.sh, fetch_list.sh,
fetch_fx.sh.
Run (W = this folder): `python3 -I scripts/ids.py dl/erste_archiwum.html 11-2026,12-2026 > dl/ids_all.tsv; scripts/fetch_erste.sh dl/ids_fetch.tsv dl/erste;
scripts/fetch_tab.sh 2026-11-09 2026-12-07 dl/si/tab; scripts/fetch_list.sh 5 56 dl/si/list; scripts/fetch_fx.sh dl/si/fx/fx_slugs.txt dl/si/fx;
python3 -I scripts/erste.py dl/erste erste_raw_all.json > erste_parse.log; python3 -I scripts/stale.py erste_raw_all.json > stale.log; python3 -I
scripts/paptab.py dl/si/tab paptab_raw.json > paptab_parse.log; python3 -I scripts/xcheck.py paptab_raw.json xcheck_obs.json > xcheck.log; python3 -I
scripts/fxparse.py dl/si/fx fx_raw.json > fxparse.log; python3 -I scripts/spreadcheck.py $W SP/raw > spreadcheck.log; python3 -I scripts/build.py $W SP/raw
(writes curves.json, build.log); python3 -I scripts/schema_check.py curves.json <templates> > schema.log; python3 -I scripts/sim_builder.py curves.json
dl/ust/ust_202611.csv SP/nov/raw > sim_builder.log`. Rerun offline from the downloads on 7 Dec: every output byte-identical.
Renders: render/p2_20261120-2.png (20 Nov daily page 2: US IRS change column all zero), render/p2_20261127-2.png (27 Nov daily page 2: Thanksgiving US block).

## Sources / access (all fetched 7 Dec 2026, HTTP 200 unless noted)
- Erste archive: dl/erste_archiwum.html (ids from data-item-group-id/data-item-id + "Data publikacji"). Ids: 16-11 169893 (chain base, C 13 Nov), 17-11 169896,
  18-11 169899, 19-11 169900, 20-11 169907, 23-11 169913, 24-11 169918, 25-11 169921, 26-11 169923, 27-11 169924, 30-11 169926 (01-12 169931 and 02-12 169932:
  control of the change columns only). One daily per R date; no unlisted id was needed. Fetched with https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL
  (curl -L, browser UA); irs_src.url carries the archive's time<YYYYMMDDhhmmss> form. All PDFs are 4 pages, "Erste Bank Polska". Only page-2 tables were read.
- URL upload stamp / PDF CreationDate (CET = UTC+1): 17 Nov 08:54:44 / 08:46:05; **18 Nov 09:02:02 / 08:50:27; 19 Nov 09:03:38 / 09:03:05; 20 Nov 09:16:23 /
  09:01:37; 23 Nov 09:01:04 / 08:53:03**; 24 Nov 08:36:25 / 08:18:53; **25 Nov 09:06:14 / 08:57:41; 26 Nov 09:01:26 / 08:42:57; 27 Nov 09:05:12 / 08:56:04**;
  30 Nov 08:56:43 / 08:55:36 (base 16 Nov 09:07:36 / 09:06:42; control 1 Dec 08:45:29, 2 Dec 08:45:56). Bold = after the 09:00 open of R: irs_src.upload carries
  "(late: N min after the 09:00 open of R; PDF created HH:MM:SS CET)" and a flag (values used).
- Header formats: dd/mm/yyyy with decimal points in the dailies of 16-20 Nov and 30 Nov - 2 Dec; dd.mm.yyyy with decimal commas in those of 23-27 Nov. The bid
  footnote ("Informacje odnoszą się do stawek kupna na rynku międzybankowym na koniec dnia") and "Źródło: LSEG, Datastream" appear in every daily; all in Polish.
- EUR/PLN and USD/PLN fixing in the Erste FX block = NBP table A of C for every C (222/A 4.4048 on 16 Nov ... 231/A 4.4673 on 27 Nov; api.nbp.pl, C-dated).
  Every PAP last quote lies inside Erste's session min-max (asserted).
- strefainwestorow listing (https://strefainwestorow.pl/wiadomosci?page=N, 7 Dec 2026). Probes: p.20 = 27 Nov, p.40 = 19 Nov, p.60 = 9 Nov. Dates by page:
  13 Nov = 51-54; 16 Nov = 48-51; 17 Nov = 45-48; 18 Nov = 41-45; 19 Nov = 37-41; 20 Nov = 34-37; 21-22 Nov = 33-34; 23 Nov = 31-33; 24 Nov = 28-31;
  25 Nov = 25-28; 26 Nov = 21-25; 27 Nov = 18-21; 28-29 Nov = 18; 30 Nov = 14-18; 1 Dec = 11-14; 2 Dec = 8-11. Pages fetched in ascending order (a shift can only
  duplicate items); a few connection resets, retried by curl (all 200). Pages 57-92 (dl/si/list2) only to find the late-October FX/FI pieces.
- PAP table URL /wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw-tabela. An edition exists for every weekday 9 Nov - 7 Dec (also 11 Nov, Polish
  holiday); weekend dates 404. No weekend items of that kind in the listing.
- FX/FI pieces ("Dzień na FX/FI"): two per C (for C 16-27 Nov: morning 09:13-09:45, afternoon 16:48-17:30), all 200; on 27 Nov the afternoon piece also appears under a second URL
  (17:55, identical table). Slugs in dl/si/fx/fx_slugs.txt. Only the quote tables were used; commentary was not read for any value.
- BondSpot fixing yields (PS0728, OK0129, PS0731, PS1031, DS0436) from the coordinator's SP/raw/bondspot_YYYYMMDD.json (C-dated); US Treasury par curve from
  dl/ust (cross-checked equal to SP/nov/raw/core_C.json for every C).

## A. Erste tables (main values in curves.json)
- For all 10 R the R-dated daily exists and both its "Rynek stopy procentowej" header and its FX header equal C: direct reads.
- IRS 7Y is not in the table (tenors 1,2,3,4,5,8,10): null, `irs_gap_note` set for every R.
- **Chain (stale.log)**: for every transition 13/11 -> 16/11 -> ... -> 27/11 (-> 30/11 -> 01/12 control) the IRS (PL/US/EZ), FRA, WIBOR, bond, spread and FX
  blocks match the day-on-day differences within +-1bp; no page-2 copy (md5), no reprinted table. Misses: only the CDS change column (always 0, e.g. HU 74 -> 77 on 19/11,
  PL 58 -> 63 on 23.11; FR, HU, IT moves on later days also print 0). The CDS block is identical 24.11 -> 25.11 (all 8 countries; PL 62 on 24.11-27/11 as well):
  CDS move in 1bp steps and are often flat; not flagged.
- PL IRS 1/2/3/4/5/8/10Y by C: 16/11 4.40/4.63/4.72/4.77/4.82/5.00/5.13; 17/11 4.36/4.57/4.66/4.72/4.78/4.97/5.09; 18/11 4.30/4.52/4.61/4.68/4.74/4.92/5.06;
  19/11 4.26/4.46/4.55/4.62/4.67/4.87/5.01; 20.11 4.24/4.43/4.51/4.57/4.62/4.82/4.96; 23.11 4.17/4.33/4.40/4.45/4.51/4.73/4.86; 24.11 4.18/4.35/4.40/4.46/4.51/
  4.73/4.86; 25.11 4.15/4.29/4.35/4.40/4.45/4.65/4.80; 26.11 4.17/4.31/4.36/4.42/4.48/4.67/4.81; 27/11 4.12/4.25/4.31/4.37/4.43/4.64/4.77. CDS 5Y PL: 57, 57, 58,
  58, 58, 63, 62, 62, 62, 62.
- **US IRS of 19/11 (R 20) not updated**: change column 0 in all 7 tenors, levels 4.87/4.93/4.90/4.88/4.87/4.90/4.94 within 1bp of 18/11, while UST 2Y/5Y/10Y fell
  4/3/3bp (Treasury 4.80/4.89/5.07 -> 4.76/4.86/5.04) and PL IRS (-4..-6) and EZ IRS (+1..+3) moved; the render confirms the zeros. Kept as published (holiday-quote
  precedent), flagged. Post-R audit only: the 23 Nov daily's US change column (-13..-18) fits the two-day UST move 18 -> 20 Nov.
- **US IRS of 26.11 (R 27, Thanksgiving)**: 4.80/4.76/4.69/4.66/4.65/4.68/4.73, changes 0/-1/-1/-1/-1/-2/-1bp: holiday quotes, kept (Labor Day / Memorial Day
  precedent), flagged. PL IRS (+1/+2..), FRA, EZ IRS, CDS/spread and FX of that daily are fresh.
- **Erste PL-Bund spread vs BBG PL10Y-DE10Y gap** (Erste/BBG): [13/11 296/292, base]; 16/11 295/291; 17/11 296/292; 18/11 294/290; 19/11 286/283; 20.11 299/295;
  23.11 292/287; 24.11 296/292; 25.11 296/292; 26.11 292/289; 27/11 284/280. Erste 3-5bp above BBG every day (its 10L bid yield is +3..+6bp above the BondSpot
  DS0436 fixing); the implied Bund leg (10L - spread) is within 1bp of the BBG DE 10Y every day; FR/IT/ES/PT/IE spreads within -1..+3bp of their BBG equivalents.
- EUR/PLN close, Erste vs the last PAP quote of C: 16/11 4.4010/4.4004 (16:45); 17/11 4.4008/4.4012 (16:50); 18/11 4.4130/4.4109 (16:50); **19/11 4.4346/4.4314
  (16:35; 32 pips, note)**; 20.11 4.4558/4.4565 (17:20); 23.11 4.4437/4.4447 (16:55); **24.11 4.4606/4.4563 (16:40; 43 pips, note in pap_close)**; 25.11
  4.4781/4.4791 (16:50); 26.11 4.4795/4.4807 (16:45); 27/11 4.4679/4.4695 (16:55). Every PAP quote lies inside Erste's session min-max (19/11 4.4098-4.4387,
  24.11 4.4442-4.4688: a volatile late session). Not flagged (September flagged only a quote outside the plausible range; 66 pips). eurpln_close is Erste's.
- Erste bond table (not requested, not used): labels PS0728 (2L), PS0731 (5L), DS0436 (10L) in the dailies 16-24 Nov (tables 13/11-23.11); **OK0129 (2L), PS1031
  (5L), DS0436 (10L) from the 25 Nov daily (24.11 table)**. Levels minus BondSpot fixings: 2L - OK0129 +2..+7bp on every day (2L - PS0728 +32..+45 before the
  relabel), 5L - PS1031 +6..+10 (5L - PS0731 +11..+16 before), 10L - DS0436 +3..+6. So the relabel is a catch-up of the label, not a level break.

## B. PAP/Bloomberg tables
- Columns: date-headed current col (= edition date), 1D, 5D, 1M, 3M, 12M (HU uses 3Y). **No stamp column in any edition 9 Nov - 7 Dec** (stamp null, written as
  "not stamped" by the builder). R editions: 17 Nov (06:35), 18 (06:36), 19 (06:36), 20 (06:36), 23 (06:46), 24 (06:36), 25 (06:39), 26 (06:38), 27 (07:15),
  30 (06:42): all before 09:00 of R, so no after_C row and no alt edition.
- As-of model (scripts/xcheck.py; September notes): EU/CEE/TR rows: current = close of the previous weekday A (= C), 1D = close of the weekday before A, 5D = close of
  A - 7 days. JP/US rows (Tokyo session open, US overnight trading): live, current = quote on R (excluded), 1D = C close (d1), 5D = close of R - 7. Every R row's
  c_close is asserted equal to the next edition's 1D col and the 5D col of the edition a week later (build.py; quoted in each row note).
- Overrides found by inspection: **23 Nov edition US row not live** (published 00:46 New York; current = 20 Nov close, 1D = 19 Nov, 5D = 13 Nov; row note R 23);
  **25 Nov edition JP and US rows as of 24 Nov** (1D/5D cols identical to the 24 Nov edition's: 23 Nov and 17 Nov closes; JP current = 24 Nov close 1.79/2.13/2.73,
  used as c_close, live false; US current 4.66/4.70/4.89 = intraday 24 Nov snapshot, 2-4bp below the 24 Nov close 4.68/4.73/4.93 seen in the 1 Dec edition 5D col:
  intraday_on_C true, c_close = snapshot, March R 2026-03-25 precedent; flagged R 25).
- **R 18 (C 17 Nov, Czech holiday)**: CZ current 4.28/4.68/5.25 vs 16 Nov 4.25/4.67/5.24 (+3/+1/+1): Bloomberg holiday prints, not a local close (28 Sep precedent);
  flagged; row note.
- **R 24 (C 23 Nov, Japanese holiday)**: JP live, d1 = 1.84/2.19/2.80 = the 20 Nov close carried (also the 23 Nov edition's current and 1D cols); flagged.
- **R 27 (C 26 Nov, US Thanksgiving)**: US live (07:15), d1 = 4.64/4.67/4.85 = the 25 Nov close carried (= the 26 Nov edition's current and 1D cols, the 3 Dec
  edition's 5D col); flagged. R 26: US current col = 1D col (Thanksgiving, no session yet), row note.
- Identical consecutive closes (xcheck.log): PL 16 = 17 Nov (4.96/5.79/6.30; BondSpot and PAP quotes also flat within 1bp: a flat day, row note R 18); ES 23 = 24 Nov
  (3.16/3.41/3.87; possibly not updated, but consistent with Erste's ES spread +2 on a -1bp Bund day; row note R 25, not flagged); JP 17 = 18 Nov (genuine) and
  20 = 23 Nov (holiday); US 25 = 26 Nov (Thanksgiving).
- Cross-check (editions 9 Nov - 7 Dec): **2 conflicts, both outside this part** (PL 2Y 10 Nov: 4.83 in the 11 Nov current and 18 Nov 5D cols vs 4.85 in the 12 Nov
  1D col; TR 10Y 6 Nov) - part 1's dates; none touches R 17-30.
- BBG PL generic C close vs PAP last quote vs BondSpot fixing (OK0129/PS1031/DS0436): 16.11 4.96/5.79/6.30 vs 4.93/5.76/6.28 vs 4.94/5.77/6.28; 17.11 4.96/5.79/6.30
  vs 4.92/5.77/6.29 vs 4.93/5.76/6.29; 18.11 4.90/5.75/6.27 vs 4.85/5.74/6.27 vs 4.85/5.75/6.27; 19.11 4.80/5.70/6.23 vs 4.76/5.69/6.22 vs 4.76/5.68/6.22; 20.11
  4.82/5.72/6.25 vs 4.77/5.71/6.24 vs 4.74/5.71/6.26; 23.11 4.69/5.62/6.16 vs 4.65/5.61/6.14 vs 4.64/5.59/6.14; 24.11 4.72/5.65/6.18 vs 4.67/5.64/6.17 vs
  4.66/5.63/6.16; 25.11 4.65/5.59/6.15 vs 4.61/5.58/6.14 vs 4.60/5.57/6.12; 26.11 4.63/5.58/6.14 vs 4.59/5.57/6.13 vs 4.57/5.57/6.12; 27.11 4.62/5.51/6.07 vs
  4.58/5.50/6.06 vs 4.57/5.50/6.05. BBG 2Y 2-8bp above the OK0129 fixing, 5Y 0-3, 10Y -1..+3: no roll inside the window.
- US C closes (BBG d1 or current / Treasury CMT): 16 Nov 4.83/4.94/5.13 / 4.83/4.93/5.12; 17 Nov 4.80/4.91/5.11 / 4.80/4.90/5.10; 18 Nov 4.80/4.89/5.07 / same;
  19 Nov 4.76/4.86/5.05 / 4.76/4.86/5.04; 20 Nov 4.65/4.74/4.94 / 4.63/4.71/4.92; 23 Nov 4.69/4.76/4.94 / 4.63/4.74/4.92; 24 Nov snapshot 4.66/4.70/4.89 (close
  4.68/4.73/4.93) / 4.63/4.69/4.91; 25 Nov 4.64/4.67/4.85 / 4.61/4.65/4.85; 26 Nov = 25 Nov / no print; 27 Nov 4.70/4.74/4.93 / 4.69/4.74/4.94. The builder uses the
  Treasury curve (max date <= C), so R 27 gets 25 Nov.
- PL row note in every R: 2Y tracks OK0129 since 27-30 Oct, so its 1M/3M/12M cols refer to PS0728; 5Y tracks PS1031 since 14 Sep (3M/12M mix bonds).

## C. PAP Dzień na FX/FI (last piece on C)
Each quote time was checked against the previous-session column of the next FX/FI piece (build.py asserts EUR/PLN, USD/PLN, OK0129, PS1031, DS0436 identical).
Only the quote tables were used. Benchmarks in every piece 13 Nov - 2 Dec: 2Y OK0129 (since the 28 Oct 09:28 piece), 5Y PS1031, 10Y DS0436. pap_close.bonds
(OK0128, PS0131, DS1035) null as in September (not quoted). No early piece; the 20 Nov quotes are at 17:20.

| C | published | quotes | EURPLN | USDPLN | OK0129 | PS1031 | DS0436 | |
|---|---|---|---|---|---|---|---|---|
| 16.11 | 17:06 | 16:45 | 4.4004 | 3.9993 | 4.93 | 5.76 | 6.28 | |
| 17.11 | 16:58 | 16:50 | 4.4012 | 3.9988 | 4.92 | 5.77 | 6.29 | |
| 18.11 | 17:06 | 16:50 | 4.4109 | 4.0222 | 4.85 | 5.74 | 6.27 | |
| 19.11 | 16:48 | 16:35 | 4.4314 | 4.0358 | 4.76 | 5.69 | 6.22 | morning piece (09:24) prints its column as "czwartek" without a time (next piece: 09:20) |
| 20.11 | 17:30 | 17:20 | 4.4565 | 4.0578 | 4.77 | 5.71 | 6.24 | |
| 23.11 | 17:15 | 16:55 | 4.4447 | 4.0783 | 4.65 | 5.61 | 6.14 | morning (09:18) OK0129 cell "--" |
| 24.11 | 16:55 | 16:40 | 4.4563 | 4.0648 | 4.67 | 5.64 | 6.17 | Erste close 43 pips higher (note) |
| 25.11 | 17:13 | 16:50 | 4.4791 | 4.0929 | 4.61 | 5.58 | 6.14 | WZ1126 maturity day; not in the table |
| 26.11 | 16:55 | 16:45 | 4.4807 | 4.0832 | 4.59 | 5.57 | 6.13 | US Thanksgiving |
| 27.11 | 17:14 | 16:55 | 4.4695 | 4.0867 | 4.58 | 5.50 | 6.06 | same piece re-listed at 17:55 (identical); the 17:14 URL is used |
URLs are in curves.json under pap_close.url.

## Flags (by R)
- 17 Nov: none.
- 18 Nov: Erste late upload (09:02); PAP table CZ (Czech holiday on C, Bloomberg holiday prints).
- 19 Nov: Erste late upload (09:03; PDF created 09:03).
- 20 Nov: Erste late upload (09:16; PDF created 09:01); Erste US IRS block of 19/11 not updated (usd_irs kept).
- 23 Nov: Erste late upload (09:01).
- 24 Nov: PAP table JP d1 = 20 Nov close carried (Japanese holiday on C).
- 25 Nov: Erste late upload (09:06); PAP table JP/US rows as of 24 Nov, US = intraday 24 Nov snapshot.
- 26 Nov: Erste late upload (09:01).
- 27 Nov: Erste late upload (09:05); PAP table US d1 = 25 Nov close carried (Thanksgiving); Erste US IRS holiday quotes.
- 30 Nov: none.
Flag strings start with "Erste" or "PAP table" as before.

## Gaps
- IRS 7Y: null for all R (Erste does not publish it). Nothing else is null, derived or read from a later source.
- Not C-dated, labelled and flagged (none reaches the spec): JP d1 R 24 (20 Nov close), US d1 R 27 (25 Nov close), US c_close R 25 (intraday snapshot), Erste
  usd_irs R 20 (= 18 Nov levels) and R 27 (holiday quotes). CZ R 18 is C-dated but a holiday print. Nothing filled from memory.

## Note for downstream (build_specs_nov.py)
- No ERSTE special case and no DERIVED_SPREAD entry needed for R 17-30: every R reads its own daily headed C ("read from the Erste Codziennik of R (table headed C)"
  is correct as printed; header format dd/mm/yyyy or dd.mm.yyyy varies, the builder rebuilds it from C).
- pap_table is the R edition for every R (no after_C rows, no alt key); all row stamps print "not stamped". Live JP/US rows and the non-live JP/US rows of R 23/25
  are dropped (codes not in the PLN set); US comes from core_C.json: R 27 -> 25 Nov curve, "(no Treasury session on 26 Nov 2026)" is printed by the builder.
- Benchmarks for every R: y2 **OK0129**, y5 PS1031, y10 DS0436. PAP/BBG 2Y changes across 27-30 Oct mix PS0728 and OK0129 (the 1M col of R 17-27 and all 3M/12M
  cols): about +35-45bp of roll in any 2Y change measured from before 30 Oct.
- usd_irs/eur_irs and flags are not read by the builder; the R 20/R 27 US IRS issues matter only if usd_irs is used elsewhere.
- WZ1126 / WZ reset on 25 Nov: not in these sources (facts_days floaters_update).
