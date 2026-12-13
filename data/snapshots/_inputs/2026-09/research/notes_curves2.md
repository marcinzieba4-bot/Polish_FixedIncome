# Working notes: September 2026 curves, part 2 (R 16-18, 21-25, 28-30 Sep; C 15-18, 21-25, 28-29 Sep)
Output: curves.json in this folder, keyed by R. The schema is the same as 2026-08/research/curves_pap_2.json. scripts/finalize.py checks it against every
August part-2 R (top-level key order with the optional `flags` right after `irs_gap_note`; key order of irs, fra, eur_irs, usd_irs, eurpln_session, irs_src,
pap_table, pap_close and pap_close.bonds; row codes; every row's keys with the optional `note` last; leaf value types): 0 errors (finalize.log; notices only
for nulls/mixed stamp lists that August never needed). scripts/schema_check.py checks it more strictly (schema.log): (A) vs the 11 August part-2 R: 12 type
notices, all precedented in earlier months; (B) vs all May-Aug R of curves_pap_1/2.json: 8 (the R 25 null FX fields/fx_header_date, precedent May R 4 and
Apr R 14/23); (C) vs all Feb-Aug R: **2, both the deliberate HU `d1` key set {y3, y5, y10} in R 18** (no HU after_C row before; the builder reads
`d1['y' + tenor]`, so HU needs `y3`). Alt-edition R skipped, as before. scripts/sim_builder.py replays the PAP part of build_specs_aug.py (edition pick, live
rows dropped, d1 for after_C rows) and asserts that the values reaching the spec equal c_close (sim_builder.log: OK for all 11 R, 11 PLN rows each).
Optional keys used: `flags`, row `note`, `pap_close.note`. No alt edition key (R 18 has >3 after_C rows but no alt: an alt would be the 17 Sep edition with
16 Sep closes, which the builder would then pick; see B).
Content-level summary:
- **5Y benchmark switch to PS1031 (4.75%, Oct 2031)**: PAP FX/FI table from the **14 Sep 10:00 morning piece** (09:50 column "5,78*", footnote "* zmiana
  benchmarku"; its Friday columns 5.65/5.64 are the PS0731 quotes of the 11 Sep 17:13/10:06 pieces under the new label); **Bloomberg PL 5Y generic on 14 Sep**
  (basis to the BondSpot PS0731 fixing +1..+4bp on 4-11 Sep, +11..+15bp from 14 Sep; to the PAP PS1031 quote +1..+5bp); **BondSpot first fixes PS1031 on
  28 Sep** (6.05; 6.04 on 29 Sep); **Erste keeps the label PS0731 (5L)** in every daily 15 Sep - 1 Oct (its 5L sits +13..+18bp above the PS0731 fixing vs +10..+12
  on 1-11 Sep, i.e. +4..+9 above PAP PS1031: possibly an unlabelled roll; not used). 2Y PS0728 and 10Y DS0436 unchanged everywhere. pap_close.y5 = PS1031 for
  every C here. Coordinator info, not verified here: first Catalyst trade of PS1031 on 14 Sep.
- **R 25 Sep (C 24 Sep): the R-dated Erste daily is a copy -> irs/fra/eur_irs/usd_irs DERIVED from the 28 Sep daily (level - change, +-1bp), cds5y,
  pl_bund_10y, eurpln_close and eurpln_session NULL**, flagged (coordinator rule, April R 14/R 23 precedent).
- **R 18 Sep (C 17 Sep): no PAP table edition on 18 Sep** (404, not in the listing). pap_table = the 21 Sep edition with every row after_C and d1 = 1D col =
  the 17 Sep close (read only for C-dated values; published after R), flagged.
- Bloomberg HU stale on 14-15 Sep (R 16 HU = 11 Sep close, flagged); Japanese holidays 21-23 Sep (R 22-24 JP flagged, JP not used downstream); TR 10Y stamped
  22.09 in R 24 (flagged); Czech holiday 28 Sep (R 29 CZ mixed stamps, flagged); Erste EUR/PLN close 66 pips above the 16:30 PAP quote on 28 Sep (R 29 flagged).
- 16 Sep Erste daily: page 2 in English (same tables, parsed; side_note quotes the English footnote).
Raw parses: erste_raw_all.json (dailies 15 Sep to 1 Oct), paptab_raw.json (PAP tables 7 Sep to 7 Oct), fx_raw.json (FX/FI pieces 14 Sep to 1 Oct),
xcheck_obs.json (observations per series and date), derived_0924.json (R 25 derivation), curves_stage1.json (intermediate). Logs: erste_parse.log,
paptab_parse.log, paptab_dump.txt, fxparse.log, stale.log, spreadcheck.log, derive.log, xcheck.log, build.log, finalize.log, schema.log, sim_builder.log.
Downloads: dl/ids_all.tsv (groups 09-2026 and 10-2026 of SP/dl/erste_archiwum.html), dl/ids_fetch.tsv (15 Sep - 1 Oct), dl/erste (PDFs + pdftotext -layout),
dl/probe (unlisted ids 169751-169754), dl/si/tab (PAP tables; x*.html = 404 page), dl/si/fx (FX/FI pieces, fx_slugs.txt, fetch.log), dl/si/fx_p1 (10-11 Sep
pieces, only to date the PS1031 switch), dl/si/list (listing pages 128-169 + probe/, all_links.txt, fetch.log), dl/nbp (NBP table A EUR/USD 14-30 Sep).
Scripts (copied from SP/agent_aug_curves2/scripts, ids.py from agent_aug_curves1; build_aug_orig.py.txt / finalize_aug_orig.py.txt = the August originals):
ids.py, erste.py (English page-2 labels added: "Last session in the FX market", "Interest rate market", "IRS on the interbank market", "WIBOR rates", "FRA rates
on the interbank market", "CDS rates and 10Y yield spread", English country names and footnote; `lang` field), stale.py, paptab.py, xcheck.py, fxparse.py
(unchanged), spreadcheck.py (rewritten: PS1031, BondSpot fixings, FX close vs PAP/next open, fixing vs NBP), derive.py (new: R 25 derivation + validation),
build.py (September R/C list; 5Y = PS1031 asserted; R 18 built from the 21 Sep edition; R 25 Erste header 23.09 allowed), finalize.py (September flags/notes,
R 25 derived values with asserts, schema check vs August), schema_check.py, sim_builder.py, fetch_erste.sh, fetch_tab.sh, fetch_list.sh, fetch_fx.sh.
Run: `python3 -I scripts/erste.py dl/erste erste_raw_all.json; python3 -I scripts/stale.py erste_raw_all.json; python3 -I scripts/paptab.py dl/si/tab
paptab_raw.json; python3 -I scripts/xcheck.py paptab_raw.json xcheck_obs.json; python3 -I scripts/fxparse.py dl/si/fx fx_raw.json; python3 -I scripts/spreadcheck.py
<W> SP/sep/raw; python3 -I scripts/derive.py <W> SP/sep/raw; python3 -I scripts/build.py <W>; python3 -I scripts/finalize.py <W> <Aug curves_pap_2.json> SP/sep/raw;
python3 -I scripts/schema_check.py curves.json <templates>; python3 -I scripts/sim_builder.py curves.json`.
Renders: render/p2_20260916-2.png (English page 2), p2_20260925-2.png (25 Sep daily: dated 24 września, tables headed 23.09.2026), p2_20260928-2.png.

## Sources / access (all fetched 7 Dec 2026, HTTP 200 unless noted)
- Erste archive: SP/dl/erste_archiwum.html (ids from data-item-group-id/data-item-id + "Data publikacji"). Ids: 15-09 169730 (chain base, C 14 Sep), 16-09 169732,
  17-09 169737, 18-09 169738, 21-09 169742, 22-09 169747, 23-09 169749, 24-09 169750, **25-09 169753 (URL stamp 2026-09-24 18:04:10)**, 28-09 169755,
  29-09 169760, 30-09 169761 (01-10 169783: control of the 29.09 -> 30/09 change columns only). Unlisted 169751 = 404, 169752 = Tygodnik of 25 Sep (11:57Z),
  169754 = a mortgage-information leaflet: no second 25 Sep daily. Fetched with https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL
  (curl -L); irs_src.url carries the archive's time<YYYYMMDDhhmmss> form. All PDFs are 4 pages, Erste Bank Polska. Only page-2 tables were read.
- PDF CreationDate (UTC) / URL upload stamp (CEST): 16 Sep 06:23:45Z / 08:37:11; **17 Sep 07:05:38Z / 09:11:39 (created and uploaded after 09:00)**; 18 Sep
  06:36:22Z / 08:52:41; 21 Sep 06:31:57Z / 08:33:32; 22 Sep 06:31:55Z / 08:49:39; 23 Sep 06:26:42Z / 08:43:33; 24 Sep 06:16:31Z / 08:36:47; **25 Sep
  2026-09-24 16:00:30Z / 2026-09-24 18:04:10 (evening before R)**; 28 Sep 06:43:19Z / 08:54:03; 29 Sep 06:29:53Z / 08:53:58; **30 Sep 06:59:24Z / 09:24:52
  (uploaded after 09:00)** (base 15 Sep 06:49:26Z / 09:01:47; control 1 Oct 06:41:29Z / 08:54:06). Late uploads are recorded only (July/June precedent: used).
- Header formats: dd.mm.yyyy with decimal commas except the 17 Sep, 28 Sep and 1 Oct dailies (dd/mm/yyyy, points; headed 16/09, 25/09, 30/09). The bid
  footnote and "Źródło: LSEG, Datastream" appear in every daily; **the 16 Sep daily's page 2 is in English** ("Information shows bid levels on the interbank
  market at the end of the trading day", "Source: LSEG, Datastream"), same layout and tables.
- EUR/PLN and USD/PLN fixing in the Erste FX block = NBP table A of C for every C read (179/A 4.3445 on 15 Sep ... 189/A 4.3728 on 29 Sep; api.nbp.pl, C-dated).
- strefainwestorow listing (https://strefainwestorow.pl/wiadomosci?page=N, 7 Dec 2026). Probes: p.100 = 20-21 Oct, p.130 = 2 Oct, p.160 = 15-16 Sep. Dates by page:
  9-10 Sep = 167-169; 11 Sep = 165-167; 14 Sep = 162-165; 15 Sep = 160-162; 16 Sep = 158-160; 17 Sep = 155-158; 18 Sep = 154-155; 19-20 Sep = 153; 21 Sep =
  151-153; 22 Sep = 149-151; 23 Sep = 146-149; 24 Sep = 143-146; 25 Sep = 141-143; 26-27 Sep = 141; 28 Sep = 139-141; 29 Sep = 136-139; 30 Sep = 134-136;
  1 Oct = 132-134; 2 Oct = 129-132. Pages 128-164 fetched in ascending order, then 165-169; one connection reset (p.129/130), retried by curl (200, 60 links).
- PAP table URL /wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw-tabela. Editions exist for every weekday 7 Sep - 7 Oct **except 18 Sep (404; no item
  of that kind in the 18 Sep listing, which has 47 items)**. No weekend items of that kind.
- FX/FI pieces: two per C (three on 21 Sep: the 07:34 piece has no table), all 200. Slugs in dl/si/fx/fx_slugs.txt. Only the quote tables were used; commentary
  was not read for any value.
- BondSpot fixing yields (PS0728, OK0129, PS0731, PS1031, DS0436, ...) from the coordinator's SP/sep/raw/bondspot_YYYYMMDD.json (C-dated); UST and Bund from
  SP/sep/raw/core_20260925.json (R 25 validation only).

## A. Erste tables (main values in curves.json)
- For 10 of 11 R the R-dated daily exists and both its "Rynek stopy procentowej"/"Interest rate market" header and its FX header equal C: direct reads.
- IRS 7Y is not in the table (tenors 1,2,3,4,5,8,10): null, `irs_gap_note` set for every R.
- **Chain base (15 Sep daily, headed 14.09) and change columns** (stale.log). For every transition 14.09 -> 15.09 -> 16/09 -> ... -> 23.09 and 25/09 -> 28.09 ->
  29.09 (-> 30/09 control) the IRS (PL/US/EZ), FRA, WIBOR, bond, spread and FX blocks match the day-on-day differences within +-1bp, none is a copy. Misses: the
  CDS change column (always 0; 21.09 -> 22.09 PL 51 -> 55 prints 0) and the 24/25 Sep copy (below). The CDS block moves every day (no repeats in this set).
- **R 2026-09-25 (C 24 Sep): NO TABLE HEADED C; DERIVED (flagged).** The 25 Sep daily (169753) was produced on 24 Sep at 18:00 CEST, every page dated
  "24 września 2026"; pages 1 and 3 are new, pages 2 and 4 are text-identical (md5 of pdftotext output) to the 24 Sep daily: tables headed 23.09.2026, every
  value and change column identical (PL IRS 4.47..5.27 with +13..+17; CDS 54; spread 275 (+4); EUR/PLN 4.3756). On 24 Sep BBG PL 2Y/5Y/10Y +12/+11/+8bp, BondSpot
  +6/+7/+5, NBP EUR 4.3588 -> 4.3900, so the 23.09 levels are not C levels. Per the coordinator's rule (April precedent) irs/fra/eur_irs/usd_irs = the 28 Sep
  daily's 25/09 levels minus its change column (derive.log): **PL IRS 4.54/4.83/4.94/5.00/5.06/5.22/5.35** (implied C moves +7/+11/+11/+10/+11/+8/+8 vs BBG
  PL +12/+11/+8), FRA 4.00/4.33/4.78/4.93/4.41/4.88, US IRS 4.87/5.05/5.07/5.05/5.04/5.05/5.08 (+3..+8 vs UST 2Y/5Y/10Y +2/+4/+7), EZ IRS 3.40/3.62/3.66/3.66/
  3.66/3.65/3.67 (-1..+5 vs Bund 0/+2/+4). Validation: level minus change = previous printed level within 1bp for all 270 IRS/FRA cells of the other 10 clean
  transitions; against the printed 23.09 levels the 25/09 change columns would be inconsistent (+10..+15 vs +2..+6). cds5y and pl_bund_10y null (not quoted for
  24 Sep; derivable spread 277 vs BBG gap 275, in the flag only); eurpln_close/eurpln_session null (no FX change column; C-dated alternatives pap_close 4.3785
  at 16:50, NBP 4.3900). irs_src = the 28 Sep daily with header_date "derived 24.09.2026 (= 25/09/2026 levels minus change col, +-1bp)", fx_header_date null.
- **Erste PL-Bund spread vs BBG PL10Y-DE10Y gap** (Erste/BBG): [14.09 290/289, base]; 15.09 289/286; 16/09 281/279; 17.09 268/265; 18.09 279/277; 21.09 276/273;
  22.09 271/268; 23.09 275/271; [24.09 copy; derivable 277/275]; 25/09 278/278; 28.09 284/283; 29.09 284/282 [30/09 278/275]. Erste 0-4bp above BBG every day;
  the implied Bund leg (10L - spread) is within 2bp of the BBG DE 10Y; FR/IT/ES/PT/IE spreads within 0-4bp of their BBG equivalents except ES on 23.09 (42 vs 48).
  HU spread vs BBG: 15.09 230 vs no BBG close (HU stale), otherwise 0-17bp above BBG (HU not used).
- EUR/PLN close, Erste vs the last PAP quote: 15.09 4.3410/4.3424 (16:55); 16/09 4.3576/4.3585 (16:40); 17.09 4.3576/4.3551 (16:35); 18.09 4.3623/4.3631 (16:35);
  21.09 4.3461/4.3468 (16:50); 22.09 4.3502/4.3524 (16:45); 23.09 4.3756/4.3790 (16:30; 34 pips, note); 24.09 none/4.3785 (16:50); 25/09 4.3742/4.3769 (16:50);
  **28.09 4.3719/4.3653 (16:30; 66 pips, flagged R 29**; Erste open 4.3720, max 4.3803; post-R next open 4.3709); 29.09 4.3727/4.3722 (16:55). Every PAP quote lies
  inside Erste's session min-max. eurpln_close is Erste's.
- Erste bond table (not requested, not used): labels PS0728 (2L), PS0731 (5L), DS0436 (10L) in every daily 15 Sep - 1 Oct. '2L' is erratic: +21..+29bp above the
  BBG 2Y on 17.09, 23.09, 25/09, 28.09 and 30/09 (e.g. 23.09 5.02 (+40) vs BBG 4.79, PAP 4.76), within 4bp on the other days. '5L': see the summary. '10L'
  DS0436 0-3bp above the BBG 10Y.

## B. PAP/Bloomberg tables
- Columns: current, 1D, 5D, 1M, 3M, 12M (HU uses 3Y). R editions: 16 Sep (06:38), 17 (06:36), **18: none -> 21 Sep (06:38)**, 21 (06:38), 22 (06:41), 23 (06:35),
  24 (06:37), 25 (07:41, unstamped), 28 (06:34), 29 (06:41), 30 (06:41).
- **R 18 (C 17 Sep): no edition on R.** The 17 Sep edition (last before R) carries 16 Sep closes. pap_table = the 21 Sep edition: all EU/CEE/TR rows and US
  stamped 18.09.2026 -> after_C true, d1 = 1D col = the 17 Sep close (EU/CEE/TR confirmed by the 25 Sep edition 5D col, US by the 24 Sep edition 5D col; build.py
  asserts each against the consensus). JP (10:30:00, holiday row of 21 Sep) is live; its d1 is the 18 Sep close, so its c_close = the 17 Sep close 1.87/2.30/3.00
  from the 24 Sep edition 5D col. The builder turns after_C rows into [d1, None, 5D, 1M, 3M, 12M]; the 5D..12M cols are measured from 18 Sep (5D = 11 Sep).
  HU d1 uses keys y3/y5/y10 (schema notice). If only sources published by I are acceptable, drop this R's cross-country table.
- Stamped editions: all EU/CEE/TR rows stamped exactly C except: **HU 11.09 in the 16 Sep edition** (also the 15 Sep edition): Bloomberg HU generics not updated
  on 14-15 Sep (no holiday). The 17 Sep edition's HU 1D col is still the 11 Sep value (row note R 17); backfilled 14 and 15 Sep closes appear only in the 22/23 Sep
  editions' 5D cols (5.60/5.64/5.69, 5.72/5.79/5.81) -> the only xcheck conflicts (HU 15 Sep, 3 series), explained. **TR 10Y 22.09 in the 24 Sep edition**
  (array identical to the 23 Sep edition; later editions also show 32.45 for 23 Sep). **CZ in the 29 Sep edition: 2Y 25.09 (carried), 5Y/10Y 28.09 (+1bp
  holiday prints)**: Czech holiday on C.
- JP/US: clock-stamped on R morning (06:31-06:35) = live, d1 used, except: 21 Sep edition JP 10:30:00 (later than 06:38; R = Japanese holiday; current = 1D =
  18 Sep close; treated as live as on 20 Jul) and US stamped 18.09 (not live, current col = C close); 22 and 23 Sep editions JP and US date-stamped 21.09 / 22.09
  (not live; JP current = 1D = 18 Sep close carried over the holidays 21-23 Sep; US current = C close). 24 Sep edition JP live with d1 = 18 Sep close carried.
- **25 Sep edition (07:41, unstamped):** EU/CEE/TR current = 24 Sep close (28 Sep edition 1D col, 2 Oct edition 5D col); JP live (14:41 JST), US live (1D = 24 Sep
  close, 5D = 18 Sep close, both confirmed by the 1 Oct edition 5D / 21-22 Sep editions). Row notes.
- Other editions fetched for cross-checks only: 7-15 Sep (11 Sep 07:30 unstamped), 1 Oct (06:07) and 2 Oct (07:47) unstamped without a header row, 5-7 Oct.
- Cross-check (scripts/xcheck.py, editions 7 Sep - 7 Oct, same as-of model as August): **3 conflicts, all HU 15 Sep (stale-then-backfilled, above)**; every R's
  rows are asserted against the consensus in build.py.
- BBG PL generic vs PAP last quote (2Y/5Y/10Y; 5Y = PS1031): 15.09 4.72/5.95/6.40 vs 4.69/5.92/6.39; 16.09 4.68/5.86/6.30 vs 4.67/5.84/6.31; 17.09 4.63/5.75/6.13
  vs 4.62/5.71/6.12; 18.09 4.86/5.93/6.29 vs 4.80/5.89/6.28; 21.09 4.70/5.78/6.19 vs 4.67/5.75/6.17; 22.09 4.64/5.71/6.14 vs 4.61/5.70/6.12; 23.09 4.79/5.87/6.27 vs
  4.76/5.84/6.26; 24.09 4.91/5.98/6.35 vs 4.87/5.94/6.33; 25.09 4.93/6.00/6.38 vs 4.89/5.97/6.36; **28.09 5.02/6.10/6.47 vs 4.95/6.05/6.43 (16:30; row note)**; 29.09
  5.00/6.06/6.45 vs 4.96/6.04/6.43. BBG vs BondSpot: 2Y vs PS0728 -1..+10bp (OK0129 19-30bp higher), 10Y vs DS0436 0..+4bp: no roll; 5Y see summary.
- US C closes (d1 / c_close): 15 Sep 4.66/4.83/5.00; 16 Sep 4.74/4.88/5.02; 17 Sep 4.66/4.78/4.93; 18 Sep 4.74/4.86/5.00; 21 Sep 4.75/4.83/4.95; 22 Sep 4.75/4.84/4.96;
  23 Sep 4.90/5.00/5.11; 24 Sep 4.92/5.06/5.20; 25 Sep 4.85/4.99/5.16; 28 Sep 4.93/5.07/5.24; 29 Sep 4.88/5.05/5.24 (US later taken from the Treasury curve).
- PL row note in every R: the 5Y generic tracks PS1031 from 14 Sep, so 5Y cols dated before 14 Sep (5D in R 16, 17, 18, 21; 1M/3M/12M always) mix bonds.

## C. PAP Dzień na FX/FI (last piece on C)
Each quote time was checked against the matching column of the next FX/FI piece (build.py asserts EUR/PLN, PS0728, PS1031, DS0436 identical). Only the quote
tables were used. Benchmarks: 2Y PS0728, 5Y PS1031 (since 14 Sep 10:00), 10Y DS0436 in every piece 14 Sep - 1 Oct. No early piece (all quotes 16:30-16:55).

| C | published | quotes | EURPLN | USDPLN | PS0728 | PS1031 | DS0436 | |
|---|---|---|---|---|---|---|---|---|
| 15.09 | 17:07 | 16:55 | 4.3424 | 3.7609 | 4.69 | 5.92 | 6.39 | |
| 16.09 | 16:50 | 16:40 | 4.3585 | 3.7769 | 4.67 | 5.84 | 6.31 | |
| 17.09 | 17:13 | 16:35 | 4.3551 | 3.7903 | 4.62 | 5.71 | 6.12 | |
| 18.09 | 16:52 | 16:35 | 4.3631 | 3.8068 | 4.80 | 5.89 | 6.28 | BBG 2Y +6 (row note R 21) |
| 21.09 | 17:13 | 16:50 | 4.3468 | 3.7887 | 4.67 | 5.75 | 6.17 | 07:34 piece without a table |
| 22.09 | 17:02 | 16:45 | 4.3524 | 3.8040 | 4.61 | 5.70 | 6.12 | 23 Sep 09:13 piece: morning PS1031 "5,69* dane z 22.09" |
| 23.09 | 16:51 | 16:30 | 4.3790 | 3.8451 | 4.76 | 5.84 | 6.26 | |
| 24.09 | 17:13 | 16:50 | 4.3785 | 3.8493 | 4.87 | 5.94 | 6.33 | only C-dated EUR/PLN for R 25 besides NBP |
| 25.09 | 17:11 | 16:50 | 4.3769 | 3.8388 | 4.89 | 5.97 | 6.36 | |
| 28.09 | 16:38 | 16:30 | 4.3653 | 3.8405 | 4.95 | 6.05 | 6.43 | Erste close 66 pips higher (flag R 29); BBG 4-7bp above |
| 29.09 | 17:09 | 16:55 | 4.3722 | 3.8557 | 4.96 | 6.04 | 6.43 | |
URLs are in curves.json under pap_close.url.

## Flags (by R)
- 16 Sep: PAP table HU = 11 Sep close (stale Bloomberg HU feed).
- 17 Sep: none (HU 1D col = 11 Sep value: row note; late Erste upload 09:11: notes only).
- 18 Sep: PAP table: no edition on R; C closes from the 1D col of the 21 Sep edition (after R).
- 21 Sep: none (JP 10:30 holiday row, US date-stamped, BBG 2Y +6bp: row notes).
- 22, 23 Sep: PAP table JP = 18 Sep close carried (Japanese holidays); US date-stamped (not live).
- 24 Sep: PAP table TR 10Y stamped 22.09; JP d1 = 18 Sep close carried.
- 25 Sep: Erste R-dated daily is a copy of the 24 Sep daily -> irs/fra/eur_irs/usd_irs derived from the 28 Sep daily (+-1bp); cds5y, pl_bund_10y, eurpln_close,
  eurpln_session null.
- 28 Sep: none. 29 Sep: PAP table CZ (Czech holiday on C); Erste EUR/PLN close 66 pips above the PAP 16:30 quote (kept). 30 Sep: none (late Erste upload 09:24).

## Gaps
- IRS 7Y: null for all R (Erste does not publish it).
- R 2026-09-25: cds5y, pl_bund_10y, eurpln_close and eurpln_session null; irs/fra/eur_irs/usd_irs are derived (not direct reads).
- R 2026-09-18: no PAP table published by I; C closes read from a later edition.
- Not C-dated, labelled and flagged: HU c_close R 16 (11 Sep), TR 10Y R 24 (22 Sep print), CZ 2Y R 29 (25 Sep), JP R 22-24 (18 Sep close carried).
  Nothing filled from memory.

## Note for downstream (build_specs)
- ERSTE special case needed for R 2026-09-25, e.g. `_d('28 Sep 2026', " (the 25 Sep issue, uploaded 24 Sep 18:04, reprinted the 24 Sep tables headed 23.09
  and no issue carries a table headed 24.09: 24 Sep levels = the 28 Sep issue's 25/09 levels minus its change column, +-1bp; CDS and the 10Y spread not quoted)")`.
  The builder prints "table headed 24.09.2026" by default: override as above. Spread is already null (no DERIVED_SPREAD entry needed). Do not carry 23.09 values.
- R 2026-09-18: pap_table is the 21 Sep edition with after_C rows; the builder's [d1, None, ...] path applies (HU d1 key y3). The spec's PAP line will read
  "17 Sep 2026 closes (PAP/Bloomberg table published 2026-09-21 06:38 ...)"; consider adding pap_extra / a sentence that no edition appeared on 18 Sep.
- Live rows (JP/US) are dropped by the builder; JP/US date-stamped rows (R 21-23) are not in the PLN set either; US comes from the Treasury curve.
- Benchmarks for every R: y2 PS0728, y5 **PS1031**, y10 DS0436. PS1031 first BondSpot fixing 28 Sep (6.05): a bonds_static_add candidate from R 2026-09-29 (fix agent
  owns it). The 5Y Bloomberg generic changed bond on 14 Sep: 5Y changes across 14 Sep (R 16-21 5D cols, all 1M/3M/12M) include ~9-10bp of roll.
- Flag strings start with "Erste" or "PAP" ("PAP table ...", "Erste: ...", "Erste FX block ...").

## Coordinator mid-run note (checked)
- 25 Sep issue: confirmed (uploaded 24 Sep 18:04, PDF created 18:00 CEST, page 2 identical to the 23 Sep-headed 24 Sep issue; probes 169751-169754 find no other
  daily). Rebuilt from the 28 Sep issue as instructed, marked derived (+-1bp) in flags, irs_src.header_date and irs_gap_note; cds5y/pl_bund_10y null.
- 17 and 30 Sep issues uploaded 09:11:39 and 09:24:52 (CreationDate 09:05:38 and 08:59:24 CEST): recorded (irs_src.upload, here); values used as usual.
- PS1031: BondSpot first fixing 28 Sep 6.05 confirmed; PAP and Bloomberg 5Y switched on 14 Sep; Erste label not switched (see summary).
- CZ holiday 28 Sep: CZ row of the 29 Sep edition flagged. WZ reset: not in scope here.
