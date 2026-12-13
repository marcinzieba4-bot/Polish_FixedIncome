# PIT facts 15-29 Sep 2021 (report dates 16-30 Sep 2021) - working notes (agent plfacts2)
Output: facts_poland_2.json (schema of the 2026-09 facts_poland_2.json; the switch entry follows the 2026-09 facts_poland_1.json switch shape; gpwb holds TBSP.Index only, official stats null except n, month keys changes_vs_aug / aug_official_stats, unit_changes {aug, sep, diff}).
Builder: scripts/build.py (facts written by hand from the sources below; switch lines, GPWB units and the reconciliation computed from the 2021 master + the TBSP PDF). scripts/validate.py: 0 errors, 10 warnings (switch keys absent from the part-2 template but identical, in order, to the part-1 template switch; gpwb has 1 index instead of 8 - 2021 had TBSP.Index only).
Helpers: scripts/getlist.sh (strefainwestorow listing pages), listparse.py (-> work/index.json, 1,886 items 9 Sep-13 Oct), getart.sh + h2t.py (articles -> dl/art, dl/txt), skfocus.py (Skrot domestic sections -> work/skrot_focus.txt, de-duplicated work/skrot_new.txt).
Raw downloads: dl/list (pages 2950-3012), dl/art + dl/txt (371 PAP items 13-30 Sep), dl/isb (4 ISBnews pages), dl/res/santander (12 Codziennik/Tygodnik PDFs + text copied read-only from SP/agent_curves2/dl/erste).
Windows: R16=15 Sep, R17=16, R20=17-19, R21=20, R22=21, R23=22, R24=23, R27=24-26, R28=27, R29=28, R30=29 Sep.
Timestamps: PAP article <time> exact; PAP Skrot evening digests (18:05-18:30 labels) and next-morning digests (06:02) = upper bounds; Santander = upload stamp in the erste.pl URL (time2021MMDDhhmmss, local) - CreationDate is 30-60 min earlier; ISBnews (inwestycje.pl) = WordPress datePublished UTC -> CEST; GPWB = Last-Modified 17:31 (master) / CreationDate 13:52. CEST throughout.

## Access tips (8 Dec 2026)
- strefainwestorow listing `https://strefainwestorow.pl/wiadomosci?page=N` (~30 items/page, ~2.5 pages/day): 15 Sep = p2999-3003, 22 Sep = p2990, 28 Sep = p2980, 30 Sep ~p2975; p3012 = 9 Sep, p2950 = 13 Oct. Listing shows date only; time is on the article (`<time class="pr-1" datetime="HH:MM">`). Plain curl with a browser UA works; 12 parallel fetches OK (slow, ~3 min per 100 articles).
- PAP in 2021 publishes MoF/NBP items as headline articles (e.g. 'NBP odkupi na przetargu outright buy...', 'MF na przetargu zamiany 16 wrzesnia...'); switch results appear only in the Skrot 'BUDZET, DLUG' section.
- PAP 'Rentownosci obligacji wybranych panstw' EXISTS in 2021 (e.g. 23 Sep 07:06, 24 Sep 06:52, 27 Sep 07:06) - useful for agents curves/global.
- PAP FX/FI tables: 2Y DS1023, 5Y PS1026 (switched from DS0726 on 15 Sep), 10Y DS0432.
- inwestycje.pl (ISBnews): article pages carry "datePublished" (UTC). WordPress search (?s=) is noisy; the master's URLs were enough.
- Santander dailies: ids 163451-163598 (15-29 Sep) from SP/agent_curves2/dl/ids_all.tsv; 163592 (24 Sep 16:42) is the weekly 'Tygodnik ekonomiczny'.
- Not tried: gov.pl, nbp.pl, bgk.pl, gpwbenchmark.pl (GPWB data from the master and its local PDF).

## Key findings
- MoF supply: one operation - the 16 Sep switch (settl. 20 Sep). Offer first dated PAP 14 Sep 15:07 (part 1). Result first dated PAP Skrot 16 Sep 18:20 -> R17.
  - Sold 3,572.468m (communique; = DB 'AZ' rows): PS1026 1,447.779m @94.15 (1.448%), WZ1131 1,225.821m @99.96, WZ1126 735.791m @100.20, DS0432 163.077m @97.401 (2.023%), OK0724 0 (561.1m bids rejected). Demand 5,094.0m (cover 1.43).
  - Bought back 3,360.443m: DS1021 1,755.738m @100.551, PS0422 1,294.874m @101.337, OK0722 309.831m @99.998 (tendered 4,784.0m). Net +212.0m.
  - DB 'ZG' rows +3.130m (PS1026 1.844, WZ1126 0.918, WZ1131 0.297, DS0432 0.071) - outside the communique total but in the GPWB units; recorded as additional_sale / zg_rows_note.
  - MoF: 2022 gross needs ~6% prefinanced after the switch. Outstanding after (derived): DS1021 8,479.8m (Santander: ~8.5bn matures in October), PS0422 30,611.6m, OK0722 27,243.2m.
- PP0931: PLN 3bn floater sold at par only to the BFG (agreement 22 Sep, settl. 24 Sep); first dated PAP 23 Sep 16:16 -> R24. Non-marketable, context only.
- Q4/October plan NOT published by 29 Sep (expected 'this week' per the PAP weekly of 27 Sep; gov.pl/PAP date it 30 Sep - excluded).
- Fiscal: 2021 budget amendment adopted 21 Sep (deficit 40.38bn vs 82.3bn) -> R22; budget surplus 43.4bn after August (23 Sep) -> R24; 2022 budget bill 28 Sep (deficit max 30.9bn, GG 2.8%, debt 56.6%) and debt strategy 2022-25 (PDP 43.8% in 2022) -> R29; Skuza: tax revenue up to +55.7bn (29 Sep) -> R30. ST debt end-Aug 1,135.6bn (20 Sep) -> R21. FX accounts EUR 9.78bn (15 Sep) -> R16.
- NBP: outright buy 15 Sep - announced 09:54 (up to 10bn, 8 series), result 1,830m at 3,243.9m demand (PS1024 45, DS0725 365, PS1026 20, FPC0328 1,100, FPC0630 300) -> R16. Cumulative 141.25bn. No other purchase in the windows; the October plan is 30 Sep (excluded).
- BGK: offer 20 Sep 15:06 (FPC0725/FPC0328/FPC0631, >=1bn) -> R21; result 22 Sep 15:06: 661.255m at 749.255m demand (FPC0725 260.655m 1.595%, FPC0328 213m 2.243%, FPC0631 187.6m) -> R23; additional ~32m (Santander 23 Sep) - split unknown. FPC0733 700m off-auction sale 27 Sep 14:08 -> R28.
- GPWB TBSP.Index communique 28 Sep (-> R29; effective 30 Sep close; holdings as of 27 Sep): PS0422 leaves (16 bonds); PS1026 +2,956,113 to 29,792,478; OK0722 -1,307,831 to 27,243,284. Reconciles exactly with the 2 Sep + 16 Sep switches (incl. ZG 1.844m). Weights parsed from the PDF (sum 100%).
- MPC: Kropiwnicki 16 Sep (small hike possible after the November projection), Lon 16 Sep (hold into 2022) and 24 Sep (against quick strong hikes), Gatnar 20 Sep (signalling 15bp), Zubelewicz 20 Sep via Santander 21 Sep (decisive hike needed, not soon, not 6 Oct), Kochalski 23 Sep (moment not yet), Hardt 24 Sep (higher November path, +15bp). Extra non-decision meeting 28 Sep announced 24 Sep 09:12; minutes due 30 Sep (outside). NBP 2022 guidelines 24 Sep. Next decision meeting 6 Oct.
- Data vs PAP consensus: CPI 5.5 (flash 5.4); core 3.9 (3.9-4.0); wages 9.5 vs 8.8; employment 0.9 vs 1.1; industry 13.2 vs 13.8; PPI 9.5 vs 9.2; construction 10.2 vs 7.9; retail 5.4 vs 5.5; M3 9.1 vs 9.2; unemployment 5.8 = 5.8; BWUK -13.0; GUS price expectations 34.3 (32.6); composite 103.2; ESI 105.1; EC inflation expectations 52.8.
- Pricing commentary: PKO 16 Sep (2Y to 0.6%, 10Y ~2.0%, flattening); Santander 16 Sep ('hike topic closed', FRA 9x12 +7bp on core); bank report 29 Sep 09:31: market prices reference ~0.5% at the turn of 2021/22 and 1.50% by end-2022 - seen as excessive. Forecasters: Fitch +15bp by end-2021 then 2x25bp; Goldman first hike 1Q22; S&P early 2022.
- Ratings: no action. Fitch forecast round 16 Sep; S&P forecast round 27/28 Sep; scheduled reviews S&P Fri 1 Oct, Moody's 29 Oct (PAP 16 Sep). Ratings then: Moody's A2, Fitch/S&P A-, all stable.
- Market path (PAP afternoon, DS0432 10Y): 1.96 (15 Sep) -> 2.02 (16) -> 2.04 (17) -> 2.00 (20) -> 1.95 (21) -> 1.97 (22) -> 2.02 (23) -> 2.04 (24) -> 2.08 (27) -> 2.13 (28) -> 2.12 (29). PS1026 1.42 -> 1.50; DS1023 0.49 -> 0.61.
- Politics affecting PLN/SPW: ECJ Turow fine EUR 0.5m/day (20 Sep); Constitutional Tribunal EU-law-primacy case adjourned 22 Sep to 30 Sep; KPO still not approved.

## Not used / outside the windows
- 30 Sep and later: MPC minutes (30 Sep 14:02), MoF Q4/October plan (30 Sep 15:06), NBP October purchase plan (30 Sep 16:10), MoF non-resident holdings, Santander 30 Sep, BGK October calendar, listing pages of Oct 2021.
- Part 1 / pre-window, context only: September plan (31 Aug), 2 Sep switch (comparison and reconciliation), 16 Sep switch offer (14 Sep), MPC 7-8 Sep, BGK 8 Sep auction, PAP weekly 13 Sep (consensus only).

## Gaps / flags
- MPC minutes of the 8 Sep meeting fall on 30 Sep - none in these windows. No communique on the 28 Sep non-decision meeting found by 29 Sep.
- 16 Sep switch: MoF communique time not retrieved; first dated Skrot 18:20 (upper bound).
- BGK 22 Sep additional sale ~32m: per-series split not found.
- Zubelewicz 20 Sep: original source not found; dated by Santander 21 Sep.
- Budget-amendment legislative-list item: only in the 06:02 morning Skrot of 21 Sep (digest of 20 Sep) -> placed R22 (same window as the adoption).
- No comments from Glapinski, Ancyparowicz, Sura, Zyzynski found. Kotecki and Dabrowski (named in the task) were not MPC members in Sep 2021.
- MoF end-August financing status (master, ~80%) has no established publication date - not used.
- GPWB HTTP Last-Modified/ETag taken from the master notes, not re-fetched.
- New topic value 'NBP' used in facts for asset-purchase operations (not in the 2026 topic set).
