# Working notes: December 2026 fixings
December C = 30 Nov; 1, 2, 3, 4, 7, 8, 9, 10, 11, 14, 15, 16, 17, 18, 21, 22 Dec 2026 (17).
All pages were fetched 2026-12-27 between 14:24 and 14:38 UTC. Later-published pages were used only to read the rows dated C. Times are Warsaw local time (CET).

Output (same folder): fixings_dec.json. It uses the schema of 2026-11/research/fixings.json, checked by scripts/verify_schema.py (output in verify_schema.out).
- Every record kind has exactly the November key set, in the November key order. The kinds are: top, by_date[C], wibor, wibor/wibid, euribor, pribor, bubor, nbp_fx, fpc, fpc[traded], fpc[notraded], polstr[d], polstr/polstr_comp and polstr/wiron_comp.
- Leaf paths are the same: 59 coarse paths and 101 per-bond paths (this script's path scheme), identical to November (only-new [], only-template []).
- Type sets are identical except four paths, which add null:
  - wibor.1y on C=22 Dec. WIBOR 1Y was discontinued from 22 Dec 2026.
  - pribor.3m/6m/1y on C=17, 18, 21 and 22 Dec. These were not yet published at fetch time (see PRIBOR).
  - wibor.on/sw and wibor.wibid.on/sw are null on all 17 C, as in November.
  - In total there are 81 null leaves (68 ON/SW + 1 + 12). There are no unexpected null paths.
- Counts: 17 by_date and 18 POLSTR index dates (27 Nov-22 Dec).
- Also checked: published_by_convention = the next GPWB fixing day; the not-traded note equals the template string; vol is int; the fpc bond order equals the template; src_row_date = C; bubor.date = C.
- 20 notes. RESULT PASS on structure. The added nulls are the only deviations, and they are expected and documented.
- DOWNSTREAM WARNING: src/pit_snapshot.py uses w["1y"] (line 167; hedge_rates_1y text at line 224 with `:.2f`; ibor_1y at line 226) and S["pribor"]["1y"] * 365/360 (line 226), with no null guard.
  - It will fail for R=23 Dec (WIBOR 1Y) and for R=18, 21, 22 and 23 Dec (PRIBOR) unless that code is handled or the PRIBOR rows are filled first.

Builder: scripts/build_dec.py (argv: folder, November fixings.json) writes core_dec.json and checks.txt with all cross-checks. scripts/finalize.py then adds the notes from scripts/notes_dec.py and writes fixings_dec.json, and scripts/verify_schema.py validates it (argv: new, template, out).
Parsers (rebuilt this run):
- parse_gpwb.py (dl/gpwb -> gpwb_parsed.json). Strips `<!-- -->` comments, then parses tr/td.
- parse_gpwb_ws.py (wartosci_i_statystyki -> gpwb_ws.json).
- parse_other.py (EURIBOR, PRIBOR, BUBOR, NBP -> other_parsed.json).
- cat_official.py (xlsx, header-driven column map; core.xml; Last-Modified -> cat_parsed.json).
- parse_br.py (-> br_parsed.json).
- erste_list.py (archive -> erste_list.json; groups 12-2026,11-2026).
- parse_erste.py (pdftotext -layout -> erste_parsed.json; both decimal styles; POLSTR layout).
- erste_chain.py (-> erste_chain.txt). summ.py gives the summary stats for the notes.
xlrd 2.0.1 is in pylib/ (pip --target); openpyxl comes from the system. All scripts run under python3 -I.
Raw downloads are in dl/:
- gpwb/ (incl. home.html, aktualnosci.html, news_3059.html), gpwb_kom/, other/, cfbf/ (failed AJAX), pribor_alt/ (bot-check pages), cat/, br/, erste/.
- erste_probe/ (headers only; the non-Codziennik PDFs were deleted). pdftotext output is in txt/.
Run order: parse_gpwb, parse_gpwb_ws, parse_other, cat_official, parse_br, erste_list, parse_erste, erste_chain, build_dec, finalize, verify_schema.

## Sources and how they were read
- WIBOR/WIBID: https://gpwbenchmark.pl/dane-opoznione (HTTP 200 on the first try, 14:24 UTC). The rolling table covers 2026-01-02..2026-12-23, with one row per Polish business day and no 24 Dec row. Only the rows dated C were read.
  - ON/SW (WIBOR and WIBID) are '-' on every row from 1 Oct.
  - 1Y is '-' on 22 and 23 Dec. The page footnote says WIBOR 1Y was set by the algorithmic method from 22 Dec 2025 to 21 Dec 2026, and that its determination ceased with effect from 22 Dec 2026. The last 1Y fixing is 21 Dec, 3.99.
  - The page says the table is updated at 23:00, with a one-business-day delay.
- POLSTR/WIRON:
  - https://gpwbenchmark.pl/dane_opoznione covers index dates up to 18 Dec. The 21 Dec row has the compounded rates and CI but no POLSTR/WIRON. The page says delayed data appear 3 days after determination, once a date leaves the "Wartości i statystyki" tab.
  - https://gpwbenchmark.pl/wartosci_i_statystyki (14:25 UTC) shows POLSTR/WIRON (value, Ql, Qh, contributors, trades, volume, fallback) for 18, 21 and 22 Dec, and the compounded rates and POLSTR CI for 21, 22 and 23 Dec.
  - The 21 and 22 Dec index dates come from the values page. The overlaps are identical (18 Dec values; 21 Dec compounded/CI).
- Cross-check: Erste Codziennik (issued C+1), https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (-L, browser UA).
  - My own archive fetch (dl/erste/erste_archiwum.html, 5.26 MB) worked on the first try. It has 16 items in 12-2026 and 20 in 11-2026.
  - The stamp (`timeYYYYMMDDhhmmss` in the href) is in Warsaw time. HTTP Last-Modified (GMT) + 1h equals the stamp for all 17 files downloaded (169926..169994).
- EURIBOR: Bundesbank BBIG1 csv, one call per tenor with startPeriod=2026-11-20 ("Stand vom 23.12.2026 10:04:49"). Every weekday has a value.
- PRIBOR: CNB year.txt?year=2026 (split on `|`; idx 12/14/18 = 3M/6M/1Y). The last row is 16 Dec.
  - The CNB page says that from 1 Aug 2026 the rates are shown with a five-working-day delay.
  - daily.txt?date=17.12.2026 / 22.12.2026 both return the 16 Dec table.
  - CFBF (24h-delayed rates): https://cfbf.cz/pribor/pribor-rates/ loads its table through POST /wp-admin/admin-ajax.php (action=fetch_rates, table=pribor, market=PRIBOR|pribor, date=dd-mm-yyyy). Four attempts (14:29-14:38 UTC; three date formats, browser headers) all returned HTTP 500 {"status":"error","message":"Unable to retrieve rate data from DFS."}, including for 16 Dec. This is a server-side failure.
  - kurzy.cz returns a JavaScript bot-check page; patria.cz returned 404; stooq.pl reset the connection.
  - Two web searches found no dated source for 17-22 Dec.
- BUBOR: MNB bubor2.xls, sheet 2026 (cols 6/9/15; Last-Modified 23 Dec 10:00 GMT; latest row 23 Dec). The 2026 weekend rows are 10 Jan and 8 Aug only.
- NBP: api.nbp.pl tables A, one call 2026-11-25..2026-12-23 (the src string names it). Tables 229/A (25 Nov)..249/A (23 Dec).
- Catalyst PRIMARY: gpwcatalyst.pl/pub/CATALYST/statystyki/statystyki_dzienne/catalyst_YYYYMMDD.xlsx.
  - The month lists come from POST ajaxindex.php action=BSDailyStatistics: 11 has 20 sessions (2-30 Nov) and 12 has 17 (1-23 Dec).
  - Files 20 Nov-23 Dec were downloaded. 20-27 Nov were used for lookback and for the November re-check.
  - Columns are mapped from the header row (index of 'Liczba' in row 5). The header date is in sheet 'statystyka'; metadata comes from docProps/core.xml and HTTP Last-Modified (saved headers).
- Catalyst cross-check: biznesradar notowania-historyczne/<BOND> (page 1 = 50 rows, enough for December) for the six FPC and FPC0931.
- GPWB:
  - Operational communiques (POST ajaxindex.php action=GPWKomunikat): 22 Dec 12:28, bond indices only.
  - News (/aktualnosci): 15 Dec, the 14 Dec WIBOR website publication was delayed to 08:30 on 15 Dec; 3 Dec, the updated WIBOR wind-down position (not read).
  - Error-impact reports: no Q4 report yet (not re-read).
- Re-check of the November output with today's downloads (C >= 20 Nov): 0 mismatches over 204 fields/bond-days.
  - Covered: WIBOR/WIBID, EURIBOR, PRIBOR, BUBOR, NBP (25-27 Nov), Catalyst six FPC (20-27 Nov), and the POLSTR/WIRON index dates 20-27 Nov.
  - The shared 27 Nov POLSTR record is identical.

## Access
- Default curl worked for gpwbenchmark (GET + POST), bundesbank, cnb, mnb, nbp, gpwcatalyst (GET + POST) and biznesradar (0.6 s spacing).
- erste.pl was fetched with a browser User-Agent and -L. The archive and all 17 PDFs returned 200 on the first try (no CloudFront 504 this time).
- Failed: CFBF AJAX (HTTP 500, server-side), kurzy.cz (bot check), patria.cz (404), stooq.pl (connection reset). Nothing else failed.
- Tip: map Erste issues to C by issue date = the next GPWB fixing day after C. A missing issue (11 Dec) must show as missing, not shift the mapping.

---------------------------------------------------------------------------------------------------
# DECEMBER 2026

## WIBOR cross-check (Erste)
C -> id:
- 30.11->169931
- 01.12->169932, 02->169934, 03->169936, 04->169939
- 07->169945, 08->169946, 09->169948, 10->NONE (no 11 Dec issue), 11->169962
- 14->169976, 15->169979, 16->169981, 17->169983, 18->169985
- 21->169990, 22->169994

The chain base is 169926 (30 Nov issue, C=27 Nov).

Matches:
- 1M/3M/6M match GPWB on all 16 issues, with value - change = the previous GPWB fixing (169962's change is measured from 10 Dec).
- Both headers = C on all 16.
- The fixing column = NBP(C) on 15 of 16. 169983 prints "#N/A Stale".
- The POLSTR row = the latest GPWB index published by convention before the issue date, on all 16.

Formats:
- dd/mm/yyyy with points on 169931, 169932, 169939, 169945, 169946, 169948, 169976, 169979, 169983 and 169990. dd.mm.yyyy with commas on the rest.
- dzienny26MMDD.pdf on 169962, 169979, 169981 and 169983.

Publication stamps:
- 08:27-08:52 CET, except:
  - FLAG: 169983 (R=18 Dec, 09:34:13; PDF created 09:18:38).
  - Minor (09:01-09:11): 169939 (09:01:27), 169945 (09:04:05), 169962 (09:04:16), 169979 (09:10:34), 169981 (09:05:27).
- 169926 (30 Nov, chain base) was 08:56:43.

## Holidays (what the data show)
- PL: no holiday on a C.
  - 24 Dec (Christmas Eve, a public holiday), 25 Dec and Sat 26 Dec: no GPWB row; NBP 249/A = 23 Dec; the Catalyst list ends on 23 Dec.
  - 23 Dec is not a C here.
- CZ: no holiday on a C (24-26 Dec come later). The PRIBOR nulls are a publication delay, not a holiday.
- HU: no holiday on a C and no December weekend working day; bubor.date = C on all 17 C.
- US/UK/TARGET: no holiday on a C.

## Erste Codziennik flags (C+1 cross-check)
- NO ISSUE FOR R=11 Dec (C=10 Dec).
  - Archive group 12-2026 has no item dated 11 Dec.
  - Probed ids 169949-169961 are Erste TFI financial statements (10 Dec), brokerage regulations/tariff (11 and 16 Dec), insurance (19 Dec) and FLOOR/IRS/CIRS/CAP confirmation templates (11 Dec). None is a Codziennik.
  - 169962 (R=14 Dec) is headed 11.12.2026 and its changes are one-session changes from 10 Dec. Its text: Thursday 10 Dec yields -3-4bp, Friday negligible. The 169948->169962 chain breaks by the 10 Dec move: 32 mismatches.
  - Implied 10 Dec levels (169962 value - change):
    - PL IRS 4.07/4.17/4.21/4.25/4.31/4.50/4.66
    - US 4.93/4.90/4.83/4.78/4.75/4.77/4.80
    - EZ 3.27/3.26/3.22/3.20/3.19/3.19/3.23
    - FRA 1x4..6x12 3.88/3.94/4.05/4.13/4.05/4.17
    - OK0129 4.54, PS1031 5.44, DS0436 6.04; spread 288 (CDS printed 60, change 0)
  - Precedent (11/25 Sep reprints): derived from the next issue's change column, with cds/spread null.
- 169939 (R=7 Dec, C=4 Dec): the bond table change is 0 on 3/3 (4.66/5.56/6.14, which equals 3 Dec within 1bp).
  - The text says Polish yields rose ~2-3bp along the curve on Friday (weak US payrolls; EURPLN to 4.45).
  - Bond table probably stale (table/text conflict).
  - PL IRS shows 0/-1 (not discussed in the text); US -5..-9 and EZ -3..-5 fit the text; spread 291 (+7).
- 169945 (R=8 Dec, C=7 Dec): PL IRS 0 change on 6/7 (-1 on 10L). The text says no significant IRS change, so this is consistent, not stale.
  - FRA shows -1..0 against the text's "+1-2bp" (minor conflict, like 169719 in Sep).
- 169983 (R=18 Dec): the FX fixing column is "#N/A Stale" (EURPLN/USDPLN). The rate tables are new, and the change chain holds.
- 169985 (R=21 Dec, C=18 Dec): US change 0 on 4/7 (+1 on 1L-3L). The levels moved, so this is not stale.
- Benchmark labels are OK0129/PS1031/DS0436 on all 17 issues (no switch).
- PL CDS: the change column is always 0 (levels 60-62). The HU spread is never 0.
- Chain check: 720 checks (erste_chain.txt). All are within 1bp except the 169948->169962 gap and CDS level steps with a 0 change column.

## WIBOR
- Ranges:
  - 1M 3.80 (3, 9, 15, 16 Dec)-3.84 (4, 11, 22 Dec)
  - 3M 3.85 (9, 11, 16-22 Dec)-3.89 (30 Nov, 2 Dec)
  - 6M 3.92 (14-17 Dec)-3.97 (30 Nov-4 Dec)
  - 1Y 3.96 (14-15 Dec)-4.04 (3 Dec)
- 6M: 3.97 (to 4 Dec) -> 3.95 (7-8 Dec) -> 3.93 (9-11 Dec) -> 3.92 (14-17 Dec) -> 3.93 (18-22 Dec).
- 1Y: 4.03-4.04 to 4 Dec -> 4.00-4.01 (7-8 Dec) -> 3.96-3.99 (9-21 Dec) -> null on 22 Dec (discontinued).
- ON/SW are null on every C. WIBID = WIBOR - 0.20.
- No WZ reset in December (next resets 25 Mar 2027 for WZ0330/WZ0930).

## POLSTR publication (d+1 convention on the GPWB calendar, timestamps not verified)
- 27.11->30.11, 30.11->01.12, 01->02, 02->03, 03->04, 04->07, 07->08, 08->09, 09->10, 10->11, 11->14, 14->15, 15->16, 16->17, 17->18, 18->21, 21->22, 22->23 Dec.
- CI accrual: 27->30 Nov, 4->7, 11->14 and 18->21 Dec accrue 3 days. All 17 steps match to 1e-8, as does 22 Dec -> the 23 Dec CI.
- Month-end:
  - The 30 Nov index is 3.388/2.307 (27 Nov 3.572/3.164; 1 Dec 3.504/3.264). It was published 1 Dec and is first used by R=2 Dec.
  - The build_specs rule (threshold 0.2 in build_specs_nov.py, not 0.25 as the November notes say) does NOT trigger (step -0.184), so R=2 Dec would use 3.388.
  - The WIRON month-end dip (-0.857) is not part of the rule.
- Other lows: POLSTR 10 Dec 3.336 (published 11 Dec; -0.123), 22 Dec 3.393, 2 Dec 3.408. WIRON 10 Dec 2.983, 11 Dec 3.001, 22 Dec 3.037.
- Highs: POLSTR 14 Dec 3.636, 15 Dec 3.607; WIRON 15 Dec 3.359, 4 Dec 3.356.
- POLSTR 1M compounded steps 3.48022 -> 3.63106 on 1 Dec (the 30 Oct dip leaves the window). WIRON 6M compounded 3.13608 -> 3.16773.
- The fallback flag is 'nie' on 18-22 Dec. POLSTR volume is thin on 21-22 Dec (22-23 trades, 5.0-5.1 bn).

## Other fixings
- EURIBOR:
  - 12M: 3.331 (30 Nov) -> 3.359 (3-4 Dec) -> 3.281 (10 Dec, low) -> 3.368 (21 Dec, high) -> 3.352.
  - 6M 3.050-3.171; 3M 2.735 (7 Dec)-2.951 (16 Dec); 1M 2.450 -> 2.710 (rising steadily).
- PRIBOR:
  - 13 C have values: 3M 4.10-4.11; 6M 4.17-4.20 (16 Dec); 1Y 4.35-4.37.
  - NULL for C=17, 18, 21 and 22 Dec (not published yet).
  - To fill: re-fetch year.txt after 31 Dec (expected 17 Dec on 28 Dec, 18 Dec on 29 Dec, 21 Dec on 30 Dec, 22 Dec on 31 Dec), then re-run parse_other, build_dec, finalize, verify_schema. The build fills them automatically and drops the remark.
- BUBOR:
  - 3M 5.50 -> 5.49 (9 Dec) -> 5.48 (14-16 Dec) -> 5.49; 6M 5.48-5.50; 12M 5.48-5.49.
  - No fallback.
- NBP:
  - Tables 232/A (30 Nov)..248/A (22 Dec), with 17 distinct tables.
  - EUR 4.4290 (21 Dec)-4.4788 (11 Dec); USD 4.0779 (1 Dec)-4.1670 (16 Dec); CHF 4.7695 (21 Dec)-4.8871 (30 Nov).
  - The Erste fixing column matches on 15 of 16 issues (169983 is stale; there is no issue for 10 Dec).

## Catalyst findings
- Timing:
  - Header date = C in all files.
  - Last-Modified is on C for 16 of 17 C files (17:49-19:49 UTC).
  - EXCEPTION 16 Dec: Last-Modified Thu 17 Dec 08:30:34 GMT (09:30 CET, after R=17 Dec). Its internal modified time is 16 Dec 20:19:40 UTC (late but on C), and its content matches biznesradar. Flag, as for 18 Nov and 21 Sep.
- biznesradar: OHLC and volume are identical on 78/78 traded bond-days, and there is no row on any of the 24 no-trade bond-days. Obrot ratio 1.009-1.054 (clean value).
- No-trade days (24 bond-days):
  - FPC0231 (traded 11, 14, 16, 21 Dec): 13 bond-days.
    - 30 Nov-10 Dec (last 25 Nov, 100.10, 500; 9 C)
    - 15 Dec (last 14 Dec, 100.54, 3)
    - 17-18 Dec (last 16 Dec, 102.48, 20)
    - 22 Dec (last 21 Dec, 102.50, 250)
  - FPC0332: 5 bond-days.
    - 4 Dec (last 3 Dec, 95.15, 91)
    - 14-16 Dec (last 11 Dec, 95.44, 460)
    - 18 Dec (last 17 Dec, 95.00, 113)
  - FPC0733: 4 bond-days.
    - 4 Dec (last 3 Dec, 80.15, 65)
    - 8 Dec (last 7 Dec, 81.75, 15)
    - 11 Dec (last 10 Dec, 81.60, 50)
    - 18 Dec (last 17 Dec, 81.40, 101)
  - FPC0229: 2 bond-days.
    - 3 Dec (last 2 Dec, 102.00, 4,358)
    - 18 Dec (last 17 Dec, 102.44, 20)
  - FPC0630 and FPC0235 traded on every C.
- Thin/suspicious trades. Medians: 0229 151, 0630 1,709, 0231 38, 0733 25, 0235 6,023, 0332 104.
  - FPC0229: 21 Dec 603 bonds with a HIGH of 104.50 (close/low 101.65; off-market print). Heavy days: 2 Dec 4,358 at 102.00 and 15 Dec 3,660.
  - FPC0630: 30 Nov -1.90 to 88.10 (low 88.00, 419 bonds), then +1.90 to 90.00 on 1 Dec.
  - FPC0231: small prints 101.29 (11 Dec, +1.19), 100.54, 102.48 (16 Dec, +1.94), 102.50 (21 Dec, 250).
  - FPC0733: 7 Dec +1.60 on 15 bonds; 9 Dec open/low 79.15, close 81.49 (216 bonds); 3 Dec -1.02.
  - FPC0235: heavy 10 Dec 20,043 and 1 Dec 12,809.
  - FPC0332: 21 Dec 1,300 bonds (~12x; 95.00-95.41).
- Coupons: none for the six fpc bonds; accrued is monotonic.
- New lines/maturities:
  - No new or removed Treasury or BGK FPC/FPU line from 27 Nov to 23 Dec. No Treasury maturity.
  - NEW PFR line PRF1129: PLGFPRE00495, nominal 100, coupon column 7.55%, matures 26 Nov 2029.
    - In the file from 7 Dec (34 trades, 1,304 bonds, 99.40-99.50, ref 100.00).
    - It trades daily at 99.40-99.97.
  - FPC0931 traded on 30 Nov, 1, 3, 7, 8, 9, 10, 14 and 15 Dec.
  - NZ0332 traded on 30 Nov, 4, 7 and 18 Dec.
- Other sources:
  - GPWB communique 22 Dec 12:28: bond index values at 10:15 were wrong (TBSP.Index 2279.67).
  - GPWB news 15 Dec: the 14 Dec WIBOR website publication was delayed to 08:30 on 15 Dec.
  - Nothing on POLSTR/WIRON.

## Gaps
- Nulls:
  - Expected: wibor.on/sw and wibor.wibid.on/sw on all 17 C.
  - NEW: wibor.1y on C=22 Dec (discontinued).
  - NEW: pribor.3m/6m/1y on C=17, 18, 21 and 22 Dec (CNB 5-working-day delay; CFBF endpoint failing). Nothing was carried forward.
- No holiday fallback.
- Single source:
  - As in November: WIBOR 1Y, WIBID, NBP CHF, EURIBOR, PRIBOR, BUBOR, POLSTR/WIRON.
  - WIBOR 1M/3M/6M and NBP EUR/USD on C=10 Dec (no Erste issue).
  - NBP EUR/USD on C=17 Dec (Erste "#N/A Stale").
- Flags:
  - No Erste issue for R=11 Dec (C=10 Dec; implied levels above).
  - R=7 Dec Erste bond table probably stale.
  - R=8 Dec PL IRS 0 change (consistent with text).
  - R=18 Dec issue posted 09:34 with the fixing column stale.
  - Catalyst 16 Dec file posted 17 Dec 09:30.
  - The 30 Nov month-end POLSTR does not trigger the rule.
  - WIBOR 1Y and PRIBOR nulls break src/pit_snapshot.py lines 167/224/226 as written.
  - FPC0231 is stale on 13 of 17 C.
- Schema check (scripts/verify_schema.py vs 2026-11/research/fixings.json, output verify_schema.out): RESULT PASS on structure.
  - Key sets and key order are identical for all 14 record kinds.
  - Leaf paths are identical (59 coarse / 101 per-bond).
  - Type sets are identical except the null additions on wibor.1y and pribor.3m/6m/1y, which are listed and expected.
  - Counts 17/18/20; conventions OK.
