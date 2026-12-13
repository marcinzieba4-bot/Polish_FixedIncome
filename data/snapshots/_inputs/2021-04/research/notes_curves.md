# Working notes: April 2021 curves (session M04; seed R 2021-03-31 + 20 April reports)
Output: curves.json in this folder, keyed by R (21 R: 2021-03-31 ... 2021-04-30). Schema = 2026-11/research/curves_pap_1.json. Top-level key order:
C, irs, fra, cds5y, pl_bund_10y, eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src, irs_gap_note, [flags], pap_table, [pap_table_0402_edition], pap_close,
wibor_daily (new, last).

**Schema check (schema_check.log; scripts/schema_check.py against every 2026 curves_pap_*.json): 1 expected "error", no type errors.**
- The one order error is `pap_close.bonds`: 4 keys (PS0123, OK0423, DS0726, DS1030) instead of the template's 3. Both 2Y tickers are kept because the PAP FX/FI 2Y
  line switched PS0123 -> OK0423 on 6 Apr. The key set is the same in every R, null where not quoted. This deviation is deliberate.
- The only new paths are `wibor_daily.*`: {header_date, on, tn, sw, 2w, 1m, 3m, 6m, 1y}, the Santander WIBOR table as printed (header date as printed).
- Every null leaf has a 2026 precedent:
  - pl_bund_10y null: R 1 Apr.
  - eurpln_close null with session leaves null except the fixing: R 6 Apr.
  - fx_header_date null: R 6 Apr.
- Alt edition key: `pap_table_0402_edition` (R 6 Apr). Its key order is url, published, columns, array_order, rows, why, as for the 2026 alt editions.
- Builder replay: for all 21 R, the PL value the builder reads equals c_close (current col, or d1 if after_C).
  - after_C count in the main R 6 Apr table: 2 (PL, TR), which is <= 3, so the main table is used.

## Sources / access (all fetched 8 Dec 2026)
- **Santander Bank Polska "Codziennik"** (archived at erste.pl).
  - Archive copy: SP/dl/erste_arch.html, groups 03-2021 (24 items) and 04-2021 (21 items).
  - Ids: dl/ids.tsv. PDFs, HTTP headers and pdftotext -layout output: dl/erste/<R>.{pdf,hdr,txt}.
  - All issues used are the Polish ones. 28 Apr also has an English issue (id 162491, 09:21), not used.
  - The upload stamp in the URL = HTTP Last-Modified + 2h (CEST).
- **No daily dated 2 Apr or 5 Apr exists.** The 6 Apr issue (id 162425) has 2 pages: text and calendar only, no market tables.
- **Uploads after the 09:00 open**: recorded in irs_src.upload only, not flagged (2026 practice for 1-24 min cases).
  - 31 Mar 09:28, 1 Apr 09:22, 6 Apr 09:14, 12 Apr 09:10, 13 Apr 09:11, 14 Apr 09:01, 15 Apr 09:19, 16 Apr 09:06, 19 Apr 09:13, 21 Apr 09:12.
  - The PDFs themselves were created 06:12-06:55Z (08:12-08:55 CEST), except 6 Apr (07:11:56Z).
- **Footnote and source in every table issue:** "**Informacje odnoszą się do stawek kupna na rynku międzybankowym na koniec dnia" (bid);
  "Źródło: Refinitiv, Datastream" (asserted).
- **Header formats:** dd.mm.yyyy or dd/mm/yyyy, recorded as printed. Rate header = FX "Poprzednia sesja" header = C in every R issue (asserted).
- **NBP API table A**, EUR and USD (dl/nbp). Every Santander fixing equals the NBP fixing of C (asserted).
  - Note: NBP also fixed on Good Friday 2 Apr (064/A, 4.5933), which is not a C.
- **PAP/Bloomberg yield table EXISTS in 2021** on strefainwestorow.pl at /wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw. The slug has no
  "-tabela"; that slug 404s in 2021.
  - It appears every weekday, including Good Friday 2 Apr (07:28). 5 Apr and 29 Mar are 404.
  - Published 07:28-07:44 CEST. No stamp column in any 2021 edition. The column header is the R date.
  - Rows: PL, HU (3Y/5Y/10Y), CZ, TR, IE, IT, PT, ES, DE, FR, UK, JP, US. Footer: "Rentowności dla typowych obligacji, podane za agencją Bloomberg".
  - Fetched editions: 26 Mar, 30 Mar-5 May (dl/si/tab).
  - **So no construction from Bundesbank/BoE/spreads was needed; the table is used as in 2026.**
- **PAP FX/FI pieces** ("DZIEŃ NA FX/FI: ...", 1-2 per day).
  - Located from listing pages ?page=3250-3330 (dl/si/list/all_links.txt), 29 Mar-5 May; 42 pieces in dl/si/fx.
  - The afternoon piece of C is used (first quote column at or after 15:00).
- **US Treasury daily par yield CSV 2021** (dl/ust): used only to cross-check the US rows.
- **BondSpot fixing yields:** 2021-master/fixing_history_2020-08-24_2021-12-30.json, read only.

## Method
**irs, fra, cds5y, pl_bund_10y, eur_irs, usd_irs, eurpln:** read from the R-dated issue (tables headed C).
- cds5y = PL CDS 5Y USD. pl_bund_10y = PL "Spread 10L".
- IRS 7Y is null everywhere (irs_gap_note).
- Stale check (stale.log, scripts/stale.py): each level vs the previous table and its change column, plus identical-block detection.

**wibor_daily:** the WIBOR table of the same issue.

**pap_table:**
- Current col check: compared with the next edition's 1D col (xcheck.log). EU/CEE/UK rows match on every C, so current col = C close.
- JP (14:30 JST) and US (01:30 New York) are live morning quotes: d1 = 1D col = C close.
- **Bloomberg PL generics vs BondSpot C fixings:**
  - 2Y ~ OK0423, +0..+5bp. PS0123 is close too (-2..+7), so the 2Y bond is not certain.
  - 5Y = DS0726 (+0..+3bp; not PS1026, which runs -4..-11).
  - 10Y = DS1030 (-1..+2bp).
- **TR 2Y** is often not refreshed: its current col repeats while the next edition's 1D col differs. Row notes only.

**pap_close:** the afternoon FX/FI piece of C.
- y2: PS0123 until C 1 Apr, OK0423 from C 6 Apr (benchmark switch in the 6 Apr 09:48 piece; "*Dane dla serii PS0123" footnote at 16:18).
- y5 = DS0726, y10 = DS1030.
- In every note: the next piece's previous-session column, the BondSpot C fixings, the Bloomberg PL close and the Santander EUR/PLN close.
- Flag rules: >= 5bp from Bloomberg, or >= 50 pips from the Santander close.

## Per-R flags
- **R 1 Apr: pl_bund_10y = null.** The Santander spread column under the 31.03 header is an exact reprint of the 30.03 one, change columns included.
  - CDS and rates moved, so they are fresh.
  - Santander EUR/PLN close 4.6297 is 173 pips below the PAP 16:14 quote 4.6470. Quarter-end, late fall; the PAP 1 Apr 09:29 quote is 4.6343. Kept and flagged.
- **R 6 Apr (C 1 Apr): holiday issue without tables.**
  - irs 2/5/10 = 0.56/1.33/1.89 and spread 193 come from the in-window 6 Apr text ("w czwartek").
  - **DERIVED** (level minus change, from the 7 Apr issue tables headed 06.04, read only for C-dated values):
    - irs 1/3/4/8, fra, eur_irs, wibor_daily.
    - usd_irs: its base date is uncertain (US traded 2 and 5 Apr).
    - The derived 2/5/10 agree with the text within 1bp.
  - cds5y 37 (unchanged level, change 0).
  - eurpln_close null; session leaves null; fixing = NBP 063/A 4.6239.
  - irs_src points at the 7 Apr issue; fx_header_date null.
  - **PAP:** the R edition carries:
    - 1 Apr closes for the EU/UK/CZ rows;
    - HU = an exact copy of the 2 Apr row;
    - PL 2Y = a holiday print 0.11 (1 Apr close 0.08); PL is after_C;
    - TR = the 5 Apr close (after_C);
    - JP/US with 1D = 5 Apr.
  - d1/c_close come from the 2 Apr 07:28 edition, which is in the window and included as pap_table_0402_edition.
  - **US c_close is approximate:** the 2 Apr current col 0.16/0.90/1.67, because its 1D col is a stale 31 Mar close. CMT 1 Apr is 0.17/0.90/1.69.
  - pap_close = the 1 Apr 16:02 piece. The 2 Apr 12:54 holiday piece is noted, not used.
- **R 7 Apr:**
  - Santander change columns span 1 -> 6 Apr; spread/CDS changes are all 0.
  - The PAP PL 1D col is the holiday print.
  - The FX/FI 2Y benchmark switched.
- **R 9 Apr:** pap_close 2Y is 5bp below Bloomberg (different 2Y bonds).
- **R 12 Apr:** Santander spread change columns (PL -3, HU -6, IT +4) do not match the day-on-day differences. Level kept.
- **R 13 Apr, 15 Apr, 26 Apr:** Santander EUR/PLN close vs PAP quote: +55, -54 and -94 pips. Kept as published.
- **R 30 Apr (C 29 Apr = Showa Day):** JP c_close = the 28 Apr close (from the 29 Apr edition current col). The 1D col holds a bad 2Y print (-0.03).

## Other observations (not flagged)
- **PL CDS** is 37 in every table of the period (change 0); likewise HU 64. It is a low-frequency or stale Refinitiv field, but there is 2026 precedent for using it.
- **Spread jumps of exactly +10:** PT 58 -> 68 (15.04 table) and FR 25 -> 35 (29.04 table). These are probably benchmark rolls in Refinitiv; they are not used.
- **Santander bond table (not in schema):** 2L WS0922, 5L DS0725, 10L DS1030. The 5L alternates 0.85/0.94 on consecutive days (8-13 Apr), which looks noisy. Not used.
- **pap_close vs Bloomberg PL:** -2..-5 / 0..-2 / -2..+1bp (2Y/5Y/10Y).
- **15 Apr 17:04 piece:** its column headers read "czwartek 16.20 / środa 9.14 / środa 16.20" (the middle label should be czwartek). The quotes used are the first column, 16:20.
- **22 and 23 Apr pieces:** an earlier column carries "*Dane z 21.04.2021" / "22.04" footnotes. The C quote itself is fresh.

## Gaps
- No C-dated Santander FX block for 1 Apr; the PAP 15:40 quote is the C-dated alternative.
- US IRS base date for R 6 Apr is uncertain.
- The US 1 Apr NY close is not in any PAP edition.
- Some days have only one FX/FI piece in the listing (7, 14, 20, 21, 22, 26, 29 Apr). An afternoon piece exists for every C.

## Scripts (scripts/), run from this folder
erste.py dl/erste erste_raw.json; stale.py erste_raw.json; paptab.py dl/si/tab paptab_raw.json; xcheck.py paptab_raw.json; fxparse.py dl/si/fx fx_raw.json;
build.py . (asserts, flags, notes; build.log); schema_check.py curves.json <2026 curves_pap_*.json>. get.sh = curl with retries (strefainwestorow resets connections).
