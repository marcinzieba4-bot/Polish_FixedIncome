# PIT facts 15-29 Sep 2026 (report dates 16-30 Sep) - working notes
Output: facts.json (keys mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta; schema of the August facts_poland_2.json, month-relative keys renamed jul->aug, e.g. changes_vs_aug, aug_official_stats, aug_reference; unit_changes {aug, sep, diff}) and index_portfolios_2026-09-30.json (schema of index_portfolios_2026-08-31.json; changes_vs_2026-08-31).
wz_coupons: the August template only has the 'no notice' shape; this month has real notices, so the entries follow the May (WZ) and March (PP0931, NZ) precedents.
Builder: scripts/build.py (+ build_facts.py = the facts list, common.py = URL/window helpers, build_ops.py = MoF DB rows -> work/ops.json, recon.py = GPWB reconciliation).
Helpers (copied from SP/agent_aug_plfacts2/scripts): listparse.py, rd.py, h2t.py, skrot.py + skfocus.py (-> work/skrot_pl.txt, work/skrot_focus.txt), fxshow.py, clean.py, oh_rows.py (MoF DB -> work/oh_sep.json, trade dates 26 Aug-30 Sep), gpwb_parse_jun.py (-> work/gpwb_parsed.json; works unchanged), govlist.py, gpwblist.py.
New helpers: bankx.py (PKO 'POL:' / Millennium 'PL:' extracts -> work/pko_x.txt, work/mil_x.txt), plsent.py (Poland sentences of a daily).
validate.py (vs the August templates + March/May wz_coupons precedents): 0 errors, 4 warnings (16 Sep offer window is part 1; new op types non_auction_issue and debt_strategy_2027_2030 in a template shape; wz_coupons precedent note).
Raw downloads:
- dl/list (listing p120-175), dl/art + dl/txt (775 PAP items dated 15-29 Sep), dl/index_all.json, dl/art_index.json; dl/art_pre + dl/txt_pre (11-14 Sep Skrot/FX-FI/weekly - only to date the 16 Sep offer and the consensus).
- dl/gov (komunikaty-dlug p1-3, September plan page + PDF, WZ/PP0931/NZ notice pages + PDFs + headers, August FX-account page, UW bond page, MoF Moody's notice), dl/db (OH.xlsm, BS.xls + headers).
- dl/gpwb (Portfele_obligacji_2026_09_28.pdf + pdf.hdr, communique page c2970.html, calendar kal.html, listing pages list_0-30, cookie jar).
- dl/res/{pko (listing offsets 30-65, item pages, PDFs 15-29 Sep), mil (11 dailies), erste (11 PDFs copied from SP/agent_sep_curves2/dl/erste)}.
Windows: R16=15 Sep, R17=16, R18=17, R21=18-20, R22=21, R23=22, R24=23, R25=24, R28=25-27, R29=28, R30=29 Sep.
Timestamps: PAP article times exact. PAP Skrot 17:0x/21:xx and weekend digests = upper bound. Erste/Millennium/PKO PDF CreationDate (pdfinfo -isodates shows +02 = local) = upper bound. gov.pl = date only (time 00:00); coupon notices timed by their PDF CreationDate (May precedent) with Last-Modified recorded. GPWB = Last-Modified upper bound, CreationDate lower bound. CEST throughout.

## Access tips (7 Dec 2026)
- strefainwestorow listing `https://strefainwestorow.pl/wiadomosci?page=N` (~30 items/page):
  - 15 Sep = p160-162; 16 Sep = p158-160; 17 Sep = p155-158; 18 Sep = p153-155; 21 Sep = p151-153; 22 Sep = p149-151.
  - 23 Sep = p146-149; 24 Sep = p143-146; 25 Sep = p141-143; 28 Sep = p139-141; 29 Sep = p136-139; 30 Sep starts p136; 14 Sep = p162-165.
  - Weekends: 19/20 Sep (Moody's 'opis' 19 Sep 11:03, weekend Skrot 20 Sep 20:11), 26/27 Sep (weekend Skrot 27 Sep 21:13).
  - xargs -P 16 gave 'ws_closed_mid_exchange' proxy drops on the first pass - re-fetch pages under 20 kB; then all fine. No 17 Sep 21:00 Skrot issue in the listing (21:10 one exists).
- PAP feed: again no auction headline articles. 16 Sep result only in PAP FX/FI 16:50 (+ Skrot financing 77%); 23 Sep result in Skrot 17:01 (MoF communique). Offers in Skrot (14 Sep 17:01 - part 1; 21 Sep 17:13).
  - No PAP/ESPI copy of the GPWB bond communique (only NCIndex/WIGdiv communiques in the feed).
- MoF:
  - `gov.pl/web/finanse/komunikaty-dlug?page=1&size=10` holds 22.09 (WZ notice) and 28.09 (UW bonds); page 2 holds 15.09 (August FX account) and 21.09 (NZ, PP0931). Pages need retries (proxy drops).
  - Attachments: WZ 0de3860c..., PP0931 5ac96960..., NZ 42af7acf..., September plan cfa8fe45... (pdfinfo -isodates; Last-Modified recorded).
  - Moody's MoF notice: `gov.pl/web/finanse/agencja-ratingowa-moodys-obnizyla-rating-polski` (dated 18.09; found via a gov.pl-restricted web search, fetched directly).
- MoF DB: same attachments d12c559c (Last-Modified 25 Nov 2026) and 31ac439a (18 Nov). Both sales match PAP totals exactly.
  - SD PodazMin = additional-sale offer: 1,247m (16 Sep), 1,673m (23 Sep).
  - The 2 Sep switch 'ZG' rows carry PodazMin/Max (0.787-5.359m) but ZERO sold (unlike August, where ZG rows had sold amounts) - and they are not in the GPWB units.
  - 'OB' rows 28 Sep = University of Warsaw bonds (150m). T-bill DB: rows 10 Jul and 2 Oct only (2 Oct post-window).
- PKO: listing `centrumanaliz.pkobp.pl/aktualnosci?offset=45-55` covers 14 Sep-2 Oct; the date in `publication-tile-date` PRECEDES each link. cdn-netpr PDFs work (curl -L).
- Millennium `daily2609DD`: all 11 days exist; 25 Sep has no 'PL:' bullets, 28 Sep is the weekly format.
- Erste: ids/stamps from SP/agent_sep_curves2/dl/ids_all.tsv (169730 ... 169760); the '25-09' issue (169753, stamp 20260924180410) is headed '24 wrzesnia 2026' and was created 24 Sep 18:00 -> window 24 Sep (R25).
- GPWB:
  - Plain curl gets 'Empty reply from server'; a full browser UA + Accept/Accept-Language headers work (retry).
  - Calendar `gpwbenchmark.pl/kalendarium-indeksow`: 28 Sep announcement, 30 Sep change; next 28 Oct / 30 Oct.
  - PDF `Portfele_obligacji_2026_09_28.pdf` (no underscore); _24/_25 return 404.
  - Listing `komunikaty-i-uchwaly-gpw?ph_main1_offset=30` shows cmn_id=2970 (28 wrzesnia 2026r.); the page needs the listing cookies, a Referer and the exact `&title=` (URL-encoded full title, %20 form worked; without it HTTP 302, 9 bytes).
- Blocked: bgk.pl (HTTP 403), nbp.pl (HTTP 403).
- WARNING: the gov.pl-restricted web search for the Moody's notice returned a Sejm print of the 2027-2030 debt strategy and a summary mentioning S&P's 6 Nov review. Only the notice's date and text were used; the strategy figures come from PAP's 29 Sep items.

## Key findings
- MoF supply in the windows: two sales, no switch, buyback or T-bill (2 Sep switch = part 1). Lines from the MoF DB, confirmed by PAP.
  - 16 Sep (plan 7-12bn; offer 7-10bn, first dated Skrot 14 Sep 17:01 = part 1; NZ0928 added, NZ0936 dropped): 10,000m sold at 16,011m demand (cover 1.60); additional 1,219m (offer 1,247m).
    - PS1031 3,248m @94.862 (5.941%); NZ0928 2,725m @98.58; NZ0331 2,337m @94.30; DS0436 1,160m @91.90 (6.394%); OK0129 530m @89.05 (5.045%).
    - Additional: DS0436 1,075.75, PS1031 93.25, NZ0928 25, NZ0331 25. Result first dated PAP FX/FI 16 Sep 16:50 -> R17.
  - 23 Sep (offer 7-12bn = plan; first dated Skrot 21 Sep 17:13 -> R22; NZ0928 and DS1034 added): 11,996.5m at 22,539.5m (cover 1.88); additional 632m (NZ0331 376, NZ0928 256; offer 1,673m).
    - DS0436 4,825m @93.752 (6.121%); PS1031 3,487m @95.92 (5.691%); NZ0331 1,496.5m; DS1034 1,259m @93.89 (5.969%); NZ0928 580m; OK0129 349m @89.38 (4.921%).
    - Result first dated Skrot 23 Sep 17:01 -> R24. ING (25 Sep): best cover since the Iran war began.
  - Financing of 2026 needs (budget law): 77% (16 Sep) -> 79% (23 Sep).
  - Q4/October plan not published by 29 Sep (slot Wed 30 Sep 15:00; annual plan: 3/3/2 auctions in Oct/Nov/Dec per PAP weekly 28 Sep).
  - Non-auction issue: University of Warsaw bonds PLN 150m on 28 Sep (OK0128 22.5, PS0131 60, NZ0331 37.5, DS1035 30). GPW admitted the OM series on 21 Sep (R22); amounts on gov.pl 28.09 (R29).
  - September plan (31 Aug, background): sales 16/23 Sep 7-12bn, switch 2 Sep, no T-bills.
- Coupons:
  - WZ0330/WZ0930 3.88% for 25 Sep 2026-25 Mar 2027 (WIBOR 6M 3.88/3.89/3.88 on 18/21/22 Sep; avg 3.8833); gov.pl 22.09, PDF 11:47 CEST, Last-Modified 14:25 CEST -> R23.
  - PP0931 3.88% (21.09, PDF 11:26) and NZ compound 3.56801% for 25 Mar-25 Sep (21.09, PDF 08:36) -> R22. Fixings cross-checked with agent_sep_fix.
- MoF other items:
  - Budget deficit after August ~151bn (55.6%; PAP 15 Sep 18:30 -> R16); 12M 255bn (PKO).
  - FX on budget accounts EUR 13.06bn end-August (17.89bn end-July; gov.pl 15.09).
  - ST debt 2,249.1bn (+1.6% m/m; PAP 21 Sep 15:06 -> R22). October retail coupons unchanged (24 Sep).
  - 2027 budget final draft 29 Sep: deficit 281.2bn (282.6bn). Debt strategy 2027-30: PDP <60%, 55% likely exceeded in 2028, net PDP peak 58.1% (2029).
- Ratings: Moody's cut Poland to A3 from A2, outlook stable (from negative), P-2 short-term, Fri 18 Sep evening (MoF notice 18.09; PAP 19 Sep) -> R21.
  - GG deficit ~7% 2026-27, debt 68.9% in 2027, 70-75% late 2020s. Banks: limited/temporary impact (PKO, Millennium, ING); Millennium: raises the risk of an S&P outlook cut on 6 Nov.
  - Fitch forecast round 28 Sep (not a rating action): GDP 3.5/3.0/3.1, one cut in 2027.
- MPC: increasingly hawkish talk.
  - Zarzecki and Dabrowski (15 Sep): no change to end-2026 / 1Q27. Janczyk (18 Sep): hike risk.
  - Kotecki: RMF 23 Sep (hike if the projection shows >4% entrenched); PKO 28 Sep ('more than once'); TVP Info via Erste 29 Sep (debate in October, decision November at earliest).
  - 2027 monetary policy guidelines 25 Sep. No September minutes or voting record in the windows.
- Data, actual vs PAP consensus:
  - CPI final 3.4 (= flash; m/m 0.3); core 3.3 (banks 3.2-3.3); HICP 3.5.
  - Industry 4.3 vs 6.3; PPI 4.2 vs 3.6; wages 5.6 vs 6.6; employment -0.8 vs -0.8; construction 6.7 vs 7.0; retail 3.8 vs 4.5.
  - M3 11.3 (PKO cons. 11.2); unemployment 5.8 (MRPiPS 5.9); GUS price expectations 27.2 (22.9); BWUK -10.8; SI 96.9; ESI 98.8.
- Fiscal: windfall tax on fuel firms - cabinet re-adopted 15 Sep, Sejm 18 Sep, Senate unamended 24 Sep; the President calls it unconstitutional (22 Sep); Motyka expects a signature (25 Sep).
  - President's own fuel bill (17-18 Sep: zero retail fuel tax to Mar 2027, MF excise cuts, margin cap; CPI -1.2pp).
  - Alcohol excise re-adopted (22 Sep). MF rejects PIT-threshold indexation (24 Sep). Tax package adopted with the budget (29 Sep). Minimum wage 2027 PLN 4,950.
- GPWB communique (published 28 Sep -> R29; effective after the 30 Sep session; holdings and stats as of 28 Sep):
  - PS1031 enters TBSP (20 bonds; 13,979,691 units, 1.43%), GPWB-B3Y (12) and GPWB-B5Y (6); no exits anywhere.
  - Units reconcile exactly with MoF operations settled by 28 Sep, incl. the same-day UW OB transfer: OK0128 +22,500, PS0131 +60,000, DS1035 +30,000. scripts/recon.py: OK.
  - NOT regenerated: CreationDate = ModDate 28 Sep 15:59:02 CEST, Last-Modified 28 Sep 18:18:13 CEST, 9 pages incl. statistics.
  - HTML communique inconsistent with the PDF: lists PS0731 as changed in B1Y5Y/B3Y5Y/B3Y (unchanged in the PDF) and omits PS1031 entering B3Y. The PDF is used.
  - Stats: TBSP YTM 5.50% (4.91% on 26 Aug), mod dur 3.59, value 970.8bn; B1Y3Y 4.97%/1.95; B1Y4Y 5.17%/2.39.
- BGK: FPC tender 24 Sep: four series, 1,456m at 1,850m demand (Skrot 24 Sep -> R25); offer and split not found.
- Market path (PAP DS0436 afternoon quotes): 6.40 (14 Sep) -> 6.39 (15) -> 6.31 (16) -> 6.12 (17) -> 6.28 (18) -> 6.17 (21) -> 6.12 (22) -> 6.26 (23) -> 6.33 (24) -> 6.36 (25) -> 6.43 (28) -> 6.43 (29 Sep 16:55).
  - The 5Y quote line in PAP is PS1031 (5.92 -> 6.04), 2Y PS0728 (4.69 -> 4.96).

## Not used / outside the windows
- 30 Sep and later: CPI flash, MoF Q4 and October plans (gov.pl 30.09), PMI, dailies of 30 Sep+, gov.pl titles Oct-Dec, GPWB items after 28 Sep, 2 Oct T-bill (BS.xls), strefainwestorow pages of 30 Sep-9 Oct (seen while locating pages).
- Part 1 / pre-window, context only: September plan (31 Aug), 2 Sep switch (reconciliation only), 16 Sep offer (Skrot 14 Sep), Fiscal Council opinion and MoF reply (by 14 Sep), MPC 8-9 Sep decision, July C/A (14 Sep), August GPWB portfolio (comparison base).

## Gaps
- BGK 24 Sep FPC: offer content (22 Sep 15:00 slot) and per-series results/additional sale not found (bgk.pl 403).
- Moody's release time not retrieved (Friday evening; same window either way).
- No September MPC minutes/voting record seen; nbp.pl 403.
- Kotecki interviews placed by first dated mention (PKO 28 Sep 08:02, Erste 29 Sep 08:29); medium/date of the PKO-cited one unknown.
- No PAP consensus for core CPI, M3, unemployment (bank figures); EC consumer inflation expectations (27.2 from 22.9, 29 Sep) equal the GUS figures - probable PAP mix-up, flagged.
- PKO 17 Sep '11.6bn sold' on 16 Sep inconsistent with MoF 11,219m incl. additional - not used.
- Debt strategy document not retrieved (PAP figures only); August FX-account notice has no PAP item (gov.pl date only).
