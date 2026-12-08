# Working notes: February 2021 curves, part 2 (R 16-19, 22-26 Feb 2021; C 15-19, 22-25 Feb 2021)
Output: curves.json in this folder, keyed by R (9 R). Same schema as 2026-11/research/curves_pap_2.json (top-level order C, irs, fra, cds5y, pl_bund_10y,
eur_irs, usd_irs, eurpln_close, eurpln_session, irs_src, irs_gap_note, [flags], pap_table, pap_close). **Schema check (schema.log): 0 errors** vs 2026-09 and
2026-11 curves_pap_1/2 (key order of every dict, leaf types, row code order, pap_close.bonds key set). Template paths absent here: the alt edition
`pap_table_1111_edition`, list-valued row stamps, d1.y3. **Builder replay (sim_builder.log): 297 PLN row values = c_close, 0 mismatches**; irs/fra floats, 7Y null,
cds5y/pl_bund_10y int, pap_close floats. build.py asserts 396 checks (build.log). Optional keys used: `flags` (all 9 R: see below), row `note`, `pap_close.note`.

## Downstream notes (build_specs for Feb 2021)
- **Label**: build_specs_nov.py hard-codes "LSEG ... Erste Bank Polska Codziennik". For 2021 write "Refinitiv/Datastream end-of-day interbank bid rates in the
  Santander Bank Polska daily (Codziennik) of DD Mon 2021, archived at erste.pl" (irs_src.publisher says so). Source line in 2021: "Źródło: Refinitiv, Datastream".
- Every R reads its own R-dated daily whose "Rynek stopy procentowej" and FX headers = C. No ERSTE special case, no DERIVED_SPREAD. IRS 7Y null (not published).
- Header format: dd.mm.yyyy in the dailies of 16-19 Feb; m/d/yyyy (e.g. "2/19/2021") from 22 Feb on (dd/mm/yyyy in the 1 Mar control daily). Rebuild from C.
- pap_table = the R edition for every R (all published 07:26-07:40 CET, before 09:00): no after_C rows, no alt key, all rows unstamped. pap_close.bonds keys are the
  2026 tickers kept null (template key set); the 2021 lines are in the note.
- Benchmarks (PAP FX/FI, every piece 15 Feb - 1 Mar): **2Y PS0123, 5Y DS0726, 10Y DS1030**. The Bloomberg PL generics track the same three lines (vs BondSpot fixings:
  2Y +0..+5bp, 5Y 0..+3, 10Y 0..+2). Santander's own bond table labels differ (WS0922 2L, DS0725 5L, DS1030 10L; not used). OK0423 first fixing 22 Feb (0.02).

## Sources / access (fetched 8 Dec 2026)
- Santander dailies: archive https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum (own copy dl/erste_archiwum.html, 5.2 MB, groups 01-2021..12-2021;
  02-2021 has 20 items). Ids (scripts/ids.py -> dl/ids_fetch.tsv): 12-02 162195, 15-02 162198 (chain base), 16-02 162253, 17-02 162256, 18-02 162258, 19-02 162260,
  22-02 162264, 23-02 162271, 24-02 162305, 25-02 162309, 26-02 162311, 01-03 162317 (control). Fetched via the archive href (/regulation_file_server/time<stamp>/download?id=..)
  with a browser UA; PDFs 3 pages, Microsoft Word 2016; page-2 tables read with pdftotext -layout (dl/erste/*.txt). Headers in dl/erste/*.hdr.
- Bid convention: footnote "**Informacje odnoszą się do stawek kupna na rynku międzybankowym na koniec dnia" (bid, interbank, end of day) under the IRS and FRA tables
  in every daily; "Źródło: Refinitiv, Datastream". Same layout as 2026 (PL/US/EZ IRS 1,2,3,4,5,8,10Y; FRA 1x4,3x6,6x9,9x12,3x9,6x12; CDS 5Y USD + 10Y spread to Bund for
  PL, FR, HU, ES, IT, PT, IE, DE).
- URL stamp (CET) / PDF CreationDate (+01'00'): 16-02 **09:14:02 / 09:12:26**; 17-02 **09:01:34** / 08:50:15; 18-02 **09:09:24** / 08:49:20; 19-02 **09:06:01** /
  08:57:19; 22-02 08:45:09 / 08:42:34; 23-02 08:39:47 / 08:37:57; 24-02 08:47:02 / 08:44:19; 25-02 **09:10:56 / 09:08:26**; 26-02 08:47:40 / 08:43:45. Last-Modified =
  URL stamp - 1 h (GMT). Bold = after the 09:00 open of R: flagged, values used (June-September 2026 precedent).
- EUR/PLN and USD/PLN fixing in the FX block = NBP table A of C for every C (030/A 4.4836 on 15 Feb ... 038/A 4.5143 on 25 Feb; dl/nbp).
- PAP/Bloomberg table: https://strefainwestorow.pl/wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw (2021 slug has **no "-tabela" suffix**; the -tabela
  URL 404s). Editions 15 Feb - 5 Mar fetched (dl/si/tab, all 200). Same layout as 2026: Kraj, Obligacje, Rentowność, <edition date yyyy-mm-dd>, 1D, 5D, 1M, 3M, 12M;
  PL, HU (3Y/5Y/10Y), CZ, TR, IE, IT, PT, ES, DE, FR, UK, JP, US; footer "Rentowności dla typowych obligacji, podane za agencją Bloomberg. (PAP Biznes)". No stamp column.
  So no rebuild from other historical series was needed (stooq.com unreachable through the proxy, investing.com 403, marketwatch 401: not used).
- FX/FI pieces ("DZIEŃ NA FX/FI"): two per day (morning ~09:45-10:30, afternoon 15:28-16:38). Slugs from strefainwestorow listing pages (/wiadomosci?page=3355-3370
  fetched here; earlier pages read from the sibling agents' listing downloads in SP/agent_feb_*/dl/list*, read-only) -> dl/si/all_links.txt, dl/si/fx/fx_slugs.txt;
  22 pieces 15 Feb - 1 Mar (dl/si/fx, all 200). Only the quote tables were used. Forsal.pl republishes the same PAP pieces later (19:08 for the 22 Feb piece; not used).
- BondSpot fixing yields from the coordinator's SP/raw/bondspot_YYYYMMDD.json (read only); US Treasury par curve Feb/Mar 2021 in dl/ust (cross-check only).
- strefainwestorow was very slow (many parallel agents; 90 s timeouts, retried).

## A. Santander tables (main values)
- Chain (stale.log): 12/02 -> 15/02 -> ... -> 25/02 -> 26/02 (control 1 Mar): IRS PL/US/EZ, FRA, CDS and spread change columns match day-on-day level differences
  within +-1bp for every transition in this part; no identical blocks, nothing reprinted. (Only 12 -> 15 Feb spread rows PL/HU/IT miss by 2-4bp: base, part 1.)
- PL IRS 1/2/3/4/5/8/10Y by C: 15.02 0.26/0.44/0.61/0.80/0.97/1.33/1.50; 16.02 0.27/0.46/0.65/0.85/1.03/1.41/1.59; 17.02 0.24/0.41/0.58/0.77/0.95/1.32/1.51;
  18.02 0.26/0.43/0.61/0.80/0.98/1.34/1.53; 2/19 0.26/0.43/0.61/0.80/0.99/1.36/1.54; 2/22 0.25/0.41/0.58/0.77/0.95/1.32/1.50; 2/23 0.26/0.42/0.60/0.78/0.96/1.34/1.52;
  2/24 0.25/0.43/0.61/0.80/0.99/1.38/1.56; 2/25 0.26/0.49/0.68/0.91/1.12/1.51/1.70. PL-Bund 10Y spread 173, 173, 170, 170, 166, 166, 167, 172, 181 (= Santander 10L bid
  DS1030 minus Bund; e.g. 15 Feb 1.35 + 0.38).
- **PL CDS 5Y = 50 (change 0) in every daily 28 Jan - 1 Mar** (HU 64 until 17 Feb) while other countries move: likely a non-updated Datastream series. Kept, flagged
  in every R (flags_all).
- The 16 Feb daily's text says 2L IRS +2bp, 5L +3bp while the table change column shows +3/+6: the table levels chain correctly (0.42->0.44, 0.91->0.97); text not used.
- EUR/PLN: every PAP last quote of C lies inside Santander's session min-max (asserted). Largest gap: 24 Feb PAP 15:10 4.5201 vs Santander close 4.5081 (note R 25).

## B. PAP/Bloomberg tables
- As-of model (scripts/xcheck.py, 2026 September model): EU/CEE/TR rows: current = close of A (previous weekday of the edition date) = C; 1D = weekday before A;
  5D = A-7. JP/US rows live (07:26-07:40 CET = 15:26-15:40 JST, 01:26-01:40 New York): 1D = C close (d1), 5D = edition date - 7. Market holidays map to the previous
  session (US 15 Feb Presidents' Day; JP 11 Feb, 23 Feb). Override: **the 23 Feb edition's JP and US rows are as of 22 Feb** (1D/5D cols = those of the 22 Feb edition;
  current = the 22 Feb close, confirmed by the 1 Mar edition 5D col; US = Treasury 22 Feb 0.11/0.61/1.37): live false, c_close = current col (R 23 row notes; JP holiday
  23 Feb on the edition date).
- With these, every PL/HU/CZ/IE/IT/PT/ES/DE/FR/UK c_close is confirmed by the next edition's 1D col and/or a later 5D col (asserted); **0 conflicts outside TR**.
- **TR rows are irregular** (xcheck.log: 10 conflicts, e.g. 26 Feb edition 10Y current 13.02 vs 12.86 carried for 25 Feb by the 1 Mar 1D and 5 Mar 5D cols; 26 Feb
  edition 2Y row = 25 Feb row). Kept as published; flagged R 16, 19, 22, 25, 26 (row notes list the disagreeing cells).
- R 16: US d1 0.11/0.49/1.21 = 12 Feb close carried (Presidents' Day; no Treasury print 15 Feb) - flagged. R 24: JP d1 = 22 Feb close carried (JP holiday) - flagged.
  R 17: JP/US d1 (16 Feb closes) carried by no other edition (the 23 Feb edition is the as-of-22-Feb one): unconfirmed, consistent with Treasury 16 Feb 0.13/0.57/1.30.
- BBG PL close vs PAP last quote vs BondSpot fixing (PS0123/DS0726/DS1030): 15.02 0.13/0.70/1.35 vs 0.112/0.69/1.34 (16:15) vs 0.09/0.69/1.34; 16.02 0.14/0.75/1.38 vs
  0.129/0.74/1.39 (15:47) vs 0.09/0.74/1.37; 17.02 0.11/0.69/1.34 vs 0.112/0.70/1.35 (15:28); 18.02 0.14/0.72/1.36 vs 0.11/0.71/1.36 (15:18); 19.02 0.14/0.72/1.34 vs
  0.12/0.71/1.34 (15:10); 22.02 0.08/0.68/1.31 vs 0.06/0.69/1.33 (15:16); 23.02 0.09/0.72/1.35 vs 0.05/0.69/1.32 (15:10); 24.02 0.10/0.74/1.41 vs 0.08/0.73/1.39 (15:10);
  25.02 0.17/0.85/1.56 vs 0.11/0.81/1.52 (15:10) vs 0.09/0.82/1.54.

## C. PAP Dzień na FX/FI (last piece on C)
In Feb 2021 the afternoon piece is a mid-afternoon snapshot (quotes 15:10-16:15), not an end-of-day close. Each quote set is asserted equal (2Y within rounding, the next
piece prints 2 decimals) to the previous-session column of the next piece. Pieces/quote times: 15.02 16:38/16:15; 16.02 16:12/15:47; 17.02 15:46/15:28; 18.02 15:44/15:18;
19.02 15:38/15:10; 22.02 15:44/15:16; 23.02 15:38/15:10; 24.02 15:28/15:10; 25.02 15:32/15:10. URLs in curves.json. **R 26: the 25 Feb piece (15:10) is 6/4/4bp below the
BBG close (sell-off into the close): flagged (>= 5bp rule).**

## Flags (by R)
All R: Santander PL CDS 50 flat. 16 Feb: late upload 09:14; PAP TR; US Presidents' Day d1. 17 Feb: late upload 09:01. 18 Feb: late upload 09:09. 19 Feb: late upload 09:06;
PAP TR. 22 Feb: PAP TR. 23 Feb: none besides CDS. 24 Feb: JP holiday d1. 25 Feb: late upload 09:10; PAP TR. 26 Feb: PAP TR 10Y; PAP FX/FI early quotes.

## Gaps
IRS 7Y null (not published). Nothing else null, derived or read from a later source; later editions/pieces were read only to date or confirm C closes.

## Files
Scripts (scripts/): ids.py, erste.py, stale.py, erste_part.py, fetch_list.sh, fetch_tab.sh, fetch_fx.sh, paptab.py, xcheck.py, fxparse.py, build.py (+ overrides.json in the
folder), schema_check.py, sim_builder.py. Raw parses: erste_raw_all.json, paptab_raw.json, xcheck_obs.json, fx_raw.json. Logs: erste_parse.log, stale.log, xcheck.log,
build.log, schema.log, sim_builder.log. Run: `python3 -I scripts/build.py $PWD SP/raw` after the parsers.
