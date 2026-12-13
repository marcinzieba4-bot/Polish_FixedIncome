# Working notes: February 2022 fixings (agent "fix")
C = 28, 31 Jan; 1, 2, 3, 4, 7, 8, 9, 10, 11, 14, 15, 16, 17, 18, 21, 22, 23, 24, 25 Feb 2022 (21, incl. the seed C = 28 Jan).
All sources fetched 2026-12-10 between 13:59 and 14:10 UTC. Later-published files were read only for the rows dated C (plus the Jan/Feb 2022 monthly averages). Warsaw time = CET (UTC+1) throughout.

Output: fixings.json (this folder), schema of 2021-12/research/fixings.json: `{by_date: {C: {wibor, euribor, pribor, bubor, nbp_fx, fpc}}, polstr: {}, notes: [20 strings]}`.
Schema check: scripts/verify_schema.py -> verify_schema.out. RESULT PASS (top keys, record keys, key order, leaf types per record kind; strict int/float signature identical). No structural deviation from the December 2021 template:
- wibor/wibid keep `tn`; no `9m` key: WIBOR/WIBID 9M was NOT fixed in Jan-Feb 2022 (absent from the GPWB 2022 daily table header and the 2022 monthly-average table). 2W exists in the source but is not output.
- fpc = the same 15 Catalyst-listed quasi lines (7 BGK FPC incl. the FPC0631 floater + 8 PFR). No new FPC/PFR line listed on Catalyst by 25 Feb 2022.
- fpc[never traded]: last_trade_date/last_trade_vol null for PFR0927, PF10927, PFR0827 (63 bond-days, 126 null leaves; none elsewhere).
- polstr = {}.

Scripts (scripts/, all run under python3 -I; xlrd 2.0.1 in pylib/): parse_erste.py -> erste_parsed.json; cat_parse.py -> cat_parsed.json (30 Dec 2021-25 Feb 2022); parse_br.py -> br_parsed.json; avgcheck.py (monthly averages); build.py -> core.json + checks.txt; finalize.py (notes) -> fixings.json; verify_schema.py. Raw downloads in dl/: w/ (GPWB PDFs + crops), erste/, cat/, br/, oth/ (NBP, Bundesbank, CNB, MNB).

## Sources
- WIBOR/WIBID: GPW Benchmark annual table https://gpwbenchmark.pl/pub/BENCHMARK/files/WIBID_WIBOR/roczne/WIBID_WIBOR_stawki_referencyjne_2022.pdf (Last-Modified 13 Jan 2023 16:49 GMT). Scanned image PDF (no text layer, no OCR): rows 3 Jan-28 Feb read visually from 400-dpi crops (dl/w/c0a, c0b, c1-c4 .png) into wibor_transcribed_2022.tsv. Columns: WIBID/WIBOR ON, TN, SW, 2W, 1M, 3M, 6M, 1Y. Page 1 = 3 Jan-24 Feb, page 2 starts 25 Feb.
  - Not usable: stooq.pl (connection reset), stooq.com (JS challenge). A first fetch of gpwbenchmark.pl with a browser UA got an empty reply; plain curl works.
- Cross-check: Santander Bank Polska daily (Codziennik) of 28 Jan-28 Feb 2022, archived at erste.pl (https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL, -L, browser UA). Archive groups are spelled `01-2022` / `02-2022`. Every session day has an issue (unlike December 2021). Last-Modified 08:02-08:34 GMT (09:02-09:34 CET) on the issue date.
- Monthly averages: https://gpwbenchmark.pl/pub/BENCHMARK/files/WIBID_WIBOR/roczne/Fixing/WIBID_WIBOR_Fixing_2022.pdf (scanned; rows "styczen 2022", "luty 2022" only).
- EURIBOR: Bundesbank BBIG1 csv (last update 2026-12-10 13:15:24).
- PRIBOR: CNB year.txt?year=2022 (idx 12/14/18).
- BUBOR: MNB bubor2.xls sheet 2022 (cols 6/9/15; Last-Modified 2026-12-10 10:00 GMT).
- NBP: https://api.nbp.pl/api/exchangerates/tables/A/2022-01-24/2022-02-28/ (tables 019/A..039/A for the C).
- Catalyst: gpwcatalyst.pl/pub/CATALYST/statystyki/statystyki_dzienne/catalyst_YYYYMMDD.xls (.xls, 2021 layout; non-session days 31 Dec, 6 Jan answer 302).
- Catalyst cross-check: biznesradar.pl/notowania-historyczne/FPC0427,18; FPC0328,17; FPC0733,19; FPC0630,22; FPC0631,24-25; FPC1140,24. FPC0725: 404.

## WIBOR checks
- Santander table 'Stawki WIBOR' (O/N..1Y, 8 tenors) issued C+1 = the C fixing: 176/176 values match on 21 C + the chain base (C 27 Jan); value - change = previous fixing on every tenor (176/176). Ids: 163901 (C 28 Jan), 163910, 163911, 163919, 163921, 163924, 163929, 163931, 163934, 163935, 163939, 163944, 163946, 163948, 163953, 163957, 163963, 163965, 163988, 164005, 164013 (C 25 Feb); 163893 chain base.
- Quirk: issue 163946 (16 Feb) labels its rates block "14/02/2022" but carries the 15 Feb fixing (matches; chain consistent). Issue 163988 (24 Feb) has no parsable rates-date label; table = 23 Feb fixing.
- Monthly averages: Jan (20 rows) and Feb (20 rows) means match the published averages within +-0.005 on all 16 columns.
- WIBID: single source; WIBOR-WIBID = 0.20 on SW..1Y on every C row, 0.29-0.30 on ON/TN. (11-12 Jan SW spread 0.19: not C, as read.)
- Levels: ON 2.03 (31 Jan) .. 2.68 (25 Feb); 1M 2.60 -> 3.09; 3M 2.99 -> 3.59; 6M 3.44 -> 3.99; 1Y 3.65 -> 4.19. ON jumps 2.15 -> 2.62 on 9 Feb (first fixing after the 8 Feb MPC decision).

## Other fixings
- EURIBOR: values on every C. 12M -0.459 (28 Jan) .. -0.283 (14 Feb); jump 3 -> 4 Feb after the ECB of 3 Feb. 3M -0.552..-0.516.
- PRIBOR: rows on every C; 3 Feb C = pre-hike; 4 Feb 3M 4.51 -> 4.74 after the CNB hike of 3 Feb.
- BUBOR: rows on every C (bubor.date = C); 3M 4.48 -> 4.87, front end up from 22 Feb (MNB decision 22 Feb).
- NBP: EUR/USD fixing column of the Santander daily = NBP(C) on 44/44 values (incl. chain base); CHF single source.
- No PRIBOR/BUBOR/EURIBOR fallback was needed on any C.

## Catalyst findings
- Header date = C in all 21 files; Last-Modified on C 17:40-18:34 GMT (before R); no late file.
- No block trade for any quasi line on any C; one off-session trade FPC0725 on 11 Jan (500 bonds, PLN 454,305; not a C).
- Traded days (of 21 C): FPC0631 21, FPC0725 19, FPC0630 15, FPC0427 13, FPC0328 8, FPC1140 7, FPC0733 3; PFR lines 0.
- No-trade closes = last trade close (C closing = reference price = last trade close in every case, checked by build.py).
- PFR: no trade in any file 30 Dec 2021-25 Feb 2022; last trades carried from the December 2021 lookback (PFR0324 4 Aug 2020, PFR0325 7 Oct 2021, PFR0925 22 Oct 2021, PFR0627 20 Jul 2021, PFR0330 6 Jul 2021); PFR0927, PF10927, PFR0827 never traded -> close = reference (99.89 / 99.29 / 99.87), last_trade_date null. Stale; not market levels.
- Thin/erratic: FPC0733 87.00 (3 Feb) / 82.00 (4 Feb); FPC1140 79.00 -> 74.85 (4 Feb) -> 73.20 (24 Feb); 24 Feb broad dip (FPC0427 87.21, FPC0630 82.50, FPC0725 90.00, FPC0328 85.00).
- Coupons: no FPC coupon/accrued reset in the C files; PFR0827 accrued reset in the 7 Jan file (not C).
- biznesradar: 67/67 traded bond-days identical (OHLC + volume) for FPC0427/0328/0733/0630/0631/1140; no row on their no-trade C. FPC0725 and PFR single source. (December found no page for FPC0630/0631/1140; they had pages this time, so their notes use the cross-checked string.)

## Gaps and flags
- WIBOR/WIBID transcribed by eye from a scanned PDF: all 21 C WIBOR confirmed by Santander (8 tenors); WIBID relies on the transcription plus the monthly-average/spread checks.
- No 9M tenor in Jan-Feb 2022; 2W not output.
- Santander issues are published at ~09:00-09:35 CET on C+1 = after a pre-open R: cross-check only.
- FPC0733 stale on 18/21 C; FPC1140 on 14/21; PFR lines stale on all C (three never traded).
- NBP CHF, EURIBOR, PRIBOR, BUBOR single source; FPC0725 Catalyst single source.
- New 2022 BGK/PFR issues (unlisted) not researched here (none listed on Catalyst by 25 Feb): plfacts topic.
- polstr empty by design.
