# Working notes: February 2021 curves, part 1 (R 29 Jan (seed), 1-5, 8-12, 15 Feb 2021; C 28, 29 Jan, 1-5, 8-12 Feb)
Output: curves.json in this folder, keyed by R (12 R). Same per-R schema as 2026-11/research/curves_pap_1.json. Top-level key order: C, irs, fra, cds5y,
pl_bund_10y, eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src, irs_gap_note, flags, pap_table, pap_close (flags present on every R, because of the CDS
flag). scripts/schema_check.py compares every record, section, pap_table row and pap_close with the 2026-11-09 template record (key sets, key order, value
types): **0 issues** (schema_check.log).

Deviations from the template (documented, deliberate):
- `cds5y` = null on every R (stale field, see A). Type int in the template; null is the template's own convention for unusable cells.
- `pap_close.bonds` keys = the 2021 PAP FX/FI benchmarks `PS0123`, `DS0726`, `DS1030` with their C quotes (the template keys OK0128/PS0131/DS1035 did not exist
  in 2021; the builder does not read `bonds`).
- `irs_src.header_date` / `fx_header_date` are copied as printed: "29/01/2021" style in the 1-5 Feb dailies, "28.01.2021" style otherwise (asserted = C).
- `irs_src.publisher` = "Santander Bank Polska Codziennik (daily of D Mon 2021, archived at erste.pl)". **build_specs** hard-codes the label "LSEG ... Erste
  Bank Polska Codziennik": for 2021 it must say "Refinitiv end-of-day interbank bid rates in the Santander Bank Polska Codziennik of D Mon 2021 (archived at
  erste.pl)".
- pap_table rows have `stamp: null` throughout (the 2021 table has no stamp column, as in the unstamped 2026 editions); `columns[0]` is the edition date
  converted from the printed "2021-01-29" to "29.01.2021".

## A. Santander daily (Codziennik), archived at erste.pl (main irs/fra/pl_bund_10y/eur_irs/usd_irs/eurpln values)
- Archive https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum (fetched 8 Dec 2026, 5.2 MB, browser UA): groups "01-2021" (19 items), "02-2021" (20
  items); one item per Polish business day; every R of this part has an item. Download URL /regulation_file_server/time<YYYYMMDDhhmmss>/download?id=<id>.
  The publisher in the PDF is Santander Bank Polska ("Polska Gospodarka i Rynki Finansowe - Codziennik"; footer Santander Bank Polska S.A.).
- Layout = the 2026 Erste layout (page 2): "Poprzednia sesja na rynku FX <C>" (min/max/otwarcie/zamkn./fixing for EURPLN, USDPLN, EURUSD), "Rynek stopy
  procentowej <C>": bonds (WS0922 2L, DS0725 5L, DS1030 10L), "Stawki IRS na rynku międzybankowym**" PL/US/EZ 1,2,3,4,5,8,10L with change cols, WIBOR,
  "Stawki FRA**" 1x4,3x6,6x9,9x12,3x9,6x12, "Miary ryzyka fiskalnego" (CDS 5Y USD + 10Y spread to Bund for PL, FR, HU, ES, IT, PT, IE, DE).
- **Convention: bid.** Footnote "**Informacje odnoszą się do stawek kupna na rynku międzybankowym na koniec dnia" (end-of-day interbank bid) on IRS and FRA;
  source line "Źródło: Refinitiv, Datastream". Asserted present in every daily. No 7Y IRS (irs["7"] = null).
- Header dates: rate table and FX block headed C in every R daily (asserted). From 15 Feb the PDF uses decimal commas (parser normalises).
- **Stale/reprint checks** (scripts/stale.py, stale.log, dailies 28 Jan-16 Feb): no IRS, FRA or FX table identical to the previous daily; every PL/US/EZ IRS
  and FRA level change equals the next daily's change col within 1bp. One note: the 15 Feb daily prints spread 175 with change +1 vs 172 the day before (level
  kept; it equals the Bloomberg PL10Y-DE10Y gap of 12 Feb, 175).
- **CDS stale (flag on every R):** PL 5Y CDS = 50 with change 0 in every daily checked (4 Jan, 15 Jan, 28 Jan-16 Feb, 26 Feb 2021); HU 64/0 (59/0 on 26 Feb, a
  level change with a zero change col). Not a C-dated quote, so cds5y = null; printed value kept in irs_gap_note. The other CDS rows (IT, ES, PT) move.
- **pl_bund_10y** (Santander 10Y spread) vs Bloomberg PL10Y-DE10Y from the PAP table: 0..-2bp every day (172/172, 168/168, 167/167, 168/168, 168/167, 169/168,
  171/171, 170/171, 170/171, 171/172, 172/174, 175/175).
- **Upload/creation times** (URL stamp = Last-Modified, CET; PDF CreationDate UTC): 29 Jan 08:58 (07:27Z), 1 Feb 09:01, 2 Feb 09:00, 3 Feb 08:56, 4 Feb 08:58,
  5 Feb 08:52, 8 Feb 09:17, 9 Feb 09:26 (07:43Z), **10 Feb 10:04:57 (PDF 09:04:11Z = 10:04 CET): flagged, values used**, 11 Feb 09:13, 12 Feb 09:11, 15 Feb 09:09
  (08:08Z). Uploads a few minutes after 09:00 are recorded only (2026 precedent).
- EUR/PLN: Santander close vs the last PAP FX/FI quote of C (taken 15:14-16:45) differs by -77..+81 pips (the PAP quotes are mid-afternoon); not flagged.
- Santander bond table (not used): 2L WS0922, 5L DS0725, 10L DS1030 (DS1030 = BBG 10Y within 1bp).

## B. PAP/Bloomberg "Rentowności obligacji wybranych państw" (pap_table)
- strefainwestorow.pl did publish the table in 2021, under the slug **/wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw** (no "-tabela"), source line
  "Rentowności dla typowych obligacji, podane za agencją Bloomberg. (PAP Biznes)". Editions fetched: 28, 29 Jan, 1-5, 8-12, 15, 16 Feb (+3 May probe).
  R editions published 07:31-07:46 (pre-open). Rows: PL, HU (3/5/10Y), CZ, TR, IE, IT, PT, ES, DE, FR, UK, JP, US; cols current, 1D, 5D, 1M, 3M, 12M. No stamp
  column.
- **Cross-check** (scripts/xcheck.py, xcheck.log): for every EU/CEE/UK row and tenor the current col of edition R equals the 1D col of the next edition (so
  current = C close), except TR (below). JP and US differ -> live (07:40 CET = 15:40 JST / 01:40 New York); d1 = 1D col = C close (US 1D cols match the
  Bloomberg-style closes; the Treasury CMT curve differs by up to 4bp, e.g. 29 Jan 10Y 1.07 vs CMT 1.11).
- **TR:** 2Y prints 14.26 in every edition 3-15 Feb (arrays identical to the previous edition on 4, 5, 9, 10 Feb) -> flag on R 4-15 Feb (and a note flag on R 3
  Feb, whose 14.26 the 4 Feb edition's 1D col gives as 14.19). TR 5Y/10Y current cols are revised by up to 10bp in the next edition's 1D col on several days
  (row notes, post-R audit only; values kept as printed).
- **JP:** 11 Feb = Japanese holiday: the R 11 Feb row is not live (current = 10 Feb close, = 12 Feb edition 1D col; 5Y/10Y arrays identical to 10 Feb). R 12
  Feb: JP d1 = 10 Feb close carried (flag, as Nov R 4 precedent).
- **US:** R 15 Feb edition (Presidents Day): current = 1D = 12 Feb close (row note). The builder uses the Treasury curve for US anyway.
- **PL generics** (scripts/benchcheck.py, benchcheck.log, vs BondSpot fixing of C from 2021-master/bondspot_fixing_full): 2Y = PS0123 (BBG minus fixing +3..+4bp,
  +9 on 5 Feb), 5Y = DS0726 (+1..+3), 10Y = DS1030 (0..+2). No generic roll in 27 Jan-15 Feb. The same three bonds are the PAP FX/FI benchmarks.

## C. PAP Dzień na FX/FI (pap_close: last piece of C)
strefainwestorow listing /wiadomosci?page=N (8 Dec 2026): p3392 = 16 Feb ... p3395 = 12/15 Feb ... p3425 = 26 Jan (p3392-3425 fetched; slow, resets retried).
Each quote time is confirmed as the last of C by the previous-session column of a later piece (weekday + time). Quotes in 2021 are mid-afternoon (15:14-16:45).

| C | published | quotes | EURPLN | USDPLN | 2Y PS0123 | 5Y DS0726 | 10Y DS1030 | BBG-PAP (bp) | confirmed by |
|---|---|---|---|---|---|---|---|---|---|
| 28.01 | 17:18 | 15:21 | 4.5477 | 3.7510 | 0.011 | 0.54 | 1.17 | 2/3/1 | 29.01 09:44 "czwartek 15.21" |
| 29.01 | 16:36 | 15:55 | 4.5279 | 3.7273 | 0.013 | 0.55 | 1.15 | 2/1/1 | 01.02 15:46 "piątek 15.55" |
| 01.02 | 15:46 | 15:14 | 4.5064 | 3.7270 | 0.01 | 0.53 | 1.14 | 1/1/1 | 02.02 09:42 "poniedziałek 15.14" |
| 02.02 | 15:52 | 15:33 | 4.4791 | 3.7201 | 0.018 | 0.54 | 1.17 | 1/2/2 | 03.02 17:10 "wtorek 15.33" |
| 03.02 | 17:10 | 16:45 | 4.4885 | 3.7373 | 0.02 | 0.54 | 1.20 | 2/2/1 | 04.02 09:48 "środa 16.45" |
| 04.02 | 15:52 | 15:30 | 4.4942 | 3.7486 | 0.025 | 0.56 | 1.22 | 2/2/1 | 05.02 09:56 "czwartek 15.30" |
| 05.02 | 15:58 | 15:42 | 4.4866 | 3.7337 | 0.04 | 0.60 | 1.26 | **7**/2/0 (flag R 8 Feb) | 08.02 09:58 "piątek 15.42" |
| 08.02 | 15:56 | 15:28 | 4.4809 | 3.7204 | 0.11 | 0.61 | 1.26 | 1/0/0 | 09.02 16:31 "poniedziałek 15.28" |
| 09.02 | 16:31 | 16:07 | 4.4761 | 3.7027 | 0.096 | 0.60 | 1.25 | 2/1/1 | 10.02 15:52 "wtorek 16.07" |
| 10.02 | 15:52 | 15:34 | 4.4789 | 3.6910 | 0.105 | 0.61 | 1.26 | 3/2/2 | 11.02 09:50 "środa 15.34" |
| 11.02 | 15:34 | 15:15 | 4.5022 | 3.7095 | 0.09 | 0.62 | 1.27 | 3/2/1 | 12.02 09:40 "czwartek 15.15" |
| 12.02 | 16:50 | 16:18 | 4.5016 | 3.7218 | 0.08 | 0.67 | 1.32 | 3/1/0 | 15.02 09:44 "piątek 16:18" |
- Morning pieces cited in previous-session columns but absent from the listing (1 Feb 9.36, 3 Feb 9.54, 9 Feb 9.44, 10 Feb 9.52) are morning pieces, not
  later quotes; the afternoon pieces are the last of C in every case.
- Forsal.pl republishes the same pieces later (e.g. 29 Jan 17:20 vs strefainwestorow 16:36); strefainwestorow times are used.

## Flags (by R)
- All R: Santander CDS stale (cds5y null).
- 3 Feb: PAP table TR 2Y 14.26 not confirmed (note flag). 4, 5, 8, 9, 10, 11, 12, 15 Feb: PAP table TR 2Y not refreshed.
- 8 Feb: PAP close note: 15:42 PS0123 0.04 is 7bp below the BBG PL 2Y close.
- 10 Feb: Santander daily uploaded 10:04 CET (after the open; values used).
- 12 Feb: PAP table JP d1 = 10 Feb close (Japanese holiday on C).
- Not flagged: EUR/PLN Santander close vs PAP mid-afternoon quote (-77..+81 pips); TR 5Y/10Y next-day revisions; 15 Feb spread change col.

## Files
- curves.json (output); extra.json (flags, row notes, pap_close; pap_close generated by scripts/make_extra.py -> extra_auto.json); erste_raw.json, erste_aux.json
  (4 Jan, 15 Jan, 26 Feb dailies for the CDS check), paptab_raw.json, fx_raw.json; logs stale.log, xcheck.log, benchcheck.log, fxparse.log, schema_check.log.
- dl/erste_archiwum.html, dl/ids.tsv, dl/erste/*.pdf|.txt|.hdr, dl/si/*.html (PAP tables), dl/si/list/p*.html (listing), dl/si/fx/*.html (FX/FI pieces).
- Rebuild: `python3 -I scripts/erste.py dl/erste erste_raw.json; python3 -I scripts/paptab.py dl/si paptab_raw.json; python3 -I scripts/fxparse.py dl/si/fx
  fx_raw.json; python3 -I scripts/make_extra.py .` (then copy pap_close into extra.json) `; python3 -I scripts/build.py .; python3 -I scripts/schema_check.py
  <template> curves.json`.
