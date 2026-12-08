# Working notes: November 2021 fixings (agent "fix")
C = 28, 29 Oct; 2, 3, 4, 5, 8, 9, 10, 12, 15, 16, 17, 18, 19, 22, 23, 24, 25, 26, 29 Nov 2021 (21).
All pages were fetched 2026-12-08 (UTC). Later-published files (the GPWB 2021 annual table, Jan 2022; CNB/MNB/Bundesbank history files) were used only to read rows dated C.

Output: fixings.json (this folder). Schema of 2026-11/research/fixings.json, checked by scripts/verify_schema.py (output verify_schema.out): RESULT PASS.
- Top keys: by_date, notes (2026 `polstr` block omitted: no POLSTR in 2021). No `repo_note` (nothing odd: BondSpot repo rows 0.07 before the MPC, 0.75-0.95 from 4 Nov; 3 Nov 1/2 and 1/9 trades at 0.15/0.25 before the decision).
- Every record kind has the template key set and order: by_date[C], euribor, pribor, bubor, nbp_fx, fpc[traded], fpc[notraded]; wibor and wibor/wibid with `tn` inserted after `on` (documented 2021 difference).
- Type differences vs template (all expected): wibor.on/sw and wibid.on/sw are floats (null in Nov 2026, discontinued then); new tn paths; fpc[notraded].last_trade_date/last_trade_vol are null for PFR0927, PF10927, PFR0827 (never traded).
- by_date 21, notes 13 (list of str). vol is int.

Scripts (scripts/, all run with python3 -I): ocr_cells.py (GPWB page OCR -> ocr_p6.json; verified rows in gpwb_2021_rows.json), parse_erste.py (-> erste_parsed.json), parse_cat.py (-> cat_parsed.json), dl_cat_back.sh (Catalyst history download), build.py (-> fixings.json + checks.txt), verify_schema.py. Notes text in scripts/notes.json. xlrd 2.0.1 in pylib/ (pip --target); tesseract-ocr installed via apt for the scanned PDF.
Downloads in dl/: gpwb/ (annual PDFs + page images), erste/ (21 Codziennik PDFs + archive page), other/ (NBP, CNB, MNB, Bundesbank), cat/ (380 Catalyst daily files 2020-05-28..2021-11-29).

## Sources and access
- WIBOR/WIBID PRIMARY: GPW Benchmark annual table https://gpwbenchmark.pl/pub/BENCHMARK/files/WIBID_WIBOR/roczne/WIBID_WIBOR_stawki_referencyjne_2021.pdf (linked from https://gpwbenchmark.pl/roczne; Last-Modified 12 Jan 2022 16:12 GMT). A scanned image PDF (8 pages, 300 dpi): columns WIBID/WIBOR for ON, TN, SW, 2W, 1M, 3M, 6M, 1Y (no 9M). Read by per-cell tesseract OCR, then every C row checked visually against the image. One OCR fix: 26 Nov WIBOR 1Y 2.99 -> 2.55.
  - gpwbenchmark.pl/dane-opoznione works but now only covers 2026. The companion file Fixing/WIBID_WIBOR_Fixing_2021.pdf is a one-page averages table (not used).
  - Failed or unusable: stooq.pl/stooq.com (JavaScript proof-of-work page; not bypassed), bankier.pl and wibor.pl (Cloudflare 403), money.pl archive (404), investing.com (403), web.archive.org (proxy: hostname_blocked).
- WIBOR cross-check: Santander Bank Polska daily (Codziennik), archived at erste.pl. Archive https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum (group 10-2021 and 11-2021), PDF via regulation_file_server/download?id=<id>&lang=pl_PL (-L, browser UA; all first try). Table 'Stawki WIBOR' has WIBOR (not WIBID) O/N, T/N, SW, 2W, 1M, 3M, 6M, 1Y with change in bp. Session date is printed in 'Rynek stopy procentowej dd/mm/yyyy'. Its FX table has the NBP fixing column (EUR, USD).
- EURIBOR: Bundesbank BBIG1 csv per tenor (last update 2026-12-07 13:38:48).
- PRIBOR: https://www.cnb.cz/en/financial-markets/money-market/pribor/fixing-of-interest-rates-on-interbank-deposits-pribor/year.txt?year=2021 (idx 12/14/18).
- BUBOR: https://www.mnb.hu/letoltes/bubor2.xls, sheet 2021 (cols 6/9/15).
- NBP: https://api.nbp.pl/api/exchangerates/tables/A/2021-10-25/2021-11-30/ (one call).
- Catalyst: https://gpwcatalyst.pl/pub/CATALYST/statystyki/statystyki_dzienne/catalyst_YYYYMMDD.xls (www. host 302-redirects to the bare host). The month list (POST ajaxindex.php action=BSDailyStatistics) is empty for 2021, so files were fetched by date. 2021 files are .xls with a fixed 24-column 'instrumenty' layout (close 11, ref 12, open 14, low 15, high 16, #trades 19, vol 20, value thous. 21, block vol/value 22/23). One file (12 Jul 2021) was truncated on the first download and re-fetched.

## WIBOR cross-check (Codziennik, issued C+1)
C -> id: 28.10->163689, 29.10->163694, 02.11->163695, 03->163697, 04->163699, 05->163703, 08->163706, 09->163709, 10->(none), 12->163712, 15->163719, 16->163721, 17->163723, 18->163728, 19->163732, 22->163737, 23->163740, 24->163741, 25->163743, 26->163745, 29->163748. Chain base 163686 (C=27 Oct).
- 160 values (20 C x 8 tenors): 0 mismatches vs GPWB. Value - change = previous GPWB fixing on every tenor and C.
- C=10 Nov: no issue (archive goes 10 Nov -> 15 Nov; no 12 Nov 2021 Codziennik). Single source, but 163712's changes chain exactly to the GPWB 10 Nov row.
- 163694 (issue 2 Nov, R=2 Nov) is headed 01/11/2021 (PL holiday); its WIBOR and fixing (211/A) are 29 Oct values. Tip for curve agents: map issues to C by content/issue date, not the header.
- EUR/USD fixing column = NBP(C) on all 20 issues.
- File-server stamps (timeYYYYMMDDhhmmss in the archive href): 08:36-09:40 on the issue date; only 163719 (16 Nov 08:36:38) and 163689 (29 Oct 08:54:04) are before 09:00. Latest: 163748 (30 Nov 09:40:22), 163712 (15 Nov 09:29:16), 163741 (25 Nov 09:28:30), 163703 (8 Nov 09:28:00). Relevant if a report is timed before ~09:00.

## WIBOR findings
- Pre-MPC (28 Oct-3 Nov): ON 0.25-0.29, TN 0.33-0.59, SW 0.51-0.59, 1M 0.60-0.72, 3M 0.72-0.84, 6M 0.94-1.05, 1Y 1.23-1.35. The 3 Nov fixing (11:00) precedes that day's MPC decision.
- 4 Nov (first fixing after the decision): ON 0.93, TN 1.17, SW 1.23, 1M 1.02 (< SW, in both sources), 3M 1.26, 6M 1.70, 1Y 1.99. 5 Nov: 1M 1.32, 3M 1.56, 6M 1.87, 1Y 2.25.
- To 29 Nov: ON 0.94-1.03, SW 1.25 (1.27 on 29 Nov), 1M 1.65, 3M 1.99, 6M 2.33, 1Y 2.59. Big steps 25 Nov (3M/6M +10) and 26 Nov (3M +9, 6M +10).
- WIBID: 1M/3M/6M/1Y = WIBOR - 0.20; SW 0.19-0.20; ON 0.26-0.30 below WIBOR, TN 0.28-0.30. WIBID ON is negative on 28 Oct (-0.01) and 2 Nov (-0.02).
- WZ reset 25 Nov 2021: WIBOR 6M 18 Nov 2.01, 19 Nov 2.02, 22 Nov 2.04 (GPWB and Codziennik 163728/163732/163737 agree) -> mean 2.0233 -> 2.02%. Master values confirmed. Surrounding: 15: 1.94, 16: 1.97, 17: 1.98, 23: 2.06, 24: 2.09.

## Holidays (what the data show)
- PL 1 Nov, 11 Nov: no GPWB row, no NBP table, no Catalyst file (302), no Codziennik. Not C dates.
- CZ 28 Oct and 17 Nov: no PRIBOR row -> fallback to 27 Oct (2.18/2.46/2.64) and 16 Nov (3.17/3.43/3.70) with a src remark (template format).
- HU 1 Nov: no BUBOR row (not a C). bubor.date = C on all 21 C.
- US Thanksgiving 25 Nov (a C): every stored source fixed.

## Other fixings
- EURIBOR flat and negative: 3M -0.583 (24 Nov)..-0.553 (29 Oct); 12M -0.504..-0.455.
- PRIBOR 3M 2.18 -> 3.06 on 5 Nov (+78bp step in the source) -> 3.20; 1Y 2.64 -> 3.79.
- BUBOR 3M 2.03 -> 3.34, accelerating from 17 Nov (2.45) and 25 Nov (3.29); 12M 2.41 -> 3.97.
- NBP 210/A (28 Oct)..230/A (29 Nov). EUR 4.5942-4.7210, USD 3.9622-4.1893, CHF 4.3401-4.5089.

## Catalyst findings
- Header date = C and Last-Modified on C (16:48-18:50 GMT) for all 21 files. No block/off-session trades in FPC/PFR lines.
- traded C (of 21): FPC0630 18, FPC0725 16, FPC0733 14, FPC0631 13, FPC0427 12, FPC0328 10, FPC1140 5; PFR lines 0.
- traded=false carries: close = last session-trade close (= official close = reference on C), found by walking back through all files from 28 May 2020 (checked: close = ref = last-trade close on every carry, 0 exceptions).
  - PFR last trades: PFR0325 2021-10-07 (99.20, 2 bonds), PFR0925 2021-10-22 (96.73, 2), PFR0627 2021-07-20 (99.00, 5), PFR0330 2021-07-06 (97.50, 2), PFR0324 2020-08-04 (102.19, 10).
  - PFR0927, PF10927, PFR0827: in the files from 23 Mar 2021, never traded; close = reference price 99.89/99.29/99.87 (not a trade price); last_trade_date/last_trade_vol null; note says so. FLAG for consumers (build_specs uses x.get('last_trade_date')).
- Suspicious/thin: FPC0733 erratic (29 Oct 89.50 after open 95.10; 2 Nov 95.10; 3 Nov 89.50; 5 Nov 93.48 on 3 bonds; 25 Nov 84.00; 26 Nov 92.30, +8.30 on 146 bonds). FPC0427 and FPC0328 closes on 28 Oct are ONE-bond prints. FPC1140 1-20 bonds per day (94.00 -> 85.00). FPC0631 17 Nov one 10,000-bond trade at 97.60.
- Coupons: FPC1140 ex-coupon 18-24 Nov (accrued 0.00; coupon 27 Nov); FPC0631 coupon 0.74% to 12 Dec. No new BGK/PFR lines.

## Gaps and flags
- WIBOR C=10 Nov: single source (no Codziennik), chain-confirmed. WIBID, WIBOR TN/ON/SW/1Y are checked against the Codziennik (WIBOR) but WIBID is single source.
- OCR source: one corrected cell (26 Nov 1Y); every C row checked visually.
- PRIBOR fallbacks C=28 Oct, 17 Nov.
- PFR0927/PF10927/PFR0827 never traded (null last_trade_date). FPC0733 prints unreliable.
- Codziennik posting mostly after 09:00 (curve agents).
