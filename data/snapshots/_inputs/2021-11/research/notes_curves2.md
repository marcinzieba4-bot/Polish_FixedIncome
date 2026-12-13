# Working notes: November 2021 curves, part 2 (R 17-19, 22-26, 29, 30 Nov 2021; C 16-19, 22-26, 29 Nov)
Output: curves.json in this folder, keyed by R (10 R), in the per-R schema of 2026-11/research/curves_pap_2.json. Top-level key order: C, irs, fra, cds5y,
pl_bund_10y, eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src, irs_gap_note, [flags], pap_table, pap_close. No alt-edition key.

**Schema check (scripts/schema_check.py): 0 errors** vs curves_pap_2.json (schema_A.log) and vs curves_pap_1+2.json (schema_B.log). It checks the dict key order
per generalized path, required keys and leaf types. Notices:
- cds5y / pl_bund_10y null (R 25 only). The part-1 template has the same nulls (R 2026-11-12), so schema_B shows no such notice.
- **pap_close.bonds is ticker-keyed with the 2021 benchmarks {DS1023, PS1026, DS0432} = y2/y5/y10.** This is intended (task brief). The 2026 keys
  OK0128/PS0131/DS1035 did not exist in 2021. curves1 uses the same convention. The checker generalizes bonds keys to `<ticker>`; float values vs the 2026
  all-null values are a notice.
- Template-only paths: pap_table_1111_edition (part 1 only).

**Builder replay (scripts/sim_builder.py, sim_builder.log):** the build_specs_nov.py PAP pass-through (edition pick, live rows dropped, after_C path) gives
330 PLN row/tenor values, 0 mismatches vs c_close. Type asserts pass: irs '7' null, all other pillars and FRA floats, cds/spread int or null, pap_close floats.
build.py asserts each value it writes (95 checks, build.log). Optional keys used: `flags` (all 10 R), row `note`, `pap_close.note`.

Run (W = this folder, SP raw = /tmp/claude-0/s/432608683248/scratchpad/raw):
1. `python3 -I scripts/ids.py dl/erste_archiwum.html 10-2021,11-2021,12-2021 > dl/ids_all.tsv; scripts/fetch_erste.sh dl/ids_fetch.tsv dl/erste`, then pdftotext -layout
2. `python3 -I scripts/erste.py dl/erste erste_raw_all.json; python3 -I scripts/meta.py .; python3 -I scripts/stale.py erste_raw_all.json > stale.log`
3. `scripts/fetch_tab.sh 2021-11-08 2021-12-08 dl/si/tab2; python3 -I scripts/paptab.py dl/si/tab2 paptab_raw.json; python3 -I scripts/xcheck.py paptab_raw.json xcheck_obs.json > xcheck.log`
4. `scripts/fetch_list.sh 2853 2890 dl/si/list; scripts/fetch_fx.sh dl/si/fx/slugs_all.txt dl/si/fx; python3 -I scripts/fxparse.py dl/si/fx fx_raw.json`
5. `python3 -I scripts/build.py . <SP>/raw` (writes curves.json, build.log, spreadcheck.json)
6. `python3 -I scripts/schema_check.py curves.json <2026-11 curves_pap_2.json> [curves_pap_1.json]; python3 -I scripts/sim_builder.py curves.json`

## Sources / access (all fetched 8 Dec 2026)
**Santander Bank Polska daily (Codziennik), archived at erste.pl.**
- dl/erste_archiwum.html is my own fetch (5.2 MB). Group "11-2021" has one item per Polish session day: 2, 3, 4, 5, 8, 9, 10, 15, 16, 17, ... 30 Nov.
  - **There is no 12 Nov 2021 item** (part 1).
  - Ids: 16-11 163719 (chain base), 17-11 163721, 18-11 163723, 19-11 163728, 22-11 163732, 23-11 163737, 24-11 163740, 25-11 163741, 26-11 163743,
    29-11 163745, 30-11 163748. Control only: 01-12 163752, 02-12 163755.
  - Download: https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (curl -L, browser UA). All 200 on the first try.
  - irs_src.url carries the archive's time<YYYYMMDDhhmmss> form.
- **2021 layout:**
  - 3 pages, Producer "Microsoft Word 2016", all in Polish. Page 1 is commentary (not read for values); page 2 holds the tables.
  - Page 2 tables:
    - "Dzisiejsze otwarcie" (FX opening on R)
    - "Poprzednia sesja na rynku FX <C>" (EURPLN/USDPLN/EURUSD min/max/otwarcie/zamkn./fixing)
    - "Rynek stopy procentowej <C>" with:
      - bond table (2L DS1023, 5L DS0726, 10L DS0432)
      - "Stawki IRS na rynku międzybankowym**" (PL/US/EZ; 1,2,3,4,5,8,10L; level and change)
      - WIBOR
      - "Stawki FRA" (1x4, 3x6, 6x9, 9x12, 3x9, 6x12)
      - "Miary ryzyka fiskalnego": CDS 5Y USD and 10Y spread to Bund for PL, FR, HU, ES, IT, PT, IE, DE
  - This is the same block structure as the 2026 Erste daily, with no 7Y.
- **Bid/mid:** footnote "**Informacje odnoszą się do stawek kupna na rynku międzybankowym na koniec dnia" = BID, interbank, end of day (IRS and FRA).
  - Source line: "Źródło: Refinitiv, Datastream" (19 Nov: "Refinitiv Datastream, Santander").
- **Header format:** dd/mm/yyyy, but dd.mm.yyyy in the 29 Nov and 2 Dec dailies (26.11.2021, 01.12.2021). The rate-table and FX headers equal C in every R daily
  (asserted).
- **Upload stamp vs PDF CreationDate.** The URL stamp is CET and equals HTTP Last-Modified + 1 h (asserted). The raw CreationDate is "D:...+01'00'", converted to UTC.
  - **Every R daily went online after 09:00 CET:**

    | R | upload | late | PDF created |
    |---|---|---|---|
    | 17 Nov | 09:19:47 | +19 | 08:23:02 |
    | 18 Nov | 09:13:51 | +13 | 08:40:29 |
    | 19 Nov | 09:08:36 | +8 | 08:52:48 |
    | 22 Nov | 09:15:05 | +15 | 08:43:46 |
    | 23 Nov | 09:16:50 | +16 | **09:12:28** |
    | 24 Nov | 09:13:20 | +13 | 08:24:19 |
    | 25 Nov | 09:28:30 | +28 | **09:00:53** |
    | 26 Nov | 09:01:15 | +1 | 08:41:51 |
    | 29 Nov | 09:18:26 | +18 | 08:50:06 |
    | 30 Nov | 09:40:22 | +40 | 08:55:38 |

  - The 2021 Santander dailies routinely went up at about 09:00-09:40 (October and December too).
  - Flagged per R ("Santander: late upload ...", values used, 2026 June-Sep precedent).
- **NBP API table A:** every Santander "fixing" equals the NBP EUR mid of the header date (asserted), 221/A 4.6652 (16 Nov) ... 230/A 4.6982 (29 Nov).

**PAP/Bloomberg yield table, 2021 form.**
- URL: https://strefainwestorow.pl/wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw (**no "-tabela" suffix in 2021**; the -tabela URL is 404).
- Title "Rentowności obligacji wybranych państw".
- Long format (one row per country/tenor), header "Rentowność <R date> / 1D / 5D / 1M / 3M / 12M". No stamp column.
- Rows in the template order: PL, HU (3Y/5Y/10Y), CZ, TR, IE, IT, PT, ES, DE, FR, UK, JP, US. Footer "Rentowności dla typowych obligacji, podane za agencją
  Bloomberg.(PAP Biznes)".
- An edition exists for every weekday 8 Nov - 8 Dec 2021 (fetched to dl/si/tab2, some 500 or reset errors, all retried to 200).
  - R editions: 17 Nov 06:50, 18 06:46, 19 06:48, 22 06:34, 23 06:48, 24 06:42, 25 06:32, 26 06:46, 29 06:36, 30 06:43. All before 09:00.
  - (11 Nov edition 09:54, part 1.)
- Forsal.pl carried these tables only until mid-2020.

**PAP "Dzień na FX/FI".**
- Slugs come from the strefainwestorow listing pages 2853-2890 (dl/si/list; about 1 page per minute, several 500 or reset errors retried; p2862/p2865 refetched).
  Listing dates: 16 Nov p2886-2890, 17 Nov 2883-2886, 18 Nov 2880-2883, 19 Nov 2878-2880, 22 Nov 2876-2878, 23 Nov 2873-2875, 24 Nov 2870-2873,
  25 Nov 2867-2870, 26 Nov 2865-2866, 29 Nov 2861-2865, 30 Nov 2858-2861, 1 Dec 2856-2858.
- 28 pieces fetched for 16 Nov - 2 Dec. Two per day, except 18 Nov: three (09:53, 16:05, and 17:06 without a quote table).
- 2021 afternoon pieces quote at 15:40-17:00, earlier than in 2026. Only the quote tables were read.
- **2021 benchmarks in every piece: 2Y DS1023, 5Y PS1026, 10Y DS0432.** DS1023 is printed with 3 decimals in the afternoon pieces (kept as printed).

**BondSpot** (coordinator's SP/raw/bondspot_*.json): fixing yields, used only to identify the bonds behind the Bloomberg generics. DS0432 has no fixing yield.
**UST** par curve from SP/raw/core_*.json (dates <= C only).

## A. Santander tables (main values)
- **Chain (stale.log), 12/11 -> 01.12:** all IRS (PL/US/EZ), FRA, WIBOR, bond, spread and FX change columns match day-on-day differences within +-1bp, except:
  - **23/11 -> 24/11 (R 25 daily): 46 of 53 rate cells identical in level AND change** (all IRS, FRA, bonds, CDS, spreads). Only 7 WIBOR cells differ, so the
    rate tables are a reprint of 23/11. The FX block (and WIBOR) is fresh: FX not equal to 23/11; fixing 4.6811 = NBP 227/A of 24 Nov.
  - 24/11 -> 25/11: misses, because the 25/11 change columns are measured from the unprinted true 24 Nov levels.
  - 25/11 -> 26.11 clean.
  - CDS change column always 0 (as in 2026).
- **R 25 (C 24 Nov): DERIVED, flagged.** irs/fra/eur_irs/usd_irs = 25/11 level minus 25/11 change (26 Nov daily, +-1bp); 2026-11-12 precedent.
  - PL IRS 3.01/3.28/3.34/3.37/3.36/3.23/3.21; FRA 2.45/3.17/3.50/3.57/3.40/3.66.
  - The reprinted 23 Nov levels were 2.99/3.27/3.35/3.35/3.33/3.22/3.19 (IRS) and 2.44/3.13/3.46/3.52/3.35/3.63 (FRA).
  - cds5y null (not datable). pl_bund_10y null: derivable 368, but derived spreads are not used.
  - eurpln_close / eurpln_session are the fresh 24 Nov block.
  - The 26 Nov daily is post-I; it was read only for these C-dated values.
  - Alternatives checked: no other source with C-dated PLN IRS/FRA was found. The Deutsche Bank Polska daily of 25 Nov (curves1's dl/db) has no IRS table and was
    created 10:44 UTC.
- **R 26 (C 25 Nov, Thanksgiving): US IRS block = holiday quotes**, 0.43/0.87/1.19/1.34/1.44/1.62/1.68, changes 0/0/+1/0/0/0/0. Kept and flagged; usd_irs is not
  used downstream.
- **PL-Bund spread vs the BBG PL10Y-DE10Y gap (PAP C closes)**, Santander/BBG:
  - 16/11 324/318; 17/11 339/340; 18/11 363/361; **19/11 372/359 (+13, flagged R 22)**; 22/11 361/359; 23/11 369/365; [24/11 null/364]; 25/11 372/366;
    26.11 349/347; 29.11 353/351.
  - The gaps are in the PL leg: Santander 10L DS0432 bid is above BBG. On 19/11 it was 3.38 vs BBG 3.25 and PAP 15:53 3.25.
  - The implied Bund leg equals BBG DE 10Y.
- **EUR/PLN close, Santander vs the last PAP quote** (pips): 16/11 +55; 17/11 +9; 18/11 +59; 19/11 +56; **22/11 +208 (flag R 23)**; 23/11 +42; 24/11 -27; 25/11 +34;
  26.11 -24; 29.11 -27.
  - Every PAP quote lies inside the Santander min-max (asserted).
  - The 2021 PAP afternoon quotes are early (15:40-17:00), so gaps of +-25-60 pips are normal.
  - 22 Nov: session max 4.7244, close 4.7072, 23 Nov opening 4.7080 (Santander) vs PAP 16:06 4.6864. A late-session move; the Santander close is kept.
- Santander bond table (not used): labels DS1023 (2L), DS0726 (5L), DS0432 (10L) in every daily.
- **Holidays:**
  - 17 Nov: Czech holiday. Santander has no CZ rows.
  - 23 Nov: Japanese holiday. Not in Santander.
  - 25 Nov: US Thanksgiving (above).
  - No Polish holiday in the window.

## B. PAP/Bloomberg tables
- **As-of model** (scripts/xcheck.py, editions 8 Nov - 8 Dec):
  - EU/CEE/TR rows: current = previous weekday A (= C), 1D = the weekday before A, 5D = A-7.
  - JP/US live: 1D = C close (d1), 5D = R-7.
  - Every non-live c_close is confirmed by the next edition's 1D col and the R+7 edition's 5D col (row notes name them).
- **Overrides (by inspection):**
  - 18 Nov US: as of 17 Nov. 1D/5D identical to the 17 Nov edition's; current = intraday 17 Nov snapshot, +0/+1/+3bp vs the later 17 Nov close. Set intraday_on_C
    true, c_close = snapshot. Flagged.
  - 23 Nov US and JP: as of 22 Nov, not live. US current = the 22 Nov close (= 29 Nov edition 5D col). JP's 2Y/5Y arrays repeat the 22 Nov edition (Tokyo
    holiday on 23 Nov); current = 22 Nov close. Row notes.
  - 26 Nov US: exact copy of the 25 Nov edition row (Thanksgiving). d1 = the 24 Nov close carried. Flagged.
  - 1 Dec TR 2Y: copy of 30 Nov (row note R 30).
  - Part-1 copies: TR 2Y 9 Nov, 16 Nov; HU 10-11 Nov.
- **Conflicts left (xcheck.log, all known):**
  - (a) **R 26 edition (C 25 Nov, Thanksgiving):** current col of PL 2Y/5Y, CZ 2Y, IE 2Y/5Y, IT 2/5/10Y, PT 10Y, ES 10Y, DE 2/5/10Y and FR 5Y is 1-2bp off the 25 Nov
    close printed later (29 Nov 1D = 3 Dec 5D). A pre-final print; kept, flagged.
  - (b) JP 1bp differences (16/17/25 Nov). Noted in JP row notes.
  - (c) 9-11 Nov dates (part 1).
- **Flags:**
  - CZ R 18: Czech holiday on C. Holiday prints -1/-1/0bp vs 16 Nov.
  - JP R 24: Japanese holiday on C. d1 = the 22 Nov close carried.
- **PL generics:** 2Y tracks DS1023 (BBG minus BondSpot fixing +1..+5bp), 5Y PS1026 (+1..+4; +10 on 22 Nov), 10Y DS0432 (BBG minus DS1030 fixing +1..+6). These are
  the same bonds as the PAP FX/FI benchmarks. No roll inside the window. Per-R values are in the PL row note.
- **US C closes (BBG d1 / UST CMT):**
  - 16 Nov .52/1.27/1.63 / .54/1.27/1.63; 17 Nov snapshot .50/1.24/1.62 (close .50/1.23/1.59) / .52/1.24/1.60; 18 Nov .50/1.22/1.59 / .52/1.22/1.59
  - 19 Nov .51/1.22/1.55 / .52/1.22/1.54; 22 Nov .58/1.32/1.62 / .63/1.33/1.63; 23 Nov .61/1.34/1.67 / .60/1.33/1.67; 24 Nov .64/1.34/1.63 / .64/1.34/1.64
  - 25 Nov none (24 Nov carried); 26 Nov .50/1.16/1.47 / .50/1.16/1.48; 29 Nov .48/1.15/1.50 / .51/1.18/1.52
  - The builder uses the Treasury curve (max date <= C), so R 26 gets 24 Nov.

## C. PAP Dzień na FX/FI (last piece with a quote table on C)
Each is verified against the previous-session column of the next piece (EUR/PLN, DS0432 exact; DS1023 to 0.005, since the next piece rounds it to 2 decimals).

| C | published | quotes | EURPLN | USDPLN | DS1023 | PS1026 | DS0432 | BBG-quote (bp) | |
|---|---|---|---|---|---|---|---|---|---|
| 16.11 | 17:03 | 16:39 | 4.6440 | 4.0914 | 2.809 | 2.99 | 2.92 | +3/+3/+2 | |
| 17.11 | 17:19 | 17:00 | 4.6552 | 4.1159 | 2.856 | 3.15 | 3.11 | +3/+3/+4 | |
| 18.11 | 16:05 | 15:40 | 4.6600 | 4.1082 | 2.902 | 3.26 | 3.25 | **+6/+5/+8** | 17:06 piece has no table; **flag R 19** |
| 19.11 | 16:42 | 15:53 | 4.6856 | 4.1426 | 2.864 | 3.26 | 3.25 | +2/0/0 | |
| 22.11 | 16:37 | 16:06 | 4.6864 | 4.1659 | 2.971 | 3.34 | 3.27 | **+5**/+4/+2 | Santander close +208 pips; **flag R 23** |
| 23.11 | 16:36 | 16:27 | 4.6983 | 4.1775 | 3.06 | 3.51 | 3.39 | +4/+3/+4 | |
| 24.11 | 16:47 | 16:03 | 4.6789 | 4.1756 | 3.084 | 3.54 | 3.40 | +3/0/+1 | |
| 25.11 | 16:27 | 16:00 | 4.6700 | 4.1640 | 3.06 | 3.54 | 3.39 | +3/0/+3 | |
| 26.11 | 16:11 | 15:40 | 4.7121 | 4.1729 | 2.801 | 3.28 | 3.13 | -2/-3/0 | |
| 29.11 | 16:36 | 15:58 | 4.6876 | 4.1628 | 2.801 | 3.27 | 3.16 | +3/+1/+3 | |

URLs are in curves.json pap_close.url.

## Flags (by R; strings start with "Santander", "PAP table" or "PAP close note")
- All R: Santander late upload (values used).
- 18 Nov: PAP table CZ (Czech holiday); PAP table US row = intraday 17 Nov snapshot.
- 19 Nov: PAP close note (15:40 piece, +6/+5/+8bp).
- 22 Nov: Santander note (spread +13bp vs BBG, PL leg).
- 23 Nov: PAP close note (+5bp 2Y; EUR/PLN +208 pips).
- 24 Nov: PAP table JP (Japanese holiday, d1 carried).
- 25 Nov: Santander REPRINT 23/11 under header 24/11, DERIVED 24.11; cds5y and pl_bund_10y null.
- 26 Nov:
  - Santander US IRS holiday quotes
  - PAP table US row copy (Thanksgiving)
  - PAP table EU/CEE pre-final prints (1-2bp)
- 17, 29, 30 Nov: late upload only.

## Gaps
- **IRS 7Y:** null for all R (not published).
- **R 25:**
  - cds5y and pl_bund_10y null.
  - irs/fra/eur_irs/usd_irs derived (+-1bp) from the 26 Nov daily.
- **Not C-dated (labelled):**
  - JP d1 R 24 (22 Nov close)
  - US d1 R 26 (24 Nov close)
  - US c_close R 18 (intraday snapshot)
  - usd_irs R 26 (holiday quotes)
- Nothing filled from memory. Page-1 commentary of the dailies and FX/FI commentary were not used for any value. Later dailies, editions and pieces were read only
  for C-dated values or to identify which session a block reflects.

## Note for downstream (build_specs / write_facts)
- **SANTANDER special case needed for R 2021-11-25.** The R-dated daily prints the 23 Nov rate tables under a 24/11 header. Suggested wording:
  "(rate tables of the 25 Nov daily headed 24/11/2021 are a reprint of the 23/11 tables; PL IRS/FRA are 24 Nov levels derived from the 26 Nov daily's change
  columns, +-1bp; CDS and 10Y spread not C-dated)". cds5y and pl_bund_10y are null, so write_facts drops the CDS/spread sentence.
- R 22: the 372bp spread is 13bp above the Bloomberg gap (Santander PL bid leg). Prefer quoting the Bloomberg gap (359bp) or caveat it.
- Labels: "Santander Bank Polska Codziennik (bid, Refinitiv/Datastream)", not "LSEG via Erste".
- pap_table URL has no "-tabela" in 2021. All editions are unstamped; no after_C rows.
- pap_close benchmarks for every R: y2 DS1023, y5 PS1026, y10 DS0432. Afternoon quotes are 15:40-17:00 (not the close).
- US: R 26 -> Treasury 24 Nov (Thanksgiving 25 Nov); R 29 C = 26 Nov (Black Friday early close; Treasury prints 26 Nov).
