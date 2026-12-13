# Working notes: April 2022 fixings (agent "fix")
C = 30, 31 Mar; 1, 4, 5, 6, 7, 8, 11, 12, 13, 14, 19, 20, 21, 22, 25, 26, 27, 28 Apr 2022 (20, incl. the seed C = 30 Mar).
Sources fetched 2026-12-10 13:59-14:07 UTC (Santander/erste, EURIBOR, PRIBOR, BUBOR, NBP, biznesradar; first, interrupted run) and 2026-12-11 10:23-10:31 UTC (GPWB PDF, Catalyst files). Later-published files were read only for the rows dated C. Warsaw time = CEST (UTC+2) throughout.

Output: fixings.json (this folder), schema of 2021-12/research/fixings.json: `{by_date: {C: {wibor, euribor, pribor, bubor, nbp_fx, fpc}}, polstr: {}, notes: [20 strings]}`.
Schema check: scripts/verify_schema.py -> verify_schema.out. RESULT PASS against the 2021-12 file (key sets, key order, leaf types; same 15 fpc tickers in the same order; same traded/notraded key sets). No deviations from the 2021-12 schema.
- fpc[notraded]: last_trade_date and last_trade_vol null for the 3 never-traded PFR lines (60 bond-days, 120 null leaves), as in 2021-12.
- polstr = {} (no POLSTR/WIRON in 2022 H1).
- notes: four not-traded note variants: the three 2021-12 strings (biznesradar-checked / not cross-checked / never traded, the last reworded to state the scan range) plus a PFR variant that records the Jan-Mar 2022 scan gap.

Scripts (scripts/, all run under python3 -I; xlrd 2.0.1 in pylib/): parse_erste.py -> erste_parsed.json; parse_other.py -> other_parsed.json; parse_br.py -> br_parsed.json; cat_parse.py -> cat_parsed.json (also renames the fetched files to dl/cat/catalyst_YYYYMMDD.xls by header date); rows.py + strips.py (PDF row crops); build.py -> core.json + checks.txt; finalize.py (notes) -> fixings.json; verify_schema.py. WIBOR transcription: wibor_transcribed_2022.tsv (29 Mar - 28 Apr 2022, 22 fixing days). Raw downloads in dl/: w/ (GPWB PDF), erste/, cat/, br/, oth/; page renders/crops in w/.

## Access
- gpwbenchmark.pl, gpw.pl and gpwcatalyst.pl: curl got "Empty reply from server" (gpwcatalyst: 302 to itself, then empty reply) on 11 Dec 2026; web.archive.org: proxy closed the tunnel (archive.org availability API works: GPWB 2022 PDF snapshot 2023-08-06). Workaround: the WebFetch tool fetched the original gpwbenchmark/gpwcatalyst URLs and saved the binaries, which were copied into dl/. Consequence: no HTTP headers (Last-Modified) for these files.
- stooq.pl: JavaScript proof-of-work challenge (not bypassed). bankier.pl 403. obligacje.pl: no price history.

## Sources
- WIBOR/WIBID: GPW Benchmark annual table https://gpwbenchmark.pl/pub/BENCHMARK/files/WIBID_WIBOR/roczne/WIBID_WIBOR_stawki_referencyjne_2022.pdf (PDF CreationDate 12 Jan 2023 17:09 UTC). Scanned image PDF (8 pages, 2.7 MB, no text layer): rows read visually from 300-dpi crops of pages 2-3. Column order: pairs WIBID/WIBOR for ON, TN, SW, 2W, 1M, 3M, 6M, 1Y. No 9M.
- WIBID method = 2021-12 method: read from the GPWB annual table (NOT WIBOR - 0.20).
- Cross-check: Santander Bank Polska daily (Codziennik) of 30 Mar - 29 Apr 2022, archived at erste.pl (https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL; archive group ids '03-2022', '04-2022').
- EURIBOR: Bundesbank BBIG1 csv (Stand 10.12.2026 13:15:24).
- PRIBOR: CNB year.txt?year=2022 (idx 12/14/18).
- BUBOR: MNB bubor2.xls sheet 2022 (cols 6/9/15; Last-Modified 2026-12-10 10:00 GMT). xlrd-free csv conversion failed (empty file); parsed from conv/bubor2.xlsx with openpyxl.
- NBP: https://api.nbp.pl/api/exchangerates/tables/A/2022-03-25/2022-05-02/ (062/A .. 082/A for the C).
- Catalyst: gpwcatalyst.pl/pub/CATALYST/statystyki/statystyki_dzienne/catalyst_YYYYMMDD.xls for the 20 C (layout unchanged from 2021).
- Catalyst cross-check: biznesradar.pl/notowania-historyczne/FPC0427,16-17; FPC0630,21-22; FPC0733,18-19; FPC1140,23-24; FPC0328,16-17; FPC0631,23-24.

## WIBOR checks
- Santander table 'Stawki WIBOR' in the issue of the next business day = the C fixing: 176/176 values match on 22 fixing days (20 C + 29 Mar + 15 Apr); value - change = previous fixing on 168/168. All 20 C double-sourced for WIBOR.
- Issue -> fixing: 164101 (31 Mar) -> 30 Mar ... 164157 (15 Apr) -> 14 Apr; 164161 (19 Apr) -> 15 Apr (Good Friday fixing, not a C); 164168 (20 Apr) -> 19 Apr ... 164198 (29 Apr) -> 28 Apr. 164100 = chain base (29 Mar). 164174 = weekly (not used). Some 2022 issues print a stale "Rynek stopy procentowej" date (e.g. 164172 shows 20.04 but holds the 21 Apr fixing, proven by the chain).
- WIBID: single source; WIBOR - WIBID = 0.20 on SW..1Y on every row, 0.30 on TN, ON 0.30 except 0.29 on 5 and 8 Apr.
- Levels: ON 3.60 (30 Mar) .. 4.38 (28 Apr); 1M 4.10 -> 5.12; 3M 4.74 -> 5.95; 6M 5.02 -> 6.15; 1Y 5.13 -> 6.35; jump on 7 Apr after the 6 Apr MPC decision.

## Other fixings
- EURIBOR: values on every C; none on 15/18 Apr. 12M turns positive (12 Apr +0.005, 25 Apr +0.134).
- PRIBOR: rows on every C; 1 Apr step after the CNB hike of 31 Mar.
- BUBOR: rows on every C (bubor.date = C); 27 Apr step after the MNB decision of 26 Apr.
- NBP: Santander EUR/USD fixing column = NBP on 44/44; CHF single source.
- No PRIBOR/BUBOR/EURIBOR fallback needed on any C.

## Catalyst findings
- Header date = C in all 20 files; all 15 lines present; no off-session or block trade for any quasi line.
- Traded days (of 20 C): FPC0427, FPC0725, FPC1140, FPC0631 20; FPC0328 18; FPC0630 16; FPC0733 9; PFR lines 0.
- No-trade closes = last trade close = reference price in every case (checked). Lookback for C = 30 Mar from biznesradar (29 Mar trades).
- PFR: last trades carried from the 2021-12 research (scan to 29 Dec 2021); PFR0927, PF10927, PFR0827 never traded. Jan - 29 Mar 2022 daily files NOT scanned (each file had to be fetched one by one through WebFetch); reference prices on all C equal the 2021 last-trade closes, so any intervening trade would have been at the same price. PFR prices are stale.
- Thin/erratic: FPC0733 +3.50 (31 Mar, 1 bond), -5.00 (7 Apr, 1 bond), +3.90 (14 Apr, 1 bond); FPC1140 +2.59/-6.59 (31 Mar/1 Apr), -4.61 on 5,060 bonds (27 Apr).
- Coupons: FPC0427 ex-coupon from the 14 Apr file (pays 27 Apr); PFR0324 accrued 0 in 14-25 Apr files; PFR0325 accrued 0 in the 28 Apr file; FPC0631 coupon 2.97 unchanged.
- biznesradar: 103/103 traded bond-days identical (OHLC + volume) for the 6 FPC lines it covers; no row on their no-trade C. FPC0725 (404) and PFR: single source.

## Gaps and flags
- WIBOR/WIBID transcribed by eye from a scanned PDF; WIBOR fully confirmed by Santander (176/176); WIBID single source (spread checks only).
- No HTTP Last-Modified for the 2022 Catalyst files and the GPWB PDF (fetched via WebFetch): the posting time of each C file on C is not verified.
- PFR Jan-Mar 2022 trade scan not done (see above); FPC0725/PFR not cross-checked.
- NBP CHF, EURIBOR, PRIBOR, BUBOR single source.
- polstr empty by design.
