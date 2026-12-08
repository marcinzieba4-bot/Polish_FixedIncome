# PIT facts 15-30 Mar 2021 (report dates 16-31 Mar) - working notes (agent plfacts2)

Output: `facts.json` in the 2026-11 `facts_poland_2.json` schema (keys mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta) plus the EXTRA key `nbp_purchases`.
Month-relative keys renamed: changes_vs_oct -> changes_vs_feb, oct_official_stats -> feb_official_stats, oct_reference -> feb_reference; unit_changes {feb, mar, diff}.
- `gpwb.indices` holds only TBSP.Index: the GPWB sub-indices (B1Y3Y ... BWZ) did not exist in 2021, so they are dropped by design. The 2021 communiques have no statistics, so official_stats is all null except n.
- `wz_coupons` uses the "no notice" shape from the Aug 2026 template.
- New mof_ops type `non_market_transfer` (the OH0423 OB transfer), flagged non-market.

Builder: scripts/build.py (+ facts_data.py = the facts list, common.py = windows/URL helpers).
- Validator: scripts/validate.py against the 2026-11 template (and the 2026-08 wz no-notice shape).
- Result: 0 errors, 22 warnings (all null-where-template-has-value: NC splits/avg prices not retrieved, BGK results post-window, GPWB 2021 stats null, pdf Creator/etag; plus the new op type and TBSP-only indices).
- Negative test (wrong type, missing key, extra key, wrong unit type) gives 4 errors.
- build.py asserts the GPWB unit reconciliation with the MoF DB.
Helpers: fetch_list.sh, listparse.py, fetch_art.sh, art2txt.py, dig.py (per-day digest), sk.py (Skrot filter), show.py.

## Sources and access (8 Dec 2026)
- PAP Biznes mirror strefainwestorow.pl:
  - Listing `?page=N` (~30 items/page). March 2021: 15 Mar = p3344-3345; 16-17 Mar ~p3336-3343; 18 Mar p3334-3335; 19-21 Mar p3332-3334; 22 Mar p3330-3332; 23 Mar p3325-3329; 24 Mar p3323-3325; 25 Mar p3320-3323; 26-28 Mar p3317-3319; 29 Mar p3315-3317; 30 Mar ~p3310-3314; 31 Mar p3308-3310.
  - 1,013 items dated 15-30 Mar. 220 relevant ones fetched (dl/art -> dl/txt; work/sel.json is the index), plus ~400 others from a first pass.
  - The site throttles under parallel load: 3-4 parallel curls, retries needed.
  - IMPORTANT: in 2021 the mirror carries NO MoF auction offer/result items and no BGK offer items. MoF/BGK operations were dated via ISBnews republished on Forsal and inwestycje.pl (JSON-LD datePublished; inwestycje stamps are UTC, converted) and via the PAP Skrot digests.
- Erste/Santander Codziennik archive: www.erste.pl/serwis-ekonomiczny/codziennik/archiwum (one 5MB page, group "03-2021"). 13 PDFs for 15-30 Mar in dl/erste; times from pdfinfo -isodates (+01 CET, +02 from 29 Mar). The 31 Mar 09:28 daily is post-cut-off and not used.
- gov.pl komunikaty-dlug page 36 (size=10) holds the 15.03 entries (FX accounts, OH0423) and the 31.03 entries (Q2 plan, April plan). Q2 plan PDF headers checked: dl/gov.
- GPWB TBSP communique 29 Mar: taken from the master (index_portfolios_2021-03-31.json, research/index_pdf PDF; weights parsed from the PDF here).
- Not usable: nbp.pl (bot wall, incl. the outright PDFs); PKO daily archive (2021 too deep in the offsets); Millennium daily URLs (404 for 2021).

## Key findings
- MoF sale 25 Mar (settlement 29 Mar):
  - Offer 4-6bn of OK0423/PS1026/WZ1126/DS1030/WZ1131 (the plan said 3-6bn). Released Tuesday 23 Mar per PAP 25 Mar 09:50, time unknown, so it goes to R 24 Mar with a 23:59 placeholder. The first timed mention is Erste 24 Mar 08:52 (conservative alternative: R 25 Mar).
  - Results (Forsal/ISBnews 12:43 -> R 26 Mar): 5,999.862m sold at 11,841.057m demand (cover 1.97).
    - DS1030 2,649.95m at 97.87 (1.489%); PS1026 2,038.712m at 96.613 (0.875%); WZ1131 685.2m at 100.40; WZ1126 431m at 100.889; OK0423 195m at 99.914 (0.041%).
  - Additional sale 907m (DS1030 626m, PS1026 281m; offer 908m per the MoF DB), first dated Forsal 14:53. That Forsal page is a composite article (flag).
  - MoF: ~58% of 2021 needs financed after the sale. The ISBnews and MoF DB figures match exactly.
- OB transfer: OH0423 650m on 15 Mar to public media, assimilated into OK0423 on 24 Mar (PAP 15:38 -> R 16 Mar). It is NON-MARKET: not an auction.
- Q2 2021 / April plans were NOT published by 30 Mar. The gov.pl pages are dated 31.03 and PAP has them 31 Mar 15:18.
  - Flag: the Q2 PDF was created 30 Mar 08:56 CEST and its file Last-Modified is 30 Mar 12:32 CEST (uploaded early), but no in-window publication or mention was found, so it is treated as post-window.
- NBP: the only March purchase was the outright buy of 17 Mar: 3,749.82m bought of 5,082.82m demand (offer max 10bn, up to 8 lines).
  - Lines bought: PS0424 135, PS0425 460, DS0726 75, DS0727 70.5, WS0428 282.8, DS1029 354, DS1030 841.6, FPC0328 1,530.92 (1.82%).
  - Settlement amount 3,844.94m. PAP 14:56 -> R 18 Mar.
  - It was read as a signal against rising yields. Market participants (29 Mar) discuss weekly or OTC purchases.
- BGK: 31 Mar FPC auction offer published 29 Mar 15:56 CEST (inwestycje; PAP Skrot 18:22) -> R 30 Mar: FPC0328/FPC0733/FPC1140, minimum 1bn, settlement 2 Apr. Results are post-window.
- PFR: PFR0330, PFR0927, PFR092027, PFR0827 and PFR0330B were admitted to Catalyst ASO (18 Mar), first listing 23 Mar (set 19 Mar). PFR 1bn loan to PGG (30 Mar). Shields extended into April.
- GPWB TBSP.Index change effective 31 Mar (communique 29 Mar; PDF 12:10, Last-Modified 18:06 CEST -> R 30 Mar):
  - DS1021 leaves and 16 bonds remain. DS1030 +5,286,529 and OK0423 +9,857,583 units.
  - Units reconcile exactly with the MoF DB, including the 25 Mar sale settling on 29 Mar, despite the 'as of 26 Mar' label.
  - The OK0423 change also includes the 17 Feb and 22 Feb OB transfers, which were absent from the February portfolio.
- WZ coupons: no notice in March (confirmed on gov.pl). May/Nov lines 0.25% (from 25 Nov 2020); Jan/Jul lines 0.25% (from 25 Jan 2021).
- CHF / Supreme Court:
  - The Civil Chamber sitting was moved from 25 Mar to 13 Apr (PAP 17 Mar 17:10; DGP hinted at it on 17 Mar).
  - CJEU C-19/20 ruling set for 29 Apr (26 Mar). Ombudsman (RPO) complaint 18 Mar.
  - KSF-M: higher FX-mortgage legal risk (19 Mar). mBank: conversion would cost ~5.5bn (24 Mar).
  - Fitch: RWN on mBank and Millennium (16 Mar).
- COVID:
  - Nationwide lockdown 20 Mar-9 Apr (announced 17 Mar 15:25).
  - Extra restrictions 27 Mar-9 Apr (DIY/furniture stores, salons, nurseries; announced 25 Mar).
  - Restrictions may last beyond 9 Apr (30 Mar). Population vaccination from 12 Apr.
- KPO / EU:
  - The Left wants a parliamentary procedure (16 Mar). Buda: first funds this year (19 Mar). Opposition: KPO must not be an 'electoral fund' (25 Mar).
  - Ziobro: halt ratification of the own-resources decision (27 Mar).
  - The PM's Constitutional Tribunal motion on primacy over EU law (29 Mar).
  - SURE: +EUR 1.4bn (6.7bn of 11.2bn; 30 Mar).
- Ratings:
  - Fitch affirmed A-/stable on Fri 19 Mar evening, scheduled review (first PAP: weekend Skrot 21 Mar) -> R 22 Mar.
  - Fitch GDP report 17 Mar (expects 20bp of hikes in 2022). JCR affirmed A/A+ stable (29 Mar).
  - Moody's report 29 Mar (GDP 4.0%). S&P review scheduled for Fri 2 Apr (Erste 26 and 29 Mar).
- MPC:
  - Glapinski (Sieci 15 Mar: second term, rate change chances ~0; DGP 23 Mar: no consent to sharp FX or yield moves).
  - Hardt (17 Mar: long-end tools, CPI may top 4%). Gatnar (18 Mar: low rates for long, maybe 0.5%; 26 Mar: CPI ~4% in 2H21).
  - Lon (15, 18, 22, 29 Mar). No minutes or voting records in the windows.
- Data, actual vs PAP consensus:

  | Release | Actual | Consensus |
  |---|---|---|
  | CPI (February) | 2.4% | 2.5% |
  | Core | 3.7% | |
  | Wages | 4.5% | 4.9% |
  | Employment | -1.7% | -1.9% |
  | Industry | 2.7% | 4.5% |
  | PPI | 2.0% | 1.3% |
  | Construction | -16.9% | -9.5% |
  | Retail (constant prices) | -3.1% | -2.5% |
  | M3 | 16.3% | |
  | Unemployment | 6.5% | |
  | GUS consumer BWUK | -23.0 | |
  | EC ESI | 90.3 | |
  | EC inflation expectations | 53.1 | |
  | Budget after February | surplus 876.3m | |
  | State Treasury debt | 1,122.2bn | |

  March CPI flash consensus 2.8% (due 31 Mar).
- Market path (Erste closes):
  - 10Y POLGB: 1.56% (12 Mar), 1.51% (15-16 Mar), 1.49% (17 Mar), 1.53% (18 Mar), 1.51% (19 Mar), ~1.49% (22 Mar), 1.50% (23 Mar), 1.51% (24 Mar), 1.48% (25-26 Mar), higher on 29 Mar.
  - EUR/PLN: 4.58 to ~4.67 (12-year high).
  - 10Y ASW -0.26% (18 Mar).

## Not used / outside the windows
- 31 Mar and later: Q2 2021 and April plans and the Skuza comment, BGK 31 Mar results and April calendar, March CPI flash, Erste 31 Mar, April MPC, minutes of the 3 Mar meeting (published after the windows), later MoF DB rows and coupon notices.
- Part 1 (context only): March plan, 4 Mar switch, Informacja 8 Mar, MPC 3 Mar and the projection, NBP 11 Mar communique, BGK 10 Mar auction, February OB transfers.

## Gaps
- Exact time of the MoF 25 Mar offer release, and the MoF result communique times (ISBnews upper bounds used).
- Non-competitive split and average prices of the 25 Mar sale.
- NBP purchase announcement time and settlement date (nbp.pl blocked).
- Glapinski's Sieci interview: Sieci excerpts may have been online on 14 Mar (part-1 window); the first PAP mention is Skrot 15 Mar 18:16.
- PKO and Millennium dailies were not retrieved.
- MoF budget PDF not retrieved; only the minister's surplus figure (Skrot upper bound).
- The 23 Mar evening Skrot is absent from the mirror.
