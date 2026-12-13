# PIT facts, March 2021 part 1: seed window 25 Feb + windows 26 Feb - 14 Mar (R 2021-02-26 ... 2021-03-15). Working notes.

Output: facts.json (same folder). It follows the template schema of 2026-11 facts_poland_1.json, with two extra top-level keys appended as requested: `nbp_purchases` and `baseline`.

## Validation
scripts/validate.py checks:
- top-level order;
- per-entry key lists, order and value types (mof_ops and bgk are matched by type against the 2026-09 and 2026-11 templates);
- R placement of each fact against the windows map;
- facts_per_window;
- digest keys and the window labels at the start of each paragraph.

Result: 0 errors, 5 warnings.
- The extra keys `nbp_purchases` and `baseline`.
- Two mof_ops types that are new for 2021 (`debt_statistics`, `budget_and_fiscal`) use the generic detail-entry keys.
- `gpwb.calendar_2021` replaces `calendar_2026`.
- `effective_change` drops the 2026-only sub-index keys (b1y3y..bwz, stats_as_of_2026_*), because GPWB published only TBSP.Index in 2021. It adds `tbsp_unit_changes`, and `stats_as_of_2021_02_23` is null because the communique printed no stats.

Builder: scripts/build.py, a single file. Helpers:
- listparse.py (strefainwestorow listing)
- fetch_art.sh
- h2t.py (article text and times: work/times.json)
- skday2.py (domestic sections of the Skrot digests)
- rd.py

## Sources and access (8 Dec 2026)
- **PAP mirror on strefainwestorow.pl**
  - Listing `?page=N`: 25 Feb - 14 Mar 2021 sits on p3340-3384 (p3360 = 4 Mar, p3390 = 16-17 Feb, p3410 = 3-4 Feb).
  - Requests through the proxy were very slow: about 5 s per item, and the egress tunnel often reset with `ws_closed_mid_exchange`. I therefore fetched only a 216-item title-filtered subset (macro, fiscal, NBP, MoF, BGK, FX/FI, Skrot, weekly) instead of all ~990 items, at -P 3 with retries.
  - The 2021 mirror is incomplete. There are NO headline items for the MoF March plan, the switch offer or the switch result, so these were dated through the Skrot digests and the 13:01 financing item.
  - PMI appears only in the Skrot. Skrot digests exist for every day: an evening version (17:4x-19:xx) and a full-day version the next morning at 06:01.
- **Santander Bank Polska Codziennik** (archived at erste.pl): copied from agent_mar_curves1/dl/erste (ids 162305-162374) into dl/san; pdftotext output is in work/san.
  - pdfinfo shows CreationDate in UTC, so I added 1h to get CET.
  - The 15 Mar issue (162380) belongs to the part 2 window. I read it only to check January CPI/core: its "last value" column shows CPI 2.7 and core 3.8. The 2.7 matches the 15 Feb preliminary January CPI. Core 3.8 is NOT used (see the flags).
- **2021-master** files: mof_operations_master (switch lines, OB rows), supply_plans (plan PDF times, financing statements), quasi_master (BGK/PFR/NBP events with ISBnews times), floaters_master (WZ notices), index_portfolios_2021-02-26.
- **Web search/fetch, used only to date pre-window items:**
  - GUS Feb 2021 calendar (stat.gov.pl);
  - bank.pl on the 15 Feb CPI (2.7% vs 2.4% consensus);
  - search snippets for the Glapinski 5 Feb conference and the 2021 rating calendar (dates only; outcomes ignored).
- **Not used:** nbp.pl, bgk.pl and gov.pl attachments (not fetched); inwestycje.pl (bot wall); PKO, ING, mBank and Millennium 2021 dailies.

## Key findings (placed by first dated mention)
- **MoF March plan** (PDF created 26 Feb 09:29; first PAP item 26 Feb 15:16; R 03-01)
  - It was NOT public by 25 Feb, so it is not in the seed base.
  - Switch 4 Mar: sells OK0423/PS1026/WZ1126/DS1030/WZ1131; buys back PS0421 13,074, OK0521 8,687, PS0721 24,040 and DS1021 13,973.
  - Sale 25 Mar: 3-6bn.
  - No T-bills.
  - Skuza: accounts ~115bn; financing ~53%.
- **4 Mar switch**
  - Lists: Skrot 2 Mar 19:04 (R 03-03).
  - Result: PAP 4 Mar 13:01 (R 03-05), 3,561.938m sold and 3,438.662m bought back.
  - Per line, from the DB:

    | Line | Amount | Yield / price |
    |---|---|---|
    | DS1030 | 2,009.8m | 1.557% |
    | PS1026 | 996.0m | 0.908% |
    | WZ1126 | 358.1m | |
    | OK0423 | 112.4m | 0.037% |
    | WZ1131 | 85.6m | |
    | PS0421 (bought back) | 1,213m | price 100.263 |
    | PS0721 (bought back) | 1,177m | |
    | OK0521 (bought back) | 1,034m | |
    | DS1021 (bought back) | 15m | |

  - Financing ~55% after the switch.
- **OB transfers (non-market):** 17 Feb 2.3bn and 22 Feb 6.6bn (PFR) are pre-window; 15 Mar 650m falls in part 2. None in the windows.
- **MoF Informacja** (PDF 8 Mar 15:03; Skrot 18:38; R 03-09): accounts 118.2bn, 116bn left to redeem, financing 54%.
- **BGK**
  - March calendar: 26 Feb 15:07.
  - FPC0328 issue letter: 5 Mar (1.75%, 2028); 2021 FPC cap 33.2bn; 100.7bn issued to date.
  - Offer: 8 Mar 16:03.
  - Tender 10 Mar (13:13; R 03-11): 5.55bn sold on 7.85bn demand.

    | Line | Sold | Yield |
    |---|---|---|
    | FPC0328 | 5,234m | 1.825% |
    | FPC0733 | 255m | |
    | FPC1140 | 59m | |

  - Additional sale: 671.2m at 17:13.
  - Catalyst admission: ESPI 9 Mar 16:22.
- **NBP purchases**
  - Schedule 26 Feb 16:08: only one operation, on 17 Mar. No operation was held or settled in the windows.
  - Holdings: 115.5bn at purchase price (8 Mar).
  - 11 Mar afternoon communique (PAP 18:46; R 03-12): NBP is considering more flexible and frequent tenders.
- **MPC**
  - 3 Mar: hold. The statement is unchanged.
  - Projection bands (16:08): CPI 2.7-3.6 / 2.0-3.6 / 2.2-4.2; GDP 2.6-5.3 / 4.0-6.9 / 4.0-6.8.
  - Central path published 8 Mar 10:08: CPI 3.1/2.8/3.2, GDP 4.1/5.4/5.4, core 2.7/2.6/3.3; risks tilted down.
  - Glapinski's conference was **Fri 5 Mar 14:00** (not 4 Mar; announced 1 Mar 10:04). Hike probability "zero" this term; cuts possible; purchases "forever"; FX interventions possible.
  - February minutes (5 Mar 14:01): some members would consider H2-2021 hikes.
  - Other members: Gatnar (25 Feb column; 8 Mar), Lon (8 Mar: no hikes this term, sub-zero rates if US crash).
  - No voting record found in the windows.
- **Data**

  | Release | Actual | Consensus |
  |---|---|---|
  | Q4 GDP | -2.8% | -2.8% |
  | 2020 GDP | revised to -2.7% | |
  | PMI | 53.4 | 52.7 (PAP) |
  | Unemployment (MRPiT) | 6.6% | 6.5% |
  | Reserves | EUR 134.8bn | |

  Also: Eurostat LFS 3.1%; IP January +5.6% (wda); retail bonds 3.04bn.
- **Market path** (PAP DS1030):

  | Date | DS1030 |
  |---|---|
  | 24 Feb | 1.39% |
  | 25 Feb | 1.52% |
  | 26 Feb | 1.56% |
  | 1-2 Mar | 1.52% |
  | 3 Mar | 1.59% |
  | 4-5 Mar | 1.59% |
  | 8 Mar | 1.61% |
  | 9 Mar | 1.54% |
  | 10 Mar | 1.53% |
  | 11 Mar | 1.47% |
  | 12 Mar | 1.55% |

  EUR/PLN rose from 4.51 to 4.597 (5 Mar), then 4.58.

  FRA pricing: Santander 1 Mar says hikes are priced within 2Y; PAP 4 Mar says FRA points to a reference rate near 1%.
- **Baseline** (`baseline` key): January CPI was published only as PRELIMINARY data on 15 Feb at 10:00: 2.7% y/y, +1.2% m/m, vs 2.4% consensus.
  - No flash estimate is published for January or February.
  - Final January and February CPI are due 15 Mar.
  - January core is not published; core for January and February is due 16 Mar. The latest core is December at 3.7%.
  - Other January data: wages and industry 17-18 Feb, retail 19 Feb, unemployment 23 Feb. Q4 GDP flash on 12 Feb.

## Flags
- The Skrot digest posted the next morning (06:01) is used only to complete items of the day it names; those items are placed on that day.
- Baseline gaps and secondary sources:
  - Glapinski's 5 Feb quotes come from Bankier/Parkiet search snippets.
  - January wage, employment and retail values were cross-read from Santander calendars (the 25 Feb issue, and the 15 Mar issue's last-value column).
  - The 82.3bn deficit cap and the rating levels/outlooks are general knowledge.
  - The rating calendar comes from later pages (dates only).
- I did not use the 3.8 January core in Santander's 15 Mar calendar: NBP did not publish January core before 16 Mar.
- Moody's PAP item says the prior 2021 GDP forecast was from "September 2021"; this is a typo for 2020.
- PS1026 was sold at auctions but was first fixed on BondSpot only on 6 Apr (per the master). The template calls it the 5Y benchmark of the auctions.
- The 4 Mar switch has 1.941m of ZG (non-competitive) rows. It is unclear whether they are included in the 3,561.938m total.

## Gaps
- No PKO, mBank, ING, Pekao or Millennium dailies.
- MoF auction communiques were not retrieved.
- The 17 Feb NBP operation split by line is missing.
- The exact March GUS dates for wages, industry and retail were not verified.
- No PAP PMI article.
- The February voting record was not found.
- About 750 low-relevance window items (corporate and equity) were not downloaded.
