# Working notes: July 2021 curves (R 30 Jun seed + 22 July R; C 29 Jun - 29 Jul 2021)
Output: curves.json in this folder, keyed by R (23 R). Schema = 2026 curves_pap_*.json minus pap_table/pap_close (done by the "pap" agent):
C, irs, fra, cds5y, pl_bund_10y, eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src (url, created, upload, header_date, fx_header_date, side,
side_note, publisher), irs_gap_note, [flags]. irs_src.fx_header_date kept because every 2026 template carries it.
Schema check (scripts/schema_check.py, schema_check.log): strict top-level and sub-dict key order + leaf types vs 2026-09 curves_pap_1.json: 0 errors;
vs all 2026 curves_pap_1/2 files: 0 errors. Nulls used: irs['7'] every R; pl_bund_10y in R 26 Jul (template precedents exist).

## Source (all fetched 8 Dec 2026, HTTP 200)
- Santander Bank Polska "Codziennik" (Polska Gospodarka i Rynki Finansowe), archived at erste.pl, groups "06-2021"/"07-2021"/"08-2021" of SP/dl/erste_archiwum.html
  (scripts/ids.py -> dl/ids_all.tsv; NB the archive lists one PDF for EVERY weekday; a naive regex that swallows the next item shows only every other day).
  URL https://www.erste.pl/regulation_file_server/time<stamp>/download?id=<id>&lang=pl_PL. Fetched 28 Jun - 3 Aug (27 PDFs: 28/29 Jun base, 2/3 Aug audit).
  Ids by R: 30-06 163254, 01-07 163258, 02-07 163266, 05-07 163269, 06-07 163273, 07-07 163274, 08-07 163279, 09-07 163282, 12-07 163291, 13-07 163300,
  14-07 163301, 15-07 163306, 16-07 163308, 19-07 163310, 20-07 163315, 21-07 163320, 22-07 163324, 23-07 163325, 26-07 163327, 27-07 163333,
  28-07 163344, 29-07 163349, 30-07 163359; audit 02-08 163361, 03-08 163364. **A daily exists for every R.**
- PDFs: Author "Santander Bank Polska", Word 2016, 3 pages (4 pages 19-22 Jul). Page 2 holds the tables, same layout as the 2026 Erste daily:
  "Rynek walutowy" (Dzisiejsze otwarcie; "Poprzednia sesja na rynku FX <date>": min / max / otwarcie / zamkn. / fixing for EURPLN, USDPLN, EURUSD);
  "Rynek stopy procentowej <date>": "Obligacje na rynku międzybankowym" (WS0922 (2L), DS0725 (5L), DS1030 (10L), % and change bp),
  "Stawki IRS na rynku międzybankowym**" (1L,2L,3L,4L,5L,8L,10L x PL/US/EZ, level + change; **no 7Y**), "Stawki WIBOR" (O/N..1Y),
  "Stawki FRA (na rynku międzybankowym)**" (1x4, 3x6, 6x9, 9x12, 3x9, 6x12), "Miary ryzyka fiskalnego" (CDS 5Y USD and "Spread 10L*" for PL, FR, HU, ES, IT,
  PT, IE, DE; "*spread 10-letnich obligacji skarbowych do 10-letnich Bundów"). Footnote "**Informacje odnoszą się do stawek kupna na rynku międzybankowym na
  koniec dnia" -> **side = bid** (IRS and FRA; end of day, interbank), "Źródło: Refinitiv, Datastream" (2026: LSEG). No mid quotes anywhere.
- Header formats: dd/mm/yyyy (dailies up to 9 Jul and 2-3 Aug), dd.mm.yyyy (12-30 Jul); stored as printed. FX header = rate header = C in every R daily (asserted).
- PDF CreationDate (UTC) 06:10-07:10Z; **URL upload stamps are mostly after 09:00 CEST** (only 30 Jun, 1, 2, 6, 7 Jul before 09:00): late by 2-51 min, recorded
  in irs_src.upload as "(late: N min ...)" as in 2026 (not flagged; content = C closes). PDF itself created after 09:00 CEST on 20 Jul (09:01:58) and
  23 Jul (09:10:27; upload 09:51:02); noted in upload.
- NBP API table A (EUR, USD 25 Jun - 2 Aug): every Erste/Santander "fixing" = NBP fixing of C (EUR and USD; scripts/xcheck.py, xcheck.log).
- Bundesbank BBSIS 10Y curve yield (reference only): implied Bund leg (10L minus spread) - BuBa = +0..+7bp every C (benchmark vs curve basis).
- Bank Millennium daily 29 and 30 Jul 2021 (bankmillennium.pl, created 06:41Z / 06:43Z on R): used only to identify the 10Y benchmark roll and to cross-check
  PL IRS levels (Millennium/Refinitiv 29 Jul: 2Y 0.70, 5Y 1.34, 10Y 1.69 vs Santander 0.70/1.34/1.67; 28 Jul 5Y 1.24 = Santander).

## Stale / reprint checks (scripts/stale.py, stale.log)
Chain 25.06 -> 28.06 -> ... -> 29.07 -> 30/07 -> 02/08. For every transition: day-on-day level differences vs printed change columns for PL/US/EZ IRS, FRA,
WIBOR, bonds, spreads; exact-copy tests per block. Result: **no stale IRS/FRA block in July 2021** (every PL/US/EZ IRS and FRA change column matches the level
difference within +-1bp; no block identical to the previous issue). WIBOR blocks identical on several days = genuinely unchanged fixings (rates flat).
- **R 26 Jul (C 23 Jul): the "Spread 10L" column is a copy of the 22.07 column (all 7 values and change columns), CDS column beside it updated -> pl_bund_10y
  null (flag)**; derived 197 (27 Jul daily 195 minus -2) given in the flag for reference only. cds5y 46 kept.
- **R 29 Jul (C 28 Jul): 10Y benchmark roll DS1030 -> DS0432** in the Refinitiv generic behind the 10L row (label not changed) and the PL spread: 10L +15bp,
  spread 213 (+15) vs commentary "long end +3bp"; Millennium 29 Jul: long end +17bp to 1.70% "przede wszystkim ze zmiany benchmarku (na papier DS0432)".
  Kept (2026 PS1031 precedent), flagged R 29 and R 30 (218, DS0432 basis).
- **R 6 Jul (C 5 Jul, US holiday)**: US IRS NOT a copy (0..+2bp moves, consistent change column; London-hours print), kept, flagged as Erste note.
  R 7 Jul US IRS -1..-8 (6 Jul UST rally) consistent.
- **R 13 Jul**: EUR/PLN session min 4.5107 for 12 Jul is ~370 pips below the open (USD/PLN min also odd), commentary has no dip -> bad tick, kept as printed, flagged.
- Spread oddities not affecting PL: 19.07 ES spread +10 vs change +3; 27 Jul FR/IT/ES/PT change columns vs printed 23.07 (reprint effect).
- 30 Jul commentary says IRS up "only 2bp in the further segments" while the table prints +4/+8/+9/+9/+10/+10/+7 (change column consistent; levels match
  Millennium/Refinitiv 29 Jul); table kept, not flagged (commentary vs table).
- CDS PL 46/47 all month, change column mostly 0 (HU 64 -> 55, -9, on 6 Jul).
- Holidays: UK none; PL none; US 5 Jul (above). CZ 5-6 Jul irrelevant here.

## Flags (by R)
- 6 Jul: Erste note, US IRS on US holiday (kept).  - 13 Jul: Erste FX min bad tick.  - 26 Jul: stale 10Y spread -> pl_bund_10y null.
- 29 Jul: 10Y benchmark roll to DS0432 (spread +15 mostly roll).  - 30 Jul: spread on DS0432 basis.  All other R: no flags.

## Gaps
- IRS 7Y null for all R (not printed). pl_bund_10y null for R 26 Jul. Nothing derived into the main fields; nothing filled from memory.

## Note for downstream
- 2021 levels are low (PL IRS 0.3-1.9%, EZ IRS negative short end, FRA 0.21-0.88): formatting must handle negative eur_irs values.
- R 2021-07-26: "PL-Bund spread not available (the 26 Jul issue reprinted the 22 Jul spread column)"; CDS sentence ok (cds5y 46) - write_facts_nov.py drops the
  sentence when either is missing.
- R 2021-07-29/30: do not report a 15bp spread widening / 10Y jump on 28 Jul; benchmark roll DS1030 -> DS0432.
- Bond table labels (not output): 2L WS0922, 5L DS0725, 10L DS1030 (label) throughout.

Files: dl/erste (PDF + .txt), dl/nbp, dl/buba, dl/millennium; erste_raw_all.json (full parse incl. WIBOR, bonds, all CDS/spreads, FX for EUR/USD/EURUSD);
scripts/ids.py, erste.py, stale.py, xcheck.py, build.py, schema_check.py; logs stale.log, xcheck.log, build.log, schema_check.log.
Run: `python3 -I scripts/ids.py ../dl/erste_archiwum.html 06-2021,07-2021,08-2021`; curl ids; pdftotext -layout; `python3 -I scripts/erste.py dl/erste
erste_raw_all.json; python3 -I scripts/stale.py erste_raw_all.json; python3 -I scripts/xcheck.py; python3 -I scripts/build.py; python3 -I scripts/schema_check.py curves.json <templates>`.
