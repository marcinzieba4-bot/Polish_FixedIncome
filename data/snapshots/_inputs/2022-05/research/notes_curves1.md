# Working notes: May 2022 curves, part 1 (R 29 Apr seed, 2, 4-6, 9-13, 16 May; C 28-29 Apr, 2, 4-6, 9-13 May)
Output: curves.json in this folder, keyed by R (11 R). Same schema as 2021-12/research/curves_pap_1.json. Top-level key order: C, irs, fra, cds5y,
pl_bund_10y, eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src, irs_gap_note, [flags], pap_table, pap_close. No alt-edition key.
All sources fetched 10 Dec 2026 (HTTP 200 unless noted). Times are Warsaw CEST (UTC+2).

**Schema check (schema_check.log): 0 errors vs Dec 2021 curves_pap_1+2 plus the 2026-06/2026-11 precedents.** scripts/schema_check.py checks key
order of every dict path (rows generalized, flags position), leaf types per path. Against Dec 2021 alone: 2 "errors", both the HU `d1` keys
`y3/y5/y10` (no HU d1 in Dec 2021; 2026-06/09/11 use exactly y3/y5/y10 and build_specs reads `'y' + ten[:-1]` = y3). Expected notice:
`pap_close.bonds` keys are the 2022 PAP FX/FI benchmarks **PS0424 / PS0527 / DS0432** (values = y2/y5/y10). Nulls (allowed by Dec precedent R 27 Dec):
R 2 May all Santander fields; R 9 and 16 May pl_bund_10y; R 13 May eurpln_close + eurpln_session min/max/open/close. irs '7' null everywhere.
build.py runs 228 asserts (build.log).

## Sources / access
**Santander Bank Polska daily (Codziennik), archived at erste.pl.** dl/erste_archiwum.html (https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum, 5.2 MB);
erste_items.txt lists groups 03-06/2022. Group 04-2022: 21 items (22 Apr has two); 05-2022: 20 items. Ids used: 28 Apr 164192 (chain base), 29 Apr 164198,
4 May 164204, 5 May 164206, 6 May 164208, 9 May 164213, 10 May 164218, 11 May 164221, 12 May 164223, 13 May 164230, 16 May 164233; 17 May 164240 (audit only).
- **No daily dated 2 May 2022** (Monday between the 1 May Sunday and the 3 May holiday). Ids 164199-164203 probed: 164199 = Santander "Tygodnik ekonomiczny"
  of 29 Apr (CreationDate 15:11 CEST, no closing-rate tables; says "Londyn ma wolne 2 maja, my 3 maja"), 164200-164203 brokerage PDFs (one Last-Modified 2023).
  R 2 May: every Santander field null, fixing = NBP 083/A of 29 Apr (Dec 2021 R 27-30 Dec "no daily" precedent; builder carries the 28.04 tables).
- Download https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (scripts/get.sh, curl -L, browser UA, retries). irs_src.url carries the
  archive's time<YYYYMMDDhhmmss> form; that stamp = HTTP Last-Modified + 2 h (CEST), asserted for all 10 dailies.
- 2022 layout = 2021 layout (3 pages): page-2 "Poprzednia sesja na rynku FX <hdr>" (min/max/otwarcie/zamkn./fixing EURPLN, USDPLN, EURUSD), "Rynek stopy
  procentowej <hdr>" with bonds **DS1023 (2L) / DS0726 (5L) / DS0432 (10L)** (not rolled vs 2021), IRS PL/US/EZ 1,2,3,4,5,8,10L, WIBOR O/N,T/N,SW,2W,1M,3M,6M,1Y
  (no 9M), FRA 1x4..6x12, CDS 5Y USD + 10L spread to Bund. Bid footnote and "Refinitiv, Datastream" asserted every R. pdftotext -layout; parser scripts/erste.py.
- Every Erste EUR and USD fixing equals the NBP table A fixing of C (dl/nbp, 082/A..092/A), asserted; for R 4 May the fixing is NBP 084/A of 2 May although the
  table is headed 03/05.
- Chain (scripts/chain.py, erste_raw.json): 27/04 -> 28/04 -> 03/05 -> 04/05 -> 05/05 -> 06/05 -> 09/05 -> 10/05 -> 11/05 -> "11/05" (=12.05) -> 13.05 -> 16.05:
  every IRS/FRA/WIBOR/bond/CDS change column matches the level difference within 1bp except (a) 28/04 -> 03/05 (39 cells: the change cols refer to an unseen
  02.05 record) and (b) the 10L spread in the 06/05 and 13.05 tables (stale copies, below) and their successors.
- Header anomalies: **R 4 May table headed 03/05/2022** (Polish holiday; bonds change 0; values used as published, C-dated levels implied by level - change
  given in the flag). **R 13 May table headed 11/05/2022** (misprint: rate tables are the 12 May record, but the three FX min/max/open/close rows are an exact
  copy of the 11/05 block -> eurpln_close/session nulled, fixing kept).
- Stale 10Y spread cell: R 9 May (554, -9 = copy of the 05/05 cell; the 10 May daily implies 570) and R 16 May (585, -10 = copy; the 17 May daily implies 589)
  -> pl_bund_10y null; Bloomberg PL10Y-DE10Y alternative in the flag (569 / 589bp). CDS 5Y Poland prints 95 (change 0) in the 06/05..11/05 tables, then 108 (+13):
  possibly not refreshed, kept (cannot be shown stale: a 0 change is consistent).
- publisher label: "Santander Bank Polska daily (Codziennik) of D Mon 2022, archived at erste.pl".

**PDF CreationDate / upload stamp (CEST):** late uploads > 24 min after 09:00 flagged (Dec 2021 rule; values used): 10 May (26), 11 May (42), 13 May (30),
16 May (56). 1-24 min recorded in irs_src.upload only: 4 May (3), 5 May (13), 6 May (5), 9 May (21), 12 May (24). Caveat: the erste.pl stamp is the archive upload
time; the original 2022 distribution time by Santander is unknown.

**PAP/Bloomberg cross-country table.** 2022 slug = 2021 slug (no "-tabela", which 404s): https://strefainwestorow.pl/wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw.
Editions 26 Apr - 23 May fetched (dl/si/tab, 20 files), published 06:33-07:12 CEST except 9 May 08:46 and **3 May 09:58** (Polish holiday edition). Cols current/1D/5D/
1M/3M/12M, rows PL, HU(3Y), CZ, TR, IE, IT, PT, ES, DE, FR, UK, JP, US; footnote Bloomberg; no stamp column (all rows unstamped).
- Mapping check (scripts/xcheck2.py; per-row confirmations are written into each row note): EU/CEE rows current = C close, confirmed by the next edition's 1D col
  and the 5D col 5 weekdays later (3 May counts as a weekday) in every R except: **R 4 May** edition current = 3 May prints -> after_C, d1 = 1D = 2 May close;
  **PL 1D 5Y/10Y in that edition not refreshed** (= 29 Apr) -> PL d1 corrected to 6.67/6.93/6.43 (2Y from 1D, 5Y/10Y from current col; confirmed by the 10.05 5D col
  and PAP's 2 May quotes). UK: bank holiday 2 May (C value = 29 Apr close). The 3 May edition's current col is a live 3 May print for most rows (HU: 2 May close);
  not used except as audit.
- TR: arrays frozen (papcopy.log): 10Y identical 26 Apr - 11 May editions, 2Y 29 Apr - 6 May, 5Y 2-5 May (Turkish holiday 2-4 May explains part); flagged per R.
- US: not uniformly live in 2022. live (current = R morning, 1D = C close vs US Treasury par within 0-4bp): R 2, 9-16 May. Not live (current = C close, 1D = C-1):
  R 29 Apr (1D identical to the 28.04 edition's) and R 5 May. R 4 May: current = 3 May close (after C), d1 = 2 May close. R 6 May: live, 1D not refreshed (= 4 May
  close) -> flag, c_close from the 12.05 edition 5D col (audit). The builder uses the US Treasury curve (dl/ust/ust2022.csv) anyway.
- JP: live; Golden Week 29 Apr, 3-5 May (JGB rows flat, 0-2bp); identical JP arrays noted only.
- PL generics vs PAP FX/FI quotes (BBG C close minus last PAP quote, 2Y vs PS0424, 5Y vs PS0527, 10Y vs DS0432, bp): 28.04 +15/+17/+16 (early 15:50; late sell-off,
  29 Apr 9.30 quotes 6.64/6.81/6.33); 29.04 +3/+1/0; 02.05 0/+1/+3; 04.05 +5/+2/+2; 05.05 +4/+4/+3; 06.05 +4/+4/+3; 09.05 +2/+2/+1; 10.05 +1/0/-1; 11.05 +5/+5/+6;
  12.05 -7/-4/-3 (early 15:22); 13.05 +9/+9/+6 (early 15:45). No generic roll visible. No BondSpot fixing check (2022 master not in checkout).

**PAP "DZIEŃ NA FX/FI" (pap_close).** 2 pieces per day on strefainwestorow.pl (dl/si/fx, 38 files 26 Apr - 23 May); 29 Apr has a third (10:27, no table);
5 May has 18:17 + re-titled re-posts 18:29 and 19:22 (same 17.55 table; time/url = the 18:17 piece). The last piece of each C has a quote table; its quote time
is confirmed by the next morning piece's previous-session column (2nd col, "<weekday> HH.MM") with identical FX/yields (asserted; PS0424 within 0.005).
- **2022 benchmarks (every piece 26 Apr - 23 May): 2Y PS0424 (3 decimals), 5Y PS0527, 10Y DS0432**; no "zmiana benchmarku". The brief's OK0424/PS0527/DS1032
  guess is wrong for 2Y/10Y. Quote table also has CHF/PLN (in pap_close.note; schema has no CHF key) and EUR/USD.
- Early pieces (quotes before 16:00): 28 Apr 15:50, 9 May 15:36, 12 May 15:22, 13 May 15:45; Dec rule (early AND >= 5bp vs Bloomberg) flags R 29 Apr, 13 May, 16 May.

| R | C | Erste id | header | created (UTC) | upload CEST | PAP table | FX/FI pub / quotes | PS0424/PS0527/DS0432 | PAP EUR/PLN | Erste close | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2022-04-29 | 2022-04-28 | 164198 | 28/04/2022 | 05:34Z | 08:40:38 | 06:43 | 16:04 / 15:50 | 6.51/6.66/6.18 | 4.6893 | 4.6894 | 2 |
| 2022-05-02 | 2022-04-29 | - | - (no daily) | n/a | none | 06:47 | 16:17 / 16:02 | 6.582/6.86/6.37 | 4.6768 | null | 2 |
| 2022-05-04 | 2022-05-02 | 164204 | 03/05/2022 | 06:13Z | 09:03:54 | 06:34 | 16:32 / 16:19 | 6.665/6.92/6.40 | 4.6967 | 4.6883 (3 May) | 3 |
| 2022-05-05 | 2022-05-04 | 164206 | 04/05/2022 | 06:48Z | 09:13:44 | 07:12 | 16:24 / 16:04 | 6.704/7.05/6.56 | 4.6863 | 4.6746 | 2 |
| 2022-05-06 | 2022-05-05 | 164208 | 05/05/2022 | 06:08Z | 09:05:35 | 06:48 | 18:17 / 17:55 | 6.597/7.03/6.55 | 4.6925 | 4.6885 | 2 |
| 2022-05-09 | 2022-05-06 | 164213 | 06/05/2022 | 06:33Z | 09:21:27 | 08:46 | 17:50 / 17:30 | 6.65/7.24/6.79 | 4.7033 | 4.7000 | 2 |
| 2022-05-10 | 2022-05-09 | 164218 | 09/05/2022 | 06:30Z | 09:26:00 | 06:38 | 15:47 / 15:36 | 6.723/7.38/6.98 | 4.6812 | 4.6931 | 3 |
| 2022-05-11 | 2022-05-10 | 164221 | 10/05/2022 | 06:45Z | 09:42:01 | 06:38 | 16:32 / 16:11 | 6.694/7.33/6.95 | 4.6739 | 4.6784 | 2 |
| 2022-05-12 | 2022-05-11 | 164223 | 11/05/2022 | 06:32Z | 09:24:10 | 06:33 | 16:55 / 16:20 | 6.67/7.30/6.90 | 4.6640 | 4.6658 | 0 |
| 2022-05-13 | 2022-05-12 | 164230 | "11/05/2022" | 06:27Z | 09:30:11 | 06:42 | 15:33 / 15:22 | 6.52/7.11/6.74 | 4.6674 | null (stale) | 3 |
| 2022-05-16 | 2022-05-13 | 164233 | 13.05.2022 | 07:21Z | 09:56:51 | 06:35 | 16:07 / 15:45 | 6.399/7.07/6.78 | 4.6854 | 4.6931 | 4 |

## Cross-checks (notes)
- **Erste EUR/PLN close minus last PAP quote** (pips): 28.04 +1; 04.05 -117; 05.05 -40; 06.05 -33; 09.05 +119; 10.05 +45; 11.05 +18; 13.05 +77 (flagged >= 60:
  R 5, 10, 16 May). 02.05: n/a (R 4 May table is 3 May: 4.6883 vs PAP 2 May 4.6967); 12.05: stale block.
- **Erste PL-Bund spread vs BBG PL10Y-DE10Y** (Erste/BBG bp): 542/544, (3 May) 548/546, 563/561, 554/554, null/569, 591/589, 596/594, 594/597, 585/587, null/589.

## Flags (by R) - strings start with "Erste", "Santander", "PAP table" or "PAP close note"
- 29 Apr: PAP TR 10Y frozen; PAP close note (early 15:50, BBG +15/+17/+16bp).
- 2 May: Santander NO DAILY (all null); PAP TR 2Y/10Y frozen.
- 4 May: Erste header NOT C (03/05 table; implied 02.05 levels in flag); PAP table after_C (+ PL 1D fix); TR frozen.
- 5 May: Erste EUR/PLN -117 pips; TR frozen.
- 6 May: PAP US 1D not refreshed; TR frozen.
- 9 May: Erste 10Y spread stale (null); TR 10Y frozen.
- 10 May: Erste late upload 09:26; Erste EUR/PLN +119 pips; TR 10Y frozen.
- 11 May: Erste late upload 09:42; TR 10Y frozen.
- 12 May: none.
- 13 May: Erste late upload 09:30; Erste header misprint + stale FX block (nulls); PAP close note (early 15:22, BBG -7/-4/-3).
- 16 May: Erste late upload 09:56; Erste 10Y spread stale (null); Erste EUR/PLN +77 pips; PAP close note (early 15:45, BBG +9/+9/+6).

## Gaps
- IRS 7Y null for all R (not published). R 2 May: no Santander daily (no substitute bank daily searched beyond the erste.pl archive).
- R 4 May Santander levels are 3 May (holiday) values; C-dated levels only implied (flag). R 13 May Santander FX min/max/open/close unusable.
- No BondSpot fixing cross-check of the PL generics (2022 master not available).
- Original 2022 distribution times of the Santander daily unknown (archive upload stamps used).
- Nothing filled from memory. Later editions/pieces/dailies (to 23 May) were read only to confirm C-dated values (1D/5D cols, previous-session columns, change
  columns); no later commentary used. Turkish (2-4 May) and Japanese (Golden Week) holiday dates are from general calendar knowledge, used only in notes.

## Files
- Raw parses: erste_raw.json, paptab_raw.json, fx_raw.json, xcheck_obs.json, erste_items.txt; logs build.log, papcopy.log, schema_check.log.
- Downloads: dl/erste_archiwum.html, dl/erste (PDF, .hdr, .txt), dl/probe (164199-164203), dl/si/list (p2570-2625 + all_links.txt), dl/si/tab, dl/si/fx, dl/nbp, dl/ust.
- Scripts: get.sh, erste.py, chain.py, listdates.py, totext.py, paptab.py, xcheck.py, xcheck2.py, papcopy.py, fxparse.py, build.py, schema_check.py.
  Run: python3 -I scripts/erste.py dl/erste erste_raw.json; python3 -I scripts/paptab.py dl/si/tab paptab_raw.json; python3 -I scripts/fxparse.py dl/si/fx fx_raw.json;
  python3 -I scripts/build.py; python3 -I scripts/schema_check.py curves.json <template files>.

## Note for downstream (build_specs)
- src_label: "Refinitiv/Datastream end-of-day interbank bid rates in the Santander Bank Polska daily (Codziennik) of <R>, archived at erste.pl".
- R 2 May: all-null irs -> carry branch (CARRY_FROM = '2022-04-29', tables headed 28.04.2022). R 4 May: header is 03.05.2022, not C - do not label it C.
- pap_close y2/y5/y10 = PS0424/PS0527/DS0432. PAP table URL has no "-tabela". For R 4 May use d1 (after_C rows); PL d1 is corrected.
