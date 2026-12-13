# Working notes: January 2022 curves, part 1 (R 3, 4, 5, 7, 10-14 Jan 2022; C 30 Dec 2021, 3, 4, 5, 7, 10-13 Jan 2022)
Output: curves.json in this folder, keyed by R (9 R). Schema = 2021-12/research/curves_pap_1.json / curves_pap_2.json. Top-level key order: C, irs, fra, cds5y,
pl_bund_10y, eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src, irs_gap_note, flags (present on every R), pap_table, [pap_table_1231_edition (R 3 only)], pap_close.

**Schema check (schema_check.log, scripts/schema_check.py: key order of every dict, generalized paths (rows, bonds, alt edition), leaf types) vs Dec 2021
curves_pap_1+2: 1 error, 1 notice - both the same item: `pap_table.rows.HU.d1` has the key `y3` (R 7: HU is an after_C row and its short tenor is 3Y).** No Dec 2021 R had
an after_C HU row; 2026 has the precedent (Sep 2026, "HU d1 key y3"; the builder reads `d1['y' + ten[:-1]]` = `y3`). Vs Dec 2021 + all 2026 curves_pap files
(schema_check_wide.log): **0 errors, 0 notices**. Alt key `pap_table_1231_edition` follows Dec's `pap_table_1224_edition` (url, published, columns, array_order, rows, why).
Builder replay (scripts/sim_builder.py = PAP part of build_specs_dec.py; sim_builder.log): edition pick, live rows dropped, after_C -> d1: **297 non-live EU/CEE/TR
values = c_close, 0 mismatches**; R 3 picks the 31 Dec alt edition (9 after_C rows); R 7 uses the main edition via the [d1, None, ...] path (no alt edition exists).
build.py runs 121 asserts (build.log): headers = C, fixings = NBP table A, PAP EUR/PLN inside Santander min-max, quote columns re-found in the next piece, alt = main c_close.
- Deliberate deviations kept from December: `pap_close.bonds` keyed DS1023 / PS1026 / DS0432 (PAP's January 2022 benchmarks; 2026 keys did not exist).
- No POLSTR/WIRON fields exist in curves.json. WIBOR (O/N..1Y) is in the Santander table but not in the curves schema (raw values in erste_raw.json).

## Content summary
- **Santander tables headed C exist for 6 of 9 R** (R 4, 5, 10, 11, 12, 14) plus R 13 with a misprinted header (values = C, see below).
- **R 3 (C 30 Dec): no table headed 30.12.2021.** The Christmas break ran 24-31 Dec 2021; the first January daily (3 Jan 2022, id 163830, "Szczęśliwego Nowego Roku",
  uploaded 08:57:26 CET, created 08:24:39 CET) heads both tables **31/12/2021** (New Year's Eve: an interbank day - WIBOR and PL IRS moved, NBP fixed 254/A 4.5994 - but no
  Polish bond session: bond change column 0, EZ IRS change column 0, PL CDS/spread change 0). Santander fields NULL, December R 27-30 convention ("carry the last one":
  the last table headed on or before C is 22.12.2021, Codziennik of 23 Dec 2021, id 163829, in Dec curves_pap_2 under R 2021-12-23).
  That carry is 6 sessions stale (PL IRS 2Y 3.67 in 22.12 vs 3.93 in 31/12). **Derived alternative** (not used; 2026-09 R 25 / April 2026 coordinator precedent):
  30 Dec = 31/12 level minus change col, +-1bp: PL IRS 1/2/3/4/5/8/10Y 3.71/3.92/3.85/3.78/3.72/3.56/3.54, FRA 1x4..6x12 3.24/3.91/4.16/4.08/4.13/4.31,
  EZ IRS = the 31/12 levels (change 0), US IRS 0.53/0.92/1.15/1.26/1.35/1.48/1.55 (derived_1230.json). Base check: implied WIBOR base O/N 1.76, 3M 2.51, 6M 2.82
  is not the 29 Dec fixing (1.48/2.50/2.81), so the base is 30 Dec (the 30 Dec WIBOR fixing itself not verified here: GPW annual PDF not fetched, stooq blocked).
- **R 7 (C 5 Jan): no daily** on 6 Jan (Epiphany) or 7 Jan: the archive (group "01-2022", 19 items) lists 03, 04, 05, 10, 11, 12, 13, 14 ... Jan. Probed ids around
  the gap: 163840 (404), 163841 = "Tygodnik ekonomiczny" of 5 Jan (created 17:44 CET, no market tables), 163836 = "Komentarz ekonomiczny" 4 Jan (MPC comment).
  Santander fields NULL; carry = the 04/01/2022 table (5 Jan daily, id 163839, = my R 2022-01-05 entry). **Not derivable**: the 10 Jan daily's 07/01 change base fits
  6 Jan, not 5 Jan, for US IRS (2Y base 1.05 vs 0.94 on 04/01; UST 2Y 5/6/7 Jan 0.83/0.88/0.87) - Refinitiv printed 6 Jan.
- **R 13 (C 12 Jan): header misprint + stale FX block.** The 13 Jan daily (id 163862) heads both tables "11/01/2022". Rate table = new 12 Jan levels (chain: 0 misses in 40
  cells both into and out of it); FX min/max/open/close identical to the 12 Jan daily's 11 Jan block (stale), fixing 4.5332 = NBP 12 Jan. eurpln_close and session
  min/max/open/close NULL, fixing kept (2026-09 precedent for an FX block that is not C-dated).
- **Late uploads (URL stamp after 09:00 CET), flagged, values used** (Dec part-2 convention): 5 Jan 09:32:38 (PDF created 09:10:16 CET, i.e. after the open), 10 Jan 09:20:36
  (created 08:42), 11 Jan 09:18:43 (08:48), 12 Jan 09:19:42 (08:58), 13 Jan 09:18:49 (08:57), 14 Jan 09:22:55 (08:59). On time: 3 Jan 08:57:26, 4 Jan 08:52:37.
- **PAP/Bloomberg table**: R 3 edition is one interbank day late (31 Dec prints) -> 9 after_C rows + alt edition of 31 Dec 06:48 (inside the window). R 7 edition carries
  6 Jan prints (10 of 11 EU/CEE/TR rows after_C; PL had no 6 Jan print); no 6 Jan edition (404), so no alt. R 4: UK row = 31 Dec close carried (UK bank holiday 3 Jan).
- **PAP FX/FI benchmarks in January 2022: still DS1023 (2Y, 3 decimals) / PS1026 (5Y) / DS0432 (10Y)** in every piece 29 Dec 2021 - 17 Jan 2022; no benchmark-change footnote.

## Sources / access (all fetched 10 Dec 2026, HTTP 200 unless noted)
**Santander Bank Polska daily (Codziennik), archived at erste.pl.** dl/erste_archiwum.html (https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum, 5.2 MB). Group ids
are "MM-YYYY" ("12-2021": 17 items ending 23 Dec; "01-2022": 19 items). Ids used: 163829 (23 Dec 2021, carry source/chain base), 163830 (3 Jan), 163833 (4 Jan),
163839 (5 Jan), 163842 (10 Jan), 163858 (11 Jan), 163859 (12 Jan), 163862 (13 Jan), 163863 (14 Jan), 163868 (17 Jan, chain end only). Download
https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (curl -L, browser UA; all 200 first try, dl/erste/fetch.log). Archive URL stamp = HTTP
Last-Modified + 1h (CET). PDFs "Santander Codziennik", author Santander Bank Polska, Word, 3 pages (11 Jan: 4); page 2 holds the tables, same layout as Dec 2021
(FX "Poprzednia sesja", bonds DS1023 (2L)/DS0726 (5L)/DS0432 (10L), IRS PL/US/EZ 1-5,8,10L, WIBOR O/N..1Y, FRA, CDS 5Y + 10Y spread to Bund). Footnote "stawek kupna ...
na koniec dnia" (bid) and "Źródło: Refinitiv, Datastream" in every daily (asserted). Headers dd/mm/yyyy, decimal points throughout January.
- Chain (scripts/chain.py, chain.log; level minus change vs the previous printed level, +-1bp, 40 cells per step): 31/12 -> 03/01 1 miss (DS0726: 4.01 chg +2 vs 3.97; the
  31/12 bond block was a no-trade carry), 03/01 -> 04/01 0, 07/01 -> 10/01 0, 10/01 -> 11/01 0, 11/01 -> "11/01"(=12 Jan) 0, -> 13/01 0, -> 14/01 0. Gaps 22.12 -> 31/12 and
  04/01 -> 07/01 break as expected. No IRS/FRA block is a copy of the previous one; the only copied block is the 13 Jan daily's FX block.
- Every Santander EUR and USD fixing = NBP table A of the header date (api.nbp.pl, dl/nbp; 001/A ... 008/A/NBP/2022; the 13 Jan daily's fixing = 007/A of 12 Jan).
- PL CDS 5Y = 41 in every daily 31/12 - 14/01 (change column always 0; 46 in the 22.12 table): kept as published (other countries' CDS move by 1-2; the CDS change
  column is unreliable, as in 2026). Noted, not flagged. HU spread prints "0 (-476)" on 31/12 (misprint, not used).
- publisher label: "Santander Bank Polska daily (Codziennik) of D Mon 2022, archived at erste.pl".

**PAP/Bloomberg "Rentowności obligacji wybranych państw"** on strefainwestorow.pl, 2021-style slug (no "-tabela"): .../wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw.
Fetched every weekday 29 Dec 2021 - 21 Jan 2022 (17 editions, dl/si/tab; 6 Jan = 404). Published 06:33-06:53 CET, header col = R date, same 13 rows / 6 cols as December,
footnote "Rentowności dla typowych obligacji, podane za agencją Bloomberg.(PAP Biznes)", no stamp column in any edition.
- As-of model (scripts/xcheck.py, xcheck_obs.json; papcopy.log): EU/CEE/TR rows current = close of the previous weekday's print, 1D = previous print, 5D = week before.
  Holiday prints: 31 Dec - all EU/CEE/TR rows printed except HU and IE (3 Jan edition HU/IE arrays identical to the 31 Dec edition's); PL/DE/FR/IT 31 Dec prints equal
  30 Dec (no session). 6 Jan - all rows printed except PL (PL 7 Jan edition current = 5 Jan close; Santander 07/01 bond change base 3.53/4.00/3.90 fits it).
  Each row note lists the later editions/columns where its C close reappears.
- JP/US: live on Tue-Fri editions (d1 = 1D col = C close, confirmed by the 5D col one week later; US within 0-3bp of the Treasury par curve, dl/ust). Monday editions
  (3 and 10 Jan) are not live: current col = the Friday close, 1D = Thursday close (US 10 Jan current 0.86/1.50/1.76 = 7 Jan close = 14 Jan 5D; UST 0.87/1.50/1.76).
  JGB holidays 31 Dec-3 Jan and 10 Jan: JP 1D col on R 4 and R 11 = carried close (noted/flagged). R 7: US/JP 1D col = 6 Jan close; c_close = 12 Jan edition 5D col.
  JP/US rows are not used by the builder (US from the Treasury curve).
- PL generic 2Y: the 7 Jan edition 1D col (4 Jan) shows 3.54 vs 3.57 in the 5 Jan edition (13 Jan 5D for 5 Jan: 3.54 vs 3.55): possible 2Y generic roll / history
  revision around 6-7 Jan (noted in the R 5 and R 7 PL rows). 5Y/10Y consistent. Jan 2022 BondSpot fixings were not available (2022 master not built yet), so the
  generic-to-bond mapping is the December one.

**PAP "DZIEŃ NA FX/FI" (pap_close).** dl/si/fx (23 pieces 29 Dec - 17 Jan; slugs from the listing pages 2799-2834, dl/si/list/all_links.txt; page 2800 = 14-17 Jan 2022
on 10 Dec 2026). Two pieces per day except 30 Dec (1, 16:02), 31 Dec (1, 11:43, bond quotes "*Notowania z dnia 30.12.2021"), 6 Jan (none). Times = strefainwestorow
article times (CET). The 13 Jan afternoon piece has its quote table as tab-separated paragraphs (parser fallback). Each quote column re-found in the next piece (asserted).

| R | C | Santander id | header | created CET | upload CET | PAP table | FX/FI pub / quotes | DS1023/PS1026/DS0432 | PAP EUR/PLN | Santander close | BBG-PAP bp | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 01-03 | 12-30 | (163830: 31/12) | none | 08:24 | 08:57 | 06:45 (+alt 31.12 06:48) | 16:02 / 15:30 | 3.349/3.96/3.63 | 4.5954 | null | +4/0/+4 | 2 |
| 01-04 | 01-03 | 163833 | 03/01 | 08:24 | 08:52 | 06:53 | 16:13 / 15:52 | 3.41/3.98/3.71 | 4.5805 | 4.5742 | +5/+2/+4 | 2 |
| 01-05 | 01-04 | 163839 | 04/01 | 09:10 | 09:32 | 06:33 | 16:50 / 16:26 | 3.522/4.00/3.86 | 4.5662 | 4.5630 | +5/+5/+5 | 1 |
| 01-07 | 01-05 | none | none | - | - | 06:34 | 19:44 / 17:40 | 3.506/3.96/3.85 | 4.5665 | null | +4/+1/+2 | 2 |
| 01-10 | 01-07 | 163842 | 07/01 | 08:42 | 09:20 | 06:40 | 16:19 / 15:57 | 3.596/4.06/3.96 | 4.5475 | 4.5457 | +5/+3/+3 | 1 |
| 01-11 | 01-10 | 163858 | 10/01 | 08:48 | 09:18 | 06:47 | 15:58 / 15:35 | 3.606/4.08/4.02 | 4.5398 | 4.5405 | +2/+2/+2 | 2 |
| 01-12 | 01-11 | 163859 | 11/01 | 08:58 | 09:19 | 06:50 | 16:50 / 16:23 | 3.48/4.02/3.98 | 4.5406 | 4.5392 | +3/+4/+4 | 1 |
| 01-13 | 01-12 | 163862 | "11/01" | 08:57 | 09:18 | 06:43 | 16:33 / 16:10 | 3.342/3.88/3.97 | 4.5295 | null (stale) | +5/+5/+3 | 2 |
| 01-14 | 01-13 | 163863 | 13/01 | 08:59 | 09:22 | 06:48 | 16:18 / 15:35 | 3.301/3.80/3.93 | 4.5339 | 4.5406 | +2/+3/+3 | 2 |

## Cross-checks (notes)
- BBG PL C close minus PAP quote (above): +0..+5bp, within the December 2Y-generic basis; no tenor >= 7bp (Dec part-2 flag rule), so no PAP-close flag. Early pieces
  (quotes before 16:00): 30 Dec 15:30, 3 Jan 15:52, 7 Jan 15:57, 10 Jan 15:35, 13 Jan 15:35 (noted in pap_close.note). C 30 Dec: the 31 Dec piece prints later 30 Dec
  bond quotes 3.364/3.94/3.65 (noted; pap_close stays the 15:30 quote).
- Santander EUR/PLN close minus last PAP quote (pips): 3 Jan -63, 4 Jan -32, 7 Jan -18, 10 Jan +7, 11 Jan -14, 13 Jan +67; >= 60 flagged (Dec part-1 rule): R 4, R 14.
  Every PAP quote lies inside the Santander session min-max (asserted).
- Santander PL-Bund 10Y spread vs BBG PL10Y-DE10Y (build.log): 391/387, 408/403, 407/403, 413/407, 404/405, 408/406, 409/405 (R 4..14): Santander +-1..+6bp
  (DS0432 vs the BBG generic). Note only.

## Flags (by R) - strings start with "Santander", "PAP table" or "PAP close"
- 3 Jan: Santander no table headed C (nulls, carry/derived alternatives in irs_gap_note); PAP table one interbank day late (31 Dec prints, alt edition).
- 4 Jan: Santander EUR/PLN -63 pips vs PAP; PAP table UK = 31 Dec close carried (UK holiday), JP 1D = 30 Dec close.
- 5 Jan: Santander late upload 09:32 (PDF created 09:10, after the open).
- 7 Jan: Santander no daily (nulls; carry 04/01); PAP table 6 Jan prints (10 after_C rows), no 6 Jan edition.
- 10, 11, 12 Jan: Santander late upload (09:18-09:21); 11 Jan also PAP table JP 1D = 7 Jan close (JGB holiday on C).
- 13 Jan: Santander late upload 09:18; header misprint "11/01" (values = 12 Jan) and stale FX block (eurpln nulls).
- 14 Jan: Santander late upload 09:22; EUR/PLN +67 pips vs PAP.

## Gaps
- IRS 7Y null for all R (never published). R 3 and R 7: all Santander fields null except eurpln_session.fixing (NBP 253/A/NBP/2021 4.5915; 003/A/NBP/2022 4.5672).
  R 13: eurpln_close/session min-max-open-close null.
- No substitute bank daily searched for R 3/R 7 (December found none for the same break; the R 3 alternative is the derived set above).
- 30 Dec 2021 and 5 Jan 2022 WIBOR fixings not verified (outside this agent's scope; fix agent). Jan 2022 BondSpot fixings unavailable (2022 master pending).
- Original 2022 distribution times of the Santander daily unknown (archive upload stamps used). Nothing filled from memory. Later editions/pieces/dailies (to 21 Jan
  editions, 17 Jan daily/piece) were read only to confirm C-dated values (1D/5D cols, previous-session columns, change columns); no later commentary used.

## Note for downstream (builder, January)
- Carry case (all irs pillars null) applies to **R 2022-01-03 and R 2022-01-07**, with different carry sources: R 3 -> Dec curves_pap_2 R 2021-12-23 (table headed
  22.12.2021, Codziennik of 23 Dec 2021); R 7 -> this file's R 2022-01-05 (table headed 04/01/2022, Codziennik of 5 Jan 2022). build_specs_dec.py hard-codes
  CARRY_FROM = '2021-12-23' and the "Christmas break" wording: needs a per-R carry map and wording ("no daily on 6-7 Jan 2022" for R 7). For R 3 the coordinator may
  prefer the derived 30 Dec set (irs_gap_note / derived_1230.json; mark "derived, +-1bp", CDS and spread null) - the 22.12 carry is 25-30bp stale at the front end.
- R 13: header misprint; the builder prints "table headed <C>" by default: override to say the daily printed "11/01/2022" over 12 Jan levels; eurpln_close is null.
- R 3 picks pap_table_1231_edition automatically (9 after_C rows); R 7 has 10 after_C rows and no alt: [d1, None, ...] path.
- src_label: "LSEG/Refinitiv end-of-day interbank bid rates in the Santander Bank Polska daily (Codziennik) of <R>, archived at erste.pl" (irs_src.publisher).
- Benchmarks for every R: y2 DS1023, y5 PS1026, y10 DS0432 (pap_close.bonds keyed by these tickers).

## Files
- Raw parses: erste_raw.json, paptab_raw.json, fx_raw.json, xcheck_obs.json, derived_1230.json; logs build.log, chain.log, papcopy.log, schema_check.log,
  schema_check_wide.log, sim_builder.log.
- Downloads: dl/erste_archiwum.html, dl/erste (PDF, .hdr, .txt, probes p*.bin), dl/si/list (listing pages 2799-2834 + all_links.txt), dl/si/tab, dl/si/fx, dl/nbp, dl/ust.
- Scripts: erste.py, chain.py, paptab.py, xcheck.py, papcopy.py, fxparse.py, build.py, schema_check.py, sim_builder.py. Run: `python3 -I scripts/erste.py dl/erste erste_raw.json;
  python3 -I scripts/paptab.py dl/si/tab paptab_raw.json; python3 -I scripts/fxparse.py dl/si/fx fx_raw.json; python3 -I scripts/chain.py erste_raw.json; python3 -I scripts/build.py $W;
  python3 -I scripts/schema_check.py curves.json <Dec 2021 curves_pap_1/2>; python3 -I scripts/sim_builder.py curves.json`.
