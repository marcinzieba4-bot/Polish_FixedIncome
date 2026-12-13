# Working notes: August 2026 fixings (C = 31 Jul; 3, 4, 5, 6, 7, 10, 11, 12, 13, 14, 17, 18, 19, 20, 21, 24, 25, 26, 27, 28 Aug 2026)
All pages fetched 2026-12-07 (10:59-11:10 UTC). Later-published pages were used only to read the rows dated C.
Output: fixings.json (same folder). It has the same schema as 2026-07/research/fixings.json, checked by scripts/verify_schema.py and scripts/schema_paths.py:
- Every record kind (top, by_date[C], wibor, wibor/wibid, euribor, pribor, bubor, nbp_fx, fpc, fpc[traded], fpc[notraded], polstr[d], polstr/*_comp) has exactly the July key set, in the July key order. RESULT PASS.
- Value types are the same and there are no nulls (59 coarse paths = 59; per-leaf type sets identical to July).
- Per-bond normalised paths: 116, identical to the July and June files (only-new [], only-template []). FPC0630/FPC0235 traded on every C (as in July); the other four have both traded and no-trade records.
- 21 by_date records, 22 POLSTR index dates (30 Jul-28 Aug), 18 notes. The fpc set is the six template bonds (FPC0931 is recorded in the notes only).
Builder: scripts/build_aug.py (-> core.json + checks.txt, all cross-checks; argv: folder, July fixings.json) + scripts/finalize.py (adds notes from scripts/notes_aug.py) + scripts/verify_schema.py.
Parsers (copied from the July run, pylib path and date windows adjusted): scripts/parse_gpwb.py (-> gpwb_parsed.json), erste_list.py (archive -> erste_list.json), parse_erste.py (-> erste_parsed.json; now accepts '#N/A Stale' in the fixing column), erste_chain.py (-> erste_chain.txt), erste_extra.py (new: zero-change counts and whole-block identity per issue -> erste_extra.txt), cat_official.py (-> cat_parsed.json, cat_official.out), parse_br.py (-> br_parsed.json), parse_bubor.py (-> bubor_parsed.json), peek_isin.py (one instrument's rows across files).
xlrd 2.0.1 is in pylib/ (copied from the July run); scripts add it to sys.path and run under python3 -I. Raw downloads: dl/ (dl/inst = GPW Catalyst instrument cards for FPC0931 and PS1031).
Run order: parse_gpwb, cat_official, parse_br, erste_list (groups 08-2026,07-2026), parse_erste, erste_chain, erste_extra, parse_bubor, build_aug, finalize, verify_schema.

## Sources and how they were read
- WIBOR: https://gpwbenchmark.pl/dane-opoznione (strip `<!-- -->` comments). HTTP 200 on the first try; byte-identical to the July run's download of 10:09 UTC. The rolling table runs 2026-01-02..2026-12-03; post-window rows have "-" for ON/SW (ignored, as is the post-window page text).
  Cross-check: Erste Codziennik issued C+1, "Stawki WIBOR" (no 1Y). C -> id:
  31.07->169645 (issue Mon 3 Aug), 03.08->169649, 04->169650, 05->169653, 06->169654, 07->169657 (issue Mon 10 Aug), 10->169662, 11->169664, 12->169665, 13->169669, 14->169671 (issue Mon 17 Aug),
  17->169674, 18->169676, 19->169679, 20->169682, 21->169684 (issue Mon 24 Aug), 24->169688, 25->169689, 26->169690, 27->169691, 28->169696 (issue Mon 31 Aug). (169642 = 31 Jul issue, C=30 Jul, used as the chain base.)
  URL: https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (-L). Archive: SP/dl/erste_archiwum.html (downloaded 27 Nov by the coordinator; regex `<div class="item-box" data-item-group-id="08-2026" data-item-id="(\d+)">`; 21 August items, one per business day 3-31 Aug; the href carries the file-server stamp `timeYYYYMMDDhhmmss`).
  ON/SW/1M/3M/6M match GPWB on all 21 C. On every issue, value minus change = the previous GPWB fixing. Both headers ("Poprzednia sesja na rynku FX", "Rynek stopy procentowej") = C on all 21 (and 30 Jul on 169642).
  The fixing column = NBP(C) on 20 of 21 C. EXCEPTION 169690 (R=27 Aug, C=26 Aug): EURPLN/USDPLN fixing cells print "#N/A Stale" (feed artefact; min/max/open/close are filled; NBP 165/A exists).
  Nothing is missing and no WIBOR table is stale.
  File-server stamps are 08:21-09:11 Warsaw on the issue date, EXCEPT 169662 (11 Aug): 10:40:12 Warsaw, i.e. after the 09:00 open (flag below). HTTP Last-Modified matches the stamp. PDF CreationDate is 06:07-06:58 UTC (169662: 08:33:54 UTC).
  Formats: dd/mm/yyyy with points on 169642, 169671, 169674, 169676, 169679, 169682, 169691; dd.mm.yyyy with commas on the rest. All issues use the 4-page Erste Bank Polska layout. pdftotext -layout; the NBP fixing is the 5th number on the EURPLN/USDPLN rows (some print 3 decimals, e.g. 3,733 = 3.7330).
- POLSTR/WIRON: https://gpwbenchmark.pl/dane_opoznione (byte-identical to the July run's download; latest complete index date 2026-11-26; the 27 Nov row has no POLSTR/WIRON yet). All 22 index dates 2026-07-30..2026-08-28 are present, one per weekday. The index dates equal the WIBOR fixing dates. 30 Jul is identical to the July file (including published_by_convention 31 Jul).
- EURIBOR: api.statistiken.bundesbank.de/rest/data/BBIG1/D.D0.EUR.MMKT.EURIBOR.M01+M03+M06+M12.BID._Z?format=csv&startPeriod=2026-07-20&endPeriod=2026-09-05 ("Stand vom 04.12.2026 13:49:39"). Every August weekday has a value. Weekends = "Kein Wert".
- PRIBOR: CNB year.txt?year=2026 (split on `|`; idx 12/14/18 = 3M/6M/1Y PRIBOR). Every August weekday has a row (no CZ holiday in August); last row 27 Nov.
- BUBOR: https://www.mnb.hu/letoltes/bubor2.xls sheet "2026" (cols 6/9/15; Excel serial dates; Last-Modified 7 Dec 2026 10:12 GMT; latest row 7 Dec). NO rows on Thu 20 Aug and Fri 21 Aug; a row on SAT 8 Aug (HU swapped working day; also Sat 10 Jan). Other 2026 weekday gaps: 1-2 Jan, 3 and 6 Apr, 1 May, 25 May.
- NBP: https://api.nbp.pl/api/exchangerates/tables/A/2026-07-25/2026-09-02/?format=json. Tables 147/A (31 Jul)..167/A (28 Aug) cover the C dates (161/A = 20 Aug, 162/A = 21 Aug).
- Catalyst PRIMARY: gpwcatalyst.pl/pub/CATALYST/statystyki/statystyki_dzienne/catalyst_YYYYMMDD.xls. Month list: POST year=2026&month=08 to /ajaxindex.php?action=BSDailyStatistics&start=list&format=html&ajax2=1&lang=PL.
  It lists 21 sessions, 3-31 Aug (07: 23 sessions 1-31 Jul; 09: from 1 Sep). August files are still .xls with an unchanged layout (sheet "instrumenty": col 2 accrued, 11 close, 12 reference, 14-16 open/low/high, 19 #trades, 20 volume, 21 value thous., 22-23 block) and one GPW RR row per FPC bond. There are no block or off-session FPC trades. Header date (sheet "statystyka" cell K5) = C in all files.
  HTTP Last-Modified is on C for all 21 C files (16:38-18:05 UTC; latest 7 Aug 18:04:06 UTC = 20:04 Warsaw, then 6 Aug 17:33:53, 31 Jul 17:30:19). No file was (re)posted after C.
  Internal last-saved (`file` command) is on C 16:25-16:28 UTC, except 7 Aug 17:36:42 UTC (still on C) and 31 Jul, which reads "Tue Jun 30 16:26:04" (the month-end artefact seen on 30 Apr and 30 Jun; header 2026.07.31, Last-Modified 31 Jul, FPC rows match biznesradar). The 31 Aug file (not a C) reads "Fri Jul 31 16:25:49", the same artefact.
  All July files and 22-30 Jun were re-downloaded for lookback. They reproduce the July output (0 mismatches on 138 bond-days).
- Catalyst cross-check: biznesradar notowania-historyczne/<BOND>[,<page>] (50 rows per page; pages 1-4 for each bond and FPC0931; FPC0231 has 85 rows in all, 28 Feb 2025-25 Nov 2026, one in the window). OHLC+vol are identical on all 95 traded bond-days, and none of the 31 no-trade bond-days has a row. Last-trade dates and closes agree. FPC0931: identical on all 8 traded days.
- GPW Catalyst instrument cards (new lines only): https://gpwcatalyst.pl/o-instrumentach-instrument?nazwa=FPC0931 and ?nazwa=PS1031 (fields: Nazwa emitenta, Data autoryzacji, Data pierwszego notowania, Data wykupu, Rodzaj oprocentowania; the issue size and accrued shown are today's values, not used).
- Re-check of the July output with today's downloads: WIBOR/WIBID (23 C), PRIBOR (23, incl. the 6 Jul fallback), BUBOR (23), EURIBOR (20-30 Jul, 9 C), NBP (27-30 Jul, 4 C; tables too), POLSTR (24 index dates), Catalyst (138 bond-days) are all identical: 577 fields/bond-days, 0 mismatches. There are no source revisions.
- GPWB operational communiques (POST https://gpwbenchmark.pl/ajaxindex.php action=GPWKomunikat&start=ajaxSearch&page=komunikaty-operacyjne&format=html&lang=PL&offset=0&limit=50): two items dated 18 Aug 2026, 08:46 (GPWB-CENTR value of 17 Aug wrong; corrected 2125.63) and 10:32 (CEEplus value of 17 Aug wrong; corrected 2435.92). Equity indices only; nothing on WIBOR, POLSTR/WIRON or bond indices. Nothing else between the 6 Jul items and 21 Oct 2026.
- GPWB error-impact reports (post-window; read only to confirm that nothing was restated). Index: https://gpwbenchmark.pl/raporty-rewizji-danych and /raporty-z-rewizji-danych (Q1-Q3 2026; link set unchanged vs the July run). The Q3 PDFs re-downloaded today are byte-identical to the July run's copies.
  - WIBOR Q3 (PDF 21 Oct 2026, covers 2 Jan-30 Sep): fixings are never re-set; 38 Q3 WIBOR fixings would have differed (ON 33, 1M 3, 3M 1, 1Y 1), no dates.
  - WIRON Q3 (21 Oct): August index date 3 Aug 2026 (0.010-0.020pp, "Korekta danych"); also 2, 3, 9 Jul and 10 Sep. History not revised.
  - POLSTR Q3 (21 Oct): no August date (only 20 Feb, 26 Feb, 10 Sep); history not revised.
  - The stored values are the published ones.

## Access
- Plain curl with the default UA worked everywhere (gpwbenchmark incl. POST, erste -L, bundesbank, cnb, mnb, nbp, gpwcatalyst POST + files + instrument cards, biznesradar at 0.5 s spacing). There were no errors and no retries.
- Tip: the parse_erste regex needs `(\d[.,]\d+|#N/A Stale)` for the fixing cell (169690 broke the July version).

## Holidays (what the data show)
- No Polish holiday in August (15 Aug = Saturday): GPWB WIBOR/WIBID and POLSTR/WIRON, NBP table, Catalyst session and Erste issue exist for every weekday 31 Jul-31 Aug.
- HU: no BUBOR row on Thu 20 Aug (St Stephen's Day) or Fri 21 Aug (bridge holiday); BUBOR row on Sat 8 Aug (swapped working day).
  by_date['2026-08-20'].bubor and by_date['2026-08-21'].bubor = 19 Aug fixing (5.54/5.49/5.36), bubor.date = 2026-08-19; src strings:
  "(no fixing on 2026-08-20, HU holiday St Stephen's Day; values = 2026-08-19 fixing)" and "(no fixing on 2026-08-21, HU bridge holiday after St Stephen's Day; values = 2026-08-19 fixing)".
  GPWB, NBP 161/A and 162/A, EURIBOR, PRIBOR, Catalyst all exist on 20 and 21 Aug.
  Erste: the HU 10Y spread row ("Wegry") reads 0 in 169682 (C=20 Aug, chg -227) and 169684 (C=21 Aug, chg -228); back to 232 (+5) in 169688 (C=24 Aug). HUFPLN spot snapshot is updated daily (1.1749, 1.1723, 1.1768).
- CZ: no holiday in August; no PRIBOR fallback.
- US/UK/TARGET: no holiday on any C (UK Summer bank holiday Mon 31 Aug is not a C; all sources have a 31 Aug row anyway).

## Erste Codziennik flags (C+1 cross-check)
- Chain check (erste_chain.txt, 672 checks): from issue to issue, IRS/FRA/bond/US/EZ/CDS/spread value minus change = previous value within 1bp, except:
  - 169671 (17 Aug, C=14 Aug): PL-Bund 10Y spread 268 (-5) IDENTICAL to 169669 (C=13 Aug). 169674 (271, +5) implies 266 for 14 Aug (2bp break). Stale spread row.
  - Identical consecutive rows with non-zero change but chain OK: US 1L 4.24 (+1) 169671/169674; US 2L 4.29 (-1) 169676/169679; EZ 3L 3.09 (+1) 169684/169688. Minor.
- Block check (erste_extra.txt: zero-change counts and whole-block identity per issue):
  - 169653 (6 Aug, C=5 Aug): PL IRS change 0 on 6/7 tenors (+1 on 1L), levels within 1-2bp of 169650 (C=4 Aug); FRA 0/+1/+2/+3 (3 zeros); US 0 on 4/7, EZ 0 on 4/7. The issue's text: "Podobnie rentownosci polskiego dlugu zanotowaly wczoraj jedynie pomijalne zmiany. Nieco silniej zareagowaly rynkowe stopy IRS i FRA, ktore obnizyly sie o ok. 3-6pb." The 4 Aug table (169650) had IRS -2..-4 and FRA -3..-6. POSSIBLE STALE/MIXED IRS/FRA BLOCK (table may repeat 4 Aug levels, or the text describes the 4 Aug move). 169654 chains to 169653 within 1bp. NOTE FOR CURVE AGENTS: cross-check R=6 Aug PLN IRS/FRA (e.g. PAP) before use.
  - 169690 (27 Aug, C=26 Aug): PL IRS 0 on 5/7, FRA 0 on 6/6, but the text says IRS/FRA "pozostaly wlasciwie niezmienione" and bonds -2..-3bp (table: 2L -3, 5L -1). Consistent; not stale. Fixing cells "#N/A Stale" (above).
  - No PL IRS table identical to the previous issue, none all-zero. No bond-label switch (PS0728/PS0731/DS0436 throughout). CDS 5Y change column is 0 on every issue for every country (levels move 50-52 for PL), as in July.
- 169662 (11 Aug, C=10 Aug): posted 10:40 Warsaw (stamp time20260811104012; LM 08:40:12 GMT; PDF 08:33:54 UTC). Tables headed 10.08.2026 and chain normally; C-dated levels, but not public before the R=11 Aug pre-open report time. Flag for curve agents.
- No stale WIBOR/fixing table (fixing cells missing on 169690 only), none missing, no duplicate issue.

## WIBOR
- Ranges over the 21 C: ON 3.57 (25 Aug)-3.88 (7 Aug), SW 3.77 (10 Aug)-3.84 (12 Aug), 1M 3.78 (24 Aug)-3.84 (6 Aug), 3M 3.81 (3 Aug)-3.85 (11 Aug), 6M 3.83 (10 Aug)-3.85 (24-28 Aug), 1Y 3.82 (10 Aug)-3.86 (3 Aug, 24-28 Aug).
- ON: 3.58-3.67 (31 Jul-6 Aug) -> 3.88 (7 Aug, +23) -> 3.78-3.81 (10-13 Aug) -> 3.66-3.76 (14-24 Aug) -> 3.57 (25 Aug, -15) -> 3.63-3.64 (26-27 Aug) -> 3.77 (28 Aug, +14). In GPWB and Erste. POLSTR 3.709 (7 Aug) peaks alongside. Cause not researched.
- 3M/6M/1Y essentially flat (3.81-3.85 / 3.83-3.85 / 3.82-3.86). 1Y single source.
- No WZ coupon reset falls in August (per the brief), so no averaging window is listed.

## POLSTR publication (d+1 convention on the GPWB calendar, timestamps not verified)
30.07->31.07, 31.07->03.08, 03->04, 04->05, 05->06, 06->07, 07->10, 10->11, 11->12, 12->13, 13->14, 14->17, 17->18, 18->19, 19->20, 20->21, 21->24, 24->25, 25->26, 26->27, 27->28, 28->31 Aug
(the builder uses published_by_convention < R: R=3 Aug's latest usable index is 30 Jul; R=31 Aug's is 27 Aug; the 28 Aug index is not used by any August report).
CI accrual: the multi-day steps are 31.07->03.08, 07->10, 14->17, 21->24 Aug (3d) (and 28->31 Aug outside the stored range). Every step matches POLSTR x days/365 to 0.0001.
Month-end dip: index 31 Jul POLSTR 3.301 / WIRON 2.336 (30 Jul 3.472/3.250; 3 Aug 3.519/3.302), published 3 Aug (first usable by R=4 Aug).
Month-end 31 Aug index 3.154/2.520 is published 1 Sep and is not stored. 28 Aug index 3.653/3.068 (POLSTR high-ish, WIRON low-ish).
Other lows, all in the source: WIRON 2.962 (6 Aug), 3.002 (7 Aug), 3.068 (10, 28 Aug), 3.070 (17 Aug); POLSTR 3.383 (5 Aug), 3.400 (4 Aug), 3.441 (25 Aug). Highs: POLSTR 3.709 (7 Aug), 3.653 (28 Aug), 3.652 (12 Aug); WIRON 3.354 (24 Aug), 3.349 (20 Aug), 3.344 (14 Aug).
WIRON 6M compounded 3.15809 (31 Jul) -> 3.12594 (28 Aug), smooth.

## Other fixings
- EURIBOR 12M: 2.964 (31 Jul) -> 2.884 (6 Aug, low) -> 3.007 (26 Aug, high) -> 2.981 (28 Aug). 3M: 2.484 -> 2.461 (3 Aug, low) -> 2.573 (28 Aug, high). 6M 2.637 (11 Aug)-2.772 (24 Aug); 1M 2.152 (11 Aug)-2.291 (28 Aug). Single source.
- PRIBOR: 3M 3.83-3.85; 6M 3.92 (7, 10 Aug)-3.96 (28 Aug); 1Y 4.07 (31 Jul) -> 4.02 (10 Aug) -> 4.09 (28 Aug). No fallback.
- BUBOR: 5.59/5.55/5.47 (31 Jul) -> 5.54/5.48-5.49/5.36 (14-19 Aug; 20-21 Aug fallback) -> 5.54/5.49/5.37 (24 Aug) -> 5.52/5.48/5.35 (25 Aug) -> 5.43/5.39/5.30-5.31 (26-28 Aug). The 26 Aug step (-9bp) is in the source; cause not researched.
- NBP: EUR 4.2982 (6 Aug)-4.3328 (28 Aug), USD 3.6839 (21 Aug)-3.7468 (4 Aug), CHF 4.5849 (14 Aug)-4.6429 (31 Jul). CHF is single source.
  Repeated mids are coincidences in distinct tables: USD 3.7300 (155/A 12 Aug, 157/A 14 Aug), CHF 4.6080 (150/A 5 Aug, 162/A 21 Aug).

## Catalyst findings
- Units unchanged. turnover_pln = official value (thous.) x 1000. The biznesradar Obrot ratio is 10.00-10.35 (exactly 10.00 for FPC0332 on 26-28 Aug: ex-coupon, accrued 0.00).
- No-trade days (31 bond-days; official #trades=0; close = reference = last trade close):
  - FPC0231 traded only 12 Aug (25 bonds, one trade, 101.62, -2.08). No trade 31 Jul-11 Aug (last 30 Jul, 103.70, 1,870 bonds: 8 C) and 13-28 Aug (last 12 Aug, 101.62, 25: 12 C): 20 bond-days.
  - FPC0733: 7 Aug (last 6 Aug, 82.29, 7), 14 Aug (last 13 Aug, 82.00, 727), 19 Aug (last 18 Aug, 80.65, 29), 25-26 Aug (last 24 Aug, 81.00, 10), 28 Aug (last 27 Aug, 80.95, 80): 6.
  - FPC0332: 31 Jul (last 29 Jul, 95.66, 203), 7 Aug (last 6 Aug, 95.49, 50), 11 Aug (last 10 Aug, 95.35, 380), 25 Aug (last 24 Aug, 95.03, 1,431): 4.
  - FPC0229: 4 Aug (last 3 Aug, 102.20, 16): 1.
  - FPC0630 and FPC0235 traded every C.
- Thin/suspicious (median vol over traded C: 0229 44, 0630 389, 0231 25 (1 day), 0733 59, 0235 4,354, 0332 230):
  - FPC0231: 12 Aug single 25-bond print -2.08, then carried 12 C.
  - FPC0229: single-trade prints 5 Aug +0.50 (8), 6 Aug -0.50 (50), 7 Aug +0.60 (38), 11 Aug 1 bond, 13 Aug 5; heavy 31 Jul 5,975 (~136x), 10 Aug 950, 17 Aug 4,284 in 8 trades (~97x; low 100.29 vs close 101.95, off-market low print), 19 Aug 2,870, 25 Aug 1,480 (+0.50).
  - FPC0630: 31 Jul -0.65 (open/high 90.79 vs close 90.15); 3 Aug range 89.76-91.20 (19 trades); 20 Aug -0.57 (2,469); 21 Aug 5,272 in 28 trades (~14x); 25 Aug +0.55; 26 Aug +0.73 to 91.00 (2,602); 27 Aug -0.84 on 46.
  - FPC0733: 11 Aug -1.50 (63), 13 Aug +1.52 (727, ~12x), 17 Aug -1.34 (92); tiny 3 Aug 4, 6 Aug 7 (open 81.10 vs close 82.29), 21 Aug 5, 24 Aug 10 (the 25-26 Aug carried close rests on it).
  - FPC0235: 101.98 (7 Aug) -> 99.58 (20 Aug; below 100 from 18 Aug) -> 99.84 (28 Aug) on heavy volume: 10 Aug -1.01 (6,100), 12 Aug 13,703, 24 Aug 10,987, 27 Aug 10,024.
  - FPC0332: 94.80-95.50; 12 Aug -0.55 on 15 bonds.
- Coupons: FPC0332 (3.72% current coupon; semiannual 3 Mar/3 Sep; matures 2032-03-03). Accrued 17.79 on 24 Aug (settles 26 Aug; 176/184 x 18.60) -> 0.00 on 25-31 Aug (ex-coupon from 25 Aug; coupon 3 Sep, 18.60 PLN per bond).
  Turnover = vol x price on ex-coupon days (27 Aug single-price 378 x 95.43% = 360.73 thous. exactly). Prices clean (95.03 on 24 Aug, 95.45 on 26 Aug; no coupon-size jump).
  The July notes listed FPC0332 as paying on 3 Mar only; the accrued history shows the semiannual schedule.
  No other FPC coupon or record date in the window (0229/0231/0235: 3 Feb annual; 0630: 5 Jun; 0733: 21 Jul). Their accrued rises monotonically on every C.
- New lines:
  - BGK FPC0931: ISIN PL0000500500, maturity 2031-09-25, floating ("zmienne" on the GPW Catalyst card; Data autoryzacji = Data pierwszego notowania = 2026-08-03). In the daily files from 3 Aug (GPW RR; 3 Aug reference 92.85, no trade); not in the 31 Jul file. Coupon column blank.
    Accrued 12.98 (3 Aug) -> 15.62 (28 Aug): interest period from 25 Mar 2026, implied current-period rate ~3.59% (Act/Act semiannual, the convention that reproduces FPC0332).
    Trades: 4 Aug 750 (5 trades, 92.87-93.00, close 93.00), 5 Aug 500 (92.90), 6 Aug 8,000 (6 trades, 92.95), 12 Aug 40 (92.86), 13 Aug 5 (93.00), 14 Aug 4 (92.94), 19 Aug 9 (92.93), 27 Aug 142 (92.98). biznesradar agrees on all 8.
    Index/margin terms not researched; card issue size (7.73bn) is today's value, not used. Not added to fpc (schema keeps six bonds).
  - Treasury PS1031: PL0000119426, fixed 4.75%, maturity 2031-10-25; first in the 31 Aug file (GPW RR + BS RR; card: first listing 2026-08-31). After the last August I; relevant from the 1 Sep report.
  - Otherwise the BGK/PFR set is unchanged (BGK FPC0229/0231/0235/0328/0332/0342/0427/0630/0631/0733/1140, BGK1127, FPU1130, FWA0931, IWS0645; PFR PFR0330/0627/0827/0927, PF10927). No FWSZ-named line. Treasury: 37 lines in every August C file.

## Gaps
None. Every field for every C has a value.
Holiday fallback is explicit: BUBOR for C=20 and 21 Aug = the 19 Aug fixing (bubor.date and src string). No PRIBOR fallback.
Flags only: Erste R=6 Aug IRS/FRA block possibly stale/mixed; R=17 Aug stale spread row; R=21/24 Aug HU spread 0; R=11 Aug issue posted 10:40; R=27 Aug fixing cells '#N/A Stale'; Catalyst 31 Jul file month-end metadata artefact (content OK); FPC0231 stale for 20 of 21 C.
Single-source fields: WIBOR 1Y, WIBID, NBP CHF, EURIBOR, PRIBOR, BUBOR, POLSTR/WIRON.
