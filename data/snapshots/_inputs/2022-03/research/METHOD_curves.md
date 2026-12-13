# curves1 METHOD (Mar 2022) - note for curves2 (DONE; details in notes_curves1.md)
Folder: SP/agent_mar_curves1 (scripts/ reusable; change the R/C list). All fetches 10 Dec 2026, HTTP 200.

## Santander Bank Polska daily (Codziennik), archived at erste.pl
- Archive: https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum (dl/erste_archiwum.html, 5.2 MB). 2022 group ids use a
  LEADING ZERO: data-item-group-id="02-2022", "03-2022" (not "3-2022"). 20 items in 02-2022, 23 in 03-2022 (every PL business day).
  Item list with upload stamps: erste_index.tsv (group, id, pub date, href, title, size).
- Download: https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (curl -L, browser UA, scripts/get.sh).
  irs_src.url uses the archive href form /regulation_file_server/timeYYYYMMDDhhmmss/download?id=<id>&lang=pl_PL; stamp = Last-Modified + 1h (CET).
- Ids (pub date = R; tables headed C = previous session):
  Feb: 24 163988, 25 164005 (chain base, header 24.02), 28 164013 (seed R, header 25.02)
  Mar: 01 164025, 02 164026, 03 164028, 04 164034, 07 164041, 08 164046, 09 164048, 10 164054, 11 164055, 14 164057, 15 164061,
       16 164066, 17 164068, 18 164070, 21 164074, 22 164079, 23 164080, 24 164082, 25 164083, 28 164090, 29 164096, 30 164100,
       31 164101; April group "04-2022" for the audit/chain end (1 Apr).
- Upload stamps in 2022 are all AFTER 09:00 (09:05-10:12 CET): 2021 rule kept (flag only > 24 min late; 1-24 min recorded in irs_src.upload).
  Part-2 stamps: 16 09:09:19, 17 09:08:52, 18 09:14:08, 21 09:06:25, 22 09:20:25, 23 09:18:24, 24 09:17:36, 25 09:26:15 (flag),
  28 09:24:55 (=24m55s, flag), 29 09:11:53, 30 10:01:43 (flag), 31 09:25:25 (flag).
  NB: 27 Mar is the CET->CEST switch: from 28 Mar stamp = Last-Modified + 2h (check the .hdr).
- Layout identical to 2021 (3 pages, pdftotext -layout): page 2 "Poprzednia sesja na rynku FX dd/mm/yyyy" (EURPLN/USDPLN/EURUSD min, max,
  otwarcie, zamkn., fixing), "Rynek stopy procentowej" bonds DS1023 (2L) / DS0726 (5L) / DS0432 (10L), IRS PL/US/EZ 1,2,3,4,5,8,10L,
  WIBOR O/N,T/N,SW,2W,1M,3M,6M,1Y, FRA 1x4,3x6,6x9,9x12,3x9,6x12, CDS 5Y USD + Spread 10L (Polska row). Footnote bid, "Refinitiv, Datastream".
  HU 10L spread printed as "0 (-496)" in the 25/02 table (Erste misprint, as in 2021; not used).

## PAP/Bloomberg table (pap_table)
- 2021 URL form works for 2022: https://strefainwestorow.pl/wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw (R date in URL).
  Same 13 rows (PL, HU 3Y, CZ, TR, IE, IT, PT, ES, DE, FR, UK, JP, US), cols <R date>/1D/5D/1M/3M/12M, no stamp column, time in
  <time datetime="HH:MM"> (e.g. 01.03.2022 06:40). Footnote "Rentowności dla typowych obligacji, podane za agencją Bloomberg.(PAP Biznes)".
## PAP "DZIEŃ NA FX/FI" (pap_close)
- Listing https://strefainwestorow.pl/wiadomosci?page=N (fetched 10 Dec 2026): p2700 = 15 Mar 2022, p2750 = 15 Feb 2022 (~2.5 pages/day);
  p2690-2735 cover ~10 Mar..17 Feb -> part 2 (15-31 Mar) is roughly p2640-2705. Sequential fetch only.
- Slugs /wiadomosci/YYYYMMDD/dzien-na-fxfi-... (2 per day, ~09:45 and ~16:00-18:00). My dl/si/list/all_links.txt holds all links 17 Feb-21 Mar
  (fxlinks.txt = FX/FI links 24 Feb-16 Mar; dl/si/fx has the pieces of 24 Feb-16 Mar incl. both 15 Mar and 16 Mar pieces - copy them).
- **2022 PAP FX/FI benchmarks (verified in every piece 24 Feb-16 Mar): 2Y PS0424 (3 decimals, sometimes 2), 5Y PS0527, 10Y DS0432.**
  Some MORNING pieces (25 Feb, 28 Feb, 1 Mar) label the 5Y line "PS1026" with PS0527 values (stale label). No "zmiana benchmarku" footnote.
  pap_close.bonds keyed PS0424/PS0527/DS0432. Quote times 15:49-17:45; 8 Mar morning prints "wrz.55" for 9.55 (garbled).
- WARNING for C 15 Mar (curves2 R 16 Mar): both 16 Mar pieces print previous-session columns copied from 1 Mar ("wtorek 16.08" 3.91/4.16/3.99,
  "wtorek 09.41") - the 15 Mar 15:55 quote (PS0424 5.32/PS0527 5.30/DS0432 4.88, EUR/PLN 4.7152, piece 16:19) cannot be confirmed by the next piece.

## Findings to carry into part 2
- PAP table: TR 10Y array [20.9, 20.83, 21.43, 22.68, 18.69, 12.58] frozen in EVERY edition 24 Feb-22 Mar (flag each R). HU arrays of the 15.03 and
  16.03 editions are copies of the 14.03 edition (15 Mar = HU holiday; 16 Mar edition C=15 Mar holiday carry is legitimate). JP arrays 18.03 -> 21.03 copied.
  17.03 edition published 07:44 (late vs usual 06:34-06:54). No holidays in window, so EU vs live mapping is not separable by consistency; US/JP live
  (current col != next 1D; 1D = 5D col 5 weekdays later), except after 13 Mar US DST the 21.03 edition's 5D col = 11.03 close (not 14.03).
  US d1 vs US Treasury par curve: 0-3bp every C (dl/ust/ust2022.csv, full 2022).
- Erste: Poland CDS 5Y 80 (change 0) frozen in every table 28/02-15/03 (also 45 frozen 23/02-25/02; HU 100 frozen from 03.03). Flagged stale each R.
  Check whether it ever moves in 16-31 Mar dailies. Spread change column inconsistent in the 24/02 and 25/02 tables only; chain clean 28/02-15/03.
- Erste EUR/PLN close vs last PAP quote: often 60-240 pips apart in this volatile month (flag >= 60 pips).
- Every Erste fixing = NBP table A of C (NBP API; dl/nbp eur/usd 23 Feb-16 Mar).
- Scripts: get.sh, erste.py (DIR OUT), chain.py, paptab.py, xcheck.py, fxparse.py, build.py (RC list + hardcoded seed/HU bits), schema_check.py.
