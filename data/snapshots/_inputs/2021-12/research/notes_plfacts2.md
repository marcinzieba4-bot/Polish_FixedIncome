# PIT facts 15-29 Dec 2021 (report dates 16-30 Dec) - working notes (agent plfacts2)
Output: facts.json in the schema of 2026-11/research/facts_poland_2.json (keys mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta). Month-relative keys renamed oct->nov: changes_vs_nov, nov_official_stats, nov_reference; unit_changes {nov, dec, diff}.
Builder: scripts/build.py (+ facts_data.py = facts list, common.py = windows/source lookup, gpwb_parse.py = TBSP PDF parser). validate.py vs the template (key sets, order, value types; data-keyed maps checked by value type): 0 errors, 1 warning (new mof_ops type non_market_issue, validated in the budget_fx_account shape). Negative test (wrong type, missing key, extra key) caught.
Windows: R16=15 Dec, R17=16, R20=17-19, R21=20, R22=21, R23=22, R27=23-26, R28=27, R29=28, R30=29 Dec.

## Sources and access (8 Dec 2026)
- PAP Biznes feed on strefainwestorow.pl: listing `https://strefainwestorow.pl/wiadomosci?page=N` (~30 items/page, slow 10-40 s/page). Dec 2021 = pages ~2810-2849 (p2850 = 6 Dec, p2812 = 30-31 Dec); 2021 feed is partial (45-75 items/day). 230 articles fetched (dl/art, work/si_art.json); article pages carry exact date+time (`<time datetime=HH:MM>`). Listing path dates can differ from the article date (check the page).
  - Afternoon 'DZIEN NA FX/FI' tables give the C quotes: 2021 PAP benchmarks DS1023 (2Y), PS1026 (5Y), DS0432 (10Y) + EUR/USD/CHF-PLN.
- ISBnews via inwestycje.pl: day archives `https://inwestycje.pl/2021/12/DD/page/N/` (10 items/page, ~3-9 pages/day; sidebar items filtered by frequency), 247 'gospodarka'/'waluty' articles fetched (dl/inwart). datePublished is UTC (+00:00): verified with GUS CPI (10:00 release, datePublished 09:05:54+00:00) and core CPI (14:00 -> 13:16+00:00). All ISBnews times converted +1h. NOTE: 2021-master/quasi_master.json describes these as 'Europe/Warsaw' post times - that looks 1h early (flag for the master owner).
- Santander Bank Polska daily (Codziennik), archived at erste.pl (ids 163799 15 Dec ... 163829 23 Dec): PDFs reused from SP/agent_dec_curves2/dl/erste (copied to dl/san); CreationDate 08:23-09:06 CET = upper bound. The 23 Dec issue is the last of 2021 (resumes 3 Jan). Page 3 calendar: columns market consensus / Santander / actual / previous.
- GPWB: Portfel_TBSP.Index_2021_12_28.pdf and _2021_11_26.pdf copied from 2021-master/research/index_pdf (sha256 identical); gpwbenchmark.pl refused plain curl this session (needs listing cookies) - metadata/Last-Modified from 2021-master notes_index.md.
- MoF DB / supply plans / floaters / quasi: 2021-master files (read only).
- MPC minutes: PAP attachment https://strefainwestorow.pl/sites/default/files/zalaczniki/41271881_Minutes%20RPP%20grudzie%C5%84%202021.pdf - CreationDate 7 Jan 2022 13:23 CET -> post-window (found via web search, used only to date it).

## Key findings
- MoF: no auction in the windows (9 Dec switch was the only December auction). Non-market 'OJ0724' PLN 2,099m to ARP (PAP 22 Dec 12:23), assimilated into OK0724 on 30 Dec. FX accounts EUR 5.59bn end-Nov (15 Dec). ST debt ~1,138.1bn end-Nov (20 Dec 15:08); final Oct 1,127.0bn with an Oct budget surplus of 4.3bn (ISB 21 Dec; headline 1,144.75bn contradicts text - flagged). January retail bond rates unchanged (27 Dec 14:14). Skuza (28 Dec): 2021 deficit ~20-odd bn vs 40.5bn. No budget-execution estimate after November found.
- January 2022 plan / Q1 plan / 2022 calendar: NOT in window (gov.pl 31 Dec; Jan plan PDF created 29 Dec 15:25 = draft). Confirmed: no dated mention by 29 Dec in PAP/ISB feeds.
- GPWB: communique 28 Dec (not ~27 Dec; holdings as of 27 Dec), PDF created 12:35:41, Last-Modified 17:41:11 CET -> R29. OK0722 leaves (15 bonds); PS1026 +2,378,458, WS0922 -1,070,950 units = 25 Nov + 9 Dec switches exactly (0 mismatches). No official stats in 2021.
- WZ: no reset or notice in the windows; May/Nov lines 2.02% (from 25 Nov), Jan/Jul lines (WZ0124, WZ0126) 0.25% to 25 Jan 2022 - both as context entries.
- Ratings: no action. 2022 calendars published: Fitch 18 Feb/22 Jul and S&P 1 Apr/30 Sep (Skrot 20 Dec 18:13), Moody's 29 Apr/28 Oct (PAP 22 Dec 11:53). Moody's A2, Fitch/S&P A-, stable.
- MPC/NBP: hawkish drift - Kochalski (17 Dec), Hardt (20 Dec), Zubelewicz (20 Dec), Glapinski DGP (23 Dec 07:34), Gatnar (29 Dec, 50bp, 75bp possible); doves Lon (17, 20, 28 Dec), Kropiwnicki (27 Dec), Ancyparowicz mixed (15 Dec). Next meeting moved to 4 Jan from 12 Jan (PAP 23 Dec 16:44). Senate candidates Kotecki/Litwiniuk/Tyrowicz (17 Dec), filed 24 Dec, vote 11 Jan. No NBP purchases in the windows (suspended per 9 Dec, part 1).
- URE tariffs 17 Dec (13:52/14:22): electricity +24%, gas +54% -> banks lift terminal-rate calls to ~4-4.5% (Citi 4.25%, Millennium >=4%, Pekao 4-4.5%, mBank ~4%); PZU 3.5%, PKO 3.5%.
- Shield: excise cut signed/in force 20 Dec; VAT 8% on gas/power/heat Jan-Mar 2022 (Dz.U. 20 Dec); 0% food VAT from 1 Feb sought (PM 17, 20, 23 Dec; EC 'signal'); energy allowance signed 28 Dec. 2022 budget passed by the Sejm 17 Dec (deficit 29.9bn).
- Data vs consensus (PAP unless noted): CPI 7.8 (flash 7.7); core 4.7 (4.7); wages 9.8 (8.9-9.0); employment 0.7 (0.5); industry 15.2 (8.6); PPI 13.2 (13.0); construction 12.7 (6.1); retail 12.1 (8.8); M3 10.1 (9.0); unemployment 5.4 (5.4); BWUK -27.3; business climate mfg -12.2.
- Market path (PAP FX/FI afternoon quote on C):

  | C | time | EUR/PLN | DS1023 | PS1026 | DS0432 |
  |---|---|---|---|---|---|
  | 15 Dec | 15:20 | 4.6268 | 2.807 | 3.33 | 3.21 |
  | 16 Dec | 15:55 | 4.6337 | 2.77 | 3.27 | 3.14 |
  | 17 Dec | 15:38 | 4.6370 | 2.782 | 3.25 | 3.11 |
  | 20 Dec | 15:35 | 4.6324 | 3.078 | 3.50 | 3.30 |
  | 21 Dec | 16:08 | 4.6256 | 3.151 | 3.68 | 3.43 |
  | 22 Dec | 15:26 | 4.6365 | 3.143 | 3.73 | 3.45 |
  | 23 Dec | 15:30 | 4.6290 | 3.153 | 3.82 | 3.49 |
  | 27 Dec | 15:49 | 4.6057 | 3.15 | 3.85 | 3.51 |
  | 28 Dec | 15:18 | 4.5950 | 3.129 | 3.88 | 3.51 |
  | 29 Dec | 15:20 | 4.5950 | 3.215 | 3.92 | 3.55 |

## Not used / outside the windows
- 30 Dec+: Glapinski 2022 CPI 7.6%, MoF GG deficit <4%, OT0724 3bn, IIP, MoF Jan plan (31 Dec), minutes (7 Jan), Santander 3-4 Jan, listing pages for 30 Dec+.
- Part 1/context: 8 Dec decision, 9 Dec switch, 9 Dec Glapinski, 13 Dec BGK cancellation, 14 Dec C/A and IMF statement.

## Gaps / flags
- No post-November budget execution estimate; no Santander daily after 23 Dec; strefainwestorow 2021 feed partial; PKO/Pekao/ING/Millennium dailies only via PAP quotes.
- GPWB not re-fetched (cookies); no PAP/ESPI copy of the 28 Dec communique.
- ISBnews debt headline error; ISBnews UTC vs master's 'Europe/Warsaw' claim.
- Kochalski 17 Dec remarks first dated by Santander 08:55 (original source not located); Lex TVN veto first dated PAP 27 Dec 16:07.
- Consensus sources differ (PAP vs Santander 'RYNEK' column vs PKO); Santander wage-forecast cell misprinted (4.9).
- KNF curator for Getin Noble (24 Dec) not fetched/omitted.
