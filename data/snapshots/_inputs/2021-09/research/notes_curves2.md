# Working notes: September 2021 curves, part 2 (R 16, 17, 20-24, 27-30 Sep 2021; C 15-17, 20-24, 27-29 Sep)
Output: curves.json in this folder, keyed by R, schema of 2026-09/research/curves_pap_2.json. Optional keys used: `flags` (right after `irs_gap_note`;
R 22, 29, 30), row `note`, `pap_close.note`. No alt edition key.
Schema check (scripts/schema_check.py -> schema.log): key order/sets/leaf types vs all 11 R of the template: **22 "errors", all the deliberate
`pap_close.bonds` key set** {DS1023, DS0726, PS1026, DS0432} (2021 PAP FX/FI benchmark tickers, same keys as agent curves1; DS0726 = null after the
14 Sep switch) instead of the 2026 {OK0128, PS0131, DS1035}; 33 notices = bonds values numeric where the 2026 template has only nulls. Nothing else
differs (stamp = null has precedent in the 2026 R 25 unstamped edition). scripts/sim_builder.py replays the PAP part of build_specs_sep.py (live
rows dropped, d1 for after_C rows) and asserts the values reaching the spec equal c_close: OK for all 11 R (sim_builder.log).
Run: `python3 -I scripts/ids.py dl/erste_archiwum.html > dl/ids_all.tsv; python3 -I scripts/erste.py dl/erste erste_raw_all.json; python3 -I scripts/stale.py
erste_raw_all.json; python3 -I scripts/paptab.py dl/si paptab_raw.json; python3 -I scripts/obs.py paptab_raw.json xcheck_obs.json; python3 -I scripts/xcheck.py
paptab_raw.json dl/core_20210930.json; python3 -I scripts/fxparse.py dl/si/fx fx_raw.json; python3 -I scripts/build_erste.py; python3 -I scripts/build.py;
python3 -I scripts/finalize.py; python3 -I scripts/schema_check.py curves.json <template>; python3 -I scripts/sim_builder.py curves.json`.
Intermediate: stage_erste.json, curves_stage1.json. Logs: stale.log, xcheck.log, schema.log, sim_builder.log.

## Sources / access (fetched 8 Dec 2026)
- **Santander Bank Polska daily (Codziennik)**, archived at erste.pl: dl/erste_archiwum.html, items `data-item-group-id="09-2021"` (ids in dl/ids_all.tsv).
  R -> id: 16 163453, 17 163454, 20 163456, 21 163497, 22 163563, 23 163583, 24 163589, 27 163593, 28 163597, 29 163598, 30 163601 (chain base 15 Sep
  163451, control 1 Oct 163610). Extra 24 Sep item 163592 (URL time 16:42, "Inflacja nie odpuszcza") has no market tables (not a daily; ignored).
  Fetched https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL; irs_src.url keeps the archive's time<stamp> form. 3-page PDFs; only
  page-2 tables read (never commentary). PDF CreationDate 06:15-06:59Z (08:15-08:59 CEST); **every archive URL time is after 09:00 (09:09-09:27; R 24 09:54)**:
  recorded in irs_src.upload, not flagged (same as curves1).
- Page-2 layout 2021: "Poprzednia sesja na rynku FX <C>" (min/max/otwarcie/zamkn./fixing for EUR/PLN, USD/PLN, EUR/USD), "Rynek stopy procentowej <C>":
  bonds DS1023 (2L)/DS0726 (5L)/DS0432 (10L), "Stawki IRS na rynku międzybankowym**" PL/US/EZ 1L,2L,3L,4L,5L,8L,10L with change (pb), WIBOR O/N..1Y,
  "Stawki FRA (na rynku międzybankowym)**" 1x4,3x6,6x9,9x12,3x9,6x12, "Miary ryzyka fiskalnego": CDS 5Y USD and "Spread 10L*" (10Y vs Bund) for
  PL, FR, HU, ES, IT, PT, IE, DE. Footnote "**Informacje odnoszą się do stawek kupna na rynku międzybankowym na koniec dnia" (bid; IRS+FRA), "Źródło:
  Refinitiv, Datastream". Headers: 14.09.2021 (dots) in the base daily, dd/mm/yyyy in all 11 R dailies; **every R daily is headed exactly C** (FX and
  rates header). No 7Y: irs 7 = null, irs_gap_note.
- Fixing column = NBP table A of C for every C (179/A 4.5502 on 15 Sep ... 189/A 4.6287 on 29 Sep; dl/nbp, api.nbp.pl).
- **PAP/Bloomberg table 2021**: strefainwestorow.pl/wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw (NO "-tabela" suffix in 2021; the
  -tabela URL is 404). Same 13 rows (PL, HU 3/5/10Y, CZ, TR, IE, IT, PT, ES, DE, FR, UK, JP, US), cols current/1D/5D/1M/3M/12M, header = R date
  printed "2021-09-16" (stored as 16.09.2021 like curves1), **no per-row stamp column** (stamp = null), footer "Rentowności dla typowych obligacji, podane
  za agencją Bloomberg. (PAP Biznes)". Publication time from <time> tags. Editions fetched 13 Sep - 8 Oct (dl/si/tab_*.html; weekends 404).
  Older precedent: forsal.pl republished the same PAP series 2018-2020.
- **PAP Biznes "DZIEŃ NA FX/FI"** on strefainwestorow.pl: 2 pieces per day (morning ~09:30-10:12, afternoon 15:32-17:06). Slugs from the listing
  https://strefainwestorow.pl/wiadomosci?page=N (8 Dec 2026: p.2972 = 1 Oct, p.2986 = 23-24 Sep, p.2996 = 17-20 Sep, p.3001 = 15 Sep, p.3006 = 13 Sep;
  ~2.5 pages/day). Pages shift while new items are added: one 16 Sep piece was missed and found by re-fetching p.2998-3001 (list/q*.html). Slugs:
  dl/si/fx/fx_slugs.txt. Only the quote tables were parsed (fx_raw.json). The proxy to strefainwestorow was very slow/flaky for ~40 min (tunnel
  closed mid-exchange); retries with --max-time 90 worked.
- Cross-checks: BondSpot fixings from 2021-master/fixing_history (DS1023, PS1026, DS1030; DS0432 never fixed in 2021), Bundesbank/UST curves via
  src/fetch_core_asof.py into dl/core_20210930.json (C-dated values only).

## A. Santander tables (irs, fra, cds5y, pl_bund_10y, eur_irs, usd_irs, eurpln)
- Chain check (stale.log): for every transition 14.09 -> 15/09 -> ... -> 29/09 -> 30/09 all 35 IRS (PL/US/EZ) and FRA cells satisfy level - previous
  level = change col within 1bp: no copied or stale rate table in this set.
- **CDS/spread block** refreshes irregularly: PL CDS 46 for C 14-17 Sep, 51 from 20 Sep to 30 Sep (change col 0 except 20.09 +5). **R 22 (C 21 Sep):
  the whole CDS/spread block is a reprint of the 20/09 block** (levels and change cols identical), flagged; pl_bund_10y 234 kept as printed (BBG PL-DE
  on 21 Sep 229). In the 24/09 table the PL spread change col (+1) disagrees with the level move (232 -> 230; BBG 229 -> 229): level kept, note only.
- Santander PL spread vs BBG PL10Y-DE10Y (PAP table): 15.09 231/230, 16 236/233, 17 234/233, 20 234/232, [21 234 reprint/229], 22 231/229, 23 232/229,
  24 230/229, 27 231/230, 28 236/234, 29 236/237 (28/29 from the late editions' d1). Santander -1..+3bp vs BBG apart from the reprint.
- FRA 3x6 in the 29/09 table 0.41 (-11) then 0.58 (+18): isolated print, kept, flagged in R 30.
- eurpln_close = Santander close ("zamkn."). PAP's last FX/FI quote is a mid/late-afternoon quote (15:02-16:40), -105..+70 pips from the Santander
  close (pap_close.note gives the gap per C). All PAP quotes inside Santander's min-max.

## B. PAP/Bloomberg table (pap_table)
- Editions: 16 Sep 06:56, 17 07:00, 20 06:46, 21 06:56, 22 06:58, 23 07:06, 24 06:52, 27 07:06, 28 07:02, **29 09:18, 30 09:46** (late).
- Column model (xcheck.log, scripts/obs.py -> xcheck_obs.json): for editions published before 08:00 the current col of every EU/CEE/TR row equals
  the next edition's 1D col and the 5D col of the edition one week later (5D = same weekday a week before), so current = C close; JP and US are live
  (1D col = C close; US 1D checked vs the UST curve). Conflicts in the window: PL 2Y and UK 2Y 16 Sep (0.53/0.28 printed vs 0.52/0.29 later, row notes
  R 17); TR 2Y (later 5D col frozen at 17.21 in every 1-7 Oct edition, row notes R 24/27/28); HU/TR around 28-29 Sep (late editions, below).
- **R 29 and R 30: late editions** (flags). PL, CZ, TR, IE, IT, PT, ES, DE, FR, UK: current col = intraday R quote -> after_C = true, d1 = 1D col =
  C close (R 29: confirmed by the 6 Oct edition 5D col; R 30: by the 1 Oct edition 1D col, TR 5Y 18.04 vs 18.02). HU: current col = C close (HU generics
  not updated intraday; R 29 2.27/2.66/3.29 = 30 Sep ed. 1D and 6 Oct ed. 5D; R 30 2.24/2.64/3.23 = 1 Oct ed. 1D) -> after_C = false.
- CZ holiday 28 Sep (R 29): CZ d1 1.92/2.01/2.04 vs 27 Sep 1.92/2.00/2.02 (holiday prints, flagged). JP holidays 20 Sep (R 20 holiday row, R 21 d1 =
  17 Sep carried) and 23 Sep (R 24 d1 = 22 Sep carried): row notes only (JP not used downstream). UK/US: no holiday in the window.
- PL row: 5Y generic rolled DS0726 -> PS1026 on 14 Sep (curves1), so 5Y cols dated before 14 Sep mix bonds (5D in R 16-21; 1M/3M/12M always).
  BBG PL vs BondSpot: 2Y - DS1023 fixing +1..+3bp; 5Y - PS1026 fixing +0..+3bp; 10Y (DS0432, no fixing) - PAP DS0432 quote 0..+4bp.

## C. PAP Dzień na FX/FI (pap_close = last piece on C)
Benchmarks: 2Y DS1023, 5Y PS1026 (switch from DS0726 in the 14 Sep 10:12 morning piece, footnote "*Nastąpiła zmiana benchmarku na PS1026 z DS0726."; the
15 Sep 09:38 piece still labels the row DS0726 with PS1026 values), 10Y DS0432; no other switch 14 Sep - 1 Oct. Every last-piece column equals the
previous-session column of the next morning piece (asserted in build.py). DS1023 is printed with 3 decimals in afternoon pieces (kept).

| C | published | quotes | EURPLN | Santander close | USDPLN | DS1023 | PS1026 | DS0432 | BBG PL 2/5/10 | BondSpot DS1023/PS1026/DS1030 | Sant. DS0432 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 15.09 | 15:50 | 15:25 | 4.5531 | 4.5636 | 3.8534 | 0.487 | 1.42 | 1.96 | 0.51/1.45/1.99 | 0.48/1.44/1.85 | 2.00 |
| 16.09 | 17:06 | 16:40 | 4.5784 | 4.5766 | 3.8919 | 0.505 | 1.47 | 2.02 | 0.53/1.48/2.03 | 0.50/1.47/1.89 | 2.05 |
| 17.09 | 15:48 | 15:32 | 4.5845 | 4.5877 | 3.8985 | 0.516 | 1.50 | 2.04 | 0.54/1.51/2.05 | 0.51/1.50/1.91 | 2.06 |
| 20.09 | 16:07 | 15:37 | 4.6003 | 4.6077 | 3.9273 | 0.489 | 1.46 | 2.00 | 0.50/1.45/2.00 | 0.48/1.43/1.86 | 2.02 |
| 21.09 | 15:44 | 15:24 | 4.6271 | 4.6224 | 3.9436 | 0.468 | 1.40 | 1.95 | 0.49/1.42/1.97 | 0.47/1.41/1.82 | 1.98 |
| 22.09 | 16:26 | 16:03 | 4.6273 | 4.6203 | 3.9444 | 0.52 | 1.41 | 1.97 | 0.54/1.42/1.97 | 0.53/1.41/1.83 | 1.98 |
| 23.09 | 16:25 | 16:06 | 4.6120 | 4.6058 | 3.9275 | 0.538 | 1.47 | 2.02 | 0.55/1.48/2.03 | 0.54/1.46/1.89 | 2.03 |
| 24.09 | 16:21 | 15:59 | 4.6092 | 4.6049 | 3.9352 | 0.56 | 1.49 | 2.04 | 0.58/1.49/2.06 | 0.56/1.48/1.92 | 2.07 |
| 27.09 | 15:32 | 15:02 | 4.5950 | 4.5982 | 3.9268 | 0.602 | 1.51 | 2.08 | 0.63/1.49/2.08 | 0.61/1.48/1.95 | 2.09 |
| 28.09 | 16:39 | 16:19 | 4.6373 | 4.6338 | 3.9692 | 0.63 | 1.51 | 2.13 | 0.65/1.52/2.14 | 0.63/1.50/2.02 | 2.16 |
| 29.09 | 15:53 | 15:26 | 4.6342 | 4.6313 | 3.9809 | 0.61 | 1.50 | 2.12 | 0.64/1.53/2.16 | 0.61/1.50/2.01 | 2.14 |
URLs in curves.json (pap_close.url).

## Flags (by R)
- 22 Sep: Santander CDS/spread block reprinted from 20 Sep (cds5y 51 / pl_bund_10y 234 = 20 Sep values).
- 29 Sep: PAP table published 09:18 (rows after_C, d1 = 28 Sep close; HU current = C); CZ holiday prints.
- 30 Sep: PAP table published 09:46 (rows after_C, d1 = 29 Sep close; HU current = C); Santander FRA 3x6 0.41 isolated print.
- Others: none (row notes only).
## Gaps
- No 7Y IRS in any daily (null). No CZ/HU/TR bank-daily cross-check (not needed). US rows kept as in the edition (US for the spec comes from the
  Treasury curve).
