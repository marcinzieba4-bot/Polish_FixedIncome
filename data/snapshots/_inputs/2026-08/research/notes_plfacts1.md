# PIT facts 31 Jul - 13 Aug 2026 (report dates 3-14 Aug) - working notes
Output: facts.json (same folder). Keys: mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta. Schema of 2026-07 facts_poland_1.json (scripts/validate_aug.py: 0 errors; 5 warnings = the switch's `outstanding_before_mn (August plan)` key, the month-relative rename of June's `(June plan)` key). The switch entry uses the June switch keys (lines_bought_back, total_bought_back_mn, net_new_supply_mn ...); no key outside the May-Jul union otherwise.
Builder: scripts/build.py. Helpers (mostly from agent_jul_plfacts1): listparse.py (listing -> dl/index.json), fetch_art.sh, h2t.py (HTML -> dl/txt + dl/times.json), rd.py (article reader), skrot.py (Skrot sections -> work/skrot_pl.txt; filtered/deduped work/skrot_dedup.txt), govlist.py / govpage.py (gov.pl), oh_rows.py (MoF bond DB -> work/oh_aug.json), bs_rows.py (T-bill DB -> work/bs_aug.json), pko_txt.py + pko_focus.py (PKO item pages -> work/res/pko, work/pko_focus.txt), mil_focus.py, validate_aug.py.
Raw downloads:
- dl/list: listing p201-230. dl/art + dl/txt: 594 PAP items dated 31 Jul-13 Aug (0 empty). dl/art_extra: 10 Aug 17:00 Skrot (not in the listing; fetched by URL). dl/index.json, dl/titles.txt, work/titles_times.txt.
- dl/gov: komunikaty-dlug p1-2, August plan page (aug_plan.html) + PDF (aug_plan.pdf + .hdr). dl/db: OH.xlsm and BS.xls (+ headers) copied from agent_jul_plfacts2 (downloaded 7 Dec; Last-Modified 25 Nov / 18 Nov).
- dl/res/pko (10 item pages + 10 PDFs), dl/res/mil (10 dailies), dl/res/erste (10 PDFs copied from agent_aug_curves1/dl/erste). work/res: pdftotext (-layout and raw).
- dl/gpwb: communique listing (offset 30-50), c2915.html (GPWB-B3Y communique), Portfel_GPWB-B3Y_2026_08_03.pdf + b3y.hdr, kal.html. dl/web: bgk.html (403 page), nbp.html (block page).
Windows: R3 Aug = 31 Jul-2 Aug, R4 = 3 Aug, R5 = 4 Aug, R6 = 5 Aug, R7 = 6 Aug, R10 = 7-9 Aug, R11 = 10 Aug, R12 = 11 Aug, R13 = 12 Aug, R14 = 13 Aug.
Timestamps:
- PAP article times exact. PAP Skrot 17:0x/21:xx = upper bound.
- PKO, Millennium and Erste PDFs: raw CreationDate carries +02'00', used as local CEST upper bound.
- gov.pl and GPWB pages = date only; file times (PDF metadata, HTTP Last-Modified) noted where useful. CEST throughout.

## Access tips (7 Dec 2026)
- strefainwestorow listing `https://strefainwestorow.pl/wiadomosci?page=N` (~30 items per page). Page ranges:
  - 31 Jul = p226-228; 1-2 Aug = p226 (one item each, weekend Skrot 2 Aug 20:02); 3 Aug = p224-226; 4 Aug = p222-224; 5 Aug = p220-222.
  - 6 Aug = p218-220; 7 Aug = p216-218; 9 Aug = p216 (8 Aug no items); 10 Aug = p214-216; 11 Aug = p212-214; 12 Aug = p210-212; 13 Aug = p208-210; 14 Aug starts p208.
  - Plain curl, xargs -P 16, background run (~2 min); 594 items, none empty.
  - The listing is INCOMPLETE again: the 10 Aug 17:00 Skrot (`20260810/skrot-wiadomosci-poniedzialek-10-sierpnia-1700`) exists but is not listed. No 'TYDZIEN W KRAJU' on 3 Aug (only the global weekly); the 10 Aug one exists.
  - CAUTION: h2t.py writes times.json into the PARENT of its output folder - running it on a second folder overwrites dl/times.json (re-run on dl/art and add extras by hand).
- PAP feed: again no MoF auction headlines (switch offer absent, result only in the Skrot), no PMI article (Skrot only), no BGK FPC offer, C/A headline only in the Skrot (NBP comment 14:01 is a separate article).
- MoF `gov.pl/web/finanse/komunikaty-dlug?page=2&size=10`: the only in-window entry is 31.07 (August plan). Page 1-2 also show later titles (17.08 FX account, Aug-Dec notices) - titles only.
  - August plan PDF attachment 2ec5b6ce-...: CreationDate 31 Jul 09:46 CEST, HTTP Last-Modified 31 Jul 12:59:52 CEST (Word export). PAP FX/FI 31 Jul 09:18 said the plan would come after 15:00; first PAP mention 15:48.
  - gov.pl answered first time (browser UA).
- MoF DBs: filter rows by trade date (`oh_rows.py OH.xlsm 2026-07-30 2026-08-13`). Only the 12 Aug switch (5 O/AZ, 7 S/AZ, 6 S/ZG rows). T-bill DB: no rows 30 Jul-13 Aug. A series-history query (PS1031/PS0131/DS0727) was cut at 13 Aug.
- PKO: listing `centrumanaliz.pkobp.pl/aktualnosci?offset=80` (7-13 Aug) and `offset=85` (31 Jul-6 Aug); 5 items per page, date precedes each link. Item pages carry publication-date and full text; cdn-netpr PDFs work with `curl -L`. Offsets 70/75 (14-28 Aug titles) were deleted unread.
- Millennium `daily26MMDD`: all 10 window days exist. Calendars on page 3 give the 'Konsensus rynkowy' column (used for PMI, GDP, C/A, core).
- Erste: ids/timestamps from agent_aug_curves1/dl/ids_all.tsv: 169642 (31 Jul) ... 169665 (13 Aug); PDFs copied from agent_aug_curves1/dl/erste. Erste 11 Aug was created late (10:33).
- GPWB:
  - Listing `komunikaty-i-uchwaly-gpw?ph_main1_offset=40` holds cmn_id=2915 (03 sierpnia 2026r., GPWB-B3Y) and 2913 (31 Jul, MWO - equities); offset 50 has 2909 (29 Jul). The page loads with `&title=GPWB-B3Y+%28Komunikat%29`, the listing cookies and a Referer (without the title the connection dropped).
  - The portfolio PDF downloaded only with PLAIN curl (no cookies/Referer; with them the connection hung). Portfel_GPWB-B3Y_2026_08_03.pdf: 1 page, CreationDate 16:11 / ModDate 16:46 CEST, Last-Modified 17:42:32 CEST.
  - Calendar `gpwbenchmark.pl/kalendarium-indeksow` (browser UA; needed a retry): 27 Aug announcement, 31 Aug change.
- Blocked: nbp.pl (Imperva 'Pardon Our Interruption'), bgk.pl (HTTP 403, Cloudflare 'Just a moment'), biznes.pap.pl attachments (Incapsula), gpwcatalyst.pl (connection failed).
- WARNING: one web search (FPC0931 coupon) returned a Biznesradar page with a 12.08 FPC0931 price and unrelated gov.pl/MoF items - nothing used; the coupon was not found.

## Key findings
- MoF August plan (gov.pl 31 Jul; R3 Aug):
  - Sales 19 Aug (settle 21 Aug) and 26 Aug (settle 28 Aug), 7-12bn each; 19 Aug OK0129/NZ0331/PS0731/DS0436/NZ0936; 26 Aug OK0129/NZ0331/PS1031 (new)/DS0436/NZ0936 (+IZ/other).
  - Switch 12 Aug (settle 14 Aug) buying back PS1026 25,785m / WZ1126 17,007m / OK0127 15,859m / PS0527 25,406m / DS0727 44,404m outstanding. No T-bills. Retail coupons unchanged.
  - PAP 31 Jul mentions only the two sales; PKO 3 Aug cites the 12 Aug switch from the MoF communique. Drop: accounts ~230bn at end-July. PKO had expected two sales ~20bn + one switch.
- 12 Aug switch (only MoF auction in the windows):
  - Offer: MoF slot 10 Aug 15:00 (not retrieved, not in PAP); first dated mention Millennium 11 Aug 09:03 (-> R12): sells OK0129, PS0131, NZ0331, PS0731, DS1034, DS0436, NZ0936.
  - Result (PAP Skrot 12 Aug 17:01 -> R13): sold 10,723.734m (DB demand 13,254.954m, cover 1.24), bought back 10,149.843m (tendered 12,601.675m), net +573.891m. Totals match PAP exactly.
  - PS0731 4,414.543m @94.55 (5.277%); OK0129 3,025.426m @89.45 (4.652%); PS0131 1,141.829m @97.47 (5.140%); NZ0331 1,030.764m @94.311; DS0436 734.689m @95.60 (5.848%); DS1034 376.483m @95.65 (5.671%); NZ0936 no bids.
  - Buyback: DS0727 5,475.113m @98.793; WZ1126 2,032.495m @100.079; PS1026 1,374m @99.339; PS0527 938.235m @100.00; OK0127 330m @98.40. No additional sale.
  - 6 'ZG' rows with small amounts (6.277m in total) are undocumented and excluded (not in the MoF totals).
  - PKO 13 Aug: successful, solid domestic demand, but SPW +4-5bp on the day.
- No regular sale, T-bill, non-auction (ARP-type) issue, FX-account or WZ/NZ notice in the windows.
- Other MoF items:
  - Non-residents -7.3bn to 199.0bn in June (12.1%); turnover 2,453.7bn; EU funds EUR 2.053bn in June, KPO EUR 14.44bn total (31 Jul).
  - Accounts 228.9bn at end-July (6 Aug); 91.8bn of 2026 debt left to redeem, 79.4bn to be transferred (6 Aug).
  - Financing 70% = 478.7bn of 688.5bn (first dated PKO 7 Aug -> R10).
  - Retail bonds 9,788.3m in July (7 Aug). Operational data after June: capex 29.0% of plan (10 Aug). MoF letter to the ECB on NBP-rate mortgages (10 Aug).
- New series: PS1031 (Oct 2031 implied) appears only in the August plan for 26 Aug; coupon/ISIN not public in the windows. PS0131 re-opened in the switch (last sold 25 Feb).
- BGK: FPC tender 13 Aug - 1,613.0m sold (four series) at 2,854.0m demand + 272m additional (Skrot 13 Aug 17:02 -> R14); the offer (slot 11 Aug) never seen. PKO: 46% of the 30bn 2027 plan pre-financed by end-July. Next tender 20 Aug.
- GPWB:
  - The 29 Jul communique took effect after the 31 Jul session (R3 Aug first report on the new portfolio).
  - New index GPWB-B3Y from 17 Aug (communique 3 Aug, R4): 11 fixed/zero bonds >36 months.
  - Next announcement 27 Aug, change 31 Aug.
- MPC: summer break, no member remarks found in any source read; July minutes not published by 13 Aug. ECB opinion against NBP funding defence (6 Aug).
- Data, actual vs consensus:
  - July flash CPI 3.0 / +0.8 m/m vs 3.0 / 0.8 (PAP); fuels +13.9% m/m. Final CPI 3.0 confirmed (13 Aug); core due 14 Aug (outside).
  - PMI 49.0 vs 47.5 (Millennium) / 47.6 (Erste). Unemployment 5.9 vs 5.8.
  - Q2 wages (national economy) 5.5% (Q1 6.7%; Erste 5.8; NBP projection 6.3).
  - Q2 GDP flash 3.8% y/y, 0.9% q/q vs 3.8 (PAP; Bloomberg median 3.7).
  - June C/A -2,216m vs -848m (PAP; Millennium calendar -679m); exports +12.3 vs 7.9, imports +16.9 vs 9.7.
  - Reserves EUR 255.95bn; bank profit H1 21.37bn (-8.4%).
- Fiscal and ratings:
  - Fuel: e-petrol Pb95 7.34-7.48 (31 Jul) -> 7.21-7.36 (7 Aug). Tusk/FM meeting (5 Aug); Neneman: only VAT to 8% quickly feasible (5 Aug); Domanski: decision within days (11 Aug); ME recommends 8% VAT + price cap (12 Aug).
  - Decision 13 Aug 15:56: VAT 8% + daily maximum price 17-31 Aug; MoF cost ~495m (Skrot 21:06).
  - Windfall tax at the TK (referred 24 Jul): Gawkowski (31 Jul) re-work; Domanski (5 Aug) second attempt; Motyka (7, 10, 12 Aug) several concepts / autumn, incl. gas; Balczun (11 Aug) may cover gas; Rzeczpospolita 7-10bn (PKO 12 Aug).
  - 2027 budget draft by end-August (Domanski 5 Aug); PIT second-threshold rise from 2027 considered (~12bn, Erste); 3% digital tax draft (31 Jul).
  - Ratings: no action; Fitch's review of Poland on 21 Aug first flagged 12 Aug (Kurtek 17:14; Skrot 21:03). Fitch/Moody's items on Romania and GTC are not Polish sovereign.
- Market pricing (PAP and bank dailies):
  - 31 Jul: flat 2026, +50bp 2027 (PKO). 5 Aug: +25bp hike priced for 2027 (PKO; PKO sees -75bp in 2027). 6 Aug: 2027 hike being priced out slowly (PKO).
  - 12 Aug: NBP at 4.25% in a year (+50bp, Erste money market); one 25bp hike by mid-2027 (PKO). 13 Aug: hikes priced for 2027 (PKO).
  - DS0436 (PAP pm): 5.75 (31 Jul) -> 5.66 (3 Aug) -> 5.62 (4) -> 5.63 (5) -> 5.65 (6) -> 5.58* (7) -> 5.75 (10) -> 5.81 (11) -> 5.84 (12) -> 5.79 (13 Aug).
  - PS0728: 4.35 -> 4.27 -> 4.23 -> 4.21 -> 4.20 -> 4.15* -> 4.28 -> 4.34 -> 4.36 -> 4.32. The 7 Aug pm table is marked '*' by PAP.
  - Bank views: Millennium (13 Aug) - September cut discussion closed; Erste - hold 2026-27; mBank - cut Jul 2027; Kurtek - a cut before year-end not excluded; PKO - cuts from mid-2027.

## Not used / outside the windows
- 14 Aug and later:
  - Core CPI, M3, the 17.08 FX-account notice, 19/26 Aug offers/results (MoF DB rows exist), BGK 20 Aug tender, Fitch decision 21 Aug, budget after July, GPWB 21/27 Aug communiques.
  - PKO titles 14-28 Aug, gov.pl titles Aug-Dec, GPWB listing items after 6 Aug, strefainwestorow pages 14-20 Aug.
  - These were seen as titles while paging only.
- Pre-window context, not re-used as new facts:
  - July sales and the 29 Jul additional sale (settled 31 Jul), BGK 30 Jul FPC tender (FPC0931), GPWB 29 Jul communique (restated only as the change effective 31 Jul).
  - MPC 8 Jul decision/projection, Glapinski 9 Jul, Tusk 27-29 Jul fuel remarks, the President's 24 Jul windfall-tax referral.

## Gaps
- BGK 13 Aug: offer content never seen (slot 11 Aug 15:00 only); per-series results not found.
- FPC0931 coupon still not found (bgk.pl 403, biznes.pap.pl and gpwcatalyst.pl blocked/unreachable).
- Switch offer: the MoF communique (10 Aug) was not retrieved; strict placement via Millennium 11 Aug (alt R11 if the communique counted).
- Switch demand is not in PAP: per-line demand/NK come from the MoF DB. The meaning of the 6 ZG rows (6.277m) is unknown - excluded.
- PS1031: no coupon/ISIN/issue letter in the windows.
- MPC: no member remarks found (the PAP feed on strefainwestorow is a subset of PAP Biznes - interviews elsewhere may be missing). July minutes not seen; nbp.pl blocked.
- Consensus figures:
  - PMI: no PAP consensus (bank calendars used).
  - C/A: PAP -848m vs Millennium calendar -679m.
  - Q2 GDP: PAP 3.8 vs Bloomberg/Millennium 3.7.
  - Unemployment consensus via PKO only.
- Original times not found (first dated mention used):
  - Financing 70% (PKO 7 Aug; probably the MoF report of 6 Aug, alt R7).
  - Domanski's RMF FM PIT remarks (PKO/Erste 5 Aug; interview probably 4 Aug, alt R5).
  - Rzeczpospolita windfall estimate (PKO/Erste 12 Aug).
- Inconsistencies:
  - Eurostat May services production: 7.3% (PAP Skrot 3 Aug) vs 6.3% (Erste 4 Aug).
  - End-June budget accounts: 258.8bn (MoF 6 Aug) vs 259.2bn reported in July.
  - Millennium 31 Jul writes 'PLN 4.9bn euro' of June KPO inflows (unit typo).
- Switch auction time: PAP weekly 12:00 vs Millennium calendar 11:00 - not material.
