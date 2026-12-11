# Working notes: January 2022 fixings (agent "fix")
C = 30 Dec 2021; 3, 4, 5, 7, 10, 11, 12, 13, 14, 17, 18, 19, 20, 21, 24, 25, 26, 27, 28 Jan 2022 (20; no seed, chains from the 30 Dec 2021 report).
All sources fetched 2026-12-10 between 13:59 and 14:14 UTC. Later-published files were read only for the rows dated C. Warsaw time = CET (UTC+1) throughout.

Output: fixings.json (this folder), schema of 2021-12/research/fixings.json: `{by_date: {C: {wibor, euribor, pribor, bubor, nbp_fx, fpc}}, polstr: {}, notes: [20 strings]}`.
Schema check: scripts/verify_schema.py -> verify_schema.out. RESULT PASS against the December 2021 file (top keys, record keys, key order, leaf types per record kind incl. fpc traded / not-traded / never-traded). No new deviations versus December: no `9m` (not fixed in 2022 either), `tn` present, 15 fpc lines, polstr {}. Null leaves: 120 = last_trade_date/last_trade_vol of PFR0927, PF10927, PFR0827 on 20 C; none elsewhere.

Scripts (scripts/, all python3 -I; xlrd 2.0.1 in pylib/): cat_parse.py -> cat_parsed.json (+ new-listing diff); parse_erste.py -> erste_parsed.json; others.py -> others.json (EURIBOR/PRIBOR/BUBOR/NBP); build.py -> core.json + checks.txt; finalize.py (notes) -> fixings.json; verify_schema.py; peek.py. Transcriptions: wibor_transcribed_2022.tsv (3-31 Jan), wibor_transcribed_2021_tail.tsv (30-31 Dec). Raw downloads in dl/: w/ (GPWB PDFs + crops), erste/, cat/, br/, oth/.

## Sources
- WIBOR/WIBID: GPW Benchmark annual tables
  - https://gpwbenchmark.pl/pub/BENCHMARK/files/WIBID_WIBOR/roczne/WIBID_WIBOR_stawki_referencyjne_2022.pdf (Last-Modified 13 Jan 2023 16:49:26 GMT; CreationDate 12 Jan 2023). January = page 1 (not rotated). Crops dl/w/c_La/Lb/Ra/Rb.png, c_jan31.png.
  - ..._2021.pdf (Last-Modified 12 Jan 2022 16:12:08 GMT) for C = 30 Dec: page 7, rotated 90 deg; crops dl/w/c21_L.png, c21_R.png.
  - Both scanned, no text layer, read visually. Columns: WIBID/WIBOR ON, TN, SW, 2W, 1M, 3M, 6M, 1Y. No 9M in 2022.
  - ACCESS: gpwbenchmark.pl answers intermittently with "Empty reply from server" (curl 52) - the 2021 file failed for ~15 minutes after two successful downloads, then worked. Use browser UA, `--http1.1`, `Accept: */*`, `Accept-Language: pl`, and retry with pauses. The 2021 monthly file (WIBID_WIBOR_Fixing_2021.pdf) was not re-fetched (not needed).
- Cross-check: Santander Bank Polska daily (Codziennik) of 3-31 Jan 2022, archived at erste.pl (group `01-2022`; https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL, -L, browser UA). Issues: 3, 4, 5, 10, 11, 12, 13, 14, 17, 18, 19, 20, 21, 24, 25, 26, 27, 28, 31 Jan; none on 7 Jan; none between 23 Dec 2021 and 3 Jan. Last-Modified 07:52-08:48 GMT (08:52-09:48 CET) on the issue date.
- Monthly averages: WIBID_WIBOR_Fixing_2022.pdf (row "styczen 2022").
- EURIBOR: Bundesbank BBIG1 csv (last update 2026-12-10 13:15:24), `&startPeriod=2021-12-20&endPeriod=2022-02-05`.
- PRIBOR: CNB year.txt?year=2021 / 2022 (idx 12/14/18).
- BUBOR: MNB bubor2.xls sheets 2021 / 2022 (cols 6/9/15; date column is an Excel serial in 2022).
- NBP: https://api.nbp.pl/api/exchangerates/tables/A/2021-12-27/2022-02-01/
- Catalyst: gpwcatalyst.pl/pub/CATALYST/statystyki/statystyki_dzienne/catalyst_YYYYMMDD.xls (still .xls, same layout as 2021). Non-session days 302.
- Catalyst cross-check: biznesradar.pl/notowania-historyczne/FPC0427,18; FPC0328,17-18; FPC0733,19; FPC0630,22-23; FPC0631,25; FPC1140,24 (page numbers as of 2026-12-10). FPC0725: 404.

## WIBOR checks
- Santander 'Stawki WIBOR' table = previous fixing day: 144/144 direct matches on 18 C (all except 30 Dec and 5 Jan); value - change = previous fixing: 144/144 on 18 C incl. 30 Dec (from the 3 Jan issue) and 5 Jan (from the 10 Jan issue). Every C has a second source for WIBOR.
- First January issue (3 Jan, id 163830) is headed 31/12/2021: WIBOR table = 31 Dec fixing, FX fixing = NBP 254/A of 31 Dec. The transcribed GPWB 31 Dec row matches it on all 8 tenors.
- 13 Jan issue (163862) has a wrong header date (11/01/2022); values are the 12 Jan fixing.
- Monthly average January 2022: transcription means within +-0.005 on all 16 columns (20 rows 3-31 Jan).
- WIBID single source; WIBOR-WIBID 0.28-0.30 ON/TN, 0.20 SW..1Y (0.19 SW on 11 and 12 Jan).
- Levels: ON 1.76 (30 Dec), 1.56 (3 Jan) .. 2.14 (28 Jan); 1M 2.18 -> 2.60; 3M 2.51 -> 2.99; 6M 2.82 -> 3.44; 1Y 3.10 -> 3.65. 5 Jan fixing (after the 4 Jan MPC decision): ON +30bp, TN +18bp. 26 Jan: 6M +11bp, 1Y +10bp.

## Other fixings
- EURIBOR, PRIBOR, BUBOR: rows on every C (also 31 Dec and 6 Jan); no fallback. 29 Dec values reproduce the December file exactly (sanity check of the parsers).
- NBP: tables 253/A/NBP/2021 (30 Dec), 001/A/NBP/2022 .. 019/A/NBP/2022. Santander fixing column = NBP(C) on 36/36 EUR/USD values (18 C). 30 Dec and 5 Jan EUR/USD and CHF on all C single source.

## Catalyst findings
- Header date = C in all 20 files; Last-Modified on C 17:40-18:34 GMT (18:40-19:34 CET); no late file.
- No new BGK FPC / PFR line in January 2022 (instrument-list diff 29 Dec-31 Jan). New listings were corporate/municipal/covered bonds plus treasury PS0527 (from the 18 Jan file, GPW RR and BS RR) - noted for the master session (first Catalyst listing date, not a MoF publication).
- FLAG: off-session trade FPC0725 on 11 Jan 2022 (500 bonds, 908.61 PLN/bond, PLN 454,305), not included in fpc (session values only).
- Traded days (of 20 C): FPC0725 20, FPC0630 19, FPC0631 17, FPC0427 16, FPC0328 8, FPC1140 5, FPC0733 4; PFR 0.
- No-trade close = last trade close = Catalyst closing = reference price on every C (checked). Chain seeded from the December 29 Dec record (whose closes my parse of catalyst_20211229.xls reproduces).
- PFR: no trades; last trades unchanged from December; PFR0927/PF10927/PFR0827 never traded (reference 99.89/99.29/99.87). PFR0827 accrued reset in the 7 Jan file.
- Thin/erratic: FPC0733 -3.99 (30 Dec, 1,032 @ 81.00), +2.99 (3 Jan, 5 bonds); FPC1140 -4.51 (3 Jan), -5.49 (17 Jan, 51 @ 77.00), +2.00 (26 Jan, 1 bond); FPC0328 +1.51 (12 Jan), -1.89 (26 Jan).
- biznesradar: 69/69 traded bond-days identical (OHLC + volume) for six FPC lines; no row on their 51 no-trade bond-days. FPC0630/FPC0631/FPC1140 have history pages now (December said none), so their not-traded notes use the cross-checked variant; FPC0725 and PFR keep the "not cross-checked" variant.

## Gaps and flags
- WIBOR/WIBID transcribed by eye from scanned PDFs; WIBOR confirmed on all 20 C by Santander (30 Dec and 5 Jan via the change column only); WIBID relies on transcription + monthly averages + spread checks.
- No 9M tenor in 2022; 2W not output.
- Off-session FPC0725 trade 11 Jan (excluded; clean/dirty basis of the price unclear).
- FPC0733 and FPC1140 stale on most C; PFR stale on all C (three never traded).
- NBP CHF, EURIBOR, PRIBOR, BUBOR single source.
- gpwbenchmark.pl flaky (empty replies); retry with pauses.
- polstr empty by design.
