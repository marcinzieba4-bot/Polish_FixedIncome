# PIT facts 16-30 May 2022 (report dates 17-31 May) - working notes (agent plfacts2)
Output: `facts.json` in the schema of 2021-12/research/facts_poland_2.json (keys mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta). Month-relative keys renamed nov->apr: `changes_vs_apr`, `apr_reference`; unit_changes `{apr, may, diff}`. 118 facts, 11 digests (R 17 May ... 31 May), 12 mof_ops, 9 mpc, 20 data rows.
Builder: `scripts/build.py` + `scripts/build_part2.py` (digest/mpc/data/meta), `scripts/facts_data.py` (facts list; original of the stopped run kept as facts_data.orig.py), `scripts/common.py` (windows, source lookup in work/srcmap.json). Parsers: parse_si.py (PAP), parse_isb.py (ISBnews). Validator `scripts/validate.py` vs the Dec template (top-level order, element key sets, value types, gpwb/meta keys; mof_ops also against the Dec part-1 shapes): **0 errors, 2 warnings** (the two renamed month keys). Deviations by construction: the 26 May `sale` record uses the part-1 `switch` shape (buy-back fields null/empty) and its lines carry an extra `outstanding_after_mn (A7 MoF, incl. additional sale)`; new mof_ops types `sale_offer`, `foreign_issue`, `bond_debt_after_auction`, `retail_bonds`, `eu_funds` in the standard op shape; `data.consensus` null where none exists.
This run finished a stopped run (same folder): all downloads reused (dl/), nothing refetched.
Windows (CEST): R17=16 May, R18=17, R19=18, R20=19, R23=20-22, R24=23, R25=24, R26=25, R27=26, R30=27-29, R31=30 May.

## Sources and access (10 Dec 2026)
- PAP Biznes on strefainwestorow.pl: listing pages p2549-p2592 (dl/list), 133 articles (dl/art -> work/si_art.json) with exact `datetime`. DZIEN NA FX/FI morning/afternoon tables: EUR/PLN, USD/PLN and **PS0424 / PS0527 / DS0432** (PAP 2Y/5Y/10Y in 2022). Skrot digests 18:22-18:52 and 06:0x repeats; TYDZIEN W KRAJU 16 and 30 May. Feed is partial (~45-75 PAP items/day).
- ISBnews on inwestycje.pl: 102 articles (dl/isb -> work/isb_art.json). Page `datePublished` is UTC (+00:00); +2h = the WordPress local post time = what part 1 read from the REST `date` (Warsaw). GUS 10:00 releases appear 10:17-10:40 local. Upper bounds.
- Santander Bank Polska daily (Codziennik), archived at erste.pl, ids 164233 (16 May) ... 164273 (30 May) (dl/san); publication = file-server stamp from the archive link (08:55-09:57), PDF CreationDate (+02'00') 08:11-09:40 noted. 31 May issue (164276) downloaded, not used.
- MoF: 26 May offer/results/additional-sale PDFs (PAP attachments; CreationDate 24 May 12:55, 26 May 11:18 and 14:18 CEST); gov.pl WZ notice 25.05-25.11.2022 (page 20.05.2022, PDF 20 May 11:11 CEST); gov.pl June plan page (31.05.2022) + PDF (CreationDate 30 May 14:41) - used only to date it.
- GPW Benchmark: communique pages cmn 1787 (27 Apr), 1800 (27 May), 1832 (28 Jun, not used) fetched with listing cookies; Portfel_TBSP.Index_2022_05_27.pdf (CreationDate 13:51:17 CEST, Last-Modified 17:28:56 CEST) and _2022_04_27.pdf.
- Other: se.pl / rp.pl (24 May budget surplus, PAP-sourced). MPC minutes PDFs (April: created 6 May; May: created 10 Jun -> post-window).
- 2022-master (read only) for cross-checks: mof_operations_master (12 May ZG rows, 17 May OB, 26 May AS/SD rows - all agree), floaters_master (6.68%), index_portfolios_2022-05-31 (agrees), quasi_master (BGK 16/18 May events agree), supply_plans (June plan dated 31 May 16:40; financing % after May only with the June plan).

## Key findings
- **Core CPI April 7.7%** (16 May 14:00, PAP 14:03 -> R17) vs 7.4-7.5% consensus. **Q1 GDP flash 8.5%** y/y (17 May 10:00 -> R18) vs 8.1%. April data 20 May (R23): industry 13.0% (15.5%), PPI 23.3% (20.7%), wages 14.1% (12.6%), employment 2.8%; retail 19.0% (17.8%) and construction 9.3% (18.7%) 23 May (R24); M3 8.2% 24 May (R25); unemployment 5.2% 25 May (R26). HICP 11.4% 18 May (R19).
- **MoF 26 May sale**: offer PAP 24 May 15:02 (R25; 4-7bn, six lines incl. WS0428); result PAP 26 May 11:34 (R27): 5,529.328m sold / 7,027.328m demand; additional sale PAP 15:03 (R27) 253.028m (WZ1127 85.5m, WZ1131 167.528m); total 5,782.356m, settle 30 May; debt after auction 780,202.344m (PAP 27 May 08:52, R30).

  | Line | Sold (m) | Demand (m) | Price | Yield |
  |---|---|---|---|---|
  | OK0724 | 376 | 456 | 87.341 | 6.479% |
  | PS0527 | 1,511.5 | 2,151.5 | 87.61 | 6.755% |
  | WZ1127 | 1,570.1 (+85.5) | 1,865.1 | 96.615 | - |
  | WS0428 | 116 | 234 | 81.606 | 6.606% |
  | WZ1131 | 575 (+167.528) | 815 | 94.187 | - |
  | DS0432 | 1,380.728 | 1,505.728 | 65.645 | 6.574% |
- **MoF non-market issue 17 May** (PAP 12:20, R18): PLN 360m to the Szczecin/Swinoujscie port authority in OK0724 54 / PS0527 108 / WZ1127 108 / WZ1131 36 / DS0432 54 (OX codes, fungible 1 Jun per GPW 26 May).
- **EUR 2bn 10Y** (mandate ISB 17 May 14:00; priced PAP 18 May 18:38 -> R19: 2.75% coupon, 2.85% yield, MS+110bp; allocation 19 May -> R20).
- **WZ May/Nov reset 6.68%** for 25 May-25 Nov (WIBOR 6M 6.67/6.68/6.69 on 18-20 May; PLN 33.40/1,000): gov.pl 20 May, PDF 11:11 -> R23. Lines: WZ1122, WZ0524, WZ0525, WZ1126, WZ1127, WZ0528, WZ1129, WZ1131.
- **BGK FPC 18 May**: offer ISBnews 16 May 15:09 (R18; PAP 18:19), result ISBnews 18 May 12:24 (R19) 1,258.5m on ~1,464.3m demand, additional 56.15m (14:44).
- **GPWB TBSP.Index** communique 27 May (PDF 13:51, Last-Modified 17:28 -> R30): OK0724 enters (17 bonds), DS0432 +1,582,704, WS0428 +1,061,770, PS0527 +900,755, PS0123 -354,590, OK0423 -45,000 units; reconciles exactly with the 12 May switch (+ZG) and the 17 May port issue; effective after 31 May.
- **MPC/NBP**: Kotecki 16 May (R17), Glapinski Davos message 23 May 10:27 (R24: hikes probably continue, calibrated pace), Dabrowski 23 May (R24), Sura 24 May (R25), Szalamacha 25 May (R26), NBP opinion on credit holidays 26 May (R27), Szczepanska 27 May (R30). No MPC meeting or minutes in the windows (next decision 8 Jun).
- **Government**: borrower-support bill adopted 17 May (R18; 8-month credit holidays, WIBOR replacement from 2023, POLONIA fallback); consultation report 18 May; NBP/ZBP cost estimates 26-27 May; Buda 30 May (holidays from July; new index proposal in autumn if needed). New retail bonds ROR/DOR 25 May 14:13 (R26). Shield: PM 17 May (extension highly probable), Senate 19 May, President signed VAT amendment (first shield to 31 Jul) 27 May (R30). KPO: approval expected 1 Jun (only expectations in windows); Sejm Disciplinary Chamber bill passed 26 May (time not located), first dated PAP Skrot 27 May 06:02 (R30). Budget Jan-Apr surplus ~9.2bn (24 May, R25).
- **Ratings**: no S&P/Fitch/Moody's action; R&I affirmed A (stable) 24 May (R25); Moody's credit-positive comment 30 May (R31).
- **Market path (PAP afternoon quotes; PS0424 / PS0527 / DS0432, EUR/PLN)**: 16 May 6.248/6.91/6.68, 4.6570; 17 May 6.18/6.80/6.58, 4.6484; 18 May 6.202/6.82/6.63, 4.6363; 19 May 6.12/6.71/6.51, 4.6381; 20 May 6.157/6.69/6.50, 4.6245; 23 May 6.211/6.72/6.50, 4.6077; 24 May 6.25/6.75/6.54, 4.5970; 25 May 6.199/6.76/6.54, 4.6117; 26 May 6.283/6.83/6.62, 4.5988; 27 May 6.407/6.91/6.70, 4.5758; 30 May 6.414/6.86/6.62, 4.5821. Intraday PAP quotes, not official closes.

## Not used / outside the windows
- June supply plan (gov.pl 31.05; ISBnews 31 May 16:40; PDF created 30 May 14:41 = draft, no dated in-window mention) and Skuza's ~75% financing figure; May CPI flash and Q1 GDP detail (31 May); EC KPO approval (1 Jun); May MPC minutes (PDF 10 Jun); MoF Informacja 7 Jun.
- Pre-window items (12 May switch, 5 May MPC, April CPI, Litwiniuk 14 May) only as cited by in-window sources.

## Gaps / flags
- Sejm Disciplinary Chamber vote held 26 May (time not located) but first dated mention is PAP Skrot 27 May 06:02 -> R30, not R27.
- WZ notice and GPWB communique: no PAP/ISBnews copy; times from gov.pl/GPWB metadata (WZ: PDF CreationDate 11:11 = content existed; GPWB: Last-Modified 17:28 = upper bound). Both fall in the same window whichever bound is used.
- Budget surplus (Rzeczkowska 24 May) from se.pl 13:28 (PAP-sourced); PAP original not in the free feed.
- ISBnews BGK result headline misprints demand as "1,46 mln zl" (text 1,464.3m). BGK FPC prices/yields not captured.
- Previous run's SAN times were PDF CreationDates mislabelled as UTC-converted; corrected to the part-1 convention (file-server stamp, CreationDate noted). ISBnews times unchanged (UTC +2h = Warsaw local).
- MPC member coverage limited to fetched items; MPC June meeting first day (7 Jun?) not re-checked. Credit-holiday bill Sejm progress after 17 May not located.
- nbp.pl, bgk.pl, pfrsa.pl not used; bank dailies other than Santander only via PAP/ISBnews.
