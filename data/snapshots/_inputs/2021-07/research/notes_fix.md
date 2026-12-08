# Working notes: July 2021 fixings (C = 29, 30 Jun; 1, 2, 5, 6, 7, 8, 9, 12, 13, 14, 15, 16, 19, 20, 21, 22, 23, 26, 27, 28, 29 Jul 2021)
All pages fetched 2026-12-08. Later-published pages were used only to read rows dated C (or earlier, for the Catalyst last-trade lookback).
Output: fixings.json (this folder), 23 by_date records, 253 bond-days, 13 notes, `polstr: null`.
Schema: scripts/verify_schema.py against 2026-09/research/fixings.json: RESULT PASS (against 2026-11 the only differences are type checks on wibor.on/sw and wibid.on/sw, which are null in the Nov template's first record (ON/SW discontinued in 2026) and numbers here). Key sets, key order and value types match the template for
top, by_date[C], wibor, wibor/wibid, euribor, pribor, bubor, nbp_fx, fpc[traded], fpc[notraded]; no nulls inside by_date.
Deliberate deviations: wibor.tn and wibor.wibid.tn added (T/N fixed in 2021; placed after `on`); polstr = null (no POLSTR in 2021).
Builder: scripts/parse_erste.py, erste_fx.py, parse_cat.py, parse_br.py, cmp_br.py, build.py (-> core.json, checks.txt), finalize.py (notes -> fixings.json), verify_schema.py.
xlrd 2.0.1 in pylib/. Run under python3 -I from this folder. Downloads in dl/.

## Sources and how they were read
- WIBOR/WIBID PRIMARY: GPW Benchmark "Dane historyczne" annual files, https://gpwbenchmark.pl/roczne ->
  /pub/BENCHMARK/files/WIBID_WIBOR/roczne/WIBID_WIBOR_stawki_referencyjne_2021.pdf (8 pages, scanned JPEG, no text layer, CreationDate 2022-01-12) and
  .../roczne/Fixing/WIBID_WIBOR_Fixing_2021.pdf (monthly averages). gpwbenchmark.pl/dane-opoznione only holds 2026. Page 4 (23 Jun-17 Aug 2021)
  rendered at 200 dpi (pdftoppm), rotated, cropped and transcribed visually -> wibor_gpwb_transcribed.csv (28 Jun-30 Jul). Header (page 1):
  WIBID/WIBOR ON, TN, SW, 2W, 1M, 3M, 6M, 1Y. No 9M in 2021 (9M not stored). 2W not stored (not in the schema; 0.16 WIBOR / -0.04 WIBID every C).
- WIBOR cross-check: Santander Bank Polska daily (Codziennik) of the day after C, archived at erste.pl (ids from SP/dl/erste_archiwum.html,
  groups 06-2021/07-2021): 163254 (30 Jun, C=29 Jun), 163258, 163266, 163269, 163273, 163274, 163279, 163282, 163291, 163300, 163301, 163306, 163308,
  163310, 163315, 163320, 163324, 163325, 163327, 163333, 163344, 163349, 163359 (30 Jul, C=29 Jul). URL https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL.
  "Stawki WIBOR" (O/N, T/N, SW, 2W, 1M, 3M, 6M, 1Y): 161/161 WIBOR values equal the transcription. Table date = C on all 23. WIBID has no second
  daily source; July means of the transcription round to the GPWB monthly-average file (ON -0.07/0.10, TN -0.07/0.10, SW -0.06/0.10, 1M 0.18).
  Erste file-server stamps 08:49-09:51 Warsaw on the issue date (23 Jul issue 09:51, 30 Jul 09:43, 13 Jul 09:30): cross-check source only.
- Tried and failed: stooq.pl/stooq.com CSV (connection reset by proxy/site), money.pl archive URL (404), biznesradar WIBOR symbols (404).
- EURIBOR: https://api.statistiken.bundesbank.de/rest/data/BBIG1/D.D0.EUR.MMKT.EURIBOR.M01+M03+M06+M12.BID._Z?format=csv&startPeriod=2021-06-20&endPeriod=2021-08-05 (Stand 07.12.2026). All C have values.
- PRIBOR: CNB year.txt?year=2021 (split on '|'; idx 12/14/18 = 3M/6M/1Y; PRIBID columns empty in 2021).
- BUBOR: https://www.mnb.hu/letoltes/bubor2.xls sheet "2021" (cols 6/9/15 = 3M/6M/12M; Excel serial dates).
- NBP: https://api.nbp.pl/api/exchangerates/tables/A/2021-06-25/2021-08-02/?format=json. 123/A (29 Jun) .. 145/A (29 Jul). USD = Santander fixing column on all 23 C.
- Catalyst PRIMARY: gpwcatalyst.pl/pub/CATALYST/statystyki/statystyki_dzienne/catalyst_YYYYMMDD.xls, all weekdays 28 May 2020 - 30 Jul 2021 (296 files;
  2/5 Apr, 3 May, 3 Jun 2021, 11 Jun, 11 Nov, 24/25/31 Dec 2020, 1/6 Jan 2021 redirect to /page-404 = no session). Loop with retry/backoff (scripts/dl_cat.sh);
  no failures, but slow (~2 s/file). Header (statystyka K5) = file date in every file. C files: HTTP Last-Modified on C 16:36-19:17 UTC (latest 23 Jul 19:17 UTC = 21:17 Warsaw);
  internal last-saved 16:28-16:34 UTC on C, except 30 Jun ("Mon May 31 16:31:01", month-end artefact as in 2026; Last-Modified 30 Jun 17:06 GMT).
- Catalyst cross-check: biznesradar notowania-historyczne/<BOND>[,page] (FPC0328 p18-19, FPC0733 p20, FPC1140 p25, FPC0631 p26, PFR0330/0627/0827/0927/PF10927 p1).
  216 bond-days (29 Jun-30 Jul) agree: 24 traded bond-days with identical OHLC+volume, no biznesradar row on any official no-trade day.
  PFR0627 full 2021 history identical (18/21 Jan, 3/11 Feb, 20 Jul). Not cross-checked: FPC0427, FPC0630, FPC0725 (pages not searched), PFR0324/PFR0325 (biznesradar 404).

## Holidays (what the data show)
- No Polish holiday in the window: GPWB fixing, NBP table, Catalyst session and Santander issue exist for every C.
- CZ: no PRIBOR on Mon 5 Jul and Tue 6 Jul. pribor for C=5 Jul and C=6 Jul = 2 Jul fixing (0.66/0.80/0.94), stated in src.
- US Independence Day observed Mon 5 Jul: EURIBOR/BUBOR/NBP unaffected (no US-based field here). HU: none (bubor.date = C on all 23). TARGET: open every C.

## Levels
- WIBOR: 3M 0.21, 6M 0.25, 1Y 0.26, SW 0.10 on every C. 1M 0.17 (29 Jun) then 0.18. ON 0.09 (29-30 Jun), 0.11 (1-2, 7, 16, 19 Jul), else 0.10. TN 0.09 (29 Jun), 0.11 (7-12, 20 Jul), else 0.10.
  WIBOR 6M for WZ resets: 0.25 on every July fixing (WZ Jan/Jul lines reset 25 Jul: three-fixing mean 0.25).
- EURIBOR 3M -0.549..-0.539; 12M -0.498 (28 Jul)..-0.480 (29 Jun). PRIBOR 3M 0.66 -> 0.73, 6M 0.79 -> 0.91, 1Y 0.94 -> 1.06 (rising after the CNB 23 Jun hike).
- BUBOR 3M 1.05 -> 1.07 (9-12 Jul) -> 1.33 (28 Jul) -> 1.35; 12M 1.34 -> 1.43 -> 1.62 (28 Jul): step after the MNB 27 Jul decision.
- NBP EUR 4.5036 (6 Jul)-4.5955 (28 Jul); USD 3.7914 (29 Jun)-3.9035 (21 Jul); CHF 4.1161 (29 Jun)-4.2540 (27 Jul).

## Catalyst findings
- Stored lines: FPC0427, FPC0630, FPC0725, FPC0733, FPC1140, FPC0328, FPC0631 (GPW RR, nominal 1,000) and PFR0324, PFR0325, PFR0627, PFR0330 (GPW ASO, nominal 1,000,000).
  turnover_pln = official value (thous.) x 1000. vol = number of bonds. Only one market row per line (no BS RR rows for FPC/PFR).
- Traded C counts (of 23): FPC0630 15, FPC0725 12, FPC0427 8, FPC0328 7, FPC0733 5, FPC1140 4, FPC0631 3, PFR0330 3, PFR0627 1, PFR0324 0, PFR0325 0.
- Stale closes: PFR0324 last trade 4 Aug 2020 (102.19, 10 bonds) for all 23 C; PFR0325 11 May 2021 (102.25, 2); PFR0627 11 Feb 2021 (103.00, 3) until 20 Jul (99.00, 5);
  FPC0631 21 May (99.95, 10) until 6 Jul (98.93, 5,034); PFR0330 22 Jun (98.00, 2) until 1 Jul.
- Thin/suspicious: FPC0733 20 Jul 99.49 on 68 bonds (+0.99; ex-coupon period ended 21 Jul); FPC1140 26-27 Jul one bond each @98.97; FPC0630 8 and 13 Jul 2 bonds;
  FPC0427 26 Jul 100.19 (+0.69 vs 19 Jul). Heavy: FPC0733 15 Jul 9,630; FPC0328 20/27/28 Jul 5,942/6,150/5,150; FPC1140 19 Jul 5,044; FPC0631 6 Jul 5,034.
- Off-session trades (sheet "transakcje pozasesyjne"; not counted as traded): FPC1140 19 Jul 5,000 @1001.36 per bond; FPC0630 26 Jul 6,000 @994.09 per bond.
  (Also FPC0328 27 Apr, outside the window.) No block trades on the stored lines.
- Coupons: FPC0725 1.25% paid 3 Jul (accrued 0.00 to 30 Jun). FPC0733 2.25% ex-coupon 12-19 Jul (accrued 0.00), coupon 21 Jul. FPC0631 coupon column 0.74%. Prices clean.

## Gaps
- Left out of fpc (never traded on Catalyst before 30 Jul 2021, no last-trade price): PFR0925 (listed 28 May 2020), PFR0927, PF10927, PFR0827 (listed 23 Mar 2021).
  Their daily-file nominal reference prices on 29 Jul: 99.73, 99.89, 99.29, 99.87 (not stored). PFR1227 and PFR0228 are not listed on Catalyst.
- No 9M WIBOR in 2021. WIBID single source (scanned GPWB table, visually transcribed; WIBOR side verified 161/161 against Santander).
- Single-source fields: WIBID, EURIBOR, PRIBOR, BUBOR, NBP EUR/CHF.
