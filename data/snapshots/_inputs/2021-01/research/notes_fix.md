# Working notes: January 2021 fixings (agent "fix")
C = 29, 30 Dec 2020; 4, 5, 7, 8, 11, 12, 13, 14, 15, 18, 19, 20, 21, 22, 25, 26, 27, 28 Jan 2021 (20).
All pages were fetched 2026-12-08 (UTC ~12:49-13:20). Later-published pages/files were used only to read rows dated C. Times are Warsaw CET (UTC+1).

Output: fixings.json (this folder), schema of 2026-11/research/fixings.json, checked by scripts/verify_schema.py (output in verify_schema.out).
- Same top-level keys (by_date, polstr, notes) and record kinds (by_date[C], wibor, wibor/wibid, euribor, pribor, bubor, nbp_fx, fpc[traded], fpc[notraded]); key order of the common keys identical. RESULT PASS.
- Deliberate deviations: wibor + `tn` and `9m` (9m null: fixing suspended); wibid + `tn`; on/sw/tn are floats (2026-11 has null on/sw after the Oct 2026 discontinuation); fpc tickers = 2021 FPC/PFR lines; fpc[notraded] may have close/last_trade_date/last_trade_vol = null (PFR0925 never traded; PFR0627 before its first trade on 18 Jan); polstr = {}.
- 13 notes in the JSON.

Builder: scripts/build.py (argv: folder) -> core.json + checks.txt (all cross-checks); scripts/finalize.py adds notes -> fixings.json; scripts/verify_schema.py.
Helpers: parse_sbp.py (Santander WIBOR tables -> sbp_wibor.json), parse_br.py (biznesradar -> br_parsed.json), xcheck_br.py, peek_cat.py, peek_bubor.py, rot.py.
WIBOR transcription: wibor_gpwb_read.json (manual). xlrd 2.0.1 in pylib/. All scripts run under python3 -I. Downloads in dl/ (gpwb/, sbp/, other/, cat/, br/); renders in img/, text in txt/.
fpc_table.txt: one line per C with WIBOR and every fpc close/vol (`*date` = not traded, last trade date).

## Sources
- WIBOR/WIBID: GPWB annual PDFs https://gpwbenchmark.pl/pub/BENCHMARK/files/WIBID_WIBOR/roczne/WIBID_WIBOR_stawki_referencyjne_2020.pdf (p.7) and _2021.pdf (p.1). Linked from https://gpwbenchmark.pl/roczne. Scanned images (pdffonts empty, one JPEG per page), so values were read visually from 300-dpi renders rotated 90 deg (tesseract OCR was tried and is unusable because of the column shading). Last-Modified 22 Feb 2021 / 12 Jan 2022.
  - Columns: WIBID/WIBOR ON, TN, SW, 2W, 1M, 3M, 6M, (9M in 2020 only, '-' since Mar 2020), 1Y. The 2021 PDF has no 9M column. The annual monthly-average PDF (roczne/Fixing/WIBID_WIBOR_Fixing_2020.pdf, text layer) confirms 9M '-' from March 2020.
  - Not usable: stooq.pl CSV (JavaScript bot challenge, no data), gpwbenchmark dane-opoznione (rolling 12 months only), dane-historyczne (no WIBOR files).
- WIBOR cross-check: Santander Bank Polska daily (Codziennik), archived at erste.pl (`https://www.erste.pl/regulation_file_server/time<stamp>/download?id=<id>&lang=pl_PL`, browser UA, -L); ids from the archive list (group 01-2021) built by agent curves1 (SP/agent_jan_curves1/dl/ids.tsv, read only for URLs); PDFs re-downloaded into dl/sbp.
  - R -> id: 4 Jan 162038, 5 162041, 7 162042, 8 162048, 11 162055, 12 162068, 13 162073, 14 162082, 15 162086, 18 162090, 19 162095, 20 162100, 21 162102, 22 162107, 25 162110, 26 162114, 27 162115, 28 162119, 29 162120.
  - Each issue's 'Stawki WIBOR' table = the last GPWB fixing before the issue date; value and bp change match on 152/152 checks. C=30 Dec is confirmed through the 4 Jan issue's changes (it prints 31 Dec). No Santander issue 23 Dec-3 Jan, so C=29 Dec is single source. WIBID is single source (Santander prints WIBOR only).
  - Fixing column (EURPLN, USDPLN) = NBP table of the last day before the issue: 34/34 parsed lines match (4 lines not parsed due to layout).
- EURIBOR: Bundesbank BBIG1 csv, startPeriod 2020-12-01 (last update 2026-12-07 13:38:48).
- PRIBOR: CNB year.txt?year=2020 and 2021 (split `|`, idx 12/14/18).
- BUBOR: MNB bubor2.xls sheets 2020, 2021 (cols 6/9/15).
- NBP: api.nbp.pl/api/exchangerates/tables/A/2020-12-21/2021-02-01/.
- Catalyst: gpwcatalyst.pl statystyki_dzienne catalyst_YYYYMMDD.xls for every weekday 27 Apr 2020-29 Jan 2021 (needed to find last trades of sparse lines). Non-session weekdays return an HTML page: 1 May, 11 Jun, 11 Nov, 24, 25, 31 Dec 2020, 1 and 6 Jan 2021.
  - Sheet 'statystyka' cell (4,10) = header date = C on all files. Sheet 'instrumenty': FPC rows market 'GPW RR', PFR rows 'GPW ASO'; one row per ticker (no duplicates).
  - HTTP Last-Modified on C, 17:36-19:13 GMT (latest 4 Jan 19:13 GMT = 20:13 CET). Internal 'Last Saved' also on C (e.g. 29 Dec 17:43).
- Catalyst cross-check: biznesradar.pl notowania-historyczne (FPC0427 p.19-23, FPC0630 p.25-29, FPC0733 p.18-22, FPC1140 p.22-26, PFR0627 p.1): OHLC + volume identical on all 100 checked bond-days; no biznesradar row on any no-trade day. FPC0725 (matured, page gone) and PFR0324/0325/0925 (no rows) single-source.

## Holidays and the 31 Dec 2020 question
- PL: 24 Dec (GPW closed), 25 Dec, 31 Dec (no GPW/Catalyst session), 1 Jan, 6 Jan (Epiphany). None is a C.
- 31 Dec 2020: GPWB DID fix WIBOR/WIBID (ON 0.11/-0.06, TN 0.10/-0.05, SW 0.12/-0.05, 1M-1Y unchanged) and the NBP DID publish table 255/A/NBP/2020 (EUR 4.6148, USD 3.7584, CHF 4.2641; EUR +8.8 gr vs 30 Dec, typical year-end move). Both are post-C but pre-R for R=4 Jan; the Santander 4 Jan issue prints them. fixings.json keeps C=30 Dec values (254/A: EUR 4.5272). FLAG for report builders.
- EURIBOR/PRIBOR/BUBOR: rows on every C; none on 1 Jan (TARGET/CZ/HU holiday, not a C). BUBOR also has 31 Dec. No fallbacks needed; bubor.date = C on all 20 C.
- 6 Jan: no NBP table, no GPWB row, no Catalyst file.

## WIBOR
- 1M 0.20 (29 Dec-4 Jan) -> 0.19 (from 5 Jan); 3M 0.21, 6M 0.25, 1Y 0.25 on all C. WIBID 1M 0.00 -> -0.01 (from 7 Jan), 3M 0.01, 6M 0.05.
- O/N 0.07 (13 Jan)-0.10; T/N 0.08-0.10; SW 0.12 (4-5 Jan) else 0.11. WIBID O/N -0.08..-0.05, T/N -0.09..-0.05, SW -0.06 (25-27 Jan)..-0.04 (4 Jan).
- 2W: 0.17 (0.16 on 12 Jan), WIBID -0.03 (not stored).
- Transcription risk: values were read by eye; the Santander chain confirms every WIBOR value except 29 Dec, and no WIBID value. WIBID = WIBOR - 0.20 on 1M/3M/6M on every C (consistent).

## Other fixings
- EURIBOR: 1M -0.573..-0.548, 3M -0.554..-0.538, 6M -0.534..-0.520, 12M -0.513..-0.493.
- PRIBOR: 3M 0.35-0.36, 6M 0.39-0.40, 1Y 0.49.
- BUBOR: 3M 0.75, 6M 0.76, 12M 0.78 on every C.
- NBP: 253/A/2020 (29 Dec), 254/A/2020 (30 Dec), 001/A/2021 (4 Jan)..018/A/2021 (28 Jan); 20 distinct tables. EUR 4.4973 (7 Jan)-4.5497 (26 Jan); USD 3.6656 (7 Jan)-3.7699 (18 Jan); CHF 4.1505 (7 Jan)-4.2291 (18 Jan).

## Catalyst (fpc)
- Lines in fpc on all 20 C (listed by 29 Dec per quasi_master): FPC0427, FPC0630, FPC0725, FPC0733, FPC1140, PFR0324, PFR0325, PFR0925, PFR0627. Not yet listed (omitted): PFR0330, PFR0927, PF10927, PFR0827 (23 Mar 2021), FPC0328 (11 Mar), FPC0631 (11 May); PFR1227/PFR0228 never listed. Each listed line has a row in every C file.
- Trades on C (bond-days traded / 20): FPC0427 14, FPC0630 15, FPC0725 12, FPC1140 12, FPC0733 2 (29 Dec, 15 Jan; 102.50 both), PFR0627 2 (18 Jan 103.20 x7 = first ever trade; 21 Jan 102.75 x1), PFR0324 0, PFR0325 0, PFR0925 0.
- Stale / null:
  - PFR0324: last trade 4 Aug 2020 (102.19, 10 bonds) - close stale on all C.
  - PFR0325: last trade 23 Jun 2020 (102.10, 5) - stale on all C.
  - PFR0925: no trade since listing 28 May 2020 -> close null, last_trade_date null, last_trade_vol null (file reference 99.73, not used).
  - PFR0627: null on 29 Dec-15 Jan (never traded since 27 Jul 2020 listing), then 103.20 / 102.75.
  - FPC0733: stale on 18 of 20 C (last 29 Dec until 15 Jan, then 15 Jan).
- PFR nominal is PLN 1,000,000 (ASO); vol counts bonds, so PFR0627 vol 7 = PLN 7m nominal (turnover 7,300,860). FPC nominal PLN 1,000.
- Thin prints: FPC0630 1 bond on 29 Dec; FPC1140 1-2 bonds on 8 and 13 Jan; largest prints FPC0630 6,120 (28 Jan), FPC0427 2,368 (22 Jan), 1,858 (12 Jan).
- Off-session: 30 Dec FPC0630 209 bonds at PLN 1,027.01 (dirty, value 214,645) in sheet 'transakcje pozasesyjne' (the 'instrumenty' block columns show 0). Not used for close.
- FPC1140 first ever trade 17 Dec 2020 (101.00, 1 bond); 18 trading sessions to 29 Jan.

## Gaps / flags
- WIBOR/WIBID values transcribed by eye from scanned GPWB PDFs; WIBOR double-sourced for 19 of 20 C (not 29 Dec); WIBID single source.
- 9M null (not fixed).
- 31 Dec 2020 WIBOR + NBP 255/A exist (post-C, pre-R=4 Jan); not in by_date.
- PFR0925 never traded (null close); PFR0324/0325 prices 5-7 months old; PFR0627 null before 18 Jan.
- Single source: WIBID, EURIBOR, PRIBOR, BUBOR, NBP CHF, Catalyst FPC0725/PFR0324/0325/0925.
- stooq.pl unusable (JS challenge).
