# Working notes: December 2021 curves, part 2 (R 16, 17, 20-23, 27-30 Dec 2021; C 15-17, 20-23, 27-29 Dec)
Output: curves.json in this folder, keyed by R (10 R). Schema = 2026-11/research/curves_pap_2.json. Top-level key order: C, irs, fra, cds5y, pl_bund_10y,
eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src, irs_gap_note, [flags], pap_table, [pap_table_1224_edition], pap_close.

**Schema check (schema.log; scripts/schema_check.py: key order of every dict, generalized paths, leaf types) vs all 2026 curves_pap_1/2 files (Feb-Nov):
19 errors, 0 notices - all of one kind: null leaves in fra (6), eur_irs (6) and usd_irs (7) for R 27-30, which have no 2026 precedent (no Santander daily, see A).**
irs/cds5y/pl_bund_10y/eurpln_close/eurpln_session nulls have 2026 precedents. The alt key `pap_table_1224_edition` follows the Apr/May/Nov alt editions
(url, published, columns, array_order, rows, why). Vs the Nov part-2 file alone (schema_strict.log) the extra differences are only the alt key (Nov part 1 has one)
and `pap_close.bonds` numeric (Feb 2026 precedent). Template paths absent here: d1.y3 (no HU after_C/live row) and list-valued stamps.
**Deliberate 2021 deviation: `pap_close.bonds` keys are DS1023 / PS1026 / DS0432** (the bonds the 2021 PAP FX/FI table quotes; the 2026 keys OK0128/PS0131/DS1035
did not exist in 2021). Builder replay (scripts/sim_builder.py = PAP/pass-through part of 2026-11/tools/build_specs_nov.py; sim_builder.log): edition pick, live
rows dropped, after_C -> d1: **330 PLN row values = c_close, 0 mismatches**; R 27 picks the 24 Dec alt edition (9 after_C rows in the R edition > 3).
build.py asserts 63 checks (headers = C, NBP fixing, quote-time re-found in a later piece, PAP quote inside Santander min-max, BondSpot fixings present).

Content summary
- **Santander dailies exist for R 16-23 (6 R), tables headed C, change-column chain clean** (stale.log: 15/12 -> ... -> 22.12, 42 checks per step, 0 misses;
  14/12 base from the 15 Dec daily). **No Santander daily 24-31 Dec 2021**: the 23 Dec daily ("Wesołych Świąt!", id 163829, headed 22.12.2021) is followed
  by the 3 Jan 2022 daily (id 163830, consecutive id, tables headed 31/12/2021). So **R 27, 28, 29, 30: irs, fra, cds5y, pl_bund_10y, eur_irs, usd_irs,
  eurpln_close and eurpln_session min/max/open/close are NULL**; eurpln_session.fixing = NBP table A of C (250/A 4.6239 for 27 Dec etc.; 248/A 4.6359 for 23 Dec).
- **Late uploads on 5 R** (URL stamp after 09:00 CET): 16 Dec 09:10:23, 17 Dec 09:40:17, 20 Dec 09:12:40, 21 Dec 09:01:03, **23 Dec 09:55:31 (PDF created
  09:06:05 CET, after the open)**. 22 Dec 08:59:26 on time. Flagged, values used (2026 precedent).
- **PAP/Bloomberg table exists in 2021** on strefainwestorow.pl under the slug WITHOUT "-tabela": /wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw
  ("(PAP Biznes)", "Rentowności dla typowych obligacji, podane za agencją Bloomberg"); same 13 rows (PL, HU 3Y, CZ, TR, IE, IT, PT, ES, DE, FR, UK, JP, US) and
  columns (date-headed current col printed as YYYY-MM-DD, 1D, 5D, 1M, 3M, 12M), no stamp column. Editions every weekday incl. 24 and 31 Dec; weekends/1-2 Jan/6 Jan 404.
- **2021 PAP FX/FI benchmarks: DS1023 (2Y, 3 decimals), PS1026 (5Y), DS0432 (10Y)** in every piece 15-31 Dec (not OK0724/DS1031 as guessed in the brief).
- **Christmas**: R 27 edition (27 Dec 06:34) carries 24 Dec prints in its current col (9 of 11 EU/CEE/TR rows after_C; HU and IE have no 24 Dec print);
  the 24 Dec 07:50 edition (current = 23 Dec closes) added as `pap_table_1224_edition`. **UK bank holidays 27-28 Dec: UK current col on R 28 and R 29 =
  the 24 Dec close carried (flagged).**
- **PAP afternoon quotes are early in 2021 (15:18-16:08)**: on 3 C the PL curve moved after the quote (BBG close minus PAP >= 7bp): C 17 Dec (+9/+8/+7),
  20 Dec (+5/+9/+7), 29 Dec (+15/+9/+8): flagged in R 20, 21, 30 (pap_close kept as published, it is a quote not a close).

## Sources / access (all fetched 8 Dec 2026)
- Erste archive https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum (200, own copy dl/erste_archiwum.html). Group 12-2021 = 17 items (1-23 Dec). Ids
  used: 15-12 163799 (chain base), 16-12 163800, 17-12 163813, 20-12 163818, 21-12 163823, 22-12 163826, 23-12 163829; 03-01-2022 163830 and 04-01-2022 163833
  only to confirm the gap (post-R, no value used). Downloads https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (curl -L, browser UA,
  all 200 first try; dl/erste/fetch.log). irs_src.url carries the archive's time<YYYYMMDDhhmmss> form. PDFs: 3 pages, "Santander Bank Polska", Word 2016;
  page 2 holds the tables. Footnote "Informacje odnoszą się do stawek kupna na rynku międzybankowym na koniec dnia" (bid) and "Źródło: Refinitiv, Datastream"
  in every daily. Headers dd/mm/yyyy (decimal points) except the 23 Dec daily (22.12.2021). Labelled "Santander Bank Polska daily (Codziennik), archived at erste.pl".
- Upload stamp / PDF CreationDate (CET): 16 Dec 09:10:23 / 08:26:52; 17 Dec 09:40:17 / 08:55:40; 20 Dec 09:12:40 / 08:24:15; 21 Dec 09:01:03 / 08:23:32;
  22 Dec 08:59:26 / 08:29:44; 23 Dec 09:55:31 / 09:06:05.
- Santander EUR/PLN fixing column = NBP table A of C on every C (asserted; api.nbp.pl, dl/nbp).
- strefainwestorow.pl: PAP tables dl/si/tab (every calendar day 15 Dec 2021 - 7 Jan 2022 via scripts/fetch_tab.sh; x*.html = 404; plus 8 and 10 Dec);
  FX/FI pieces dl/si/fx (22 pieces 15-31 Dec; slugs in dl/si/fx/fx_slugs.txt). The site was slow (sibling agents fetching in parallel; proxy resets): slugs were
  taken from the listing harvested by curves1 (agent_dec_curves1/dl/si/list/all_links.txt, listing pages ~2815-2835 = 29-15 Dec 2021) and sibling dl/art
  file names; for 12 files (7 PAP tables 15-23 Dec, 5 FX pieces) the sibling download of the same URL was copied (dl/si/copied), the rest fetched here.
  The listing confirms the piece count per C: 2 per day 15-23 and 27-28 Dec, 1 on 29 Dec (15:44), 1 on 24 Dec (12:25, "rynki długu zamknięte").
- forsal.pl reprints the same PAP pieces later (e.g. 28 Dec: forsal 17:09 vs strefainwestorow 15:38, identical 15:18 table); strefainwestorow URLs/times used.
- BondSpot fixing yields: 2021-master/fixing_history_2020-08-24_2021-12-30.json (C-dated). US Treasury par curve 2021 (dl/ust/ust_2021.csv; rows <= C only).
- Substitute bank dailies for R 27-30, all tried and failed: Deutsche Bank Polska daily (country.db.com/.../2021/12/daily2112DDpol.pdf: 23 Dec exists,
  27-30 Dec 404); PKO BP Dziennik Ekonomiczny (pkobp.pl/media_files/<uuid>.pdf: format has FX/bond yields/DE/US yields but no IRS/FRA/CDS; 27-30 Dec issues not
  located - listing page is dynamic); Bank Millennium daily (only IRS 2Y/5Y/10Y; Dec 2021 folder id unknown, guessed URLs 404); mBank daily (old
  /pobierz/serwis-ekonomiczny/komentarz-dzienny/daily_YYYY_MM_DD.pdf pattern 404 for 2021); Citi Handlowy (400). No value was filled from any of them.

## A. Santander tables (main values)
- R 16-23: direct reads, both the "Rynek stopy procentowej" and the FX headers equal C. IRS 7Y not published: null; irs_gap_note set.
- PL IRS 1/2/3/4/5/8/10Y by C: 15/12 3.11/3.26/3.25/3.23/3.21/3.14/3.13; 16/12 3.10/3.26/3.25/3.21/3.19/3.10/3.10; 17/12 3.16/3.30/3.29/3.27/3.24/3.16/3.15;
  20/12 3.37/3.58/3.57/3.56/3.52/3.41/3.39; 21/12 3.48/3.72/3.69/3.64/3.59/3.43/3.40; 22.12 3.44/3.67/3.65/3.60/3.56/3.42/3.39. FRA 1x4 2.79, 2.79, 2.82, 2.93,
  3.05, 3.03. CDS 5Y PL 51, 51, 46, 46, 46, 46 (change -5 on 17/12). PL-Bund 10Y 360, 353, 354, 370, 377, 381.
- Chain (stale.log): every IRS (PL/US/EZ), FRA, CDS and spread change column matches the day-on-day difference within +-1bp for 14/12 -> 22.12 (after fixing a
  parser bug that read negative spread changes as '-'). 22.12 -> 31/12 obviously breaks (gap). The 31/12 table (3 Jan daily) shows EZ IRS and bond changes 0:
  not used.
- PL-Bund spread Santander vs BBG PL10Y-DE10Y (spreadcheck.log): 360/357, 353/350, 354/356, 370/374, 377/378, 381/379 (within -4..+3bp). EUR/PLN: Santander
  close vs PAP last quote 4.6270/4.6268, 4.6288/4.6337, 4.6326/4.6370, 4.6275/4.6324, 4.6188/4.6256, 4.6285/4.6365; every PAP quote inside the session
  min-max (asserted). Santander's bond table labels DS1023 (2L), DS0726 (5L), DS0432 (10L) - not used.
- R 27-30: no daily; nothing derived (the next daily's change columns refer to 31 Dec, outside every C). irs_src holds strings explaining the gap (url = archive page,
  created "n/a (no daily)") so the leaf types stay str. For R 27-30 PL levels are available only from pap_table (Bloomberg) and pap_close.

## B. PAP/Bloomberg tables
- R editions: 16 Dec 06:38, 17 06:44, 20 06:33, 21 06:45, 22 06:53, 23 06:37, 27 06:34 (+ alt 24 Dec 07:50), 28 06:38, 29 06:47, 30 06:47 - all before 09:00 of R.
- As-of model (scripts/build.py, xcheck.log) as in 2026: EU/CEE/TR rows current = close of previous weekday (Bloomberg prints 24 Dec), 1D = the weekday before,
  5D = previous weekday - 7 days; JP/US live (current = R quote, 1D = C close, 5D = R - 7). **Override: HU and IE have no 24 Dec print** (their 27 Dec edition 5D col =
  the 16 Dec close and 1D = 22 Dec). With that, **0 conflicts for 14-29 Dec in EU/CEE/TR rows**; 8 residual conflicts only in live JP/US rows involving the 31 Dec
  and 3 Jan editions (post-R, Japanese/New Year holidays; none touches a c_close). Every row note lists the editions in which its C close reappears.
- R 27: main edition rows after_C (d1 = 1D col = 23 Dec close) except HU, IE (current = C); JP: 1D col = 24 Dec JGB close (not C-dated), c_close taken from the
  24 Dec edition 1D col; US: 1D col = 23 Dec close (no US session 24 Dec). Alt 24 Dec edition: current col = 23 Dec close for all EU/CEE/TR rows; JP/US live.
- UK holidays: R 28 and R 29 UK current col 0.67/0.78/0.93 = 24 Dec close carried (flagged). Ireland also had bank holidays 27-28 Dec, but its Bloomberg 2Y moved
  (-0.57 -> -0.59 -> -0.60): not flagged, noted here.
- Identical consecutive closes (flat.log; row notes, not flagged): UK 16 = 17 Dec (BoE hike day 16 Dec; R 20), HU 22 = 23 Dec (R 27), DE 27 = 28 Dec (R 29; PAP 28 Dec
  15:18 Bund "bez większych zmian w okolicy -0,241").
- PL generics vs BondSpot fixings: 2Y tracks DS1023 (+1..+6bp; PS0424 fixes 3-23bp higher), 5Y tracks PS1026 (-3..+4bp); 10Y = DS0432 class (DS0432 not in the
  master fixing file). Stated in each PL row note. PL C closes (2Y/5Y/10Y): 15 Dec 2.83/3.33/3.21; 16 2.80/3.27/3.15; 17 2.87/3.33/3.18; 20 3.13/3.59/3.37;
  21 3.18/3.70/3.47; 22 3.19/3.79/3.50; 23 3.19/3.86/3.52; 27 3.18/3.88/3.53; 28 3.15/3.88/3.52; 29 3.36/4.01/3.63.
- US c_close (BBG) minus Treasury par curve (row notes): -3..+1bp on every C and tenor except 2Y on 27 Dec (-6bp: 0.70 vs 0.76); e.g. 29 Dec 0.75/1.30/1.55 vs 0.75/1.29/1.55.

## C. PAP Dzień na FX/FI (last piece on C)
Each quote column was re-found in a later piece (asserted). Only the quote tables were read.

| C | published | quotes | EURPLN | USDPLN | DS1023 | PS1026 | DS0432 | re-found in |
|---|---|---|---|---|---|---|---|---|
| 15.12 | 15:34 | 15:20 | 4.6268 | 4.1069 | 2.807 | 3.33 | 3.21 | 16.12 09:58 (rounded) |
| 16.12 | 16:23 | 15:55 | 4.6337 | 4.0904 | 2.77 | 3.27 | 3.14 | 17.12 09:32 |
| 17.12 | 16:02 | 15:38 | 4.6370 | 4.1018 | 2.782 | 3.25 | 3.11 | 20.12 10:03 (BBG close +9/+8/+7: flag R 20) |
| 20.12 | 15:58 | 15:35 | 4.6324 | 4.1014 | 3.078 | 3.50 | 3.30 | 21.12 09:53 (flag R 21) |
| 21.12 | 16:23 | 16:08 | 4.6256 | 4.1053 | 3.151 | 3.68 | 3.43 | 22.12 09:38 |
| 22.12 | 16:03 | 15:26 | 4.6365 | 4.0970 | 3.143 | 3.73 | 3.45 | 23.12 10:17 |
| 23.12 | 15:54 | 15:30 | 4.6290 | 4.0973 | 3.153 | 3.82 | 3.49 | 24.12 12:25 |
| 27.12 | 16:07 | 15:49 | 4.6057 | 4.0669 | 3.15 | 3.85 | 3.51 | 28.12 10:03 |
| 28.12 | 15:38 | 15:18 | 4.5950 | 4.0608 | 3.129 | 3.88 | 3.51 | 29.12 15:44 |
| 29.12 | 15:44 | 15:20 | 4.5950 | 4.0592 | 3.215 | 3.92 | 3.55 | 30.12 16:02 (BBG close +15/+9/+8: flag R 30) |

## Flags (by R)
- 16 Dec: Santander late upload (09:10). - 17 Dec: late upload (09:40). - 20 Dec: late upload (09:12); PAP close early quote. - 21 Dec: late upload (09:01); PAP close
  early quote. - 22 Dec: none. - 23 Dec: late upload (09:55; PDF created 09:06). - 27 Dec: no Santander daily (nulls); PAP table one session late (24 Dec prints,
  alt edition). - 28 Dec: no daily; UK holiday print. - 29 Dec: no daily; UK holiday print. - 30 Dec: no daily; PAP close early quote.
Flag strings start with "Santander", "PAP table" or "PAP close".

## Gaps
- IRS 7Y null everywhere (never published). R 27-30: all Santander fields null (no daily; no substitute with C-dated IRS/FRA/CDS found); eurpln_session.fixing from NBP.
- Not C-dated, labelled: R 28/29 UK rows (24 Dec close carried, holiday), R 27 JP 1D col (24 Dec; c_close from the 24 Dec edition instead). Nothing filled from memory;
  no later-published value used except to cross-check C-dated values (next editions' 1D/5D cols, later FX/FI pieces, 3 Jan daily only to confirm the gap).

## Note for downstream (builder)
- R 27-30: irs pillars all null, fra values null, cds5y/pl_bund_10y null: the builder's Erste/IRS block needs a "no Santander daily (Christmas break 24 Dec 2021 -
  2 Jan 2022)" case; pap_table + pap_close carry the PL closes. src_label must say "Santander Bank Polska Codziennik (archived at erste.pl), Refinitiv bid".
- R 27: alt edition pap_table_1224_edition is picked by the existing rule (9 after_C rows). Its published "2021-12-24 07:50" is inside the window 23-26 Dec.
- Benchmarks for every R: y2 DS1023, y5 PS1026, y10 DS0432 (pap_close.bonds keyed by these tickers).
- Scripts: erste.py, stale.py, paptab.py, fxparse.py, build.py (writes curves.json, build.log, xcheck.log), schema_check.py, sim_builder.py, fetch_list.sh, fetch_tab.sh,
  fetch_fx.sh. Run: `python3 -I scripts/erste.py dl/erste erste_raw.json; python3 -I scripts/stale.py erste_raw.json; python3 -I scripts/paptab.py dl/si/tab paptab_raw.json;
  python3 -I scripts/fxparse.py dl/si/fx fx_raw.json; python3 -I scripts/build.py $W; python3 -I scripts/schema_check.py curves.json <templates>; python3 -I scripts/sim_builder.py curves.json`.
