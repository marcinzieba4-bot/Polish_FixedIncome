# PIT facts 15-30 Jul 2026 (report dates 16-31 Jul) - working notes
Output: facts.json (keys mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta; schema of the June facts_poland_2.json, month-relative keys renamed may->jun, e.g. changes_vs_jun, jun_official_stats, jun_reference; unit_changes {jun, jul, diff}) and index_portfolios_2026-07-31.json (schema of index_portfolios_2026-06-30.json; changes_vs_2026-06-30).
Builder: scripts/build.py (+ build_ops.py for the MoF DB rows and the GPWB reconciliation). Helpers: listparse.py (listing -> dl/index_all.json), rd.py (article body + time -> dl/txt, dl/art_index.json), h2t.py, skrot.py (Skrot sections -> work/skrot_pl.txt, filtered work/skrot_focus.txt), govlist.py, gpwblist.py, oh_rows.py (MoF DB -> work/oh_jul.json, trade dates 26 Jun-30 Jul), gpwb_parse_jun.py (-> work/gpwb_parsed.json), fetch_art.sh, show.sh, validate.py (schema check vs the June templates: 0 errors).
Raw downloads:
- dl/list (listing p226-272), dl/art + dl/txt (728 PAP items dated 15-30 Jul); dl/art_extra (22 Jul 17:00 Skrot, missing from the listing); dl/art_pre (13 Jul weekly, 13/14 Jul Skrot - context only).
- dl/gov (komunikaty-dlug p1-3, July plan, Q3 plan, June FX-account page, ARP issue pages 14.07/20.07), dl/db (OH.xlsm, BS.xls + headers, hurtowe page).
- dl/gpwb (Portfele_obligacji_2026_07_29.pdf + pdf.hdr, served.txt, communique page c2909.html, calendar kal.html, listing pages list_20-70).
- dl/res/{pko (item pages + PDFs), mil, erste} (12 dailies each, 15-30 Jul). dl/web (nbp.pl block page).
Windows: R16=15 Jul, R17=16, R20=17-19, R21=20, R22=21, R23=22, R24=23, R27=24-26, R28=27, R29=28, R30=29, R31=30 Jul.
Timestamps: PAP article times exact. PAP Skrot 17:0x/21:xx = upper bound. Erste/Millennium/PKO PDF CreationDate (UTC in pdfinfo, +02 applied) = upper bound. gov.pl = date only (time 00:00). GPWB = Last-Modified upper bound, CreationDate lower bound. CEST throughout.

## Access tips (7 Dec 2026)
- strefainwestorow listing `https://strefainwestorow.pl/wiadomosci?page=N`.
  - 15 Jul = p251-253; 16 Jul = p249-251; 17 Jul = p247-249; 20 Jul = p245-247; 21 Jul = p243-245; 22 Jul = p241-243.
  - 23 Jul = p239-241; 24 Jul = p237-239; 27 Jul = p235-237; 28 Jul = p233-235; 29 Jul = p231-233; 30 Jul = p228-231; 31 Jul starts p227.
  - 18 and 25-26 Jul: weekend Skrot only (19 Jul 20:20, 26 Jul 20:08; different format, no Poland sections).
  - Plain curl, xargs -P 16 fine; 728 items, 0 empty. Only 1 duplicate across pages.
  - The listing is INCOMPLETE: the 22 Jul 17:00 Skrot exists (fetched by URL) but is not listed. No 20 Jul 21:00 Skrot and no 22 Jul afternoon FX/FI were found (guessed slugs 404).
- PAP feed: again no auction headline articles; offers/results/financing via the Skrot digests and FX/FI pieces. No PAP/ESPI copy of the 29 Jul GPWB bond communique (June's was 'gpw-benchmark-komunikat-okresowa-zmiana-portfeli-indeksow-obligacji'; same slug for 29-31 Jul = 404).
- MoF: `gov.pl/web/finanse/komunikaty-dlug?page=2&size=10` holds the in-window entries 15.07 (June FX account) and 20.07 (ARP capital bonds, 650m); 14.07 (ARP 194m) is part 1. Page 3 has the 30.06 July plan; page 2 also the 30.06 Q3 plan.
  - Later titles on page 2 (31.07 August plan, Aug/Sep notices) were seen while paging and NOT used.
- MoF DB (linked from gov.pl/web/finanse/bony-i-obligacje-hurtowe1): same attachments d12c559c (Last-Modified 25 Nov 2026) and 31ac439a (18 Nov).
  - Filter rows by trade date (oh_rows.py lo hi). An unfiltered DS0726 query showed later rows (an August switch) - not used.
  - All three sales match PAP Skrot totals exactly. SD PodazMin = additional-sale offer: 1,923m (15 Jul), 2,135m (23 Jul), 1,836m (29 Jul).
  - 'OB' rows = ARP capital transfers (14 Jul 194m, 20 Jul 650m) - they change outstanding amounts and GPWB units.
  - DS0726 outstanding at maturity = sum of all its DB operations = 32,202.437m (= June plan 33,192m - 990m bought back 3 Jun).
  - T-bill DB: only 10 Jul in July. No AZ/O rows in July.
- PKO: listing `centrumanaliz.pkobp.pl/aktualnosci?offset=90-100` covers 13-30 Jul (pair the date that PRECEDES each link). The cdn-netpr PDFs work again (HTTP 200, `curl -L`) - CreationDate used as the time.
- Millennium `daily2607DD`: all 12 days exist. Page-1 'Wydarzenia i komentarze' + 'Rynki na dziś'; the domestic session review sits on page 2 before 'Rynki zagraniczne' (missing on 23, 27 and 30 Jul pages - the 30 Jul one is found via the 'Wydarzeniem dnia była aukcja' sentence).
- Erste ids/timestamps from agent_jul_curves2/dl/ids.tsv: 169583 (15 Jul) ... 169635 (30 Jul); PDFs re-downloaded here.
- GPWB:
  - Calendar `gpwbenchmark.pl/kalendarium-indeksow` (browser UA + Accept headers): 29 Jul announcement, 31 Jul change; 27/31 Aug next.
  - PDF `Portfele_obligacji_2026_07_29.pdf` (no trailing underscore this time); _27/_28/_30/_31 and underscore variants 404.
  - Listing `komunikaty-i-uchwaly-gpw?ph_main1_offset=50` shows cmn_id=2909 (29 lipca 2026r.); the page loads with the listing cookies + Referer.
- Blocked: nbp.pl (Imperva 'Pardon Our Interruption'), bgk.pl (HTTP 403).
- WARNING: two web searches (GPWB PDF location; July MPC minutes date) returned post-window snippets (later GPWB PDFs, earlier/later minutes, July decision coverage). Only used to confirm the PDF URL and that NBP posts July minutes the following month; nothing else used.

## Key findings
- MoF supply in the windows: three sales, no switch, buyback or T-bill. Lines from the MoF DB, confirmed by PAP the same day.
  - 15 Jul (plan 7-13bn = offer; offer 13 Jul, part 1): 11,033.57m sold at 13,186.57m demand (cover 1.20); additional 297m (offer 1,923m).
    - PS0731 4,591m @96.12 (4.887%); DS0436 2,568m @98.22 (5.482%); NZ0331 1,604m; OK0129 1,395m @89.979 (4.264%).
    - DS1034 605m (5.294%); WS0437 170.57m (5.584%); NZ0936 100m.
  - 23 Jul (plan 8-15bn; offer 9-13bn, Skrot 21 Jul 17:01 -> R22): 11,263.5m at 13,033.5m (cover 1.16); additional 437m (NZ0331 225, DS0436 212; offer 2,135m).
    - PS0731 4,116.5m @94.66 (5.240%); DS0436 3,031m @96.00 (5.790%); NZ0331 2,483m; OK0129 1,407m @89.40 (4.581%); PS0130 166m (4.731%); NZ0936 60m.
  - 29 Jul (plan 7-13bn; offer 9-13bn, Skrot 27 Jul 17:02 -> R28): 11,187.9m at 12,548.9m (cover 1.12); additional 1,433.5m (PS0731 1,074.5, DS0436 337, WS0447 15, NZ0331 7; offer 1,836m).
    - NZ0331 4,102m; PS0731 3,809.2m @94.575 (5.262%); DS0436 1,784.7m @96.25 (5.755%); OK0129 982m (4.644%); DS1034 380m (5.568%); WS0447 100m (5.903%); NZ0936 30m.
  - Financing of 2026 needs: ~66% (Skrot 16 Jul) -> ~67% (24 Jul) -> 70% (Erste 30 Jul 08:39; Millennium ~69%).
  - Bank views: PKO saw the 15 and 23 Jul sales as solid/moderate; Pekao/PKO: MoF accepted prices below secondary levels on 15 Jul; ING's Sutowicz called 29 Jul the third disappointing auction (fiscal risk); Erste/PKO called 29 Jul successful.
  - DS0726 matured Sat 25 Jul (paid Mon 27 Jul): ~32.2bn outstanding (DB); ING 'over 32bn'; PKO 28 Jul: ~36bn to investors incl. coupons, net of the NBP portfolio; July net primary flows near zero.
  - August plan: due 31 Jul 15:00 - outside. July plan (30 Jun, background): sales 15/23/29 Jul at 7-13/8-15/7-13bn, no switch, T-bill 10 Jul. Q3 plan: 7-8 sales 60-100bn, 1-2 switches (2026-27 maturities).
- MoF other items:
  - Budget deficit after June 123.7bn (45.5% of 271.7bn; Millennium: year may end slightly below the limit; PKO/Erste: VAT weak on CPN, CIT strong; 12M -6.9% of GDP).
  - FX on accounts EUR 23.2bn end-June (15.7bn end-May). State Treasury debt 2,189.3bn (+2.5% m/m; PKO: 54.3% of GDP, PDP near 53%).
  - ARP capital bonds 650m (20 Jul) after 194m (14 Jul). August retail coupons unchanged (27 Jul).
  - MoF: no room for new spending (20 Jul); PIT-scale variants studied (24 Jul); 60k tax-free amount 58.6bn, 140k threshold 11.6bn (28 Jul); 3% public pay rise 2027 = 7.0bn (27 Jul). Pension indexation 2027 ~16.7bn (OSR, 23 Jul).
- GPWB communique (published 29 Jul -> R30; effective after the 31 Jul session; holdings and stats as of 28 Jul):
  - PS0729 enters B1Y3Y (leaves B3Y5Y), PS0730 enters B1Y4Y, PS0731 enters B1Y5Y and B3Y5Y and leaves B5Y; DS0727 leaves B1Y3Y/B1Y4Y/B1Y5Y. TBSP 19 bonds, no entry/exit.
  - Unit changes: TBSP DS1034, PS0130, PS0731, DS0436, OK0129; BWZ NZ0331. All reconcile exactly with MoF sales of 15 and 23 Jul (incl. additional) plus the ARP OB transfers of 14 and 20 Jul (trade dates 26 Jun-28 Jul); the 29 Jul sale (settles 31 Jul) is excluded.
  - NOT regenerated: the served PDF is the original Excel export (CreationDate = ModDate 29 Jul 15:05:57 CEST, Last-Modified 29 Jul 19:20:54 CEST, 8 pages incl. statistics). Holdings and statistics are therefore both first public on 29 Jul (R30). The HTML communique lists the same changes.
  - Stats as of 28 Jul: TBSP YTM 4.83% (4.56% on 25 Jun), mod dur 3.72, value 944.4bn; B1Y3Y 4.40% / 2.11; B1Y4Y 4.55% / 2.57.
  - Next change 31 Aug (announcement 27 Aug, GPWB calendar).
- BGK:
  - FPC sale 16 Jul (offer 14 Jul, part 1): 3,042.4m at 3,473.0m demand + 299.55m additional (FPC0229/0231/0332/0235).
  - FPC sale 30 Jul (offer 28 Jul -> R29; incl. new FPC0931): four series 2,684.5m at 4,192.5m + 490m additional.
  - New FPC0931 (PL0000500500, Sep 2031): GPW admission 20 Jul (trading not before 3 Aug).
- MPC:
  - Zarzecki (Bloomberg, first dated 15 Jul; PAP Biznes 16 Jul): hold to the turn of 2026/27, then hikes more likely; a 2026 cut premature.
  - June voting record (first dated Erste 16 Jul): Tyrowicz +100bp rejected.
  - Maslowska (PAP, 20 Jul morning): one cut likely next, probably in 2026. Tyrowicz (DGP 22 Jul): real rates stimulative. Kotecki (TOK FM 23 Jul): September declarations premature, rates near optimal.
  - No July minutes in the windows; MPC on summer break, next meeting early September.
- Data, actual vs consensus (PAP unless noted):
  - June CPI final 2.5% / -0.5% m/m (= flash; flash consensus 2.7%). Core 3.0% / +0.3% m/m (banks 2.9-3.0). HICP 3.0%.
  - Wages 5.9 vs 5.6; employment -0.9 (as expected); industry 7.6 vs 7.2; construction 5.2 vs 5.0; PPI 1.7 vs 1.6.
  - Retail 6.2 vs 5.1 (current 6.8 vs 6.0); M3 11.8 vs ~11.1 (bank calendars); unemployment 5.8 (as expected).
  - GUS price expectations 19.9 (20.2); BWUK -10.2, WWUK -7.3; GUS composite 96.5 (98.8); orders +11.7%; EC ESI 100.0.
  - July flash CPI due 31 Jul: Erste 2.8, Millennium 3.0, ING 3.1, Millennium-calendar consensus 3.2, Citi ~3.
- Fiscal and ratings:
  - CPN expired 30 Jun; Tusk (17 Jul): budget cannot fund cheap fuel forever; (27/29 Jul): regulated prices / price cap possible for the end of the holidays; ME: a fuel VAT cut.
  - Windfall tax sent to the Constitutional Tribunal by the President (24 Jul; ~4bn); ME's Wrochna: systemic tax possible.
  - PIT debate: Polska 2050 (threshold 140k), Kosiniak-Kamysz/Schetyna (60k tax-free amount this term); 2027 budget draft due end-August (PAP weekly 27 Jul).
  - Eurostat: Q1 GG debt 61.6% of GDP, SA deficit 5.9%. NIK (30 Jul): early fiscal correction needed. KPO ~95% contracted.
  - Ratings: no sovereign action. S&P midyear CEE report (28 Jul): Poland A-/stable, review 6 Nov, GDP 2.9%, deficit 6.9%, debt 65.2%. Fitch actions on Enea (28 Jul) and BOS (30 Jul) are corporate.
- Market path (PAP DS0436 afternoon quotes): 5.42 (14 Jul) -> 5.47 (15) -> 5.52 (16) -> 5.53 (17) -> 5.57 (20) -> 5.64 (21) -> 5.68 (22) -> 5.84 (23) -> 5.76 (24) -> 5.61 (27) -> 5.66 (28) -> 5.77 (29) -> 5.75 (30 Jul).
  - Pricing: PKO 20 Jul ~20% odds of a 2026 cut; PKO 22 Jul hold in 2026, 4.0% in 2027; Pekao 23 Jul 1.5 hikes in 12M; Erste (PAP 27 Jul) ~2 hikes in 12M; PKO 27 Jul +25bp 2026, +50bp 2027; ING 28 Jul FRA 12x15 -25bp on 27 Jul.

## Not used / outside the windows
- 31 Jul and later:
  - July flash CPI, the MoF August supply plan (gov.pl 31.07), 31 Jul dailies.
  - gov.pl list titles Aug-Sep, PKO listing titles Aug, GPWB listing items after 29 Jul (incl. a new index launch and the 27 Aug communique), strefainwestorow pages of Aug-Sep (seen while locating July pages).
  - MoF DB rows after 30 Jul (an August switch appeared in an unfiltered query).
- Part-1 / pre-window, context only:
  - July plan and Q3 plan (30 Jun); 10 Jul T-bill; 13 Jul offer for 15 Jul; 14 Jul BGK offer; 14 Jul ARP transfer (reconciliation only).
  - MPC 7-8 Jul, NBP July projection (CPI 2.9/2.7/2.2%), Glapinski 9 Jul (possible post-summer cut motion); Wnorowski/Kotecki 10 Jul; May C/A 14 Jul.
  - June GPWB portfolio (comparison base).

## Gaps
- Original times not found (upper bounds used):
  - Zarzecki Bloomberg interview (first dated PKO 15 Jul 07:51; probably 14 Jul -> alternative R15, possible duplicate with plfacts1).
  - June voting record (first dated Erste 16 Jul 08:29 / PKO 16 Jul; probably NBP 15 Jul -> alternative R16).
  - Polska 2050 PIT-threshold proposal (PKO 15 Jul; probably 14 Jul).
  - Maslowska interview (Millennium 20 Jul 08:33 says it appeared that morning; PAP item 10:49).
  - ARP 650m notice (gov.pl date 20.07 only; first timed mention Millennium 21 Jul 08:38 -> strict alternative R22).
- BGK per-series results (16/30 Jul) and the FPC0931 coupon not found (bgk.pl 403).
- No July MPC minutes by 30 Jul; nbp.pl blocked (no NBP primary documents; M3 time = NBP slot 14:00, first dated Skrot 17:01).
- No PAP/ESPI copy of the GPWB communique; publication time bounded 15:05-19:20 CEST 29 Jul.
- Listing incomplete (22 Jul 17:00 Skrot recovered by URL; 20 Jul 21:00 Skrot and 22 Jul pm FX/FI not found).
- No PAP consensus for core CPI or M3 (bank figures used). EC consumer inflation expectations (30 Jul: 19.9 from 20.2) equal the GUS figures of 22 Jul - probable PAP mix-up (as in May/June), flagged.
- PKO 22-23 Jul and PAP FX/FI 23 Jul 09:10 quote the 23 Jul offer as 7-13bn; the communique (Skrot 21 Jul, Millennium 22 Jul) and the DB say 9-13bn (used).
- Erste 20 Jul prints Friday's SPW rise as '13 pb' (PAP/Millennium: +1-2bp) - treated as a typo.
- MoF non-resident holdings and EU-funds data for June not seen in the windows.
