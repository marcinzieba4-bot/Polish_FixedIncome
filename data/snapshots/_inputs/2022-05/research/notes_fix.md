# Working notes: May 2022 fixings (agent "fix")
C = 28, 29 Apr; 2, 4, 5, 6, 9, 10, 11, 12, 13, 16, 17, 18, 19, 20, 23, 24, 25, 26, 27, 30 May 2022 (22, incl. the seed C = 28 Apr).
All sources fetched 2026-12-10 between 13:59 and 14:10 UTC. Later-published files were read only for the rows dated C. Warsaw time = CEST (UTC+2) throughout.

Output: fixings.json (this folder), schema of 2021-12/research/fixings.json: `{by_date: {C: {wibor, euribor, pribor, bubor, nbp_fx, fpc}}, polstr: {}, notes: [22 strings]}`.
Schema check: scripts/verify_schema.py -> verify_schema.out. RESULT PASS: top keys, record keys, key order and leaf types per block and per fpc record kind (traded / not traded / never traded) identical to the Dec 2021 template; same 15 fpc tickers in the same order; note strings reused verbatim. No deviations.
- wibor/wibid keep `tn` (as Dec 2021); no `9m` key: WIBOR/WIBID 9M was NOT fixed in 2022 (GPWB 2022 daily and monthly table headers: ON, TN, SW, 2W, 1M, 3M, 6M, 1Y). 2W exists in the source but is not output.
- fpc[never traded] last_trade_date / last_trade_vol null for PFR0927, PF10927, PFR0827 (66 bond-days, 132 null leaves; none elsewhere).
- polstr = {} (no POLSTR/WIRON by May 2022).

Scripts (scripts/, all run under python3 -I; xlrd 2.0.1 in pylib/): parse_erste.py -> erste_parsed.json; cat_parse.py -> cat_parsed.json (30 Dec 2021 + 3 Jan-31 May 2022, 104 files); parse_br.py -> br_parsed.json; build.py -> core.json + checks.txt; finalize.py (notes) -> fixings.json; verify_schema.py; peek_cat.py, peek_bubor.py. Raw downloads in dl/: w/ (GPWB PDFs, 300-dpi pages, crops), erste/, cat/, br/, oth/ (NBP, Bundesbank, CNB, MNB). Transcription: wibor_transcribed_2022.tsv (19 Apr-31 May 2022, 30 rows x 16 cols).

## Sources
- WIBOR/WIBID: GPW Benchmark annual table https://gpwbenchmark.pl/pub/BENCHMARK/files/WIBID_WIBOR/roczne/WIBID_WIBOR_stawki_referencyjne_2022.pdf (linked from gpwbenchmark.pl/roczne; Last-Modified 13 Jan 2023 16:49 GMT; CreationDate 12 Jan 2023). Scanned image PDF, no text layer, no OCR: rows read visually from 300-dpi crops of pages 2-3 (dl/w/c2_end*.png, c3_*.png, zooms z1-z3.png). Column order WIBID/WIBOR pairs: ON, TN, SW, 2W, 1M, 3M, 6M, 1Y.
- Cross-check: Santander Bank Polska daily (Codziennik) of 29 Apr and 4-31 May 2022 (plus 20-28 Apr for context), archived at erste.pl (https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL, -L, browser UA). Archive groups 04-2022 (1-29 Apr) and 05-2022 (4-31 May); NO issue dated 2 May 2022. File-server stamp (timeYYYYMMDDhhmmss) = HTTP Last-Modified + 2h (CEST).
- Monthly averages: https://gpwbenchmark.pl/pub/BENCHMARK/files/WIBID_WIBOR/roczne/Fixing/WIBID_WIBOR_Fixing_2022.pdf (scanned; row "maj 2022").
- EURIBOR: Bundesbank BBIG1 csv (Stand 2026-12-10 13:15:24; decimal comma in 2022 rows).
- PRIBOR: CNB year.txt?year=2022 (idx 12/14/18).
- BUBOR: MNB bubor2.xls sheet 2022 (cols 6/9/15; Last-Modified 2026-12-10 10:00 GMT).
- NBP: https://api.nbp.pl/api/exchangerates/tables/A/2022-04-19/2022-05-31/ (tables 082/A..103/A for the C).
- Catalyst: gpwcatalyst.pl/pub/CATALYST/statystyki/statystyki_dzienne/catalyst_YYYYMMDD.xls (still .xls, 2021 layout; non-session days 6 Jan, 15 Apr, 18 Apr, 3 May answer 302).
- Catalyst cross-check: biznesradar.pl/notowania-historyczne/FPC0427,17; FPC0328,16; FPC0733,18-19; FPC0630,21; FPC0631,23; FPC1140,23-24 (in 2026 all six FPC lines except FPC0725 have history pages, unlike the Dec note).

## WIBOR checks
- Santander table 'Stawki WIBOR' issued R = the C fixing: 224/224 values match on 28 dates (21 C + 7 context dates 19-27 Apr); value - change = previous fixing on all 216 checkable values. Ids: 164198 (C 28 Apr), 164204 (C 2 May), 164206, 164208, 164213, 164218, 164221, 164223, 164230, 164233, 164240, 164241, 164242, 164244, 164249, 164259, 164268, 164269, 164270, 164273, 164276 (C 30 May); context 164168, 164169, 164172, 164175, 164181, 164189, 164192.
- C 29 Apr: no Santander issue of 2 May; confirmed via the 4 May issue (value - change = 29 Apr fixing on all 8 tenors).
- Santander internal date labels are sometimes stale ('03/05/2022' in the 4 May issue, '20.04' in 22 Apr, '11/05' in 13 May); mapping is by issue date -> previous session.
- Monthly average: means of the 21 May rows = published 'maj 2022' averages within +-0.005 on all 16 columns.
- WIBID: single source; WIBOR-WIBID = 0.30 on ON/TN (0.29 on ON 13 and 26 May, re-checked on zoomed crops: printed as such) and 0.20 on SW..1Y on every row.
- Levels: ON 4.38 (28 Apr) .. 5.43 (30 May); TN 4.55 -> 5.52 (5 May) -> 5.29; 1M 5.12 -> 5.84; 3M 5.95 -> 6.56; 6M 6.15 -> 6.77; 1Y 6.35 -> 6.86.
- WIBOR 6M for the WZ May coupon reset: C 18 May 6.67, C 19 May 6.68, C 20 May 6.69 (two sources each). Which fixing applies: from the dated MoF notice (other agents).
- Context (not in by_date) WIBOR ON/TN/SW/1M/3M/6M/1Y: 19 Apr 4.29/4.51/4.58/4.82/5.57/5.83/6.04; 20 Apr 4.40/4.49/4.58/4.87/5.65/5.88/6.07; 21 Apr 4.32/4.51/4.58/4.90/5.68/5.91/6.10; 22 Apr 4.25/4.53/4.58/4.93/5.74/5.93/6.15; 25 Apr 4.29/4.50/4.59/4.99/5.79/6.01/6.22; 26 Apr 4.50/4.51/4.60/5.05/5.84/6.07/6.25; 27 Apr 4.47/4.53/4.65/5.06/5.88/6.10/6.30.
- Santander publication stamps: 08:40-09:57 CEST on the issue date (latest 26 May 09:57:18, 16 May 09:56:51, 18 May 09:51:12); extra non-daily item 164174 on 22 Apr 17:23 - relevant to the curve agents, not to WIBOR.

## Other fixings
- EURIBOR: values on every C. 1M -0.566 (11 May)..-0.522 (28 Apr); 3M -0.438 -> -0.348; 6M -0.242 -> -0.061; 12M 0.118 -> 0.364 (24 May).
- PRIBOR: rows on every C; 6 May jump (3M 5.56 -> 6.01) after the CNB hike of 5 May; the 5 May C row is pre-decision.
- BUBOR: rows on every C (bubor.date = C); extra row 3 May (PL holiday, not a C).
- NBP: EUR/USD fixing column of the Santander daily = NBP(C) on 56/56 values; CHF single source; no NBP table on 3 May.
- No PRIBOR/BUBOR/EURIBOR fallback was needed on any C.

## Catalyst findings
- Header date = C in all 22 files; no block trade for any quasi line on any C. Only 2022 off-session quasi trade: FPC0725 11 Jan (500 bonds), not a C.
- New listings: none. No new FPC/PFR ticker or PL00005*/PLPFR* ISIN between 30 Dec 2021 and 31 May 2022. Other BGK lines on Catalyst (BGK0223, BGK1023 KFD; IDS1022, IDS1024, IWS0645) are not FPC/PFR and stay excluded.
- File timing: Last-Modified on C at 16:39-18:45 GMT (18:39-20:45 CEST) for all 22 files; no late-file flag.
- Traded days (of 22 C): FPC0725 22, FPC1140 22, FPC0631 22, FPC0630 21, FPC0427 19, FPC0328 19, FPC0733 17; PFR lines 0 (no PFR session trade at all from 30 Dec 2021 to 31 May 2022).
- No-trade closes = last trade close (C closing = reference price = last trade close in every case, checked).
- PFR last trades unchanged from Dec 2021: PFR0324 4 Aug 2020, PFR0325 7 Oct 2021, PFR0925 22 Oct 2021, PFR0627 20 Jul 2021, PFR0330 6 Jul 2021; PFR0927/PF10927/PFR0827 never traded (close = reference 99.89/99.29/99.87, last_trade_date null). Stale; not market levels.
- Moves: FPC1140 57.58 -> 50.00 (10 May, 9,013 bonds) -> 51.92; FPC0733 -6.40 on 9 May (62.45, 2,031 bonds) and -2.52 on 20 May; FPC0630 -2.00 on 9 May; FPC0631 -2.00 / +1.92 on 4/5 May; FPC0427 low 75.63 on 10 May. Sell-off concentrated on 9-10 May; thin market, single prints indicative.
- Coupons: FPC0630 accrued 0.00 from the 26 May file (coupon 5 Jun); FPC0631 coupon column 2.97 unchanged (period from 12 Dec 2021); PFR0925 (12 May), PFR0330 (26 May), PFR0627 (30 May) accrued resets (PFR accrued figures look irregular; not interpreted).
- biznesradar: 120/120 traded bond-days identical (OHLC + volume) for the six FPC lines with pages; no row on their no-trade days. FPC0725 and PFR single source.

## Gaps and flags
- WIBOR/WIBID transcribed by eye from a scanned PDF: all 22 C WIBOR confirmed by Santander (21 directly, 29 Apr via the 4 May change column) and by the May monthly averages; WIBID relies on the transcription plus the monthly-average/spread checks (single source).
- No Santander issue dated 2 May 2022 in the erste.pl archive.
- No 9M tenor in 2022; 2W not output.
- FPC0725 and PFR lines single source on Catalyst; PFR lines stale on all C (three never traded).
- NBP CHF, EURIBOR, PRIBOR, BUBOR single source.
- polstr empty by design.
