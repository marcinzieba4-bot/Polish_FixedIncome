# Working notes: June 2022 fixings (agent "fix")
C = 30, 31 May; 1, 2, 3, 6, 7, 8, 9, 10, 13, 14, 15, 17, 20, 21, 22, 23, 24, 27, 28, 29 Jun 2022 (22, incl. the seed C = 30 May).
All sources fetched 2026-12-10 between 13:59 and 14:07 UTC. Later-published files were read only for the rows dated C. Warsaw time = CEST (UTC+2) throughout.

Output: fixings.json (this folder), schema of 2021-12/research/fixings.json: `{by_date: {C: {wibor, euribor, pribor, bubor, nbp_fx, fpc}}, polstr: {}, notes: [20 strings]}`.
Schema check: scripts/verify_schema.py -> verify_schema.out. RESULT PASS (top keys, record keys, key order and leaf types per record kind, fpc ticker set/order identical to Dec 2021). Deviations from the template:
- one new not-traded note variant: "not cross-checked on biznesradar (history page exists but its 2022 pages could not be fetched: connection reset)" (FPC0328 7 days, FPC0733 1 day).
- bubor.date = 2022-06-03 for C = 6 Jun (HU Whit Monday, no BUBOR fixing): fallback, the only C where bubor.date != C.
- Same as 2021: wibor/wibid carry `tn`, no `9m` (not fixed in 2022 either), 2W not output; polstr = {}; 132 null leaves (3 never-traded PFR lines x 22 C x last_trade_date/last_trade_vol).

Scripts (scripts/, all run under python3 -I; xlrd 2.0.1 in pylib/): cat_parse.py -> cat_parsed.json (30 Dec 2021-1 Jul 2022); scan_tickers.py (new-line scan); parse_erste.py -> erste_parsed.json; check_santander.py -> santander_check.out; wavg.py (June averages); parse_br.py -> br_all.json / br_parsed.json; build.py -> core.json + checks.txt; finalize.py (notes) -> fixings.json; verify_schema.py; peek.py. Raw downloads in dl/: w/ (GPWB PDFs + crops c3_*, c4_*, zon*, fx_*), erste/ (+ archiwum.html, items.tsv), cat/, br/, oth/ (NBP, Bundesbank, CNB, MNB).

## Sources
- WIBOR/WIBID: GPW Benchmark annual table https://gpwbenchmark.pl/pub/BENCHMARK/files/WIBID_WIBOR/roczne/WIBID_WIBOR_stawki_referencyjne_2022.pdf (Last-Modified 13 Jan 2023 16:49 GMT). Scanned image PDF again (no text layer, no OCR): rows 20 May-30 Jun read visually from 300-dpi crops of pages 3-4 into wibor_transcribed_2022.tsv. Column order in 2022 is INTERLEAVED: WIBID ON, WIBOR ON, WIBID TN, WIBOR TN, ... WIBID 1Y, WIBOR 1Y (16 columns). Page 3 = 25 Apr-21 Jun, page 4 starts 22 Jun.
- Cross-check: Santander Bank Polska daily (Codziennik) of 31 May-1 Jul 2022, archived at erste.pl (https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL, -L, browser UA; archive page lists items as `<div class="item-box" data-item-group-id="06-2022" data-item-id="...">` with href time-stamp and "Data publikacji" date; group id format MM-YYYY). The file-server stamp (timeYYYYMMDDhhmmss) = HTTP Last-Modified + 2h (CEST).
- Monthly averages: https://gpwbenchmark.pl/pub/BENCHMARK/files/WIBID_WIBOR/roczne/Fixing/WIBID_WIBOR_Fixing_2022.pdf (scanned; row "czerwiec 2022").
- EURIBOR: Bundesbank BBIG1 csv (Stand vom 10.12.2026 13:15:24).
- PRIBOR: CNB year.txt?year=2022 (idx 12/14/18).
- BUBOR: MNB bubor2.xls sheet 2022 (cols 6/9/15; Last-Modified 2026-12-10 10:00 GMT).
- NBP: https://api.nbp.pl/api/exchangerates/tables/A/2022-05-23/2022-07-01/ (tables 103/A..124/A for the C).
- Catalyst: gpwcatalyst.pl/pub/CATALYST/statystyki/statystyki_dzienne/catalyst_YYYYMMDD.xls (all .xls in 2022, 2021 layout; non-session days 302).
- Catalyst cross-check: biznesradar.pl/notowania-historyczne/FPC0427,16-17 (page 16 = 15 Jun-1 Sep 2022, page 17 = 24 Mar-14 Jun 2022; ~50 rows/page, newest first). After ~8 requests biznesradar connections were reset by the egress proxy and stayed reset (FPC0328 has 19 pages, FPC0733 22, FPC0630 29 as of Dec 2026; June 2022 is ~7 pages from the end for each).

## WIBOR checks
- Santander table 'Stawki WIBOR' issued C+1 = the C fixing: 192/192 values match on 24 issues (C 27 May-30 Jun, all 22 C covered); value - change = previous fixing on every tenor. Issue -> C: 164273 (27 May, chain base), 164276 (30 May), 164278, 164279, 164282, 164284, 164291, 164294, 164296, 164299, 164303, 164320, 164326, 164329 (15 Jun, issued Fri 17 Jun), 164330, 164335, 164338, 164342, 164348, 164350, 164358, 164360, 164365 (29 Jun), 164366 (30 Jun).
- The "Poprzednia sesja na rynku FX dd/mm/yyyy" label inside the daily is not reliable (e.g. 164294 says 06/06 for C 7 Jun, 164329 says 16/06, 164303/164320/164326 have no label); map issue -> C by archive date.
- June monthly averages: means of 21 transcribed June rows = published averages within +-0.005 on all 16 columns.
- WIBID single source; spread WIBOR-WIBID 0.20 on SW..1Y on every row; 0.30 on ON/TN except 0.29 (ON 26 May, 1, 7, 9, 10, 15 Jun) and 0.28 (TN 30 Jun) - re-read on zoomed crops.
- 30 May and 31 May are outside the June average check but confirmed by Santander.
- Levels: ON 5.43 (30 May), 5.22 (7 Jun) .. 6.03 (29 Jun); 1M 5.84 -> 6.59; 3M 6.56 -> 7.05; 6M 6.77 -> 7.34; 1Y 6.86 -> 7.50.
- Santander publication stamps (CEST): 08:07 (3 Jun)-09:57 on the issue date, except 17 Jun 11:57:38 (164329) and the 15 Jun CPI note 11:43 (164327, not a daily). Relevant to the curve agents.

## Other fixings
- EURIBOR: values on every C (also 16 Jun). 3M -0.354 -> -0.163 (21 Jun) -> -0.191; 6M positive from 6 Jun (0.009); 12M 0.361 -> 1.124 (17 Jun) -> 1.068.
- PRIBOR: rows on every C; 22 Jun C = pre-decision fixing; 23 Jun jump (3M 6.73 -> 7.23, 1D 5.75 -> 7.00) after the CNB decision of 22 Jun.
- BUBOR: no row on 6 Jun (Whit Monday) -> fallback 3 Jun; steps 16 Jun (3M 7.17 -> 7.56) and 29 Jun (7.77 -> 8.35).
- NBP: Santander EURPLN/USDPLN fixing = NBP(C) on 45/48; mismatches = Santander template errors (6 Jun issue repeats 2 Jun fixings; 17 Jun issue EURPLN = NBP 17 Jun). CHF single source.

## Catalyst findings
- Header date = C in all 22 files; no off-session or block trade for any quasi line; next-session reference = C close on 330/330 line-days.
- New lines: none. Scan of all 2022 files (3 Jan-1 Jul) finds only the 15 known quasi lines plus BGK0223/BGK1023 and IDS/IWS (not fund debt). No BGK FWSZ bond on Catalyst by 1 Jul 2022.
- Traded days (of 22 C): FPC0630, FPC0725, FPC1140, FPC0631 22; FPC0733 21 (not 2 Jun); FPC0427 20 (not 1, 3 Jun); FPC0328 15 (not 1, 3, 7, 8, 23, 28, 29 Jun); PFR 0. 144 traded bond-days.
- PFR: no session trade 30 Dec 2021-1 Jul 2022; last trades carried from the Dec 2021 lookback (PFR0324 4 Aug 2020 ... PFR0925 22 Oct 2021); PFR0927, PF10927, PFR0827 never traded (close = reference 99.89/99.29/99.87).
- Larger prints: FPC0733 -3.40 (14 Jun, 1,476 bonds), +2.30/+2.90 (22/23 Jun), -2.01 (27 Jun); FPC0631 -1.74 (14 Jun, 3,872); FPC0630 +2.50 (22 Jun, 3,111); FPC1140 +2.48/+2.52 (22/23 Jun); FPC0427 +/-1.59 (31 May/2 Jun, 1 and 15 bonds); FPC0328 +1.56 (24 Jun, 1 bond).
- Coupons: PFR0627 accrued reset 30 May file (pays 7 Jun); FPC0630 accrued 0 in 30 May file (pays 5 Jun); FPC0631 accrued reset 2 Jun file, coupon 2.97 -> 7.37 from the 13 Jun file (new period from 12 Jun); FPC0725 accrued reset 23 Jun file (pays 3 Jul).
- Timing: Last-Modified 16:37-18:31 GMT on C for all 22 files (before R). No late file.
- biznesradar: FPC0427 20/20 traded C identical (OHLC + volume), no row on its 2 no-trade C. Others single source (resets; see Sources).

## Gaps and flags
- WIBOR/WIBID transcribed by eye from a scanned PDF; all 22 C WIBOR confirmed by Santander (192/192) and June averages; WIBID single source (spread + average checks).
- No 9M tenor in 2022; 2W not output.
- BUBOR 6 Jun = 3 Jun fixing (HU holiday).
- Catalyst cross-check only for FPC0427 (biznesradar blocked by proxy resets for the other lines).
- PFR lines stale on all C (three never traded).
- NBP CHF, EURIBOR, PRIBOR, BUBOR single source.
- polstr empty by design.
