# Working notes: August 2021 curves (agent "curves"; C = 29 Jul - 30 Aug 2021, 23 C; R = next Polish session)

Output: curves.json in this folder, keyed by C. Per C: `R`, `pap`, `pap_close`, `fpc` (key order and value types identical to the
`pap`, `pap_close` and `fpc` blocks of 2026-11/specs/2026-11-26.json), plus `official_xcheck` and `flags`.
**Schema check (scripts/schema_check.py, schema_check.log): 23 C, 0 errors.**
The checks cover block key order, scalar types, 6-element numeric/null arrays and fpc entry keys/types.

## 1. Cross-country table (`pap`)
**The PAP/Bloomberg table exists in 2021.** It is the same PAP Biznes feed on strefainwestorow.pl under a different slug:
`/wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw` (no "-tabela").
- Editions: one per weekday, 29 Jul - 31 Aug, all HTTP 200. The 28 Jul edition is a 404.
- Text: "Rentowności dla typowych obligacji, podane za agencją Bloomberg (PAP Biznes)". Columns: current, 1D, 5D, 1M, 3M, 12M.
- Rows: PL, HU (3Y/5Y/10Y), CZ, TR, IE, IT, PT, ES, DE, FR, UK, JP, US. **No row stamps in 2021.**
- Found via the strefa listing `wiadomosci?page=3015..3125`. The month of August 2021 sits on pages ~3027-3088 (8 Dec 2026).

**Publication times.** 29 Jul 10:06 and 30 Jul 09:22. All other editions are 06:50-07:16.

**Which C close each edition carries** (scripts/xcheck.py, paptab_raw.json):
- In the ~07:00 editions, the current column of the EU/CEE/UK/TR rows equals the 1D column of the next edition. So current = C close
  (same as the 2026 06:40 editions), and the edition is used as printed: `[close,1D,5D,1M,3M,12M] = [current,1D,5D,1M,3M,12M]`.
- **JP and US rows are live on R** (Tokyo session of R / Asian-session UST quote):
  - close = the 1D column of the R edition (JP = C Tokyo close, US = C NY close).
  - 1D = the 1D column of the C edition (published on C morning).
  - 5D..12M are as printed in the R edition (relative to R). This is noted in row_stamps.
- **C 29 Jul (R 30 Jul):** the R edition was published at 09:22, after the open, with an intraday current column.
  - close = its 1D column.
  - 1D..12M come from the 29 Jul 10:06 edition (relative to C).
  - Flagged.
- Polska and USA rows are recorded too (coordinator request).
- Turcja is included as in the 2026 spec. TR 2Y looks stale at times: 17.63 for many days, with the next edition's 1D printing 17.62.

**Cross-check against dated official series** (scripts/offcheck.py; `official_xcheck` in each C):
- **DE:** Bundesbank BBSIS `D.I.ZST.ZI.EUR.S1311.B.A604.R{02,05,10}XX.R.A.A._Z._Z.A` (Svensson zero-coupon, listed Federal securities).
  Level 3-5bp below PAP. Daily moves agree: 25-26 Aug jump +6bp in both.
- **UK:** BoE GLC nominal spot curve, close of business (glcnominalddata.zip, file "2016 to 2024").
  - 2Y matches PAP within 1-3bp. 10Y zero is ~8bp above the PAP generic.
  - The moves agree (6 Aug +9/+10bp).
  - BoE has no 30 Aug row (bank holiday).
  - IADB par 5Y/10Y (IUDSNPY/IUDMNPY) was downloaded too (dl/boe_iadb.csv).
- **JP:** MoF jgbcme_all.csv (constant-maturity par, JSDA reference). Matches the PAP JP C close within 1bp. No row on 9 Aug (holiday).
- **No dated daily official source was obtained for the other countries:**
  - **FR:** the Banque de France webstat API is gone (404).
  - **ES:** Banco de España ti_1_3 only has average traded yields by original-maturity bucket. These are not benchmark-comparable, so they
    are not used.
  - **CZ:** CNB ARAD/kurzy blocked. The methodology doc is only for the LTIR.
  - **HU:** the ÁKK reference-yield page is a JS app, and its data API returned 404.
  - **IT, PT, IE:** no daily official series. The Eurostat daily Maastricht series has been withdrawn, and the ECB API blocked us (400).
  - These countries therefore rely on the PAP/Bloomberg table only.

**Flags in `flags`:**
- **UK 30 Aug Summer Bank Holiday:** the 31 Aug edition's UK row is the 27 Aug close carried.
- **JP 9 Aug holiday:** the close is the 6 Aug close carried.
- **Later revisions, kept as published on R:** the next edition's 1D differs from the R edition's current column. This hits CZ by 1-5bp on
  several C (e.g. C 9, 16, 23, 25 Aug) and TR 2Y.

## 2. PAP-style Polish close (`pap_close`)
**Source:** PAP Biznes "DZIEŃ NA FX/FI" pieces republished on strefainwestorow.pl. 46 pieces, 29 Jul - 31 Aug (dl/si/fx, fx_raw.json).
- **Every C has an afternoon piece** (15:35-17:24). The 17 Aug morning piece is not in the listing.
- **Used:** the first (latest) quote column of C's last piece (quote time 15:23-17:02), with EUR/PLN and USD/PLN from the same column.
- **Next-day check:** in every C, the next morning piece repeats that column as its previous-session column.
- **2021 benchmarks:** DS1023 (2Y), DS0726 (5Y), DS0432 (10Y). They are unchanged in every piece and no benchmark-change footnote was seen.
  `bonds` is therefore keyed by these three. The 2026 keys OK0128/PS0131/DS1035 did not exist in 2021.
- **The note records:**
  - the Bloomberg PL C close from the PAP table;
  - the Santander daily (archived at erste.pl, SP/aug/santander.json) end-of-day close. Its benchmarks are WS0922/DS0725/DS1030 up to
    C 3 Aug. It switches to DS0432 (10L) from C 4 Aug and later to DS1023 (2L).
- **No C has a gap of 5bp or more** between the PAP quote and the Bloomberg close. Santander 2L is often 5-10bp above PAP: Santander quotes
  bid at end of day, and its 2L series differs.

## 3. Catalyst closes (`fpc`)
**Source:** gpwcatalyst.pl daily statistics files `pub/CATALYST/statystyki/statystyki_dzienne/catalyst_YYYYMMDD.xls` (sheet `instrumenty`).
- Fetched with the default curl user agent; the browser user agent failed. Files cover 4 Jan - 31 Aug 2021.
- Holidays return 302 (6 Jan, 2 Apr, 5 Apr, 3 May, 3 Jun).
- **Fields:**
  - close = "Kurs zamknięcia" (%). On untraded days this equals the reference price carried.
  - vol = session volume in pieces.
  - traded = session trades > 0.
  - last_trade_date = the latest session trade on or before C, scanning back to 4 Jan 2021.
- **All 15 lines are listed every C:** FPC0427/0630/0725/0733/1140/0328/0631 (GPW RR) and PFR0324/0325/0925/0627/0330/0927, PF10927,
  PFR0827 (GPW ASO, 1m nominal).
- **No session trade in 4 Jan - 30 Aug 2021:** PFR0324, PFR0925, PFR0927, PF10927, PFR0827. Their last_trade_date is null and flagged.
- **Off-book block trades** are not counted as traded, but are flagged on the C they occur (e.g. FPC0630 1,499 pcs on 23 Aug).

## Files
- Scripts (scripts/): paptab.py, xcheck.py, boe.py, offcheck.py, fxparse.py, catalyst.py, build.py, schema_check.py.
- Raw parses: paptab_raw.json, fx_raw.json, catalyst_raw.json, uk_spot.json, jp_mof.json.
- Downloads: dl/ (si/tab, si/fx, si/list, cat, bbk_zst_*.csv, glc, jgbcme_all.csv).
- Rebuild order: `python3 -I scripts/build.py`, then `python3 -I scripts/schema_check.py`.

**Point-in-time:** the R-morning editions (~07:00) were available before the pre-open. Later pages, such as next editions, Santander
next-morning dailies and next-morning FX/FI pieces, were read only to cross-check values dated C. Values are never taken from a later date.
