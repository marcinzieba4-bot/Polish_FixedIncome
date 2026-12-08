# Working notes: September 2021 curves, part 1 (R 31 Aug seed, 1-3, 6-10, 13-15 Sep 2021; C 30-31 Aug, 1-3, 6-10, 13-14 Sep)
Output: curves.json in this folder, keyed by R (12 R). Same schema as 2026-09/research/curves_pap_1.json (top-level key order C, irs, fra, cds5y,
pl_bund_10y, eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src, irs_gap_note, [flags], pap_table, pap_close; row key order name_pl ... note).
Schema check (scripts/schema_check.py, key sets/order and leaf types): vs 2026-09 curves_pap_1.json and vs all 2026 May-Sep curves_pap_1/2 (107 R):
**0 errors except the intended `pap_close.bonds` key set** (2021 benchmark tickers DS1023/DS0726/PS1026/DS0432 instead of OK0128/PS0131/DS1035, as
instructed; floats where quoted, null otherwise). 0 null-leaf notices: no irs/fra/cds/spread value is null (only IRS 7Y, as in 2026).
scripts/sim_builder.py replays the PAP part of build_specs_sep.py: every non-live row reaches the spec with its c_close; stamps all 'not stamped'.
Logs: stale.log, xcheck.log, spreadcheck.log, schema_check.log, schema_check_all.log, sim_builder.log. Raw parses: erste_raw.json, paptab_raw.json.

**For the coordinator / builder:** the 2021 dailies are Santander Bank Polska's (Author "Santander Bank Polska", Word 2016, source line
"Refinitiv, Datastream"); build_specs_sep.py hard-codes "LSEG ... Erste Bank Polska Codziennik" labels - the 2021 builder must say "Refinitiv end-of-day
interbank bid rates in the Santander Bank Polska daily (Codziennik) of D Mon 2021, archived at erste.pl" (irs_src.publisher carries this label).
No ERSTE-style overrides are needed for part 1 (no stale PL IRS, no derived values).

## Content summary
- Santander daily exists for every R; both headers ("Poprzednia sesja na rynku FX" and "Rynek stopy procentowej") = C in every R daily (asserted).
  Header formats: dd.mm.yyyy (27.08, 30.08, 31.08, 01.09, 13.09, 14.09) and dd/mm/yyyy (26/08, 02/09-10/09, 15/09). Decimal points throughout.
- Tables (page 2): "Stawki IRS na rynku międzybankowym**" (PL/US/EZ, 1L,2L,3L,4L,5L,8L,10L, level + change bp), "Stawki FRA (na rynku
  międzybankowym)**" (1x4,3x6,6x9,9x12,3x9,6x12), "Stawki WIBOR", "Obligacje na rynku międzybankowym" (DS1023 2L / DS0726 5L / DS0432 10L),
  "Miary ryzyka fiskalnego" (CDS 5Y USD; Spread 10L* vs Bund), FX "Poprzednia sesja na rynku FX" (min/max/otwarcie/zamkn./fixing).
  Footnote "**Informacje odnoszą się do stawek kupna na rynku międzybankowym na koniec dnia" = **bid**, end of day (IRS and FRA). No 7Y.
- Chain check (stale.log): every IRS (PL/US/EZ), FRA, bond and spread change column matches the day-on-day level difference within 1bp for
  27.08 -> 15/09. Only fully identical blocks: **EZ IRS 06/09 = 03/09 (7/7, change 0)**. US 06/09: 6 of 7 tenors = 03/09 (Labor Day).
- **UK holiday 30 Aug (seed): Santander PL IRS FRESH** (only 1Y equal to 27.08; next change column consistent; BBG/bond moves agree): kept, Santander
  note flag. (Outside scope: the 27.08 print had 6/7 PL tenors = 26.08 with changes 0/0/0/0/-1/0/0.)
- **US Labor Day 6 Sep (R 7 Sep):** US IRS = 3 Sep levels kept (2026 precedent); EZ IRS identical to 3 Sep kept as last print and flagged (Bund
  generic -1/0/-1bp that day); R 8 Sep: EZ change column spans 6-7 Sep (flag note).
- CDS: PL 46 with change 0 in every daily 27 Aug-16 Sep (France 9, Hungary 55, Germany 8 also constant; IT/PT/IE/ES move +-1): static-looking feed,
  values kept (cds5y = 46 every R), not flagged.
- pl_bund_10y vs BBG PL10Y-DE10Y gap (spreadcheck.log): +1/+2/+2/+2/+2/+1/0/+3/0/-1/+1/+1bp; implied Bund leg within 1bp of BBG DE every R.
- EUR/PLN: every Santander fixing = NBP table A of C (165/A-179/A, asserted for EUR and USD). eurpln_close = Santander "zamkn." (inside min-max every R).
- **5Y benchmark switch DS0726 -> PS1026 on C = 14 Sep (R 15 Sep)** in PAP FX/FI (footnote "*Nastąpiła zmiana benchmarku na PS1026 z DS0726"), the
  Bloomberg PL 5Y generic (+13bp roll) and de facto the Santander bond row (label still DS0726, value 1.44 (+12) = PS1026 level). Flagged R 15.

## A. Santander dailies (Codziennik), erste.pl archive
- Archive: https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum (fetched 8 Dec 2026, 5.2MB), groups "08-2021" (22 items) and "09-2021" (23 items;
  two on 24 Sep). scripts/ids.py -> dl/ids_all.tsv. URL https://www.erste.pl/regulation_file_server/time<YYYYMMDDhhmmss>/download?id=<id>&lang=pl_PL.
- Ids / PDF CreationDate (UTC) / URL stamp (CEST): 31 Aug 163419 06:38:29Z 08:56:55; 1 Sep 163423 06:47:45Z 08:48:07; 2 Sep 163427 06:30:43Z 09:02:56;
  3 Sep 163428 06:55:11Z 09:22:52; 6 Sep 163431 06:40:47Z 09:13:26; 7 Sep 163435 06:12:08Z 09:11:23; 8 Sep 163437 06:11:01Z 09:20:12; 9 Sep 163438
  06:12:06Z 09:00:24; 10 Sep 163440 06:12:25Z 09:09:49; 13 Sep 163445 06:31:40Z 09:18:47; 14 Sep 163448 06:24:31Z 09:04:47; 15 Sep 163451 06:25:09Z
  09:06:09. (Audit/base: 27 Aug 163414, 30 Aug 163416, 16 Sep 163453.) All PDFs created 08:11-08:55 CEST on R; **in 2021 the archive upload stamp is
  usually 0-22 min after 09:00** (recorded in irs_src.upload with "(late: ...)"; not flagged: the values used are C-dated levels).
- Every PDF: 3 pages, Author "Santander Bank Polska", Producer "Microsoft Word 2016"; source line "Refinitiv, Datastream" (3, 6, 8 Sep: "Refinitiv
  Datastream, Santander").
- Only the tables headed C were read (plus the title lines for the archive index); no commentary used.

## B. PAP/Bloomberg cross-country table (2021 equivalent found)
- 2021 URL: https://strefainwestorow.pl/wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw (no "-tabela"; the 2026 slug returns 404).
  Found via web search (strefainwestorow 2021 items), dates via the URL and the page's datetime. Editions 26 Aug-22 Sep: every weekday 200,
  weekends 404 (dl/si/tab/fetch.log). Footnote "Rentowności dla typowych obligacji, podane za agencją Bloomberg. (PAP Biznes)".
- Format = the 2026 table minus the stamp column: header "Rentowność" with columns <R date as YYYY-MM-DD>, 1D, 5D, 1M, 3M, 12M; rows PL, HU (3Y), CZ, TR,
  IE, IT, PT, ES, DE, FR, UK, JP, US. `columns[0]` written as dd.mm.yyyy (template form); stamp = null every row (2026 unstamped-edition convention).
- R editions published 06:36-07:32 CEST (pap_table.published). EU/CEE/TR current col = C close: **asserted for every row of every R** equal to the next
  edition's 1D col (xcheck.log). JP/US live (current col moves vs next 1D); d1 = 1D col = C close; US d1 within 0-2bp of Treasury CMT.
- Special rows: R 31 Aug UK = 27 Aug close (UK holiday), TR and CZ rows exact copies of the 30 Aug edition (TR holiday 30 Aug; CZ c_close confirmed as
  Bloomberg's 30 Aug value; 1D..12M one session old) - flagged. R 7 Sep US d1 = 3 Sep close (Labor Day) - flagged. R 15 Sep PL 5Y roll - flagged.
  Flat rows (current = 1D, notes only): R 2 Sep IE/ES/FR, R 9 Sep PT/DE, R 14 Sep PT.
- PL generics (per-R notes computed with C-dated data only): 2Y tracks DS1023 (+1..+4bp vs BondSpot fixing), 5Y = DS0726 (-1..+4bp) until the 14 Sep
  roll to PS1026 (PS1026 fixes 15-18bp above DS0726), 10Y = DS0432 (no BondSpot fixing; +1..+4bp vs the PAP afternoon quote).
- Not used: Bundesbank par yields (core file) run 2-6bp below the Bloomberg DE generic.

## C. PAP Dzień na FX/FI (last piece on C)
- 2021: two "DZIEŃ NA FX/FI" pieces per session (morning ~09:40-10:40 and afternoon 15:22-16:48); quote table columns (day, time) for current,
  previous quotes; FX EUR/PLN, USD/PLN, CHF/PLN, EUR/USD; bonds DS1023 / DS0726 (PS1026 from 14 Sep) / DS0432. Times sometimes mangled into dates by
  the CMS ("wrz.15" = 9.15, "paź.29" = 10.29 in the 7 Sep piece). Listing: https://strefainwestorow.pl/wiadomosci?page=N, pages 2996-3040 on 8 Dec 2026
  = 17 Sep back to ~24 Aug (dl/si/list; pages shift as new items are added). 30 slugs 27 Aug-16 Sep (dl/si/fx/fx_slugs.txt), all 200.
- Each afternoon quote checked against the previous-session column of the next morning piece (EUR/PLN and bond labels/values).

| C | published | quotes | EURPLN | USDPLN | 2Y DS1023 | 5Y | 10Y DS0432 | note |
|---|---|---|---|---|---|---|---|---|
| 30.08 | 15:54 | 15:40 | 4.5669 | 3.8720 | 0.343 | 1.13 DS0726 | 1.77 | Santander close 4.5608 |
| 31.08 | 16:38 | 16:06 | 4.53 | 3.83 | 0.38 | 1.16 | 1.81 | FX printed to 2dp only (flag R 1 Sep) |
| 01.09 | 16:08 | 15:46 | 4.5073 | 3.8049 | 0.407 | 1.21 | 1.87 | |
| 02.09 | 15:58 | 15:38 | 4.5083 | 3.8037 | 0.438 | 1.25 | 1.91 | |
| 03.09 | 15:22 | 15:08 | 4.5122 | 3.7917 | 0.476 | 1.30 | 1.95 | early, after US payrolls; -4/-4/-4bp vs BBG |
| 06.09 | 15:33 | 15:20 | 4.5280 | 3.8159 | 0.482 | 1.265 | 1.937 | |
| 07.09 | 15:52 | 15:31 | 4.5155 | 3.8097 | 0.505 | 1.32 | 2.00 | |
| 08.09 | 16:12 | 15:45 | 4.5161 | 3.8235 | 0.496 | 1.32 | 1.99 | MPC day; timing vs decision not established |
| 09.09 | 16:46 | 16:22 | 4.5426 | 3.8451 | 0.442 | 1.23 | 1.94 | |
| 10.09 | 16:36 | 16:20 | 4.5403 | 3.8370 | 0.45 | 1.25 | 1.97 | |
| 13.09 | 15:46 | 15:28 | 4.5466 | 3.8550 | 0.489 | 1.28 | 1.99 | |
| 14.09 | 16:48 | 16:31 | 4.5473 | 3.8475 | 0.49 | 1.43* PS1026 | 1.99 | benchmark switch (flag R 15) |

## Flags (by R)
- 31 Aug: Santander note (UK holiday, tables fresh); PAP table UK = 27 Aug close, TR/CZ rows copied from the 30 Aug edition.
- 1 Sep: PAP close FX 2-decimal. 7 Sep: Santander US IRS = 3 Sep (Labor Day), EZ IRS identical to 3 Sep (kept); PAP US d1 = 3 Sep close.
- 8 Sep: Santander note: EZ change column spans 6-7 Sep. 15 Sep: 5Y benchmark switch DS0726 -> PS1026. Others: none.

## Gaps
- IRS 7Y null every R (not published). PAP 31 Aug FX only 2dp. No per-row stamps in 2021 PAP tables (current col identified by cross-edition check).
- BondSpot file for 14 Sep absent from the coordinator set (audit only). No post-R value enters curves.json; next-edition columns were read only for C-dated
  closes.

## Scripts (scripts/) and downloads (dl/), all fetched 8 Dec 2026
ids.py, erste.py (pdftotext -layout parse), stale.py, paptab.py, xcheck.py, art.py, fetch1.sh (retrying curl; the site often hangs - use -m 30 and
parallel xargs), build.py (stage 1 + asserts), finalize.py (flags/notes/key order), schema_check.py, sim_builder.py. dl/erste (PDF+txt 27 Aug-16 Sep),
dl/si/tab, dl/si/fx, dl/si/list, dl/nbp (EUR/USD table A), dl/bondspot (coordinator copies), dl/core_20210916.json.
Run: `python3 -I scripts/erste.py dl/erste erste_raw.json; python3 -I scripts/stale.py erste_raw.json; python3 -I scripts/paptab.py dl/si/tab paptab_raw.json;
python3 -I scripts/xcheck.py paptab_raw.json; python3 -I scripts/build.py; python3 -I scripts/finalize.py; python3 -I scripts/schema_check.py curves.json <templates>`.
