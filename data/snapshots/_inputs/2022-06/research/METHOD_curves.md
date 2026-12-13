# curves1 METHOD (Jun 2022) - early note for curves2 (work in progress; final details in notes_curves1.md)
- Erste archive: dl/erste_archiwum.html (fetched 10 Dec 2026, 5.2 MB, 200). Group ids format "MM-YYYY": "05-2022" (20 items), "06-2022" (22 items).
  Download https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (curl -L, browser UA; scripts/fetch_erste.sh outdir id...).
  Archive href stamp /regulation_file_server/timeYYYYMMDDhhmmss/... = HTTP Last-Modified + 2h (CEST in June). PDF CreationDate raw +02'00'.
  Ids (pub date dd-mm, archive stamp CEST): May: 26 164269 (09:57), 27 164270 (09:20), 30 164273 (09:05), 31 164276 (09:30).
  Jun: 01 164278 (08:54), 02 164279 (09:20), 03 164282 (08:07), 06 164284 (08:59), 07 164291 (09:15), 08 164294 (08:59), 09 164296 (09:17),
  10 164299 (08:55), 13 164303 (09:21), 14 164320 (09:25), 15 164326 (09:38; daily) + 164327 (11:43, 2-page CPI comment, no tables),
  [no 16 Jun item: holiday], 17 164329 (11:57!), 20 164330 (08:57), 21 164335 (09:12), 22 164338 (09:21), 23 164342 (09:16), 24 164348 (08:58),
  27 164350 (09:07), 28 164358 (08:29), 29 164360 (09:11), 30 164365 (09:03). July group "07-2022" holds 1 Jul onwards (chain end for curves2).
- Layout = 2021 (3 pages, Word 2016): FX "Poprzednia sesja na rynku FX <C>", "Rynek stopy procentowej <C>", bonds DS1023 (2L) / DS0726 (5L) /
  DS0432 (10L) (same 3 lines as Dec 2021), IRS PL/US/EZ 1,2,3,4,5,8,10L (no 7Y), WIBOR O/N,T/N,SW,2W,1M,3M,6M,1Y (no 9M), FRA 1x4,3x6,6x9,9x12,
  3x9,6x12, CDS 5Y USD + "Spread 10L" to Bund. Bid footnote + "Refinitiv, Datastream" present. Header formats dd.mm.yyyy or dd/mm/yyyy.
  Parser: scripts/erste.py (regex, decimal point or comma); chain check scripts/chain.py (level diff vs printed change col).
- ANOMALIES found so far: 164294 (8 Jun daily) is headed 06/06/2022 on both tables, but the rate block is the 7 Jun one (chain-consistent with
  164291 and 164296); its FX block min/max/open/close are a copy of the 6 Jun block (fixing = NBP 7 Jun). 164284 (C 3 Jun): FX fixings are the
  2 Jun NBP fixings (stale). Spread-10L column stale (identical to previous table incl. change col) in 164273 (C 27 May) and 164278 (C 31 May).
  164329 (17 Jun daily, uploaded 11:57) is headed 16/06/2022 (Polish holiday!), EUR fixing 4.6951 = NBP 17 Jun, USD 4.4455 = NBP 15 Jun; its change
  columns do NOT chain from 164326 (14.06): curves2 must investigate (39 mismatches).
- NBP table A via api.nbp.pl/api/exchangerates/tables/A/<from>/<to>/?format=json.
- strefainwestorow.pl 2022: PAP/Bloomberg table slug WITHOUT "-tabela": /wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw
  (every weekday 24 May - 15 Jul 2022 incl. 16 Jun (PL holiday)). "DZIEŃ NA FX/FI": 2 per day (/wiadomosci/YYYYMMDD/dzien-na-fxfi-...), only ONE
  on 21 Jun, 3 on 6 Jul; none on 16 Jun.
  Listing https://strefainwestorow.pl/wiadomosci?page=N (as of 10 Dec 2026): p2503-2506 = 30 Jun, p2524 = 17/20 Jun, p2525-2526 = 15-16 Jun,
  p2557-2560 = 27 May; overall p2480 (15 Jul) .. p2570 (23 May). ~2-3 pages/day. all links: dl/si/list/all_links.txt (copy it).
  Fetch sequentially (scripts/fetch_list.sh from to).

## Update (curves1 DONE; see notes_curves1.md)
- PAP FX/FI benchmarks 2022 (every piece 27 May - 17 Jun): 2Y PS0424 (3 decimals) through the 10 Jun 09:33 piece; from the 10 Jun 16:35 piece the 2Y row
  is OK0724 (history columns relabelled, no footnote); 5Y PS0527; 10Y DS0432. pap_close.bonds keyed by the tickers of the piece used. Last pieces on C
  (pub / quote): 30.05 16:52/16.16, 31.05 16:14/16.03, 01.06 16:20/15.55, 02.06 16:15/15.59, 03.06 15:52/15.39, 06.06 16:30/16.22, 07.06 16:30/16.15,
  08.06 16:30/16.19, 09.06 17:28/17.11, 10.06 16:35/15.55, 13.06 16:28/16.02, 14.06 16:22/15.52, 15.06 16:10/15.44 (C for R 17 Jun),
  17.06 16:23/16.06 (and 10:09 piece "po dniu wolnym": prev col "środa 15.44"). No piece on 16 Jun. Morning pieces may star stale yields ("*notowania z DD.MM").
- Santander bonds DS1023/DS0726/DS0432 (unchanged from Dec 2021).
- PAP table editions: published 06:37-06:58 except 07.06 08:55 (7 EU rows live = after_C, use 1D col) and 16.06 12:04 (PL holiday; live as well:
  its 1D col / 5D cols are shifted; curves2: the 17.06 edition is R 17 Jun's, check its rows vs 16.06 prints and 20.06 1D col). 21.06 at 07:09.
  Holidays seen: UK 2-3 Jun (UK arrays copied), HU 6 Jun (HU array copied), US 30 May (US 1D = 27 May), IE 6 Jun. TR rows are often not refreshed.
  US Treasury par curve: dl/ust/ust2022.csv (home.treasury.gov daily-treasury-rates.csv/2022/all?type=daily_treasury_yield_curve...).
- Erste EUR/PLN vs PAP last quote: one >= 60 pip gap (C 31 May, +123). Late uploads > 24 min flagged (31 May 30, 14 Jun 25, 15 Jun 38 min).
- scripts/build.py (RC list, PREV_ID map, special cases dict) and scripts/schema_check.py are reusable; classify.py prints per edition/row mapping.
