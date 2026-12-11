# PIT facts 14-28 Apr 2022 (report dates 19-29 Apr) - working notes (agent plfacts2)
Output: facts_poland_2.json in the schema of 2021-12/research/facts_poland_2.json (keys mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta). Month-relative keys renamed nov->mar: changes_vs_mar, mar_official_stats, mar_reference; unit_changes {mar, apr, diff}.
Builder: scripts/build.py (+ facts_data.py = facts list, common.py = windows/source helpers, gpwb_parse.py = TBSP PDF parser + MoF reconciliation). validate.py vs the template (key sets, order, value types; data-keyed maps checked by value type; the 'sale' auction row checked against the 2021-04 part-2 auction row): 0 errors, 1 warning (mof_ops type 'redemption' validated against the 2021-11 part-2 template - Dec 2021 had none). Negative test (wrong type, missing key, extra key) caught.
Windows: R19 = 14-18 Apr (15, 18 Apr non-sessions), R20 = 19, R21 = 20, R22 = 21, R25 = 22-24, R26 = 25, R27 = 26, R28 = 27, R29 = 28 Apr. 90 facts (16/9/6/13/9/12/10/8/7).

## Sources and access (10 Dec 2026)
- PAP Biznes feed on strefainwestorow.pl: listing `https://strefainwestorow.pl/wiadomosci?page=N`; April 2022 = pages ~2611-2643 (p2650 = 11 Apr, p2620 = 27 Apr, p2612 = 29 Apr); 2022 feed partial (~70-130 items/day). 169 articles fetched (dl/siart, work/si_art.json); article pages carry `<time datetime=DD.MM.YYYY>` + `<time datetime=HH:MM>`. Fetched sequentially (~30-40 s/page).
  - Afternoon 'DZIEN NA FX/FI' tables give the C quotes; April 2022 PAP benchmarks are PS0424 (2Y), PS0527 (5Y), DS0432 (10Y) + EUR/USD/CHF-PLN, EUR/USD. Morning items carry the previous afternoon quote.
- ISBnews via inwestycje.pl: day archives `https://inwestycje.pl/2022/04/DD/page/N/` (no articles parsed for 16-18 and 23-24 Apr); 279 gospodarka/waluty/keyword-filtered items fetched (dl/inwart). datePublished is UTC (+00:00): +2h for CEST (checked: GUS CPI 10:00 -> 08:10 UTC; NBP core 14:00 -> 12:55 UTC).
- Santander Bank Polska daily (Codziennik) archived at erste.pl, ids 164150 (14 Apr) ... 164192 (28 Apr) + 164174 (Tygodnik ekonomiczny 22 Apr 17:00): PDFs copied from SP/agent_apr_fix and agent_apr_curves2 downloads (dl/san). pdfinfo prints CreationDate in UTC: +2h = CEST upper bound (08:18-09:24 for dailies). 164198 (29 Apr, created 07:34 CEST) is after I of R29 - not used.
- MoF: gov.pl `komunikaty-dlug?page=N` (10 items/page; page 30 = Mar-Apr 2022, page 29 = Apr-Jun 2022); April plan + Q2 plan (31.03), 2022 auction calendar (31.12.2021), non-market issues (22.03, 29.03, 07.04), FX accounts (15.04), WZ notices (20.01, 10.03 WZ1127). Offer/results PDFs from PAP attachments (`strefainwestorow.pl/sites/default/files/zalaczniki/422*_2022.04.21_t_bond_auction_*.pdf`; CreationDate + Last-Modified recorded). MoF DB (Excel) not used; 2021-master read only.
- GPWB: listing `gpwbenchmark.pl/komunikaty-i-uchwaly-gpw?ph_main1_offset=520/530/540` (cookie jar, browser UA, Accept-Language pl-PL); TBSP communiques cmn_id 1787 (27.04.2022, effective after 29 Apr), 1772 (29.03.2022, base), 1742 (24.02), 1800 (27.05 - post-window, not used). PDFs `Portfel_TBSP.Index_2022_04_27.pdf` and `_2022_03_29.pdf` fetched directly (Last-Modified/ETag headers saved in dl/gpwb).

## Key findings
- MoF: one wholesale operation in the windows - sale auction Thu 21 Apr. Offer first dated PAP 19 Apr 15:02 (PDF created 12:51; R20): 3-7bn (plan 3-8bn) of OK0724, PS1024 (added), PS0527, WZ1127, WZ1131, DS0432. Results PAP 21 Apr 11:32 (R22): 6,764.811m sold / 7,626.941m demand (cover 1.13): PS0527 2,641.4m @6.672%, DS0432 2,182.1m @6.170%, WZ1127 1,277.311m @94.90, PS1024 507m @6.623%, WZ1131 100m @92.61, OK0724 57m @6.542% (uniform price; non-comp 506m). Additional sale (ISB 14:39): 777.5m (OK0724 4, PS1024 5, PS0527 440, WZ1127 54.5, WZ1131 10, DS0432 264). Settlement 25 Apr = PS0422 maturity (Santander: >22bn maturing, NBP holds >7bn). No switch/T-bills. 12 Apr auction = part 1.
- May 2022 plan: NOT in window (gov.pl 29.04.2022; no earlier dated mention). Calendar slots 12 and 26 May (calendar only).
- MoF other: FX accounts EUR 2,736.2m end-March (15 Apr 15:10); ST debt ~1,148.2bn end-March (20 Apr 15:13); budget deficit 0.3bn after March, March VAT -15.7% y/y on Shield 2.0 (Skuza 25 Apr 15:19); May retail-bond coupons +1.0pp for 2-12Y (25 Apr 14:35); Rzeczkowska named FinMin (26 Apr 12:48); APK 26 Apr (GG deficit 4.3%/3.7% of GDP 2022/23, CPI 9.1/7.8, GDP 3.8/3.2); 27 Apr: shield extension to end-2022 assumed but not decided, budget amendment from ~end-June, debt service 1.7% of GDP.
- GPWB: communique 27 Apr (cmn_id 1787), PDF created 11:54:23 CEST, Last-Modified 17:22:38 CEST -> R28; effective after the 29 Apr session; holdings as of 26 Apr; no entries/exits (16 bonds); units PS0527 +5,021,419, DS0432 +4,624,965, PS1024 +1,134,341 = 6 Apr universities issue + 12 Apr and 21 Apr auctions incl. additional sales exactly (0 mismatches). No official stats.
- WZ: May/Nov lines (incl. WZ1127) pay 2.02% to 25 May 2022; Jan/Jul lines (WZ0124, WZ0126) 3.21% to 25 Jul 2022. The 25 May reset notice is NOT published by 28 Apr (gov.pl notice dated 20.05.2022 - post-window, content not used). WIBOR 6M rose 5.76% -> 6.10% over the windows (Santander tables).
- Ratings: no action in the windows; Moody's (A2 stable) review scheduled Fri 29 Apr evening (PAP 14 Apr, 25 Apr) - outside; Moody's 14 Apr: coal embargo limited credit impact.
- MPC/NBP: Kochalski 14 Apr (room for May hike; CPI >10.8% avg) and 27 Apr (100bp neither announced nor excluded); Wnorowski 19 Apr (no 100bp in May, but up to 7.5% possible); Glapinski 19 Apr (war +2.4pp to March CPI); Litwiniuk (Super Express; first dated Santander 21 Apr 09:01); Kotecki 25 Apr (borrower plan weakens transmission, more hikes needed); NBP adviser Chojna-Duch 25 Apr (external inflation, no wage-price spiral). NBP: 2021 profit 10.97bn (15 Apr); reserves EUR 142.06bn (21 Apr); Szybki Monitoring 28 Apr. Glapinski reappointment vote moved to 11-12 May (28 Apr 15:51). No MPC minutes found in the windows.
- Fiscal/EU/war: coal-embargo act signed 15 Apr; GG deficit 2021 1.9% of GDP (22 Apr), 2022 notification ~128bn; PIT cut to 12% adopted 22 Apr; borrower package with WIBOR replacement (25 Apr); KPO "final stage" (Buda 21 Apr), next EC meeting 5 May; refugee-host payments extended 60 days; Gazprom halted Yamal gas from 27 Apr 08:00 (Onet/Skrot 26 Apr 18:40, PGNiG 19:19) - EUR/PLN to ~4.72.
- BGK/PFR: FPC 2022 issuance cap 22.2bn (20 Apr 12:00); optional 27 Apr FPC auction cancelled (25 Apr 15:18); no PFR issue.
- Data vs consensus (PAP unless noted): CPI 11.0 (flash 10.9); core 6.9 (6.9); wages 12.4 (10.4); employment 2.4 (2.1); industry 17.3 (12.3); PPI 20.0 (17.6); construction 27.6 (15.2); retail 9.6 (9.0); M3 7.9 (7.8 market); unemployment 5.4 (5.4); HICP 10.2; BWUK -37.2.
- Market path (PAP FX/FI afternoon quote on C):

  | C | time | EUR/PLN | PS0424 | PS0527 | DS0432 |
  |---|---|---|---|---|---|
  | 14 Apr | 16:24 | 4.6430 | 6.187 | 6.49 | 5.95 |
  | 19 Apr | 15:25 | 4.6482 | 6.43 | 6.76 | 6.22 |
  | 20 Apr | 15:40 | 4.6351 | 6.33 | 6.61 | 6.09 |
  | 21 Apr | 16:03 | 4.6309 | 6.435 | 6.63 | 6.13 |
  | 22 Apr | 15:22 | 4.6351 | 6.620 | 6.82 | 6.34 |
  | 25 Apr | 15:58 | 4.6461 | 6.486 | 6.67 | 6.20 |
  | 26 Apr | 15:40 | 4.6522 | 6.37 | 6.52 | 6.06 |
  | 27 Apr | 16:05 | 4.7058 | 6.474 | 6.64 | 6.19 |
  | 28 Apr | 15:50 | 4.6893 | 6.51 | 6.66 | 6.18 |

## Not used / outside the windows
- 29 Apr+: April CPI flash, Moody's outcome, May supply plan (29.04), Santander 29 Apr, MPC 5 May decision items (seen as listing slugs only), WZ reset notice (20.05), TBSP communique of 27 May.
- Part 1/context: April plan and Q2 plan (31 Mar), 12 Apr auction, 6 Apr/29 Mar/21 Mar non-market issues, MPC 6 Apr decision (+100bp to 4.50%) and Glapinski's 7/13 Apr remarks, Feb C/A (13 Apr), March retail-bond sales (13 Apr).

## Gaps / flags
- Litwiniuk's interview: first dated mention Santander 21 Apr 09:01 (original not located) -> R22.
- PAP feed partial; ~50 low-priority PAP slugs of 25-28 Apr not fetched (covered via Skrot). PKO/Pekao/ING/Millennium dailies only via PAP quotes.
- MoF additional-sale offer size (21 Apr) not found; PS0422 outstanding at maturity not established from a dated 2022 source (2021 master: 25,485.4m end-Dec 2021).
- No MPC minutes found in the windows (nbp.pl not checked); no MoF financing-progress statement in the windows.
- PAP's FX-account article says the March debt payments were made 'w lutym' - gov.pl says March (used).
- Consensus sources differ (PAP vs ISBnews for wages/employment; Santander table for M3).
- New-line BondSpot fixing dates (OK0724, WZ1127, PS0527, DS0432) not checked - 2022 master's job.
