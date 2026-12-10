# Working notes: June 2022 curves, part 2 (R 17, 20-24, 27-30 Jun 2022; C 15, 17, 20-24, 27-29 Jun)
Output: curves_pap_2.json in this folder, keyed by R (10 R). Schema = 2021-12/research/curves_pap_2.json. Top-level key order: C, irs, fra, cds5y, pl_bund_10y,
eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src, irs_gap_note, [flags], pap_table, pap_close (no alt edition key in this part).

**Schema check (schema.log vs 2021-12 curves_pap_1/2; schema_all.log vs 2021-12 + all 2026 curves_pap_1/2): no type errors, no null leaf without precedent.**
The only differences are (1) `pap_close.bonds` keyed OK0724 / PS0527 / DS0432 (deliberate, as in Dec 2021: these are the bonds the June 2022 PAP FX/FI table
quotes; DS1023/PS1026 of the Dec 2021 file are no longer the PAP benchmarks), and (2) `pap_table.rows.HU.d1.y3` (HU after_C on R 17), absent in Dec 2021 but present
in 2026 (Jun/Sep/Nov 2026). The script also lists the top-level R key set (dates differ by construction) and the template's `pap_table_1224_edition` paths (not used).
build.py asserts 90 checks (headers = C, Santander fixing cells = NBP table A of C, PAP quote inside the Santander session min-max, every PAP quote column re-found
in a later piece, the 16/06 PL IRS/bond change columns = 0, etc.).

Content summary
- **Santander dailies exist for every R; tables headed C on 9 of 10 R.** Chain test (stale.log; 45 checks per step: PL/US/EZ IRS, FRA, CDS, 10Y spreads, bonds):
  16/06 -> 17/06 -> 20/06 -> ... -> 29/06 -> 30/06 all 0 misses.
- **R 17 (C 15 Jun) - Corpus Christi.** No daily on 16 Jun (archive group 06-2022 has no 16-06 item). The 15 Jun daily (id 164326, 09:38) is headed 14.06.2022;
  a second 15 Jun item (id 164327, 11:43) is a CPI comment ("Szerokie wzrostowe tendencje w CPI") with no tables. The R-dated daily (id 164329, "Złoty poturbowany
  przez banki centralne") was uploaded 17 Jun **11:57:38** (PDF created 11:33:56 CEST) and its tables are headed **16/06/2022**. In that table every PL IRS and
  every Polish bond change column is 0 (Refinitiv carried the 15 Jun levels over the holiday; 14/06 -> 16/06 PL IRS differs by +1..+6bp, so the change base is
  15 Jun, not the 14/06 table), so **irs = the 16/06 values as printed = 15 Jun levels**. FRA (-1..+2bp), CDS (+2), PL-Bund spread (-5) and EUR/USD IRS moved
  on 16 Jun (offshore/foreign markets), so their **C levels are derived = printed value - printed change** (FRA 7.56/8.12/8.27/8.24/8.34/8.48, CDS 108, spread 624;
  printed 16/06: FRA 7.56/8.11/8.26/8.24/8.35/8.50, CDS 110, spread 619). The 16/06 FX block is a 16 Jun session (EUR/PLN 4.6595-4.7430, close 4.7279 after the
  SNB move) and its EUR fixing cell 4.6951 is NBP 116/A of 17 Jun (USD cell 4.4455 = NBP 115/A of 15 Jun): **eurpln_close and session min/max/open/close NULL**,
  fixing = NBP 115/A 4.6642. Everything is spelled out in the R 17 flags; if the downstream prefers the printed 16/06 values, they are in the flag text.
  Cross-check: 14->15 Jun PL IRS +4/+6/+6/+6/+4/+2/+1bp vs the daily text "krzywa stawek IRS wzrosła o około połowę mniej [niż ~10 pb]"; Santander spread 624 vs
  BBG PL10Y-DE10Y 621 for 15 Jun.
- **Late uploads (URL stamp after 09:00 CEST) on 7 R**: 17 Jun 11:57:38 (177 min), 21 Jun 09:12:41, 22 Jun 09:21:01, 23 Jun 09:16:54, 27 Jun 09:07:40,
  29 Jun 09:11:02, 30 Jun 09:03:12. On time: 20 Jun 08:57:12, 24 Jun 08:58:09, 28 Jun 08:29:40. All PDFs created 08:18-08:50 CEST except 17 Jun.
  Flagged, values used (Dec 2021 / 2026 precedent).
- **PAP/Bloomberg table** (strefainwestorow.pl, 2021-style slug without "-tabela", every weekday): R editions 17 Jun 06:47, 20 06:55, 21 07:09, 22 06:49, 23 06:53,
  24 06:48, 27 06:47, 28 06:58, 29 06:47, 30 06:55 (all before 09:00). Same 13 rows/6 columns as 2021, no stamp column. **A 16 Jun (holiday) edition exists,
  published 12:04**: EU current cols are 16 Jun midday quotes, PL and HU current = 15 Jun close; used only as the C-close source of the live JP/US rows for R 17
  (its 1D col = 15 Jun close) - not added as an alt edition.
- **2022 PAP FX/FI benchmarks: OK0724 (2Y, 3 decimals), PS0527 (5Y), DS0432 (10Y)** in every piece 15 Jun - 1 Jul. Santander's own bond table still labels
  DS1023 (2L) / DS0726 (5L) / DS0432 (10L) (not used).

## Sources / access (all fetched 10 Dec 2026)
- Erste archive https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum (200, 5.2 MB; dl/erste_archiwum.html). Group id format "06-2022" (22 items 1-30 Jun).
  Ids used: 15-06 164326 (chain base, headed 14.06.2022) and 164327 (comment, no tables); 17-06 164329; 20-06 164330; 21-06 164335; 22-06 164338; 23-06 164342;
  24-06 164348; 27-06 164350; 28-06 164358; 29-06 164360; 30-06 164365; 01-07 164366 (headed 30/06, post-R, only to close the chain test). Downloads
  https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (curl -L, browser UA, all 200 first try; dl/erste/fetch.log). irs_src.url carries the
  archive's time<YYYYMMDDhhmmss> form (local time, CEST). PDFs 3 pages (27 Jun: 4), Word 2016, page 2 tables; footnote bid ("stawek kupna ... na koniec dnia")
  and "Źródło: Refinitiv, Datastream" in every daily (21 and 22 Jun dailies: same footnote with broken letter spacing in the text layer). Headers dd/mm/yyyy,
  except 14.06.2022. Labelled "Santander Bank Polska daily (Codziennik), archived at erste.pl".
- NBP table A EUR/USD 13 Jun - 1 Jul (api.nbp.pl, dl/nbp): Santander fixing cells = NBP of C on all 9 regular C (asserted).
- strefainwestorow.pl: PAP tables dl/si/tab (8 Jun - 6 Jul; 18/19 Jun 404), FX/FI pieces dl/si/fx (23 pieces 15 Jun - 1 Jul). Listing
  https://strefainwestorow.pl/wiadomosci?page=N: **p2501-2531 = 1 Jul .. 13 Jun 2022** (p2501-2524 copied read-only from agent_jun_curves1/dl/si/list, p2525-2531
  fetched here; p2524 = 17-20 Jun, p2526 = 15-16 Jun). Links in dl/si/list/all_links.txt. Sequential fetches, 2 transient 000 retried OK.
- US Treasury par curve 2022 (dl/ust/ust_2022.csv; rows <= C only) for the US row notes. BondSpot fixing yields for June 2022 not available locally (the
  2021-master file ends 30 Dec 2021): PL row notes compare the Bloomberg generics with the Santander interbank bond table instead.

## A. Santander tables (main values)
- PL IRS 1/2/3/4/5/8/10Y by C: 15/06 8.10/8.09/7.89/7.74/7.65/7.49/7.44 (from the 16/06 table); 17/06 8.26/8.25/8.01/7.82/7.70/7.49/7.43; 20/06 8.47/8.47/8.22/
  8.01/7.87/7.66/7.59; 21/06 8.34/8.28/8.00/7.78/7.64/7.45/7.39; 22/06 8.08/7.93/7.64/7.40/7.24/7.06/7.02; 23/06 7.83/7.61/7.26/6.97/6.80/6.60/6.59;
  24/06 7.96/7.77/7.44/7.18/7.02/6.81/6.77; 27/06 8.12/7.98/7.66/7.39/7.23/7.04/6.98; 28/06 8.21/8.03/7.69/7.43/7.24/6.98/6.96; 29/06 8.18/7.98/7.61/7.32/7.12/6.88/6.84.
  FRA 1x4: 7.56, 7.71, 7.82, 7.72, 7.52, 7.43, 7.55, 7.66, 7.69, 7.71. CDS 5Y: 108, 110, 110, 110, 110, 112, 110, 108, 108, 110.
  PL-Bund 10Y: 624, 630, 639, 597, 559, 556, 557, 577, 566, 562. IRS 7Y not published: null; irs_gap_note set.
- PL-Bund Santander vs BBG PL10Y-DE10Y (spreadcheck.log): +3, +8, +6, +6, +4, +6, 0, -6, +2, +4bp (C 17 Jun +8: largest; not flagged, different 10Y bonds/times).
- EUR/PLN Santander close vs PAP last quote: C 17 -44, 20 +8, **21 -77**, 22 -33, 23 -44, **24 -179**, 27 -43, **28 +104**, **29 -79** pips (>= 60 flagged,
  Dec 2021 rule); every PAP quote inside the Santander session min-max (asserted).
- Juneteenth (C 20 Jun): the Santander US IRS block moved (+1..+4bp) - Refinitiv swap quotes, kept as printed.

## B. PAP/Bloomberg tables
- As-of model (scripts/asof.py, build.py): EU/CEE/TR rows current = close of the previous print day of that market, 1D = the print before, 5D = current date - 7 days;
  JP/US live (1D = previous close). Holiday calendars: PL 16 Jun, US 20 Jun, HU 6 Jun, UK 2-3 Jun, CZ 5-6 Jul. **0 conflicts in PL, HU (except the mixed 16 Jun
  midday edition), CZ (in scope), IE, IT, PT, ES, DE, FR, UK, JP, US**; conflicts remain only in TR rows (stale/copied Bloomberg TR rows, 5D col unreliable)
  and post-window CZ (5-6 Jul holidays).
- R 17: 10 of 11 EU/CEE/TR rows after_C (current = 16 Jun close; d1 = 1D col = 15 Jun close); PL not after_C (no 16 Jun print: the PL arrays of the 16 Jun and
  17 Jun editions are identical, current = 15 Jun close). JP/US c_close from the 16 Jun 12:04 edition 1D col (the R edition's 1D col is the 16 Jun close).
- R 21: no US session on C (Juneteenth observed): US c_close = 17 Jun close (R edition 1D col), flagged. R 20 edition: US current = 1D (US holiday morning).
- Row copies (papcopy.log): TR 2Y 17 = 16 Jun edition; TR 5Y frozen 16-21 Jun (18.54/18.62/23.18...); TR 10Y 24 = 23 Jun edition: flagged in R 17, 20, 21, 24.
- PL C closes (BBG 2Y/5Y/10Y): 15 Jun 7.99/8.13/7.85; 17 8.12/8.24/7.88; 20 8.48/8.46/8.08; 21 8.26/8.08/7.68; 22 7.89/7.60/7.19; 23 7.62/7.28/6.93;
  24 7.79/7.36/7.01; 27 8.08/7.70/7.38; 28 8.07/7.62/7.27; 29 7.97/7.49/7.10. BBG minus Santander interbank DS1023/DS0726/DS0432: about +15/+1/-4..-7bp
  (BBG 2Y generic is not DS1023; BBG 2Y minus PAP OK0724 quote -2..+14bp).
- US c_close vs Treasury par curve: within -5..+4bp (15 Jun 10Y 3.28 vs 3.33, FOMC day; 27 Jun 2Y +4).

## C. PAP Dzień na FX/FI (last piece on C)
Each quote column was re-found in a later piece (asserted). Only the quote tables were read.

| C | published | quotes | EURPLN | USDPLN | OK0724 | PS0527 | DS0432 | re-found in |
|---|---|---|---|---|---|---|---|---|
| 15.06 | 16:10 | 15:44 | 4.6708 | 4.4839 | 7.942 | 8.12 | 7.85 | 17.06 10:09 |
| 17.06 | 16:23 | 16:06 | 4.6939 | 4.4821 | 8.019 | 8.15 | 7.82 | 20.06 10:03 (labelled "piątek 16.04"; flag R 20) |
| 20.06 | 16:38 | 16:16 | 4.6491 | 4.4160 | 8.344 | 8.41 | 8.02 | 21.06 17:02 |
| 21.06 | 17:02 | 16:28 | 4.6419 | 4.4015 | 8.182 | 8.06 | 7.65 | 22.06 09:48 (only 1 piece on 21 Jun located) |
| 22.06 | 16:29 | 15:33 | 4.6986 | 4.4554 | 7.84 | 7.60 | 7.20 | 23.06 10:03 |
| 23.06 | 16:30 | 15:47 | 4.7083 | 4.4755 | 7.546 | 7.21 | 6.86 | 24.06 09:55 (flag R 24) |
| 24.06 | 16:14 | 15:57 | 4.7067 | 4.4660 | 7.694 | 7.32 | 6.99 | 27.06 09:37 |
| 27.06 | 15:57 | 15:25 | 4.6916 | 4.4345 | 7.94 | 7.64 | 7.29 | 28.06 09:28 (flag R 28) |
| 28.06 | 16:42 | 15:52 | 4.6817 | 4.4448 | 8.09 | 7.68 | 7.32 | 29.06 09:28 |
| 29.06 | 16:03 | 15:45 | 4.6786 | 4.4635 | 7.91 | 7.49 | 7.08 | 30.06 09:55 |

PAP close flag rule (2022): Bloomberg PL C close minus PAP >= 7bp in 5Y or 10Y (the 2Y generic sits -2..+14bp from the OK0724 quote): C 17 (+10/+9/+6),
23 (+7/+7/+7), 27 (+14/+6/+9). The 23 Jun 16:30 piece labels its third column "środa 09.32" but prints the 15:33 values (typo; not used).

## Flags (by R)
- 17 Jun: Santander no table headed C (16/06 table; IRS as printed = C, FRA/CDS/spread/EUR/USD IRS derived, EUR/PLN null); late upload 11:57; PAP table 10 rows
  after_C (16 Jun prints); TR 2Y and 5Y copies. - 20 Jun: TR 5Y copy; PAP close early quote. - 21 Jun: late upload; TR 5Y copy; no US session on C.
- 22 Jun: late upload; EUR/PLN -77 pips. - 23 Jun: late upload. - 24 Jun: TR 10Y copy; PAP close early quote. - 27 Jun: late upload; EUR/PLN -179 pips.
- 28 Jun: PAP close early quote; EUR/PLN +104 pips. - 29 Jun: late upload; EUR/PLN -79 pips. - 30 Jun: late upload.
Flag strings start with "Santander", "PAP table" or "PAP close".

## Gaps
- IRS 7Y null everywhere (never published). R 17: Santander EUR/PLN close/session null (no C session in any daily); FRA/CDS/spread/EUR/USD IRS are derived C levels.
- No BondSpot fixings for June 2022 used (not available locally). TR Bloomberg rows unreliable (copies). Nothing filled from memory; later-published material
  (17 Jun daily, 16 Jun 12:04 edition, later editions' 1D/5D cols, later FX/FI pieces, 1 Jul daily) used only to read or cross-check C-dated values.

## Note for downstream (builder)
- build_specs_dec.py's irs_block needs no carry case for June; for R 17 the header should read "16/06/2022 table (Corpus Christi), PL IRS = 15 Jun levels" -
  `irs_src.header_date` carries that text, so a builder that prints header_date verbatim should use C instead. pap_table: no alt edition; the after_C rule handles R 17.
- Benchmarks for every R: y2 OK0724, y5 PS0527, y10 DS0432 (pap_close.bonds keyed by these tickers).
- Scripts (scripts/): fetch_erste.sh, erste.py, stale.py, fetch_tab.sh, paptab.py, asof.py, papcopy.py, fxparse.py, build.py, schema_check.py. Run:
  `python3 -I scripts/erste.py dl/erste erste_raw.json; python3 -I scripts/stale.py erste_raw.json; python3 -I scripts/paptab.py dl/si/tab paptab_raw.json;
  python3 -I scripts/papcopy.py paptab_raw.json > papcopy.log; python3 -I scripts/fxparse.py dl/si/fx fx_raw.json; python3 -I scripts/build.py .;
  python3 -I scripts/schema_check.py curves_pap_2.json <templates>`.
