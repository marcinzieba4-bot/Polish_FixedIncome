# Working notes: July 2026 curves, part 1 (R 1-3, 6-10, 13-15 Jul; C 30 Jun, 1-3, 6-10, 13, 14 Jul)
Output: curves.json in this folder, keyed by R. It uses the same schema as 2026-06/research/curves_pap_1.json and was checked programmatically
(schema_check.log): scripts/schema_check.py (June curves2 checker, strict key order and leaf types against all 20 June R) reports **0 errors**.
scripts/schema_check_c1.py (June curves1 checker, against June + May curves_pap_1/2) also reports **0 errors**: 124 of 125 template paths present,
and the only absent one is `pap_table.why` (alt-edition key, not needed here). The top-level key order of every R equals the June template's, with
`flags` right after `irs_gap_note` when present. scripts/sim_builder.py replays the PAP part of build_specs_jun.py (edition pick, live rows dropped,
d1 for after_C rows) and asserts that the values reaching the spec equal c_close (sim_builder.log).
Optional keys used: `flags`, row `note`, `pap_close.note`. **No alt edition key**: no R edition has a row stamped after C, and no edition falls between
C and R (no weekend editions).
**Benchmarks: no switch in July up to C = 14 Jul.**
- PAP FX/FI tables: PS0728 / PS0731 / DS0436 in every piece from 29 Jun to 16 Jul. No "*nowy benchmark" marker and no OK0129.
- Bloomberg PL 2Y/5Y/10Y generics: they move in line with PS0728/PS0731/DS0436 and show no jumps. Against the BondSpot fixings in SP/jul/raw they sit
  2Y +3..+8bp, 5Y 0..+6bp and 10Y 0..+5bp. OK0129 sits 5-13bp above PS0728.
- BondSpot fixing list: unchanged from 30 Jun to 24 Jul. No new 2Y/5Y/10Y line appears (PS1026 matures and NZ0936 appears on 27 Jul).
- **Erste bond table relabelled in the table headed 02/07 (R 3 Jul daily):** 2L WS0428 -> PS0728, 10L DS1035 -> DS0436, 5L PS0731 unchanged. The
  dailies of 30 Jun, 1 Jul and 2 Jul (headed 29/06, 30/06, 01/07) still carry WS0428/DS1035. This is a label catch-up: per the June notes the 2L had
  tracked PS0728 since 17.06 and the 10L had tracked DS0436 since May. See A.
- `pap_close.bonds` (OK0128/PS0131/DS1035) is null for every R. The key set is kept.
Content-level novelties:
- US holiday Fri 3 Jul: the Erste US IRS block headed 03.07 is a holiday carry/thin quote. The PAP 6 Jul US d1 is the 2 Jul close, and the 3 Jul
  edition's US row has current = 1D.
- Erste Bund-leg distortions: about 5bp too high on 30/06-01/07 (PL spread about 3bp below the BBG gap) and about 3bp too low on 09.07-14.07 (PL spread
  5-7bp above).
- PAP stamp anomalies: TR 10Y stamped 30.06 in the 2 Jul edition, and CZ 10Y stamped 03.07 in the 7 Jul edition.
- One unstamped PAP edition: 10 Jul, 07:19.
- 9 Jul has only a morning PAP FX/FI piece (09:38 quotes).
- The Erste EUR/PLN close of 10.07 (4.3278) sits 192 pips below the last PAP/ECB levels.
Raw parses: erste_raw_all.json (dailies 30 Jun to 16 Jul), paptab_raw.json (PAP tables 24 Jun to 24 Jul), fx_raw.json (FX/FI pieces 29 Jun to 16 Jul),
xcheck_obs.json. Logs: stale.log, xcheck.log, papcopy.log, spreadcheck.log, build.log, schema_check.log, sim_builder.log.
Downloads (all fetched 7 Dec 2026):
- dl/ids.tsv: ids extracted from SP/dl/erste_archiwum.html, groups 06-2026 and 07-2026, 26 Jun to 31 Jul. It is identical to SP/agent_jun_curves2/dl/ids.tsv.
- dl/erste: PDFs + pdftotext -layout.
- dl/si/tab: tYYYYMMDD = HTTP 200, xYYYYMMDD = 404 page.
- dl/si/fx: pieces + fx_slugs.txt.
- dl/si/list: p246-282 + fetch.log.
- dl/nbp: NBP table A EUR/USD 29 Jun-16 Jul.
- dl/fx_alt/ecb_pln.csv: ECB EUR/PLN reference rates. stooq was blocked by a JS challenge and the connection was reset.
Scripts:
- Copied from SP/agent_jun_curves2/scripts: erste.py, stale.py, paptab.py, xcheck.py, fxparse.py, schema_check.py.
- Copied from SP/agent_jun_curves1/scripts: sim_builder.py, and schema_check.py renamed schema_check_c1.py.
- build.py: rewritten for July. It merges the June curves2 build.py and finalize.py and adds asserts on headers, the footnote, Erste fixing = NBP,
  every c_close vs the consensus, the next-piece quote-time match, the benchmark labels and the numbers quoted in flags.
- New: show.py (Erste dump), tabdump.py, papcopy.py (identical rows/tenors across editions), spreadcheck.py (Erste spreads vs BBG gaps per country),
  fetch_list.sh, fetch_fx.sh.
Run:
- `python3 -I scripts/erste.py dl/erste erste_raw_all.json; python3 -I scripts/stale.py erste_raw_all.json`
- `python3 -I scripts/paptab.py dl/si/tab paptab_raw.json; python3 -I scripts/xcheck.py paptab_raw.json xcheck_obs.json`
- `python3 -I scripts/fxparse.py dl/si/fx fx_raw.json; python3 -I scripts/build.py .`
- then schema_check*.py and sim_builder.py.
Renders: render/p2_20260701-2.png, p2_20260706-2.png, p2_20260713-2.png (page 2). The FX, bond, IRS PL/US/EZ, WIBOR, FRA and CDS/spread tables match the
parse. This includes the 03.07 US block (+1/0/0/+3/0/+3/0) and the 10.07 FX row (close 4.3278).

## Sources / access (all fetched 7 Dec 2026, HTTP 200 unless noted)
- **Erste archive:** SP/dl/erste_archiwum.html. Ids come from data-item-group-id/data-item-id + "Data publikacji". The archive's issue titles were not
  used (they belong to later issues). There is one item per weekday in July (23 items).
  - Ids by publication date: 30-06 169544 (chain base, C 29 Jun), 01-07 169547, 02-07 169549, 03-07 169550, 06-07 169561, 07-07 169564, 08-07 169567,
    09-07 169570, 10-07 169572, 13-07 169574, 14-07 169578, 15-07 169583. 16-07 169589 is audit only.
  - **A daily exists for every R.** Fetched with https://www.erste.pl/regulation_file_server/download?id=<id>&lang=pl_PL (curl -L). irs_src.url carries
    the archive's time<YYYYMMDDhhmmss> form.
  - Every PDF has 4 pages, Erste Bank Polska branding, Producer "Microsoft Word dla Microsoft 365", the bid footnote "Informacje odnoszą się do stawek kupna
    na rynku międzybankowym na koniec dnia" and the source "LSEG, Datastream".
  - The 30 Jun and 1 Jul PDFs are byte-identical to the June curves2 downloads. The 30 Jun daily's parse equals June R 2026-06-30 in curves_pap_2.json
    (irs, fra, cds 50, spread 247, FX).
- **PDF CreationDate (UTC) / URL upload stamp (CEST), all on the morning of R:**
  1 Jul 06:27:19Z / 08:48:03; 2 Jul 06:23:39Z / 08:35:57; 3 Jul 06:33:46Z / 08:40:50; 6 Jul 06:59:46Z / 09:00:30; 7 Jul 06:40:27Z / 08:59:16;
  8 Jul 06:54:44Z / 09:04:38; 9 Jul 06:53:27Z / 09:06:45; 10 Jul 06:51:24Z / 09:01:22; 13 Jul 06:50:55Z / 09:06:58; 14 Jul 06:26:12Z / 08:42:14;
  15 Jul 06:41:10Z / 08:44:41.
  Creation times are all before 07:00Z (09:00 CEST). Upload stamps on 6-10 and 13 Jul are 09:00-09:07 CEST, the same pattern as May/June (8:3x-9:2x).
  None is flagged.
- **Header formats:** dd/mm/yyyy in the dailies headed 29/06, 30/06, 01/07, 02/07 and 07/07; dd.mm.yyyy in the dailies headed 03.07, 06.07 and
  08.07-15.07, recorded as printed. The decimal separator follows the same split (points / commas).
- **NBP API table A** (api.nbp.pl): EUR 124/A 4.2963 (30 Jun), 125/A 4.2976, 126/A 4.2905, 127/A 4.2857 (3 Jul), 128/A 4.2872, 129/A 4.2938,
  130/A 4.3080, 131/A 4.3069, 132/A 4.3465 (10 Jul), 133/A 4.3281, 134/A 4.3407 (14 Jul). **Every Erste "fixing" equals the NBP fixing of C**
  (asserted in build.py).
- **ECB EUR/PLN reference** (data-api.ecb.europa.eu; C-dated values, cross-check only): 30 Jun 4.2955, 1 Jul 4.2958, 2 Jul 4.2900, 3 Jul 4.2848,
  6 Jul 4.2883, 7 Jul 4.2928, 8 Jul 4.3095, 9 Jul 4.3085, 10 Jul 4.3475, 13 Jul 4.3238, 14 Jul 4.3383.
- **strefainwestorow listing** (https://strefainwestorow.pl/wiadomosci?page=N, 7 Dec 2026): probes p270 = 2 Jul and p260 = 9 Jul (the listing has moved
  about 20 pages since 27 Nov). Pages 246-282 were fetched in ascending order, so a listing shift can only duplicate items, never skip them. p276 hit one
  connection reset and was retried to 200 by the script.
  - Dates by page: 29 Jun = p277-279; 30 Jun = 274-277; 1 Jul = 271-274; 2 Jul = 269-271; 3 Jul = 267-269; 6 Jul = 265-267; 7 Jul = 263-265;
    8 Jul = 261-263; 9 Jul = 259-261; 10 Jul = 257-259; 13 Jul = 255-257; 14 Jul = 253-255; 15 Jul = 251-253.
- **PAP table:** URL /wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw-tabela. Editions exist for every weekday from 24 Jun to 24 Jul,
  including 3 Jul (US holiday). 27/28 Jun and 4/5, 11/12, 18/19 Jul return 404 (no weekend editions). The 15 Jul fetch hit one connection reset and
  returned 200 on retry.
- **FX/FI pieces:** two per C, except for two days:
  - **30 Jun:** only the 17:06 afternoon piece is listed (also the case on 27 Nov). It is the last piece of the day, so this is not a problem.
  - **9 Jul:** only the 09:53 morning piece. No afternoon piece is on p259-261. Other 8-9 Jul links checked: the RPP decision, ING, NBP gold and
    RPP calendar items. The 10 Jul 09:35 piece uses "czwartek 09:38" as its previous-session column.
  Slugs are in dl/si/fx/fx_slugs.txt (25 Jun to 20 Jul). The 16 Jul afternoon piece fetch hit one connection reset and returned 200 on retry. Only quote
  tables were read, no commentary.
  - The 15 Jul pieces mark the morning bond quotes "4,10*" with the footnote "* - notowanie z 14.07.", so they are 14 Jul quotes. This is outside the
    set; the 14 Jul 16:47 column matches.
  - The 2 Jul 09:08 piece prints USD/PLN 4.6619 in its "środa 09:30" column, a typo for 3.7770 (1 Jul 09:38 piece). It is not used.
- **BondSpot fixing yields** come from the coordinator's SP/jul/raw/bondspot_YYYYMMDD.json. They are C-dated and were used only to identify the bonds
  behind the generic, table and Erste rows.

## A. Erste tables (main values in curves.json)
- For all 11 R the R-dated daily exists, and both its "Rynek stopy procentowej" header and its FX "Poprzednia sesja" header equal C. All values are
  direct reads; nothing is derived, reconstructed or nulled except IRS 7Y.
- IRS 7Y is not in the table (tenors 1,2,3,4,5,8,10), so it is null and `irs_gap_note` is set for every R.
- **Chain base and change columns** (stale.log). The chain runs 29/06 (30 Jun daily) -> 30/06 -> 01/07 -> 02/07 -> 03.07 -> 06.07 -> 07/07 -> 08.07 ->
  09.07 -> 10.07 -> 13.07 -> 14.07 (-> 15.07 audit).
  - For every transition, all IRS (PL/US/EZ), FRA, WIBOR, bond, PL-spread and CDS change columns match the day-on-day level differences within +-1bp.
    The only miss is FR CDS 14.07 -> 15.07 (+2 vs 0, audit only).
  - No IRS, FRA, FX, WIBOR, bond or spread block is an exact copy of the previous daily's.
  - The CDS block is identical 08.07 -> 09.07 and 13.07 -> 14.07. These are single repeats, normal for CDS (June precedent), and are not flagged.
  - The CDS change column is always 0 (PL 50 -> 51 in the 07/07 table prints 0): unreliable as before. cds5y is 50 for R 1-7 Jul and 51 for R 8-15 Jul.
- **R 2026-07-06 (C 3 Jul, US holiday): US IRS block = holiday carry/thin quotes, flagged.**
  - Change column +1/0/0/+3/0/+3/0. 2Y/3Y/10Y are identical to 02/07 (4.25/4.22/4.33), and 5Y is 4.20 vs 4.21 with change 0.
  - 1Y/4Y/8Y print 4.25/4.23/4.30 (+1/+3/+3).
  - [Post-R: the 06.07 table prints 4Y -6 against -1..-3 for the other tenors, i.e. the 4Y holiday print reverses; UST 6 Jul vs 2 Jul -3/-3/-1.]
  - usd_irs is kept as printed (not used by the builder).
  - PL IRS (-1..+1, a quiet session), FRA, EZ IRS (+1..+3), CDS, the spread (231 vs BBG 228) and FX are fresh. The FX block is the 3 Jul session: open
    4.2848 ~ 02/07 close 4.2850, close 4.2875 vs PAP 16:37 4.2868, fixing = NBP 127/A.
- **Erste bond table (no output field uses it):**
  - Relabelled in the table headed 02/07: 2L WS0428 4.08 -> PS0728 4.01 (-6), 5L PS0731 4.78 -> 4.65 (-13), 10L DS1035 5.29 -> DS0436 5.22 (-7). The
    change column runs from the previous rows' levels.
  - Market moves on 2 Jul: BBG -5/-5/-5; BondSpot PS0728/PS0731/DS0436 -4/-4/-5.
  - In this issue the 5L and 10L print without their usual premium over the BBG generics (5L 4.65 = BBG 5Y, normally +7-10bp; 10L 5.22 = BBG 10Y, normally
    +2-3bp). The 03.07 table restores it (5L 4.73 (+8), 10L 5.25 (+3) vs BBG 0/0): a one-day glitch.
  - From 03.07: 2L = BBG 2Y -2..0bp, 5L +7..+9bp, 10L +2..+3bp (as in June).
  - The coordinator's Erste cross-check (relabel on 3 Jul, PS0731 -13) is confirmed.
- **Erste PL-Bund spread vs BBG PL10Y-DE10Y gap** (spreadcheck.log; Erste/BBG (difference); the Bund leg implied by Erste = 10L minus spread, vs BBG DE 10Y):

  | Table | Erste/BBG (diff) | Note |
  |---|---|---|
  | 29/06 | 247/244 (+3) | |
  | **30/06** | **239/242 (-3)** | leg 2.91 vs 2.86 |
  | **01/07** | **236/239 (-3)** | leg 2.93 vs 2.88 |
  | 02/07 | 232/232 (0) | |
  | 03.07 | 231/228 (+3) | |
  | 06.07 | 233/231 (+2) | |
  | 07/07 | 237/234 (+3) | |
  | 08.07 | 236/233 (+3) | |
  | **09.07** | **230/225 (+5)** | leg 3.06 vs 3.08 |
  | **10.07** | **230/224 (+6)** | leg 3.04 vs 3.07 |
  | **13.07** | **235/229 (+6)** | leg 3.07 vs 3.11 |
  | **14.07** | **239/232 (+7)** | leg 3.07 vs 3.11 |
  | 15.07 | 239/236 (+3) | audit only |

  - Normal basis: Erste 0-3bp above BBG; its 10L runs 0-3bp above the BBG 10Y.
  - Erste's FR/IT/PT/ES/IE spreads show the same offsets: 3-9bp below their BBG equivalents on 30/06-01/07, and 2-5bp above on 09.07-14.07.
  - So the distortion is in Erste's Bund reference: about 5bp too high at quarter-end (as on 24-25 Jun) and about 3bp too low on 9-14 Jul.
  - Flags: R 1 and 2 Jul (level ~3-6bp too low; the -8 printed on 30/06 is mostly the Bund leg); R 3 Jul (back in line, printed -4 vs BBG -7);
    R 10, 13, 14, 15 Jul (5-7bp above the BBG gap).
  - pl_bund_10y is a direct read everywhere.
- **EUR/PLN close, Erste vs the last PAP quote of C:**
  - 30.06 4.2974/4.2956 (16:50); 01.07 4.2889/4.2898 (17:00); 02.07 4.2850/4.2836 (16:44); 03.07 4.2875/4.2868 (16:37); 06.07 4.2900/4.2905 (16:26).
  - 07.07 4.2972/4.2925 (14:42, early; ECB 4.2928); 08.07 4.3124/4.3067 (14:56, early; ECB 4.3095); 09.07 4.3304/4.3053 (09:38 morning quote; ECB 4.3085).
  - **10.07 4.3278/4.3470 (13:50, early; ECB 14:15 4.3475; flagged)**; 13.07 4.3297/4.3270 (14:37, early); 14.07 4.3264/4.3260 (16:47).
  - On the 10.07 table:
    - It prints close 4.3278 at the session low (range 4.3270-4.3502, open 4.3299). Its USD/PLN close equals its open (3.7843), while PAP had 3.8031 at
      13:50.
    - PAP published no quote after 13:50, and no end-of-day source could be fetched (stooq blocked), so the close is unconfirmed. It is kept as printed
      and flagged in R 13 Jul.
    - [Post-R: 13.07 open 4.3327; PAP 13 Jul 10:00 4.3342, consistent with a late reversal.]
  - Every Erste fixing = NBP. On 9 Jul the Erste close (near the session high, 4.3319) is consistent with the 10 Jul 09:30 PAP quote 4.3396; not flagged.
- WIBOR O/N 4.10 (+28) on 09.07 and 4.15 on 10.07, then 3.82 (-33) on 13.07: money-market context only, not a curve issue (the coordinator's note agrees).

## B. PAP/Bloomberg tables
- Columns: current, 1D, 5D, 1M, 3M, 12M (arrays in that order; HU uses 3Y).
- R editions: 1 Jul (06:34), 2 Jul (06:35), 3 Jul (06:41), 6 Jul (06:45), 7 Jul (06:41), 8 Jul (06:34), 9 Jul (06:42), **10 Jul (07:19, unstamped)**,
  13 Jul (06:35), 14 Jul (06:33), 15 Jul (06:34).
- Stamped editions: every EU/CEE/TR row is stamped C except TR 10Y on 2 Jul and CZ 10Y on 7 Jul (below). JP/US carry clock stamps on the morning of R:
  live, d1 used. JP stamps in the 6 Jul edition are mixed (06:23/06:42/06:42) and stored as a list. No row is stamped after C (after_C false everywhere,
  asserted) and none is intraday on C.
- **2 Jul edition: TR 10Y stamped 30.06.2026** (2Y/5Y 01.07). The tenor is identical to the 1 Jul edition's TR 10Y (30.80; 1D 30.80): there was no TR 10Y
  close on 1 Jul. c_close 10Y = 30.80 = the 30 Jun close; the 3 Jul edition 1D and 9 Jul edition 5D give 30.80 for 1 Jul. Flagged (R 2).
- **3 Jul edition (R = US holiday):** the US row is stamped 06:00 and its current = 1D = 4.14/4.23/4.48 in all three tenors (no Treasury trading on the
  holiday morning). It stays live, with d1 = the 2 Jul close (9 Jul edition 5D agrees). Row note only, as for the June Juneteenth edition.
- **6 Jul edition (C = 3 Jul, US holiday):**
  - US is live (06:42) with **d1 = 4.14/4.23/4.48 = the 2 Jul close**. This equals the 3 Jul edition 1D/current and the 9 Jul edition 5D; the 10 Jul
    edition 5D gives the same value for 3 Jul.
  - JP d1 (1.39/1.94/2.79) is identical to the 2 Jul JP close in all three tenors, although JGBs traded on 3 Jul (the 3 Jul edition's 13:35 JST quote was
    1.39/1.92/2.77). Bloomberg's 3 Jul JP value therefore looks carried too.
  - All EU/CEE/TR rows are stamped 03.07. Flagged (R 6).
  - The builder's Treasury curve `max(d <= C)` picks 2 Jul, which matches.
- **7 Jul edition: CZ 10Y stamped 03.07.2026** (2Y/5Y 06.07). The tenor is identical to the 6 Jul edition's CZ 10Y (4.59; 1D 4.58): there was no CZ 10Y
  close on 6 Jul. c_close 10Y = 4.59 = the 3 Jul close; the 8 Jul edition 1D and 14 Jul edition 5D give 4.59 for 6 Jul. Flagged (R 7).
- **10 Jul edition (07:19, unstamped):** it follows the June 19/26 Jun pattern.
  - EU/CEE/TR current = the 9 Jul close (13 Jul edition 1D, 17 Jul edition 5D).
  - JP is live (14:19 JST; current 10Y 2.78 vs 1D 2.88). US is live (current differs from 1D).
  - For both, 1D = the 9 Jul close (16 Jul edition 5D) and 5D = the 3 Jul value (= the 2 Jul close carried).
  - Row notes only.
- **PL row notes:**
  - The Bloomberg PL 2Y generic = PS0728 since 12 Jun (June flag R 2026-06-16). The 2Y 1M col predates the roll up to R 13 Jul (1M = 29 May ... 10 Jun);
    in R 14/15 Jul the 1M col = the 12 Jun close, the first PS0728 print. The 3M/12M cols always predate the roll.
  - No roll of the 2Y/5Y/10Y generics up to C.
- Identical consecutive rows/tenors (papcopy.log, 24 Jun to 24 Jul editions): TR 10Y 1->2 Jul and CZ 10Y 6->7 Jul (above). Outside the set: TR whole row
  15->16 Jul (16 Jul edition stamped 14.07, part 2) and US 10Y 17->20 Jul. No stale edition.
- The 20 Jul edition's US row is stamped 17.07.2026 (a close, not a clock time). As a result **the 13 Jul US close (4.28/4.38/4.62) has a single
  observation** (14 Jul edition d1); row note in R 14. Every other series/C has at least 2 close observations.
- Cross-check (scripts/xcheck.py, editions 24 Jun to 24 Jul): **0 conflicts** across 39 series.
  - As-of model: 1D = the previous weekday of the row date; 5D = row date - 7; unstamped editions are dated EU/CEE/TR = the previous weekday and JP/US = the
    edition date.
  - build.py asserts every row's c_close against this consensus.
- **BBG PL generic vs PAP note (2Y/5Y/10Y):**
  - 30.06 4.08/4.72/5.28 vs 4.05/4.70/5.27; 01.07 4.08/4.70/5.27 vs 4.05/4.68/5.26; 02.07 4.03/4.65/5.22 vs 3.99/4.64/5.22; 03.07 4.03/4.65/5.22 vs
    3.99/4.63/5.21; 06.07 4.06/4.69/5.26 vs 4.02/4.66/5.24.
  - 07.07 4.07/4.75/5.33 vs 4.03/4.71/5.29 (14:42); **08.07 4.13/4.82/5.42 vs 4.08/4.80/5.39 (14:56, flagged)**; **09.07 3.99/4.73/5.33 vs 4.07/4.79/5.39
    (09:38, flagged)**; 10.07 3.99/4.70/5.31 vs 3.96/4.68/5.30 (13:50); **13.07 4.08/4.79/5.40 vs 4.01/4.73/5.35 (14:37, flagged)**; 14.07 4.12/4.83/5.43
    vs 4.10/4.82/5.42.
  - The BBG 2Y runs 2-4bp above PAP PS0728 on full-day pieces (as in June).
- **US C closes (d1/consensus):** 30 Jun 4.17/4.23/4.47; 1 Jul 4.17/4.24/4.48; 2 Jul 4.14/4.23/4.48; [3 Jul = the 2 Jul close carried];
  6 Jul 4.11/4.20/4.47; 7 Jul 4.18/4.29/4.55; 8 Jul 4.22/4.33/4.58; 9 Jul 4.18/4.28/4.55; 10 Jul 4.21/4.30/4.56; 13 Jul 4.28/4.38/4.62 (single obs);
  14 Jul 4.19/4.32/4.59.

## C. PAP Dzień na FX/FI (last piece on C)
Each quote time was checked against the previous-session column of the next FX/FI piece; build.py asserts that the EUR/PLN and PS0728 values are
identical. Benchmarks were asserted as PS0728/PS0731/DS0436. Early pieces are flagged when any of 2Y/5Y/10Y is >= 5bp off the Bloomberg PL C close
(April/May/June rule).

| C | published | quotes | EURPLN | USDPLN | PS0728 | PS0731 | DS0436 | |
|---|---|---|---|---|---|---|---|---|
| 30.06 | 17:06 | 16:50 | 4.2956 | 3.7608 | 4.05 | 4.70 | 5.27 | only piece of the day; 1 Jul 09:38 prev col "wtorek 16:50" |
| 01.07 | 17:34 | 17:00 | 4.2898 | 3.7664 | 4.05 | 4.68 | 5.26 | |
| 02.07 | 16:55 | 16:44 | 4.2836 | 3.7462 | 3.99 | 4.64 | 5.22 | |
| 03.07 | 16:53 | 16:37 | 4.2868 | 3.7455 | 3.99 | 4.63 | 5.21 | US holiday; 6 Jul 09:38 prev col "piątek 16:37" |
| 06.07 | 16:31 | 16:26 | 4.2905 | 3.7583 | 4.02 | 4.66 | 5.24 | |
| 07.07 | 14:54 | 14:42 | 4.2925 | 3.7530 | 4.03 | 4.71 | 5.29 | early; 4/4/4bp below BBG, not flagged |
| 08.07 | 15:05 | 14:56 | 4.3067 | 3.7784 | 4.08 | 4.80 | 5.39 | early (MPC day); 5/2/3bp below BBG, **flagged** |
| 09.07 | 09:53 | 09:38 | 4.3053 | 3.7647 | 4.07 | 4.79 | 5.39 | **morning piece only**; 10 Jul 09:35 prev col "czwartek 09:38"; 8/6/6bp ABOVE BBG, **flagged** |
| 10.07 | 13:55 | 13:50 | 4.3470 | 3.8031 | 3.96 | 4.68 | 5.30 | early; 3/2/1bp below BBG, not flagged (EUR/PLN vs Erste close: see A) |
| 13.07 | 14:44 | 14:37 | 4.3270 | 3.7867 | 4.01 | 4.73 | 5.35 | early; 7/6/5bp below BBG, **flagged** |
| 14.07 | 16:52 | 16:47 | 4.3260 | 3.7789 | 4.10 | 4.82 | 5.42 | 15 Jul 08:51 prev col "wtorek 16:47" |

URLs are in curves.json under pap_close.url.

## Flags (by R)
- 1 Jul: Erste spread ~3-6bp too low (Bund leg +5bp at quarter-end; -8 printed vs BBG -2).
- 2 Jul: Erste spread 3bp below the BBG gap (same distortion); PAP TR 10Y stamped 30.06.
- 3 Jul: Erste spread back in line (printed -4 vs BBG -7); bond table relabelled (WS0428/DS1035 -> PS0728/DS0436) with non-market change column.
- 6 Jul: Erste US IRS holiday carry/thin quotes; PAP US d1 = 2 Jul close (JP d1 also looks carried).
- 7 Jul: PAP CZ 10Y stamped 03.07.
- 8 Jul: none (early PAP piece 4/4/4bp, note only).
- 9 Jul: PAP close early (14:56, 2Y 5bp below).
- 10 Jul: Erste spread 5bp above the BBG gap; PAP close = morning piece only (09:38, 8/6/6bp above).
- 13 Jul: Erste spread +6; Erste EUR/PLN close 4.3278 unconfirmed (PAP/ECB ~4.347).
- 14 Jul: Erste spread +6; PAP close early (14:37, 7/6/5bp below).
- 15 Jul: Erste spread +7.
- Flag strings start with "Erste", "PAP table" or "PAP close note".
- Not flagged (notes only): unstamped 10 Jul edition; 3 Jul edition US current = 1D; CDS block repeats 08.07->09.07 and 13.07->14.07; early pieces within
  4bp; the Erste 09.07 EUR/PLN close vs the PAP morning quote.

## Gaps
- IRS 7Y: null for all R (Erste does not publish it). Nothing else is null. Nothing is derived, reconstructed or filled from memory.
- Not C-dated (labelled and flagged): usd_irs in R 6 Jul (2 Jul levels with holiday noise); US d1 in R 6 Jul (2 Jul close); JP d1 in R 6 Jul (2 Jul value);
  TR 10Y c_close in R 2 Jul (30 Jun close); CZ 10Y c_close in R 7 Jul (3 Jul close).
- PAP close for 9 Jul exists only as the 09:38 morning quote; for 7, 8, 10 and 13 Jul only as early quotes (14:42, 14:56, 13:50, 14:37).
- Erste EUR/PLN close of 10 Jul (R 13 Jul) not independently confirmable (no end-of-day source; stooq blocked).
- US 13 Jul close observed once (14 Jul edition d1); not used by the builder (US from the Treasury curve).

## Note for downstream (build_specs)
- No ERSTE special-case entries are needed: every irs_src is the R-dated daily with tables headed C. DERIVED_SPREAD stays empty.
- No alt pap_table edition and no after_C rows. Live rows (JP/US in every R) are dropped by the builder; US comes from the Treasury curve. For C = 3 Jul
  (US holiday) `max(d <= C)` picks 2 Jul, which matches the PAP d1.
- row_stamps uses stamp[0] for list stamps, so TR 10Y in R 2 Jul is labelled "01.07" and CZ 10Y in R 7 Jul "06.07" (same limitation as in June).
- If the report quotes the Erste PL-Bund spread (write_facts uses cds5y/pl_bund_10y directly):
  - R 1 and 2 Jul levels (239/236) are ~3-6bp too low vs the BBG gap (242/239).
  - The R 1 Jul -8 and the R 2 -> R 3 Jul move are distorted.
  - R 10, 13, 14, 15 Jul levels (230/230/235/239) are ~3-4bp too wide (BBG gap 225/224/229/232).
- The Erste EUR/PLN close of R 13 Jul (4.3278) may be off by up to ~190 pips (PAP 13:50 and ECB 14:15 at ~4.347). The builder takes FX from the NBP
  fixings, so it is not affected.
- pap_close.y2 is PS0728 for every R; 5Y PS0731, 10Y DS0436. For R 10 Jul, pap_close is a morning quote that predates the 9 Jul fall in yields: do not
  describe it as the close.

## Coordinator mid-run note (checked)
- "Erste issues of 30 Jun - 2 Jul carry WS0428/DS1035": confirmed (dailies headed 29/06, 30/06, 01/07).
- "Issue of 3 Jul switches to PS0728/DS0436, change column from the old levels (PS0731 -13 while yields fell 4-5bp)": confirmed from the tables.
  - The 02/07 change column equals the level differences from the previous rows (2L -6/-7, 5L -13, 10L -7).
  - Market moves: BBG -5/-5/-5; BondSpot PS0728/PS0731/DS0436 -4/-4/-5.
  - The 5L -13 is a one-day print without its usual premium, restored on 03.07 (+8). The commentary text was not used.
  - Flagged in R 3 Jul. No output field uses the bond table.
- "Issue of 6 Jul: US swap rows a holiday quote, mostly unchanged": confirmed (4 of 7 tenors change 0; 1Y/4Y/8Y +1/+3/+3). Flagged in R 6 Jul.
- "WIBOR O/N spike 9-10 Jul": seen in Erste (4.10/4.15), context only. "GPWB communiques of 6 Jul": not a curves item.
