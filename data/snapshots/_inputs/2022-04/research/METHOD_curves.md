# curves1 METHOD (Apr 2022) - early note for curves2 (work in progress; fetched 10 Dec 2026)
- Erste archive: dl/erste_archiwum.html (https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum, 200, 5.2 MB). Group-id format is
  "MM-2022" with leading zero ("03-2022" 23 items, "04-2022" 21 items). Parsed list: archive_list_mar_apr_2022.tsv (scripts/archlist.py).
  Item ids (pub date dd-mm, archive upload stamp Warsaw local):
  Mar: 28 164090 (09:24:55), 29 164096 (09:11:53), 30 164100 (10:01:43), 31 164101 (09:25:25)
  Apr: 01 164116 (09:30:18), 04 164122 (09:18:58), 05 164127 (09:21:42), 06 164129 (09:17:46), 07 164132 (09:20:20), 08 164139 (09:05:00),
       11 164141 (09:15:29), 12 164145 (09:07:50), 13 164147 (09:16:55), 14 164150 (09:11:14), 15 164157 (09:17:41; Good Friday, Polish
       holiday, but a daily was issued: header table = 14.04), 19 164161 (09:41:47), 20 164168 (09:21:38), 21 164169 (09:18:31),
       22 164172 (09:10:43) AND 22 164174 (17:23:42, second item same day "Wzrost gospodarczy i inflacja jeszcze wyżej": check what it is;
       probably a special/other report, not the daily), 25 164175 (09:13:43), 26 164181 (09:26:23), 27 164189 (09:28:26),
       28 164192 (09:14:19), 29 164198 (08:40:38). May: 04 164204, 05 164206.
- Upload stamp: href /regulation_file_server/timeYYYYMMDDhhmmss/download?id=... = HTTP Last-Modified + 2h in CEST (= Warsaw local time;
  in Dec 2021 it was +1h CET). Download https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (scripts/fetch_erste.sh).
  Late-upload rule used (2021 precedent): flag when > 24 min after 09:00; 1-24 min recorded in irs_src.upload only.
- Layout identical to 2021 (Word 2016, 3 pages, pdftotext -layout): FX "Poprzednia sesja na rynku FX <C>", "Rynek stopy procentowej <C>";
  bonds STILL DS1023 (2L) / DS0726 (5L) / DS0432 (10L) in Mar/Apr 2022 (no change vs Dec 2021); IRS PL/US/EZ 1,2,3,4,5,8,10L (no 7Y);
  WIBOR O/N,T/N,SW,2W,1M,3M,6M,1Y; FRA 1x4,3x6,6x9,9x12,3x9,6x12; CDS 5Y USD + spread 10L to Bund (Polska/Węgry rows). Bid footnote
  and "Źródło: Refinitiv, Datastream" unchanged.
- strefainwestorow.pl PAP/Bloomberg table: 2021-style slug WITHOUT "-tabela" works in 2022:
  https://strefainwestorow.pl/wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw (the "-tabela" form gives 404). Same rows
  PL, HU(3Y), CZ, TR, IE, IT, PT, ES, DE, FR, UK, JP, US; cols R/1D/5D/1M/3M/12M; NO stamp column. Article time in datetime="HH:MM"
  (e.g. 01.04 06:44). An edition exists for 15 Apr 2022 (Good Friday) too. Tables 17 Mar - 22 Apr fetched in my dl/si/tab.
- Listing https://strefainwestorow.pl/wiadomosci?page=N (fetched 10 Dec 2026; shifts by a few pages per day): p2640 = 15/14 Apr,
  p2651 = 8-11 Apr, p2664 = 1-4 Apr, p2670 = 30/31 Mar, p2677 = 28 Mar. So 19-29 Apr should be ~p2600-2640. Fetch sequentially
  (occasional empty responses: retry). My dl/si/list/all_links.txt = all links 25 Mar - 15 Apr.
- PAP "DZIEŃ NA FX/FI": 2 pieces per day on strefainwestorow (/wiadomosci/YYYYMMDD/dzien-na-fxfi-...). **April 2022 PAP benchmarks in the
  quote table: 2Y PS0424, 5Y PS0527, 10Y DS0432** (verified in every piece 29 Mar - 14 Apr; 2 decimals). Quote table cols: current
  ("<weekday> HH.MM"), same-day morning, previous session close quote. pap_close.bonds keyed PS0424/PS0527/DS0432.
- DONE (curves1, see notes_curves1.md + scripts/; build.py and schema_check.py reusable: edit the RC list / fetch ids). Findings for curves2:
  * PAP table TR 10Y row frozen [20.9, 20.83, 21.43, 22.68, 18.69, 12.58] in EVERY edition 17 Mar - 22 Apr (flag each R).
  * 14 Apr edition: JP/US 1D+5D cols repeat 13 Apr. 19 Apr edition: HU rows = exact copy of the 15 Apr edition (Easter); PL row of 19 Apr has current=1D
    (6.22/6.50/5.96, = 15 Apr edition current): check which date the 19 Apr current col represents (C for R 19 Apr is 14 Apr; the 15 Apr edition, published
    15 Apr 06:38, also lies in your window 14-18 Apr -> alternate-edition key pap_table_0415_edition per the 2021-12 R 27 Dec precedent?). 22 Apr JP 2Y copy.
  * Santander daily R 1 Apr: CDS/spread block = exact copy of the previous one (STALE flag, kept as published, 2026 Mar precedent).
  * Santander 15 Apr (Good Friday) daily exists (id 164157, tables headed 14.04, upload 09:17:41) - relevant for R 19 Apr (C 14 Apr).
  * Erste EUR/PLN close vs PAP last quote >= 60 pips on 6 of 11 C (flag rule as Dec 2021). PAP close early-piece rule (quotes < 16:00 and >= 5bp vs BBG).
  * NBP published a fixing on 15 Apr 2022 (074/A); US Treasury CSV: dl/ust/ust2022.csv.
