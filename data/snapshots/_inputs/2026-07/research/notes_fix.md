# Working notes: July 2026 fixings (C = 30 Jun; 1, 2, 3, 6, 7, 8, 9, 10, 13, 14, 15, 16, 17, 20, 21, 22, 23, 24, 27, 28, 29, 30 Jul 2026)
All pages fetched 2026-12-07 (10:09-10:20 UTC). Later-published pages were used only to read the rows dated C.
Output: fixings.json (same folder). It has the same schema as 2026-06/research/fixings.json, checked by scripts/verify_schema.py and scripts/schema_paths.py:
- Every record kind (top, by_date[C], wibor, wibor/wibid, euribor, pribor, bubor, nbp_fx, fpc, fpc[traded], fpc[notraded], polstr[d], polstr/*_comp) has exactly the June key set, in the June key order. RESULT PASS.
- Value types are the same and there are no nulls (59 coarse paths = 59).
- Per-bond normalised paths: 116, identical to the June file (only-new [], only-template []). Every bond has both traded and no-trade records this month except FPC0630/FPC0235 (traded every C), exactly as in June.
- 23 by_date records, 24 POLSTR index dates (29 Jun-30 Jul), 18 notes.
Builder: scripts/build_jul.py (-> core.json + checks.txt, all cross-checks; argv: folder, June fixings.json) + scripts/finalize.py (adds notes from scripts/notes_jul.py) + scripts/verify_schema.py.
Parsers (reused from the June run, date windows adjusted): scripts/parse_gpwb.py (-> gpwb_parsed.json), erste_list.py (archive -> erste_list.json), parse_erste.py (-> erste_parsed.json), erste_chain.py (-> erste_chain.txt), cat_official.py (-> cat_parsed.json, cat_official.out), parse_br.py (-> br_parsed.json), parse_bubor.py (-> bubor_parsed.json), peek_isin.py (one instrument's rows across files).
xlrd 2.0.1 is in pylib/ (copied from the June run); scripts add it to sys.path and run under python3 -I. Raw downloads: dl/.

## Sources and how they were read
- WIBOR: https://gpwbenchmark.pl/dane-opoznione (strip `<!-- -->` comments). HTTP 200 on the first try. The rolling table runs 2026-01-02..2026-12-03; post-window rows have "-" for ON/SW (ignored, as is the post-window page text).
  Cross-check: Erste Codziennik issued C+1, "Stawki WIBOR" (no 1Y). C -> id:
  30.06->169547 (issue 1 Jul), 01.07->169549, 02->169550, 03->169561 (issue Mon 6 Jul), 06->169564, 07->169567, 08->169570, 09->169572, 10->169574, 13->169578,
  14->169583, 15->169589, 16->169597, 17->169604, 20->169609, 21->169611, 22->169613, 23->169614, 24->169616, 27->169619, 28->169620, 29->169635, 30->169642. (169544 = 30 Jun issue, C=29 Jun, used as the chain base.)
  URL: https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (-L). Archive: SP/dl/erste_archiwum.html (downloaded 27 Nov by the coordinator; regex `<div class="item-box" data-item-group-id="07-2026" data-item-id="(\d+)">`; 23 July items, one per business day 1-31 Jul; the href carries the file-server stamp `timeYYYYMMDDhhmmss`).
  ON/SW/1M/3M/6M match GPWB on all 23 C. On every issue, value minus change = the previous GPWB fixing. The fixing column = NBP(C) on all 23 C. Both headers ("Poprzednia sesja na rynku FX", "Rynek stopy procentowej") = C on all 23.
  Nothing is missing and no WIBOR table is stale.
  File-server stamps are 08:35-09:42 Warsaw on the issue date (latest 31 Jul 09:42, 30 Jul 09:33, 22 Jul 09:09, 20 Jul 09:08). HTTP Last-Modified matches the stamp. PDF CreationDate is 06:23-07:08 UTC.
  Formats: dd/mm/yyyy with points on 169544, 169547, 169549, 169550, 169567, 169604, 169616, 169620, 169635, 169642; dd.mm.yyyy with commas on the rest. All issues use the 4-page Erste Bank Polska layout. pdftotext -layout; the NBP fixing is the 5th number on the EURPLN/USDPLN rows.
- POLSTR/WIRON: https://gpwbenchmark.pl/dane_opoznione (latest complete index date 2026-11-26; the 27 Nov row has no POLSTR/WIRON yet). All 24 index dates 2026-06-29..2026-07-30 are present, one per July weekday. The index dates equal the WIBOR fixing dates. 29 Jun is identical to the June file.
- EURIBOR: api.statistiken.bundesbank.de/rest/data/BBIG1/D.D0.EUR.MMKT.EURIBOR.M01+M03+M06+M12.BID._Z?format=csv&startPeriod=2026-06-20&endPeriod=2026-08-05 ("Stand vom 04.12.2026 13:49"). Every July weekday has a value (3 Jul and 6 Jul included). Weekends = "Kein Wert".
- PRIBOR: CNB year.txt?year=2026 (split on `|`; idx 12/14/18 = 3M/6M/1Y PRIBOR). No row on Mon 6 Jul (Jan Hus Day); every other July weekday has a row; last row 27 Nov.
- BUBOR: https://www.mnb.hu/letoltes/bubor2.xls sheet "2026" (cols 6/9/15; Excel serial dates; Last-Modified 4 Dec 2026). Every July weekday has a row; latest row 4 Dec.
- NBP: https://api.nbp.pl/api/exchangerates/tables/A/2026-06-25/2026-08-03/?format=json. Tables 124..146/A cover the C dates (127/A = 3 Jul, 128/A = 6 Jul).
- Catalyst PRIMARY: gpwcatalyst.pl/pub/CATALYST/statystyki/statystyki_dzienne/catalyst_YYYYMMDD.xls. Month list: POST year=2026&month=07 to /ajaxindex.php?action=BSDailyStatistics&start=list&format=html&ajax2=1&lang=PL.
  It lists 23 sessions, 1-31 Jul. July files are still .xls with an unchanged layout (sheet "instrumenty": col 2 accrued, 11 close, 12 reference, 14-16 open/low/high, 19 #trades, 20 volume, 21 value thous., 22-23 block) and one GPW RR row per FPC bond. There are no block or off-session FPC trades. Header date (sheet "statystyka" cell K5) = C in all files.
  HTTP Last-Modified is on C for all 23 C files (16:39-18:37 UTC; latest 29 Jul 18:36:48 UTC = 20:36 Warsaw, then 30 Jun 17:58, 20 Jul 17:25). No file was (re)posted after C.
  Internal last-saved (`file` command) is on C 16:25-16:29 UTC, except 20 Jul 17:06:59 UTC (still on C) and 30 Jun, which reads "Sun May 31 16:25:52" (the month-end artefact seen on 30 Apr and 30 Jun in the June run; header 2026.06.30, Last-Modified 30 Jun, FPC rows match biznesradar). The 31 Jul file (not a C) reads "Tue Jun 30 16:26:04", the same artefact.
  All June files and 18-29 May were re-downloaded for lookback. They reproduce the June output (0 mismatches on 126 bond-days).
- Catalyst cross-check: biznesradar notowania-historyczne/<BOND>[,<page>] (50 rows per page; pages 1-4; FPC0231 has 85 rows in all, 28 Feb 2025-25 Nov 2026, on pages 1-2; pages 3-4 have no rows). OHLC+vol are identical on all 101 traded bond-days, and none of the 37 no-trade bond-days has a row. Last-trade dates and closes agree.
- Re-check of the June output with today's downloads: WIBOR/WIBID (21 C), PRIBOR (21), BUBOR (21), EURIBOR (22-29 Jun, 6 C), NBP (25-29 Jun, 3 C), POLSTR (22 index dates), Catalyst (126 bond-days) are all identical: 516 fields/bond-days, 0 mismatches. There are no source revisions.
- GPWB operational communiques (POST ajaxindex.php action=GPWKomunikat&start=ajaxSearch&page=komunikaty-operacyjne&format=html&lang=PL&offset=0&limit=50): two items dated 6 Jul 2026, both on bond indices (see Other source notes); nothing else between the 11 May item (equity index) and 18 Aug 2026. Nothing on WIBOR or POLSTR/WIRON.
- GPWB error-impact reports (post-window; read only to confirm that nothing was restated). Index: https://gpwbenchmark.pl/raporty-rewizji-danych and /raporty-z-rewizji-danych (unchanged since 27 Nov; Q1-Q3 2026 only). The Q3 PDFs re-downloaded today are byte-identical to the 27 Nov copies.
  - WIBOR Q3 (PDF 21 Oct 2026, covers 2 Jan-30 Sep): fixings are never re-set; 38 Q3 WIBOR fixings would have differed (ON 33, 1M 3, 3M 1, 1Y 1), no dates.
  - WIRON Q3 (21 Oct): July index dates 2, 3 and 9 Jul (0.001-0.005pp each); history not revised.
  - POLSTR Q3 (21 Oct): no July date (only 20 Feb, 26 Feb, 10 Sep); history not revised.
  - The stored values are the published ones.

## Access
- Plain curl with the default UA worked everywhere (gpwbenchmark, erste -L, bundesbank, cnb, mnb, nbp, gpwcatalyst POST + files, biznesradar at 0.5 s spacing). There were no errors and no retries.

## Holidays (what the data show)
- No Polish holiday in July: GPWB WIBOR/WIBID and POLSTR/WIRON, NBP table, Catalyst session and Erste issue exist for every July weekday.
- Fri 3 Jul (US Independence Day observed): US only. GPWB WIBOR/POLSTR, NBP 127/A, EURIBOR, PRIBOR, BUBOR and a Catalyst session all exist; by_date['2026-07-03'] is complete. It affects none of these fixings.
  Erste 6 Jul (169561, C=3 Jul): US IRS changes 0 on 2L/3L/5L/10L, +1 on 1L, +3 on 4L/8L (holiday quote, largely carried). PL and EZ updated.
- Mon 6 Jul (Jan Hus Day, CZ): no PRIBOR row. by_date['2026-07-06'].pribor = 3 Jul fixing (3.81/3.89/3.99); src string: "(no fixing on 2026-07-06, CZ holiday Jan Hus Day; values = 2026-07-03 fixing)". GPWB, NBP 128/A, EURIBOR, BUBOR, Catalyst all exist on 6 Jul.
- Sun 5 Jul (Cyril and Methodius, CZ): weekend, no substitute day; no source has a weekend row.
- HU: no holiday in July. BUBOR has a row on every July weekday; bubor.date = C on all 23 C. No BUBOR fallback.

## Erste Codziennik flags (C+1 cross-check)
- Chain check (erste_chain.txt, 736 checks): from issue to issue, IRS/FRA/bond/US/EZ/CDS/spread value minus change = previous value within 1bp, except:
  - 169550 (3 Jul, C=2 Jul): bond label switch 2L WS0428 -> PS0728 (4.01, -6) and 10L DS1035 -> DS0436 (5.22, -7). Value minus change = old-label levels in 169549 (WS0428 4.08 within 1bp, DS1035 5.29 exactly), so the 2 Jul 2L/10L changes are not confirmed same-bond moves. Issues 169544/169547/169549 (R=30 Jun-2 Jul) still label WS0428/DS1035 although the 2Y/10Y benchmarks per the brief are PS0728/DS0436 from 12 Jun. Also PS0731 4.65 (-13) vs text "yields fell 4-5bp"; next issue PS0731 4.73 (+8).
    NOTE FOR CURVE AGENTS: check which bond the 2L/10L rows of R=30 Jun-2 Jul represent; do not use the R=3 Jul 2L/10L change columns as same-bond moves.
  - 169561 (6 Jul, C=3 Jul): US IRS holiday quote (above).
  - 169604 (20 Jul, C=17 Jul): PL-Bund 10Y spread 242 (+3) IDENTICAL to 169597 (C=16 Jul); text: PL yields +1-3bp on 17 Jul. 169609 (246, -1) implies 247 for 17 Jul (5bp break). Stale spread row.
  - 169616 (27 Jul, C=24 Jul): spread 266 (+13) IDENTICAL to 169614 (C=23 Jul) while DS0436 -8; 169619 (251, -11) implies 262 for 24 Jul (4bp break). Stale spread row.
  - 169620 (29 Jul): DS0436 5.71 (+6) vs 5.63 in 169619 (2bp break).
- PL IRS tables: none identical to the previous issue, none all-zero. No stale WIBOR/fixing table, none missing, no duplicate issue.
- In-window context read from the issues (facts agents own it): RPP held 3.75% on 8 Jul (169570, "Stopy bez zmian").

## WIBOR
- Ranges over the 23 C: ON 3.43 (30 Jun)-4.15 (10 Jul), SW 3.76 (3 Jul)-3.83 (24-28 Jul), 1M 3.71 (3 Jul)-3.82 (14 Jul), 3M 3.77 (20 Jul)-3.85 (30 Jun, 1, 10, 13 Jul), 6M 3.84-3.90 (30 Jun), 1Y 3.83 (13 Jul)-3.94 (30 Jun).
- ON spike: 3.82 (8 Jul) -> 4.10 (9 Jul, +28) -> 4.15 (10 Jul) -> 3.82 (13 Jul, -33). In GPWB and Erste; POLSTR 3.954 (9 Jul) / WIRON 3.574 (10 Jul) peak alongside. Cause not researched.
- 3M one-day dip 3.77 on 20 Jul (-5; 1M 3.75 -4), back to 3.82 on 21 Jul. In GPWB and Erste.
- 1Y 3.89 on 20 and 24 Jul (3.85 the day before each). Single source.
- 6M/1Y drift: 3.90/3.94 (30 Jun) -> 3.85/3.85 (10 Jul) -> 3.84-3.85/3.83-3.89 (13-30 Jul).
- No WZ coupon reset falls in July (the listed WZ lines mature on 25 Mar, 25 May, 25 Sep or 25 Nov, so their semiannual resets are 25 Mar/Sep or 25 May/Nov), so no averaging window is listed.

## POLSTR publication (d+1 convention on the GPWB calendar, timestamps not verified)
29.06->30.06, 30.06->01.07, 01->02, 02->03, 03->06, 06->07, 07->08, 08->09, 09->10, 10->13, 13->14, 14->15, 15->16, 16->17, 17->20, 20->21, 21->22, 22->23, 23->24, 24->27,
27->28, 28->29, 29->30, 30->31 Jul (31 Jul is the last report date, so the 30 Jul index is not used by any report: the builder uses published_by_convention < R).
CI accrual: the multi-day steps are 03->06, 10->13, 17->20, 24->27 Jul (3d) (and 26->29 Jun, 31.07->03.08 outside the stored range). Every step matches POLSTR x days/365 to 0.0001.
Quarter-end dip: index 30 Jun POLSTR 2.698 / WIRON 2.178 (29 Jun 3.346/3.189; 1 Jul 3.543/3.174), published 1 Jul (first usable by R=2 Jul). 29 Jun POLSTR 3.346 is already low (26 Jun 3.597).
Month-end 31 Jul index 3.301/2.336 is published 3 Aug and is not stored.
Other lows, all in the source: POLSTR 3.411 (29 Jul), 3.461 (3 Jul); WIRON 3.068 (14 Jul), 3.072 (16 Jul), 3.088 (6 Jul), 3.095 (23 Jul). Highs: POLSTR 3.954 (9 Jul), WIRON 3.574 (10 Jul).
WIRON 6M compounded 3.17563 on both 29 and 30 Jun (in the source; plausible, the low 30 Jun print replaces an old low day in the window).

## Other fixings
- EURIBOR 12M: 2.728 (30 Jun) -> 2.693 (6 Jul, low) -> 2.916 (15 Jul) -> 2.993 (24 Jul, high) -> 2.958 (30 Jul). 3M: 2.324 -> 2.312 (1 Jul, low) -> 2.493 (20 Jul, high) -> 2.472. 6M 2.542 (7 Jul)-2.723 (24 Jul); 1M 2.175 (27 Jul)-2.270 (10 Jul). Single source.
- PRIBOR: 3M 3.83 (30 Jun) -> 3.81 (2-13 Jul) -> 3.88 (24 Jul) -> 3.85 (30 Jul); 6M 3.88-3.98; 1Y 3.97 (7 Jul) -> 4.13 (24 Jul) -> 4.09. Rise 14-24 Jul in the source, cause not researched. 6 Jul = 3 Jul fallback.
- BUBOR: 5.69/5.62/5.53 (30 Jun) -> 5.65-5.66/5.58-5.61/5.50-5.52 (7-21 Jul) -> 5.60/5.56/5.49 (22 Jul) -> 5.59/5.55/5.47 (28-30 Jul). The 22 Jul step is in the source; cause not researched.
- NBP: EUR 4.2857 (3 Jul)-4.3465 (10 Jul), USD 3.7420 (3 Jul)-3.8076 (14 Jul), CHF 4.6120 (30 Jul)-4.7157 (10 Jul). CHF is single source.
  Repeated mids are coincidences in distinct tables: USD 3.7708 (124/A 30 Jun, 125/A 1 Jul; EUR/CHF differ), CHF 4.6740 (130/A 8 Jul, 140/A 22 Jul).

## Catalyst findings
- Units unchanged. turnover_pln = official value (thous.) x 1000. The biznesradar Obrot ratio is 10.00-10.30 (exactly 10.00 for FPC0733 on 13-16 and 20 Jul: ex-coupon, accrued 0.00-0.06).
- No-trade days (37 bond-days; official #trades=0; close = reference = last trade close):
  - FPC0231 traded only 27 Jul (10 bonds, 104.00, one trade) and 30 Jul (1,870 bonds in 4 trades, 104.00 -> 103.70).
    No trade 30 Jun-24 Jul (last 25 Jun, 104.00, 20 bonds: 19 C here, 21 sessions in all) and 28-29 Jul (last 27 Jul): 21 bond-days.
  - FPC0733: 7-10 Jul (last 6 Jul, 83.38, SIX bonds), 17 Jul (last 16 Jul, 83.34, 8), 21 Jul (last 20 Jul, 82.60, 20), 28 Jul (last 27 Jul, 82.33, 1,997): 7.
  - FPC0332: 1 Jul (last 30 Jun, 95.97, 83), 6 Jul (last 3 Jul, 95.70, 109), 8 Jul (last 7 Jul, 95.84, 243), 13 Jul (last 10 Jul, 95.61, 74), 15 Jul (last 14 Jul, 95.94, 343), 30 Jul (last 29 Jul, 95.66, 203): 6.
  - FPC0229: 9 Jul (last 8 Jul, 103.00, 21), 15 Jul (last 14 Jul, 103.29, 35), 28 Jul (last 27 Jul, 102.49, 100): 3.
  - FPC0630 and FPC0235 traded every C.
- Thin/suspicious (median vol over traded C: 0229 19.5, 0630 248, 0231 940 (2 days), 0733 226.5, 0235 1,106, 0332 109):
  - FPC0229: tiny prints 30 Jun-21 Jul (4-42 bonds): 1 Jul open/high 103.99 vs close 103.50; 3 Jul -0.39 (5); 6 Jul +0.49 (7); 10 Jul +0.69 (42). Drift 103.69 (10/13 Jul) -> 102.20 (29 Jul) on 95-154 bonds from 22 Jul; 30 Jul 1,050 bonds (~54x median).
  - FPC0630: open/high 92.91 (1 Jul) and 92.90 (2 Jul) vs closes 90.60/91.00 (repeated off-market opening print); 23 Jul open/high 90.99 vs close 90.24; whipsaw 29 Jul -0.79 to 89.91, 30 Jul +0.89 to 90.80; heavy 13 Jul 1,060 and 20 Jul 1,099; 30 Jun 877 in 30 trades.
  - FPC0733: whipsaw 22 Jul -1.00 (322), 23 Jul +1.06 (81), 24 Jul -1.36 to 81.30 on 13,111 bonds in 13 trades (~58x median), 27 Jul +1.03 (1,997), 29 Jul -1.33 (276), 30 Jul +1.00 (464); 30 Jun 6,155 in 21 trades (~27x); 20 Jul -0.74 on 20 bonds; 6-10 Jul close held by a 6-bond print.
  - FPC0235: fell 104.56 (7 Jul, 6 bonds) -> 100.70 (30 Jul, 12,897 bonds in 114 trades, low 100.16). Heavy 1 Jul 7,221; 9 Jul 4,596; 16 Jul 9,918 (64 trades); 23 Jul 11,458 (low 100.69); 27 Jul 9,115. Tiny 6 Jul 36, 7 Jul 6.
  - FPC0332: 95.61-95.97 all month; 9 Jul 10 bonds, 22 Jul 27.
- Coupons: FPC0733 (2.25%, matures 2033-07-21, coupon 21 Jul). Accrued 21.33 (30 Jun) -> 22.01 (9 Jul; 357 days, a 9 Jul trade settles 13 Jul) -> 0.00 on 10-17 Jul (ex-coupon from 10 Jul, 6 sessions) -> 0.06 on 20 Jul (settles 22 Jul, 1 day after the coupon), 0.12 (21 Jul), 0.18 (22 Jul), 0.37 (23 Jul), ... 0.80 (30 Jul).
  Turnover = vol x price on ex-coupon days (single-price 15, 16, 20 Jul reproduce to 0.01 thous.); on 6 Jul value 5.13 = 6 x 83.38% (5.003) + 6 x 21.70 (0.130). Prices clean (83.38 on 3-10 Jul, 82.75 on 13 Jul; no coupon-size jump).
  No other FPC coupon or record date in the window (0229/0231/0235: 3 Feb; 0332: 3 Mar; 0630: 5 Jun). Their accrued rises monotonically on every C; FPC0332 stays at 3.72%.
- New lines: NONE for BGK/FWSZ/PFR in July. The BGK (PL00005...) and PFR sets are identical in every file 1 Jun-31 Jul (same as May/June).
  BGK: FPC0229/0231/0235/0328/0332/0342/0427/0630/0631/0733/1140, BGK1127, FPU1130, FWA0931, IWS0645. PFR: PFR0330/0627/0827/0927, PF10927. No FWSZ-named line exists.
  Treasury: no line added in June or July. DS0726 (PL0000108866, 2.50%, maturity 2026.07.25) is on GPW RR and BS RR through the 21 Jul file (last session trade 21 Jul: 9 bonds at 100.15; also 15 Jul 2 bonds at 99.90) and is absent from 22 Jul on: 38 -> 37 Treasury lines.

## Other source notes
- GPWB communiques of 6 Jul 2026 (bond indices, not WIBOR/POLSTR; for curve agents): 14:08 "Nieprawidlowe wartosci indeksow obligacji": the 10:15 values on 6 Jul were wrong (corrected TBSP.Index 2278.49; GPWB-B1Y3Y 1333.23, B1Y4Y 1339.39, B1Y5Y 1347.77, B3Y5Y 1365.52, B5Y 1368.62, BWZ 1341.30). 17:36: the 16:55 values were wrong (corrected TBSP.Index 2276.41; B1Y3Y 1332.65, B1Y4Y 1338.69, B1Y5Y 1346.87, B3Y5Y 1364.37, B5Y 1366.62, BWZ 1341.47).

## Gaps
None. Every field for every C has a value.
Holiday fallback is explicit: PRIBOR for C=6 Jul = the 3 Jul fixing (in the src string and the notes). No BUBOR fallback (bubor.date = C on all 23 C).
Flags only: Erste bond-label switch on R=3 Jul and old labels R=30 Jun-2 Jul; R=6 Jul US IRS holiday quote; R=20 Jul and R=27 Jul stale spread rows; Catalyst 30 Jun file month-end metadata artefact (content OK).
Single-source fields: WIBOR 1Y, WIBID, NBP CHF, EURIBOR, PRIBOR, BUBOR, POLSTR/WIRON.
