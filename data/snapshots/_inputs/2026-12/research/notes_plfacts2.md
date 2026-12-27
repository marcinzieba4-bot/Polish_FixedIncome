# PIT facts 11-22 Dec 2026 (report dates 14-23 Dec) - working notes
Output: facts.json (keys mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta). Schema of the November facts_poland_2.json with month-relative keys renamed nov->dec: changes_vs_nov, nov_official_stats, nov_reference, 'outstanding_before_mn (December plan)'. unit_changes {nov, dec, diff} would apply, but it is empty because there is no new GPWB communique. The switch entry has the shape of the November part-1 switch (facts_poland_1.json, 12 Nov), because the November part-2 template has no switch. The 'sale_or_tbill' n/a entry also has the November part-1 shape.
No index_portfolios_2026-12-30.json: the GPWB communique for the 30 Dec periodic change was not published by 22 Dec 23:59 (see GPWB below).
wz_coupons: one n/a entry in the full November key set (null rate/interest). No WZ/NZ/IZ/PP coupon was set in the windows.
new_series: only the 'NOT NEW (checked)' entry (precedents: 2026-02 and 2021-12 part 2).
bgk: two 'other' entries: no tender in the windows, and in-window BGK news.
Builder: scripts/build.py, plus facts_data.py (the 114 facts) and common.py (windows, URL/time helpers). Run with python3 -I. build.py asserts that the switch totals equal the MoF PDF totals and that the plan outstanding minus the buyback equals the PDF's outstanding-after column (within the plan's rounding).
validate.py (vs November part 2; November part 1 for the switch and sale_or_tbill shapes): 0 errors, 6 warnings, 18 allowed nulls.
- The 6 warnings are facts that mention post-window dates. Each was checked: all are schedules or expectations stated in the window (Catalyst tranches introduced 23/30 Dec, POLCBF change after 30 Dec, the PAP weekly's 30 Dec supply slot and 31 Dec CPI flash, the KPO payment due 23 Dec, and the CPN decision at the 29 Dec cabinet).
- The 18 allowed nulls: avg_yield null for the NZ floaters; consensus strings where the November template's first data row had null; wz_coupons rate and interest null.
- Negative test (dropped key, shifted window, wrong type, missing changes_vs_nov, post-window data row): 7 errors detected.
- Checks: top-level order; per-entry key sets, order and types, with mof_ops and bgk matched by type and new_series by shape; switch lines, lines_bought_back and additional_sale; gpwb including all 8 indices and pdf_metadata; meta; digest keys = R list and lengths 452-477 chars; every fact's window_report_date recomputed from published; facts sorted; mpc and data placement; switch offer and result windows.
Helpers: listparse.py, fetch_list.sh, fetch_art.sh, art2txt.py, rd.sh/rdx.sh (print items), skfocus.py and sksec.py (Skrot sections), fxshow.py (PAP FX/FI quote tables).
Raw downloads:
- dl/list (strefainwestorow listing pages 0-70, fetched 27 Dec). dl/art + dl/txt hold the 1,015 PAP items dated 10-22 Dec. work/art_index.json has file, date, time, title, attachments and url. dl/artpre + dl/txtpre hold 16 pre-window context items (30 Nov-10 Dec).
- dl/att: PAP attachments:
  - MoF: December plan PDF (30 Nov), 16 Dec switch offer (CreationDate 14 Dec 12:31:27 CET) and results (16 Dec 11:34:38 CET), budget estimate after November (14 Dec 15:21:22 CET; published 15 Dec), 2027 auction calendar (15 Dec 12:31:36 CET; published 16 Dec).
  - BGK: 10 Dec results and additional-sale PDFs (part-1 context).
  - pdftotext copies are in work/.
- dl/res/pko: listing pages and item pages, plus PDFs for 11, 14, 15, 16, 17, 18, 21 and 22 Dec. CreationDates: 07:35, 07:46, 08:15, 08:03, 08:13, 08:02, 08:05, 07:55.
- dl/res/erste: Codziennik ids 169962/169976/169979/169981/169983/169985/169990 = 14/15/16/17/18/21/22 Dec. CreationDates: 08:50, 08:25, 09:09, 08:41, 09:18, 08:32, 08:37. The archive list is in work/erste_list.json.
- dl/res/mil: weekly261214 (CreationDate 13:03) and weekly261221 (13:18).
- dl/gpwb: list0.html (communique listing, fetched 27 Dec 14:31 UTC) and the cookie jar.
- Text copies of the bank PDFs are in work/res.
Windows: R14 = 11-13 Dec, R15 = 14 Dec, R16 = 15 Dec, R17 = 16 Dec, R18 = 17 Dec, R21 = 18-20 Dec, R22 = 21 Dec, R23 = 22 Dec. Facts per window: 11 / 13 / 15 / 13 / 14 / 15 / 16 / 17 (total 114).
Timestamps (Warsaw time, CET throughout):
- PAP article times are exact. PAP Skrot 17:0x/21:xx and weekend digests are upper bounds; three facts rest on a Skrot only: capital spending 14 Dec, the 2027 budget-related law signed 16 Dec, and the Senate budget amendments 17 Dec.
- PKO, Erste and Millennium times are the PDF CreationDate (pdfinfo -isodates, +01 = local), an upper bound.
- MoF and BGK documents are timed by the PAP article that attached them; their CreationDate is recorded as a lower bound. For example, the budget PDF was created 14 Dec but first published 15 Dec at 16:11.

## Access tips (27 Dec 2026)
- strefainwestorow listing `https://strefainwestorow.pl/wiadomosci?page=N` (~30 items per page):
  - 11 Dec = p30-33, 14 Dec = p26-30, 15 Dec = p22-26, 16 Dec = p19-22, 17 Dec = p14-19, 18 Dec = p10-14, 21 Dec = p7-10, 22 Dec = p3-7, 23 Dec = p0-3 (not used). Weekend Skrot digests: 13 Dec 20:15 and 20 Dec 20:22.
  - Listing pages failed intermittently: re-run the loop until all 71 pages are present.
  - Article pages: use 4 parallel fetches at most (at 16 the proxy dropped tunnels with ws_closed_mid_exchange).
  - art2txt body end markers: 'block-field-blocknodenewsfield-news-attachments' / 'block-read-more-block' / 'block-addtoany'.
- PAP has the MoF headline articles with the PDFs attached:
  - switch offer 14 Dec 15:03, switch results 16 Dec 12:03, budget 15 Dec 16:11, 2027 calendar 16 Dec 15:05/15:09.
  - No PAP item carries the switching prices (due 15 Dec by 15:00) or a cash-purchase result.
- gov.pl: komunikaty-dlug and the bond DB attachment d12c559c were tried once with backoff on 27 Dec. Both reset the connection during the TLS handshake (HTTP 000), so they were not used.
- PKO: slugs are `dziennik-ekonomiczny-<title>`; the 15 Dec slug is 'zaskoczenie-w-danych-o-handlu-zagranicznym'; PDFs come from cdn-netpr. The market table on page 1 gives PL2Y/5Y/10Y closes; Poland bullets start with '• POL:'.
- Erste: `regulation_file_server/time<stamp>/download?id=<id>`. The stamp does not matter, the id selects the file. There is no Codziennik for 11 Dec.
- Millennium: dailies `daily2612DD` return 404 from 7 Dec onward (variants tried); the weeklies `weekly2612DD` work.
- GPWB: the listing needs a browser UA plus cookies. On 27 Dec the PDF path `Portfele_obligacji_2026_11_26.pdf` returned an empty reply to 3 tries, while the listing page worked earlier the same day.

## Key findings
- MoF supply in the windows: one switch (16 Dec, the only one in December); no sale, buyback or T-bill. The 9 Dec sale was in part 1.
  - Offer: first dated PAP 14 Dec 15:03 -> R15. Sells NZ0928, OK0129, PS1031, NZ0332, DS1033 and DS0436 (NZ0928 and DS1033 were added to the plan list). Buys back OK0127, PS0527, DS0727 and WZ1127.
  - Result: first dated PAP 16 Dec 12:03 -> R17. Sold 26,696.004m against 33,484.363m demand (cover 1.25). Bought back 25,413.840m of 31,948.905m tendered. Net +1,282.164m.
  - Sold lines (stop prices per 100):
    - OK0129: 8,161.887m @91.15 (4.496%).
    - NZ0332: 5,526.603m @92.64.
    - PS1031: 4,283.915m @97.65 (5.305%).
    - NZ0928: 3,737.031m @98.92.
    - DS0436: 2,719.502m @94.956 (5.959%).
    - DS1033: 2,267.066m @102.30 (5.579%). DS1033's coupon of 6.00% is implied by its accrued interest.
    - NC reduction 0% on every line.
  - Bought back:
    - WZ1127: 19,342.355m @100.216 (25,240.355m tendered).
    - PS0527: 2,372.350m @100.118.
    - DS0727: 1,873.035m @99.412.
    - OK0127: 1,826.100m @99.649.
  - Outstanding after settlement matches the December plan's outstanding minus the buyback in all four buyback lines (asserted).
- MoF statements and plan:
  - Czarnecki (16 Dec 09:49, R17): ~20% of 2027 needs prefinanced at year-end; gross needs ~565bn; new 5Y and 10Y benchmarks; foreign issue in Q1 2027, with EUR the priority; FX share ~20% (up to 25%); foreign issuance EUR 10-13bn a year; POLSTR issues continue.
  - 2027 calendar (16 Dec, R17): three bond auctions a month (two in December); the first is on 7 Jan.
  - Q1 2027 plan and January supply: NOT published by 22 Dec. The PAP weekly of 21 Dec slots 'MF i BGK - podaz dlugu na I kw. i na styczen' for 30 Dec 15:00.
  - January retail offer: dated 23 Dec (post-window, not used).
- Budget after November (15 Dec 16:11, R16): deficit 208,701.8m (76.8% of 271.74bn); revenue +7.0% y/y; CIT +30.4%; debt service 82.3bn.
- FX accounts end-November: EUR 8,113.9m (R16).
- State Treasury debt end-November: 2,351.4bn, +1.5% m/m, foreign 20.2% (21 Dec 15:08, R22).
- Banks' SPW holdings +135.7bn YTD; EU-loan debt EUR 33.386bn (22 Dec, R23).
- Retail sales in November: 6,970.1m (11 Dec, R14).
- New series: none. The OM/ON/OR (introduced 23 Dec) and OP/OJ (introduced 30 Dec) Catalyst tranches are fungible non-auction issues under the ISINs of OK0129, PS1031, NZ0332 and DS0436 (GPW resolutions of 17 and 21 Dec). The BondSpot fixing list is unchanged 9-22 Dec (32 lines).
- BGK: no FPC/KFD tender in the windows (the 10 Dec FPC tender was part 1). In-window: the first FBiO KPO loans (2.78bn), de minimis guarantees of 297.98bn, and a 2027 forecast of GDP 3.0% with rates flat.
- MPC:
  - Duda (15 Dec): a hike is a main scenario.
  - Senate hearing (15 Dec): Leszczyna - tighten early, wait-and-see now, the zloty should rebuild; Piatkowski - price stability.
  - Tyrowicz (16 Dec): hike overdue.
  - November voting record (17 Dec 14:16, R18): a 25bp hike was rejected 6-4 (Duda, Kotecki, Tyrowicz and Wnorowski for); a 150bp hike had Tyrowicz alone. SPW yields rose on the news.
  - Senate appointed Leszczyna and Piatkowski (17 Dec 16:01).
  - IMF (18 Dec, R21): small precautionary tightening, at most a one-off hike, a 2.5% point target; deficit cut of ~1% of GDP a year; GG debt 67% of GDP in 2026; limit banks' SPW exposure.
  - Tyrowicz (21 Dec): NBP profit unlikely.
- Data (consensus mainly from the PAP weekly of 21 Dec):
  - Final CPI 3.1% (R16).
  - Core 3.2% vs ~3.0% expected (R17).
  - October C/A -1,585m vs -955m (R15). Imports conflict: PAP +11.9%, PKO and Erste +17.1% - flagged.
  - 21 Dec (R22): industry +9.0% (7.5%), construction -2.7% (-5.0%), PPI 7.8% (8.1%), wages 5.7% (5.9%), employment -0.7%.
  - 22 Dec (R23): retail sales +5.4% (4.2%), M3 +12.1%.
- Ratings: no action. S&P (7 May/5 Nov) and Fitch (12 Feb/6 Aug) published their 2027 review dates. Fitch's Krzywicka comments are known only via Erste 17 Dec.
- Fiscal and CPN:
  - CPN: Motyka recommends an extension (part 1, repeated in-window). Maslowski (22 Dec 07:56): to January/February. Szlapka (22 Dec 13:52): decision at the 29 Dec cabinet.
  - URE 2027 power tariff unchanged (18 Dec); gas freeze law signed (22 Dec).
  - EC approved the last KPO payment (14 Dec); Bartol said the EUR 12.7bn payment is due 23 Dec (22 Dec).
  - Senate amended the 2027 budget (17 Dec); the Sejm accepted 15 of 19 amendments (18 Dec 17:27).
- Market path (PAP closes, EUR/PLN / OK0129 / PS1031 / DS0436):
  - 11 Dec: 4.4652 / 4.48 / 5.37 / 5.99
  - 14 Dec: 4.4657 / 4.45 / 5.32 / 5.94
  - 15 Dec: 4.4571 / 4.49 / 5.34 / 5.96
  - 16 Dec: 4.4705 / 4.50 / 5.36 / 5.98 (USD/PLN 4.18)
  - 17 Dec: 4.4611 / 4.54 / 5.40 / 6.03
  - 18 Dec: 4.4383 / 4.56 / 5.40 / 6.03
  - 21 Dec: 4.4288 / 4.52 / 5.39 / 6.01
  - 22 Dec morning (09:05): 4.4234 / 4.53 / 5.39 / 6.01. There is no PAP close item for 22 Dec in the feed.
  - PKO closes (PL2Y/5Y/10Y) are in each PKO fact.
- GPWB:
  - No 'Portfele obligacji'/TBSP communique was published 11-22 Dec. The 27 Dec listing shows cmn_id 3055-3074, all equity/NCIndex/CEEplus/GPWB-CENTR/WIPID/POLCBF.
  - Per the 2026 calendar, the next change is announced 28 Dec and effective 30 Dec, so it is not used and no index file is written.
  - The gpwb block repeats the 30 Nov portfolio in force: holdings and statistics are copied from the November research output (not re-downloaded: empty reply). changes_vs_nov is empty.
  - In-window GPWB items: POLCBF corporate change (18 Dec 19:29) and the GPW ETF fee cut on Treasury-bond-index ETFs (17 Dec 18:22).

## Not used / outside the windows
- Pre-window (context only): the December plan (30 Nov), the 9 Dec sale and its additional sale, the 10 Dec BGK FPC tender, the MPC 1-2 Dec decision and 4 Dec minutes, early-December MPC interviews (Maslowska 10 Dec), Q3 public debt (10 Dec; used only via Erste 14 Dec), and the November CPI flash.
- Post-window items seen only as listing titles (23 Dec onward):
  - the MoF January retail offer;
  - MoF non-auction bond issues for PEJ/PFH/SUM;
  - KPO tranche received;
  - PKO and Erste dailies of 23 Dec.
  None were read for content or used.
- GPWB 28 Dec communique, the Q1 2027 supply plan (30 Dec slot), the December CPI flash (31 Dec) and the CPN decision (29 Dec) are all after the windows.

## Gaps
- gov.pl was unreachable, so the MoF page and DB were not checked. The following figures come from PAP-attached MoF PDFs or PAP text and were NOT checked against the MoF page or DB:
  - switch lines;
  - budget;
  - FX account;
  - State Treasury debt;
  - EU-loan debt;
  - bank holdings;
  - retail sales;
  - the 2027 calendar.
- Switching prices (due 15 Dec) and the cash-purchase result after the switch were not found.
- Millennium dailies 11-22 Dec are missing (404), so the weeklies of 14 and 21 Dec were used. There is no Erste daily for 11 Dec.
- GPWB in-force portfolio not re-verified (copied from the November research output).
- Fitch Krzywicka remarks are known only from Erste (R18 by its CreationDate; the remark itself is probably from 16 Dec).
- October C/A imports conflict (PAP 11.9% vs banks 17.1%). The C/A consensus differs by source.
- Amounts and purpose of the OM/ON/OR/OP/OJ Treasury tranches are not in the in-window sources.
- No 22 Dec PAP FX/FI close: R23 market levels use the 22 Dec 09:05 quotes.
