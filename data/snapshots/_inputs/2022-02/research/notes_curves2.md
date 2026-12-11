# Working notes: February 2022 curves, part 2 (R 15-18, 21-25, 28 Feb 2022; C 14-18, 21-25 Feb)
Output: curves_pap_2.json in this folder, keyed by R (10 R). Schema = 2021-12/research/curves_pap_2.json. Top-level key order: C, irs, fra, cds5y, pl_bund_10y,
eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src, irs_gap_note, flags, pap_table, pap_close (flags present on every R; no alt edition was needed).

**Schema check (schema.log; scripts/schema_check.py: key order of every dict, generalized paths, leaf types) vs the Dec 2021 curves_pap_1 + curves_pap_2:
2 errors, 2 notices.** Errors = `pap_close.bonds` key sets (PS0424/PS1026/DS0432 for C 14-18 Feb, PS0424/PS0527/DS0432 for C 21-25 Feb): deliberate, the keys are
the bonds the Feb 2022 PAP FX/FI table quotes (the Dec 2021 keys DS1023/PS1026/DS0432 are no longer the PAP lines). Notices = `rows.JP.d1` / `rows.US.d1` = null on R 23
(rows not live on a Tokyo holiday; d1 = null is the rule for non-live rows, as for the EU rows). Same result vs curves_pap_2 alone (schema_strict.log).
All other leaves have Dec precedents (null fra/eur_irs/usd_irs: none here; null cds5y / eurpln_close / eurpln_session min-max: Dec R 27-30).
build.py asserts 68 checks, 0 fail (build.log): headers = C (or the documented exceptions), Santander fixing col = NBP table A of C, PAP edition dated R and
published before 09:00, the 3 benchmark rows found, quote column re-found (time + values) in the next FX/FI piece, PAP EUR/PLN quote inside the Santander min-max.

## Content summary
- **Santander dailies exist for every R; every one was uploaded late** (URL stamps 09:08-09:30 CET; PDF CreationDates 08:18-08:58 CET). Flagged per R, values used
  (Dec/2026 precedent).
- **R 16: the 16 Feb daily heads both tables 14/02/2022 but its rate tables are the 15.02 levels** (change columns match day-on-day differences both ways, 0/53
  misses; moves fit 15 Feb). **Its FX block is a copy of the 14/02 block** (min/max/open/close identical to the 15 Feb daily, only the fixing col = NBP 031/A
  updated) -> eurpln_close and eurpln_session min/max/open/close NULL, fixing 4.5091. irs_src.header_date records the printed header with a note.
- **R 24: the 24 Feb daily ("Rosja zaatakowała Ukrainę", id 163988) is a STALE COPY of the 23 Feb daily** (all levels and change columns identical, headers
  "22.02.2022"; only the FX fixing = NBP 037/A 4.5352 updated). Following the 2026-04 precedent (R 2026-04-23), irs/fra/eur_irs/usd_irs/pl_bund_10y are
  **RECONSTRUCTED as 23.02 = 24/02 level - change column of the 25 Feb daily** (id 164005, uploaded 25 Feb 09:20:57, after R; used only for C-dated values).
  Evidence in the flag: change columns are day-on-day everywhere else; measured against 22.02 they would be inconsistent (+21 vs +15bp etc.); implied 23 Feb
  moves fit Bloomberg PL (+4/+2/+7bp) and the spread 375 vs BBG gap 374. cds5y NULL, eurpln_close / session min-max NULL, fixing from NBP. Null these keys if a
  strict no-later-document rule is applied (last table published before R = the 22.02 table).
- **CDS column looks stale**: every country's CDS change is 0 on every daily 11/02-25/02 (PL 45-46), including 24 Feb. Values kept (flagged on R 25, R 28).
- **R 25 PL-Bund spread 385 (headed 24/02)**: the 28 Feb daily prints 383 (-8) -> implies 391 = Bloomberg gap on 24 Feb; the other countries' spreads break by ~5bp
  too; IRS/FRA/bond change columns clean. Kept, flagged.
- **2022 PAP FX/FI benchmarks: 2Y = PS0424 (3 decimals), 5Y = PS1026 until 18 Feb, PS0527 from 21 Feb (footnote in both 21 Feb pieces: "Nastąpiła zmiana
  benchmarku z PS1026 na PS0527"), 10Y = DS0432.** Some morning pieces (23, 25, 28 Feb) still label the 5Y row PS1026 but carry PS0527 quotes (continuity with the
  afternoon PS0527 columns). Santander's own bond table still shows DS1023 (2L)/DS0726 (5L)/DS0432 (10L): not used.
- **PAP/Bloomberg tables**: editions every weekday, all 06:32-06:57 (before 09:00), same 13 rows/6 columns as Dec 2021, no stamp column.
- **24 Feb (C of R 25)**: the last FX/FI piece quotes at 15:20 (published 15:38); Bloomberg PL C close 3.94/4.20/4.08 vs PAP 3.83/4.13/4.05 (+11/+7/+3bp);
  Santander EUR/PLN close 4.6934 (session 4.6044-4.7180) vs PAP 4.6893. All C closes for R 25 are 24 Feb values (Santander table headed 24/02, PAP edition 25 Feb
  06:37 current col; next editions' 1D cols confirm). Flagged "PAP close" on R 25; also on R 28 (C 25 Feb: +6/+9/+4bp).

## Sources / access (all fetched 10 Dec 2026)
- Erste archive https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum (200, dl/erste_archiwum.html). Groups spelled "02-2022", "03-2022" (20 items in 02-2022).
  Ids: 14-02 163939 (chain base), 15 163944, 16 163946, 17 163948, 18 163953, 21 163957, 22 163963, 23 163965, 24 163988, 25 164005, 28 164013; 01-03 164025 only
  as a post-R cross-check (chain 28.02). Download https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (curl -L, browser UA, all 200 first try).
  irs_src.url carries the archive's time<YYYYMMDDhhmmss> form. PDFs 3 pages; page 2 tables; footnote "Informacje odnoszą się do stawek kupna na rynku
  międzybankowym na koniec dnia", "Źródło: Refinitiv, Datastream" in every daily.
- Upload stamp / PDF CreationDate (CET): 15 Feb 09:15:20 / 08:37:17; 16 09:23:07 / 08:25:49; 17 09:25:17 / 08:45:05; 18 09:08:13 / 08:34:37; 21 09:15:07 / 08:18:16;
  22 09:17:37 / 08:29:45; 23 09:16:18 / 08:35:08; 24 09:18:23 / 08:46:27 (stale copy); 25 09:20:57 / 08:38:33; 28 09:30:05 / 08:58:26.
- NBP table A (api.nbp.pl, dl/nbp): the Santander fixing column = NBP mid of C on every daily (asserted), incl. the two stale dailies.
- strefainwestorow.pl: PAP tables /wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw (dl/si/tab: 7 Feb - 4 Mar weekdays, all 200). Listing pages
  /wiadomosci?page=2722-2765 (= 2 Mar back to 8 Feb 2022) harvested sequentially (dl/si/list); 23 FX/FI pieces 14 Feb - 1 Mar (dl/si/fx, slugs in fx_slugs.txt);
  2 per day except 28 Feb (1, morning). Two connection resets on the first pass, retried OK.
- US Treasury par curve 2022 (dl/ust/ust_2022.csv) and MoF Japan JGB curve (dl/jgb/jgbcme_all.csv): rows <= C only, cross-checks in row notes.
- No BondSpot fixing file for 2022 was available (2021-master ends 30 Dec 2021): PL generic vs fixing comparison not done.

## A. Santander tables (main values, by C)
- PL IRS 1/2/3/4/5/8/10Y: 14.02 4.46/4.61/4.49/4.36/4.28/4.13/4.10; 15.02 4.43/4.52/4.40/4.26/4.18/4.04/4.03; 16.02 4.43/4.53/4.40/4.26/4.17/4.03/4.02;
  17.02 4.45/4.52/4.36/4.20/4.09/3.96/3.95; 18.02 4.44/4.49/4.33/4.15/4.02/3.89/3.88; 21.02 4.44/4.45/4.25/4.07/3.96/3.82/3.80; 22.02 4.49/4.50/4.31/4.12/4.00/3.85/3.85;
  23.02 (reconstructed) 4.55/4.56/4.38/4.19/4.07/3.92/3.90; 24.02 4.70/4.69/4.46/4.25/4.13/3.94/3.92; 25.02 4.65/4.66/4.48/4.29/4.16/3.97/3.95. 7Y never published (null).
- FRA 6x9: 4.83, 4.70, 4.71, 4.72, 4.70, 4.67, 4.76, 4.82 (rec.), 5.00, 4.94. PL-Bund 10Y: 381, 367, 367, 366, 369, 365, 367, 375 (rec.), 385, 383.
  CDS 5Y: 45, 46, 46, 46, 46, 46, 45, null, 45, 45.
- Chain (stale.log, 53 checks per step): clean 11/02 -> 22/02 and 25/02 -> 28/02 (rates); breaks only at the stale 24 Feb copy and in the spread block 24/02 -> 25/02
  (see flags; HU spread printed 0 on 28 Feb daily).
- Santander PL-Bund vs BBG PL10Y-DE10Y gap: 381/378, 367/363, 367/366, 366/367, 369/370, 365/365, 367/366, 375/374, 385/391, 383/382.

## B. PAP/Bloomberg tables
- As-of model (scripts/build.py): EU/CEE/TR rows current = C close (1D = previous weekday, 5D = C - 7 days); JP/US live (current = R quote, 1D = C close,
  5D = R - 7) **except on Tokyo holidays (11 Feb, 23 Feb editions), when JP and US are not live** (current = previous close; US 23 Feb current 1.55/1.86/1.94 vs
  UST 22 Feb 1.56/1.85/1.94; JP -0.02/0.03/0.20 = 24.02 edition 1D col). Verified against UST/JGB curves and the later editions' 1D/5D cols; every row note lists
  the C-dated later columns and any difference.
- Holidays: R 22 US d1 = 21 Feb (Presidents' Day) = 18 Feb close carried (flagged); R 21 US current = 1D in all tenors; R 24 JP d1 = 23 Feb (Emperor's Birthday) =
  22 Feb close carried (flagged).
- **TR 10Y frozen**: 20.90 / 20.83 / 21.43 (current/1D/5D) identical in every edition from 15 Feb to 4 Mar: Bloomberg TR 10Y generic not updating; flagged on every R
  (TR 2Y/5Y fine; TR 5Y 16 Feb print revised 22.03 -> 22.09 in later editions, noted).
- PL C closes (2Y/5Y/10Y): 14.02 3.74/4.07/4.06; 15 3.62/3.94/3.94; 16 3.61/3.94/3.94; 17 3.59/3.90/3.90; 18 3.58/3.87/3.89; 21 3.56/3.95/3.86; 22 3.63/4.01/3.90;
  23 3.67/4.03/3.97; 24 3.94/4.20/4.08; 25 3.93/4.21/4.05.

## C. PAP Dzień na FX/FI (last piece on C; quote column re-found in the next piece, asserted)
| C | published | quotes | EURPLN | USDPLN | 2Y PS0424 | 5Y | 10Y DS0432 | re-found in |
|---|---|---|---|---|---|---|---|---|
| 14.02 | 16:48 | 16:05 | 4.5323 | 4.0059 | 3.717 | PS1026 4.07 | 4.04 | 15.02 09:54 |
| 15.02 | 17:07 | 16:40 | 4.4953 | 3.9616 | 3.602 | PS1026 3.95 | 3.95 | 16.02 11:07 |
| 16.02 | 16:02 | 15:49 | 4.4986 | 3.9572 | 3.57 | PS1026 3.90 | 3.90 | 17.02 09:57 |
| 17.02 | 16:37 | 16:04 | 4.5240 | 3.9789 | 3.56 | PS1026 3.88 | 3.88 | 18.02 09:39 |
| 18.02 | 16:17 | 15:48 | 4.5310 | 3.9938 | 3.519 | PS1026 3.83 | 3.83 | 21.02 09:44 |
| 21.02 | 16:44 | 16:25 | 4.5290 | 3.9979 | 3.530 | PS0527 3.90 | 3.83 | 22.02 09:55 |
| 22.02 | 16:10 | 15:52 | 4.5468 | 4.0082 | 3.589 | PS0527 3.96 | 3.89 | 23.02 09:49 (row labelled PS1026) |
| 23.02 | 16:18 | 16:03 | 4.5607 | 4.0237 | 3.637 | PS0527 4.00 | 3.96 | 24.02 11:00 |
| 24.02 | 15:38 | 15:20 | 4.6893 | 4.2058 | 3.83 | PS0527 4.13 | 4.05 | 25.02 09:47 (BBG close +11/+7/+3: flag R 25) |
| 25.02 | 16:12 | 15:58 | 4.6350 | 4.1260 | 3.872 | PS0527 4.12 | 4.01 | 28.02 09:54 (BBG close +6/+9/+4: flag R 28) |

## Flags (by R)
- Every R: Santander late upload; PAP table TR 10Y frozen. - 16 Feb: mislabelled header + stale FX block (EUR/PLN session null). - 22 Feb: US holiday print.
- 23 Feb: JP/US not live (Tokyo holiday). - 24 Feb: Santander RECONSTRUCTED (stale copy daily); JP holiday print. - 25 Feb: PAP close early quote; CDS stale;
  spread 385 vs implied 391. - 28 Feb: PAP close early quote; CDS stale. Flag strings start with "Santander", "PAP table" or "PAP close".

## Gaps
- IRS 7Y null everywhere. R 16 and R 24: eurpln_close / session min-max-open-close null (fixing from NBP). R 24 cds5y null.
- Not C-dated, labelled: TR 10Y (all R), R 22 US (18 Feb close), R 24 JP (22 Feb close). No BondSpot 2022 fixings checked.
- Nothing filled from memory; later documents (25 Feb daily for R 24, next editions' 1D/5D cols, next FX/FI pieces, 1 Mar daily) used only to read or cross-check
  C-dated values. No commentary from them was used.

## Note for downstream (builder)
- R 24: irs pillars are non-null but RECONSTRUCTED (see flag); irs_src.url points to the 25 Feb daily. If the builder's Santander label says "read from the
  Codziennik of R", it must say "reconstructed from the Codziennik of 25 Feb (level minus change)".
- R 23: JP row live=false, c_close = current col (builder will include it as a close row: correct). US is replaced by UST anyway (UST 22 Feb exists; for C 21 Feb
  the builder's `max(d <= C)` picks 18 Feb, as intended).
- pap_close.bonds keys change on 21 Feb (PS1026 -> PS0527).
- Scripts: erste.py, stale.py, paptab.py, fxparse.py, build.py, schema_check.py. Run: `python3 -I scripts/erste.py dl/erste erste_raw.json; python3 -I scripts/stale.py
  erste_raw.json > stale.log; python3 -I scripts/paptab.py dl/si/tab paptab_raw.json; python3 -I scripts/fxparse.py dl/si/fx fx_raw.json; python3 -I scripts/build.py $W;
  python3 -I scripts/schema_check.py curves_pap_2.json <templates>`.
