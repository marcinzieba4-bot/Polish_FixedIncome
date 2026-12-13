# Working notes: September 2021 fixings (C = 30 Aug, 31 Aug; 1-3, 6-10, 13-17, 20-24, 27-29 Sep 2021; 23 C)
All files fetched 2026-12-08. Later-published files/archives were used only to read the rows dated C.
Output: fixings.json (same folder). Schema checked by scripts/verify_schema.py against 2026-09/research/fixings.json: PASS.
- Top keys by_date/polstr/notes; `polstr` = {} (no POLSTR/WIRON in 2021). by_date[C] keys = wibor, euribor, pribor, bubor, nbp_fx, fpc in template order; types identical, no nulls.
- Allowed 2021 differences: wibor adds `tn`, `2w`; wibid adds `tn`, `2w`, `1y`. Tenor order on, tn, sw, 2w, 1m, 3m, 6m, 1y. **No `9m`: WIBOR/WIBID 9M was not fixed in 2021** (no column in the GPWB 2021 file or in the Santander table).
- fpc traded / no-trade records have exactly the template key sets (no-trade: close, vol, traded, last_trade_date, last_trade_vol, note).
Run order: parse_santander.py (dl/erste dl/erste_list.txt santander_parsed.json), cat_parse.py (pylib dl/cat <tickers> cat_parsed.json), parse_br.py (dl/br br_parsed.json), build.py (-> core.json, checks.txt), finalize.py, verify_schema.py. xlrd 2.0.1 in pylib/. fetch_back.sh = Catalyst lookback downloader. Raw downloads in dl/.

## Sources and how they were read
- WIBOR/WIBID PRIMARY: GPW Benchmark annual file https://gpwbenchmark.pl/pub/BENCHMARK/files/WIBID_WIBOR/roczne/WIBID_WIBOR_stawki_referencyjne_2021.pdf (listed on gpwbenchmark.pl/roczne; Last-Modified 12 Jan 2022 16:12 GMT). 8 scanned pages (JPEG only, no text layer, no tesseract). Page 5 (2021-08-18..2021-10-12) deskewed by 0.44 deg (dl/img/st4_rot.png) and read visually in strips; transcription scripts/wibor_transcribed.txt (16 columns WIBID/WIBOR x ON, TN, SW, 2W, 1M, 3M, 6M, 1Y per the page-1 header).
  - Caution: the raw scan is skewed (right side ~half a row lower); reading it undeskewed shifts the 6M/1Y columns by one row. The deskewed read matches the second source exactly.
  - Not usable: gpwbenchmark dane-opoznione (2026 rolling table), dane-historyczne (2021 history only on request), roczne/Fixing/WIBID_WIBOR_Fixing_2021.pdf (1-page scan, not the rates), stooq.pl/stooq.com (connection reset), bankier.pl (403), investing.com (403).
- WIBOR cross-check: Santander Bank Polska daily (Codziennik) of C+1, archived at erste.pl (archive groups 08-2021, 09-2021), table "Stawki WIBOR" (ON, TN, SW, 2W, 1M, 3M, 6M, 1Y; no WIBID). URL https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL.
  C -> id: 30.08->163419 (issue 31 Aug), 31.08->163423, 01.09->163427, 02->163428, 03->163431 (issue Mon 6 Sep), 06->163435, 07->163437, 08->163438, 09->163440, 10->163445 (issue Mon 13 Sep), 13->163448, 14->163451, 15->163453, 16->163454, 17->163456 (issue Mon 20 Sep), 20->163497, 21->163563, 22->163583, 23->163589, 24->163593 (issue Mon 27 Sep), 27->163597, 28->163598, 29->163601 (issue 30 Sep). 163610 (1 Oct, C=30 Sep) not used. 163592 (24 Sep 16:42) is the weekly Tygodnik.
  Every issue's tables are headed with C. **184/184 WIBOR values identical** (23 C x 8 tenors). NBP fixing column EUR/USD = NBP table A of C on all 23 C (46/46).
  File-server stamps 08:48-09:27 Warsaw on the issue date, except 163589 (24 Sep 09:54:55). Formats: dd.mm.yyyy on 163419-163427, 163448, 163451; dd/mm/yyyy otherwise.
- EURIBOR: api.statistiken.bundesbank.de/rest/data/BBIG1/D.D0.EUR.MMKT.EURIBOR.M01+M03+M06+M12.BID._Z?format=csv&startPeriod=2021-08-20&endPeriod=2021-10-05 ("Stand vom 07.12.2026 13:38:48"). Every C has a value.
- PRIBOR: CNB year.txt?year=2021 (`|` split; idx 12/14/18 = 3M/6M/1Y; PRIBID columns empty in 2021). No row on Tue 28 Sep (St Wenceslas Day) -> 27 Sep fixing (1.17/1.45/1.64) with src remark.
- BUBOR: https://www.mnb.hu/letoltes/bubor2.xls sheet "2021" (cols 6/9/15; Excel serial dates; Last-Modified 8 Dec 2026 10:00 GMT). Row on every C; no fallback.
- NBP: https://api.nbp.pl/api/exchangerates/tables/A/2021-08-25/2021-10-01/?format=json. 167/A (30 Aug)..189/A/NBP/2021 (29 Sep).
- Catalyst PRIMARY: gpwcatalyst.pl/pub/CATALYST/statystyki/statystyki_dzienne/catalyst_YYYYMMDD.xls (2021 layout = 2026 layout: sheet "instrumenty" col 2 accrued, 11 close, 12 reference, 14-16 open/low/high, 19 #trades, 20 volume, 21 value thous., 22-23 block; header statystyka!K5 = C in all 23). Month list: POST year=2021&month=MM to /ajaxindex.php?action=BSDailyStatistics&start=list&format=html&ajax2=1&lang=PL.
  Last-Modified on C for all 23 C files (16:43:13-18:10:25 UTC). FPC on GPW RR (nominal 1,000), PFR on GPW ASO (nominal 1,000,000); one row per line.
  Lookback: all daily files 2020-05-27..2021-09-29 (340 files; a 302 = no session) to find last_trade_date for no-trade C.
  Off-session sheet: FPC prints only on 19 Jul (FPC1140 5,000 @1001.36 PLN), 26 Jul (FPC0630 6,000) and 23 Aug (FPC0630 1,499); none on a C; none for PFR.
- Catalyst cross-check: biznesradar notowania-historyczne/FPC0630 (29 pages): 13/13 traded C identical OHLC+vol, no row on its 10 no-trade C. biznesradar then refused connections (proxy "ws_closed_mid_exchange") for the other tickers; FPC0725 404 (matured). Other lines single source (official file).

## Access
- curl default UA fine for gpwbenchmark, erste (-L), bundesbank, cnb, mnb, nbp, gpwcatalyst (POST + files). biznesradar blocks after ~35 quick requests (0.5 s spacing): use >=2 s spacing next time.
- The WIBOR annual PDF needs visual reading: extract with `pdfimages -j`, rotate +0.44 deg (PIL), crop 8-9 rows per strip.

## Holidays (what the data show)
- No Polish holiday in the window: WIBOR, NBP table, Catalyst session, Santander issue for every C.
- CZ Tue 28 Sep: PRIBOR fallback to 27 Sep (src string). HU: none on a C. UK 30 Aug, US 6 Sep: no stored series affected (EURIBOR fixed both days).

## WIBOR
- ON 0.08 (24 Sep)-0.11 (16, 20, 21 Sep); TN 0.09-0.11; SW 0.10, 2W 0.16, 1M 0.18 on every C.
- 3M 0.22 (30 Aug), 0.23 (31 Aug-1 Sep), 0.24 (2-29 Sep). 6M 0.25 (30 Aug), 0.26, 0.27, 0.28 (2-17 Sep), 0.29 (20-24 Sep), 0.30 (27 Sep), 0.31 (28-29 Sep). 1Y 0.39 (30 Aug) -> 0.42 (2-6 Sep) -> 0.43 (7-13 Sep) -> 0.44 (14 Sep) -> 0.45 (15-24 Sep) -> 0.46/0.47/0.48 (27/28/29 Sep).
- WIBOR-WIBID: 0.20 for 2W..1Y and 0.16-0.18 for ON/TN/SW on every C (sanity check passes).

## Other fixings
- EURIBOR 1M -0.563..-0.552, 3M -0.551..-0.541, 6M -0.530..-0.517, 12M -0.501 (31 Aug)..-0.486 (27 Sep). Single source.
- PRIBOR 3M 0.98 -> 1.20, 6M 1.19 -> 1.47, 1Y 1.38 -> 1.66 (steady rise). Single source.
- BUBOR 3M 1.60 (30 Aug-8 Sep) -> 1.57 (9-10 Sep) -> 1.64 (20 Sep) -> 1.72 (22 Sep) -> 1.78 (28 Sep); 6M 1.64-1.85; 12M 1.85-2.00. Single source.
- NBP EUR 4.5067 (2 Sep)-4.6308 (22 Sep); USD 3.7998-3.9684 per Santander fixing columns; CHF single source.

## Catalyst findings
- Lines in fpc (quasi_master lines with catalyst_listing): FPC0427, FPC0630, FPC0725, FPC0733, FPC1140, FPC0328, FPC0631, PFR0324, PFR0325, PFR0627, PFR0330.
- LEFT OUT: PFR0925, PFR0927, PF10927, PFR0827: no session trade ever from listing to 29 Sep 2021 (close column = reference/admission price only). PFR1227/PFR0228 unlisted.
- Traded C (of 23): FPC0725 19, FPC0630 13, FPC0631 10, FPC0427/FPC1140/FPC0328 7, FPC0733 6, PFR0325 1 (21 Sep, 5 bonds @100.80), PFR0324/PFR0627/PFR0330 0.
- Very stale last trades: PFR0324 4 Aug 2020 (102.19, 10); PFR0325 11 May 2021 (102.25, 2) until 21 Sep; PFR0627 20 Jul 2021 (99.00, 5); PFR0330 6 Jul 2021 (97.50, 2); FPC0733 16 Aug (98.99, ONE bond) for C 30 Aug-7 Sep.
- No-trade close = official closing = reference price on every no-trade bond-day (checked).
- Moves: FPC0733 98.99 -> 96.90 (8 Sep, 524) -> 95.01-96.24; FPC1140 97.51 (31 Aug) -> 98.94 (13 Sep, 20) -> 95.50 (27 Sep, 1 bond); FPC0630 98.00 -> 96.20; FPC0427 98.60-99.80; FPC0328 97.00-98.19; FPC0725 99.75 -> 98.84; FPC0631 98.55-98.95.
- Large: FPC0630 27 Sep 6,549; FPC0725 max 6,200; FPC0631 8 Sep 5,001 and 1 Sep 3,234; FPC0328 24 Sep 2,300.

## Gaps
- No `9m` tenor (not fixed in 2021). PFR0925/PFR0927/PF10927/PFR0827 left out (never traded).
- Single-source: WIBID, EURIBOR, PRIBOR, BUBOR, NBP CHF, Catalyst lines other than FPC0630.
- WIBOR primary is a visual read of a scan; fully corroborated by Santander (184/184).
