# Working notes: March 2021 curves, agent curves1 (swap-market part; 24 R: seed 2021-02-26 + R 1-31 Mar 2021)
Output: curves.json in this folder, keyed by R (24 R). Per R: C, irs, fra, cds5y, pl_bund_10y, eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src,
irs_gap_note, [flags]. pap_table / pap_close (and alt editions) are DROPPED: agent curves2 does them (template keys otherwise mirrored, same order/types).

**Schema check (schema_check.log): 0 errors.** scripts/schema_check.py: strict top-level key order, key order of every dict, required paths and leaf types per
path, against all 20 curves_pap_*.json of 2026 (Jan-Nov) with pap_* keys removed. Null leaves used (irs/7, cds5y) have 2026 precedents.

## Source
Santander Bank Polska "Codziennik" (Polish daily, 3 pages, Author "Santander Bank Polska", Title "Santander Codziennik", Producer Microsoft Word 2016),
archived at https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum (groups "02-2021"/"03-2021"; fetched 8 Dec 2026, 5.2 MB, one try, HTTP 200).
publisher = "Santander Bank Polska Codziennik (archived at erste.pl)" (Erste Bank Polska did not exist in 2021). Only the page-2 market tables
("Poprzednia sesja na rynku FX <date>", "Rynek stopy procentowej <date>": bonds, "Stawki IRS na rynku miedzybankowym**" PL/US/EZ 1,2,3,4,5,8,10L,
"Stawki FRA**" 1x4..6x12, "Miary ryzyka fiskalnego": CDS 5Y USD + 10Y spread to Bund) were read; no commentary.
- Side: footnote "**Informacje odnosza sie do stawek kupna na rynku miedzybankowym na koniec dnia" = BID, interbank, end of day; source line
  "Zrodlo: Refinitiv, Datastream" (asserted in every R daily). side = "bid".
- Download: https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (curl -L, browser UA); irs_src.url = archive's time<stamp> form.
- Group 03-2021 = 24 items: the 23 dailies (one per Polish session, 1-31 Mar) + id 162413 = "Tygodnik ekonomiczny" 26 Mar (2 pages, created 14:43 CET,
  uploaded 16:19 CET; not a daily, not used). No missing issue, no reprint, no duplicate daily.
- R -> id: 02-26 162311; 03-01 162317, 02 162320, 03 162323, 04 162326, 05 162330, 08 162354, 09 162364, 10 162371, 11 162372, 12 162374,
  15 162380, 16 162389, 17 162391, 18 162392, 19 162396, 22 162400, 23 162406, 24 162409, 25 162410, 26 162411, 29 162414, 30 162417, 31 162418.
  Audit only: 24/25 Feb (162305/162309), all Jan-Feb 2021 dailies (dl/erste_aud), 1 Apr 162423.

## Timing (irs_src.created = PDF CreationDate, raw D:...+01'00' -> UTC; upload = URL time stamp = HTTP Last-Modified + 1h CET / +2h CEST, asserted)
All 2021 stamps are the original 2021 uploads. Upload after 09:00 recorded in irs_src.upload; flagged when > 25 min:
- **R 19 Mar: created 11:49:24 CET, uploaded 11:51:07 CET (2h51 after the open)**; the cover story is the 19 Mar 10:00 industry/PPI release. Tables headed
  18.03.2021 and chain-consistent -> values used, flagged.
- Flagged (values used): R 23 Mar 09:33:47 (33 min), R 24 Mar 09:30:37 (30), R 25 Mar 09:31:54 (31), R 26 Mar 09:41:47 (41), R 31 Mar 09:28:15 CEST (28).
- Recorded only (0-10 min): R 2, 3, 5, 8, 9, 11, 12, 15, 17, 18, 22, 30 Mar. Others before 09:00.

## Headers
Rate header and FX header equal C in all 24 R dailies (asserted). Formats vary day to day: m/d/yyyy (2/25/2021, 3/15-3/17/2021), dd/mm/yyyy
(26/02, 01/03, 05/03, 08/03-11/03, 19/03/2021), dd.mm.yyyy (others). dd/mm strings with both fields <= 12 (01/03, 05/03, 08/03, 09/03, 10/03, 11/03)
are ambiguous in isolation; resolved as dd/mm (the m/d reading would be a future or Jan date). Headers kept verbatim in irs_src.header_date / fx_header_date.
Decimal points throughout. (Audit: the 4 Jan 2021 daily is headed 12/31/2019 - mislabelled year; outside the window.)

## Checks (scripts/checks.py -> checks.log, checks.json; chain 4 Jan .. 1 Apr)
- IRS PL/US/EZ, FRA, WIBOR and bond change columns = day-on-day level differences within +-1bp in every daily of the chain. No rate block is an exact copy
  of the previous table (WIBOR blocks identical 9->10 Mar and 25->26 Mar: WIBOR flat, plausible; not used here).
- FX: min <= open, close <= max; EURPLN close / USDPLN close = EURUSD close within 0.0015; the "fixing" column = NBP table A of the header date
  (EUR and USD) in every R (api.nbp.pl, dl/nbp).
- PL-Bund spread: Santander 10L (DS1030) minus spread vs Bundesbank 10Y par yield (BBSIS Svensson, dl/bbk) within -2..+5bp every C. 10L tracks the BondSpot
  DS1030 fixing (+0..+4bp; master bondspot_fixing_full).
- Spread change column mismatches: 29.03 table 182 with change 0 vs 186 the day before (flag R 30 Mar, level kept); (audit 31.03 table 187 change +5 =
  same as 30.03: probably a repeated change cell; outside the deliverable).

## Flags / nulls
- **cds5y null for R 26 Feb .. 29 Mar (22 R): STALE.** The PL CDS 5Y USD cell prints 50 with change 0 in every daily from 4 Jan to 29 Mar 2021 (tables
  31 Dec .. 26 Mar): a frozen Datastream series, not a C-dated level. Flag in each R.
- **R 30 Mar / 31 Mar: cds5y = 37** (29.03 table: change -13, first move since >= 31 Dec; 30.03 and 31.03 tables 37/0). Kept as printed, flagged as
  unverified (no other C-dated CDS source reached).
- irs "7": null in every R (no 7Y in the table; irs_gap_note standard text). eur_irs/usd_irs keys 1,2,3,4,5,8,10 as in the template.
- Bond table labels (not used): "WS0922 (2L)" prints 0.06-0.20 vs BondSpot WS0922 fixing -0.03..0.04 (+8..+20bp), "DS0725 (5L)" 0.82-0.93 vs DS0725
  fixing 0.51-0.69 (+20..+30bp): the 2L/5L rows evidently track other (generic) bonds -> labels mislabelled. 10L = DS1030 consistent. Note only.
- No other source was needed: every R daily has the IRS/FRA tables in the 2026 form.

## Files
- dl/erste_archiwum.html, dl/ids_all.tsv (Jan-Apr 2021 items), dl/ids.tsv, dl/erste (PDF, .hdr, .txt), dl/erste_aud (Jan-Feb + 1 Apr), dl/nbp, dl/bbk.
- scripts: ids.py, fetch.sh, erste.py (parser -> erste_raw.json / erste_raw_aud.json), checks.py, build.py (asserts headers=C, footnote, NBP fixing,
  FX consistency, URL stamp = Last-Modified), schema_check.py. cal.json = R->C map from the brief.
- Logs: checks.log, build.log, schema_check.log. stooq (EUR/PLN cross-check) connection reset by proxy: not used.
Run: python3 -I scripts/ids.py dl/erste_archiwum.html > dl/ids_all.tsv; scripts/fetch.sh dl/ids.tsv dl/erste; pdftotext -layout;
python3 -I scripts/erste.py dl/erste erste_raw.json; (same for dl/erste_aud); python3 -I scripts/checks.py; python3 -I scripts/build.py;
python3 -I scripts/schema_check.py curves.json <2026 curves_pap_*.json>.
