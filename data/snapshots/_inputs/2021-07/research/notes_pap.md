# Notes agent "pap" — July 2021 (R 30 Jun seed .. R 30 Jul), PAP cross-country table + PAP close

Output: `pap.json` in this folder, keyed by R (23 R). Each entry is `{["flags"], "pap_table", "pap_close"}` and uses the same sub-schema as
`2026-09/research/curves_pap_1.json` (`pap_table` keys url/published/columns/array_order/rows; row keys name_pl, stamp, live, after_C,
intraday_on_C, y2, y3, y5, y10, d1, tenor arrays, c_close, c_close_src, note; `pap_close` keys url/time/quote_time/y2/y5/y10/bonds/eurpln/usdpln/note).
`flags` is optional, as in the template, and goes before pap_table. Flag strings start with "PAP table" or "PAP close note".

**Schema check** (`scripts/schema_check.py`, `schema_check.log`): this file is checked against every 2026 `curves_pap_*.json` for path
sets, leaf types and key order. Result: **0 key/order errors**. There are 4 type notices, all the same thing: `null` inside the tenor arrays.
They are the 12M entry of the 19 Jul and 22 Jul editions, which print only 5 columns. The builder already writes `None` into arrays for
after_C rows. One template path is not used here: list-type stamps (`stamp[]`).

## A. Source and dating
- **The table existed in 2021.** It is the same PAP Biznes/Bloomberg piece, but the slug has no "-tabela". The URL is
  `https://strefainwestorow.pl/wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw`, and the 2026 slug returns 404 for 2021.
- The listing (pages 3070-3140, ~4 pages/day, fetched 8 Dec 2026) has an edition for every Polish session from 28 Jun to 5 Aug, **except 28 Jul**.
  That date returns 404 and is not in the listing (only the two FX/FI pieces are). There are no weekend editions.
- The rows and columns are the same as in 2026: PL, HU (3Y), CZ, TR, IE, IT, PT, ES, DE, FR, UK, JP, US; current, 1D, 5D, 1M, 3M, 12M.
  - The header is "Rentowność YYYY-MM-DD", where the date = R.
  - **There is no per-row stamp column**, so stamp = null everywhere. This follows the precedent of the unstamped 2026 editions
    (4 and 11 Sep, 6-16 Nov).
  - The 19 Jul and 22 Jul editions have no 12M column.
- **Publication times:**
  - 30 Jun-14 Jul: 06:54-07:42.
  - 15 Jul 08:06 and 16 Jul 08:14.
  - **19-30 Jul: 09:18-11:44**, i.e. after the 09:00 open of R. Those editions are used only for their C-dated columns (rule: a
    later-published page may be read for values dated C). This is flagged on every such R.
- **Dating method** (`scripts/build_pap_table.py`; diagnostics in `classify.py`/`classify.log`, `xcheck.py`, `solve.py`):
  - Weekday calendar. Early editions: current = C close, 1D = C-1, 5D = C-5 sessions. Live editions: 1D = C close, 5D = R-5 sessions.
  - Every EU/CEE/TR c_close is checked against the other editions that carry the same date (later 1D/5D cols). The row note names
    the confirming editions.
  - Classification by edition:
    - Editions <= 15 Jul: current col = C close for all EU/CEE/TR rows.
    - 16 Jul (08:14): early for PL, HU, CZ, IE, ES, FR, UK and TR. **DE, IT and PT mix tenors** (DE 2Y, IT 10Y and PT 2Y already moved 1bp
      on R), so these rows are after_C with d1 per tenor taken from the 22 Jul edition 5D col.
    - 19-30 Jul: PL, CZ, IE, IT, PT, ES, DE, FR and UK are **live on R** (current differs from the C close; 1D = C close, confirmed by
      the later 5D cols), so after_C with d1 = 1D col. HU had not updated (current = C close, confirmed). TR is handled by hand (C).
- **JP/US:** published at 13:54-18:44 JST and 00:54-05:44 New York, so live = true with d1 = 1D col. This is inferred, not cross-checked.
  The builder drops live rows, and US comes from the Treasury curve anyway.
- **Unverified:** the C = 21 Jul closes (R 22). The only source is the 22 Jul edition 1D col, because the 28 Jul edition, whose 5D col
  would carry them, does not exist. Flagged.

## B. Special R
- **R 28 Jul (C 27 Jul): no edition on R.** pap_table = the 27 Jul edition (09:20 on C, the last edition before R).
  - Its current col is an intraday-on-C morning quote (for HU, the 26 Jul close), and its 1D col is the 26 Jul close.
  - d1 = c_close = the 27 Jul close from the **4 Aug edition 5D col** (later page, C-dated value).
  - Rows are intraday_on_C = true; for HU, neither flag is set.
  - **A 2026-style builder only swaps in d1 for after_C rows, so it must be told to use d1 here** (flagged).
  - JP/US d1 are the 26 Jul closes (C-1).
  - The 29 Jul edition is not usable: its 1D col is the 28 Jul close.
- **Holidays:**
  - CZ 5-6 Jul: R 6 and R 7 CZ = the 2 Jul close, an identical row. Flagged.
  - TR 15 Jul: R 16 TR = the 14 Jul close.
  - TR Kurban Bayrami 20-23 Jul: R 21/22/23 TR = the 19 Jul (half-day) close. R 26: TR is live on reopening, after_C with d1 = the 19 Jul close.
  - TR R 27: tenors inconsistent, d1 per tenor from the 3 Aug 5D col (low confidence).
  - US 5 Jul: R 6 US d1 = 2 Jul. JP 22-23 Jul: noted.
- **Stale TR 2Y:** the Bloomberg TR 2Y row has been frozen since the 28 Jun edition (17.63 / 17.62 / 18.24 / 17.88 / 18.43 / 8.75). The TR 12M
  col (8.75 / 11.56 / 12.80) is frozen too. Flagged on R 30 Jun and noted in every TR row.
- **Generic rolls:**
  - **PL 10Y DS1030 -> DS0432 on 28 Jul:** Bloomberg close 1.51 -> 1.69, +18bp. This matches the PAP FX/FI switch. Flag R 29.
  - **FR 5Y on 27 Jul:** -0.65 -> -0.51 while DE 5Y moved -2bp. Flag R 28/29.
  - HU 3Y +8bp on 8 Jul while 5Y/10Y were flat: possible roll, note only.
- PL day moves of -15/-14bp (5Y/10Y) on 30 Jun and -16/-14bp on 19 Jul are market moves: they are confirmed by the PAP FX/FI quotes, and no
  benchmark changed.

## C. PAP close (Dzień na FX/FI, last piece on C)
- There are 2 pieces per session (morning ~09:30-10:20, afternoon 15:28-18:34), with quote tables of the form "weekday HH.MM" for current
  and previous sessions.
- Every pap_close was checked against the previous-session column of the next piece: weekday and time label, EUR/PLN, and the 3 yields
  (equal to printed precision). All 23 checks matched. On 29 Jul, the 10:10 piece has no DS0726 row.
- Benchmarks:
  - 2Y OK0423 / 5Y DS0726 / 10Y DS1030 up to C = 27 Jul.
  - **From the 28 Jul 09:32 piece: 2Y DS1023, 10Y DS0432** ("*Nastąpiła zmiana benchmarku obligacji 2-letnich z OK423 oraz 10-letnich
    z DS1030"); 5Y DS0726 unchanged.
  - bonds.OK0128/PS0131/DS1035 = null (the 2026 key set is kept).
- Bloomberg PL C close minus the PAP quote is -5..+5bp. Two quotes taken before 16:00 are >= 5bp off and are flagged:
  - **R 30 Jun:** 15:43 quote, 10Y -5.
  - **R 5 Jul:** 15:41 quote, 2Y +5.
- The 6 Jul 17:18 piece mislabels its previous-session columns. Its 16:30 column is confirmed by the 7 Jul piece. Noted.

Per-C detail: see `close.log` (one line per R: pieces on C, next-piece check, BBG-PAP bp).

## D. Files
- Raw HTML:
  - `dl/tab/` (tables 21 Jun-6 Aug)
  - `dl/fx/` (58 FX/FI pieces 28 Jun-5 Aug + 16 Sep)
  - `dl/list/` (listing pages)
- Parsed data: `paptab_raw.json`, `fx_raw.json`, `list_slugs.txt`, `refs.json` (date -> close observations).
- Intermediate outputs: `pap_tables.json`, `pap_close_raw.json`.
- Scripts in `scripts/`:
  - fetch_tab.sh, fetch_list.sh, fetch_fx.sh
  - paptab.py, fxparse.py
  - xcheck.py, solve.py, mode.py, classify.py
  - build_pap_table.py, build_close.py, merge.py
  - schema_check.py
- Re-run: `python3 -I scripts/paptab.py dl/tab paptab_raw.json; python3 -I scripts/fxparse.py dl/fx fx_raw.json;
  python3 -I scripts/build_pap_table.py; python3 -I scripts/build_close.py; python3 -I scripts/merge.py; python3 -I scripts/schema_check.py pap.json`.
- No BondSpot cross-check of the PL generics was done: BondSpot fixings were available only for C 29 Jun-2 Jul in SP/jul/raw.
