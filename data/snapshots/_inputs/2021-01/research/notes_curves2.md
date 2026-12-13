# Working notes: January 2021 curves, part 2 (R 18-22, 25-29 Jan 2021; C 15, 18-22, 25-28 Jan)

Output: `curves.json` in this folder, keyed by R (10 R). It is built by `scripts/build.py` (120 asserts; log in build.log).
- Schema: 2026-11/research/curves_pap_2.json. Top-level key order: C, irs, fra, cds5y, pl_bund_10y, eur_irs, usd_irs, eurpln_close,
  eurpln_session, irs_src, irs_gap_note, [flags], pap_table, pap_close. There is no alt-edition key.
- Method: the same as part 1 (SP/agent_jan_curves1, read for alignment) and the 2026 curves2 notes.

## Schema check
`scripts/schema_check.py` checks every generalized path, the leaf types, and the pairwise key order of every dict.
| Check | Log | Errors |
|---|---|---|
| vs 2026-11 curves_pap_2.json | schema.log | 4 |
| vs all 2026 curves_pap_1/2 (Feb-Nov) | schema_all.log | 4 |
| vs part 1 (agent_jan_curves1/curves.json) | schema_sibling.log | 1 |

All of these errors are the intended deviation in `pap_close.bonds`:
- `pap_close.bonds` is keyed by the 2021 PAP FX/FI benchmarks: PS0123 / DS0725 / DS1030, and **DS0726 instead of DS0725 from C 26 Jan**
  (R 27-29).
  - It replaces the template's OK0128/PS0131/DS1035. Part 1 does the same.
  - The DS0726 key is the one new path against part 1.
- There are no type deviations, no null-only deviations and no order errors.
- No row has a `stamp`: the 2021 PAP tables have no stamp column, so it is null throughout.

## Source 1: Santander Bank Polska daily (Codziennik), archived at erste.pl (irs, fra, cds5y, pl_bund_10y, eur/usd_irs, EUR/PLN)

Downloads:
- Archive: dl/erste_archiwum.html (fetched 8 Dec 2026). Ids from the `01-2021`/`02-2021` groups: dl/ids_all.tsv (scripts/ids.py).
- PDFs 14 Jan - 2 Feb: dl/erste/*.pdf plus pdftotext -layout; fetched as https://www.erste.pl/regulation_file_server/download?id=<id>, all HTTP 200.
- irs_src.url carries the archive's time-stamped form.
- The 14 and 15 Jan issues are the chain base; the 1-2 Feb issues are controls.

Ids:
| R | Id |
|---|---|
| 18 Jan | 162090 |
| 19 Jan | 162095 |
| 20 Jan | 162100 |
| 21 Jan | 162102 |
| 22 Jan | 162107 |
| 25 Jan | 162110 |
| 26 Jan | 162114 |
| 27 Jan | 162115 |
| 28 Jan | 162119 |
| 29 Jan | 162120 |

Form: 3 pages; the author is "Santander Bank Polska". Page 2 has the same layout as the 2026 Erste daily:
- FX block (min/max/open/close/fixing). The fixing equals NBP table A of C for EUR and USD on every C (asserted against api.nbp.pl, dl/nbp).
- Bond table: WS0922 (2L), DS0725 (5L), DS1030 (10L) throughout.
  - The Santander 5L stays DS0725 after PAP and Bloomberg moved to DS0726 (not used).
- IRS PL/US/EZ 1,2,3,4,5,8,10Y (**no 7Y** -> null; irs_gap_note).
- WIBOR.
- FRA 1x4, 3x6, 6x9, 9x12, 3x9, 6x12.
- CDS 5Y USD and the 10Y spread to Bund (PL, FR, HU, ES, IT, PT, IE; DE CDS).

Footnote "Informacje odnoszą się do stawek kupna na rynku międzybankowym na koniec dnia" (**bid**, end of day). Source line "Refinitiv,
Datastream".

Headers: every R daily's IR and FX headers equal C. The format is DD.MM.YYYY for 15-28 Jan (14 Jan: "1/14/2021"; 1 Feb: "29/01/2021").

**Late uploads (URL stamp after the 09:00 open; flagged, values used):**
| R | URL stamp | PDF created |
|---|---|---|
| 18 Jan | 09:32:59 | **09:32:06, after the open** |
| 19 Jan | 09:12:15 | 08:38:19 |
| 20 Jan | 09:20:51 | 08:57:30 |
| 21 Jan | 09:07:11 | 08:42:19 |
| 22 Jan | 09:00:10 | 08:30:22 |
| 25 Jan | 09:04:38 | 08:49:46 |
| 26 Jan | 09:12:29 | 08:38:05 |
| 28 Jan | 09:00:09 | 08:30:06 |

The 27 Jan daily was stamped 08:54:42 and the 29 Jan daily 08:58:51 (both on time).

### Chain (scripts/stale.py -> stale.log)
For every transition 14.01 -> ... -> 01.02, the level differences equal the change columns within 1bp. This holds for:
- PL/US/EZ IRS
- FRA
- WIBOR
- bonds
- CDS and spread

No table was reprinted. All-zero change columns, however, reveal blocks that did not update:

**PL IRS (R 19-27): 4Y 0.50 and 5Y 0.65 with change 0 in every table from 18.01 to 26.01 (7 sessions).**
- Before and after: 15.01 0.51/0.66; 27.01 0.49/0.64.
- Over the same days other series moved:
  - 2Y: +4bp on 22.01, -4bp on 25.01
  - 8Y: -4bp on 25.01
  - DS0725 fixing: 0.34-0.39
  - FRA
- 3Y is 0.34 on six of these days.
- Flagged on R 19-27; the values are kept (no other dated PLN IRS close was found).

**PL IRS 21.01 (R 22): all 7 tenors identical to 20.01, change column 0 everywhere. Likely NOT UPDATED; flagged.**
- On 21 Jan other series moved:
  - BondSpot DS0725 +4, DS0726 +4 and DS1030 +4bp
  - Santander bond table +5/+4bp
  - FRA +0..+2bp
- The Deutsche Bank Polska "Poland Daily" of 22 Jan says "Stawki swap wzrosły o 2-3pb we wszystkich terminach". Its CreationDate is
  10:52 CET (after the open), so it serves as evidence only (dl/db).
- The 22.01 table then moves +1/+4/0/0/0/+2/+2bp.

**PL IRS 20.01 (R 21):** the change is 0 in 6 of 7 tenors. The DB daily of 21 Jan says "+1pb we wszystkich terminach". Flagged as
possibly partly not updated.

**EZ IRS 19.01 (R 20):** the change is 0 in all 7 tenors and the levels equal 18.01. The Bund rose 2bp at 5Y and 10Y (coordinator core
file). Flagged; eur_irs is kept and not used downstream.

**US IRS 18.01 (R 19, MLK Day; no US cash session):** printed with changes 0/+2/0/+1/+1/0/0. These are holiday quotes, kept and flagged
(2026 precedent).

CDS: PL 50 with change 0 in every table (the quote is static all month, as part 1 found). Not flagged.

### Cross-checks
PL-Bund spread, Santander vs BBG PL10Y-DE10Y (PAP table): 175/174, 172/172, 171/170, 172/171, 174/173, 174/172, 173/173, 169/169,
170/170, 172/172 (by C).
- The values agree within 0-2bp.
- The implied Bund leg (Santander 10L minus spread) is 1-5bp above the core-file Bund 10Y (bid vs par).

EUR/PLN, Santander close vs the last PAP quote of C (pips, Santander minus PAP):
| C | Pips | PAP quote |
|---|---|---|
| 15 Jan | -30 | 18:23 |
| **18 Jan** | **-81** | 15:14 |
| **19 Jan** | **-54** | 15:20 |
| 20 Jan | -9 | |
| 21 Jan | +1 | |
| 22 Jan | -22 | |
| 25 Jan | +23 | |
| 26 Jan | -13 | |
| **27 Jan** | **-53** | 15:14 |
| **28 Jan** | **-70** | 15:21 |

Differences of 50 pips or more are flagged, as in part 1. Every PAP quote lies inside the Santander session min-max (asserted).
eurpln_close is Santander's.

## Source 2: PAP Biznes "DZIEŃ NA FX/FI" (pap_close)

strefainwestorow.pl carries the 2021 pieces. Its listing (https://strefainwestorow.pl/wiadomosci?page=N, fetched 8 Dec 2026) puts
15-29 Jan on pages 3418-3441 (dl/si/list; pages fetched in ascending order, so a shift can only duplicate items).
- 18 FX/FI slugs (dl/si/fx/fx_slugs.txt); all fetched with HTTP 200 (dl/si/fx).
- The page time (`<time>`) is used as the publication time.
- forsal.pl carries a subset of the same pieces (dl/forsal; sitemap 2021-1/2-2021). It is used only for cross-checks; its times are
  later (e.g. 15 Jan 18:55 vs 18:40). The 27 Jan piece is on forsal at 16:31 vs strefainwestorow 17:28; the strefainwestorow time is
  used.

Per C, the last piece was used. Its quote time was checked against the previous-session column of a later piece (asserted identical):
| C | Published | Quotes | EURPLN | USDPLN | 2Y | 5Y | 10Y | Pieces on C |
|---|---|---|---|---|---|---|---|---|
| 15.01 | 18:40 | 18:23 | 4.5384 | 3.7525 | 0.023 | 0.35 | 1.19 | 2 |
| 18.01 | 15:44 | 15:14 | 4.5378 | 3.7609 | 0.05 | 0.33 | 1.18 | 2 |
| 19.01 | 15:38 | 15:20 | 4.5352 | 3.7352 | 0.03 | 0.34 | 1.16 | 2 |
| 20.01 | 15:38 | 15:12 | 4.5322 | 3.7432 | 0.03 | 0.36 | 1.18 | 1 |
| 21.01 | 16:16 | 15:54 | 4.5326 | 3.7322 | 0.03 | 0.39 | 1.20 | 2 |
| 22.01 | 16:36 | 16:07 | 4.5389 | 3.7278 | 0.043 | 0.39 | 1.21 | 2 |
| 25.01 | 16:24 | 15:58 | 4.5397 | 3.7450 | 0.01 | 0.38 | 1.18 | 1 |
| 26.01 | 15:42 | 15:17 | 4.5478 | 3.7390 | 0.02 | 0.53 (DS0726) | 1.15 | 1 |
| 27.01 | 17:28 | 15:14 | 4.5521 | 3.7613 | 0.00 | 0.53 | 1.15 | 1 |
| 28.01 | 17:18 | 15:21 | 4.5477 | 3.7510 | 0.011 | 0.54 | 1.17 | 2 |

Notes on the table:
- 2Y = PS0123 and 10Y = DS1030 throughout.
- 5Y = DS0725 up to the 25 Jan piece, then **DS0726 from the 26 Jan 15:42 piece**. There is no footnote; its previous-session column
  0,38 is still the DS0725 yield.
- 2Y values printed with 3 decimals (0,023 / 0,043 / 0,011) are kept as printed.
- The 22 Jan morning piece skipped the 21 Jan 15:54 quotes. The 22 Jan 16:36 piece confirms them.
- The 19 Jan morning piece marks DS1030 with "*dane z zamknięcia z 18 I"; it is a morning piece and is not used.
- The 2021 afternoon pieces quote mid-afternoon (15:12-16:07; 18:23 on 15 Jan). They are therefore not end-of-day closes, unlike the
  2026 ~16:45 quotes.
- Every PAP yield is within 0-3bp of the BondSpot C fixing (SP/raw/bondspot_*.json). No flag at >= 5bp.

## Source 3: PAP/Bloomberg cross-country table (pap_table)

The 2021 equivalent exists: strefainwestorow.pl/wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw (no "-tabela" suffix).
- Every weekday edition from 11 Jan to 5 Feb was fetched (dl/si/tab; some needed retries after timeouts/500).
- R editions were published 07:31-07:56 CET, all before 09:00, so there is no after_C row and no alt edition.
- The header is the edition date, followed by 1D/5D/1M/3M/12M. There is no stamp column. The row order is that of the template
  (13 rows; HU uses 3Y).
- Parser: scripts/paptab.py -> paptab_raw.json.
- As-of model (scripts/xcheck.py -> xcheck.log; LIVE=JP,US):
  - EU/CEE/TR rows: current col = C close, 1D = the previous weekday, 5D = C-7.
  - JP/US rows: live (current = R-morning quote; 1D = C close = d1; 5D = R-7).
- Every c_close is checked in build.py against the next edition's 1D col (non-live) and the 5D col of the edition a week later (all
  rows); the result is in each row note.

All EU/CEE rows verify on every R. JP/US live d1 verify on every R. Exceptions:
- **TR rows**: the 1D/5D of later editions differ by 1-8bp on some dates (5Y 18 Jan 13.29 vs 13.21 in the 20 Jan 1D col; 2Y 19-20 Jan
  14.27 vs 14.28; 2Y 28 Jan 14.22 vs 14.17 in the 4 Feb 5D col). Bloomberg TR generics get revised; this is noted in the row notes.
  c_close = the current col.
- **R 19 (C 18 Jan, US MLK Day)**: US d1 0.13/0.45/1.08 = the 15 Jan close carried. Flagged.
  - The Treasury par curve has no 18 Jan print (core file), so the builder takes 15 Jan.
- **Bloomberg PL generics**:
  - 2Y runs +1..+6bp above the PS0123 fixing.
  - 10Y is +1..+2bp above DS1030.
  - **5Y switched DS0725 -> DS0726 between the 25 Jan (0.39) and 26 Jan (0.54) closes**, so the 5Y 5D/1M/3M/12M cols of R 27-29 refer
    to older bonds (row notes).

## Flags (by R)
| R | Flags |
|---|---|
| 18 | Late upload (PDF created 09:32, after the open). |
| 19 | Late upload; PL IRS 4Y/5Y possibly stale; Santander US IRS MLK holiday quotes; PAP US d1 = 15 Jan close carried; EUR/PLN -81 pips. |
| 20 | Late upload; PL 4Y/5Y; EZ IRS 19.01 possibly not updated; EUR/PLN -54 pips. |
| 21 | Late upload; PL 4Y/5Y; PL IRS 20.01 possibly partly not updated. |
| 22 | Late upload (10 s); PL 4Y/5Y; **PL IRS 21.01 likely not updated (levels probably 2-3bp low)**. |
| 25 | Late upload; PL 4Y/5Y. |
| 26 | Late upload; PL 4Y/5Y. |
| 27 | PL 4Y/5Y. |
| 28 | Late upload (9 s); EUR/PLN -53 pips. |
| 29 | EUR/PLN -70 pips. |

## Gaps / alternatives tried
- No 7Y PLN IRS anywhere (null).
- No alternative dated PLN IRS close was found to replace the stale Santander tenors:
  - Deutsche Bank Polska "Poland Daily" (dl/db): text on swap moves only, no levels.
  - Bank Millennium "Raport dzienny" 22 Jan (dl/mill): equity daily, no IRS.
  - Part 1 found PKO (no IRS/FRA table), mBank (404) and BGK (403).
- All IRS/FRA values are Santander bid, as in the 2026 Erste series.

## Run (W = this folder, RAW = SP/raw)
```
python3 -I scripts/ids.py dl/erste_archiwum.html 01-2021,02-2021 > dl/ids_all.tsv
scripts/fetch_erste.sh dl/ids_fetch.tsv dl/erste
python3 -I scripts/erste.py dl/erste erste_raw_all.json > erste_parse.log
python3 -I scripts/stale.py erste_raw_all.json > stale.log
scripts/fetch_si_list.sh 3418 3450 dl/si/list
scripts/fetch_fx.sh dl/si/fx/fx_slugs.txt dl/si/fx
python3 -I scripts/fxparse_si.py dl/si/fx fx_raw.json
scripts/fetch_list.sh dl/forsal/fx/urls.txt dl/forsal/fx
python3 -I scripts/fxparse.py dl/forsal/fx fx_forsal_raw.json
scripts/fetch_tab.sh 2021-01-11 2021-02-05 dl/si/tab
python3 -I scripts/paptab.py dl/si/tab paptab_raw.json
python3 -I scripts/xcheck.py paptab_raw.json xcheck_obs.json
python3 -I scripts/build.py $W $RAW
python3 -I scripts/schema_check.py curves.json <templates>
```
