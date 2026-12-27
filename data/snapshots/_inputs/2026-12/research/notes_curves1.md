# Working notes: December 2026 curves, part 1 (R 1-4, 7-11 Dec; C 30 Nov, 1-4, 7-10 Dec)
Output: curves.json in this folder, keyed by R (9 R). Same schema as 2026-11/research/curves_pap_1.json (and _2). Top-level key order: C, irs, fra, cds5y,
pl_bund_10y, eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src, irs_gap_note, [flags], pap_table, pap_close. No alt-edition key, no after_C row.

**Schema check (schema_check.log): 0 errors, 0 notices.** scripts/schema_check.py checks the top-level key order (optional `flags` right after `irs_gap_note`),
the key order of every dict (irs, fra, eur_irs, usd_irs, eurpln_session, irs_src, pap_table, rows with the optional `note` last, d1, pap_close, bonds), the row
codes/order, list shapes and every leaf type per generalized path against the November curves_pap_1 + curves_pap_2 (primary), with Jan-Oct 2026 curves_pap files as
precedent pool (not needed: every path/type/order occurs in November).
- Every null leaf has a November precedent: cds5y, pl_bund_10y, eurpln_close, all eurpln_session leaves and irs_src.fx_header_date null = Nov R 12 (and Sep R 25).
- Template paths absent here: only the alt edition `pap_table_1111_edition` (288 paths) and the after_C `d1` dicts of EU/CEE/TR rows (33), both Nov R 12 only.

**Builder replay (sim_builder.log): 0 mismatches.** scripts/sim_builder.py replays the curves part of 2026-11/tools/build_specs_nov.py (it first asserts that the
replayed lines are still in that file): edition pick (alt if the main table has more than 3 after_C rows), PLN rows only, live rows dropped, after_C ->
[d1, None] + arr[2:], row stamps ('not stamped'), US from the coordinator's SP/dec/raw/core_<C>.json (max date <= C), irs/fra/cds5y/pl_bund_10y/pap_close
pass-through; plus the write_facts_nov.py uses (FRA 1x4..9x12 formatted :.2f; CDS/spread sentence only if both truthy).
- For every PLN row/tenor of all 9 R (297 values) the value reaching the spec's close column equals c_close. Main edition in every R (0 after_C rows).
- The Treasury curve date equals C for every R (no US holiday). irs: '7' null, the rest floats; all six FRA floats in every R (R 11 derived); pap_close floats.
- CDS/spread sentence: kept for R 1-10, dropped for R 11 (cds5y/pl_bund_10y null).

build.py asserts 1169 checks (build.log). Full offline rerun from dl/ on 27 Dec: curves.json byte-identical.

Optional keys used: `flags` (R 7, 8, 11), row `note` (every row), `pap_close.note`.

**Content-level summary**
- **R 11 Dec (C 10 Dec): NO ERSTE DAILY DATED 11 DEC -> irs/fra/eur_irs/usd_irs DERIVED from the 14 Dec daily (11.12.2026 level minus change column, +-1bp);
  cds5y, pl_bund_10y, eurpln_close, eurpln_session NULL.** Sep R 25 precedent (no table headed C). Flagged. Details in A.
- **Late Erste uploads: R 7 Dec 09:01:27 (PDF created 09:00:32 CET, after the open) and R 8 Dec 09:04:05 (created 08:53:02).** Flagged as in November part 2;
  values used.
- Every other R: R-dated daily, both headers = C, chain clean, nothing stale, reprinted or mislabelled. No US/UK/PL/JP/CZ/HU/TR holiday on any C.
- PAP tables: every R edition unstamped and published 06:34-07:49 (before the open); EU/CEE/TR current col = C close (confirmed by the next edition's 1D col and
  the 5D col a week later), JP/US live in every edition (d1 used). Cross-check: 0 conflicts for every C in scope once the stale TR 10Y arrays of the 15/16 Dec
  editions (post-window copies of the 14 Dec array) are excluded.
- pap_close: two FX/FI pieces on every C; the afternoon piece is used, its quote time confirmed by the next morning piece's previous-session column.
  **From the 4 Dec afternoon piece PAP Biznes drops the "Dzień na FX/FI" title prefix** (except both 7 Dec pieces and the 8 Dec morning piece); same table, same
  chain. Benchmarks unchanged: 2Y OK0129, 5Y PS1031, 10Y DS0436.

Raw parses: erste_raw_all.json (dailies 30 Nov-14 Dec), erste_meta.json (ids, URL stamps, CreationDate, Last-Modified), paptab_raw.json (PAP tables 23 Nov-18 Dec),
xcheck_obs.json, fx_raw.json (FX/FI pieces 27 Nov-11 Dec).
Logs: erste_parse.log, meta.log, stale.log, paptab_parse.log, xcheck.log, papcopy.log, fxparse.log, spreadcheck.log, benchcheck.log, build.log, schema_check.log,
sim_builder.log.

Downloads (all fetched 27 Dec 2026, HTTP 200 unless noted):
- dl/erste_archiwum.html (own fetch, 5.26 MB, first try 200; groups 11-2026 and 12-2026 parsed into dl/ids_all.tsv), dl/ids_fetch.tsv, dl/erste_fetch.log.
- dl/erste: 10 PDFs (30 Nov base, 1-4, 7-10 Dec, 14 Dec for the R 11 derivation) + .hdr + pdftotext -layout .txt.
- dl/probe: unlisted ids 169940-169947 and 169949-169975 (probe.log).
- dl/si/tab: tYYYYMMDD = 200, xYYYYMMDD = 404 (weekends), 23 Nov-18 Dec; fetch.log (connection resets, retried).
- dl/si/list: listing pages 26-70 (p41 needed a second run), all_links.txt. dl/si/fx: 24 pieces (fx_slugs.txt, candidates.txt, fetch.log).
- dl/nbp: NBP table A EUR/USD 26 Nov-14 Dec (api.nbp.pl).
- BondSpot fixings and the US Treasury curve: the coordinator's SP/dec/raw/bondspot_*.json and core_*.json (read only).
- Not reachable: web.archive.org (Temporarily Offline / connection reset), so the archive page could not be checked as of 11 Dec.

Scripts (scripts/; all rebuilt from scratch): ids.py, fetch_erste.sh, erste.py (page-2 tables; first N numbers per line, chart-legend lines skipped), meta.py
(CreationDate D:...+01'00' -> UTC; asserts URL stamp = Last-Modified + 1 h), stale.py, fetch_tab.sh, paptab.py, xcheck.py (as-of model), papcopy.py,
fetch_list.sh, fetch_fx.sh, fxparse.py, spreadcheck.py, benchcheck.py, build.py, schema_check.py, sim_builder.py.

Run (W = this folder, RAW = SP/dec/raw, I = repo data/snapshots/_inputs):
1. `python3 -I scripts/ids.py dl/erste_archiwum.html 11-2026,12-2026 > dl/ids_all.tsv; scripts/fetch_erste.sh dl/ids_fetch.tsv dl/erste` (+ pdftotext -layout)
2. `python3 -I scripts/erste.py dl/erste erste_raw_all.json > erste_parse.log; python3 -I scripts/meta.py . > meta.log; python3 -I scripts/stale.py erste_raw_all.json > stale.log`
3. `scripts/fetch_tab.sh 2026-11-23 2026-12-18 dl/si/tab; python3 -I scripts/paptab.py dl/si/tab paptab_raw.json > paptab_parse.log;
   python3 -I scripts/xcheck.py paptab_raw.json xcheck_obs.json > xcheck.log; python3 -I scripts/papcopy.py paptab_raw.json > papcopy.log`
4. `scripts/fetch_list.sh 26 70 dl/si/list; scripts/fetch_fx.sh dl/si/fx/fx_slugs.txt dl/si/fx; python3 -I scripts/fxparse.py dl/si/fx fx_raw.json > fxparse.log`
5. `python3 -I scripts/spreadcheck.py . > spreadcheck.log; python3 -I scripts/benchcheck.py . RAW > benchcheck.log`
6. `python3 -I scripts/build.py . RAW > build.log`
7. `python3 -I scripts/schema_check.py curves.json --primary I/2026-11/research/curves_pap_1.json I/2026-11/research/curves_pap_2.json --precedent I/2026-0*/research/curves_pap*.json I/2026-10/research/curves_pap*.json > schema_check.log;
   python3 -I scripts/sim_builder.py curves.json RAW I/2026-11/tools > sim_builder.log`

## Sources / access (all fetched 27 Dec 2026)

**Erste archive** (https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum; no CloudFront 504 this time). Group "12-2026" lists one daily per Polish business
day 1-4, 7-10, 14-18, 21-23 Dec. **There is no item dated 11 Dec** (and no "11-12-2026" string anywhere on the page).
- Ids: 30-11 169926 (chain base, C 27 Nov); 01-12 169931, 02-12 169932, 03-12 169934, 04-12 169936, 07-12 169939, 08-12 169945, 09-12 169946, 10-12 169948;
  14-12 169962 (R 11 derivation only).
- Unlisted ids probed (probe.log): 169940-169944 (7 Dec: Erste TFI infographics/fund-sales xlsx/weekly comment, MAKROskop 2027 PDF), 169947 (promo terms, 9 Dec),
  169949-169953 (Erste TFI financial statements, uploaded 10 Dec 19:14-21:34 GMT), 169954-169955 (brokerage regulations, 11 Dec 12:44/12:52 GMT), 169956 (fee
  table, 16 Dec), 169957 (insurance, 19 Dec), 169958-169961 (transaction-confirmation templates FLOOR/IRS/CIRS/CAP, 11 Dec 14:10-14:15 GMT), 169963-169975 (14 Dec
  documents). **No daily among them.**
- Download URL https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (curl -L, browser UA); irs_src.url carries the archive's time<stamp> form.
- Every daily: 4 pages, Author "stephan", Producer "Microsoft Word dla Microsoft 365", bid footnote and "Źródło: LSEG, Datastream" (asserted). Filenames
  "Codziennik_pl_<ms epoch>.pdf" except the 14 Dec daily ("dzienny261214.pdf").

**PDF CreationDate (UTC) / URL upload stamp (CET).** Raw CreationDate "+01'00'" converted; URL stamp = HTTP Last-Modified + 1 h (asserted).
- base 30 Nov 07:55:36Z / 08:56:43
- 1 Dec 07:42:57Z / 08:45:29; 2 Dec 07:44:12Z / 08:45:56; 3 Dec 07:29:55Z / 08:30:24; 4 Dec 07:39:06Z / 08:41:02
- **7 Dec 08:00:32Z / 09:01:27 (created 09:00:32 CET and uploaded 1 min after the open; flagged)**
- **8 Dec 07:53:02Z / 09:04:05 (4 min after the open; flagged)**
- 9 Dec 07:25:24Z / 08:31:29; 10 Dec 07:33:53Z / 08:39:30
- (14 Dec 07:50:23Z / 09:04:16: used only for the R 11 derivation, published after R)

**Header formats.** dd/mm/yyyy with decimal points in the dailies of 30 Nov, 1, 2, 7, 8, 9, 10 Dec; dd.mm.yyyy with decimal commas in those of 3, 4 and 14 Dec.
The rate-table header and the FX "Poprzednia sesja" header equal C in every R-dated daily (asserted).

**NBP API table A** (C-dated). EUR: 232/A 4.4732 (30 Nov), 233/A 4.4522, 234/A 4.4320, 235/A 4.4418, 236/A 4.4490 (4 Dec), 237/A 4.4395 (7 Dec), 238/A 4.4382,
239/A 4.4513, 240/A 4.4515 (10 Dec), [241/A 4.4788 (11 Dec)]. USD: 4.1031, 4.0779, 4.0808, 4.1002, 4.1175, 4.0919, 4.0913, 4.0958, 4.0965. **Every Erste EUR and USD
fixing equals the NBP fixing of the header date** (asserted).

**strefainwestorow listing** (https://strefainwestorow.pl/wiadomosci?page=N, 27 Dec 2026). Pages by date: 27 Nov 64-66; 30 Nov 60-63; 1 Dec 57-60; 2 Dec 54-57;
3 Dec 51-54; 4 Dec 48-51; 7 Dec 44-48; 8 Dec 40-44; 9 Dec 37-40; 10 Dec 33-37; 11 Dec 30-33; 14 Dec 26-30. Frequent connection resets (curl retried; all 200).

**PAP table** /wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw-tabela: an edition for every weekday 23 Nov-18 Dec; weekend dates 404.

**FX/FI pieces**: two per C (morning 09:10-09:42, afternoon 16:50-17:38). Slugs: "dzien-na-fxfi-..." up to the 4 Dec morning piece, both 7 Dec pieces and the 8 Dec
morning piece; the 4 Dec afternoon piece and every piece from the 8 Dec afternoon on carry only a headline (e.g. "zloty-wyraznie-oslabia-sie-eurpln-powraca-do-4455"),
found by keyword in the listing and identified by the PAP Biznes FX/FI quote table (EUR/PLN, USD/PLN, CHF/PLN, EUR/USD, OK0129, PS1031, DS0436) and by the
previous-session chain. The 11 Dec 15:37 "przecena-akcji-wspiera-obligacje..." piece has no table (not an FX/FI piece; not used). Only quote tables were read.

## A. Erste tables (main values in curves.json)
- **Coverage.** R 1-10: R-dated daily, direct reads. R 11: derived (below). IRS 7Y not published: null with the standard irs_gap_note in every R.
- **Chain and change columns** (stale.log, build.py). Chain 27/11 -> 30/11 -> 01/12 -> 02.12 -> 03.12 -> 04/12 -> 07/12 -> 08/12 -> 09/12 -> [10.12 missing] -> 11.12.
  - The 8 clean transitions 27/11 -> 09/12: every IRS (PL/US/EZ), FRA, WIBOR, bond, spread and FX change column matches the day-on-day difference within +-1bp
    (216 IRS/FRA cells asserted); no page-2 copy (md5), no FX block repeated, at most one identical IRS/FRA cell per transition.
  - Only misses: the CDS change column (always 0; e.g. FR/HU/IT 43/83/31 -> 41/81/29 on 30/11, FR 41 -> 36 on 03.12). 5-6 of the 8 CDS rows are flat day to day
    (1bp steps); PL CDS 62, 62, 61, 61, 61, 61, 61, 62 (C 30 Nov-9 Dec), [60 on 11.12].
  - 09/12 -> 11.12 spans two sessions: PL IRS differences -1/-5/-6/-8/-9/-10/-9 vs printed changes -2/-1/-2/-3/-4/-3/-4 (US -2..-7 vs 0..-3, EZ -2..-5 vs 0..-2;
    FRA, bonds, spread likewise), i.e. the 14 Dec change columns are measured from unprinted 10 Dec levels.
- **R 11 Dec (C 10 Dec): derived, flagged.**
  - No daily dated 11 Dec in the archive or among the unlisted ids (above); the last table published before R is the 09/12 table (R 10 Dec).
  - Derived 10 Dec levels = 14 Dec daily (headed 11.12.2026) level minus change column:
    - PL IRS 4.07/4.17/4.21/4.25/4.31/4.50/4.66 (1-10Y): implied 10 Dec moves +1/-4/-4/-5/-5/-7/-5bp; Bloomberg PL 2Y/5Y/10Y -5/-5/-6, BondSpot OK0129/PS1031/DS0436
      -5/-7/-8, PAP close -6/-6/-7 (16:30 -> 17:05).
    - FRA 3.88/3.94/4.05/4.13/4.05/4.17 (+1/+2/0/-3/+2/+2).
    - US IRS 4.93/4.90/4.83/4.78/4.75/4.77/4.80 (-2..-4; Bloomberg UST -4/-4/-4; Treasury par curve 0/0/+1).
    - EZ IRS 3.27/3.26/3.22/3.20/3.19/3.19/3.23 (-2..-4; Bloomberg Bund -1/-3/-3).
  - cds5y and pl_bund_10y null (CDS change column always 0; spread left null by rule). Derivable spread 291 - 3 = 288 vs a Bloomberg gap of 286 (+2; +3..+5 on
    every other day): reference only, in the flag.
  - eurpln_close and eurpln_session null (no FX change column). C-dated alternatives: pap_close.eurpln 4.4781 (17:05), NBP 240/A 4.4515.
  - irs_src = the 14 Dec daily: header_date "derived 10.12.2026 (...)", fx_header_date null, upload marked "published 14 Dec, after R".
- **Erste PL-Bund spread vs Bloomberg PL10Y-DE10Y gap** (spreadcheck.log; Erste/BBG): [27/11 284/280 base]; 30/11 284/281; 01/12 283/280; 02.12 281/278;
  03.12 284/279; 04/12 291/287; 07/12 295/291; 08/12 295/291; 09/12 292/289; [11.12 291/288]. Erste +3..+5bp above BBG every day; the implied Bund leg (10L - spread)
  is within 1bp of the BBG DE 10Y every day; FR/ES/IT/PT/IE spreads within -1..+2bp of their BBG equivalents (HU +5..+8). Note only.
  - The 04/12 spread jump (+7) comes from the Bund leg (BBG DE 10Y 3.30 -> 3.23) with the PL 10Y flat.
- **EUR/PLN close, Erste vs the last PAP quote of C** (pips): 30/11 -24 (17:10); **01/12 -32 (16:50)**; 02.12 -1; 03.12 -9; 04/12 -8; 07/12 +14; 08/12 -16 (16:35);
  09/12 -2 (16:30). Every PAP quote lies inside Erste's session min-max (asserted). 01/12 noted in pap_close.note (>= 30 pips), not flagged (November part 2 left 32/43
  pips unflagged; September flagged only a quote outside the plausible range).
- **Erste bond table (not used):** labels OK0129 (2L) / PS1031 (5L) / DS0436 (10L) in every daily (asserted; relabelled in the 25 Nov daily). Levels minus BondSpot
  fixings: 2L +1..+6bp, 5L +8..+11, 10L +4..+7 (benchcheck.log).
- **R 7 Dec (header 04/12):** PL IRS -1..0 and bond changes 0/0/0 with the PL 10L 6.13 -> 6.14: a flat PL day (BBG -1/+2/+1, BondSpot 0/+2/0, PAP -1/+1/+1), not stale
  (EZ 0..-5, US -5..-9, spread +7, FX fresh). Not flagged.

## B. PAP/Bloomberg tables
- **Columns:** date-headed current col (= edition date), 1D, 5D, 1M, 3M, 12M (HU 3Y). **No stamp column in any edition 23 Nov-18 Dec** (stamp null).
- **R editions:** 1 Dec 06:50, 2 Dec 06:36, 3 Dec 06:34, 4 Dec 07:49, 7 Dec 06:40, 8 Dec 06:40, 9 Dec 06:40, 10 Dec 06:38, 11 Dec 07:46. All before 09:00 of R; no edition
  between C and R (5-6 Dec 404), so no after_C row and no alt edition. intraday_on_C false everywhere.
- **As-of model** (scripts/xcheck.py; Sep/Nov notes): EU/CEE/TR current = close of A (previous weekday = C), 1D = weekday before A, 5D = A - 7 days. JP/US live:
  current = quote on R (excluded), 1D = C close (d1), 5D = close of R - 7. Each R row's c_close is asserted equal to every other edition column dated C (build.py)
  and the row notes name the next edition's 1D col and the 5D col a week later. No overrides needed in December (the three in the code are November's).
- **JP:** live in every edition (current differs from 1D); 14:34-14:50 JST (session open) or 15:46-15:49 JST on 4 and 11 Dec (after the 15:00 close).
- **US:** live in every edition (1D = C close, 5D = R-7 close). **8 Dec edition (06:40 = 00:40 New York): current col = 1D col** (4.79/4.83/4.99): no change yet;
  row note only (Nov R 26 precedent). d1 vs Treasury par curve within 0-3bp (11 Dec edition 1D 4.75/4.76/4.91 vs Treasury 10 Dec 4.78/4.78/4.93).
- **Cross-check (xcheck.log), editions 23 Nov-18 Dec: 4 conflicts, all TR 10Y and all caused by post-window stale copies.** The 15 and 16 Dec editions print the TR
  10Y array [34.47, 34.65, 34.76, 33.23, 31.72, 28.52] identical to the 14 Dec edition (papcopy.log), so their 5D cols conflict with 7 Dec (34.84) and 8 Dec (34.51).
  Those cols are excluded in build.py; the R 8/R 9 TR 10Y c_close is confirmed by the next edition's 1D col only (row notes). No in-scope array is a copy.
- **Identical consecutive closes:** none for all three tenors of a country within C 27 Nov-10 Dec. Single tenors are flat often (e.g. TR 2Y/10Y 3 Dec = 4 Dec, TR 10Y
  9 Dec = 10 Dec; PL 2Y 4.68 on 1, 2 and 3 Dec while the BondSpot OK0129 fixing moved +4/-5 and PAP +1/-4 - Erste's LSEG 2L is also flat, 4.67/4.67/4.66, so both
  vendor quotes agree): notes only.
- **PL generics** (benchcheck.log): BBG 2Y - OK0129 fixing +2..+7bp, 5Y - PS1031 +1..+4, 10Y - DS0436 +1..+3 on 30 Nov-10 Dec; BBG 2Y - PS0728 +28..+41. No roll.
  From R 1 Dec the 2Y 1M col (one month before C) is after the 27-30 Oct roll (OK0129); 3M/12M still PS0728 or older (PL row note).
- **BBG PL generic minus PAP last quote** (2Y/5Y/10Y, bp): 30.11 +4/+1/+2; 01.12 +4/+1/+1; 02.12 +3/+1/+2; 03.12 +7/+1/+1; 04.12 +7/+2/+1; 07.12 +4/0/+1; 08.12
  +5/+1/+2; 09.12 +4/0/0; 10.12 +5/+1/+1 (asserted within -2..+8).
- **US C closes** (BBG d1 / Treasury par): 30 Nov 4.76/4.78/4.95 / 4.74/4.76/4.93; 1 Dec 4.85/4.90/5.06 / 4.84/4.89/5.06; 2 Dec 4.86/4.91/5.06 / 4.86/4.91/5.07;
  3 Dec 4.88/4.94/5.09 / 4.86/4.92/5.08; 4 Dec 4.80/4.85/5.01 / 4.79/4.85/5.01; 7 Dec 4.79/4.83/4.99 / 4.79/4.84/5.01; 8 Dec 4.83/4.87/5.02 / 4.83/4.85/5.01;
  9 Dec 4.79/4.80/4.95 / 4.78/4.78/4.92; 10 Dec 4.75/4.76/4.91 / 4.78/4.78/4.93. The builder uses the Treasury curve (date = C every R).

## C. PAP FX/FI (last piece on C)
Each quote time is checked against the previous-session column (2nd column) of the next morning piece; build.py asserts EUR/PLN and USD/PLN (within 0.0005: the
morning piece sometimes drops trailing digits, e.g. "4,43" for 4.4304, "4,446" for 4.4458), OK0129, PS1031, DS0436 (exact) and the weekday label.

| C | published | quotes | EURPLN | USDPLN | 2Y OK0129 | 5Y PS1031 | 10Y DS0436 | pieces on C / next piece |
|---|---|---|---|---|---|---|---|---|
| 30.11 | 17:27 | 17:10 | 4.4660 | 4.1063 | 4.55 | 5.47 | 6.04 | 09:16, 17:27; next 1 Dec 09:41 "pon. 17:10" |
| 01.12 | 17:13 | 16:50 | 4.4418 | 4.0829 | 4.64 | 5.53 | 6.11 | 09:41, 17:13; next 2 Dec 09:17 "wtorek 16:50"; Erste close 32 pips lower (note) |
| 02.12 | 17:13 | 16:50 | 4.4304 | 4.0817 | 4.65 | 5.50 | 6.07 | 09:17, 17:13; next 3 Dec 09:21 "środa 16:50" (4,43) |
| 03.12 | 17:17 | 17:05 | 4.4387 | 4.0984 | 4.61 | 5.48 | 6.08 | 09:21, 17:17; next 4 Dec 09:12 "czwartek 17:05" |
| 04.12 | 17:38 | 17:10 | 4.4490 | 4.1044 | 4.60 | 5.49 | 6.09 | 09:12, 17:38 (no "Dzień na FX/FI" prefix); next 7 Dec 09:12 "piątek 17:10" |
| 07.12 | 17:15 | 16:50 | 4.4258 | 4.0729 | 4.65 | 5.51 | 6.12 | 09:12, 17:15; next 8 Dec 09:42 "pon. 16:50" |
| 08.12 | 16:52 | 16:35 | 4.4550 | 4.1068 | 4.59 | 5.45 | 6.07 | 09:42, 16:52 (no prefix); next 9 Dec 09:10 "wt. 16:35" |
| 09.12 | 16:50 | 16:30 | 4.4458 | 4.0832 | 4.57 | 5.43 | 6.06 | 09:10, 16:50 (no prefix); next 10 Dec 09:11 "środa 16:30" |
| 10.12 | 17:29 | 17:05 | 4.4781 | 4.1495 | 4.51 | 5.37 | 5.99 | 09:11, 17:29 (no prefix); next 11 Dec 09:14 "czwartek 17:05"; no Erste close (R 11) |

- Benchmarks: OK0129/PS1031/DS0436 in every piece 27 Nov-11 Dec; no "*" footnote in any piece (no benchmark change, no stale-quote marker).
- No early piece (all quotes 16:30-17:10). pap_close.bonds (OK0128/PS0131/DS1035) null for every R (key set kept). URLs in curves.json under pap_close.url.

## Flags (by R)
- 1-4 Dec: none.
- 7 Dec: Erste late upload (09:01:27; PDF created 09:00:32 CET, after the open).
- 8 Dec: Erste late upload (09:04:05; PDF created 08:53:02).
- 9, 10 Dec: none.
- 11 Dec: Erste no daily dated R / no table headed 10.12: irs/fra/eur_irs/usd_irs derived from the 14 Dec daily; cds5y, pl_bund_10y, eurpln_close, eurpln_session null.
- Flag strings start with "Erste" as before.
- **Not flagged (notes only):** the TR 10Y R 8/R 9 confirmations (post-window stale copies), the 8 Dec US current = 1D, the 01/12 EUR/PLN 32-pip gap, flat single tenors,
  the R 7 flat PL day, the unprefixed FX/FI titles.

## Gaps
- IRS 7Y null for all R.
- R 11 Dec: cds5y, pl_bund_10y null; eurpln_close null; eurpln_session all null (alternatives: pap_close.eurpln 4.4781 at 17:05, NBP 4.4515).
- Derived (not directly read; from a daily published after R): R 11 irs/fra/eur_irs/usd_irs (+-1bp).
- Nothing filled from memory. No commentary used. Later dailies, editions and pieces were read only for C-dated table values (the R 11 derivation, the 1D/5D
  confirmations, the next-morning previous-session columns).

## Note for downstream (build_specs / write_facts)
- **ERSTE special case needed for R 2026-12-11.** The builder writes header = C = "10.12.2026" and "read from the Erste Codziennik of 11 Dec 2026", but no such
  daily exists. Suggested entry:
  `'2026-12-11': dict(header="derived 10.12.2026 (11.12.2026 levels minus change column)", **_d('14 Dec 2026', " (no daily was published on 11 Dec: LSEG bid levels of 10 Dec derived from the 14 Dec issue's 11.12.2026 levels minus its change column, +-1bp; CDS and the 10Y spread not quoted)"))`
  (the 14 Dec issue is published after R; same treatment as Sep R 25). DERIVED_SPREAD not needed (pl_bund_10y already null); write_facts drops the CDS/spread
  sentence; FRA values exist (derived).
- R 11: eurpln_close null; use pap_close.eurpln (4.4781, 17:05) or the NBP fixing if a C EUR/PLN level is needed.
- R 7 / R 8: Erste dailies went online 1 and 4 min after the open; levels are C closes.
- pap_table is the R edition for every R (no after_C, no alt key); all row stamps print "not stamped". JP/US live rows dropped; US from core_C.json, date = C for every R.
- pap_close.y2 = OK0129, y5 = PS1031, y10 = DS0436 for every R. The Bloomberg PL 2Y generic is OK0129-based (1M col too from R 1 Dec); its 3M/12M cols mix in PS0728.
- The PAP afternoon FX/FI pieces of 4 and 8-10 Dec are headline-only (no "Dzień na FX/FI" prefix); a slug filter on "dzien-na-fxfi" misses them.

## Coordinator watch items (checked)
- No stale or reprinted Erste table in 1-10 Dec; one missing daily (11 Dec) handled as Sep R 25; headers all = C; no mislabelled table.
- No US, UK, PL holiday on any C (also no JP, CZ, HU, TR holiday): no holiday flags. US Treasury date = C for every R.
- CET throughout: PDF CreationDate +01'00' converted; JST = CET+8, New York = CET-6 (row notes).
- Benchmarks at the 27 Nov close and through 10 Dec: 2Y OK0129 (PAP FX/FI and the Bloomberg generic; PS0728 not quoted), 5Y PS1031, 10Y DS0436; Erste labels the same.
