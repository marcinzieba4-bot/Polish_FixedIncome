# curves1 METHOD (Feb 2022) - note for curves2 (curves1 DONE 10 Dec 2026: see notes_curves1.md, scripts/build.py, schema_check.py)
Shared files you may copy (read-only): /tmp/claude-0/s/792411463440/scratchpad/agent_feb_curves1/erste_items_2022.txt (Dec 2021-Mar 2022 archive items:
group, id, pub date, href with time stamp, title), dl/si/list/all_links.txt (strefainwestorow links 21 Jan-18 Feb 2022), scripts/ (fetch_erste.sh, fetch_list.sh,
erste.py etc. as they get written).

## Santander Bank Polska daily (Codziennik), archived at erste.pl
- Archive https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum (5.2 MB, 200). Groups spelled "01-2022", "02-2022" (MM-YYYY with leading zero);
  01-2022 = 19 items, 02-2022 = 20 items (1-28 Feb, every Polish business day). Parse: div.item-box data-item-group-id / data-item-id, href
  /regulation_file_server/timeYYYYMMDDhhmmss/download?id=<id>&lang=pl_PL (stamp = HTTP Last-Modified + 1h = CET), span date dd-mm-yyyy.
- Ids (pub date -> id, upload CET):
  Jan: 26 163891 (09:41), 27 163892 (09:48), 28 163893 (09:34), 31 163901 (09:15)
  Feb: 01 163910 (09:34), 02 163911 (09:02), 03 163919 (09:13), 04 163921 (09:21), 07 163924 (09:15), 08 163929 (09:09), 09 163931 (09:14),
       10 163934 (09:17), 11 163935 (09:28), 14 163939 (09:31), 15 163944 (09:15), 16 163946 (09:23), 17 163948 (09:25), 18 163953 (09:08),
       21 163957 (09:15), 22 163963 (09:17), 23 163965 (09:16), 24 163988 (09:18), 25 164005 (09:20), 28 164013 (09:30)
  Mar: see erste_items_2022.txt (1 Mar for curves2's chain end).
- Download https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (curl -L, browser UA). ALL 2022 uploads are after 09:00 (09:02-09:48):
  Dec 2021 rule = flag when > 24 min late, record 1-24 min in irs_src.upload only.
- Layout unchanged from 2021 (3 pages; 2 Feb has 4): page-2 "Poprzednia sesja na rynku FX <C>" + "Rynek stopy procentowej <C>", bonds DS1023 (2L) /
  DS0726 (5L) / DS0432 (10L) (still in Feb 2022), IRS PL/US/EZ 1,2,3,4,5,8,10L, WIBOR O/N,T/N,SW,2W,1M,3M,6M,1Y, FRA 1x4..6x12, CDS 5Y USD + Spread 10L.
  Footnote bid + "Źródło: Refinitiv, Datastream" present. pdftotext -layout works; header dates dd/mm/yyyy in the Feb issues checked so far.

## strefainwestorow.pl (PAP Biznes)
- PAP/Bloomberg table: https://strefainwestorow.pl/wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw (no "-tabela"), 200 for 20220201.
- FX/FI: /wiadomosci/YYYYMMDD/dzien-na-fxfi-... (2 per day in the listing). Slugs are in all_links.txt (grep fxfi).
- Listing https://strefainwestorow.pl/wiadomosci?page=N (as of 10 Dec 2026; drifts ~+1 page per few days): p2730 = 25-28 Feb, p2745 = 17-18 Feb,
  p2749-2752 = 15 Feb, p2752-2754 = 14 Feb, p2754-2756 = 11 Feb, p2766 = 4-7 Feb, p2776-2778 = 31 Jan, p2778-2780 = 28 Jan, p2600 = 9 May 2022.
  ~3.3 pages per business day, so 18-28 Feb ~ p2715-2746 (curves2: fetch ~2705-2748).
- Fetch strictly sequentially with --max-time 40 and a short sleep (one proxy reset seen at ~4 pages/s).

## KEY FINDINGS so far (curves1, 10 Dec 2026)
- **PAP FX/FI 2Y benchmark rolled DS1023 -> PS0424 on 27 Jan 2022** (first PS0424 piece 27 Jan 10:12; the 27 Jan 16:32 piece stars the 26 Jan 15.46
  value 3,134* "*Notowania dla benchmarku DS1023"). 5Y PS1026 and 10Y DS0432 unchanged through 15 Feb. pap_close.bonds keys = PS0424/PS1026/DS0432.
  Mislabel trap: the MORNING pieces of 31 Jan (09:48) and 1 Feb (09:42) still print the label "DS1023" but the values are PS0424's (prev cols 3,39 / 3,61
  = PS0424 3,392 / 3,61 of the previous afternoon; Erste DS1023 was 3.49/3.70). PS0424 quoted to 3 decimals in most pieces, 2 in some morning pieces.
  Footnotes: parse any non-numeric line inside the quote table (e.g. "*Notowania dla benchmarku ...") and values with a trailing "*".
- Santander still uses DS1023 (2L) / DS0726 (5L) / DS0432 (10L) in Feb 2022.
- Santander spread column stale in the table headed 01/02/2022 (daily of 2 Feb): PL 410/+1, HU 495/-5, IT 135/-4, IE 50/-2 = copies of the 31/01 table
  (BBG PL10Y-DE10Y 403) -> pl_bund_10y = null + flag (2021 Feb/Mar stale-CDS precedent). Table 03/02/2022: PL spread 385 matches BBG 385 but its change
  column (-13) does not match the 02/02 level 402 (note only).
- PAP/Bloomberg table 11 Feb 2022 edition (JP holiday): JP and US rows are laid out like EU rows (current = 10 Feb close, 1D = 9 Feb, 5D = 3 Feb; US current
  1.58/1.95/2.03 vs UST 1.61/1.96/2.03); all other editions JP/US live (current = R, 1D = C close). TR 10Y array frozen from the 15 Feb edition on
  ([20.9, 20.83, 21.43, ...] identical 15->16->17->18->21->22 Feb) and TR 5Y 17->18 Feb copy: curves2 should flag these.
- US Treasury par curve 2022: https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/2022/all?type=daily_treasury_yield_curve&field_tdr_date_value=2022&page&_format=csv
- NBP API: https://api.nbp.pl/api/exchangerates/rates/a/eur/2022-01-26/2022-02-16/?format=json (Erste fixing = NBP table A of C, all equal so far).
