# Working notes: December 2021 fixings (agent "fix")
C = 29, 30 Nov; 1, 2, 3, 6, 7, 8, 9, 10, 13, 14, 15, 16, 17, 20, 21, 22, 23, 27, 28, 29 Dec 2021 (22, incl. the seed C = 29 Nov).
All sources fetched 2026-12-08 between 12:49 and 13:01 UTC. Later-published files were read only for the rows dated C. Warsaw time = CET (UTC+1) throughout.

Output: fixings.json (this folder), schema of 2026-11/research/fixings.json: `{by_date: {C: {wibor, euribor, pribor, bubor, nbp_fx, fpc}}, polstr: {}, notes: [20 strings]}`.
Schema check: scripts/verify_schema.py -> verify_schema.out. RESULT PASS (key sets, key order and leaf types per record kind), with only these expected 2021 deviations:
- wibor and wibor.wibid have an extra `tn` key (between `on` and `sw`); `on`/`sw` are floats on every C (template: null after the 2026 discontinuation). No `9m` key: WIBOR/WIBID 9M was NOT fixed in 2021 (absent from the GPWB 2021 daily and monthly tables). 2W exists in the source but is not output.
- fpc holds the 15 Catalyst-listed 2021 quasi lines (7 BGK FPC incl. the FPC0631 floater + 8 PFR), not the six 2026 FPC lines.
- fpc[notraded]: last_trade_date and last_trade_vol are null for 3 PFR lines with no session trade since listing (66 bond-days); 132 null leaves in total, none elsewhere.
- polstr = {} (no POLSTR/WIRON in 2021). Downstream: build_specs_nov.py merges `FX['polstr']` and reads `polstr=dict(date=..., value=px['polstr'])`; 2021 specs must skip POLSTR.
- notes: three not-traded note variants (template string for lines cross-checked on biznesradar; "not cross-checked" variant; never-traded variant).

Scripts (scripts/, all run under python3 -I; xlrd 2.0.1 in pylib/): parse_erste.py -> erste_parsed.json; cat_parse.py -> cat_parsed.json (25 Oct-30 Dec 2021) and cat_old_parsed.json (28 May 2020-22 Oct 2021); parse_br.py -> br_parsed.json; build.py -> core.json + checks.txt; finalize.py (notes) -> fixings.json; verify_schema.py; peek.py. Raw downloads in dl/: w/ (GPWB PDFs + crops), erste/, cat/, cat_old/, br/, oth/.

## Sources
- WIBOR/WIBID: GPW Benchmark annual table https://gpwbenchmark.pl/pub/BENCHMARK/files/WIBID_WIBOR/roczne/WIBID_WIBOR_stawki_referencyjne_2021.pdf (linked from gpwbenchmark.pl/roczne; Last-Modified 12 Jan 2022 16:12 GMT). Scanned image PDF, no text layer, no OCR available: rows 22 Nov-31 Dec read visually from 300-dpi crops (dl/w/c6_*.png, c7_*.png) into wibor_transcribed_2021.tsv. Column order: WIBID/WIBOR ON, TN, SW, 2W, 1M, 3M, 6M, 1Y.
  - Not usable: stooq.pl (proxy tunnel closed), bankier.pl (403), money.pl archive (404), investing.com (403), biznesradar (no WIBOR symbol), gpwbenchmark dane-opoznione (current year only), co-operative bank PDFs (monthly averages only).
- Cross-check: Santander Bank Polska daily (Codziennik) of 30 Nov-23 Dec 2021, archived at erste.pl (https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL, -L, browser UA). The archive lists 2 Nov-30 Nov (11-2021) and 1-23 Dec (12-2021); there is no issue after 23 Dec. The file-server stamp (timeYYYYMMDDhhmmss) = HTTP Last-Modified + 1h (CET).
- Monthly averages: https://gpwbenchmark.pl/pub/BENCHMARK/files/WIBID_WIBOR/roczne/Fixing/WIBID_WIBOR_Fixing_2021.pdf (scanned; row "grudzien 2021").
- EURIBOR: Bundesbank BBIG1 csv (last update 2026-12-07 13:38:48).
- PRIBOR: CNB year.txt?year=2021 (idx 12/14/18).
- BUBOR: MNB bubor2.xls sheet 2021 (cols 6/9/15; Last-Modified 2026-12-08 10:00 GMT).
- NBP: https://api.nbp.pl/api/exchangerates/tables/A/2021-11-22/2021-12-31/ (tables 230/A..252/A for the C).
- Catalyst: gpwcatalyst.pl/pub/CATALYST/statystyki/statystyki_dzienne/catalyst_YYYYMMDD.xls (all .xls in 2021; non-session days answer 302). 2021 layout = the 2026 .xls layout (close/ref/chg/open/low/high/last at 11-17; Liczba/Wolumen/Wartosc from the header).
- Catalyst cross-check: biznesradar.pl/notowania-historyczne/FPC0427,18-19, FPC0328,17-18, FPC0733,19-20.

## WIBOR checks
- Santander table 'Stawki WIBOR' (O/N, T/N, SW, 2W, 1M, 3M, 6M, 1Y) issued C+1 = the C fixing: 144/144 values match on 18 C (29 Nov-22 Dec); value - change = previous fixing on every tenor. Ids: 163748 (C 29 Nov), 163752, 163755, 163757, 163762, 163769, 163773, 163784, 163787, 163790, 163794, 163799, 163800, 163813, 163818, 163823, 163826, 163829 (C 22 Dec); 163745 chain base.
- Formats: decimal comma or point varies by issue; the parser handles both.
- C = 23, 27, 28, 29 Dec: single source (no Santander issue in the archive). Covered only by the monthly-average check: means of the 23 transcribed December rows (incl. 24 and 31 Dec fixing days) match the published December averages within +-0.005 on all 16 columns.
- WIBID: single source; WIBOR-WIBID = 0.20 (+-0.01) on SW..1Y on every row, 0.27-0.30 on ON/TN.
- Levels: ON 0.94 (29 Nov) .. 1.50 (22 Dec); 1M 1.65 -> 2.12; 3M 1.99 -> 2.50; 6M 2.33 -> 2.81; 1Y 2.59 -> 3.07.
- Santander publication stamps: 08:44-09:55 CET on the issue date (latest: 23 Dec 09:55:31, 30 Nov 09:40:22, 17 Dec 09:40:17, 2 Dec 09:35:27) - relevant to the curve agents, not to WIBOR.

## Other fixings
- EURIBOR: values on every C (also 24 and 27 Dec). 1M -0.648 (23 Dec)..-0.563; 3M -0.605..-0.562; 6M -0.554..-0.536; 12M -0.518 (20 Dec)..-0.492 (29 Dec).
- PRIBOR: rows on every C; 22 Dec C = pre-hike fixing; 23 Dec jumps (3M 3.49 -> 4.05) after the CNB decision of 22 Dec.
- BUBOR: rows on every C (bubor.date = C); extra row Sat 11 Dec (HU working day), none on 24 Dec.
- NBP: EUR/USD fixing column of the Santander daily = NBP(C) on 36/36 values; CHF single source (no CHFPLN row in that table).
- No PRIBOR/BUBOR/EURIBOR fallback was needed on any C.

## Catalyst findings
- Header date = C in all 22 files; no off-session or block trade for any quasi line.
- FLAG: catalyst_20211130.xls Last-Modified Wed 1 Dec 2021 15:07:01 GMT (16:07 CET; internal last-saved 1 Dec 11:41) - posted after the pre-open R=1 Dec. Content = 30 Nov session (1 Dec reference prices = its closes). Other files 17:46-19:45 GMT on C.
- Traded days (of 22 C): FPC0725 19, FPC0630 17, FPC0328 16, FPC0631 15, FPC0427 14, FPC0733 10, FPC1140 2 (23 and 27 Dec; 17 Nov close 85.00 carried through 22 Dec); PFR lines 0.
- No-trade closes = last trade close (C closing = reference price = last trade close in every case, checked).
- PFR last session trades (lookback to listing): PFR0324 4 Aug 2020 (10 @ 102.19), PFR0325 7 Oct 2021 (2 @ 99.20), PFR0925 22 Oct 2021 (2 @ 96.73), PFR0627 20 Jul 2021 (5 @ 99.00), PFR0330 6 Jul 2021 (2 @ 97.50). PFR0927, PF10927, PFR0827: no session trade since listing 23 Mar 2021 -> close = reference (99.89 / 99.29 / 99.87), last_trade_date null. PFR prices are stale; do not read them as market levels.
- Thin/erratic: FPC0733 -6.00 (30 Nov), +3.50 (17 Dec), -5.89 (21 Dec, 200 @ 84.10), -2.49/+2.49 (27/28 Dec); FPC0328 +3.00 (30 Nov) / -3.75 (2 Dec); FPC0630 -2.67 (23 Dec), -1.94 (29 Dec, 2,020 bonds); FPC1140 -2.00/+4.00 (23/27 Dec).
- Coupons: FPC1140 ex-coupon from 18 Nov (pays 27 Nov); FPC0631 accrued reset 2 Dec, coupon column 0.74 -> 2.97 from the 13 Dec file (new period from 12 Dec); PFR0927 accrued reset 6 Dec, PF10927 15 Dec.
- biznesradar: 40/40 traded bond-days identical (OHLC + volume) for FPC0427/FPC0328/FPC0733; no row on their no-trade days. Others single source.

## Gaps and flags
- WIBOR/WIBID transcribed by eye from a scanned PDF: 18 C confirmed by Santander (WIBOR only); 23, 27, 28, 29 Dec WIBOR and all WIBID rely on the transcription plus the monthly-average/spread checks.
- No 9M tenor in 2021; 2W not output.
- Catalyst 30 Nov file posted 1 Dec 16:07 CET (after R=1 Dec).
- FPC1140 stale on 20/22 C; PFR lines stale on all C (three never traded).
- NBP CHF, EURIBOR, PRIBOR, BUBOR single source.
- polstr empty by design.
