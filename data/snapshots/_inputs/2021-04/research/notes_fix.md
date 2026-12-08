# Working notes: April 2021 fixings (session M04, agent "fix")
C = 30, 31 Mar; 1, 6, 7, 8, 9, 12, 13, 14, 15, 16, 19, 20, 21, 22, 23, 26, 27, 28, 29 Apr 2021 (21).
All pages fetched 2026-12-08 (~12:50-13:05 UTC). Later-published files were read only for rows dated C. Times are Warsaw (CEST, UTC+2).

Output: fixings.json (this folder). Schema of 2026-11/research/fixings.json, checked by scripts/verify_schema.py (verify_schema.out): RESULT PASS with documented deviations only.
- Top keys: by_date, notes (no `polstr` block in 2021, by design).
- Every record kind has the template key set and order. Added keys: wibor.tn, wibor.2w, wibor.wibid.tn, wibor.wibid.2w (inserted after on / sw).
- Types: wibor/wibid on/sw are float (all tenors fixed in 2021; the template has null there). fpc[notraded].last_trade_date is null for 5 PFR lines that never traded (template str).
- 21 by_date keys = the C list exactly; 12 notes; no nulls outside fpc.

Builder: scripts/build.py (-> core.json, checks.txt), scripts/finalize.py (notes -> fixings.json), scripts/verify_schema.py.
Parsers: parse_erste.py (pdftotext -layout -> erste_parsed.json), bubor.py, cat_parse.py (-> cat_parsed.json, cat2020_parsed.json), br_cmp.py (-> br_parsed.json), br_fetch.sh.
.xls files (MNB, Catalyst) were converted with LibreOffice headless (conv/) and read with openpyxl (pip install of xlrd was not permitted). All Python run with -I. Raw downloads in dl/ (erste/, gpwb/, mill/, other/, cat/, cat2020/, br/, stooq/), page renders in img/.

## Sources
- WIBOR/WIBID PRIMARY: GPW Benchmark annual file https://gpwbenchmark.pl/pub/BENCHMARK/files/WIBID_WIBOR/roczne/WIBID_WIBOR_stawki_referencyjne_2021.pdf (from gpwbenchmark.pl/roczne; Last-Modified 12 Jan 2022 16:12 GMT; 8 scanned pages, image only, no text layer, no tesseract). Rows 26 Mar-30 Apr were rendered (pdftoppm, rotated) and transcribed by eye into gpwb_2021_transcribed.tsv. Columns WIBID/WIBOR O/N, T/N, SW, 2W, 1M, 3M, 6M, 1Y.
  - gpwbenchmark.pl responded fine (no timeout). dane-opoznione is a rolling current-year table; dane-historyczne says daily history is supplied on request (dane.historyczne@gpw.pl). The companion WIBID_WIBOR_Fixing_2021.pdf (1 page) was downloaded but not needed.
  - stooq.pl: JavaScript proof-of-work browser check page (not bypassed); the CSV endpoint drops the connection. bankier.pl 403 (not tried again).
- WIBOR cross-check: Santander Bank Polska daily (Codziennik) of C+1, archived at erste.pl (own downloads, browser UA, -L). Header 'Rynek stopy procentowej' = C on every issue with tables. 336 checks (level + value-minus-change vs previous fixing, 8 tenors, 21 issues incl. chain base 162417), 0 mismatches.
  - C -> id: 30.03->162418, 31.03->162423, 01.04->162425 (NO TABLES), 06->162427, 07->162430, 08->162435, 09->162440, 12->162443, 13->162444, 14->162448, 15->162452, 16->162454, 19->162457, 20->162459, 21->162464, 22->162471, 23->162476, 26->162480, 27->162490, 28->162505, 29->162507.
  - 162425 (R=6 Apr, short post-Easter issue) has text only. For C=1 Apr only 1M 0.18 / 3M 0.21 are confirmed elsewhere (Bank Millennium daily210402.pdf, created 2 Apr 06:38 UTC). The rest of C=1 Apr WIBOR and all WIBID are single source.
  - Santander 162427 (6 Apr) changes are measured from the 2 Apr fixing (O/N 0.11 -> 0.09, -2).
  - Santander upload stamps (URL time = Last-Modified + 2h): 08:39-09:28 Warsaw on the issue date; after 09:15: 162418 (31 Mar 09:28:15), 162423 (1 Apr 09:22:09), 162448 (15 Apr 09:19:55). (For the curves agent; not used in values.)
- EURIBOR: Bundesbank BBIG1 csv, startPeriod 2021-03-01..2021-05-10 (last update 2026-12-07 13:38:48).
- PRIBOR: CNB year.txt?year=2021 (`|` split, idx 12/14/18).
- BUBOR: MNB bubor2.xls (Last-Modified 2026-12-08 10:00 GMT), sheet 2021, cols 6/9/15.
- NBP: api.nbp.pl tables A 2021-03-25..2021-05-05.
- Catalyst PRIMARY: gpwcatalyst.pl/pub/CATALYST/statystyki/statystyki_dzienne/catalyst_YYYYMMDD.xls for every weekday 28 May 2020-30 Apr 2021 (missing = no session: 11 Jun 2020, 11 Nov, 24, 25, 31 Dec 2020, 1, 6 Jan, 2, 5 Apr 2021). Header date = C in all C files; Last-Modified 16:34-17:52 GMT on C.
- Catalyst cross-check: biznesradar notowania-historyczne (FPC0427, FPC0630, FPC0733, FPC1140, FPC0328): 129/129 traded bond-days (1 Mar-30 Apr) agree on OHLC and volume; no rows on no-trade days. FPC0725 page is 404 (matured 2025). PFR not checked.

## Holidays (what the data show)
- Good Friday 2 Apr: Polish working day but GPW closed. GPWB fixed WIBOR/WIBID (row 2021-04-02) and NBP published 064/A/NBP/2021; no Catalyst file. Easter Monday 5 Apr: nothing anywhere.
- FLAG: by_date is keyed by C=1 Apr as instructed, but the 2 Apr WIBOR (O/N 0.11, T/N 0.09, SW 0.10, 2W 0.16, 1M 0.18, 3M 0.21, 6M 0.25, 1Y 0.25; WIBID O/N -0.07, T/N -0.09, SW -0.05, 2W -0.04, 1M -0.01, 3M 0.01, 6M 0.05) and NBP 064/A (2 Apr) were public before R=6 Apr. Coordinator to decide what R=6 Apr shows.
- CZ and HU holidays 2 and 5 Apr: not C. EURIBOR/TARGET closed 2 and 5 Apr: not C. No PRIBOR/BUBOR fallback in April.

## WIBOR / WIBID
- O/N 0.09-0.11, T/N 0.09-0.10, SW 0.10-0.11, 2W 0.16, 1M 0.18, 3M 0.21, 1Y 0.25 flat; 6M 0.25 -> 0.24 from 15 Apr (Santander shows -1 on 162452).
- WIBID as published, no convention: spread 20bp on 2W/3M/6M/1Y; 1M 19bp (WIBID -0.01) except 20bp on 8 Apr (-0.02); O/N 15-19bp, T/N 17-19bp, SW 15-16bp. WIBID 1Y = 0.05 on every C (not stored; no schema key).
- Transcription risk: values read by eye; WIBOR confirmed by Santander on 20/21 C, WIBID single source throughout.

## Catalyst (fpc)
- 14 lines: FPC0427, FPC0630, FPC0725, FPC0733, FPC1140, FPC0328 (GPW RR, nominal 1,000) and PFR0324, PFR0325, PFR0925, PFR0627, PFR0330, PFR0927, PF10927, PFR0827 (GPW ASO, nominal 1,000,000; last four in the file from 23 Mar). Not included: FPC0631 (listed 11 May), PFR1227/PFR0228 (unlisted).
- vol = session volume; turnover_pln = session value (thous.) x 1000 (incl. accrued). No block trades on any C. Off-session 27 Apr: FPC0328 4,007 bonds at 99.565 (PLN 3,989,570), not in vol.
- Traded C count: FPC0427 12, FPC0630 14, FPC0725 10, FPC0733 14, FPC1140 17, FPC0328 10; PFR none.
- traded=false: close = last trade close (= official closing/reference price on C in every case). FPC0725 not traded 1-12 Apr (last 31 Mar).
- PFR staleness: PFR0627 last 11 Feb 2021 (103.00), PFR0325 16 Feb 2021 (103.50), PFR0324 4 Aug 2020 (102.19; beyond ~2 months). PFR0925, PFR0330, PFR0927, PF10927, PFR0827: no session trade ever up to C -> close = GPW reference price (99.73, 103.33, 99.89, 99.29, 99.87), last_trade_date null, last_trade_vol 0. Treat PFR closes as non-market.
- Ranges (traded): FPC0427 101.00-102.20, FPC0630 99.00-100.90, FPC0725 100.91-101.50, FPC0733 96.00-98.48, FPC1140 98.30-99.80, FPC0328 98.70-100.00. Median volumes 201 / 267 / 381 / 10 / 10 / 50 (FPC0733 and FPC1140 thin, small prints).

## Other
- EURIBOR 3M -0.545..-0.534; PRIBOR 3M 0.36; BUBOR 3M 0.77-0.79; NBP EUR 4.5330-4.6603, USD 3.7657-3.9676, CHF 4.1189-4.2119. NBP EUR/USD = Santander fixing column on all 20 issues with tables.
- Single-source fields: WIBID (all), WIBOR non-1M/3M on C=1 Apr, EURIBOR, PRIBOR, BUBOR, NBP CHF, Catalyst FPC0725 and PFR lines.
