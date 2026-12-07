# Working notes: October 2026 curves, part 2 (R 16, 19-23, 26-30 Oct; C 15, 16, 19-23, 26-29 Oct)
Output: curves.json in this folder, keyed by R (11 R). The schema is the same as 2026-09/research/curves_pap_2.json (top-level key order C, irs, fra, cds5y,
pl_bund_10y, eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src, irs_gap_note, [flags], pap_table, pap_close; key order of irs/fra/eur_irs/usd_irs/
eurpln_session/irs_src/pap_table/pap_close/bonds, row codes PL..US, row keys with the optional `note` last). scripts/schema_check.py (strict key order + leaf
types per path; schema.log): (A) vs the 11 September part-2 R: 0 key/order errors, **3 type notices, all the same kind: JP/US `stamp` as a per-tenor list of
clock stamps** (R 27 JP and US ['06:35:00', '06:36:00', '06:35:00'], R 28 JP ['06:41:00', '06:42:00', '06:42:00']), which September never needed; (B) vs September
part 1+2 (22 R): the same 3; (C) vs all May-Sep curves_pap_1/2.json (105 R): **0 errors** (precedents: JP/US list stamps in May R 21, Jun R 2/10/15/23,
Jul R 6/21/22/27/31); (D) vs all Feb-Sep (166 R): 0 errors. Alt-edition R skipped in the templates, as before.
scripts/sim_builder.py replays how build_specs_sep.py consumes the file (edition pick, live rows dropped, [d1, None, ...] for after_C rows, row_stamps labels,
irs pillars incl. the null 7Y, FRA formatting as in write_facts_sep.py, CDS/spread ints, pap_close keys) and asserts that every value reaching the spec's PAP data
equals the row's c_close (sim_builder.log: OK for all 11 R, 11 PLN rows each).
Optional keys used: `flags` (R 16, 26, 27, 29, 30), row `note`, `pap_close.note`. **No alt edition and no after_C row**: every R edition was published on R at
06:34-07:42 (before the open), every EU/CEE/TR row is stamped C or earlier, and no edition falls between C and R (weekend dates 404).

**Content-level summary**
- **2Y benchmark switch PS0728 -> OK0129 on C = 28 Oct (R 29), flagged.** PAP FX/FI relabels its 2Y row OK0129 in the 28 Oct 09:28 morning piece ("*zmiana
  benchmarku", 09:25 column 5,08*; its previous-session columns are 27 Oct PS0728 quotes under the new label); **pap_close.y2 = OK0129 for R 29 and R 30**
  (5.10, 5.09), PS0728 for R 16-28. The **Bloomberg PL 2Y generic rolled the same day**: 27 Oct 4.69 -> 28 Oct 5.15 (+46bp) while the BondSpot PS0728/OK0129
  fixings moved +5/+3bp and the 5Y/10Y generics +4/+5; basis to the PS0728 fixing +3..+6bp on 14-27 Oct (+11 on 26 Oct), to the OK0129 fixing +7/+4/+7 on 28/29/30 Oct.
  Erste keeps the label "PS0728 (2L)" (its 2L prints are erratic: 27.10 4.95, 28.10 5.00, 29.10 4.69; not used). 5Y PS1031 and 10Y DS0436 unchanged in all sources.
- **R 26 Oct (C 23 Oct): Erste daily uploaded 10:42:29 CET** (PDF created 10:40:43 CET), after the open; R-dated, headed 23/10/2026, chain clean -> used, flagged
  (11 Aug precedent). Unlisted ids around it probed: 169837 = PKB Tracker special report (23 Oct), 169838 = Tygodnik of 23 Oct (15:33 CEST), 169840/169841 = fund
  weekly comments (26 Oct 10:47/14:14 CET): no other 26 Oct daily.
- **Holidays on C:** HU 23 Oct (R 26: PAP HU row stamped 22.10 = 22 Oct close, flagged; Erste HU spread prints 0 (-232), not used); CZ 28 Oct (R 29: PAP CZ row
  stamped 27.10, flagged); TR 28 Oct half-day + 29 Oct Republic Day (R 29: TR 10Y stamped 27.10, mixed stamps, flagged; R 30: TR row a copy of the 29 Oct
  edition, flagged). No US, UK or JP holiday on any C; no Polish holiday.
- **R 27 (C 26 Oct): Bloomberg PL 2Y close 4.85 is 10-11bp above PAP 16:55 (4.75) and the BondSpot fixing (4.74)** (Erste 2L 4.81), flagged; 5Y/10Y normal.
- **R 16 (C 15 Oct): PAP TR 10Y row is a copy of the 15 Oct edition's** (no 15 Oct print; 1D col two sessions old), flagged; the value equals the level later
  recorded for 15 Oct.
- **Unstamped PAP editions** (no stamp column) on the three Fridays: 16 Oct 07:39, 23 Oct 07:35, 30 Oct 07:42 (R 16, 23, 30). EU/CEE/TR current col verified =
  C close by the next edition's 1D col and the edition+7 5D col; JP/US live (current col differs from the 1D col; d1 used). Row notes (Sep R 25 precedent), no flag.
- Erste: every R-dated daily exists with both headers = C; all change columns consistent (+-1bp) on the 14.10 -> 30.10 chain; no copied rate table; IRS 7Y null.
- Switch to CET on 25 Oct: PDF CreationDate offsets are +02'00' up to 23 Oct and +01'00' from 26 Oct; URL upload stamps follow local time (CEST/CET); the
  strefainwestorow publication times and the PAP JP/US clock stamps are Warsaw local time on both sides (checked against the quote times in the FX/FI pieces).
- Late uploads recorded in irs_src.upload only (not flagged): 28 Oct 09:05:16 (5 min), 29 Oct 09:00:38 (38 s). 27 Oct 08:59:56 is not late.
- PS1026 (matured 25 Oct) is not a benchmark in any source here and has no BondSpot fixing in October (quotes list only, up to the 20 Oct file): no curve impact.
Raw parses: erste_raw_all.json (dailies 15 Oct-2 Nov), paptab_raw.json (PAP editions 8 Oct-6 Nov), fx_raw.json (FX/FI pieces 14-30 Oct), xcheck_obs.json,
spreadcheck.json. Logs: erste_parse.log, stale.log, paptab_parse.log, papcopy.log, xcheck.log, fxparse.log, spreadcheck.log, build.log, schema.log, sim_builder.log.
Renders: render/p2_20261026-2.png (late 26 Oct daily, page 2, checked by eye against the parse), render/p2_20261029-2.png.

Downloads (all fetched 7 Dec 2026, ~15:15-15:25 UTC, HTTP 200 unless noted):
- dl/erste_archiwum.html: **fetched by this agent** (the shared SP/dl/erste_archiwum.html is the CloudFront 504 page); browser UA, first try 200 (5.2 MB), groups
  10-2026 (22 items, one per weekday 1-30 Oct) and 11-2026 present. dl/ids_all.tsv (groups 10-2026, 11-2026; scripts/ids.py), dl/ids_fetch.tsv (15 Oct-2 Nov).
- dl/erste: PDFs + pdftotext -layout (15 Oct chain base, 16-30 Oct set, 2 Nov control). dl/probe: 169838 (Tygodnik 23 Oct) kept; other probes deleted.
- dl/si/tab: tYYYYMMDD = 200 (every weekday 8 Oct-6 Nov), xYYYYMMDD = 404 (weekends). One connection reset, retried by curl.
- dl/si/list: listing pages p72-p113 (30 links each) + probe_p70/p100/p110, all_links.txt, fetch.log. dl/si/fx: 25 FX/FI pieces (14-30 Oct), fx_slugs.txt, fetch.log
  (three connection resets, retried, all 200). dl/nbp: NBP table A EUR/USD 14 Oct-2 Nov (api.nbp.pl).
- BondSpot: the coordinator's SP/raw/bondspot_YYYYMMDD.json (C-dated fixing yields; read only).
Scripts (scripts/; all rebuilt, the earlier parsers being gone): ids.py, fetch_erste.sh, erste.py (page-2 parser: FX block, opening rates, rate header, bond table,
IRS PL/US/EZ, WIBOR, FRA, CDS/spread; Polish and English labels; '#N/A' and '-' cells), stale.py (chain check), fetch_tab.sh, paptab.py, papcopy.py, xcheck.py
(as-of model: stamped or unstamped-EU row = close of D, 1D = previous weekday, 5D = D-7; live row: 1D = previous weekday of the edition date, 5D = edition-7),
fetch_list.sh, fetch_fx.sh, fxparse.py, spreadcheck.py, build.py (all asserts, flags, notes), schema_check.py, sim_builder.py.
Run (from this folder): `python3 -I scripts/ids.py dl/erste_archiwum.html 10-2026,11-2026 | sort -k3 > dl/ids_all.tsv; scripts/fetch_erste.sh dl/ids_fetch.tsv
dl/erste; python3 -I scripts/erste.py dl/erste dl/ids_fetch.tsv erste_raw_all.json; python3 -I scripts/stale.py erste_raw_all.json; scripts/fetch_tab.sh 2026-10-08
2026-11-06 dl/si/tab; python3 -I scripts/paptab.py dl/si/tab paptab_raw.json; python3 -I scripts/xcheck.py paptab_raw.json xcheck_obs.json; python3 -I
scripts/papcopy.py paptab_raw.json; scripts/fetch_list.sh 72 113 dl/si/list; scripts/fetch_fx.sh dl/si/fx/fx_slugs.txt dl/si/fx; python3 -I scripts/fxparse.py dl/si/fx
fx_raw.json; python3 -I scripts/spreadcheck.py . ../raw; python3 -I scripts/build.py . ../raw; python3 -I scripts/schema_check.py curves.json <templates>;
python3 -I scripts/sim_builder.py curves.json`.

## Sources / access
- **Erste archive ids by publication date:** 15-10 169824 (chain base, C 14 Oct), 16-10 169826, 19-10 169827, 20-10 169830, 21-10 169833, 22-10 169834,
  23-10 169836, 26-10 169839, 27-10 169842, 28-10 169843, 29-10 169844, 30-10 169850 (02-11 169857: control of the 29.10 -> 30.10 change columns only).
  URL https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (curl -L); irs_src.url carries the archive's time<YYYYMMDDhhmmss> form. Every PDF:
  4 pages, Erste Bank Polska, Producer "Microsoft Word dla Microsoft 365", bid footnote and "Źródło: LSEG, Datastream" on page 2 (asserted). All page 2s Polish.
- **PDF CreationDate (UTC) / URL upload stamp (local):** base 15 Oct 06:00:36Z / 08:09:31; 16 Oct 06:00:14Z / 08:08:04; 19 Oct 06:38:08Z / 08:52:10; 20 Oct
  06:21:59Z / 08:33:01; 21 Oct 06:33:26Z / 08:55:07; 22 Oct 06:27:55Z / 08:40:31; 23 Oct 06:28:54Z / 08:47:21 (CEST up to here); **26 Oct 09:40:43Z / 10:42:29 CET
  (late, after the open)**; 27 Oct 07:55:50Z / 08:59:56; **28 Oct 07:44:11Z / 09:05:16 (late, 5 min)**; **29 Oct 07:38:36Z / 09:00:38 (late, 38 s)**; 30 Oct
  07:54:38Z / 08:56:33 (control 2 Nov 07:25:04Z / 08:27:42 CET). Every daily was created on the morning of its date.
- **Header formats:** dd.mm.yyyy + decimal commas in the 15, 16, 27-30 Oct and 2 Nov dailies (headed 14.10, 15.10, 26.10-30.10); dd/mm/yyyy + decimal points in
  the 19-26 Oct dailies (headed 16/10-23/10). Rate header and FX "Poprzednia sesja" header equal C in every R daily (asserted). The 29 Oct daily prints the EUR
  fixing as "4,409" (= 4.4090).
- **NBP table A** (api.nbp.pl): EUR 201/A 4.3691 (15 Oct), 202/A 4.3661, 203/A 4.3702, 204/A 4.3716, 205/A 4.3641, 206/A 4.3685, 207/A 4.3917 (23 Oct), 208/A
  4.4026, 209/A 4.4056, 210/A 4.4090, 211/A 4.3951 (29 Oct). **Every Erste EUR and USD "fixing" equals the NBP fixing of C** (asserted).
- **strefainwestorow listing** (https://strefainwestorow.pl/wiadomosci?page=N, 30 links per page on 7 Dec 2026). Probes: p70 = 4 Nov, p100 = 21 Oct, p110 = 15 Oct.
  Dates by page: 14 Oct = 111-113; 15 Oct = 109-111; 16 Oct = 106-109; 19 Oct = 104-106; 20 Oct = 101-104; 21 Oct = 98-101; 22 Oct = 96-98; 23 Oct = 93-96;
  24-25 Oct = 93; 26 Oct = 91-93; 27 Oct = 87-91; 28 Oct = 84-87; 29 Oct = 81-84; 30 Oct = 78-81; 31 Oct-1 Nov = 78; 2 Nov = 75-78; 3 Nov = 72-75.
- **PAP table:** /wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw-tabela; editions for every weekday 8 Oct-6 Nov (none missing); weekends 404.
- **FX/FI pieces:** two per day 14-30 Oct (a morning piece 09:08-09:51 and an afternoon piece 16:44-17:32), all with one quote table. Only the quote tables (and
  their '*' footnotes) were read; no commentary used for any value.

## A. Erste tables (main values in curves.json)
- All 11 R: direct reads from the R-dated daily (no derived values, no nulls except IRS 7Y). irs_gap_note standard in every R.
- **Chain and change columns** (stale.log): 14.10 -> 15.10 -> 16/10 -> 19/10 -> 20/10 -> 21/10 -> 22/10 -> 23/10 -> 26.10 -> 27.10 -> 28.10 -> 29.10 (-> 30.10
  control). IRS PL/US/EZ, FRA, WIBOR, bond and spread change columns match the day-on-day level differences within +-1bp at every transition; **only miss: HU spread
  23/10 -> 26.10** (the 23/10 table prints HU 0 (-232) on the Hungarian holiday; 26.10 prints 240 (+8) vs 22/10 232). No rate block is a copy of the previous day.
  The CDS change column is always 0; the whole CDS block 16/10 -> 19/10 is identical (PL 57; other countries moved before and after; not flagged, as the August
  double repeat). PL CDS 57 on every C except 27.10 (58).
- **US IRS** move every day (no holiday carry); EZ IRS likewise.
- **Erste PL-Bund spread vs BBG PL10Y-DE10Y gap** (Erste/BBG, spreadcheck.log): [14.10 293/288 base]; 15.10 288/284; 16/10 292/286; 19/10 293/288; 20/10 302/297;
  21/10 307/302; 22/10 310/307; 23/10 309/304; 26.10 306/307; 27.10 307/303; 28.10 310/307; 29.10 308/304 [30.10 306/302]. Erste -1..+6bp vs BBG; the implied Bund
  leg (10L - spread) is within 2bp of the BBG DE 10Y every day; FR/IT/ES/PT/IE spreads within -3..+3bp of their BBG equivalents.
- **EUR/PLN close, Erste vs the last PAP quote of C:** 15.10 4.3683/4.3707 (16:30); 16/10 4.3681/4.3660 (17:00); 19/10 4.3697/4.3722 (16:55); 20/10 4.3665/4.3668;
  21/10 4.3563/4.3572; 22/10 4.3758/4.3749 (16:35); 23/10 4.3986/4.3999 (17:20); 26.10 4.4032/4.4028; 27.10 4.3974/4.3962 (17:00); 28.10 4.4030/4.4036; 29.10
  4.3881/4.3903 (16:45). All within 25 pips; every PAP quote and every Erste close lies inside Erste's session min-max. eurpln_close is Erste's.
- Erste bond table (not used): labels PS0728 (2L), **PS0731 (5L)**, DS0436 (10L) in every daily 15 Oct-2 Nov (no switch to PS1031 or OK0129). 2L 1-4bp below the BBG
  2Y up to 26.10, then erratic (27.10 4.95 vs BBG 4.69 / PS0728 fixing 4.65; 28.10 5.00 vs PS0728 4.70 / OK0129 5.08; 29.10 4.69 (-31), 30.10 4.60). 5L 5-7bp above the
  BBG 5Y (PS1031) except 26.10 (-3); 10L 4-5bp above the BBG 10Y (26.10 -2).

## B. PAP/Bloomberg tables
- Columns current, 1D, 5D, 1M, 3M, 12M (HU 3Y). R editions: 16 Oct **07:39 (unstamped)**, 19 Oct 06:36, 20 Oct 06:35, 21 Oct 06:34, 22 Oct 06:34, 23 Oct **07:35
  (unstamped)**, 26 Oct 06:49, 27 Oct 06:41, 28 Oct 06:46, 29 Oct 06:36, 30 Oct **07:42 (unstamped)**. All before 09:00; no after_C row; intraday_on_C false.
- Stamped editions: every EU/CEE/TR row stamped exactly C except **HU 22.10 in the 26 Oct edition** (Hungarian holiday 23 Oct; identical to the 23 Oct edition's
  HU row), **CZ 27.10 in the 29 Oct edition** (Czech holiday 28 Oct; identical to the 28 Oct edition's CZ row) and **TR 10Y 27.10 in the 29 Oct edition** (2Y/5Y
  28.10; Turkish half-day). JP/US clock-stamped 06:31-06:42 on R = live, d1 used (mixed 06:35/06:36 in R 27, JP 06:41/06:42 in R 28: per-tenor stamp lists).
- **Unstamped editions (16, 23, 30 Oct):** EU/CEE/TR current col = C close, verified by the next edition's 1D col and the edition+7 5D col (16 Oct: 19 Oct 1D, 23 Oct
  5D; 23 Oct: 26 Oct 1D, 30 Oct 5D; 30 Oct: 2 Nov 1D, 6 Nov 5D) except TR 10Y of 16 Oct and the TR row of 30 Oct (copies, flagged). JP live (07:35-07:42 CE(S)T =
  14:35-15:42 JST); US live (current differs from the 1D col in at least one tenor; 1D = C close, confirmed by the edition+7 5D col).
- Identical consecutive rows (papcopy.log, 8 Oct-6 Nov): 12 Oct TR 2Y/10Y and JP 2Y/10Y (part 1); **16 Oct TR 10Y**; **26 Oct HU (all)**; **29 Oct CZ (all) and TR 10Y**;
  **30 Oct TR (all)**; 3 Nov JP 10Y (later).
- Cross-check (scripts/xcheck.py, editions 8 Oct-6 Nov): 8 conflicts, **all TR**: 8 Oct 10Y (part 1), 14 Oct 10Y (the 16 Oct copied row's 1D col), 22 and 28 Oct
  (the 30 Oct edition's TR row is a copy of 29 Oct, so its 1D/5D cols are 27 Oct/21 Oct, not 28 Oct/22 Oct): all explained by the copies; build.py excludes the 30 Oct TR
  row from the consensus. Every R row's c_close is asserted against the consensus; every series has >= 2 close observations for every C except **JP/US 27 Oct**
  (only the 28 Oct edition 1D col: the 3 Nov edition's JP/US rows are date-stamped 02.11, so their 5D col is 26 Oct; row notes R 28) and TR 29 Oct (holiday).
- **BBG PL generic vs PAP last quote (2Y/5Y/10Y):** 15.10 4.70/5.86/6.25 vs 4.67/5.83/6.24; 16.10 4.72/5.87/6.29 vs 4.69/5.86/6.28; 19.10 4.78/5.96/6.34 vs
  4.73/5.92/6.32; 20.10 4.80/5.97/6.37 vs 4.77/5.95/6.36; 21.10 4.81/6.05/6.44 vs 4.78/6.00/6.42; 22.10 4.78/6.00/6.40 vs 4.77/6.00/6.42; 23.10 4.77/5.96/6.39 vs
  4.73/5.94/6.38 (17:20); **26.10 4.85/5.99/6.44 vs 4.75/5.95/6.40 (2Y +10, flag R 27)**; 27.10 4.69/5.95/6.39 vs 4.67/5.91/6.38; **28.10 5.15/5.99/6.44 vs 5.10
  (OK0129)/5.95/6.43**; 29.10 5.13/5.92/6.40 vs 5.09 (OK0129)/5.91/6.39. BBG minus BondSpot fixing: 2Y vs PS0728 +3..+6 (26 Oct +11) up to 27 Oct, vs OK0129 +4..+7
  from 28 Oct; 5Y vs PS1031 +1..+8; 10Y vs DS0436 -2..+5.
- **US C closes (d1; the builder uses the Treasury curve):** 15 Oct 4.74/4.88/5.06; 16 Oct 4.71/4.87/5.07; 19 Oct 4.77/4.94/5.14; 20 Oct 4.78/4.93/5.11; 21 Oct
  4.81/4.95/5.12; 22 Oct 4.64/4.77/4.95; 23 Oct 4.68/4.81/4.99; 26 Oct 4.72/4.83/4.99; 27 Oct 4.74/4.84/5.00 (single observation); 28 Oct 4.70/4.84/5.02; 29 Oct
  4.60/4.74/4.94. JP C closes 1.88-1.92 / 2.23-2.34 / 2.80-2.93 (not used downstream).

## C. PAP Dzień na FX/FI (last piece on C)
Each quote time was checked against the previous-session column of the next piece (build.py asserts identical bond yields, identical quote times and EUR/USD-PLN within
5 pips). Benchmarks: 2Y PS0728 up to the 27 Oct 17:08 piece, **OK0129 from the 28 Oct 09:28 piece**; 5Y PS1031; 10Y DS0436. No early piece (all quotes 16:30-17:20).

| C | published | quotes | EURPLN | USDPLN | 2Y | PS1031 | DS0436 | |
|---|---|---|---|---|---|---|---|---|
| 15.10 | 16:44 | 16:30 | 4.3707 | 3.8958 | 4.67 PS0728 | 5.83 | 6.24 | next morning bond quotes "* - dane z 15.10" |
| 16.10 | 17:21 | 17:00 | 4.3660 | 3.8803 | 4.69 | 5.86 | 6.28 | |
| 19.10 | 17:09 | 16:55 | 4.3722 | 3.8981 | 4.73 | 5.92 | 6.32 | 20 Oct 09:18 PS1031 "5,92* dane z 19.10" |
| 20.10 | 17:06 | 16:50 | 4.3668 | 3.8841 | 4.77 | 5.95 | 6.36 | |
| 21.10 | 17:02 | 16:45 | 4.3572 | 3.8822 | 4.78 | 6.00 | 6.42 | |
| 22.10 | 16:55 | 16:35 | 4.3749 | 3.9091 | 4.77 | 6.00 | 6.42 | |
| 23.10 | 17:32 | 17:20 | 4.3999 | 3.9293 | 4.73 | 5.94 | 6.38 | |
| 26.10 | 17:27 | 16:55 | 4.4028 | 3.9384 | 4.75 | 5.95 | 6.40 | next piece restates 4.4030 / 3.9380 (note); BBG 2Y 10bp higher (flag R 27) |
| 27.10 | 17:08 | 17:00 | 4.3962 | 3.9448 | 4.67 PS0728 | 5.91 | 6.38 | 17:00 column mislabelled "pon."; next piece "wt. 17:00" |
| 28.10 | 16:59 | 16:45 | 4.4036 | 3.9553 | **5.10 OK0129** | 5.95 | 6.43 | benchmark switch (flag R 29); next piece restates 4.4040 / 3.9550 |
| 29.10 | 17:06 | 16:45 | 4.3903 | 3.9321 | 5.09 OK0129 | 5.91 | 6.39 | 30 Oct 09:22 OK0129 "5,09* dane z 29.10" |
URLs are in curves.json under pap_close.url. pap_close.bonds (OK0128/PS0131/DS1035) null for every R (key set kept; OK0129 and PS1031 are not keys of the schema).

## Flags (by R)
- 16 Oct: PAP table TR 10Y row stale (copy of the 15 Oct edition's row; value = later-recorded 15 Oct level).
- 19, 20, 21, 22, 23 Oct: none (16/10 -> 19/10 CDS block repeat; unstamped 23 Oct edition: notes only).
- 26 Oct: Erste daily uploaded 10:42 CET (after the open; used); PAP table HU = 22 Oct close (Hungarian holiday on C).
- 27 Oct: PAP table Bloomberg PL 2Y 26 Oct close ~10bp high vs PAP/BondSpot.
- 28 Oct: none (late upload 09:05 recorded; PAP close column mislabel: note).
- 29 Oct: 2Y benchmark switch PS0728 -> OK0129 (PAP FX/FI + Bloomberg); PAP table CZ = 27 Oct close (Czech holiday); PAP table TR mixed stamps (10Y = 27 Oct).
- 30 Oct: PAP table TR row = copy of the 29 Oct edition (Turkish holiday on C).
- Flag strings start with "Erste", "PAP table" or "2Y benchmark switch".

## Gaps
- IRS 7Y null for all R (Erste does not publish it). No other null in irs/fra/cds5y/pl_bund_10y/eur_irs/usd_irs/eurpln_*.
- Not C-dated (labelled, flagged): HU c_close R 26 (22 Oct), CZ c_close R 29 (27 Oct), TR 10Y c_close R 29 (27 Oct), TR c_close R 30 (28 Oct 2Y/5Y, 27 Oct 10Y).
- PL 2Y c_close R 27 (4.85) kept as printed though probably 5-10bp high. JP/US 27 Oct closes rest on a single observation.
- R 26: the only Erste table headed C was published after the open of R (used, flagged).
- Nothing filled from memory; later editions/pieces/dailies were read only for C-dated table values (marked [post-R] where quoted).

## Note for downstream (build_specs / write_facts)
- No ERSTE special case, no DERIVED_SPREAD entry and no alt edition needed. R 2026-10-26: if the report states the Erste source time, say the issue was posted at
  10:42 CET (after the open); the values are the 23 Oct close.
- **2Y benchmark:** pap_close.y2 = PS0728 for R 16-28 and **OK0129 for R 29-30** (5.10, 5.09): the R 28 -> R 29 change in pap_close.y2 (4.67 -> 5.10) and the PAP
  table PL 2Y 1D/5D/1M changes in R 29/30 are roll artefacts (OK0129-PS0728 ~37-41bp), not market moves. OK0129 = PL0000119178, zero coupon, 25 Jan 2029 (already in the
  BondSpot fixing list; no bonds_static_add needed for it). If the spec/report labels the 2Y with a ticker, switch it from R 2026-10-29.
- R 2026-10-27: do not quote the Bloomberg PL 2Y 26 Oct move (+8bp) without qualification (PAP/BondSpot +2bp).
- HU (R 26), CZ (R 29) and TR (R 29 10Y, R 30) c_close are pre-C values on local holidays. The builder's row_stamps take st[0] of a stamp list: for TR in R 29 it
  will print 28.10.2026 for all three tenors although the 10Y is 27.10 (as with CZ in Sep R 29); the unstamped editions (R 16, 23, 30) print "not stamped".
- Live rows (JP/US) are dropped by the builder; US comes from the Treasury curve (C = 15 Oct ... 29 Oct; no US holiday in this set).
- Erste's bond table keeps PS0731 as 5L and PS0728 as 2L throughout; never use it for benchmark yields.

## Coordinator mid-run note
- None received during this run.
