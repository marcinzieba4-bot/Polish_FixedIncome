# Working notes: May 2021 curves (session M05; agent "curves")
Output: curves.json in this folder, keyed by R (21 R: entry seed 2021-04-30 + the 20 May reports). Same per-R schema and key order as the 2026
curves_pap files: C, irs, fra, cds5y, pl_bund_10y, eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src, irs_gap_note, [flags], pap_table, pap_close.
**`pap_table` = null in every R** (cross-country table built by agent "xc"; the coordinator merges it). No alt-edition key.

**Schema check (schema_check.log): 0 errors.** scripts/schema_check.py compares every path (strict key order of every dict, leaf types) against all
2026-01..11 curves_pap_*.json (pap_table excluded). All null leaves have 2026 precedents (cds5y/pl_bund_10y null, eurpln_close null, session
min/max/open/close null, fx_header_date null). Deviations (2021-specific, by design):
- `pap_table` is null (template: dict).
- `pap_close.bonds` is keyed by the 2021 benchmark tickers **OK0423 / DS0726 / DS1030** (values = y2/y5/y10) instead of OK0128/PS0131/DS1035, which
  did not exist in 2021 (Feb 2026 precedent: bonds carry the quoted benchmark values).
- `irs_src.publisher` carries the label wording to use: "Santander Bank Polska Codziennik of D Mon 2021, archived at erste.pl" (never "Erste").
  `irs_src.side_note` names the 2021 vendor "Refinitiv, Datastream" (2026: LSEG). The irs_src key set itself is unchanged.
- Downstream (build_specs): the 2026 src_label text "LSEG ... Erste Bank Polska Codziennik" must become "Refinitiv end-of-day interbank bid rates in
  the Santander Bank Polska Codziennik of D Mon 2021, archived at erste.pl"; build_specs also expects pt = v['pap_table'] to be a dict (merge xc first).

## A. Santander Bank Polska Codziennik (archived at erste.pl) - main values
Access: archive list SP/dl/erste_archiwum.html (groups 04-2021, 05-2021, 06-2021); ids via scripts/ids.py -> dl/ids.tsv; PDFs fetched 8 Dec 2026
with `curl -L` + browser UA from https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (all HTTP 200, PDF), pdftotext -layout
(dl/erste/*.pdf/.txt/.hdr). One Polish daily per Polish business day; 28 Apr also has an English edition (not used). Every PDF: Author "Santander Bank
Polska", Producer "Microsoft Word 2016", 3 pages (7 May: 4). The URL `time` stamp = HTTP Last-Modified + 2 h (CEST), asserted for all 21.

**Form in 2021 (page 2, identical in all 23 dailies 29 Apr - 1 Jun):**
- "Stawki IRS na rynku międzybankowym**": tenors **1L, 2L, 3L, 4L, 5L, 8L, 10L** for PL / US / EZ, level % + change (pb). **No 7Y** -> irs "7" = null
  (irs_gap_note), eur_irs/usd_irs keys 1,2,3,4,5,8,10 as in 2026.
- "Stawki FRA (na rynku międzybankowym)**": 1x4, 3x6, 6x9, 9x12, 3x9, 6x12 (same six as 2026).
- Footnote "**Informacje odnoszą się do stawek kupna na rynku międzybankowym na koniec dnia" = **bid**, interbank, end of day; source line
  "Źródło: Refinitiv, Datastream" (asserted in every daily).
- "Miary ryzyka fiskalnego": CDS 5Y USD and "Spread 10L*" (10Y govt vs Bund) for PL, FR, HU, ES, IT, PT, IE (DE CDS only).
- "Poprzednia sesja na rynku FX <date>": EUR/PLN, USD/PLN, EUR/USD min/max/otwarcie/zamkn./fixing. Every fixing = NBP table A of the header date
  (checked against api.nbp.pl 081/A-104/A); the 03.05 block carries the 30 Apr fixing 083/A 4.5654.
- Bond table "Obligacje na rynku międzybankowym": labels WS0922 (2L), DS0725 (5L), DS1030 (10L) in every daily. NOT used. The labels are stale:
  the 5L figure tracks DS0726 (e.g. 29.04: 0.95 vs BondSpot fixing DS0726 0.93, DS0725 0.73), the 2L figure matches no single bond.
- Header date formats: dd/mm/yyyy (decimal points) and dd.mm.yyyy (decimal commas) alternate; both parsed.

**Headers vs C:** the rate and FX headers equal C in every R daily except **R 4 May (headed 03.05.2021)** (asserted in build.py).

**Chain / stale checks (stale.log, riskstale.log):** level(prev print) + change = level within +-1bp for every PL/US/EZ IRS and FRA in every
consecutive pair, except the 03.05 print (see R 4 May). No identical (reprinted) IRS/FRA/FX table. The **10Y spread column of every Friday table
(07.05, 14.05, 21.05, 28.05) is an exact reprint of the Thursday column** (all 7 countries, values and change columns): pl_bund_10y = null for R 10, 17,
24, 31 May (printed value in the flag). CDS 5Y PL is 37 (change 0) in every table 28 Apr - 26 May, then 46 (+10) on 27.05 and 47 (change 0) on 28.05:
kept as printed, flagged on R 28 and 31 May.

**R 4 May (C 30 Apr; 3 May Constitution Day + UK bank holiday).** The 4 May daily heads everything 03.05.2021. Bond changes are 0 but the PL IRS/FRA
change columns are not, and they are not changes vs the 29.04 print (gaps up to 4bp on FRA), so they are measured from an unprinted 30.04 level.
irs/fra/eur_irs/usd_irs = **DERIVED 30 Apr levels = 03.05 level - change** (+-1bp), the Nov 2026 R 12 Nov method. Cross-check with another bank daily
of R morning: **Bank Millennium daily of 4 May 2021** (https://www.bankmillennium.pl/documents/10184/29822798/daily210504.pdf, PDF CreationDate
2021-05-04 06:29 UTC; "Zamknięcia dnia poprzedniego godz. 16.30", source Refinitiv): IRS PLN 2Y 0.64 / 5Y 1.45 / 10Y 1.99 vs derived 0.64 / 1.44 / 1.98;
it has only 2/5/10Y IRS and no FRA, so it is a cross-check only. cds5y, pl_bund_10y = null (03.05 risk block cannot be dated to 30 Apr);
eurpln_close and session min/max/open/close = null (3 May offshore session), fixing 4.5654 kept (30 Apr NBP); fx_header_date null.
No other weekday holiday table: 13 May (Ascension) and 24 May (Whit Monday) tables are fresh and headed C (noted in flags R 14 and R 25 May).

**Upload / creation (Warsaw URL stamp; PDF CreationDate UTC):**
- 2021-04-30 C 2021-04-29 id 162507 | 2021-04-30 08:47:56 | created 2021-04-30T06:44:52Z | hdr 29/04/2021
- 2021-05-04 C 2021-04-30 id 162518 | 2021-05-04 09:34:09 | created 2021-05-04T06:57:49Z | hdr 03.05.2021
- 2021-05-05 C 2021-05-04 id 162520 | 2021-05-05 09:12:18 | created 2021-05-05T06:49:43Z | hdr 04/05/2021
- 2021-05-06 C 2021-05-05 id 162522 | 2021-05-06 08:48:40 | created 2021-05-06T06:14:55Z | hdr 05/05/2021
- 2021-05-07 C 2021-05-06 id 162547 | 2021-05-07 09:50:03 | created 2021-05-07T07:29:35Z | hdr 06/05/2021
- 2021-05-10 C 2021-05-07 id 162559 | 2021-05-10 08:50:38 | created 2021-05-10T06:26:44Z | hdr 07.05.2021
- 2021-05-11 C 2021-05-10 id 162568 | 2021-05-11 09:07:37 | created 2021-05-11T06:50:57Z | hdr 10.05.2021
- 2021-05-12 C 2021-05-11 id 162586 | 2021-05-12 09:11:16 | created 2021-05-12T06:36:19Z | hdr 11.05.2021
- 2021-05-13 C 2021-05-12 id 162630 | 2021-05-13 09:06:47 | created 2021-05-13T06:45:31Z | hdr 12.05.2021
- 2021-05-14 C 2021-05-13 id 162631 | 2021-05-14 09:21:14 | created 2021-05-14T06:39:56Z | hdr 13.05.2021
- 2021-05-17 C 2021-05-14 id 162636 | 2021-05-17 08:49:36 | created 2021-05-17T06:45:49Z | hdr 14.05.2021
- 2021-05-18 C 2021-05-17 id 162672 | 2021-05-18 08:41:50 | created 2021-05-18T06:39:30Z | hdr 17.05.2021
- 2021-05-19 C 2021-05-18 id 162777 | 2021-05-19 09:06:13 | created 2021-05-19T07:03:47Z | hdr 18/05/2021
- 2021-05-20 C 2021-05-19 id 162838 | 2021-05-20 08:44:20 | created 2021-05-20T06:41:46Z | hdr 19/05/2021
- 2021-05-21 C 2021-05-20 id 162884 | 2021-05-21 08:47:33 | created 2021-05-21T06:45:44Z | hdr 20/05/2021
- 2021-05-24 C 2021-05-21 id 162889 | 2021-05-24 09:09:13 | created 2021-05-24T06:30:06Z | hdr 21/05/2021
- 2021-05-25 C 2021-05-24 id 162914 | 2021-05-25 09:14:21 | created 2021-05-25T07:12:27Z | hdr 24/05/2021
- 2021-05-26 C 2021-05-25 id 162963 | 2021-05-26 09:32:51 | created 2021-05-26T07:03:09Z | hdr 25/05/2021
- 2021-05-27 C 2021-05-26 id 162964 | 2021-05-27 09:04:23 | created 2021-05-27T06:51:19Z | hdr 26/05/2021
- 2021-05-28 C 2021-05-27 id 162988 | 2021-05-28 09:00:12 | created 2021-05-28T06:19:13Z | hdr 27/05/2021
- 2021-05-31 C 2021-05-28 id 162990 | 2021-05-31 09:15:34 | created 2021-05-31T07:13:54Z | hdr 28.05.2021
Uploads after 09:00 by >= 25 min are flagged (R 4 May 09:34, R 7 May 09:50, R 26 May 09:32); the others (09:00-09:21) are recorded in
irs_src.upload only (2026 Sep/Nov practice). Every PDF was created before 09:30 Warsaw.

## B. PAP Biznes "DZIEŃ NA FX/FI" (pap_close)
The 2021 equivalent exists under the same name on strefainwestorow.pl: /wiadomosci/YYYYMMDD/dzien-na-fxfi-<slug>. Slugs came from the listing pages
https://strefainwestorow.pl/wiadomosci?page=N (8 Dec 2026: p3000 = 15 Sep 2021, p3200 = 27 May, p3240 = 10 May, p3300 = 7 Apr 2021; May 2021 ~ p3185-3285).
Listing pages were fetched by several M05 agents; scripts/harvest.sh collects the links from all of them (dl/si/all_links.txt, data only). 45 FX/FI
pieces 29 Apr - 1 Jun fetched (dl/si/fx; resets/timeouts retried, all 200). Parsed by scripts/fxparse.py -> fx_raw.json (quote table + time).
- Two pieces per C (morning ~09:30-10:15, afternoon 16:01-18:38); 29 Apr and 4 May have one (afternoon); 27 May has three (13:34 without a table).
- Quote table: EUR/PLN, USD/PLN, CHF/PLN, EUR/USD and **OK0423, DS0726, DS1030** in every piece (2- or 3-column variants). No "*zmiana benchmarku".
  "*Dane z 26 maja" (27 May 09:26) and "*dane z 28 maja" (31 May 09:36) mark morning cells that repeat the previous day; not used.
- pap_close = the last piece on C with a quote table; quote_time = its first column. Asserted: the next piece's column for C's weekday holds identical
  EUR/PLN, USD/PLN, OK0423, DS0726, DS1030 (build.py). y2 = OK0423, y5 = DS0726, y10 = DS1030. Quote times 15:34-18:27 (5 May 18:27 after the MPC).
- **R 4 May (C 30 Apr): no afternoon quotes.** The 16:06 piece repeats the 09:30 morning table (the 4 May 16:01 piece confirms "piątek 9.30"). Kept as
  published and flagged; C-dated alternatives in the note/flag: BondSpot fixing 30 Apr OK0423 0.08 / DS0726 0.92 / DS1030 1.69 (SP/raw/bondspot_20210430.json);
  Millennium 16:30 EUR/PLN 4.5610, USD/PLN 3.7722.
- PAP vs Santander (pap_vs_santander.log): DS1030 within 0-4bp; EUR/PLN gaps up to 69 pips (PAP ~16:00 vs Santander end-of-day bid). Gaps >= 60 pips
  flagged (R 7, 10, 21 May), as Sep R 29 / Nov R 5.
- BondSpot fixing (SP/raw/bondspot_*.json, read only) used only to identify bonds (DS0726 vs DS0725, PS1026) and for the R 4 May alternative.

## Flags (by R)
- R 4 May: derived 30 Apr IRS/FRA/EUR/USD IRS; cds5y/pl_bund_10y/eurpln_close/session null; upload 09:34; pap_close = 09:30 quotes.
- R 7 May: upload 09:50; EUR/PLN 67 pips vs PAP. R 10 May: Friday spread reprint (null); EUR/PLN 69 pips. R 14 May: Ascension note.
- R 17, 24, 31 May: Friday spread reprint (null). R 21 May: EUR/PLN 68 pips. R 25 May: Whit Monday note. R 26 May: upload 09:32.
- R 28 May: CDS 46 (+10) after weeks of 37. R 31 May: CDS 47 with change 0.

## Gaps
- IRS 7Y never available (null). No independent full 30 Apr IRS/FRA close (derived + Millennium 2/5/10Y cross-check only).
- pl_bund_10y null for R 4, 10, 17, 24, 31 May (Friday-close spreads could be rebuilt from DS1030 minus the C Bund close if needed; not done).
- No PAP afternoon quote for 30 Apr.

## Run (from this folder)
1. `python3 -I scripts/ids.py ../dl/erste_archiwum.html | sort > dl/ids.tsv; scripts/fetch_erste.sh dl/ids.tsv dl/erste`
2. `python3 -I scripts/erste.py dl/erste erste_raw_all.json; python3 -I scripts/stale.py erste_raw_all.json > stale.log; python3 -I scripts/riskstale.py erste_raw_all.json > riskstale.log`
3. `scripts/harvest.sh; scripts/fetch_fx.sh dl/si/fx_slugs.txt; python3 -I scripts/fxparse.py dl/si/fx fx_raw.json`
4. `python3 -I scripts/build.py > build.log; python3 -I scripts/schema_check.py curves.json > schema_check.log`
