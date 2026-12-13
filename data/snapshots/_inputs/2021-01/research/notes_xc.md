# Working notes: cross-country government yield table, January 2021 (agent "xc")
Output: xc_tables.json in this folder, keyed by C (20 C: 2020-12-29 ... 2021-01-28). Per C: `source`, `data`, `lag_dates`, `notes`,
plus an extra key `obs_dates` (the actual observation date behind every number, same shape as `data`; not in the requested
schema, appended last so consumers can ignore it).
`data` rows (2026 PAP order): Polska, Węgry (3Y/5Y/10Y), Czechy, Turcja, Irlandia, Włochy, Portugalia, Hiszpania, Niemcy, Francja,
Wielka Brytania, USA, Japonia. Each tenor is [close, 1D, 5D, 1M, 3M, 12M] = yield LEVELS in % (not changes).

## Column convention (from the 2026 PAP/Bloomberg tables)
- 2026-11 specs `pap.cols` = close, 1D, 5D, 1M, 3M, 12M; the curves notes show the columns are levels:
  - 1D = previous session close (e.g. the 13 Nov 2026 edition 1D col = the 11 Nov print).
  - 5D = close one calendar week earlier (2 Nov 2026 edition, C 30 Oct: 5D dated 23 Oct; 3 Nov: 26 Oct; 4 Nov: 27 Oct).
  - 1M = close one calendar month earlier, or the last session before it (notes_curves2 Nov: the 30 Nov edition (C 27 Nov) 1M col
    = the 27 Oct close; the 1 Dec edition (C 30 Nov) 1M = the 30 Oct close; July: 1M = 29 May for C 30 Jun because 30 May was a
    Saturday).
  - 3M and 12M: no dated check was possible from the 2026 files. I assumed the same rule: C minus 3 or 12 calendar months, last
    session on or before that date.
- Rule applied here, per series and using only observations dated <= C:
  - close = last observation dated <= C.
  - 1D = last observation strictly before the close observation.
  - 5D = last observation <= C-7d.
  - 1M/3M/12M = last observation <= C minus 1/3/12 months (day clipped to the month end).
- `lag_dates` gives the nominal targets:
  - 1D = the previous weekday, skipping 25 Dec and 1 Jan.
  - 5D, 1M, 3M and 12M = calendar dates (the value is the last close on or before each).
  - `obs_dates` gives the real dates. No value is dated after C (asserted).

## Sources (all fetched 8 Dec 2026; raw files in dl/)
| Row | Source | Notes |
|---|---|---|
| Polska | BondSpot TBSP fixing yields, 2nd fixing (~11:00 CET, not a close). Master `2021-master/fixing_history_2020-08-24_2021-12-30.json`; Dec 2019-Jan 2020 (12M col) from bondspot.pl `fixing_obligacji?date=` pages (dl/bondspot/, 16 dates + 18 Jan 2021, which matches the master exactly) | Generic mapping below |
| Niemcy | Bundesbank BBSSY daily yields of the *current* 2Y Schatz / 5Y Bobl / 10Y Bund (BBSSY.D.REN.EUR.A610/A620/A630...) | 2 decimals; no 1 Jan value |
| USA | US Treasury daily par yield curve CSV 2019-2021 (2/5/10 Yr) | the US row uses the Treasury curve of C, as the 2026 builder did |
| Wielka Brytania | BoE IADB IUDSNPY (5Y nominal par) / IUDMNPY (10Y nominal par); 2Y = BoE GLC nominal **spot** 2Y (glcnominalddata.zip, 2016-2024 file) | the 2Y is a zero rate (IADB has no 2Y par series); at 2Y the gap to par is < 1bp at these levels |
| Hiszpania | Banco de España table ti_1_3 (daily secondary-market yields, Bonos y obligaciones del Estado, "conjunto del mercado"): 2Y = the "De 1 a 2 años" bucket, 5Y = "5 Años", 10Y = "10 Años" | These are trade averages, not closes. An outlier screen drops prints > 15bp from the median of the previous 5 observations (xcheck.log): 2Y 20 Jan and 27 Jan 2021, 5Y 27 Jan 2021 (and two 2020 2Y prints). The 2Y bucket is 1-2y, not a 2Y benchmark |
| Portugalia | Banco de Portugal BPstat, domain 26 dataset 690b7b36...: daily yield on fixed-rate Treasury bonds, residual maturity 2/5/10y (series 12099454/57/59, source LSEG, metric "Average") | |
| Węgry | AKK benchmark (reference) yields, 3Y/5Y/10Y, via the AKK website's public data endpoint `/api/data/xpose3-dwh/data?query=getBenchmark` | 3Y is the HU tenor, as in PAP |
| Japonia | Japan MoF JGB constant-maturity rates (jgbcme_all.csv) | |
| Włochy, Francja, Irlandia | **10Y only, DERIVED** = Bundesbank 10Y + the 10Y spread vs the Bund from the Santander Bank Polska daily (Codziennik, "risk" block parsed by agent curves1: SP/agent_jan_curves1/sbp_raw.json, read only) | 2Y/5Y are null |
| Czechy, Turcja | none | all null |

Sources tried that failed:
- stooq.pl/.com CSV: connection reset, and a JavaScript proof-of-work bot check. Not bypassed.
- ECB SDW: the FM dataset has no daily bond yields; the API also returned intermittent 503s.
- Eurostat irt_lt_mcby_d: discontinued.
- Banque de France Webstat: connection reset.
- AFT, investing.com, cbonds, CNBC, Reuters, Bloomberg, WSJ: 401/403.
- worldgovernmentbonds: its private API was not used.
- CNB/ARAD: only a monthly basket series was found (kurzy.cz SVSDM21).
- TCMB EVDS: needs a key.
- Banca d'Italia BDS table BMK0200 (daily benchmark yields): it exists, but no REST path was found in the time available.

## Poland: generic-bond mapping (Bloomberg/PAP generics vs BondSpot)
- Close, 1D, 5D and 1M columns (dates >= 25 Nov 2020):
  - 2Y = **PS0123**, 10Y = **DS1030**.
  - 5Y = **PS0425** up to 25 Jan 2021, then **DS0726** from 26 Jan 2021.
- Evidence: the PAP FX/FI afternoon pieces read by plfacts2/curves2 (Bloomberg quotes):
  - 18 Jan: 10Y 1.18 / 5Y 0.33 / 2Y 0.05. Fixings: DS1030 1.18, PS0425 0.34 (DS0725 0.34), PS0123 0.02.
  - 26 Jan 15:58: "5-latek 0,53 proc. (nastąpiła zmiana benchmarku na DS0726)". DS0726 fixing 0.53.
  - 27 Jan: 2Y 0.00 = PS0123 0.00; 10Y 1.15 vs DS1030 1.13.
- Before 26 Jan, PS0425 and DS0725 fixings are within 0-2bp of each other, so that choice is immaterial. Santander's daily labels
  its bonds WS0922/DS0725/DS1030; those are not used.
- **5Y roll flag:**
  - C 26 Jan: the close is DS0726 (0.53), while the 1D (25 Jan) is still PS0425 (0.35).
  - C 27 and 28 Jan: the close and 1D are DS0726.
  - The 5D (19-21 Jan) and the 1M/3M/12M cols are other bonds, so about +15-18bp of roll is included in every 5Y change from
    26 Jan.
- 3M and 12M columns (generic unknown): the fixed-coupon line (PS/OK/DS/WS) whose residual maturity is closest to the tenor on that
  date. 3M: 2Y WS0922, 5Y DS0725, 10Y DS1030. 12M: 2Y DS1021 or PS0422, 5Y PS1024, 10Y DS1029. Each C's notes list the bond per
  column.
- Fixing yields are mid-morning fixings, not closes. The PAP 16:xx quotes differ by 0-3bp (2Y up to +3bp).
- A check requires every PL column to be the exact expected Polish session (PL holidays coded): there are no gaps.

## Hungary
AKK benchmark rolls are visible in the notes (lines per column):
- 3Y: 2023/C -> 2024/C from 4 Jan 2021.
- 10Y: 2031/A -> 2033/A on 13 Jan 2021. This shows as a 10Y step of about +7-15bp (the 18 Jan close of 2.32 against a 5D (11 Jan)
  of 2.17).
- 12M cols are 2022/C, 2025/C and 2030/A.
- AKK 10Y is 4-11bp below Bund + Santander HU spread on every C. This is a basis between the AKK benchmark and LSEG; it is flagged
  in the notes where it is 8bp or more.

## Holidays / flags (in each C's notes)
- **US 18 Jan (MLK):** no Treasury curve. The USA close col = the 15 Jan curve, 1D = 14 Jan. Flagged in C 2021-01-18.
- **JP 11 Jan (Coming of Age Day):** no MoF print. The close col = 8 Jan, 1D = 7 Jan. Flagged in C 2021-01-11. JP 31 Dec-3 Jan: no
  prints, so the 1D for C 4 Jan = 30 Dec.
- 1 Jan: no observation in any series. It only affects lag columns:
  - The 1D of C 4 Jan = 31 Dec where a 31 Dec value exists: US, UK, PT, ES.
  - Otherwise it is 30 Dec: Bundesbank, AKK, JP.
  - BPstat carries prints on 25 Dec and 1 Jan; for DE/ES/PT, weekend, 25-26 Dec and 1 Jan observations are dropped.
- ES close not usable (outlier screen): 2Y on C 20 Jan and 27 Jan, 5Y on C 27 Jan. The close col is the previous print; flagged.
- IT/FR/IE derived 10Y:
  - Values appear only when a Santander table header equals the column's date.
  - No Santander tables exist for 23-30 Dec 2020, so C 29 Dec, C 30 Dec and the 3M/12M cols are null. **C 5 Jan is also null**:
    the next daily (7 Jan) is headed 6 Jan.
  - The 4 Jan daily is headed "12/31/2019", read as 31 Dec 2020 (an evident typo; the Bund in the spread matches 31 Dec 2020).
  - The 1M col exists only where a mid-December table matches (C 11-21 Jan).
  - Accuracy is about +-2bp (2-decimal Bund, LSEG Bund benchmark vs the Bundesbank current Bund).
  - Check against countries with direct data, PL/ES/PT 10Y vs Bund + Santander spread: mostly within +-3bp. ES is +7bp on 25 Jan
    (a BdE trade average). See xcheck.log.
- CZ and TR are null for every C (no reachable official daily source).

## Gaps
- Czechy, Turcja: all null.
- Włochy/Francja/Irlandia: 2Y and 5Y are null. 10Y covers 17 of 20 C (all but 29 Dec, 30 Dec and 5 Jan), with only partial lag
  columns.
- 3M/12M column rule is assumed, not verified against a 2026 table.

## Run
- `python3 -I scripts/build.py <this dir> <2021-master>/fixing_history_2020-08-24_2021-12-30.json <SP>/agent_jan_curves1/sbp_raw.json`
- It writes xc_tables.json and xcheck.log.
- Downloads: dl/ust_*.csv, jgbcme_all.csv, bbk_D.REN.*.csv, boe.csv, boe_spot2y.csv (extracted from boez/glc.zip), bde/ti_1_3.csv,
  bp_pt.json, akk_bm2.json, bondspot/fix_*.html.
- Fetcher: scripts/fetch_bs.sh.
