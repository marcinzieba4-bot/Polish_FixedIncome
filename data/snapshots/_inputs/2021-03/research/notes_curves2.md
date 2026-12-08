# Working notes: March 2021 curves, part "curves2" (pap_table + pap_close; seed R 2021-02-26 + 23 March R)
Output: curves.json in this folder, keyed by R (24 entries). Each entry: `C`, optional `flags` (list of str, 10 R), `pap_table`, `pap_close`, in the key order of
the 2026 curves_pap_*.json entries (the Erste/IRS keys belong to curves1 and are absent here). scripts/schema_check.py (schema.log): **vs 2026-11 part 2 (10 R): 0 errors,
0 notices; vs all May-Nov 2026 curves_pap_1/2 (149 R): 0/0** (entry key order as a subset, pap_table / row / pap_close key order, row codes and order, leaf types,
array lengths). One deliberate deviation: `pap_close.bonds` is keyed by the 2021 benchmark tickers PS0123/DS0726/DS1030 with their quoted yields (the 2026 keys
OK0128/PS0131/DS1035 do not exist in 2021). build.py asserts 1129 checks (build.log); scripts/sim_builder.py replays the PAP part of build_specs_nov.py: OK, 11 PLN rows
per R (10 on R 22 Mar: TR live), c_close = first array element for every kept row (sim_builder.log).

## Finding: the 2021 equivalent exists
PAP Biznes published the Bloomberg table daily in 2021 on strefainwestorow.pl as **/wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw** (no "-tabela" suffix;
the 2026 URL 404s). Same layout as 2026: 13 countries (PL, HU 3Y/5Y/10Y, CZ, TR, IE, IT, PT, ES, DE, FR, UK, JP, US), columns current/1D/5D/1M/3M/12M, header =
edition date "YYYY-MM-DD", footer "Rentowności dla typowych obligacji, podane za agencją Bloomberg.(PAP Biznes)". No stamp column (stamp null everywhere).
Editions on every R except **29 Mar 2021** (404, and absent from the listing pages that hold both 29 Mar FX/FI pieces). R editions published 07:22-07:46 CET, all before
09:00; no after_C rows, no alt edition. So the table is read, not built, for 23 of 24 R.

## As-of model (scripts/xcheck.py, xcheck.log; scripts/longcols.py, longcols.log)
- EU/CEE/UK rows: current = close of the previous weekday A (= C), 1D = close of the weekday before A, 5D = close of A-7. Cross-checked against the next edition's 1D col
  and the 5D col of the edition a week later: PL, CZ, DE, FR, IT, ES, PT, IE, UK verified in all 23 read R (row notes quote the editions). HU: 3 R disagree, all explained
  by the HU holiday (15 Mar) and Easter Monday (5 Apr) shifting the 16 Mar / 6 Apr editions' cols.
- JP/US rows: live (Tokyo afternoon / US overnight at 07:3x CET); current = R-morning print, d1 = 1D col = C close (c_close_src "d1 column of this edition"), as in 2026.
- 1M/3M/12M cols (longcols.log): close about one month / three months / twelve months before A, stepping back over weekends (e.g. the 30 Mar edition: 26 Feb,
  29 Dec 2020, 27 Mar 2020); the late-March editions use the 25 Dec 2020 Bloomberg print for 3M.
- **TR is irregular**: the current col is the latest Bloomberg print, which in editions published after the Istanbul open (09:30 TRT = 07:30 CET) can already be an
  R-morning print; later editions' 1D/5D cols disagree with the current col in 17 of 23 read R (mostly 1-15bp, TR 2Y generic often not updated). Kept as published
  (live false, current col = c_close) except **R 22 Mar**: 10Y 15.79 vs 13.60 (19 Mar close in the 1D col of the same and next edition) = Monday-morning print after the
  CBRT governor's dismissal (Sat 20 Mar) -> row set live, d1 = 1D col (15.74/14.67/13.60), flagged; the builder drops live rows.

## pap_table special cases (flags)
- **R 29 Mar (C 26 Mar): BUILT table** (`published` = "built from C-dated closes", `url` = the 30 Mar edition, columns[0] "26.03.2021 (C close)"). Every value is a
  C-or-earlier dated close read from other editions: current = 30 Mar edition 1D col (EU/CEE/TR/UK; published after R, read only for the 26 Mar value) and 2 Apr edition 5D
  col (JP/US); 1D = 26 Mar edition (25 Mar), 5D = 22/23 Mar editions (19 Mar; TR from the 23 Mar 1D col, not the live 22 Mar print), 1M = 1 Mar edition (26 Feb), 3M =
  28 Dec 2020 edition (25 Dec print), 12M = 27 Mar 2020 edition (26 Mar 2020). JP/US are closes (live false). Each row note lists the source of every value; TR 2Y
  1M/3M had two different prints (current col taken, logged). No null.
- R 16 Mar (C 15 Mar, Hungarian national holiday): HU row identical to the 15 Mar edition in all cols (12 Mar close carried; 1D/5D refer to 11/5 Mar). Kept, flagged.
- TR 2Y array identical to the previous edition in all six cols on R 26 Feb, 2, 4, 12, 19, 23, 31 Mar: flagged as not updated (kept).
- JP 2Y stale on R 17 Mar (live row, note only).
- PL row note (every R): BBG PL 2Y generic prints 1-6bp above the BondSpot fixings of PS0123 and OK0423; 5Y ~ DS0726, 10Y ~ DS1030 (-1..+3bp); BBG close vs PAP
  last quote vs BondSpot fixing printed per R (BondSpot from the coordinator's SP/m03/raw/bondspot_C.json).

## pap_close (scripts/fxparse.py, fx_raw.json, fxparse.log)
"DZIEŃ NA FX/FI" pieces on strefainwestorow (/wiadomosci/2021MMDD/dzien-na-fxfi-...), 2 per day as a rule (morning ~09:40-10:20 with ~09:30-10:10 quotes; afternoon
15:20-17:16 with 14:59-16:41 quotes); 4 Mar has a 12:10 text-only piece, 5 Mar two afternoon pieces (16:46 two-col table, 17:14 full; same quotes). pap_close = the last
piece on C; its quotes are asserted identical (bond yields within rounding) to the previous-session column of the next piece. Benchmarks in every table 22 Feb - 2 Apr:
**2Y PS0123, 5Y DS0726, 10Y DS1030** (OK0423 replaces PS0123 from the 6 Apr morning piece, outside the window). Bond yields are printed with 3 dp in afternoon pieces.
Quirk: 23 Mar 16:18 piece labels its first column "poniedziałek 16.11" (typo for Tuesday; noted). Only quote tables were used; commentary not read for values.

| C | piece | quotes | EURPLN | USDPLN | PS0123 | DS0726 | DS1030 |
|---|---|---|---|---|---|---|---|
| 2021-02-25 | 15:32 | 15:10 | 4.5113 | 3.6925 | 0.11 | 0.81 | 1.52 |
| 2021-02-26 | 15:31 | 15:13 | 4.5181 | 3.7271 | 0.08 | 0.83 | 1.56 |
| 2021-03-01 | 16:31 | 16:02 | 4.5288 | 3.7603 | 0.035 | 0.8 | 1.52 |
| 2021-03-02 | 16:24 | 16:05 | 4.5333 | 3.7654 | 0.061 | 0.8 | 1.52 |
| 2021-03-03 | 17:16 | 16:41 | 4.5485 | 3.7711 | 0.076 | 0.87 | 1.59 |
| 2021-03-04 | 15:42 | 15:12 | 4.5585 | 3.7865 | 0.073 | 0.86 | 1.59 |
| 2021-03-05 | 17:14 | 16:16 | 4.5974 | 3.8581 | 0.107 | 0.88 | 1.59 |
| 2021-03-08 | 16:18 | 15:54 | 4.5969 | 3.8703 | 0.105 | 0.87 | 1.61 |
| 2021-03-09 | 16:01 | 15:28 | 4.5755 | 3.8467 | 0.083 | 0.85 | 1.54 |
| 2021-03-10 | 16:31 | 16:08 | 4.5714 | 3.8385 | 0.05 | 0.84 | 1.53 |
| 2021-03-11 | 15:20 | 14:59 | 4.5788 | 3.8306 | 0.043 | 0.82 | 1.47 |
| 2021-03-12 | 16:36 | 16:11 | 4.5798 | 3.8405 | 0.063 | 0.9 | 1.55 |
| 2021-03-15 | 16:10 | 15:55 | 4.5876 | 3.8463 | 0.028 | 0.86 | 1.51 |
| 2021-03-16 | 17:10 | 16:42 | 4.594 | 3.8651 | 0.041 | 0.85 | 1.5 |
| 2021-03-17 | 16:36 | 16:15 | 4.6101 | 3.8719 | 0.033 | 0.83 | 1.48 |
| 2021-03-18 | 16:50 | 16:04 | 4.6237 | 3.8795 | 0.028 | 0.88 | 1.54 |
| 2021-03-19 | 16:36 | 16:16 | 4.6157 | 3.8823 | 0.03 | 0.84 | 1.51 |
| 2021-03-22 | 16:42 | 16:22 | 4.5977 | 3.8545 | 0.011 | 0.81 | 1.48 |
| 2021-03-23 | 16:18 | 16:11 | 4.6177 | 3.8886 | 0.03 | 0.83 | 1.49 |
| 2021-03-24 | 16:14 | 15:47 | 4.6344 | 3.9196 | 0.033 | 0.84 | 1.51 |
| 2021-03-25 | 16:26 | 15:58 | 4.6427 | 3.9351 | 0.016 | 0.8 | 1.46 |
| 2021-03-26 | 16:52 | 16:36 | 4.6359 | 3.9306 | 0.032 | 0.81 | 1.48 |
| 2021-03-29 | 16:24 | 15:55 | 4.6683 | 3.9636 | 0.036 | 0.84 | 1.5 |
| 2021-03-30 | 16:28 | 16:05 | 4.6588 | 3.9756 | 0.056 | 0.92 | 1.59 |

## Sources / access (fetched 8 Dec 2026)
- strefainwestorow listing https://strefainwestorow.pl/wiadomosci?page=N: probes p3000 = 16 Sep 2021, p3300 = 7 Apr 2021; pages 3300-3440 fetched (dl/list, all_links.txt;
  late Jan - 7 Apr 2021); a few connection resets retried. Slugs: dl/fx_tab_links.txt, dl/fx/fx_slugs.txt.
- PAP tables: dl/tab/YYYYMMDD.html for every calendar day 15 Feb - 9 Apr 2021 (weekends and 29 Mar 404) plus 25 Jan - 12 Feb, 21-31 Dec 2020, 25-30 Mar 2020 (column
  checks and the built 29 Mar table); dl/tab/fetch.log. FX/FI pieces: dl/fx (59 files, fetch.log). Parses: paptab_raw.json, fx_raw.json.
- stooq.com CSV (10YPLY.B etc.) sits behind a JavaScript proof-of-work page; investing.com API 403. Neither was needed (no bot-check workaround attempted).
Scripts: paptab.py, xcheck.py, longcols.py, tr_model.py, fxparse.py, build.py, schema_check.py, sim_builder.py.
Run (W = this folder, RAW = SP/m03/raw): `python3 -I scripts/paptab.py dl/tab paptab_raw.json; python3 -I scripts/xcheck.py paptab_raw.json xcheck_obs.json;
python3 -I scripts/fxparse.py dl/fx fx_raw.json; python3 -I scripts/build.py $W $RAW; python3 -I scripts/schema_check.py curves.json <templates>; python3 -I scripts/sim_builder.py curves.json`.

## Gaps / notes for downstream
- No null value anywhere. Not C-dated / not a C close (flagged): HU on R 16 Mar (holiday carry), TR 2Y stale prints, TR current col on several R (see TR above).
- R 29 Mar: `published` is the string "built from C-dated closes"; build_specs_nov.py would print "PAP/Bloomberg table published built from C-dated closes" - the month
  builder should word it ("built from the 26 Mar closes in the 26 Mar-2 Apr PAP editions").
- US for the spec comes from the Treasury curve (not this file); JP/US/TR(22 Mar) live rows are dropped by the builder.
