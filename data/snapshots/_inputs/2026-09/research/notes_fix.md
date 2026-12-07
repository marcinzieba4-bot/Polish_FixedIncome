# Working notes: September 2026 fixings (C = 31 Aug; 1, 2, 3, 4, 7, 8, 9, 10, 11, 14, 15, 16, 17, 18, 21, 22, 23, 24, 25, 28, 29 Sep 2026)
All pages fetched 2026-12-07 (12:12-12:20 UTC). Later-published pages were used only to read the rows dated C.
Output: fixings.json (same folder). It has the same schema as 2026-08/research/fixings.json, checked by scripts/verify_schema.py and scripts/schema_paths.py:
- Every record kind (top, by_date[C], wibor, wibor/wibid, euribor, pribor, bubor, nbp_fx, fpc, fpc[traded], fpc[notraded], polstr[d], polstr/*_comp) has exactly the August key set, in the August key order. RESULT PASS.
- Value types are the same and there are no nulls (59 coarse paths = 59; per-leaf type sets identical to August, 116 leaf paths).
- Per-bond normalised paths: 116, identical to the August, July and June files (only-new [], only-template []). FPC0630/FPC0235 traded on every C (as in July/August); the other four have both traded and no-trade records.
- 22 by_date records, 23 POLSTR index dates (28 Aug-29 Sep), 19 notes. The fpc set is the six template bonds (FPC0931 and PS1031 are in the notes only).
Builder: scripts/build_sep.py (-> core.json + checks.txt, all cross-checks; argv: folder, August fixings.json) + scripts/finalize.py (adds notes from scripts/notes_sep.py) + scripts/verify_schema.py.
Parsers (copied from the August run, pylib path and date windows adjusted): scripts/parse_gpwb.py (-> gpwb_parsed.json), erste_list.py (archive -> erste_list.json), parse_erste.py (-> erste_parsed.json; now also accepts the English table labels of 169732), erste_chain.py (-> erste_chain.txt), erste_extra.py (-> erste_extra.txt), cat_official.py (-> cat_parsed.json, cat_official.out), parse_br.py (-> br_parsed.json; now globs every *_N.html, incl. PS1031), parse_bubor.py (-> bubor_parsed.json), peek_isin.py.
xlrd 2.0.1 is in pylib/ (copied from the August run); scripts run under python3 -I. Raw downloads: dl/ (dl/erste_probe = neighbouring Erste ids probed for a missing 25 Sep daily; the 169751 HTML page was discarded).
Run order: parse_gpwb, cat_official, parse_br, erste_list (groups 09-2026,08-2026), parse_erste, erste_chain, erste_extra, parse_bubor, build_sep, finalize, verify_schema.

## Sources and how they were read
- WIBOR: https://gpwbenchmark.pl/dane-opoznione (strip `<!-- -->` comments). HTTP 200 on the first try; byte-identical to the August run's download of 10:59 UTC. Rolling table 2026-01-02..2026-12-03; post-window rows have "-" for ON/SW (ignored, as is the post-window page text).
  Cross-check: Erste Codziennik issued C+1, "Stawki WIBOR" (no 1Y). C -> id:
  31.08->169705 (issue Tue 1 Sep), 01.09->169707, 02->169710, 03->169711, 04->169715 (issue Mon 7 Sep), 07->169718, 08->169719, 09->169721, 10->169723, 11->169726 (issue Mon 14 Sep),
  14->169730, 15->169732, 16->169737, 17->169738, 18->169742 (issue Mon 21 Sep), 21->169747, 22->169749, 23->169750, 24->169753 (STALE, see flags), 25->169755 (issue Mon 28 Sep), 28->169760, 29->169761.
  (169696 = 31 Aug issue, C=28 Aug, chain base; byte-identical to the August run's copy.)
  URL: https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (-L). Archive: SP/dl/erste_archiwum.html (downloaded 27 Nov by the coordinator; regex `<div class="item-box" data-item-group-id="09-2026" data-item-id="(\d+)">`; 22 September items, one per business day 1-30 Sep; the href carries the file-server stamp `timeYYYYMMDDhhmmss`).
  ON/SW/1M/3M/6M match GPWB on 21 of 22 C, and on those issues value minus change = the previous GPWB fixing; the fixing column = NBP(C) on the same 21. Both headers ("Poprzednia sesja na rynku FX"/"Last session in the FX market", "Rynek stopy procentowej"/"Interest rate market") = C on those 21.
  EXCEPTION C=24 Sep: 169753 (R=25 Sep) is headed 23.09.2026 and its WIBOR, fixing column (4.3588/3.8175 = NBP 185/A of 23 Sep) and all rate tables are identical to 169750. No Erste WIBOR check exists for 24 Sep; 169755 (C=25 Sep) chains its WIBOR changes to GPWB 24 Sep.
  File-server stamps are 08:33-08:59 Warsaw on the issue date, EXCEPT 169710 (3 Sep 09:05:25), 169730 (15 Sep 09:01:47), 169737 (17 Sep 09:11:39), 169761 (30 Sep 09:24:52) and 169753 (24 Sep 18:04:10, the evening before). HTTP Last-Modified matches the stamp. PDF CreationDate 06:14-07:05 UTC (169753: 24 Sep 16:00:30 UTC).
  Formats: dd/mm/yyyy with points on 169715, 169718, 169719, 169721, 169723, 169737, 169755; dd.mm.yyyy with commas on the rest. 169732 prints the page-2 tables with English labels. All issues use the 4-page Erste Bank Polska layout; from 14 Sep the files are named dzienny26MMDD.pdf (before: Codziennik_pl_<ms>.pdf).
- POLSTR/WIRON: https://gpwbenchmark.pl/dane_opoznione (rolled one row since the August run: latest complete index date 2026-11-27; the 30 Nov row has no POLSTR/WIRON yet). All 23 index dates 2026-08-28..2026-09-29 are present, one per weekday; the index dates equal the WIBOR fixing dates. 28 Aug is identical to the August file (including published_by_convention 31 Aug).
- EURIBOR: api.statistiken.bundesbank.de/rest/data/BBIG1/D.D0.EUR.MMKT.EURIBOR.M01+M03+M06+M12.BID._Z?format=csv&startPeriod=2026-08-20&endPeriod=2026-10-05 ("Stand vom 04.12.2026 13:49:39"). Every September weekday has a value (31 Aug and 7 Sep included). Weekends = "Kein Wert".
- PRIBOR: CNB year.txt?year=2026 (split on `|`; idx 12/14/18 = 3M/6M/1Y PRIBOR). No row on Mon 28 Sep (St Wenceslas Day); every other weekday 31 Aug-30 Sep has a row; last row 30 Nov.
- BUBOR: https://www.mnb.hu/letoltes/bubor2.xls sheet "2026" (cols 6/9/15; Excel serial dates; Last-Modified 7 Dec 2026 10:12 GMT; latest row 7 Dec). A row on every September weekday; no weekend row in September (2026 weekend rows: 10 Jan, 8 Aug only).
- NBP: https://api.nbp.pl/api/exchangerates/tables/A/2026-08-25/2026-10-02/?format=json. Tables 168/A (31 Aug)..189/A (29 Sep) cover the C dates (173/A = 7 Sep, 188/A = 28 Sep).
- Catalyst PRIMARY: gpwcatalyst.pl/pub/CATALYST/statystyki/statystyki_dzienne/catalyst_YYYYMMDD.xls. Month list: POST year=2026&month=09 to /ajaxindex.php?action=BSDailyStatistics&start=list&format=html&ajax2=1&lang=PL.
  It lists 22 sessions, 1-30 Sep (08: 21 sessions 3-31 Aug; 10: .xls on 1-2 Oct, .xlsx from 5 Oct). September files are .xls with an unchanged layout (sheet "instrumenty": col 2 accrued, 11 close, 12 reference, 14-16 open/low/high, 19 #trades, 20 volume, 21 value thous., 22-23 block) and one GPW RR row per FPC bond. No block or off-session FPC trades. Header date (sheet "statystyka" cell K5) = C in all files.
  HTTP Last-Modified is on C for 21 of 22 C files (16:36-18:11 UTC; latest 3 Sep 18:11:08 UTC = 20:11 Warsaw). EXCEPTION 21 Sep: Last-Modified Tue 22 Sep 17:07:32 GMT (19:07 Warsaw on 22 Sep, 12 min before the 22 Sep file's 17:19:06), internal last-saved Mon 21 Sep 17:34:39 UTC; header 2026.09.21; FPC rows = biznesradar. Content is the 21 Sep session, but the official file may not have been public before R=22 Sep (flag).
  Internal last-saved (`file` command) is on C 16:25-16:27 UTC, except 18 Sep 17:06:46, 21 Sep 17:34:39, 22 Sep 17:07:34 (all on C) and 31 Aug, which reads "Fri Jul 31 16:25:49" (month-end artefact, as 30 Apr, 30 Jun, 31 Jul; header 2026.08.31, Last-Modified 31 Aug 16:42:16 UTC, FPC rows match biznesradar). The 30 Sep file (not a C) reads "Wed Sep 30 16:27:01" (no artefact).
  All August files were re-downloaded (byte-identical to the August run's copies); July 2026 files were copied from that run's same-day downloads for lookback. They reproduce the August output (0 mismatches on 126 bond-days).
- Catalyst cross-check: biznesradar notowania-historyczne/<BOND>[,<page>] (50 rows per page; pages 1-4 for each bond, FPC0931 and PS1031; FPC0231 has 85 rows in all; FPC0931 29 rows from 4 Aug; PS1031 50 rows from 14 Sep, pages 2-4 empty).
  OHLC+vol identical on 103 of 107 traded bond-days; none of the 25 no-trade bond-days has a row. EXCEPTION 17 Sep (biznesradar missing late trades; official used):
  FPC0229 BR 1 bond @101.50 vs official 40 in 2 trades, close 101.69; FPC0630 BR vol 1,396 vs 1,611 (OHLC same); FPC0235 BR 6,605, close 98.75 vs 6,617, close 98.60; FPC0332 BR 81, close/high 95.19 vs 300 in 4 trades, close/high 95.27.
  The official rows are self-consistent (18 Sep reference = official 17 Sep close). FPC0733, FPC0931 and PS1031 agree on 17 Sep.
- GPW Catalyst instrument cards: not needed this month (no new line; the FPC0931/PS1031 cards were read by the August run).
- Re-check of the August output with today's downloads: WIBOR/WIBID (21 C), PRIBOR (21), BUBOR (21, incl. the 20-21 Aug fallback), EURIBOR (20-28 Aug, 7 C), NBP (25-28 Aug, 4 C; tables too), POLSTR (22 index dates), Catalyst (126 bond-days) are all identical: 523 fields/bond-days, 0 mismatches. There are no source revisions.
- GPWB operational communiques (POST https://gpwbenchmark.pl/ajaxindex.php action=GPWKomunikat&start=ajaxSearch&page=komunikaty-operacyjne&format=html&lang=PL&offset=0&limit=50): listing byte-identical to the August run's. Nothing dated between 18 Aug (equity indices) and 21 Oct 2026: no September item on WIBOR, POLSTR/WIRON or bond indices.
- GPWB error-impact reports (post-window; read only to confirm that nothing was restated). Index pages https://gpwbenchmark.pl/raporty-rewizji-danych and /raporty-z-rewizji-danych byte-identical to the August run's (Q1-Q3 2026). Q3 PDFs (21 Oct 2026) byte-identical to the July/August copies.
  - WIBOR Q3: fixings are never re-set; no dates listed.
  - POLSTR Q3: index date 10 Sep 2026 (0.005-0.010pp, "Korekta danych"); also 20 and 26 Feb. History not revised.
  - WIRON Q3: index date 10 Sep 2026 (0.010-0.020pp, "Korekta danych"); also 3 Aug, 2/3/9 Jul and earlier. History not revised.
  - The stored values are the published ones (10 Sep: POLSTR 3.458, WIRON 3.267).

## Access
- Plain curl with the default UA worked everywhere (gpwbenchmark incl. POST, erste -L, bundesbank, cnb, mnb, nbp, gpwcatalyst POST + files, biznesradar at 0.5 s spacing). No errors, no retries.
- Tip: Erste 169732 has English table labels; parse_erste.py now accepts both label sets (`Last session in the FX market`, `Interest rate market`, `WIBOR rates`, `Poland`).
- Tip: map Erste issues to C explicitly by issue date (ERSTE_ISSUE in build_sep.py), not by header: 169753 carries a 23 Sep header and would otherwise shadow 169750.

## Holidays (what the data show)
- No Polish holiday in September: GPWB WIBOR/WIBID and POLSTR/WIRON, NBP table, Catalyst session and Erste issue exist for every weekday 31 Aug-30 Sep.
- CZ: no PRIBOR row on Mon 28 Sep (St Wenceslas Day). by_date['2026-09-28'].pribor = 25 Sep fixing (3.87/4.04/4.29); src string:
  "(no fixing on 2026-09-28, CZ holiday St Wenceslas Day (Czech Statehood Day); values = 2026-09-25 fixing)". GPWB, NBP 188/A, EURIBOR, BUBOR, Catalyst all exist on 28 Sep.
- HU: no holiday in September; bubor.date = C on all 22 C (no fallback).
- UK Summer bank holiday Mon 31 Aug (a C): all stored sources fixed; Erste PL IRS stale on R=1 Sep (below).
- US Labor Day Mon 7 Sep (a C): all stored sources fixed; Erste R=8 Sep US IRS holiday quote (below).

## Erste Codziennik flags (C+1 cross-check)
- Chain check (erste_chain.txt, 706 checks): issue to issue, IRS/FRA/bond/US/EZ/CDS/spread value minus change = previous value within 1bp, except around 169723 and 169753 (whole-block copies, below) and the PL CDS level (change column always 0).
- 169705 (R=1 Sep, C=31 Aug, UK holiday): PL IRS STALE. 2L/3L/4L/10L 4.27/4.36/4.44/4.91 = 28 Aug close (169696) with 0 change; 1L 4.07 (-1), 5L 4.57 (+4), 8L 4.75 (-1).
  Text: IRS curve up ca. 6-7bp on 31 Aug; bonds +8-11bp. Updated in the issue: bonds (PS0728 4.45 +9, PS0731 5.55 +10, DS0436 6.08 +8), FRA (6x9/9x12 +9, 3x9 +5, 6x12 +7, 1x4/3x6 -1), US IRS +0..+4, EZ +3/+4, spread 276 (+3), WIBOR, fixing.
  169707 (R=2 Sep) PL IRS changes +11..+15 are measured from the stale levels (two-day moves). NOTE FOR CURVE AGENTS: null the R=1 Sep PL IRS (precedent R=5 May 2026).
- 169718 (R=8 Sep, C=7 Sep, US Labor Day): US IRS change 0 on 6/7 tenors (+1 on 10L): holiday quote carried from 4 Sep. PL (+1..+4, matches text "1-2bp up") and EZ updated.
- 169719 (R=9 Sep, C=8 Sep): PL IRS 0/0/0/+1/+1/+1/+1, FRA +2/0/-1/-1/0/-2, bonds 2L -8 / 5L +7 / 10L 0; text: IRS/FRA -1-2bp, bonds -3-4bp. Table/text conflict (minor); 169721 chains to these levels within 1bp.
- 169723 (R=11 Sep, C=10 Sep): PL/US/EZ IRS, FRA, bond and CDS/spread tables IDENTICAL to 169721 (C=9 Sep), values and changes, under a 10.09.2026 header: STALE. WIBOR table and FX/fixing block are 10 Sep (correct).
  Text (10 Sep): 2Y +2bp, 5Y/10Y +8-9bp. Implied 10 Sep levels (169726 value - change): PL IRS 4.28/4.53/4.66/4.76/4.84/5.08/5.23; FRA 1x4..6x12 3.88/4.05/4.39/4.55/4.12/4.49; US 4.59/4.72/4.74/4.74/4.75/4.80/4.82; EZ 3.21/3.42/3.45/3.46/3.46/3.50/3.53; PS0728 4.54, PS0731 5.74, DS0436 6.27; spread 278.
- 169753 (archive item 25 Sep; file dzienny260925.pdf; R=25 Sep, C=24 Sep): uploaded 24 Sep 18:04:10 Warsaw (LM 16:04:10 GMT; PDF 16:00:30 UTC); page 1 misdated "24 wrzesnia 2026"; text is new (refers to the 24 Sep Ifo), but ALL tables are identical to 169750 (R=24 Sep) and headed 23.09.2026.
  No Erste table dated 24 Sep exists. Implied 24 Sep levels (169755 value - change): PL IRS 4.54/4.83/4.94/5.00/5.06/5.22/5.35; FRA 4.00/4.33/4.78/4.93/4.41/4.88; US 4.87/5.05/5.07/5.05/5.04/5.05/5.08; EZ 3.40/3.62/3.66/3.66/3.66/3.65/3.67; PS0728 4.88, PS0731 6.01, DS0436 6.37; spread 277.
  Neighbouring ids probed (dl/erste_probe): 169751 HTML page, 169752 weekly tyg260925.pdf (LM 25 Sep 12:00 GMT), 169754/169756 POLSTR information PDFs. No other daily for 25 Sep.
- 169732 (R=16 Sep): English labels on page 2; values normal.
- Posted after 09:00 Warsaw (C-dated values, but not public before a pre-open report time): 169761 (30 Sep 09:24:52), 169737 (17 Sep 09:11:39), 169710 (3 Sep 09:05:25), 169730 (15 Sep 09:01:47). Minor (August precedent: 09:11 not flagged, 10:40 flagged).
- 169726 (R=14 Sep, C=11 Sep): EZ 0 on 5/7, FRA 0 on 3/6, PL 0 on 2/7; text says IRS/FRA changed only slightly: consistent, not stale.
- PL CDS 5Y change column is 0 on every issue (levels 50-56; 51 -> 55 between 169747 and 169749). Bond labels PS0728/PS0731/DS0436 throughout (no label switch). No HU spread zero (no HU holiday).

## WIBOR
- Ranges over the 22 C: ON 3.52 (29 Sep)-3.84 (25 Sep), SW 3.77 (17 Sep)-3.82 (31 Aug), 1M 3.72 (24 Sep)-3.81 (1, 11, 15 Sep), 3M 3.80 (31 Aug, 3-4 Sep)-3.86 (22-23, 25 Sep), 6M 3.85 (31 Aug-1 Sep)-3.91 (29 Sep), 1Y 3.87 (8 Sep)-3.95 (29 Sep).
- ON: 3.76 (31 Aug) -> 3.59-3.61 (8-10 Sep) -> 3.75 (11 Sep, +15) -> 3.72-3.81 (14-24 Sep) -> 3.84 (25 Sep, +9) -> 3.76 (28 Sep) -> 3.52 (29 Sep, -24). In GPWB and Erste. Cause not researched.
- 6M: 3.85 -> 3.86 (2-10 Sep) -> 3.87-3.89 (11-24 Sep) -> 3.90-3.91 (25-29 Sep). 1Y: 3.87-3.90 to 14 Sep, 3.89-3.93 on 15-25 Sep, 3.94-3.95 on 28-29 Sep (single source).
- WZ0330/WZ0930 reset 25 Sep (period 25 Sep 2026-25 Mar 2027). WIBOR 6M fixings: 15: 3.89, 16: 3.89, 17: 3.88, 18: 3.88, 21: 3.89, 22: 3.88, 23: 3.88, 24: 3.89.
  1Y on the same dates: 3.92, 3.93, 3.91, 3.90, 3.93, 3.89, 3.89, 3.93.
  Three-fixing means: 15/16/17 3.8867; 16/17/18, 17/18/21, 18/21/22, 21/22/23, 22/23/24 all 3.8833.
  Precedents: 25 Mar reset used 18/19/20 Mar, 25 May reset used 18/19/20 May (5th-3rd business days before the reset; MoF notice on the 3rd). Analogue for 25 Sep: 18/21/22 Sep = 3.88/3.89/3.88, mean 3.8833. The MoF notice (date/time/rate) is for the facts agents to record.

## POLSTR publication (d+1 convention on the GPWB calendar, timestamps not verified)
28.08->31.08, 31.08->01.09, 01->02, 02->03, 03->04, 04->07, 07->08, 08->09, 09->10, 10->11, 11->14, 14->15, 15->16, 16->17, 17->18, 18->21, 21->22, 22->23, 23->24, 24->25, 25->28, 28->29, 29->30 Sep
(the builder uses published_by_convention < R: R=1 Sep's latest usable index is 28 Aug; R=30 Sep's is 28 Sep; the 29 Sep index is not used by any September report).
CI accrual: the multi-day steps are 28.08->31.08, 04->07, 11->14, 18->21, 25->28 Sep (3d). Every step (27 Aug->1 Oct) matches POLSTR x days/365 to 0.0001.
Month-end dip: index 31 Aug POLSTR 3.154 / WIRON 2.520 (28 Aug 3.653/3.068; 1 Sep 3.619/3.263), published 1 Sep (first usable by R=2 Sep).
Quarter-end: 29 Sep index 3.348/3.234 (POLSTR already low; published 30 Sep, unused); 30 Sep index 3.117/2.582 is after the last C and not stored.
Other lows: WIRON 2.930 (23 Sep), 2.967 (11 Sep), 2.986 (25 Sep), 3.060 (2 Sep); POLSTR 3.455 (8 Sep), 3.458-3.459 (9-10 Sep). Highs: POLSTR 3.650 (16 Sep), 3.631 (15 Sep), 3.625 (25 Sep); WIRON 3.386 (28 Sep), 3.315 (16 Sep), 3.269 (9 Sep).
WIRON 6M compounded 3.12594 (28 Aug) -> 3.10671 (29 Sep), smooth. 10 Sep is listed in the Q3 error-impact reports (POLSTR 0.005-0.010pp, WIRON 0.010-0.020pp); not revised.

## Other fixings
- EURIBOR 12M: 3.003 (31 Aug, low) -> 3.160 (11 Sep) -> 3.312 (14 Sep, +15.2bp; 6M +11.6bp, 3M +1.7bp the same day) -> 3.379 (25 Sep, high) -> 3.362 (29 Sep). 6M 2.770 (31 Aug, 2 Sep)-3.103 (29 Sep). 3M 2.593 (31 Aug)-2.682 (15 Sep). 1M 2.226 (1 Sep)-2.490 (29 Sep). Single source; 14 Sep step in the source, cause not researched.
- PRIBOR: 3M 3.85-3.87; 6M 3.96 (4, 7 Sep)-4.05 (29 Sep); 1Y 4.11 (31 Aug, 4, 7 Sep) -> 4.21 (15 Sep) -> 4.29 (25 Sep) -> 4.30 (29 Sep). 28 Sep = 25 Sep fallback.
- BUBOR: 5.43/5.39/5.33 (31 Aug) -> 5.43-5.44/5.40-5.41/5.34-5.36 (1-10 Sep) -> 5.45-5.47/5.41-5.46/5.38-5.47 (11-21 Sep) -> 5.48/5.47/5.49 (24 Sep) -> 5.50/5.50-5.51/5.51-5.53 (25-29 Sep). No fallback.
- NBP: EUR 4.3100 (7 Sep)-4.3900 (24 Sep), USD 3.7085 (7 Sep)-3.8570 (24 Sep), CHF 4.5768 (11 Sep)-4.6593 (24 Sep). No repeated mids. CHF single source.

## Catalyst findings
- Units unchanged. turnover_pln = official value (thous.) x 1000. biznesradar Obrot ratio 10.00-10.41 (grows with accrued: FPC0235 10.35-10.41, FPC0229/0231 10.29-10.38, FPC0630 10.06-10.08, FPC0733 10.03-10.06; exactly 10.00 for FPC0332 on 31 Aug and 1 Sep, ex-coupon). 17 Sep ratios off because biznesradar misses trades (above).
- No-trade days (25 bond-days; official #trades=0; close = reference = last trade close):
  - FPC0231 (traded 1, 7, 9, 10, 11, 24, 25, 29 Sep): 31 Aug (last 12 Aug, 101.62, 25), 2-4 Sep (last 1 Sep, 101.97, 10), 8 Sep (last 7 Sep, 101.60, 70), 14-23 Sep (last 11 Sep, 100.59, 48: 8 C), 28 Sep (last 25 Sep, 100.50, ONE bond): 14.
  - FPC0733: 3 Sep (last 2 Sep, 80.05, 490), 9-10 Sep (last 8 Sep, 81.48, ONE bond), 18 Sep (last 17 Sep, 80.98, 14), 22-24 Sep (last 21 Sep, 80.68, 3), 28 Sep (last 25 Sep, 80.68, 13): 8.
  - FPC0229: 15 Sep (last 14 Sep, 101.50, 173), 18 Sep (last 17 Sep, 101.69, 40): 2.
  - FPC0332: 11 Sep (last 10 Sep, 94.90, 68): 1.
  - FPC0630 and FPC0235 traded every C.
- Thin/suspicious (median vol over traded C: 0229 31.5, 0630 349, 0231 49.5 (8 days), 0733 43.5, 0235 4,219.5, 0332 126):
  - FPC0229: 102.55 (31 Aug, 3 bonds) -> 100.60 (28-29 Sep). Tiny prints 31 Aug 3, 1 Sep 1 (-0.65), 3 Sep 5, 4 Sep 4, 9 Sep 9, 16 Sep 10, 23 Sep 5; open/high 102.30 vs close 101.91 (7 Sep), 101.56 (8 Sep); heavy 22 Sep 5,508 in 6 trades (~175x), 25 Sep 2,393 in one trade, 24 Sep 963 (low 100.70).
  - FPC0630: 89.33-90.22 to 14 Sep, 88.97-89.30 on 15-24 Sep, 88.89 (25 Sep, 3 bonds), 88.20/88.10 (28-29 Sep). 10 Sep +0.54 (open/high 90.49, low 89.50), 11 Sep -0.73 (1,021), 16 Sep 1,923, 29 Sep 817 (88.00-88.70).
  - FPC0231: 1-146 bonds per traded day; 101.97 (1 Sep) -> 100.59 (11 Sep, carried 8 C) -> 100.30 (24 Sep, low 100.03) -> 100.50 (25 Sep, 1 bond) -> 99.90 (29 Sep, 51).
  - FPC0733: 7 Sep +1.35 to 81.40 (55); 8 Sep one bond 81.48 (carried 9-10 Sep); 15 Sep -1.60 to 79.90 (238); 17 Sep +1.17 to 80.98 on 14 bonds (open 79.90); 21 Sep 3 bonds 80.68 (carried 22-24, 28 Sep; 25 Sep 13 bonds at 80.68); 29 Sep -0.78 to 79.90 on 9 bonds.
  - FPC0235: 99.75 (31 Aug) -> 97.00 (15 Sep) -> 98.60 (17 Sep) -> 96.55 (29 Sep). Heavy 22 Sep 28,055 in 74 trades (~6.6x), 24 Sep 18,428 (-0.59), 18 Sep 12,590 (-0.86), 16 Sep 9,791 (+0.65).
  - FPC0332: 94.90-95.49; 3 Sep 1,097, 4 Sep 2,201 (~17x); 8-10 Sep opens 95.27-95.34 vs closes 94.90-94.91.
- Coupons:
  - FPC0332 (floating, semiannual 3 Mar/3 Sep): ex-coupon 25 Aug-1 Sep (accrued 0.00), coupon 3 Sep (3.72% period, 18.60 PLN). Coupon column 3.72 -> 3.85 from the 3 Sep file; accrued 0.11 (2 Sep) ... 1.17 (10 Sep = 1000 x 3.85%/2 x 11/181) ... 2.98 (29 Sep): 3.85% for 3 Sep 2026-3 Mar 2027. Prices clean (95.43 on 31 Aug, 95.20 on 3 Sep).
  - FPC0931 (BGK floater, not in fpc): coupon 25 Sep. Accrued 17.78 (21 Sep) -> 0.00 (22-23 Sep, ex) -> 0.29 (24 Sep) -> 0.59 (29 Sep; implied new-period rate ~3.56%, +/-0.03 rounding). Coupon column blank.
  - FPC0630 (2.125%, annual 5 Jun): no event; accrued 5.18 -> 6.87. FPC0229/0231 (5.75%), FPC0235 (6.00%) annual 3 Feb; FPC0733 (2.25%) annual 21 Jul: accrued monotonic on every C.
- New lines: none in September (BGK/PFR/Treasury sets identical 31 Aug-30 Sep; no FWSZ-named line).
  - PS1031 (PL0000119426, 4.75%, matures 2031-10-25): in the daily file from 31 Aug (GPW RR + BS RR; reference 97.52, accrued 40.60). No trade 31 Aug-11 Sep. First trade 14 Sep: 95 bonds @96.20 (one trade, GPW RR); 15 Sep 497 @96.00; 16 Sep 400 @96.00-97.30 (close 97.30); 17 Sep 6 @96.30; none 18-25 Sep; 28 Sep 248 @96.00; 29 Sep 5 @96.00. No BS RR trade. biznesradar agrees on all six. Treasury lines 37 -> 38 from 31 Aug.
  - FPC0931 (listed 3 Aug): traded 2 Sep (100 @92.97), 8 Sep (100 @92.98), 16 Sep (16 @93.00), 29 Sep (15 @93.00); biznesradar agrees.
  - BGK/PFR set: FPC0229/0231/0235/0328/0332/0342/0427/0630/0631/0733/0931/1140, BGK1127, FPU1130, FWA0931, IWS0645; PFR0330/0627/0827/0927, PF10927.

## Gaps
None. Every field for every C has a value.
Holiday fallback is explicit: PRIBOR for C=28 Sep = the 25 Sep fixing (src string). No BUBOR fallback (bubor.date = C on all 22 C).
Flags only: Erste R=1 Sep PL IRS stale (UK holiday); R=8 Sep US IRS holiday quote; R=9 Sep table/text conflict; R=11 Sep IRS/FRA/bond/spread block = 9 Sep (stale); R=25 Sep issue uploaded 24 Sep 18:04 with all tables = 23 Sep (no Erste WIBOR/IRS for C=24 Sep);
R=3/15/17/30 Sep issues posted 09:01-09:25; Catalyst 17 Sep biznesradar incomplete (official used); Catalyst 21 Sep file Last-Modified 22 Sep 19:07 Warsaw; Catalyst 31 Aug file month-end metadata artefact (content OK); FPC0231 stale for 14 of 22 C, FPC0733 for 8.
Single-source fields: WIBOR 1Y, WIBID, NBP CHF, EURIBOR, PRIBOR, BUBOR, POLSTR/WIRON (WIBOR also single source for C=24 Sep).
