# Working notes: November 2026 curves, part 1 (R 2-6, 9, 10, 12, 13, 16 Nov; C 30 Oct, 2-6, 9, 10, 12, 13 Nov)
Output: curves.json in this folder, keyed by R (10 R). Same schema as 2026-09/research/curves_pap_1.json. Top-level key order: C, irs, fra, cds5y,
pl_bund_10y, eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src, irs_gap_note, [flags], pap_table, [pap_table_1111_edition], pap_close. The pap_table,
pap_close, bonds and row key orders are asserted identical to the template.

**Schema check (schema_check.log): 0 errors.** scripts/schema_check.py checks strict key order, required keys and leaf types per generalized path, against the
September curves_pap_1+2 and, for precedents, all Jan-Aug curves_pap files.
- All null leaves have September precedents:
  - cds5y and pl_bund_10y null: Sep R 11/25.
  - eurpln_close null and eurpln_session leaves null: Sep R 25 (all null).
  - fx_header_date null.
- The only paths not present in September belong to the alt edition `pap_table_1111_edition` (R 12 Nov). Its keys and order follow the Jan/Apr/May alt
  editions: url, published, columns, array_order, rows, why. (June has `why` before `rows`; both orders occur.) Its rows are checked against the September
  pap_table row paths.
- Its unstamped rows (stamp null) have no stamped-alt precedent, but they do have a September pap_table precedent (unstamped editions of 4/11 Sep).
- September paths absent here: list-type row stamps only.

**Builder replay (sim_builder.log): 0 mismatches.** scripts/sim_builder.py replays build_specs_sep.py: edition pick (alt if the main table has more than 3
after_C rows), PLN rows only, live rows dropped, after_C -> [d1, None] + arr[2:].
- For every PLN row/tenor of all 10 R (330 values), the value reaching the spec's close column equals c_close.
- irs pillars: '7' null, the rest floats. All six FRA values are floats in every R. pap_close y2/y5/y10/eurpln/usdpln are floats.
- R 12 Nov is the only R where the builder picks the alt edition (11 after_C rows in the main table).

Optional keys used:
- `flags` (R 4, 5, 6, 10, 12, 13, 16)
- `pap_table_1111_edition` (R 12)
- row `note`, `pap_close.note`

**Content-level summary**
- **R 12 Nov (C 10 Nov; 11 Nov Independence Day, US Veterans Day): May R 2026-05-04 precedent applied.**
  - The R-dated Erste daily heads its tables **11.11.2026**. PL IRS, FRA and bond change columns are all 0, i.e. the 10 Nov closes are carried, so irs/fra are
    read as printed.
  - usd_irs/eur_irs are **DERIVED** 10 Nov levels: 11.11 level minus change column, +-1bp.
  - **cds5y, pl_bund_10y, eurpln_close and eurpln_session are null.** The spread is an 11 Nov number, CDS 56 cannot be dated, and the FX block is the 11 Nov
    offshore session; only its fixing is the 10 Nov NBP. fx_header_date is null.
  - PAP: the 12 Nov 06:38 edition has 11 after_C rows (11 Nov closes; PL 5Y/10Y are Bloomberg holiday prints; PL 2Y is a copy) and live JP/US rows whose 1D
    col is dated 11 Nov.
  - The 11 Nov 06:42 edition, published inside the window, is added as `pap_table_1111_edition`; the builder switches to it. Flagged.
- **R 13 Nov: Erste daily uploaded 13:04:26 CET**, 4 h after the open (PDF created 08:36:28 CET). Values used, as for Aug R 11 (uploaded 10:40). Flagged.
- **R 13 Nov: pap_close is an early piece** (15:35 quotes; no later piece on 12 Nov). It is 7/4/3bp below Bloomberg. Flagged (Apr R 14 / May R 5 rule: >= 5bp).
- **R 16 Nov: Erste FX block STALE.** The min/max/open/close cells of the 13/11 table repeat the 12.11 block exactly (EUR/PLN, USD/PLN and EUR/USD); only the
  fixing is fresh (NBP 221/A). So eurpln_close is null and eurpln_session min/max/open/close are null, with fixing 4.407 kept. This is a partial null: in Aug R 27 the stale '#N/A' fixing cells were nulled; here it is the four stale
  cells.
  The rate tables are fresh. Flagged.
  - The 16 Nov upload at 09:07:36 (PDF created 09:06:42 CET) is recorded in irs_src.upload only (Sep: 1-24 min cases not flagged).
- **R 5 Nov: Erste EUR/PLN close 4.3904 is 73 pips below the PAP 16:50 quote 4.3977** (USD/PLN agrees; the gap is in EUR/USD). Kept as published and flagged
  (Sep R 29 precedent, 66 pips).
- **R 6 Nov: Erste US IRS 4Y 4.71 (+4)** while the neighbouring tenors are 4.59 (-10/-8). Kept, noted as an Erste flag. The builder does not use usd_irs.
- **R 4 Nov: PAP JP d1 = the 2 Nov close** carried over the 3 Nov Japanese holiday (Culture Day). Flagged.
- **R 10 Nov: PAP TR 10Y row is an exact copy of the 9 Nov edition row** (33.06 = 6 Nov print). Flagged.
- **Benchmarks:**
  - The Bloomberg PL 2Y generic rolled PS0728 -> OK0129 on 28 Oct, the same day as the PAP FX/FI 2Y label (28 Oct 09:28 piece "*zmiana benchmarku"). Before
    my window; noted in every PL row note.
  - 5Y PS1031 and 10Y DS0436 are unchanged in PAP, Bloomberg and BondSpot.
  - Erste's bond table still labels 2L PS0728 / 5L PS0731 / 10L DS0436 in every daily. Its 2L tracks OK0129 from the 02.11 table (not used).
  - PS1026 (matured 25 Oct) appears in no source used here.
- **From 6 Nov every PAP edition is unstamped** (6, 9, 10, 11, 12, 13, 16 Nov). The EU/CEE/TR current col is verified against later editions' 1D/5D cols. JP/US
  are inferred live (current != 1D, 5D = R-7 close). Row notes only, as for Sep 4/11.

Raw parses and logs:
- Raw parses: erste_raw_all.json (dailies 30 Oct-17 Nov), erste_meta.json (URL stamps, CreationDate, Last-Modified), paptab_raw.json (PAP tables 23 Oct-24
  Nov), fx_raw.json (FX/FI pieces 29 Oct-18 Nov), fx_raw_oct.json (28 Oct pieces), xcheck_obs.json.
- Logs: erste_parse.log, stale.log, paptab_parse.log, xcheck.log, papcopy.log, fxparse.log, spreadcheck.log, benchcheck.log, build.log, schema_check.log,
  sim_builder.log.

Downloads (all fetched 7 Dec 2026):
- **dl/erste_archiwum.html** (https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum). It is my own fetch: the shared SP/dl copy was a CloudFront 504
  page. It is 5.2 MB with groups 10-2026 (22 items) and 11-2026 (20 items).
- dl/ids_all.tsv (Oct-Nov, scripts/ids.py) and dl/ids.tsv (30 Oct-17 Nov).
- dl/erste: PDFs, .hdr (HTTP headers) and pdftotext -layout .txt; the 30 Oct base, the 2-16 Nov set and 17 Nov for audit.
- dl/probe: unlisted ids 169885-169887 and 169890-169892 (probe.log).
- dl/si/tab: tYYYYMMDD = 200, xYYYYMMDD = 404. dl/si/fx and dl/si/fx_oct: FX/FI pieces. dl/si/list (+ list.extra): listing pages p42-86 + all_links.txt.
- dl/nbp: NBP table A EUR/USD 28 Oct-18 Nov.
- BondSpot: the coordinator's SP/raw/bondspot_YYYYMMDD.json (C-dated fixing yields), read only.

Scripts (scripts/; parsers rebuilt from scratch, as the earlier ones were gone):
- ids.py, fetch_erste.sh, erste.py (page-2 tables; the number regex takes the first N numbers per line, because chart-axis labels share the lines), meta.py
  (CreationDate D:...+01'00' -> UTC; URL stamp; Last-Modified), stale.py.
- fetch_tab.sh, paptab.py, xcheck.py (close observations per country/tenor/date from current/1D/5D cols, with market-holiday calendar and overrides), papcopy.py.
- fetch_list.sh, fetch_fx.sh, fxparse.py, benchcheck.py, spreadcheck.py.
- build.py (all asserts, flags, notes), schema_check.py, sim_builder.py.

Run (from this folder):
1. `python3 -I scripts/ids.py dl/erste_archiwum.html ... ; scripts/fetch_erste.sh dl/ids.tsv dl/erste`
2. `python3 -I scripts/erste.py dl/erste erste_raw_all.json; python3 -I scripts/meta.py .; python3 -I scripts/stale.py ...`
3. `scripts/fetch_tab.sh 2026-10-23 2026-11-24 dl/si/tab; python3 -I scripts/paptab.py ...; python3 -I scripts/xcheck.py ...; python3 -I scripts/papcopy.py ...`
4. `scripts/fetch_list.sh 42 84 dl/si/list; scripts/fetch_fx.sh ...; python3 -I scripts/fxparse.py dl/si/fx fx_raw.json`
5. `python3 -I scripts/spreadcheck.py .; python3 -I scripts/benchcheck.py . <SP>/raw`
6. `python3 -I scripts/build.py . <SP>/raw`
7. `python3 -I scripts/schema_check.py curves.json <Sep 1> <Sep 2> <Jan-Aug curves_pap*>; python3 -I scripts/sim_builder.py curves.json`

## Sources / access (all fetched 7 Dec 2026, HTTP 200 unless noted)

**Erste archive.** Group "11-2026" has one item per Polish business day: 2, 3, 4, 5, 6, 9, 10, 12, 13, 16, ... Nov. **There is no item dated 11 Nov.**
- Ids:
  - 30-10 169850 (chain base)
  - 02-11 169857, 03-11 169862, 04-11 169864, 05-11 169867, 06-11 169871
  - 09-11 169881, 10-11 169884, 12-11 169888, 13-11 169889, 16-11 169893
  - 17-11 169896 (audit only)
- Unlisted ids probed between 10 and 13 Nov:
  - 169885 = OWF terms PDF (Last-Modified 10 Nov 11:14 GMT)
  - 169886 = 404
  - 169887 = HTML page
  - 169890 and 169891 = Komentarz ekonomiczny of 13 Nov (Last-Modified 12:12 and 12:38 GMT)
  - 169892 = Tygodnik 13 Nov (tyg261113, 15:25 GMT)
  - **No other daily exists.**
- Download URL: https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (curl -L). irs_src.url carries the archive's time<YYYYMMDDhhmmss> form.
- Every PDF has 4 pages, Producer "Microsoft Word dla Microsoft 365", the bid footnote and "Źródło: LSEG, Datastream" (asserted). All are in Polish.

**PDF CreationDate (UTC) / URL upload stamp (CET).** The raw CreationDate is written as local time "+01'00'", converted to UTC. The URL stamp equals the
HTTP Last-Modified + 1 h.
- base 30 Oct 07:54:38Z / 08:56:33
- 2 Nov 07:25:04Z / 08:27:42; 3 Nov 07:46:09Z / 08:47:27; 4 Nov 07:28:01Z / 08:34:00; 5 Nov 07:08:30Z / 08:16:34; 6 Nov 07:54:59Z / 08:55:18
- 9 Nov 07:04:18Z / 08:16:14; 10 Nov 07:15:05Z / 08:39:28; 12 Nov 07:19:54Z / 08:31:11
- **13 Nov 07:36:28Z / 13:04:26 (late, after the open; flagged)**
- **16 Nov 08:06:42Z / 09:07:36 (created and uploaded after 09:00, 7 min; recorded)**
- (17 Nov 07:46:05Z / 08:54:44 audit)

**Header formats.**
- dd.mm.yyyy with decimal commas in the 30 Oct-13 Nov dailies.
- dd/mm/yyyy in the 16 and 17 Nov dailies (13/11/2026, 16/11/2026).
- The rate-table header and the FX "Poprzednia sesja" header equal C in every R daily except R 12 Nov, which prints 11.11.2026 on both (asserted).

**NBP API table A.**
- EUR: 212/A 4.3955 (30 Oct), 213/A 4.4185 (2 Nov), 214/A 4.4233, 215/A 4.4014, 216/A 4.3916, 217/A 4.3925 (6 Nov), 218/A 4.3873 (9 Nov), 219/A 4.3895
  (10 Nov), 220/A 4.4018 (12 Nov), 221/A 4.4070 (13 Nov), 222/A 4.4048 (16 Nov).
- USD: 3.9251, 3.9389, 3.9526, 3.9097, 3.9101, 3.9321, 3.9199, 3.9099, 3.9676, 3.9852.
- **Every Erste "fixing" equals the NBP fixing of the header date** (asserted). In the 11.11 table it equals the 10 Nov NBP fixing, since there was no fixing on
  the holiday.

**strefainwestorow listing** (https://strefainwestorow.pl/wiadomosci?page=N, 7 Dec 2026). Pages 42-86 fetched (resets retried). Dates by page:
- 30 Oct 78-81; 2 Nov 75-78; 3 Nov 72-75; 4 Nov 69-72; 5 Nov 65-69; 6 Nov 62-65
- 9 Nov 59-61; 10 Nov 56-59; 11 Nov 56; 12 Nov 54-56; 13 Nov 51-53; 16 Nov 48-51
- 17 Nov 45-48; 18 Nov 42-45
- **The PAP yield table is listed on 11 Nov** (p56). No FX/FI piece exists on 11 Nov.

**PAP table.** /wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw-tabela. There is an edition for every weekday 23 Oct-24 Nov, **including Wed 11 Nov**
(06:42). Weekends are 404.

**FX/FI pieces.** Two per C (morning and afternoon); 2 Nov has three (09:15, 11:22 without a quote table, 17:02). Only the quote tables and their "*" footnotes
were read.

**BondSpot** (coordinator's SP/raw/bondspot_*.json, C-dated). Fixing yields are used only to identify the bonds behind the Bloomberg generic, PAP and Erste rows.

## A. Erste tables (main values in curves.json)
- **Coverage.** For all 10 R the R-dated daily exists. Direct reads everywhere except:
  - R 12 Nov: usd_irs/eur_irs derived; cds5y/pl_bund_10y/eurpln_close/eurpln_session null.
  - R 16 Nov: eurpln_close null; session min/max/open/close null.
  - IRS 7Y is not in the table: null, with irs_gap_note (standard text), in every R.
- **Chain and change columns** (stale.log). Chain: 29.10 -> 30.10 -> 02.11 -> 03.11 -> 04.11 -> 05.11 -> 06.11 -> 09.11 -> [11.11] -> 12.11 -> 13/11 (-> 16/11
  audit).
  - Every IRS (PL/US/EZ), FRA, WIBOR, bond, spread and FX change column matches the day-on-day level difference within +-1bp, **except 09.11 -> 11.11.**
  - 09.11 -> 11.11 is measured against the unprinted 10 Nov levels:
    - PL IRS diffs +4/+4/+3/+3/+2/0/0 vs changes 0; FRA +1..+5 vs 0
    - US +12..+19 vs 0/+1; EZ +6..+13 vs +1..+4
    - PL spread -6 vs -2
  - 11.11 -> 12.11 is clean for all blocks: the 13 Nov daily's changes are measured from the 11.11 levels.
  - Exact-copy test: no rate block is a copy anywhere. The FX min/max/open/close of the 13/11 table is a copy of the 12.11 table (R 16).
  - The CDS change column is always 0 (known; PL CDS 57/58/57 ... 56 (11.11)/57).
  - cds5y = 57 every R except R 3 Nov (58) and R 12 Nov (null).
- **R 12 Nov (header 11.11.2026; C 10 Nov) - May R 4 May precedent, flagged:**
  - **PL IRS / FRA (read as printed; change 0 = 10 Nov carried):** IRS 4.33/4.48/4.54/4.60/4.66/4.84/4.97 (1-10Y); FRA 3.97/4.19/4.41/4.53/4.31/4.53.
  - The implied 10 Nov moves are IRS +4/+4/+3/+3/+2/0/0 and FRA +1/+2/+4/+5/+1/+5, against bonds that were broadly flat:
    - BBG PL 2Y/5Y/10Y -2/-1/-1
    - BondSpot OK0129/PS1031/DS0436 +5/-1/-2
    - PAP 0/-1/-1
  - On the same day core rates rose sharply (UST +18/+14/+11, Bund +9/+8/+6). Not stale.
  - **usd_irs (derived 10 Nov)** = 4.82/4.86/4.83/4.81/4.79/4.81/4.86: 11.11 level minus change (0/+1/+1/+1/+1/+1/0). Implied 10 Nov moves +19/+17/+15/+15/+13/
    +11/+12 vs UST +18/+14/+11. The 11.11 US block is essentially a Veterans Day quote.
  - **eur_irs (derived)** = 3.26/3.35/3.35/3.36/3.35/3.35/3.37: 11.11 changes +2/+4/+4/+2/+1/+1/+2 = the 11 Nov session. Implied +5/+7/+9/+8/+8/+5/+6 vs Bund
    +9/+8/+6.
  - **Spread** 285 (-2) vs the 09.11 print 291. It is an 11 Nov number: the implied Bund leg 3.33 is the BBG DE 11 Nov close 3.32, and the PL leg is the carried
    10L 6.18. A derivable 10 Nov value would be 287 vs a BBG gap of 281. -> null.
  - **CDS** 56 (57 in the neighbouring tables), not datable -> null.
  - **FX** min/max/open/close 4.3919/4.4148/4.3941/4.4142 is the 11 Nov session:
    - The 11.11 session open 4.3941 differs from the 10 Nov opening rate 4.3829 printed in the 10 Nov daily, which is also the PAP 10 Nov 09:05 quote.
    - The 11.11 min lies above it; the close 4.4142 compares with PAP 10 Nov 16:50 4.3978.
    - Only the fixing 4.3895 (NBP 219/A, 10 Nov) is C-dated.
    - -> eurpln_close and eurpln_session null; header_date "11.11.2026"; fx_header_date null.
  - The 13 Nov daily was used for the audit only.
- **R 16 Nov (header 13/11/2026): FX block stale, flagged.**
  - EUR/PLN 4.3980/4.4120/4.4103/4.4036, USD/PLN close 3.9822 and EUR/USD close 1.1055 equal the 12.11 block of the 13 Nov daily cell for cell.
  - Against that: the 13 Nov opening ("Dzisiejsze otwarcie" in the 13 Nov daily) was 4.4047; PAP quoted 4.4056 at 09:12 and 4.4060 at 15:36 on 13 Nov.
  - The fixing column is fresh (4.4070 / USD 3.9852 = NBP 221/A, 13 Nov) and is kept in eurpln_session.fixing.
  - fx_header_date = "13/11/2026 (only the fixing is read: ...)" (string, as Sep R 11 used a qualified fx_header_date).
  - All rate tables are fresh. [Post-R: the 17 Nov daily's FX block (16/11) is fresh.]
- **R 13 Nov (header 12.11.2026; uploaded 13:04): values used, flagged** (Aug R 11 precedent). The PL change columns span 10 Nov -> 12 Nov (one Polish session).
- **R 6 Nov (header 05.11):** US IRS 4Y 4.71 (+4) vs 3Y/5Y 4.59/4.59 (-10/-8). The next daily's 4Y change (-8 on 4.63) is measured from 4.71. Kept and flagged
  ("Erste note"); not used by the builder.
- **Erste PL-Bund spread vs BBG PL10Y-DE10Y gap** (spreadcheck.log; Erste/BBG):
  - Daily values: 30.10 306/302; 02.11 309/306; **03.11 299/293 (+6)**; 04.11 292/290; 05.11 288/285; 06.11 292/289; 09.11 291/288; [11.11 285/283 = 11 Nov];
    **12.11 294/287 (+7)**; 13/11 296/292.
  - The implied Bund leg is within 0-2bp of BBG DE 10Y every day. The +6/+7 days come from the PL leg: Erste 10L 6.31 vs BBG 6.26; 6.27 vs 6.22.
  - Note only (Sep flagged a -3bp day only because the BBG side was off).
- **EUR/PLN close, Erste vs the last PAP quote of C** (pips):
  - 30.10 -13; 02.11 -22; 03.11 +31 (note); **04.11 -73 (flag R 5)**; 05.11 -26; 06.11 -9; 09.11 -1; 12.11 -25 (PAP early 15:35).
  - R 5 detail: USD/PLN 3.9141 vs 3.9143, i.e. the gap is in EUR/USD (1.1217 vs 1.1235). [R morning, audit only: the 5 Nov opening in the same daily is 4.3845;
    PAP 09:13 was 4.3924.]
- **Erste bond table (not used):**
  - Labels: PS0728 (2L) / PS0731 (5L) / DS0436 (10L) in every daily (asserted).
  - 2L by table: 29.10 4.69 and 30.10 4.60 (PS0728-like); from 02.11 5.02 it tracks OK0129 (BBG 2Y minus Erste 2L -1..+1; -5 on 09.11).
  - 5L is 6-7bp above the BBG 5Y (PS0731 vs PS1031); 10L is 3-5bp above the BBG 10Y.

## B. PAP/Bloomberg tables
- **Columns:** current, 1D, 5D, 1M, 3M, 12M (HU 3Y).
- **R editions:** 2 Nov 06:36, 3 Nov 06:41, 4 Nov 06:41, 5 Nov 06:47 (stamped); **6 Nov 07:29, 9 Nov 06:35, 10 Nov 06:41, 12 Nov 06:38, 13 Nov 07:39, 16 Nov 06:39
  (unstamped)**; [11 Nov 06:42 unstamped, alt]. All are before 09:00. intraday_on_C is false everywhere.
- **Stamped editions (2-5 Nov):** every EU/CEE/TR row is stamped C.
  - JP/US are clock-stamped on R (06:32 on 2 Nov, 06:34 on 4 Nov, 06:42 on 5 Nov) = live, d1 used.
  - **3 Nov edition (R 3 = Japanese holiday):** JP and US are date-stamped 02.11 (not live; current col = C close; row notes, as Sep R 22).
  - **4 Nov edition: JP d1 1.89/2.24/2.78 = the 2 Nov close carried over the 3 Nov holiday** (= the 3 Nov edition's JP row; papcopy: JP 10Y array identical
    2 -> 3 Nov). Flagged.
- **Unstamped editions (6 Nov onward):**
  - EU/CEE/TR current col = C close, verified by later editions' 1D and 5D cols (row notes name them).
  - JP: published 14:35-15:39 JST, current differs from 1D -> live.
  - US: 1D = C close, 5D = R-7 close, current differs from 1D -> live.
  - d1 = 1D col for both JP and US.
- **10 Nov edition: TR 10Y array [33.06, 33.02, 33.03, 32.74, 32.34, 29.83] identical to the 9 Nov edition** (papcopy.log), so its current 33.06 is the 6 Nov close.
  Flagged. [Post-R: the 11 Nov 1D and 17 Nov 5D cols also give 33.06 for 9 Nov, so Bloomberg may simply have printed no new TR 10Y close.]
- **12 Nov (R 12) main edition:**
  - Current col = 11 Nov closes for HU, CZ, TR, IE, IT, PT, ES, DE, FR and UK (equal to the 13 Nov 1D and 19 Nov 5D cols). These rows are after_C, d1 = 1D =
    10 Nov close (equal to the 11 Nov current and 18 Nov 5D cols).
  - **PL:** 5Y/10Y current 5.65/6.15 = Bloomberg 11 Nov holiday prints (1D 5.61/6.13 = 10 Nov; 5D = 4 Nov). The 2Y array is an exact copy of the 11 Nov
    edition's (current 4.83 = 10 Nov). The row is after_C, with d1 = 4.83/5.61/6.13 (c_close_src names the per-tenor columns).
  - **JP:** live 12 Nov (1D = 11 Nov close, 5D = 5 Nov). Its d1 is post-C, so c_close = 1.78/2.11/2.70 from the 11 Nov edition 1D col (June R 5 Jun precedent).
  - **US:** live 12 Nov (5D = 5 Nov close). Its 1D col is the 11 Nov Veterans Day value = the 10 Nov close carried, 4.74/4.82/4.99; c_close is the same.
- **11 Nov edition (alt):**
  - All EU/CEE/TR current cols = 10 Nov closes (C).
  - JP is live (14:42 JST) with 1D = 10 Nov close.
  - US: current = 1D = 4.74/4.82/4.99 (00:42 New York on Veterans Day; 5D = 4 Nov). Treated as live, d1 = C close.
  - The builder uses this edition.
- **13 Nov edition:** the PL 1D col is the 11 Nov holiday print for 5Y/10Y (5.65/6.15) and the carried 10 Nov close for 2Y (4.83). Row note: the 1D change spans
  the holiday.
- **PL generics:**
  - The 2Y generic = OK0129 from 28 Oct. BBG 2Y minus PS0728 fixing is +11/+4 on 26/27 Oct, then +35..+46. BBG minus OK0129 is +2..+7 (+13 on 9 Nov).
  - 5Y = PS1031 (BBG minus fixing -1..+4); 10Y = DS0436 (-1..+3).
  - The 2Y 5D col of the 2-4 Nov editions (dated 23, 26 and 27 Oct) and all 2Y 1M/3M/12M cols refer to PS0728 or older 2Y lines. Per-R ranges are in each PL row
    note, computed only up to C.
- **Identical consecutive rows** (papcopy.log, 23 Oct-24 Nov):
  - In scope: JP 10Y 2 -> 3 Nov (holiday), TR 10Y 9 -> 10 Nov (flag), PL 2Y 11 -> 12 Nov (holiday).
  - October (outside): HU 23 -> 26 Oct, CZ/TR 28 -> 29 Oct, TR 29 -> 30 Oct.
- **Cross-check** (scripts/xcheck.py, editions 23 Oct-24 Nov): **0 conflicts for every C in scope**, once the 23 Nov edition's JP cols are dropped (build.py).
  On 23 Nov (a Japanese holiday) those cols are shifted by one day: their 5D = the 16 Nov close, not 13 Nov.
  - The calendar treats, e.g., US 11 Nov, JP 3 Nov and CZ 28 Oct as market holidays. Overrides: PL 2Y in the 12 Nov edition = 10 Nov; TR 10Y in the 10 Nov edition =
    6 Nov; US 11 Nov edition live.
  - The 9 conflicts xcheck.log still lists involve the 23 Nov edition (JP 13/19 Nov; US 16 Nov 1-2bp, part 2) or TR 27 Oct (October). None is in scope.
  - build.py asserts every c_close against the consensus.
- **BBG PL generic minus PAP last quote** (2Y/5Y/10Y, bp):
  - 30.10 +5/+1/+1; 02.11 +5/+1/+2; 03.11 +4/+1/0; 04.11 +2/0/-1; 05.11 +6/+2/+1; 06.11 +5/+1/+1; 09.11 +6/+1/+1; 10.11 +4/+1/+1
  - **12.11 +7/+4/+3 (early 15:35 piece)**; 13.11 -2/-1/-1 (early 15:36 piece).
- **US C closes** (d1; the builder uses the Treasury curve): 30 Oct 4.59/4.72/4.93; 2 Nov 4.59/4.71/4.91; 3 Nov 4.63/4.76/4.96; 4 Nov 4.58/4.69/4.89; 5 Nov
  4.46/4.60/4.83; 6 Nov 4.51/4.64/4.86; 9 Nov 4.56/4.68/4.88; 10 Nov 4.74/4.82/4.99 (11 Nov Veterans Day: no close); 12 Nov 4.88/4.97/5.13; 13 Nov
  4.84/4.96/5.14.

## C. PAP Dzień na FX/FI (last piece on C)
Each quote time is checked against the previous-session column of the next piece. build.py asserts EUR/PLN and the three bond yields, and the weekday label
where printed.

| C | published | quotes | EURPLN | USDPLN | 2Y OK0129 | 5Y PS1031 | 10Y DS0436 | |
|---|---|---|---|---|---|---|---|---|
| 30.10 | 16:57 | 16:40 | 4.4030 | 3.9446 | 4.98 | 5.82 | 6.33 | next: 2 Nov 09:15 "piątek 16:40"; the 30 Oct 09:22 piece's 09:12 OK0129 "5,09*" = "*dane z 29.10.2026" |
| 02.11 | 17:02 | 16:40 | 4.4197 | 3.9464 | 4.98 | 5.81 | 6.33 | pieces 09:15, 11:22 (no table), 17:02; next: 3 Nov 09:31 column "16:40" (no weekday row) |
| 03.11 | 17:05 | 16:50 | 4.4096 | 3.9392 | 4.91 | 5.73 | 6.26 | next: 4 Nov 09:19 "wtorek 16:50" |
| 04.11 | 17:10 | 16:50 | 4.3977 | 3.9143 | 4.82 | 5.65 | 6.18 | next: 5 Nov 09:19 "środa 16:50" (rounded 4,398); Erste close 73 pips lower (flag R 5) |
| 05.11 | 17:20 | 17:00 | 4.3975 | 3.9172 | 4.72 | 5.55 | 6.08 | next: 6 Nov 09:22 "czwartek 17:00" |
| 06.11 | 17:27 | 17:05 | 4.3926 | 3.9396 | 4.82 | 5.62 | 6.13 | next: 9 Nov 09:51 "piątek 17:05" |
| 09.11 | 17:15 | 17:00 | 4.3870 | 3.9188 | 4.79 | 5.61 | 6.13 | next: 10 Nov 09:26 "pon. 17:00" |
| 10.11 | 17:13 | 16:50 | 4.3978 | 3.9407 | 4.79 | 5.60 | 6.12 | no pieces on 11 Nov; next: 12 Nov 09:22 "wtorek 16:50" |
| 12.11 | 15:46 | 15:35 | 4.4061 | 3.9738 | 4.86 | 5.67 | 6.19 | **early; 7/4/3bp below BBG: flag R 13**; next: 13 Nov 09:18 "czwartek 15:35" (BondSpot 4.89/5.72/6.22) |
| 13.11 | 15:42 | 15:36 | 4.4060 | 3.9881 | 4.97 | 5.80 | 6.31 | early; BBG -2/-1/-1 (note only); next: 16 Nov 09:23 "piątek 15:36" |

- **2Y benchmark:** OK0129 from the 28 Oct 09:28 morning piece (09:25 quote "5,08*", footnote "*zmiana benchmarku"). Its previous columns 4.67/4.75 are PS0728
  quotes under the new label. OK0129 appears in every piece to 18 Nov.
- 5Y PS1031 (since 14 Sep) and 10Y DS0436 (since 12 May) appear in every piece.
- pap_close.bonds (OK0128/PS0131/DS1035) is null for every R (key set kept). URLs are in curves.json under pap_close.url.

## Flags (by R)
- 2 Nov: none. (PL row note: 2Y roll on 28 Oct.)
- 3 Nov: none. (JP/US date-stamped 02.11 on the Japanese holiday: row notes.)
- 4 Nov: PAP table JP d1 = 2 Nov close (Japanese holiday on C).
- 5 Nov: Erste EUR/PLN close 73 pips below PAP 16:50 (kept).
- 6 Nov: Erste note: US IRS 4Y 4.71 out of line (kept).
- 9 Nov: none.
- 10 Nov: PAP table TR 10Y not refreshed (6 Nov print).
- 12 Nov:
  - Erste header 11.11: PL IRS/FRA = 10 Nov carried (read); US/EZ IRS derived; CDS/spread/EUR/PLN null.
  - PAP table: main edition after_C + alt 11 Nov edition (Veterans Day).
- 13 Nov: Erste late upload 13:04 (values used); PAP close note: early 15:35 piece, 7/4/3bp below BBG.
- 16 Nov: Erste FX block stale (eurpln_close null; session leaves null except the fixing). (Late upload 09:07 recorded only.)
- Flag strings start with "Erste", "PAP table" or "PAP close note".
- **Not flagged (notes only):**
  - Erste spread +6/+7 vs the BBG gap (03.11, 12.11)
  - EUR/PLN +31 pips (03.11) and -25/-24 pips vs the early PAP pieces
  - the 13 Nov early piece (-2/-1/-1)
  - the unstamped editions
  - the 13 Nov edition PL 1D col dated 11 Nov
  - Erste 2L label (PS0728 printed over OK0129-like levels)

## Gaps
- IRS 7Y null for all R.
- R 12 Nov:
  - cds5y and pl_bund_10y null.
  - eurpln_close null; eurpln_session all null. The C-dated alternatives are pap_close.eurpln 4.3978 (16:50) and NBP 4.3895.
- R 16 Nov: eurpln_close null; session min/max/open/close null (fixing 4.407 kept). Alternative: pap_close.eurpln 4.4060 (15:36, early).
- Derived (not directly read): R 12 Nov usd_irs/eur_irs (+-1bp; from the R-dated daily itself, not a later one).
- Not C-dated (labelled, flagged): JP c_close R 4 Nov (2 Nov); TR 10Y c_close R 10 Nov (6 Nov print).
- PAP closes of 12 and 13 Nov are early pieces (15:35/15:36).
- Nothing filled from memory. No post-window commentary used. Later dailies, editions and pieces were read only for C-dated table values or to confirm which
  session a block reflects.

## Note for downstream (build_specs / write_facts)
- **ERSTE special case needed for R 2026-11-12.** The builder writes header = C = "10.11.2026", but the table is headed 11.11.2026. Suggested wording:
  `_d('12 Nov 2026', " (tables headed 11.11.2026, Polish holiday: PL IRS and FRA carry change 0, i.e. the 10 Nov closes; US/EUR IRS are 10 Nov levels derived from the change column, +-1bp; CDS and the 10Y spread not C-dated)")`
  plus header="11.11.2026 (10 Nov closes carried)".
- R 12 Nov: cds5y/pl_bund_10y are null, so write_facts drops the CDS/spread sentence. The PAP table comes from the 11 Nov 06:42 edition (the builder picks it
  automatically). The spec text "PAP/Bloomberg table published 2026-11-11 06:42" is correct (inside the window).
- R 13 Nov: the Erste daily went online at 13:04 (after the open); its levels are C closes. pap_close is the early 15:35 piece, 7bp below BBG on the 2Y.
- R 16 Nov: eurpln_close is null (stale Erste FX block); use pap_close.eurpln if a C EUR/PLN close is needed.
- R 10 Nov: the Bloomberg TR 10Y (33.06) is the 6 Nov print.
- R 4 Nov: Japan yields = 2 Nov (holiday on C); not used by the builder.
- pap_close.y2 = OK0129, y5 = PS1031, y10 = DS0436 for every R. The Bloomberg 2Y generic is OK0129-based for every C in scope, but its 1M/3M/12M (and for
  R 2-4 Nov its 5D) comparisons mix in PS0728 (about 40bp lower), so do not quote 2Y monthly changes from the table without that caveat.

## Coordinator watch items (checked)
- **12 Nov issue after the 11 Nov holiday:**
  - Erste: no 11 Nov daily (archive and probes). The 12 Nov daily heads its tables 11.11.2026, handled as May R 4 (see A).
  - PAP: an 11 Nov edition exists (06:42) and is used as the alt; the 12 Nov edition carries 11 Nov closes; the US row shows Veterans Day (10 Nov close carried).
- **2 Nov issue after the weekend (C 30 Oct, month-end):** headed 30.10.2026 on both tables, chain clean. The PAP 2 Nov edition is stamped 30.10 (JP/US live
  06:32). pap_close is 30 Oct 16:40 (confirmed by the 2 Nov 09:15 "piątek 16:40").
- **CET:** all times are Warsaw local (CET = UTC+1 from 25 Oct). PDF CreationDate is converted (+01'00'). JST = CET+8 and New York = CET-6 from 1 Nov
  (used in row notes).
- **Benchmarks:**
  - PS1026 matured 25 Oct; it is not in any table used here.
  - 2Y: Bloomberg generic and PAP FX/FI switched to OK0129 on 28 Oct (before my window).
  - 5Y PS1031 / 10Y DS0436 unchanged.
  - Erste labels unchanged (2L PS0728 printed over OK0129-like levels from 02.11; not used).
- **US Veterans Day (11 Nov):** no US C in scope. The Erste 11.11 US block is a holiday quote (derived back to 10 Nov). The PAP US 1D col of the 12 Nov edition
  = 10 Nov close.
