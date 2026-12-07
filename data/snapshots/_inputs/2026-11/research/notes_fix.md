# Working notes: October and November 2026 fixings
October C = 30 Sep; 1, 2, 5, 6, 7, 8, 9, 12, 13, 14, 15, 16, 19, 20, 21, 22, 23, 26, 27, 28, 29 Oct 2026 (22).
November C = 30 Oct; 2, 3, 4, 5, 6, 9, 10, 12, 13, 16, 17, 18, 19, 20, 23, 24, 25, 26, 27 Nov 2026 (20).
All pages were fetched 2026-12-07 between 15:13 and 15:27 UTC. Later-published pages were used only to read the rows dated C. Times are Warsaw local time (CEST until 25 Oct 03:00, CET after).

Outputs (same folder): fixings_oct.json and fixings_nov.json. Both use the schema of 2026-09/research/fixings.json, checked by scripts/verify_schema.py (output in verify_schema.out).
- Every record kind has exactly the September key set, in the September key order. The kinds are: top, by_date[C], wibor, wibor/wibid, euribor, pribor, bubor, nbp_fx, fpc, fpc[traded], fpc[notraded], polstr[d], polstr/polstr_comp and polstr/wiron_comp.
- Leaf paths are the same: 58 coarse paths and 116 per-bond paths in both files, identical to September (only-new [], only-template []).
- Type sets are identical except wibor.on, wibor.sw, wibor.wibid.on and wibor.wibid.sw. These are null from 1 Oct because the tenors were discontinued (October: {float, null}; November: {null}). There are no other nulls: 84 null leaves in October (21 C x 4) and 80 in November (20 C x 4).
- Counts: October has 22 by_date and 23 POLSTR index dates (29 Sep-29 Oct); November has 20 by_date and 21 index dates (29 Oct-27 Nov).
- Also checked: published_by_convention = the next GPWB fixing day; the not-traded note equals the template string; vol is int.
- 20 notes per file. RESULT PASS for both, with the ON/SW nulls as the only, expected, deviation.
- DOWNSTREAM WARNING: src/pit_snapshot.py lines 107-108 (`wibor_on=w["on"]`, `f"WIBOR O/N {w['on']:.2f}"`) will raise on a null ON for every report from R=2 Oct. That code needs handling before these files are used.

Builder: scripts/build_octnov.py (argv: folder, September fixings.json) writes core_oct.json, core_nov.json and checks.txt (= build.out) with all cross-checks. scripts/finalize.py then adds the notes from scripts/notes_octnov.py and writes fixings_<mon>.json, and scripts/verify_schema.py validates them.
Parsers:
- parse_gpwb.py -> gpwb_parsed.json. Strips `<!-- -->` comments and tags, with re.S.
- parse_other.py -> other_parsed.json (EURIBOR, PRIBOR, BUBOR, NBP).
- cat_official.py -> cat_parsed.json (.xls and .xlsx; header-driven column map).
- parse_br.py -> br_parsed.json.
- erste_list.py (archive -> erste_list.json) and parse_erste.py (pdftotext -layout -> erste_parsed.json; PL/EN labels, both decimal styles, old O/N+SW and new POLSTR layouts).
- erste_chain.py -> erste_chain.txt; erste_extra.py -> erste_extra.txt.
- Helpers: peek_isin.py, summ.py, cat_meta.py.
xlrd 2.0.1 is in pylib/ (pip --target). All scripts run under python3 -I. Raw downloads are in dl/: erste/, cat/, br/, rev/ (error-impact PDFs), misc/ (a failed Citi PDF, unused). pdftotext output is in txt/.
Run order: parse_gpwb, parse_other, cat_official, parse_br, erste_list, parse_erste, erste_chain, erste_extra, build_octnov, finalize, verify_schema.

## Sources and how they were read (both months)
- WIBOR/WIBID: https://gpwbenchmark.pl/dane-opoznione (HTTP 200 on the first try). The rolling table covers 2026-01-02..2026-12-03, with one row per Polish business day and no 11 Nov row. Only the rows dated C were read.
  - ON and SW (WIBOR and WIBID) are '-' on every row from 1 Oct. The last values are on 30 Sep: WIBOR ON 3.53, SW 3.80; WIBID ON 3.24, SW 3.60.
- POLSTR/WIRON: https://gpwbenchmark.pl/dane_opoznione. Row layout: POLSTR, comp 1M/3M/6M, CI, spacer, WIRON, comp 1M/3M/6M.
  - The latest complete index date is 2026-11-27. The 30 Nov row has the compounded values but no POLSTR/WIRON yet.
- Cross-check: Erste Codziennik (issued C+1), https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (-L, browser UA).
  - The shared SP/dl/erste_archiwum.html is a CloudFront 504, so I fetched my own copy (dl/erste_archiwum.html). It has 22 items in 10-2026, 20 in 11-2026 and 5 in 12-2026. The stamp (`timeYYYYMMDDhhmmss` in the href) is in Warsaw time. HTTP Last-Modified (GMT) + the DST offset equals the stamp for all 44 files downloaded (169761..169931).
- EURIBOR: Bundesbank BBIG1 csv ("Stand vom 07.12.2026 13:38:48"). Every weekday has a value, 11 Nov included.
- PRIBOR: CNB year.txt?year=2026 (split on `|`; idx 12/14/18 = 3M/6M/1Y). Last row 30 Nov. No row on 28 Oct or 17 Nov (CZ holidays); there is a row on 11 Nov.
- BUBOR: MNB bubor2.xls, sheet 2026 (cols 6/9/15; Last-Modified 7 Dec 10:12 GMT; latest row 7 Dec). No row on 23 Oct (HU holiday). There is a row on 2 Nov and 11 Nov, and no Oct/Nov weekend row.
- NBP: api.nbp.pl tables A, two calls: 2026-09-25..2026-10-31 and 2026-10-26..2026-12-01 (each src string names its range). No table on 11 Nov.
- Catalyst PRIMARY: gpwcatalyst.pl/pub/CATALYST/statystyki/statystyki_dzienne/catalyst_YYYYMMDD.xls(x). The month lists come from POST ajaxindex.php action=BSDailyStatistics: 10 has 22 sessions 1-30 Oct; 11 has 20 sessions 2-30 Nov (no 11 Nov).
  - Files are .xls up to 2 Oct and .xlsx from 5 Oct. The xlsx 'instrumenty' sheet adds 3 average-price columns ('Aggregated average', 'Average price' x2) before #trades. Columns are therefore mapped from the header row (index of 'Liczba' in row 5); close/ref/chg/open/low/high/last are at 11-17 in both formats.
  - The header date is in sheet 'statystyka'. xlsx metadata comes from docProps/core.xml.
- Catalyst cross-check: biznesradar notowania-historyczne/<BOND>[,<page>] (pages 1-3 for the six FPC and FPC0931).
- GPWB operational communiques (POST ajaxindex.php action=GPWKomunikat) and error-impact report pages/PDFs (Q3 2026, Last-Modified 21 Oct 2026; read only to confirm nothing was restated).
- Re-check of the September output with today's downloads (180 fields, 0 mismatches):
  - EURIBOR 21-29 Sep; NBP 25-29 Sep.
  - PRIBOR 22 C (including the 28 Sep fallback); BUBOR 22 C.
  - Catalyst 126 bond-days.
  - GPWB WIBOR/WIBID + POLSTR/WIRON values of the September file: 265 fields, 0 mismatches.
  - The 29 Sep POLSTR record is identical to the September file. The 29 Oct record is identical in the October and November files.

## Access
- Default curl worked for gpwbenchmark (GET + POST), bundesbank, cnb, mnb, nbp, gpwcatalyst and biznesradar (0.5 s spacing).
- erste.pl was fetched with a browser User-Agent and -L. The archive copy fetched by the coordinator into SP/dl was a CloudFront 504; my own fetch worked on the first try.
- Failed and skipped: a Citi SW communique PDF (400/gzip) and a bankier.pl article (403). The discontinuation is evidenced by the GPWB data, Erste and the Q3 report footnote instead.
- Tip: map Erste issues to C by issue date (first item dated after C), not by header. 169821 carries a 12.10 header and 169888 an 11.11 header.

---------------------------------------------------------------------------------------------------
# OCTOBER 2026

## WIBOR cross-check (Erste)
C -> id:
- 30.09->169783
- 01.10->169787, 02->169789, 05->169794, 06->169796, 07->169800, 08->169802, 09->169808
- 12->169811, 13->169821 (STALE), 14->169824, 15->169826, 16->169827
- 19->169830, 20->169833, 21->169834, 22->169836, 23->169839
- 26->169842, 27->169843, 28->169844, 29->169850

The chain base is 169761 (30 Sep issue, C=29 Sep).

Matches:
- 1M/3M/6M (plus ON/SW on 169783) match GPWB on 21 of 22 C.
- Value - change = the previous GPWB fixing.
- The fixing column = NBP(C), and both headers = C.
- EXCEPTION C=13 Oct (169821; see flags). WIBOR is single source for that C.

ON/SW:
- 169787 and 169789 print O/N 0.00 (-353) and SW 0.00 (-380).
- The rows are gone from 169794.

Formats:
- dd/mm/yyyy with points on 169783, 169794, 169796, 169800, 169802, 169827, 169830, 169833, 169834, 169836 and 169839.
- 169787 has English table labels.
- A POLSTR table (ON/1M/3M/6M) is added from 169850. It equals the latest GPWB index with published_by_convention before the issue date (value and change), which supports the d+1 convention.
- File names alternate between dzienny26MMDD.pdf and Codziennik_pl_<ms>.pdf.

Publication stamps:
- 08:08-08:59 on the issue date, except:
  - FLAG (after a pre-open report time): 169802 (9 Oct 10:57:35; PDF created 10:55), 169808 (12 Oct 11:02:34), 169839 (26 Oct 10:42:29 CET).
  - Minor: 169787 (2 Oct 09:13:12), 169843 (28 Oct 09:05:16), 169844 (29 Oct 09:00:38).
- 169761 (30 Sep, September window) was 09:24:52.

## Holidays (what the data show)
- PL: none. Every Polish source has every weekday 30 Sep-30 Oct. 1 Nov falls on a Sunday.
- CZ Wed 28 Oct (Independent Czechoslovak State Day): no PRIBOR row. pribor = the 27 Oct fixing (3.95/4.10/4.31), with the src remark "(no fixing on 2026-10-28, CZ holiday Independent Czechoslovak State Day; values = 2026-10-27 fixing)".
- HU Fri 23 Oct (National Day, 1956 Revolution): no BUBOR row. bubor = the 22 Oct fixing (5.50/5.50/5.50), date '2026-10-22', with the src remark "(no fixing on 2026-10-23, HU holiday National Day (1956 Revolution); values = 2026-10-22 fixing)".
- US Columbus Day Mon 12 Oct (a C): every stored source fixed. The R=13 Oct Erste US IRS is a holiday quote.

## Erste Codziennik flags (C+1 cross-check)
- 169821 (R=14 Oct, C=13 Oct): STALE.
  - All tables (PL/US/EZ IRS, FRA, bonds, CDS/spread, WIBOR, FX/fixing; 48/48 values and changes) are identical to 169811 and headed 12.10.2026. The text is new (it discusses Tue 13 Oct).
  - Implied 13 Oct levels (169824 value - change, +-1bp):
    - PL IRS 4.48/4.76/4.88/4.97/5.03/5.22/5.34
    - US 4.76/4.93/4.97/4.98/5.00/5.07/5.08
    - EZ 3.23/3.40/3.44/3.46/3.47/3.50/3.54
    - FRA 4.01/4.28/4.67/4.84/4.37/4.78
    - PS0728 4.74, PS0731 6.00, DS0436 6.39; spread 293
- 169811 (R=13 Oct, C=12 Oct, Columbus Day): US changes -1/0/0/-1/0/0/0 (holiday quote; the text says US yields were stable). PL and EZ were updated.
- 169839 (R=26 Oct, C=23 Oct, HU holiday): the HU spread is printed as 0. 169842 shows 240 (+8), so 23 Oct implies 232.
- The 2L PS0728 yield is erratic: +16 (169783), -35 (169787), +33 (169811), +14 (169843), -31 (169850). The printed 12 Oct level is 5.04 against an implied 13 Oct level of 4.74.
- PL CDS: the change column is always 0 (levels 55-59). The spread row is identical with 0 change on 169789, 169794 and 169808 (consistent).
- Chain check: 1808 non-CDS checks over Oct-Nov (erste_chain.txt), all within 1bp apart from the flagged issues.

## WIBOR
- Ranges:
  - 1M 3.74 (26 Oct)-3.85 (19 Oct)
  - 3M 3.84 (1 Oct)-3.92 (28 Oct)
  - 6M 3.90 (1 Oct)-3.98 (27-28 Oct)
  - 1Y 3.94 (1 Oct)-4.03 (16, 19, 23, 27 Oct)
- ON 3.53 and SW 3.80 exist only for C=30 Sep.
- WIBID = WIBOR - 0.20 on 1M/3M/6M on every C.
- 6M: 3.90-3.91 (to 2 Oct) -> 3.92-3.94 (5-13 Oct) -> 3.95-3.96 (14-15 Oct) -> 3.97 (16-26 Oct) -> 3.98 (27-28 Oct) -> 3.97 (29 Oct).
- 1Y: 3.94-4.00 to 13 Oct, then 3.99-4.03 (single source).

## POLSTR publication (d+1 convention on the GPWB calendar, timestamps not verified)
- 29.09->30.09, 30.09->01.10, 01->02, 02->05, 05->06, 06->07, 07->08, 08->09, 09->12, 12->13, 13->14, 14->15, 15->16, 16->19, 19->20, 20->21, 21->22, 22->23, 23->26, 26->27, 27->28, 28->29, 29->30 Oct.
- CI accrual: 2->5, 9->12, 16->19 and 23->26 Oct accrue 3 days. All 45 steps from 25 Sep to 30 Nov match to 0.0001.
- Quarter-end:
  - The 30 Sep index is 3.117/2.582 (published 1 Oct, first used by R=2 Oct).
  - The 29 Sep index is already low at 3.348/3.234 (published 30 Sep, used by R=1 Oct).
  - CAVEAT: the build_specs month-end rule (index in the last 3 days of a month and POLSTR < previous - 0.25) does NOT trigger for either date. The steps are only 0.231 and 0.243, although the two-day drop from 28 Sep (3.591) is 0.474.
- Non-month-end lows (no rule applies):
  - POLSTR 7 Oct 3.267, 9 Oct 3.302 (published 12 Oct; -0.390 vs 8 Oct 3.692), 6 Oct 3.436.
  - WIRON 5 Oct 2.884, 1 Oct 2.929.
- Highs: POLSTR 8 Oct 3.692, 21 Oct 3.656; WIRON 29 Oct 3.404, 16 Oct 3.354.
- WIRON 6M compounded: 3.10671 -> 3.10423. No Oct index date is in an error-impact report (no Q4 report yet).

## Other fixings
- EURIBOR:
  - 12M: 3.329 (30 Sep) -> 3.186 (5 Oct, -13.7bp; 6M -7.2bp) -> 3.177 (6 and 12 Oct, low) -> 3.308 (29 Oct).
  - 6M 2.892-3.074; 3M 2.589-2.677; 1M 2.404-2.496.
- PRIBOR:
  - 3M 3.87 -> 3.95 (26-29 Oct); 6M 4.04-4.10; 1Y 4.23 (5 Oct)-4.31 (27-28 Oct).
  - 28 Oct = the 27 Oct fallback.
- BUBOR:
  - 3M 5.50 throughout; 6M 5.50-5.51; 12M 5.50-5.53.
  - 23 Oct = the 22 Oct fallback.
- NBP:
  - Tables 190/A (30 Sep)..211/A (29 Oct), with 22 distinct tables.
  - EUR 4.3641 (21 Oct)-4.4090 (28 Oct); USD 3.8449 (30 Sep)-3.9624 (28 Oct); CHF 4.6182 (30 Sep)-4.7729 (27 Oct).
  - The Erste fixing column matches on 21 of 22 C (not 13 Oct).

## Catalyst findings
- Timing:
  - Header date = C in all files.
  - Last-Modified is on C for all 22 C files (16:43-18:47 UTC; latest 5 Oct 20:47 CEST).
  - The internal modified time is on C (16:21-18:01 UTC).
  - The xlsx dcterms:created changes to 2026-10-20T13:50:10Z from the 20 Oct file.
  - There are no off-session or block FPC trades.
- biznesradar: OHLC and volume are identical on 99/99 traded bond-days, and there is no row on any no-trade day.
- biznesradar 'Obrot' changes unit:
  - Up to 2 Oct: vol x price% (official/BR 10.03-10.41).
  - 5-12 Oct: vol x 1000 (nominal; ratio = dirty price/100, 0.805-1.058).
  - From 13 Oct: vol x price x 10 (ratio 1 + accrued/price, 1.001-1.050).
  - The official unit is unchanged. turnover_pln = official value (thous.) x 1000.
- No-trade days (33 bond-days; official #trades=0; close = reference = last trade close):
  - FPC0231 (traded 30 Sep, 5, 12, 14, 20, 26, 28 Oct): 15 bond-days.
    - 1-2 Oct (last 30 Sep, 100.50, 20)
    - 6-9 Oct (last 5 Oct, 101.60, 30)
    - 13 Oct (last 12 Oct, 101.85, 480)
    - 15-19 Oct (last 14 Oct, 100.00, 152)
    - 21-23 Oct (last 20 Oct, 100.85, 95)
    - 27 Oct (last 26 Oct, 99.70, 199)
    - 29 Oct (last 28 Oct, 99.70, 33)
  - FPC0733: 10 bond-days.
    - 30 Sep-1 Oct (last 29 Sep, 79.90, 9)
    - 5 Oct (last 2 Oct, 80.58, 60)
    - 12 Oct (last 9 Oct, 80.00, 90)
    - 14 Oct (last 13 Oct, 80.85, 18)
    - 21-23 Oct (last 20 Oct, 79.01, 24)
    - 27-28 Oct (last 26 Oct, 79.01, 4)
  - FPC0332: 6 bond-days.
    - 5 Oct (last 2 Oct, 95.01, 476)
    - 7 Oct (last 6 Oct, 95.25, 205)
    - 16-20 Oct (last 15 Oct, 95.49, 428)
    - 29 Oct (last 28 Oct, 95.25, 535)
  - FPC0229: 2 bond-days.
    - 7 Oct (last 6 Oct, 101.30, 19)
    - 29 Oct (last 28 Oct, 101.10, 2)
  - FPC0630 and FPC0235 traded on every C.
- Thin/suspicious trades. Medians: 0229 28.5, 0630 581.5, 0231 95, 0733 24, 0235 4,623, 0332 226.5.
  - FPC0229: 8 Oct 3,222 bonds (~113x, -0.42); 22 Oct 1,329; tiny prints 27-28 Oct (2 bonds each).
  - FPC0630: 14 Oct 2,812 (low 87.50); 6 Oct 3,377; 19 Oct 3,554.
  - FPC0231: 12 Oct 480 at 101.85, then 14 Oct 100.00 (-1.85).
  - FPC0733: 29 Oct 463 bonds with a low of 76.00 (close 79.00; off-market print); 20 Oct -1.10.
  - FPC0235: 1 Oct 14,326, 13 Oct 12,863, 7 Oct 12,221.
- Coupons:
  - None of the six fpc bonds has a coupon event, and accrued is monotonic.
  - PS1031 (4.75%, 25 Oct): accrued 47.11 (20 Oct) -> 0.00 (21 Oct, ex-coupon) -> 0.13 (22 Oct).
- New lines/maturities:
  - New BGK/PFR/FWSZ lines: none. The set is unchanged (see the September notes).
  - Treasury NEW NZ0332 (PL0000119590, floating, matures 2032-03-25):
    - In the file from 19 Oct (GPW RR + BS RR; reference 93.25, accrued 2.50).
    - No October trade; BondSpot quotes from 19 Oct.
  - PS1026 (matures 25 Oct 2026):
    - Last trade 12 Oct (4 bonds at 100.00).
    - In the file until 20 Oct and removed from 21 Oct. BondSpot quotes until 20 Oct, with no fixing.
  - FPC0931 traded on 30 Sep, 2, 6, 13, 15, 16, 19, 20, 22 and 29 Oct.
- Other sources:
  - GPWB communique 21 Oct 13:15: bond index values at 10:15 were wrong; TBSP.Index was corrected to 2215.74. Nothing on WIBOR/POLSTR.

## Gaps
- Nulls (expected): wibor.on/sw and wibor.wibid.on/sw for the 21 C from 1 Oct.
- Holiday fallbacks:
  - PRIBOR C=28 Oct (= 27 Oct).
  - BUBOR C=23 Oct (= 22 Oct; bubor.date = 2026-10-22).
- Single source: WIBOR 1Y, WIBID, NBP CHF, EURIBOR, PRIBOR, BUBOR, POLSTR/WIRON. WIBOR is also single source for C=13 Oct.
- Flags:
  - Erste R=14 Oct stale (= 12 Oct).
  - R=13 Oct US holiday quote.
  - R=26 Oct HU spread 0.
  - Late postings on R=9, 12 and 26 Oct.
  - Quarter-end POLSTR for R=1-2 Oct is not caught by the month-end rule.
  - FPC0231 is stale on 15 of 22 C, FPC0733 on 10.

---------------------------------------------------------------------------------------------------
# NOVEMBER 2026

## WIBOR cross-check (Erste)
C -> id:
- 30.10->169857
- 02.11->169862, 03->169864, 04->169867, 05->169871, 06->169881
- 09->169884, 10->169888 (header 11.11), 12->169889, 13->169893
- 16->169896, 17->169899, 18->169900, 19->169907, 20->169913
- 23->169918, 24->169921, 25->169923, 26->169924, 27->169926

The chain base is 169850 (C=29 Oct). 169931 (1 Dec, C=30 Nov) was read only for the chain.

Matches:
- 1M/3M/6M match GPWB on all 20 C, with value - change = the previous fixing and the fixing column = NBP(C).
- 169888 is headed 11.11.2026, but its WIBOR and fixing (219/A) are those of 10 Nov.

Formats:
- dd/mm/yyyy with points on 169893, 169896, 169899, 169900, 169907 and 169926.
- The POLSTR table is on every issue.

Publication stamps:
- 08:16-08:56 CET, except:
  - FLAG: 169889 (R=13 Nov, 13:04:26; PDF created 08:36).
  - Minor (09:01-09:17): 169893, 169899, 169900, 169907 (09:16:23), 169913, 169921, 169923, 169924.

## Holidays (what the data show)
- PL Wed 11 Nov (National Independence Day) is confirmed in every Polish source:
  - no GPWB WIBOR/WIBID row and no POLSTR/WIRON index (the CI accrues 2 days 10->12 Nov);
  - no NBP table (219/A = 10 Nov, 220/A = 12 Nov);
  - no Catalyst session or file;
  - no Erste issue dated 11 Nov.
  - EURIBOR, PRIBOR and BUBOR do have 11 Nov rows (not used). 11 Nov is not a C.
- CZ Tue 17 Nov (Struggle for Freedom and Democracy Day): no PRIBOR row. pribor = the 16 Nov fixing (4.10/4.18/4.38), with the src remark "(no fixing on 2026-11-17, CZ holiday Struggle for Freedom and Democracy Day; values = 2026-11-16 fixing)".
- HU: no holiday on a C (2 Nov has a row), so there is no BUBOR fallback.
- US Veterans Day 11 Nov (not a C) and Thanksgiving 26 Nov (a C; every stored source fixed).

## Erste Codziennik flags
- 169888 (R=12 Nov, C=10 Nov, header 11.11.2026): PL IRS 0 change on 7/7, FRA on 6/6, bonds on 3/3.
  - The PL levels are the 10 Nov levels (they moved vs 169884 by the 10 Nov move):
    - PL IRS 4.33/4.48/4.54/4.60/4.66/4.84/4.97
    - FRA 3.97/4.19/4.41/4.53/4.31/4.53
    - PS0728 4.79, PS0731 5.67, DS0436 6.18; spread 287 implied (printed 285)
  - US (0/+1, Veterans Day) and EZ (+1..+4) are 11 Nov levels.
- 169907 (R=20 Nov, C=19 Nov): US change 0 on 7/7, with levels within 1bp of 169900 (18 Nov). The US block is probably stale; 19 Nov is not a US holiday. 169913 then shows -13..-18bp. PL and EZ were updated.
- 169924 (R=27 Nov, C=26 Nov, Thanksgiving): US changes 0..-2 (holiday quote).
- 169871: US 4L +4 against a falling curve; it reverses -8 in 169881 (outlier).
- 169921 (R=25 Nov): the labels switch 2L PS0728->OK0129 and 5L PS0731->PS1031. The changes are measured from the old bonds, so do not chain 2L/5L across 24/25 Nov.
- 2L PS0728: +41 on 169862 (erratic).
- PL CDS: the level jumps 58->63 at 169918, but the change column stays 0. The spread row is identical with 0 change on 169923 and 169931.

## WIBOR
- Ranges:
  - 1M 3.73 (5-6 Nov)-3.82 (10, 17, 18, 27 Nov)
  - 3M 3.88 (27 Nov)-3.92 (2, 3, 17 Nov)
  - 6M 3.96 (2 Nov)-3.98 (9-26 Nov)
  - 1Y 3.99 (2 Nov)-4.04
- ON/SW are null on every C. WIBID = WIBOR - 0.20.

## WZ reset 25 Nov 2026 (WZ0528, WZ0533, WZ1127, WZ1128, WZ1129, WZ1131)
- Fixings 16-24 Nov:

  | Date | 16 | 17 | 18 | 19 | 20 | 23 | 24 |
  |---|---|---|---|---|---|---|---|
  | WIBOR 6M | 3.98 | 3.98 | 3.98 | 3.98 | 3.98 | 3.98 | 3.98 |
  | WIBOR 1Y | 4.04 | 4.02 | 4.04 | 4.04 | 4.04 | 4.04 | 4.04 |

- Three-fixing means: 6M is 3.98 in every window. 1Y is 4.0333 (16/17/18, 17/18/19) and 4.04 after.
- Precedent: fixings on the 5th-3rd business days before the reset, with the MoF notice on the 3rd. For 25 Nov that means 18/19/20 Nov = 3.98, mean 3.98, with the notice on Fri 20 Nov.
- Catalyst confirmation:
  - The coupon column of all six WZ lines changes 3.96 -> 3.98 in the 25 Nov file; FPU1130 changes 3.90 -> 3.98.
  - Accrued 0.00 (ex-coupon): WZ1127 19-23 Nov, FPU1130 16-23 Nov, FPC1140 18-25 Nov.
- The MoF notice itself is for the facts agents.

## POLSTR publication
- 29.10->30.10, 30.10->02.11, 02->03, 03->04, 04->05, 05->06, 06->09, 09->10, 10->12 (11 Nov holiday), 12->13, 13->16, 16->17, 17->18, 18->19, 19->20, 20->23, 23->24, 24->25, 25->26, 26->27, 27->30 Nov.
- Month-end dip: the 30 Oct index is 1.989/2.105 (29 Oct 3.626/3.404; 2 Nov 3.605/3.182). It was published 2 Nov and is first used by R=3 Nov.
  - The build_specs rule triggers (1.989 < 3.626 - 0.25), so R=3 Nov uses the 29 Oct index.
  - The 30 Nov month-end is after the last C.
- Other lows: POLSTR 23 Nov 3.481 (published 24 Nov; -0.137, not month-end); WIRON 23 Nov 3.046, 6 Nov 3.119, 17 Nov 3.127.
- Highs: POLSTR 5 Nov 3.766, 6 Nov 3.717; WIRON 5 Nov 3.402, 26 Nov 3.391.
- WIRON 6M compounded: 3.10423 -> 3.13608.

## Other fixings
- EURIBOR:
  - 12M: 3.306 (30 Oct) -> 3.204 (9 Nov, low) -> 3.293 (12 Nov) -> 3.376 (24 Nov, high) -> 3.341 (27 Nov).
  - 6M 2.992-3.085; 3M 2.676-2.849 (20 Nov); 1M 2.404-2.534.
- PRIBOR:
  - 3M 3.97 -> 4.00 (5 Nov) -> 4.10 (6 Nov, +10bp; 1M 3.91->4.07) -> 4.09-4.11.
  - 6M 4.11-4.19 (12 Nov); 1Y 4.29 (4-5 Nov) -> 4.38 (13-20 Nov) -> 4.35-4.37.
  - 17 Nov = the 16 Nov fallback.
- BUBOR: 3M 5.50 (5.51 on 27 Nov); 6M 5.49-5.51; 12M 5.48-5.51. No fallback.
- NBP:
  - Tables 212/A (30 Oct)..231/A (27 Nov), with 20 distinct tables and none on 11 Nov.
  - EUR 4.3873 (9 Nov)-4.4809 (25 Nov); USD 3.9097 (4 Nov)-4.0966 (25 Nov); CHF 4.7607 (16 Nov)-4.9087 (25 Nov).
  - The Erste fixing column matches on 20/20.

## Catalyst findings
- Timing:
  - Header date = C in all files.
  - Last-Modified is on C for 19 of 20 C files (17:38-18:51 UTC).
  - EXCEPTION 18 Nov: Last-Modified Thu 19 Nov 12:03:16 GMT (13:03 CET, after R=19 Nov). Its internal modified time is 18 Nov 17:23:08 UTC and its content matches biznesradar. The content is the 18 Nov session, but the file may not have been public by R=19 Nov (flag, like 21 Sep).
  - The internal modified time is otherwise 17:21-17:26 UTC on C.
- biznesradar: OHLC and volume are identical on 99/99 traded bond-days, and there is no row on any no-trade day. Obrot ratio 1.007-1.050 (clean value).
- No-trade days (21 bond-days):
  - FPC0231 (traded 2, 9, 10, 13, 16, 20, 25 Nov): 13 bond-days.
    - 30 Oct (last 28 Oct, 99.70, 33)
    - 3-6 Nov (last 2 Nov, 100.70, 48)
    - 12 Nov (last 10 Nov, 101.28, 24)
    - 17-19 Nov (last 16 Nov, 99.79, 3)
    - 23-24 Nov (last 20 Nov, 101.28, 2)
    - 26-27 Nov (last 25 Nov, 100.10, 500)
  - FPC0733: 3 bond-days.
    - 2 Nov (last 30 Oct, 78.70, 203)
    - 4 Nov (last 3 Nov, 78.52, 72)
    - 19 Nov (last 18 Nov, 79.79, ONE bond)
  - FPC0229: 3 bond-days.
    - 13 Nov (last 12 Nov, 101.50, 3)
    - 19 Nov (last 18 Nov, 101.00, 81)
    - 25 Nov (last 24 Nov, 101.59, 10)
  - FPC0332: 2 bond-days.
    - 3 Nov (last 2 Nov, 95.44, 216)
    - 26 Nov (last 25 Nov, 94.70, 53)
  - FPC0630 and FPC0235 traded on every C.
- Thin/suspicious trades. Medians: 0229 10, 0630 1,134, 0231 24, 0733 19, 0235 5,654.5, 0332 103.
  - FPC0229: 30 Oct 1,866 at 101.95 (+0.85; ~187x), then tiny prints at 101.00-101.94.
  - FPC0231: small prints swing between 99.79 and 101.28.
  - FPC0733: 26 Nov 81 bonds closing at 78.00 (-1.90); back to 79.96 on 27 Nov.
  - FPC0235: 30 Oct 30,676 (96.50-97.44); 13 Nov 17,463.
  - FPC0332: 4 Nov 4,226 (~41x); 25 Nov -0.69.
- Coupons:
  - None for the six fpc bonds; accrued is monotonic.
  - WZ/FPU1130/FPC1140 coupon events are covered above.
- New lines/maturities:
  - No new BGK/PFR/FWSZ line.
  - NZ0332 trades:
    - First trade 5 Nov (1 bond at 94.30).
    - Then 25 Nov 40 at 92.50 and 27 Nov 30 at 92.49 (and 30 Nov 10).
    - First BondSpot fixing 23 Nov at 92.41.
  - WZ1126 (coupon 3.96, matures 25 Nov):
    - Last trades 16 Nov (34) and 17 Nov (14 at 99.90).
    - In the file until 18 Nov and removed from 19 Nov. BondSpot quotes until 18 Nov.
  - FPC0931 traded on 30 Oct, 6, 20 and 25 Nov.
- Other sources:
  - GPWB communique 5 Nov 12:53 (DVP index opening values 2-5 Nov). Nothing on WIBOR/POLSTR.

## Gaps
- Nulls (expected): wibor.on/sw and wibor.wibid.on/sw on all 20 C.
- Holiday fallback: PRIBOR C=17 Nov (= 16 Nov). There is no BUBOR fallback.
- Single source: as in October.
- Flags:
  - Erste R=12 Nov PL block = 10 Nov levels under an 11.11 header.
  - R=20 Nov US probably stale.
  - R=27 Nov Thanksgiving quote.
  - R=25 Nov benchmark switch.
  - R=13 Nov posted 13:04.
  - Catalyst 18 Nov file posted 19 Nov 13:03.
  - The 30 Oct month-end POLSTR is handled by the rule.
  - FPC0231 is stale on 13 of 20 C.
