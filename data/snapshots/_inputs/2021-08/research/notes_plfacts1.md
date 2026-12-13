# PIT facts 29 Jul - 15 Aug 2021 (report dates 30 Jul seed, 2-16 Aug) - working notes
Output: facts.json (same folder). Keys: mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta. Schema of 2026-11 facts_poland_1.json with month-relative names shifted: `stats_as_of_2021_07_27`, `calendar_2021`.
- scripts/validate.py checks top-level order, per-entry key lists/order (mof_ops and bgk matched by type, PLAN ONLY entries matched to the template PLAN ONLY entry), value types, R placement against the window map, facts_per_window and digest coverage. Result: 0 errors, 13 warnings, all position-based nullable `consensus` comparisons in `data`.
- Two type names are new but reuse template key lists: `switch (PLAN ONLY ...)` uses the key list of the template's `sale (PLAN ONLY ...)`; `budget_execution` uses that of `budget_2027_draft`.
- gpwb sub-index keys (b1y3y ... bwz) are kept for schema parity and are empty lists: those indices did not exist in 2021. TBSP official stats are null (the 2021 communique has no statistics page).
- Builder: scripts/build.py (single file; `python3 -I scripts/build.py`). Helpers: pg.sh (listing pages), listparse.py, fetch_art.sh, h2t.py (article text), show.py (filtered reader).

Raw downloads:
- PAP feed (strefainwestorow.pl): dl/list p3045-p3100 (listing pages; 2021 is around page 3050-3092, max page 4567); work/index.json, work/titles.txt (1,034 items dated 29 Jul-15 Aug), work/urls_pri.txt (268 relevant titles); dl/art + work/txt: 267 article pages (48 copied from agent_aug_global1/dl/art, same site and URLs).
- gov.pl: dl/gov/plan08.html (August supply plan page).
- Santander dailies: read-only from SP/dl/santander (29 Jul-13 Aug); work/sant holds pdftotext p1/p3.
- Master files read (repo, read-only): mof_operations_master.json, supply_plans.json, quasi_master.json, floaters_master.json, index_portfolios_2021-07-30/08-31.json, calendar_2021.json.

Windows (CEST): R 30 Jul = 29 Jul; R 2 Aug = 30 Jul-1 Aug; then one day each; R 9 Aug = 6-8 Aug; R 16 Aug = 13-15 Aug.

Timestamps: PAP article times exact; PAP Skrot (evening/weekend/next-morning) = upper bounds; Santander = upload time in the erste.pl path (upper bound); GUS/NBP/Markit release slots (09:00/10:00/14:00) from PAP and Santander calendars; gov.pl = page date; BGK via the quasi master (ISBnews/inwestycje.pl post times, upper bounds).

## Access tips (8 Dec 2026)
- strefainwestorow listing `wiadomosci?page=N` is capped at 4567 (Nov 2016). Pages: Jul 22 = 3100, Aug 18 = 3050, about 3 pages per weekday.
- 2021 weekends carry only Skrot digests. The 2021 feed is a subset of PAP (50-190 items per weekday).
- The site throttles under parallel load: 16-way fetching stalled. 4-way gave about 6 pages/min while other agents were fetching the same site.
- No 2021 archives were reachable for Millennium (daily210802 -> 404) or PKO (centrumanaliz shows recent items only). Bank views are therefore taken from PAP FX/FI and opinion pieces.

## Key findings
- MoF August plan (PAP 30 Jul 15:03; R 2 Aug):
  - No sales; the 5 Aug slot is unused. One switch on 19 Aug (settles 23 Aug).
  - Sells OK0423/PS1026/WZ1126/WZ1131/DS0432 (+WS/IZ). Buys back DS1021 12,526m, PS0422 34,401m and OK0722 31,439m.
  - No T-bills.
  - Skuza (16:40): 79% financed, ~158bn on budget accounts.
  - No MoF auction took place in the windows. The switch offer (17 Aug) is outside.
  - Santander 2 Aug misdated the switch as 18 Aug.
- NBP (30 Jul 16:10; R 2 Aug):
  - One structural purchase on 18 Aug (outside the windows).
  - Cumulative purchases 140.2bn: POLGB 80.1bn, BGK 40.3bn, PFR 19.8bn.
  - No purchase operation in the windows.
- BGK FPC 11 Aug:
  - Offer of FPC0328 and FPC0631 (min 0.5bn) on 9 Aug (R 10 Aug).
  - Result (R 12 Aug): sold 600.5m at 1,270.5m demand, plus 111m additional, 711.5m in total.
  - FPC0328: 155m at 978.96 (2.095%). FPC0631: 445.5m at 985.50.
  - No PFR issue.
- MPC (no decision meeting in August; non-decision meeting 24 Aug; next decision 8 Sep):

  | Member | Date | View |
  |---|---|---|
  | Gatnar | 29 Jul (Rz), 2 Aug | +15bp |
  | Hardt | 2 Aug (Rz), 5 Aug | normalise now |
  | Ancyparowicz | 2 Aug | Oct/Nov at the earliest |
  | Lon | 4 Aug | conditions for a hike around the November projection |
  | Lon | 11 Aug | hiking now too risky |
  | Kropiwnicki | 9 Aug | November at the earliest, max 15bp, QE ends first |
  | Kropiwnicki | 12 Aug | will vote +15bp in November |

  - DGP 5 Aug: Karnowski considered for Sura's seat.
  - No Glapinski comments, minutes or July voting record in the windows.
- Data:

  | Release | Actual | Expected | R |
  |---|---|---|---|
  | CPI flash | 5.0% | 4.7% | 2 Aug |
  | PMI | 57.6 | 59.1 | 3 Aug |
  | Unemployment | 5.8% | 5.8% | 5 Aug |
  | Q2 wages | +9.6% | | 11 Aug |
  | GDP flash | 10.9% | 11.0% | 16 Aug |
  | CPI final | 5.0% | | 16 Aug |
  | C/A June | +281m | +436m | 16 Aug |

  - Other releases: NBP Quick Monitoring 4 Aug, loan survey 2 Aug, reserves 6 Aug, MoF debt information 9 Aug, retail bonds 3.64bn on 13 Aug.
- Fiscal:
  - Budget surplus 28bn after June (29 Jul).
  - Morawiecki: the end-July surplus is higher.
  - Citi: deficit may come in 60bn+ below plan.
  - Polski Lad bill due in September.
- Politics:
  - Ziobro on the EU (6 Aug).
  - Porozumienie ultimatum (7 Aug).
  - Gowin dismissal request (10 Aug).
  - Porozumienie quits the coalition; media law passes the Sejm after a re-vote; US concern (11 Aug).
  - Discovery treaty claim (12-13 Aug).
  - Duda signs the KPA law; Israel downgrades ties (14-15 Aug).
  - KPO still unapproved; EC gives no time frame.
- Market and research:
  - Low supply keeps SPW firm (ING) while FRA rebuild hike bets. Santander 6 Aug: about 20bp priced for 3 Nov.
  - 10Y moved from about 1.65% (2 Aug) to 1.80-1.82%. The Bund spread reached 228bp on 10 Aug, the highest since March 2020.
  - The Santander table switches benchmarks in the 5 Aug daily (2Y DS1023, 5Y DS0726, 10Y DS0432). This is a roll, not a market move.

## Not used / outside windows
- See meta.pre_window_not_used / post_window_excluded.
- Main items: the July MPC decision and June votes (context), the 23 Jul sale, the GPWB 28 Jul communique (restated as the change effective 30 Jul), and the 28 Jul BGK sale.
- From 16 Aug: core CPI, the switch offer and result, the NBP 18 Aug purchase, the 24 Aug MPC meeting and the GPWB 27 Aug communique.

## Gaps
- Bank dailies other than Santander were not read directly.
- The PAP subset may miss some communiques; the GDP flash and wage release are dated by their release slots.
- gov.pl komunikaty-dlug was not paged back to 2021. nbp.pl and bgk.pl were not used.
- No rating action was found; Poland's scheduled 2021 review dates were not established.
- The Ziobro interview may date from 5 Aug (online) rather than 6 Aug; placed on the Santander 6 Aug upload.
- C/A consensus differs by source.
