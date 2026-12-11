# Working notes: March 2022 fixings (agent "fix")
C = 25, 28 Feb; 1, 2, 3, 4, 7, 8, 9, 10, 11, 14, 15, 16, 17, 18, 21, 22, 23, 24, 25, 28, 29, 30 Mar 2022 (24, incl. the seed C = 25 Feb for R = 28 Feb).
All sources fetched 2026-12-10 between 13:59 and 14:10 UTC. Later-published files were read only for the rows dated C. Warsaw time = CET (UTC+1) to 26 Mar, CEST (UTC+2) from 27 Mar.

Output: fixings.json (this folder), schema of 2021-12/research/fixings.json: `{by_date: {C: {wibor, euribor, pribor, bubor, nbp_fx, fpc}}, polstr: {}, notes: [20 strings]}`. by_date is keyed by C (as the template), not R.
Schema check: scripts/verify_schema.py -> verify_schema.out. RESULT PASS (top keys, record keys, key order and leaf types per block and per fpc record kind, same 15 tickers). Only deviation: bubor.date = 2022-03-11 on C 14 and 15 Mar (HU holidays, no BUBOR fixing).

Scripts (scripts/, run under python3 -I; xlrd 2.0.1 in pylib/): parse_erste.py -> erste_parsed.json; cat_parse.py -> cat_parsed.json (30 Dec 2021, 3 Jan-31 Mar 2022, every session); parse_br.py -> br_parsed.json; build.py -> core.json + checks.txt; finalize.py (notes) -> fixings.json; verify_schema.py; peek.py, peek_bubor.py, list_erste.py. Raw downloads in dl/: w/ (GPWB PDFs + crops), erste/, cat/, br/, oth/.

## Sources
- WIBOR/WIBID: GPW Benchmark annual table https://gpwbenchmark.pl/pub/BENCHMARK/files/WIBID_WIBOR/roczne/WIBID_WIBOR_stawki_referencyjne_2022.pdf (Last-Modified 13 Jan 2023 16:49 GMT). Scanned image PDF, no text layer: page 2 (rows 25 Feb-22 Apr) read visually from 400-dpi crops (dl/w/c*.png) into wibor_transcribed_2022.tsv. Column order in 2022: WIBID ON, WIBOR ON, WIBID TN, WIBOR TN, ... (interleaved per tenor), tenors ON, TN, SW, 2W, 1M, 3M, 6M, 1Y.
  - ACCESS TIP: gpwbenchmark.pl returns an empty reply (curl 52) when a browser User-Agent is sent; plain curl (no -A) works.
- Cross-check: Santander Bank Polska daily (Codziennik) of 28 Feb-31 Mar 2022, archived at erste.pl (https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL, -L, browser UA). 2022 group ids are zero-padded: data-item-group-id="02-2022", "03-2022". Every R in the brief has an issue (no gap, unlike late Dec 2021).
- Monthly averages: https://gpwbenchmark.pl/pub/BENCHMARK/files/WIBID_WIBOR/roczne/Fixing/WIBID_WIBOR_Fixing_2022.pdf (scanned; row "marzec 2022").
- EURIBOR: Bundesbank BBIG1 csv (&startPeriod=2022-02-20&endPeriod=2022-04-05; Stand 10.12.2026 13:15:24).
- PRIBOR: CNB year.txt?year=2022 (idx 12/14/18).
- BUBOR: MNB bubor2.xls sheet 2022 (cols 6/9/15; Last-Modified 2026-12-10 10:00 GMT).
- NBP: https://api.nbp.pl/api/exchangerates/tables/A/2022-02-21/2022-04-01/ (tables 039/A..062/A for the C).
- Catalyst: gpwcatalyst.pl/pub/CATALYST/statystyki/statystyki_dzienne/catalyst_YYYYMMDD.xls (same layout as 2021).
- Catalyst cross-check: biznesradar.pl/notowania-historyczne/FPC0427,18, FPC0328,17, FPC0733,19 (page numbers as of 10 Dec 2026; they drift as new rows are added).

## WIBOR checks
- Santander 'Stawki WIBOR' issued C+1 = the C fixing: 192/192 values match on all 24 C; value - change = previous fixing on 192/192 (chain base: issue 164005 = C 24 Feb).
- Ids: 164013 (C 25 Feb), 164025, 164026, 164028, 164034, 164041, 164046, 164048, 164054, 164055, 164057, 164061, 164066, 164068, 164070, 164074, 164079, 164080, 164082, 164083, 164090, 164096, 164100, 164101 (C 30 Mar).
- Monthly averages: means of the 23 March rows match the published March averages within +-0.005 on all 16 columns.
- WIBID: single source; WIBOR-WIBID = 0.20 on SW..1Y, 0.29-0.30 on ON/TN on every row.
- No 9M tenor in 2022 (Feb/Mar); 2W not output.
- Levels: ON 2.68 (25 Feb) .. 2.56 (4 Mar) .. 3.31 (9 Mar, after the 8 Mar MPC) .. 3.60 (30 Mar); 1M 3.09 -> 4.10; 3M 3.59 -> 4.74; 6M 3.99 -> 5.02; 1Y 4.19 -> 5.13. SW flat at 3.55 from 10 to 28 Mar.
- Santander publication stamps (HTTP Last-Modified, GMT): 07:11-09:12 on the issue date (CET 08:11-10:12; CEST 09:11-10:01 on 28-31 Mar). Latest: 4 Mar 09:12 GMT; 9 Mar 08:46 GMT. Relevant to the curve agents, not to WIBOR.

## Other fixings
- EURIBOR: values on every C. 1M -0.562..-0.517; 3M -0.534..-0.464; 6M -0.502..-0.371; 12M -0.398 (2 Mar) .. -0.103 (30 Mar).
- PRIBOR: rows on every C; 3M 4.72 -> 5.04.
- BUBOR: no fixing on 14 Mar (HU bridge day) and 15 Mar (HU holiday): bubor carries the 11 Mar fixing with bubor.date = 2022-03-11 for C 14 and 15 Mar. Extra row Sat 26 Mar (not a C). 3M 4.87 -> 6.48.
- NBP: EUR/USD fixing column of the Santander daily = NBP(C) on 48/48 values; CHF single source.

## Catalyst findings
- Header date = C in all 24 files; Last-Modified on C 16:44-19:28 GMT (no late file). No off-session or block trade for any quasi line on a C.
- No new quasi line listed by 30 Mar 2022 (same 15 lines as Dec 2021; no new BGK fund bonds on Catalyst).
- Traded days (of 24 C): FPC0631 24, FPC0725 23, FPC0630 21, FPC0427 19, FPC0328 18, FPC1140 13, FPC0733 11; PFR lines 0 (no PFR session trade at all 30 Dec 2021-30 Mar 2022).
- No-trade closes = last trade close (C closing = reference = last trade close in every case, checked).
- PFR last trades unchanged from the 2021 file (fallback to the 2021-12 fixings.json 29 Dec record): PFR0324 4 Aug 2020, PFR0325 7 Oct 2021, PFR0925 22 Oct 2021, PFR0627 20 Jul 2021, PFR0330 6 Jul 2021; PFR0927/PF10927/PFR0827 never traded (last_trade_date null).
- Sell-off: FPC0427 86.80 -> 81.40; FPC0630 83.00 -> 76.50 (74.40 on 28 Mar); FPC0725 90.50 -> 85.40; FPC0328 85.00 -> 77.50; FPC0631 97.60 -> 95.00.
- Thin/erratic: FPC1140 +7.59 (14 Mar, 79.99 on 27 bonds, carried to 22 Mar), -10.99 (23 Mar, 3 bonds), -5.00 (24 Mar), -5.97 (28 Mar, 59.00 on 1,623 bonds); FPC0733 -8.50 (14 Mar) and +-2 to +-4 moves on 1-5 bonds; FPC0630 -3.20 (28 Mar).
- Coupons: FPC0328 accrued -> 0 in the 3 Mar file (ex period before the 12 Mar coupon); nothing else.
- biznesradar: 48/48 traded bond-days identical (OHLC + volume) for FPC0427/FPC0328/FPC0733; no row on their no-trade days. Others single source.
- Outside the C range (info only): FPC0725 off-session trade 500 bonds on 11 Jan 2022.

## Gaps and flags
- WIBOR/WIBID transcribed by eye from a scanned PDF, but WIBOR fully confirmed by Santander on all 24 C; WIBID relies on the transcription + monthly-average + spread checks.
- BUBOR fallback on C 14 and 15 Mar (bubor.date = 11 Mar).
- FPC1140 and FPC0733 prints erratic; PFR lines stale on all C (three never traded).
- NBP CHF, EURIBOR, PRIBOR, BUBOR single source.
- polstr empty by design.
