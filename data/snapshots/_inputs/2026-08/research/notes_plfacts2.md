# PIT facts 14-30 Aug 2026 (report dates 17-31 Aug) - working notes
Output: facts.json (keys mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta; schema of the July facts_poland_2.json, month-relative keys renamed jun->jul, e.g. changes_vs_jul, jul_official_stats, jul_reference; unit_changes {jul, aug, diff}) and index_portfolios_2026-08-31.json (schema of index_portfolios_2026-07-31.json; changes_vs_2026-07-31).
Builder: scripts/build.py (= build_head + build_facts + build_tail + build_end; + build_ops.py for the MoF DB rows, recon.py for the GPWB reconciliation). Helpers: listparse.py, rd.py, h2t.py, skrot.py + skfocus.py (Skrot -> work/skrot_pl.txt, deduped work/skrot_focus.txt), fxshow.py (FX/FI bodies + quote table), clean.py/pko2.py (daily PDFs), oh_rows.py (MoF DB -> work/oh_aug.json, trade dates 29 Jul-30 Aug), gpwb_parse_jun.py (-> work/gpwb_parsed.json; works unchanged incl. B3Y), govlist.py, gpwblist.py, validate.py (vs the July templates: 0 errors, 2 warnings - new op type budget_2027_draft, extra index GPWB-B3Y).
Raw downloads:
- dl/list (listing p178-214), dl/art + dl/txt (702 PAP items dated 14-30 Aug), dl/index_all.json, dl/art_index.json.
- dl/gov (komunikaty-dlug p1-3, August plan page, July FX-account page 17.08, MoF Fitch communique 21.08), dl/db (OH.xlsm, BS.xls + headers, hurtowe page).
- dl/gpwb (Portfele_obligacji_2026_08_27.pdf + pdf.hdr, Portfel_GPWB-B3Y_2026_08_03.pdf + b3y.hdr, communique pages c2932/c2915, calendar kal.html, listing pages list0-list_50).
- dl/res/{pko (item pages + PDFs, 17-28 Aug; no daily on 14 Aug), mil (11 dailies), erste (11 PDFs; ids from agent_aug_curves2/dl/ids.tsv)}.
Windows: R17=14-16 Aug, R18=17, R19=18, R20=19, R21=20, R24=21-23, R25=24, R26=25, R27=26, R28=27, R31=28-30 Aug.
Timestamps: PAP article times exact. PAP Skrot 17:0x/21:xx and weekend digests = upper bound. Erste/Millennium/PKO PDF CreationDate (pdfinfo -isodates shows +02, i.e. local) = upper bound. gov.pl = date only (time 00:00). GPWB = Last-Modified upper bound, CreationDate lower bound. CEST throughout.

## Access tips (7 Dec 2026)
- strefainwestorow listing `https://strefainwestorow.pl/wiadomosci?page=N` (~30 items/page in August):
  - 14 Aug = p206-208; 17 Aug = p204-206; 18 Aug = p202-204; 19 Aug = p200-202; 20 Aug = p198-200; 21 Aug = p196-198.
  - 24 Aug = p193-195; 25 Aug = p191-193; 26 Aug = p189-191; 27 Aug = p187-189; 28 Aug = p185-187; 31 Aug starts p185.
  - Weekends: 15/16 Aug, 22/23 Aug, 29/30 Aug only 1-2 items each (weekend Skrot 16 Aug 20:20, 23 Aug 20:04, 30 Aug 20:50).
  - Plain curl with xargs -P 16 worked; a few listing pages came back empty on the first try (re-fetch). All 25 Skrot digests present; the 26 Aug ones are titled 'sroda, 24 sierpnia' (PAP typo, URL date 20260826).
- PAP feed: again no auction headline articles. 19 Aug result only in PAP FX/FI 16:47 (not in the Skrot); 26 Aug result in 'Stopien sfinansowania ... 75 proc.' (15:23) and Skrot 17:06. No PAP item on the Fitch decision (21 Aug evening) in the listing; guessed slugs 404.
- MoF: `gov.pl/web/finanse/komunikaty-dlug?page=2&size=10` holds the in-window entry 17.08 (July FX account) plus the 31.07 August plan (part 1). The September plan is dated 31.08 (outside, not used).
  - MoF Fitch communique: `gov.pl/web/finance/fitch-rating-agency-affirmed-polands-credit-rating12` (dated 21.08.2026; found via web search, fetched directly).
- MoF DB: same attachments d12c559c (Last-Modified 25 Nov 2026) and 31ac439a (18 Nov); the second needs retries (first try returned only the proxy header).
  - Both sales match PAP totals exactly. SD PodazMin = additional-sale offer: 1,446m (19 Aug), 1,892m (26 Aug).
  - 12 Aug switch (part 1): AZ sold/bought-back rows plus 'ZG' rows with small sold amounts (0.111-1.796m) - the GPWB units include the ZG amounts, so they are real issuance.
  - No OB (ARP) rows in Aug; T-bill DB: last row 10 Jul.
- PKO: listing `centrumanaliz.pkobp.pl/aktualnosci?offset=65-80` covers 10 Aug-1 Sep (date in `publication-tile-date`). The cdn-netpr PDFs work (HTTP 200); CreationDate used. No PKO daily on 14 Aug (bridge day).
- Millennium `daily2608DD`: all 11 days exist. Key sentences grep well after clean.py.
- Erste ids/timestamps from agent_aug_curves2/dl/ids.tsv: 169669 (14 Aug) ... 169691 (28 Aug); PDFs re-downloaded here.
- GPWB:
  - Calendar `gpwbenchmark.pl/kalendarium-indeksow` (browser UA + Accept; retry on empty reply): 27 Aug announcement, 31 Aug change; next 28 Sep / 30 Sep.
  - PDF `Portfele_obligacji_2026_08_27.pdf` (no trailing underscore); _24/_25/_26/_28 and underscore variants 404.
  - Listing `komunikaty-i-uchwaly-gpw?ph_main1_offset=40` shows cmn_id=2932 (27 sierpnia) and cmn_id=2915 (03 sierpnia, GPWB-B3Y launch). The pages need the listing cookies, a Referer AND the exact `&title=` parameter (otherwise 9 bytes).
  - B3Y launch PDF `Portfel_GPWB-B3Y_2026_08_03.pdf` (as of 28 Jul, effective 17 Aug; 1 page, holdings only).
- Blocked: bgk.pl (HTTP 403). nbp.pl not tried (Imperva in June/July).
- WARNING: one web search (to date the Fitch action) returned post-window snippets (a November S&P outlook change, older Fitch actions). Only the 21 Aug date and the MoF 21.08 communique were used.

## Key findings
- MoF supply in the windows: two sales, no switch, buyback or T-bill in the windows (12 Aug switch = part 1). Lines from the MoF DB, confirmed by PAP.
  - 19 Aug (plan 7-12bn = offer; offer first dated Skrot 17 Aug 17:01 -> R18): 12,000m sold (top of range) at 16,425m demand (cover 1.37); additional 1,416m (offer 1,446m).
    - NZ0331 5,190m @94.395; PS0731 4,810m @94.35 (5.329%); OK0129 849m @89.51 (4.660%); DS0436 625m @95.10 (5.920%); DS1033 521m @102.25 (5.602%); NZ0936 5m.
    - Additional: PS0731 755, DS0436 372, NZ0331 232, OK0129 57. Result first dated PAP FX/FI 19 Aug 16:47 -> R20.
  - 26 Aug (plan 7-12bn; offer 8-12bn): 12,000m at 19,347.1m demand (cover 1.61); additional 1,255.8m (offer 1,892m).
    - New PS1031 3,915m @97.521 (5.305%); NZ0331 4,079m; DS0436 1,959m @95.70 (5.835%); OK0129 1,261m @89.84 (4.539%); IZ0831 776m @96.40 (real 2.525%); NZ0936 10m.
    - Additional: PS1031 505.8, DS0436 350, NZ0331 259.1, OK0129 77.9, IZ0831 63.
    - Offer: communique slot Mon 24 Aug 15:00 (PAP weekly) but NO 24-25 Aug source carries it; first dated mention PKO 26 Aug 07:40 -> R27 (same window as the result). PAP FX/FI 25 Aug 16:50 (BNP TFI) only said PS1031 would be placed.
  - Financing of 2026 needs (per budget law): 73% (Skrot 19 Aug) -> ~75% (PAP 26 Aug 15:23). On 28 Aug MoF cut 2026 gross needs to <600bn (law 688bn), net 320bn (law 422.9bn).
  - August plan (31 Jul, background): sales 19/26 Aug at 7-12bn each, switch 12 Aug (buybacks PS1026, WZ1126, OK0127, PS0527, DS0727), no T-bills. September plan dated 31.08 - outside.
- New series PS1031 (PL0000119426, 4.75%, 25 Oct 2031; Letter of Issue 81/2026 of 7 Aug): first in-window mention 25 Aug 16:50 (R26); first sale 26 Aug; GPW admission (resolution 1255/2026, 27 Aug 17:45), trading from 31 Aug; last trading day 21 Oct 2031.
- MoF other items:
  - Budget deficit after July 141,063.3m (51.9% of 271.7bn); VAT +2% YTD, CIT +28.9%; PKO/Erste: 12M deficit 6.4% of GDP, flattered by no PFR/BGK redemptions this year.
  - FX on accounts EUR 17.9bn end-July (23.2bn end-June). State Treasury debt 2,213.1bn (+1.0% m/m; PAP 21 Aug 05:58 -> R24).
  - EU funds July EUR 656m; retail coupons unchanged for September (25 Aug); MoF analysing an NBP-reference-rate option for mortgages, asked ECB/NBP (21/24 Aug).
- Fiscal: tax package 19 Aug (PIT threshold 130k + 24% band to 150k; CIT 22% for revenue >EUR 50m; solidarity levy 5%; flat-rate limit EUR 250k) - budget-neutral; Tusk: GG deficit capped 'around 7%'; tax-free amount unrealistic 2027-28. CIT 30% for big energy/fuel firms in 2027 (20 Aug). OSR: +2.6bn net 2027.
  - 2027 budget draft adopted 28 Aug (R31): deficit 282.6bn; GG 7.1% of GDP in 2027 and 2026 (law 6.8%); gross needs 565bn; net 317bn; debt service 107bn; GDP 3.0%, CPI 2.8%; defence 198bn.
  - Fuel: CPN partially restored 17-31 Aug (decided 13 Aug, part 1); Citi expected extension; Motyka (29 Aug): no extension. Poland among six EU states seeking an EU oil windfall tax (22 Aug).
- Ratings: Fitch affirmed A-/F1, Outlook Negative on 21 Aug (MoF communique 21.08; R24): deficit 6.9%/6.7%/6.1% (2026-28), debt 72.7% by 2028, GDP 3.3%/2.9%. Erste (17 Aug): Moody's review in about a month is the bigger risk. S&P DJI reclassification to developed (Sep 2027) - not a rating.
- MPC: July voting record (Tyrowicz +100bp rejected; first dated 21 Aug -> R24); Kotecki (TOK FM 24 Aug): no inflation pressure, spending-led consolidation; non-decision meeting 25 Aug (no communique); July minutes 27 Aug 14:03 (R28): hold justified, one view rates too low. Next decision 9 Sep; banks expect a hold.
- Data, actual vs consensus (PAP unless noted):
  - Core CPI July 3.1% (Erste est. 3.1). HICP 3.1%. Consumer confidence BWUK -11.3, WWUK -7.6; GUS price expectations 22.9 (19.9).
  - Wages 6.8 vs 6.2; employment -0.8 vs -0.9; industry 5.1 vs 4.5; construction -2.4 vs 4.2; PPI 2.8 vs 2.1.
  - Retail 3.9 vs 4.2 (current 5.3 vs 5.1); M3 11.3 vs 11.6-11.7 (bank-cited); unemployment 5.8 (MRPiPS est. 5.9); LFS Q2 3.2%; orders +10.6%; GUS composite 97.2; ESI 99.6.
  - Q2 GDP flash (3.8%) and final July CPI (3.0%) were 13 Aug - part 1.
- GPWB communique (published 27 Aug -> R28; effective after the 31 Aug session; holdings and stats as of 26 Aug):
  - No entries or exits in any index; TBSP 19 bonds; new GPWB-B3Y (11 bonds) included in the file.
  - Unit changes reconcile exactly with MoF operations with trade dates 29 Jul-19 Aug (29 Jul sale incl. additional, 12 Aug switch incl. ZG rows and the DS0727/PS0527 buybacks, 19 Aug sale incl. additional); the 26 Aug sale (settles 28 Aug) and PS1031 are excluded. scripts/recon.py: ALL OK.
  - NOT regenerated: served PDF CreationDate = ModDate 27 Aug 16:49:49 CEST, Last-Modified 27 Aug 18:24:45 CEST, 9 pages incl. statistics -> holdings and statistics both first public 27 Aug (R28). HTML communique lists the same changes.
  - Stats: TBSP YTM 4.91% (4.83% on 28 Jul), mod dur 3.67, value 962.3bn; B1Y3Y 4.37% / 2.04; B1Y4Y 4.56% / 2.49; B3Y 5.26% / 4.64.
- BGK: FPC tender 20 Aug (offer Skrot 18 Aug -> R19): 3 series 1,482m at 2,568m demand + 261m additional (2 series); split not found. FPC 2026 issuance plan raised to 49.5bn (24 Aug).
- Market path (PAP DS0436 afternoon quotes): 5.82 (14 Aug) -> n/a (17; am 5.81) -> 5.91 (18) -> 5.89 (19) -> 5.92 (20) -> 5.91 (21) -> 5.91 (24) -> 5.84 (25) -> 5.85 (26) -> 5.92 (27) -> 5.95 (28 Aug 15:17).

## Not used / outside the windows
- 31 Aug and later: MoF September plan (gov.pl 31.08), August flash CPI, dailies of 31 Aug+ (PKO 31 Aug title seen), gov.pl titles Sep-Dec, GPWB listing items after 27 Aug, strefainwestorow pages of 31 Aug-22 Sep (seen while locating pages).
- MoF DB rows after 30 Aug not extracted.
- Part 1 / pre-window, context only: August plan (31 Jul), 12 Aug switch (reconciliation only), 13 Aug GDP flash/final CPI/C-A and the fuel-VAT decision, GPWB-B3Y launch communique (3 Aug, comparison base), July GPWB portfolio (comparison base), July MPC decision.

## Gaps
- 26 Aug offer: communique (24 Aug 15:00 slot) not found in any 24-25 Aug source; placed at first dated mention (R27, alternative R26).
- Fitch: release time not retrieved; MoF communique date only (21.08); no PAP item 21-23 Aug -> placed R24.
- July voting record dated by first mention (PKO/Erste 21 Aug; NBP probably 20 Aug -> alternative R21).
- ST debt PAP 21 Aug 05:58 (MoF release possibly 20 Aug evening -> alternative R21).
- BGK per-series FPC results not found (bgk.pl 403); the 13 Aug FPC tender is part 1.
- No PAP consensus for core CPI or M3; EC consumer inflation expectations (28 Aug, 22.9 from 19.9) equal the GUS figures of 19 Aug - probable PAP mix-up (as in May-July), flagged.
- Rada Fiskalna meeting of 26 Aug: no output in the feed. 2027 budget leak (282.6bn) first dated Erste 28 Aug 08:43 - same window as the adoption.
- PAP weekly says the 26 Aug auction was at 11:30, Millennium 25 Aug says 11:00.
