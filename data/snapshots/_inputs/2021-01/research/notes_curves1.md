# Working notes: January 2021 curves, part 1 (R 30 Dec 2020, 4, 5, 7, 8, 11-15 Jan 2021; C 29, 30 Dec, 4, 5, 7, 8, 11-14 Jan)

Output: `curves.json` in this folder, keyed by R (10 R), built by `scripts/build.py` (log: build.log). It follows the schema of
2026-11/research/curves_pap_1.json. Top-level key order: C, irs, fra, cds5y, pl_bund_10y, eur_irs, usd_irs, eurpln_close, eurpln_session,
irs_src, irs_gap_note, [flags], pap_table, [pap_table_1231_edition], pap_close.

## Schema check

`scripts/schema_check.py` -> schema_check.log. It checks every generalized path against the Sep/Nov 2026 curves_pap files and all 2026 curves
files for types and key order. It reports 5 "errors", and all of them are intended deviations:
- **`pap_close.bonds`** is keyed by the 2021 PAP FX/FI benchmarks **PS0123 / DS0725 / DS1030** (2Y/5Y/10Y), as the brief allows.
  - It replaces OK0128/PS0131/DS1035; this accounts for 3 new paths and 1 order error.
- **The alt edition is named `pap_table_1231_edition`** (R 4 Jan), following the `pap_table_MMDD_edition` precedents (May, Nov 2026).
  - Its top-level order is the same as Nov R 12; the checker only flags the literal key name.

Null-only deviations:
- **`irs_src.created`, `upload`, `side`, `side_note`, `url`, `header_date`** are null for R 30 Dec, because no daily exists.
- **IE row arrays and values** are null where Ireland is missing from the PAP table (6-13 Jan editions).
- **`pap_table.rows.IE.2Y[]`** has one null: the 12M cell prints "#N/A N/A" in the 4 Jan and 5 Jan editions.
- No row has a `stamp`: the 2021 tables have no stamp column, so it is null throughout, as in the unstamped Sep/Nov 2026 editions.

Builder replay: `scripts/sim_builder.py` follows the build_specs_nov.py rules (alt pick if more than 3 after_C rows; EU/CEE/TR rows only;
live rows dropped; after_C -> [d1, None] + 5D..). Result in sim_builder.log: **315 values, 0 mismatches** against c_close.
- R 4 Jan switches to the 31 Dec alt edition.
- **R 30 Dec has an empty IRS/FRA block.** The builder must handle irs and fra being all null.

## Source 1: Santander Bank Polska daily (Codziennik), archived at erste.pl

Archive: dl/archiwum.html (my fetch, 5.2 MB). Groups 12-2020 (15 items, 1-22 Dec) and 01-2021 (19 items, 4-29 Jan); item list in dl/ids.tsv.
- PDFs, headers and text are in dl/pdf/.
- Parser: scripts/parse_sbp.py (page 2; comma decimals in the 11 and 12 Jan issues normalised) -> sbp_raw.json.
- Chain check: scripts/chain.py -> chain.log.

**Form of the 2021 issues:** page 2 has the same layout as the 2026 Erste daily:
- FX block ("Poprzednia sesja na rynku FX": min/max/open/close/fixing for EUR/PLN, USD/PLN, EUR/USD; the fixing = NBP table A of the header date)
- bond table (WS0922 2L, DS0725 5L, DS1030 10L)
- **PL/US/EZ IRS 1,2,3,4,5,8,10Y** (no 7Y) with change columns
- WIBOR O/N to 1Y
- **FRA 1x4, 3x6, 6x9, 9x12, 3x9, 6x12**
- "Miary ryzyka fiskalnego": **CDS 5Y USD** and the **10Y spread to Bund** for PL, FR, HU, ES, IT, PT, IE, DE

Footnote: "**Informacje odnoszą się do stawek kupna na rynku międzybankowym na koniec dnia**" = bid, interbank, end of day. Source line:
"Refinitiv, Datastream".

Header formats vary between issues: "M/D/YYYY" (1/4/2021, 1/6/2021, 1/12/2021 ...), "DD.MM.YYYY" (08.01.2021, 11.01.2021) and the typo
"12/31/2019" (4 Jan issue). PL CDS is 50 with change 0 in every table from 14 Dec to 29 Jan, so the CDS quote is effectively static.

Chain: for every consecutive pair of tables (31.12 -> 4.1, 6.1 -> 7.1 ... 14.1 -> 15.1), level differences equal the change columns within
1bp for PL IRS, US IRS, EZ IRS, FRA, bonds and the spread. There are no reprints and no stale tables. The one exception is US 10Y in the
12.01 table (1.13 with change -4, while 11.01 was 1.13; flagged, not used). The FX fixing column equals the NBP fixing of the header date in
every issue (checked against api.nbp.pl, dl/nbp/).

Per R:
- **R 30 Dec 2020 (C 29 Dec): no daily.** The 22 Dec issue (id 161683) states "To ostatnie wydanie Codziennika w tym roku. Następny zostanie
  opublikowany 4 stycznia 2021". The archive has nothing between 22 Dec and 4 Jan. Probing unlisted ids was not possible (refused by the
  sandbox permission classifier).
  - Alternatives searched, none with a 29 Dec PLN IRS/FRA close:
    - PKO Dziennik Ekonomiczny (no IRS/FRA table, only PL2Y/5Y/10Y yields)
    - mBank "komentarz dzienny" (daily_YYYY_MM_DD.pdf is 404 for all 2020 H2/2021 dates)
    - Deutsche Bank Polska daily (no swap table; 29-31 Dec 404)
    - BGK Biuletyn ekonomiczny (Cloudflare 403)
  - All Santander fields are null. Flagged.
- **R 4 Jan (C 30 Dec): header "12/31/2019" (= 31 Dec 2020), DERIVED.** C = printed level minus change column, assuming the changes are
  measured against 30 Dec, the previous Datastream day. The May/Nov 2026 holiday precedents applied block by block:
  - PL IRS changes are all 0 (printed = C).
  - FRA changes 0/+4/+3/+1/+1/+3: derived 0.16/0.12/0.12/0.13/0.16/0.17.
  - US IRS (31 Dec US session) and EZ IRS (0 changes): derived.
  - CDS 50 (0) and spread 182 (0) kept.
  - FX block = 31 Dec session, fixing 4.6148 = NBP 31 Dec: eurpln_close and eurpln_session null, fx_header_date null.
  - The 5 Jan daily is consistent with the 31.12 levels (audit only).
- **R 7 Jan (C 5 Jan): header 1/6/2021 (Epiphany, no daily on 6 Jan), DERIVED** (level minus change):
  - PL IRS changes +1/0...; FRA 0/+5/+3/+3/0/0; US +1..+7 (6 Jan US session); EZ 0..+1.
  - pl_bund_10y = null: 179 (-4) is a 6 Jan number, derivable 183. cds5y = null. Both follow the Nov 2026 R 12 precedent.
  - FX block = 6 Jan offshore session, its fixing = NBP 5 Jan carried: all null.
  - Upload 09:13:09 CET: 13 min after the open (recorded in irs_src.upload).
- **R 5, 8, 11, 12, 13, 14, 15 Jan:** tables headed C, read as printed.
  - The 8 Jan upload is 09:04 (recorded).
  - EUR/PLN closes vs the PAP afternoon quote differ by 4-163 pips. PAP pieces quote 15:10-16:00 and the złoty moved late on 7 Jan and after
    the MPC on 13 Jan. Pips >= 50 are flagged; values kept.

## Source 2: PAP Biznes "DZIEŃ NA FX/FI" afternoon pieces (pap_close)

Sources: strefainwestorow.pl (C-dated URL, page time), and the same pieces on forsal.pl (datePublished, later).
- The 2021 afternoon pieces are **early by the 2026 standard**: published 15:32-16:15 (18:40 on 15 Jan), with quotes 15:10-15:59.
- Table columns: EUR/PLN, USD/PLN, CHF/PLN, EUR/USD, **PS0123 (2Y), DS0725 (5Y), DS1030 (10Y)**.
- C-dated pieces found: 29 Dec, 30 Dec, 5 Jan, 8 Jan, 12 Jan, 13 Jan.
- **No C-dated piece found for 4, 7, 11 and 14 Jan.** Forsal's tag listings (rynki-dlugu, rynki-walutowe) carry only these; strefainwestorow
  has no searchable listing for 2021. For these four, pap_close is the previous-session column of the next piece (5 Jan "poniedziałek
  15.57", 8 Jan "czwartek 15.23", 12 Jan "poniedziałek 15.27", 15 Jan "czwartek 15.16"), with url/time of that piece. This is a C-dated
  value read from a later page (April 2026 precedent). Flagged.

Cross-check against the BondSpot C fixings (SP/raw/bondspot_*.json): all within 2bp, so there are no >= 5bp flags.

## Source 3: PAP/Bloomberg cross-country table (pap_table)

The 2021 equivalent exists: strefainwestorow.pl/wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw (no "-tabela" suffix in 2021).
It is published about 07:31-07:54 CET on R (31 Dec 08:50; 6 Jan 13:18).
- Columns: "2021-01-04" (literal header), 1D, 5D, 1M, 3M, 12M. No stamp column.
- Rows: PL, HU (3/5/10Y), CZ, TR, IE, IT, PT, ES, DE, FR, UK, JP, US. IE is missing on 6-13 Jan (row kept, null).
- Parser: scripts/paptab.py -> paptab_raw.json. Cross-edition check: scripts/xcheck.py (current col vs next edition 1D col).

EU/CEE/TR rows:
- **Regular R:** the current col = the next edition's 1D col for every EU/CEE/TR cell, except TR 10Y on 30 Dec (12.48 vs 12.50; noted). So
  the current col = C close.
- **R 5 Jan:** the next edition (6 Jan, holiday, 13:18) has no C-based 1D col; chain check only.
- **R 4 Jan:** CZ, TR, PT, ES, FR and UK carry 31 Dec closes (after_C; d1 = current col of the 31 Dec 08:50 edition); PL, HU, IE, IT and DE
  carry the 30 Dec close.
  - Alt `pap_table_1231_edition` (31 Dec 08:50, inside the window): all EU rows = 30 Dec close. The builder uses it (6 after_C rows).
- **R 7 Jan:** every EU/CEE/TR row except PL is after_C (6 Jan close). d1 = 1D col = 5 Jan close, cross-checked against the 6 Jan 13:18
  edition.
  - PL current = 5 Jan close carried; the 8 Jan edition's 1D col confirms it.
  - The 6 Jan edition is NOT added as an alt: its current col is intraday 6 Jan, and the builder would read it.
- **PL row:** the Bloomberg 2Y generic runs +1..+4bp above the BondSpot PS0123 fixing; 5Y/10Y are within 0-3bp of DS0725/DS1030.

JP/US rows (excluded by the builder):
- **JP:** live = true (07:30-07:55 CET = 15:30-15:55 JST, an R-dated quote); d1 = 1D col.
  - R 11 Jan: 11 Jan Japanese holiday, current = 8 Jan close, live false.
  - R 12 Jan: d1 = 8 Jan close carried.
  - R 7 Jan: d1 from the 6 Jan edition.
- **US:** the column matching the US Treasury par C close within 1bp (coordinator core_*.json, cross-check only) is used.
  - The 2021 US 1D field is often stale, so R 5, 11 and 14 Jan use the current col (live false).
  - R 13 and 15 match neither column; the 1D col is used by convention.
  - R 4 and 7 Jan take d1 from the 31 Dec and 6 Jan editions.

## Gaps / open items
- R 30 Dec: no IRS/FRA/CDS/spread/EUR-USD IRS/FX session (holiday break of the Santander daily; no alternative found).
- No 7Y IRS anywhere (table has 1-5, 8, 10Y).
- pap_close for C 4, 7, 11 and 14 Jan comes from the next piece's previous column. A dedicated C-dated piece may exist on PAP Biznes or
  bankier but was not found.
- All values are bid (Santander/Datastream end-of-day bid), the same convention as the 2026 Erste series.

## Downloads (all fetched 8 Dec 2026)
- dl/archiwum.html, dl/ids.tsv
- dl/pdf/*.pdf|.hdr|.txt (Santander, 14 Dec 2020 - 29 Jan 2021)
- dl/nbp/ (NBP A EUR/USD)
- dl/si/t*.html (PAP tables 30 Dec - 18 Jan, incl. 31 Dec and 6 Jan), dl/si/fx*.html (strefainwestorow FX/FI pieces)
- dl/forsal/ (forsal FX/FI pieces + tag listings), dl/pko, dl/db, dl/mbank, dl/bgk (failed alternatives), dl/money (ISBnews/CMC piece, not
  PAP)
