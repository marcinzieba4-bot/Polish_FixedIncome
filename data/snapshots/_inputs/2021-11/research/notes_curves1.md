# Working notes: November 2021 curves, part 1 (seed R 29 Oct + R 2-5, 8-10, 12, 15, 16 Nov; C 28-29 Oct, 2-5, 8-10, 12, 15 Nov)
Output: curves.json in this folder, keyed by R (11 R). Same per-R schema as 2026-11/research/curves_pap_1.json. Top-level key order: C, irs, fra, cds5y,
pl_bund_10y, eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src, irs_gap_note, [flags], pap_table, pap_close. No alt-edition key.

**Schema check: 0 errors** (scripts/schema_check.py: key order and key set of every dict and leaf types per generalized path).
- schema_check.log is against 2026-11 curves_pap_1+2. The notices there are all expected:
  - null irs/fra/eur_irs/usd_irs and irs_src.created/header_date: R 12 Nov only, where no daily exists.
  - numeric pap_close.bonds values: the 2021 benchmarks are quoted; in November 2026 all three bonds were null.
- schema_check_all.log is against all 2026 curves_pap files. The only new null leaves are the R 12 Nov ones; irs.* null and numeric bonds both have earlier precedents.
- `stamp` is never a list here: the 2021 table has no stamp column.

**Builder replay (sim_builder.log): 0 mismatches.** scripts/sim_builder.py replays the PAP part of build_specs_nov.py (edition pick, PLN rows only, live rows
dropped, after_C -> [d1, None] + arr[2:]). All 363 PLN row/tenor values equal c_close.

**Other checks.**
- build.log: 75 asserted checks, 0 FAIL. They cover the header dates, Santander fixing = NBP table A, and pap_close quotes = the next piece's previous-session column.
- verify.log: every c_close/d1 value used is confirmed by at least one other edition column (1D/5D of other editions, market calendars applied), with 0
  disagreements. Later editions are read only to cross-check C-dated values.

Optional keys used: `flags` (10 of 11 R), row `note`, `pap_close.note`. Extra 2021 content: pap_close.bonds = {DS1023, PS1026, DS0432} with yields (the 2021
benchmarks, as the brief asked).

## Sources / access (all fetched 8 Dec 2026)
- **Santander Bank Polska Codziennik, archived at erste.pl** (https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum, 5.2 MB, groups 10-2021 = 21 items,
  11-2021 = 19 items). PDF: https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (curl -L, browser UA; no 5xx seen). irs_src.url uses the
  archive's time<YYYYMMDDhhmmss> form. The URL stamp = HTTP Last-Modified in Warsaw local time (CEST +2 up to 29 Oct, CET +1 from 2 Nov).
  - Ids: 28-10 163686 (chain base), 29-10 163689, 02-11 163694, 03-11 163695, 04-11 163697, 05-11 163699, 08-11 163703, 09-11 163706, 10-11 163709,
    15-11 163712, 16-11 163719, 17-11 163721 (audit).
  - **There is no daily dated 12 Nov.** Probes of unlisted ids:
    - 163710 = Tygodnik ekonomiczny of 10 Nov (17:14), with no rate tables
    - 163711 = 404
    - 163713 = Komentarz of 15 Nov
    - 163714/163716 = xlsx, 163715 = index portfolio PDF
    - 163717/163718 = 404
- **Layout (2021) and side.** 3 pages, Word 2016. Page 2 carries the rate tables:
  - "Poprzednia sesja na rynku FX <date>" with EURPLN/USDPLN/EURUSD min/max/otwarcie/zamkn./fixing
  - "Rynek stopy procentowej <date>"
  - bond table: DS1023 (2L), DS0726 (5L), DS0432 (10L); not used
  - "Stawki IRS na rynku międzybankowym**": PL/US/EZ 1L, 2L, 3L, 4L, 5L, 8L, 10L with changes; no 7L, so irs '7' = null
  - WIBOR
  - "Stawki FRA (na rynku międzybankowym)**": 1x4, 3x6, 6x9, 9x12, 3x9, 6x12
  - "Miary ryzyka fiskalnego": CDS 5Y USD and "Spread 10L*" (spread of 10Y government bonds to 10Y Bunds), for PL/FR/HU/ES/IT/PT/IE/DE
  - **Side:** the footnote "**Informacje odnoszą się do stawek kupna na rynku międzybankowym na koniec dnia" applies to the IRS and FRA tables, so the quotes are
    **bid**, interbank, end of day. Source line "Źródło: Refinitiv, Datastream" (2026: LSEG).
  - Dates are dd.mm.yyyy or dd/mm/yyyy (both occur). Decimal points, not commas.
  - Quirks: the HU spread prints "0 / -415" in the 01/11 table. The CDS change column is always 0.
- **PDF CreationDate (raw, local) / URL stamp (Warsaw):**
  - 29 Oct 08:51:56 / 08:54:04
  - 2 Nov 08:37:37 / 09:01:46; 3 Nov 08:30:22 / 09:07:25; 4 Nov 08:33:11 / 09:09:52; 5 Nov 08:43:19 / 09:24:56
  - **8 Nov 09:06:31 / 09:28:00**; **9 Nov 09:23:50 / 09:27:32**
  - 10 Nov 08:32:19 / 09:20:37; 15 Nov 08:34:53 / 09:29:16; 16 Nov 08:32:46 / 08:36:38
  - In 2021 the daily normally went online around 09:00-09:30. Only 8 and 9 Nov were also created after 09:00; those two are flagged (values used). The other
    upload stamps are recorded in irs_src.upload only.
- **NBP API table A** (EUR, USD), 25 Oct-17 Nov: 210/A (28 Oct) 4.6284 ... 218/A (10 Nov) 4.6007, 219/A (12 Nov) 4.6412, 220/A (15 Nov) 4.6365.
  Every Santander fixing = the NBP fixing of its header date (asserted). The 01/11 table shows 4.6208, which is 211/A of 29 Oct (no fixing on the holiday).
- **PAP/Bloomberg table, 2021 URL:** https://strefainwestorow.pl/wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw (no "-tabela" suffix; the
  2026-style URL is 404 for 2021).
  - An edition exists for every weekday 20 Oct-24 Nov except **Mon 1 Nov** (none). There is also an edition on **Thu 11 Nov at 09:54**.
  - Columns: "Rentowność <yyyy-mm-dd>", 1D, 5D, 1M, 3M, 12M. **No stamp column** (stamp = null everywhere).
  - Same 13 countries and order as 2026 (HU 3Y/5Y/10Y), footer "Rentowności dla typowych obligacji, podane za agencją Bloomberg. (PAP Biznes)".
  - Publication times 06:34-06:58 (11 Nov 09:54).
- **PAP Biznes "DZIEŃ NA FX/FI"** on strefainwestorow.pl. Located via the listing https://strefainwestorow.pl/wiadomosci?page=N (60 items per page; fetched
  p2880-2934 = 17 Nov back to 21 Oct, slow: about 1 page/min through the proxy; run 3 fetchers in parallel). Page map:
  - 28 Oct p2921-2924; 29 Oct p2918-2921; 1 Nov p2918; 2 Nov p2915-2918; 3 Nov p2912-2915; 4 Nov p2909-2912; 5 Nov p2905-2909
  - 8 Nov p2902-2905; 9 Nov p2898-2902; 10 Nov p2895-2898; 11 Nov p2894-2895; 12 Nov p2892-2894; 15 Nov p2890-2892; 16 Nov p2886-2890
  - 17 Nov p2883-2886; 18 Nov p2880-2883
  - **Part 2 hint:** 19-30 Nov should be roughly p2850-2880 (p2850 = 6 Dec).
  - Two pieces per session (morning ~09:30, afternoon 16:00-16:55). 3 Nov also has an 18:16 piece (quotes 18:01, after the MPC decision). No pieces on 1 Nov or
    11 Nov.
  - The quote table has three columns (current, then two previous quotes with weekday and time) and rows EUR/PLN, USD/PLN, CHF/PLN, EUR/USD, **DS1023, PS1026,
    DS0432**: the 2Y/5Y/10Y benchmarks, unchanged 28 Oct-16 Nov, with no "*" benchmark footnote anywhere.
- BondSpot fixings (coordinator's SP/raw/bondspot_*.json) are used only to identify the Bloomberg generics. DS0432 is not on the 2021 fixing list.
- Not usable for R 12 Nov:
  - Bank Millennium daily211112.pdf: 404. Its dailies carry only IRS 2Y/5Y/10Y. Note that its 15 Nov daily prints a 10 Nov-like block (EUR/PLN 4.5953, WIBOR
    3M 1.57), which is unreliable.
  - mBank daily_2021_11_12.pdf: 404.
  - PKO BP Dziennik Ekonomiczny: no IRS/FRA table.
  - BGK Biuletyn: Cloudflare challenge (403), no Wayback copy.
  - Deutsche Bank Polska daily: published ~11:45, i.e. after the open; 12 Nov is 404.

## A. Santander tables (irs, fra, cds5y, pl_bund_10y, eur/usd IRS, EUR/PLN)
**Chain** (scripts/chain.py on erste_raw.json): 27.10 -> 28.10 -> [01/11] -> 02/11 -> 03/11 -> 04/11 -> 05.11 -> 08.11 -> 09.11 -> [gap] -> 12/11 -> 15/11 -> 16/11.
- Every PL/US/EZ IRS, FRA, bond and spread change column equals the day-on-day level difference within 1bp, **except into 01/11 and into 12/11.**
- No block is an exact copy of the previous one (no stale FX block).

**R 2 Nov: the table is headed 01/11/2021 (All Saints, Polish holiday). DERIVED 29 Oct; May 2026 R 4 / Nov 2026 R 12 precedent; flagged.**
- The 01/11 change columns are not the differences from 28.10 (e.g. PL IRS 1Y +16 vs -2), but the 02/11 changes do equal the differences from the 01/11 levels.
  So the 01/11 block is a 1 Nov (offshore/London) LSEG quote measured from unprinted 29 Oct levels.
- irs/fra/usd_irs/eur_irs = level minus change (+-1bp):
  - PL IRS 1.99/2.40/2.58/2.66/2.69/2.73/2.77
  - FRA 1.31/1.99/2.41/2.72/2.21/2.61
- cds5y and pl_bund_10y are null: 52 and 301 are printed under the 01/11 header.
- The FX block is the 1 Nov session, so eurpln_close is null and min/max/open/close are null. The fixing 4.6208 (NBP 211/A, 29 Oct) is kept.
- The bond table carries change 0 (29 Oct levels carried).

**R 12 Nov: no Santander daily (flagged).** All irs/fra/eur/usd IRS, cds5y, pl_bund_10y and eurpln_close are null. eurpln_session.fixing is NBP 218/A 4.6007; the
other session leaves are null.
- irs_src.url is the archive page; created and header_date are null; upload explains the gap.
- The 15 Nov daily (12/11 table) cannot reconstruct 10 Nov: its changes are measured from the 11 Nov LSEG levels, as the 01/11 case shows.

**PL-Bund spread basis.** The PL leg is Santander's DS0432 bid. The Bloomberg PL10Y-DE10Y gap is 4-8bp lower (e.g. 28.10 305 vs BBG 300). Do not mix the two
bases. pl_bund_10y is never computed from Bloomberg here.

**EUR/PLN close, Santander minus the last PAP quote of C** (pips):
- 28.10 **+51 (flag R 29 Oct**; the gap is in EUR/USD on ECB day); 02/11 +11; 03/11 -9 (vs the 18:01 quote); 04/11 +15; 05.11 +4
- 08.11 **-75 (flag R 9 Nov**; USD/PLN also lower, the zloty firmed after 16:06); 09.11 +20; 12/11 +23; 15/11 -21
- Kept as published (eurpln_close is Santander's by convention; 2026 precedents of 66/73 pips).

## B. PAP/Bloomberg table (pap_table)
Edition = the R edition (06:34-06:58, before 09:00), unstamped. intraday_on_C is false everywhere.

**Column dating**
- Non-live EU/CEE/TR rows: current = the market's previous session, 1D = the session before that, 5D = current minus 7 days.
- JP/US are live (06:xx CET = 14:xx JST; US overnight). Their 1D = the last close before R, and 5D = the close on R-7.
- These rules are confirmed by 1D/5D cross-checks over 20 Oct-24 Nov (scripts in build.py: OBS/verify).

**Holiday and stale patterns (all handled in rows/flags):**
- **PL 2Y generic prints on Polish holidays; 5Y/10Y do not.**
  - 2 Nov edition: 2Y current = 1D = 1.99 (1 Nov print = 29 Oct close); 5Y/10Y current 2.40/2.84 = 29 Oct close, 1D = 28 Oct.
  - 12 Nov edition: 2Y current 2.94 = 11 Nov holiday print, 1D 2.88 = 10 Nov close; 5Y/10Y arrays repeat the 11 Nov edition (current 2.98/2.87 = 10 Nov,
    1D = 9 Nov).
  - In R 12 the PL row is after_C with d1 = 2.88/2.98/2.87, the mirror image of the 2026 R 12 case.
- **R 2 Nov:** no 1 Nov edition. CZ, TR, IE, IT, PT, ES, DE, FR and UK show 1 Nov closes, so they are after_C with d1 = 1D = 29 Oct (= the 8 Nov edition 5D).
  - TR d1 = 28 Oct (29 Oct Turkish holiday).
  - PL and HU (1 Nov holidays) show the 29 Oct close.
  - JP/US 1D = 1 Nov (post-C). No edition published by R carries their 29 Oct close; this is in the row notes.
- **R 3 Nov (Japanese holiday on R):** JP and US are not live; current = the 2 Nov close (US = Treasury +-1bp). The rows are noted (2026 R 3 Nov precedent).
- **R 4 Nov:** JP d1 is the 2 Nov close (3 Nov Japanese holiday). Flagged.
- **R 10 Nov:** HU arrays are identical to the 9 Nov edition (8 Nov close; the 11 Nov edition is a copy as well). Flagged.
  - [Post-R audit: true 9 Nov 2.77/3.31/3.90 and 10 Nov 2.97/3.34/3.87, from the 17 and 18 Nov edition 5D cols. HU was moving fast.]
- **R 12 Nov:** the R edition has 11 Nov closes for the EU/CEE/TR rows (after_C, d1 = 1D = 10 Nov, confirmed by the 11 Nov 09:54 edition 1D col).
  - HU: after_C, but its 1D is the stale 8 Nov value. Flagged; c_close is not C-dated.
  - JP c_close comes from the 11 Nov 09:54 edition 1D col (10 Nov; 2026 June precedent).
  - US: 1D = the 10 Nov close carried over Veterans Day.
  - The 11 Nov 09:54 edition is NOT added as `pap_table_1111_edition`: its EU current cols are intraday 11 Nov, so all its rows would be live. The builder keeps
    the main edition because no alt key exists.
- **R 29 Oct:** CZ row = reprint of the 28 Oct edition (28 Oct Czech holiday, 27 Oct close). Flagged.
- **TR 2Y (and 5Y on 29 Oct) often not refreshed.** The array is identical to the previous edition in the 29 Oct, 3 Nov, 9 Nov, 12 Nov (after_C anyway) and
  16 Nov editions. Flagged per R (2026 TR 10Y precedent).
- **PL generics vs the BondSpot C fixing** (per-R numbers in each PL row note):
  - 2Y = +1..+9bp over OK0423, -3..+5bp around DS1023 (the PAP FX/FI 2Y benchmark)
  - 5Y = PS1026 +0..+4bp (+8bp on 3 Nov, MPC day)
  - 10Y: DS0432 has no fixing (vs DS1030 +1..+20bp)
  - No visible generic roll in the window.
- **Calendar notes for part 2:**
  - 17 Nov is a Czech holiday, but Bloomberg printed CZ that day (the 18 Nov edition 1D = 3.30 vs 17 Nov current 3.30/3.29).
  - 23 Nov is a Japanese holiday.
  - 25 Nov is US Thanksgiving.

## C. pap_close (last DZIEŃ NA FX/FI piece on C)
Each piece's quotes are asserted equal to the previous-session column of the next piece (weekday and time).

| C | published | quotes | EUR/PLN | USD/PLN | DS1023 | PS1026 | DS0432 | BBG-PAP bp |
|---|---|---|---|---|---|---|---|---|
| 28.10 | 16:54 | 16:41 | 4.6180 | 3.9572 | 1.819 | 2.36 | 2.84 | +2/+2/+2 |
| 29.10 | 16:12 | 15:50 | 4.6151 | 3.9694 | 1.95 | 2.39 | 2.83 | +4/+1/+1 |
| 02.11 | 16:20 | 15:51 | 4.6082 | 3.9743 | 2.137 | 2.49 | 2.88 | +2/-1/-1 |
| 03.11 | 18:16 | 18:01 | 4.5925 | 3.9652 | 2.334 | 2.65 | 2.98 | +3/+1/+1 |
| 04.11 | 16:02 | 15:41 | 4.5996 | 3.9834 | 2.674 | 2.77 | 2.96 | +3/-1/-4 |
| 05.11 | 16:36 | 16:01 | 4.5966 | 3.9873 | 2.613 | 2.76 | 2.88 | +3/0/-1 |
| 08.11 | 16:29 | 16:06 | 4.5951 | 3.9688 | 2.709 | 2.84 | 2.91 | +4/+3/+2 |
| 09.11 | 16:36 | 16:07 | 4.5913 | 3.9623 | 2.74 | 2.83 | 2.86 | +4/+2/0 |
| 10.11 | 16:26 | 16:07 | 4.6149 | 3.9934 | 2.821 | 2.93 | 2.84 | **+6/+5/+3 (flag R 12)** |
| 12.11 | 16:43 | 16:27 | 4.6323 | 4.0454 | 2.99 | 3.03 | 2.84 | **+3/+3/+8 (flag R 15)** |
| 15.11 | 16:53 | 16:38 | 4.6433 | 4.0635 | 3.027 | 3.10 | 2.93 | +3/+2/+3 |

- The afternoon pieces print DS1023 with 3 decimals; kept as printed.
- The PAP DS0432 quote looks stale on 10-12 Nov: 2.84 at 09:42 and 16:07 on 10 Nov and again at 16:27 on 12 Nov. PS1026 rose 10bp intraday on 10 Nov.
  Flagged as "PAP close note" for R 12 and R 15.
- In 2021 the pieces close at ~16:00-16:40 (the 2026 pieces close at 16:40-17:05).

## Flags (by R)
- 29 Oct (seed): Santander EUR/PLN +51 pips vs PAP; PAP CZ holiday reprint; PAP TR 2Y/5Y not refreshed.
- 2 Nov: Santander header 01/11, values derived to 29 Oct (CDS/spread/EUR/PLN null); PAP table: no 1 Nov edition, after_C rows.
- 3 Nov: PAP TR 2Y not refreshed.
- 4 Nov: PAP JP d1 = 2 Nov (Japanese holiday on C).
- 5 Nov: none.
- 8 Nov: Santander created/uploaded after 09:00 (values used).
- 9 Nov: Santander created/uploaded after 09:00; Santander EUR/PLN -75 pips vs PAP; PAP TR 2Y not refreshed.
- 10 Nov: PAP HU not refreshed (8 Nov close).
- 12 Nov: Santander daily missing (all IRS/FRA null); PAP after_C (11 Nov edition logic); PAP HU 1D stale; PAP close note (+6/+5/+3, DS0432 flat).
- 15 Nov: PAP close note (10Y +8bp, DS0432 stale).
- 16 Nov: PAP TR 2Y not refreshed.

## Gaps
- IRS 7Y is null for all R (not in the 2021 table).
- R 12 Nov: no PLN IRS/FRA, CDS, spread, EUR/USD IRS or Santander EUR/PLN session.
  - C-dated alternatives: pap_close (PAP 10 Nov 16:07); Bloomberg PL/DE in pap_table (PL10Y-DE10Y gap 312bp on the Bloomberg basis); NBP fixing 4.6007.
- R 2 Nov: IRS/FRA/EUR/USD IRS are derived (+-1bp), not read. cds5y, pl_bund_10y and eurpln_close are null.
- Not C-dated (labelled and flagged):
  - CZ R 29 Oct (27 Oct); TR 2Y stale rows; HU R 10/12 Nov (8 Nov); TR d1 R 2 Nov (28 Oct)
  - JP R 4 Nov (2 Nov); JP/US R 2 Nov (1 Nov)
- Nothing is filled from memory. Commentary in the dailies and pieces was not used for any value. Later editions/pieces were read only to date or cross-check
  C values.

## Note for downstream (2021 build_specs)
- **ERSTE special cases needed:**
  - R 2021-11-02: header "01/11/2021 (29 Oct levels derived: level minus change column, +-1bp)". cds5y/pl_bund_10y are null, so drop the CDS/spread sentence.
  - R 2021-11-12: irs/fra are all null. The builder must handle `irs` with null pillars (no Santander daily); the IRS/FRA paragraph should say the Santander
    daily was not published on 12 Nov 2021.
- src_label wording: "LSEG/Refinitiv end-of-day interbank bid rates in the Santander Bank Polska daily (Codziennik) of DD Mon 2021, archived at erste.pl".
- pap block: the 2021 table has no stamps, so row_stamps will read "not stamped". The url has no "-tabela".
- pap_close: `bonds` = {DS1023, PS1026, DS0432} with yields; y2/y5/y10 are the same bonds.

Scripts (scripts/): ids.py, fetch_erste.sh, erste.py, chain.py, fetch_si.sh, paptab.py, xcheck.py, obs.py (exploration), fetch_list.sh, fetch_fx.sh, fxparse.py,
build.py (all logic, asserts, flags), schema_check.py, sim_builder.py.
Run: `python3 -I scripts/erste.py dl/erste erste_raw.json; python3 -I scripts/paptab.py dl/si/tab paptab_raw.json; python3 -I scripts/fxparse.py dl/si/fx fx_raw.json;
python3 -I scripts/build.py . <SP>/raw; python3 -I scripts/schema_check.py curves.json <2026 curves_pap files>; python3 -I scripts/sim_builder.py curves.json`.

## Follow-up (coordinator request): R 12 Nov from the 15 Nov daily's change column - NOT applied
- The 15 Nov daily (id 163712, tables headed 12/11) gives "level minus change" values:
  - PL IRS 2.80/3.10/3.15/3.12/3.07/2.93/2.92 (1-10Y)
  - FRA 2.27/2.95/3.23/3.30/3.16/3.41
  - US 0.35/0.74/1.06/1.19/1.30/1.50/1.58; EZ -0.48/-0.28/-0.15/-0.08/-0.03/0.10/0.20
- These are the levels of the day the change column is measured against. That day is 11 Nov, not 10 Nov:
  - The only 2021 holiday case with both sides printed is 01/11. There, LSEG/Refinitiv recorded its own holiday-day PLN IRS/FRA levels, and changes were
    measured against them: the 01/11 changes were non-zero (-2..+3bp IRS, -9..+1bp FRA), and the 02/11 changes equal the differences from the 01/11 levels.
  - EZ and US IRS certainly traded on 11 Nov (EZ open; US swaps quoted on Veterans Day).
- A two-step derivation (11 Nov minus the 11 Nov change) is impossible: no table headed 11.11 exists (no 12 Nov issue).
- The step size is unknown. On 1 Nov the holiday-day moves were -2..+3bp for IRS and -9..+1bp for FRA.
- Cumulative moves 09.11 -> "prior", i.e. 10+11 Nov, are IRS +17/+19/+15/+13/+11/+5/+2 and FRA +9/+21/+23/+20/+20/+22.
  - Bloomberg PL 2Y/5Y rose 10/13bp on 10 Nov.
  - The Bloomberg PL 2Y holiday print added +6bp on 11 Nov; 5Y/10Y were not printed.
- So these values are, at best, "11 Nov LSEG levels ≈ 10 Nov ±(holiday move)". curves.json is left unchanged (R 12 irs/fra null) pending the coordinator's
  decision.
- If the coordinator accepts them anyway, the wording should be: "levels underlying the 15 Nov daily's change column (11 Nov LSEG holiday quote or 10 Nov close;
  not separable)".
