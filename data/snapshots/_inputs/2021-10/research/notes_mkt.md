# Working notes: agent "mkt" (October 2021): cross-country yields, Catalyst FPC/PFR, WIBID
Outputs (this folder): curves_pap.json, catalyst.json, wibid.json. 22 C each (29 Sep - 28 Oct 2021).
Scripts: scripts/ (cat_parse.py, fetch_cat_back.sh, final_catalyst.py, build_curves.py, final_curves.py, wib_transcribed.tsv). Raw: dl/.
All Python ran under python3 -I. Only C-dated observations are used. Values are market data printed on or before C (pulled from later archives).

## Schema check
- catalyst.json: each record has the exact key order and types of the 2026 fixings.json `fpc` blocks. Traded rows are [close, vol, traded,
  last_trade_date, open, high, low, turnover_pln]. Non-traded rows are [close, vol, traded, last_trade_date, last_trade_vol, note]. 0 errors.
  - Exception: lines with no session trade since listing have close/last_trade_date/last_trade_vol = null. There is no 2026 precedent; the note explains it.
- curves_pap.json: {C: {source, rows: {country: {tenor: [close,1D,5D,1M,3M,12M]}}, notes}}, per the coordinator spec. Every array has 6 numbers or nulls. 0 errors.
- wibid.json: {C: {on,tn,sw,2w,1m,3m,6m,1y,9m(null), wibor{...}, src, src_row_date[, note]}}.

## Task A: cross-country yield table (curves_pap.json)
- I found no 2021 PAP table. strefainwestorow.pl/wiadomosci/2021MMDD/rentownosci-obligacji-wybranych-panstw-tabela returns 404.
  - forsal.pl carried the PAP "Rentowności obligacji wybranych państw (tabela)" in Nov 2019 - Jun 2020 (old artykuly/14xxxxx ids) and again in 2022 (e.g. 8574053, 24 Oct 2022).
  - Web search found no 2021 edition. The 2022 edition's 12M column does not map to a single Oct 2021 date (HU = AKK 21 Oct, PL is close to 20 Oct), so it is not used.
  - I did not check bank dailies beyond the Santander Codziennik already in SP: PKO, mBank, ING and Pekao were not searched.
- 2026 column semantics confirmed: the 1D/5D/1M/3M/12M columns are LEVELS (e.g. PL 2Y 5.03 | 5.13 | 4.77 ...), not changes. I followed that.
  - 1D = previous observation of the series before C.
  - 5D/1M/3M/12M = last observation on or before C-7d, C-1M, C-3M or C-12M. The observation may be at most 5 days stale, otherwise the cell is null.
- Sources (BUILT table):
  - PL: Santander "Codziennik" bond table (DS1023 2Y / DS0726 5Y / DS0432 10Y), header = C.
    - The 1M/3M/12M cells before 31 Aug 2021 use a BondSpot ~11:00 FIXING proxy, not a close. It is the fixed-rate line closest to the tenor (master fixing_history), e.g. 12M 2Y = OK0722 and 10Y = DS1030 (DS0432 was never fixed). Each such cell is named in the C notes.
  - DE: Bundesbank Svensson zero-coupon 2/5/10Y (BBSIS ...ZST...). This is a FITTED yield, about 2-5bp below the Santander implied Bund (PL10Y - spread).
  - USA: Treasury par yield curve CSV.
  - UK: BoE GLC nominal spot curve (fitted).
  - JP: MoF jgbcme_all.csv.
  - HU: AKK benchmark yields 3Y/5Y/10Y (https://www.akk.hu/api/data/xpose3-dwh/data?query=getBenchmark&dateStart=..&dateEnd=..).
  - FR/IT/ES/PT/IE 10Y: DERIVED = Santander implied Bund + Santander 10Y spread to Bund (integer bp). Available from the 31.08.2021 header, so 3M/12M are null.
  - Null: CZ (all tenors), TR (all), and FR/IT/ES/PT/IE 2Y/5Y.
- Access failures:
  - investing.com: 403 to curl. WebFetch returns only the latest rows. The investing API was not used (permission denied).
  - marketwatch: bot captcha.
  - stooq: proxy tunnel closed.
  - ECB data portal: 503 for most of the session. The broad FM query was refused ("access blocked"), so I stopped.
  - BoE IADB: access denied (the zip archive worked).
  - CNB/MF CR (daily CZ yields) and Turkey: no free daily source found.
- FLAGS:
  - US close null on C = 11 Oct (Columbus Day). The 12 Oct 1D column = 8 Oct.
  - HU: AKK (and MNB BUBOR) have values for 22 Oct 2021 (23 Oct fell on a Saturday), so the brief's "HU holiday Fri 22 Oct" is NOT confirmed. Please re-check the HU calendar.
  - CZ holiday 28 Oct is moot (CZ is null).
  - The Santander daily for C is uploaded on R (~09:00), which is after the R cut-off. The levels are still C closes; the daily id and upload time are in each C note.

## Task B: Catalyst (catalyst.json)
- Source: gpwcatalyst.pl/pub/CATALYST/statystyki/statystyki_dzienne/catalyst_YYYYMMDD.xls.
  - Default curl UA worked (a browser UA timed out).
  - All 2021 files are .xls (sheet 'instrumenty'). Header date asserted from sheet 'statystyka'.
- Lines: the 7 FPC (GPW RR, nominal 1,000) and the 8 listed PFR (GPW ASO, nominal PLN 1,000,000, so vol = bonds). PFR1227/PFR0228 are unlisted and excluded.
- turnover_pln = file 'Wartość obrotu' (thousand PLN) x 1000.
- Non-traded lines: close = last session trade close, found by scanning every Catalyst file back to 28 May 2020 (301 files). The note gives the C reference price.
  - PF10927, PFR0324, PFR0827 and PFR0927 had no session trade since listing. PFR0925 had none until 22 Oct 2021. These get close null (reference price in the note).
- FPC traded on most C. PFR prints in the window: only PFR0325 (7 Oct, 2 bonds) and PFR0925 (22 Oct, 2 bonds).

## Task C: WIBID (wibid.json)
- gpwbenchmark.pl/dane-opoznione is a rolling current-year table (no 2021 rows), and stooq is unreachable.
- Source: GPW Benchmark's annual table https://gpwbenchmark.pl/pub/BENCHMARK/files/WIBID_WIBOR/roczne/WIBID_WIBOR_stawki_referencyjne_2021.pdf. It is a scanned image (8 pages, no text layer).
  - I rendered pages 5-6 (pdftoppm 200dpi, rotated) and MANUALLY transcribed them (scripts/wib_transcribed.tsv).
  - Columns: WIBID/WIBOR ON, TN, SW, 2W, 1M, 3M, 6M, 1Y.
- Validation:
  - All 8 WIBOR columns x 22 C match the Santander daily: 0 mismatches.
  - WIBOR-WIBID = 0.20 for 2W-1Y on every row except 1M on 1 Oct (0.19), which I re-read.
- 9M: not in the 2021 GPWB table (that tenor was no longer fixed), so "9m" is null.
- Notable: on 7 Oct (the first fixing after the 6 Oct MPC hike) TN/SW and the whole curve jump, e.g. WIBID 3M 0.05 -> 0.43 and WIBOR 3M 0.25 -> 0.63.
