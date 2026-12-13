# PIT facts 16-29 Nov 2021 (report dates 17-30 Nov 2021) - working notes (agent plfacts2)

## Output
- `facts.json`: keys mof_ops, new_series, bgk, nbp_purchases (2021 addition), facts, gpwb, wz_coupons, digest, mpc, data, meta.
  - Schema: 2026-11 `facts_poland_2.json`. Month-relative keys kept as in the template (`changes_vs_oct`, `oct_official_stats`, `oct_reference`; unit_changes `{oct, nov, diff}`).
- Builder: `scripts/build.py`, with `facts_data.py` (the facts list) and `common.py` (windows, URL lookups, TBSP PDF parser).
- Validator: `scripts/validate.py` (compares key sets, key order and value types with the 2026 template).
  - Result: 0 errors, 41 warnings.
  - Each warning is one of:
    - an expected null (switch has no offer range; no 2021 GPWB statistics; no ETag; FPC placement demand);
    - a data-keyed map (series or date keys);
    - one of the 2021 additions listed under "Schema adaptations" below.
  - A negative test (wrong type, missing key, wrong container) is caught.

## Schema adaptations (2021)
- `mof_ops[0]` is the 25 Nov **switch**, which has `type: "switch"` and the sale shape.
  - The 2021 extras are `buyback_lines` (series, isin, maturity, bought_back_mn, switch_price, offer_max_mn_master) and `total_bought_back_mn`.
  - `offer_mn` and `planned_offer_in_monthly_plan_mn` are null.
  - `additional_sale` holds the MoF DB "ZG" cash-purchase leg: 1.052m sold of the 9.868m offered.
  - `noncomp_*` are null because the DB does not split them.
- `nbp_purchases` sits after `bgk` and uses the mof_statements-like shape: date, type, window_report_date, detail, time_basis, src.
- `gpwb.indices` holds only `TBSP.Index`. In 2021 there were no GPWB sub-indices and no BWZ; see the master `notes_index.md`.
  - `official_stats` has `n` only; the other fields are null because 2021 communiques carry no statistics.
  - Holdings were parsed from the repo PDF and match the master units exactly.

## Sources and access (8 Dec 2026)
- **strefainwestorow.pl (PAP Biznes feed)**
  - Listing pages `wiadomosci?page=N`: 16 Nov = p2885-2895 and 29 Nov ~ p2858-2860.
  - Article times come from `<time datetime>`.
  - The 2021 feed is a SUBSET of PAP. It has no PAP switch-results item, no WZ-notice item and no GPWB copy.
  - The site was congested by parallel agents. It worked with up to 4 parallel curl calls and retries; 114 articles were fetched into `dl/art`.
- **inwestycje.pl (ISBnews republication)**
  - WordPress REST API `wp-json/wp/v2/posts?after=..&before=..` gives per-day lists with local `date`. Saved in `dl/wp` and `work/isb_index.json`.
  - These times are used as upper bounds.
- **Santander Bank Polska dailies (Codziennik)**, archived at erste.pl, ids 163719-163745 for 16-29 Nov, in `dl/san`.
  - Times are the PDF CreationDate: 08:23-09:12 CET.
  - The text is page-1 narrative; the tables were not used here.
- **gov.pl MoF**
  - The `komunikaty-dlug?page=32&size=50` listing shows between 15.11 and 30.11 only the WZ notice (22.11).
  - WZ notice PDF (`attachment/bd3f89f6...`): CreationDate 22 Nov 11:45:51 CET. Its Last-Modified is 30 Nov, a re-upload, and is ignored.
- **MoF switch offer PDF**: the PAP attachment, CreationDate 23 Nov 11:12:57 CET.
- **Minutes**: the strefainwestorow attachment of the October minutes is dated 21 Oct (pre-window).
- **2021 master** (repo, read only): mof_operations_master, supply_plans, floaters_master, quasi_master, index_portfolios_2021-10-29/11-30, index PDFs.
- **Not usable**:
  - nbp.pl: Incapsula HTML instead of the PDF.
  - bankier.pl: 403.
  - isbnews.pl: no connection.
  - web.archive.org: no connection.

## Windows
- R17 = 16 Nov
- R18 = 17 Nov
- R19 = 18 Nov
- R22 = 19-21 Nov
- R23 = 22 Nov
- R24 = 23 Nov
- R25 = 24 Nov
- R26 = 25 Nov
- R29 = 26-28 Nov
- R30 = 29 Nov
- Facts per window: 11 / 6 / 8 / 8 / 11 / 8 / 8 / 10 / 11 / 11 (92 in total).

## Key findings
- **MoF**
  - Only one operation in the windows: the 25 Nov switch.
    - The offer was first dated by PAP on 23 Nov at 15:09 → R24.
    - Results: ISBnews 25 Nov 12:27 → R26.
    - Sold 2,084.132m (demand 3,290.996m, cover 1.58): WZ1126 972.044 @98.985, PS1026 506.513 @85.61 (3.492%), DS0432 406.132 @85.75 (3.396%), WZ1131 132.441 @97.951, OK0724 67.002 @92.07 (3.161%).
    - Bought back 1,901.95m: WS0922 741.95, WZ1122 670, PS0422 459.5, OK0722 30.5.
    - MoF: about 9% of 2022 gross needs is pre-financed (Skrot 25 Nov 18:20).
  - WZ coupon 2.02% (WIBOR 6M 2.01/2.02/2.04) for 25 Nov 2021-25 May 2022, replacing 0.25% → R23.
  - State Treasury debt about 1,127.0bn at end-October (22 Nov 15:28).
  - Budget surplus 51.89bn after October (26 Nov).
  - December retail-bond rates unchanged (24 Nov).
  - The December supply plan was published on 30 Nov and is excluded.
- **NBP**
  - 17 Nov outright buy: 366.5m (PS1026 250, FPC0328 116.5) out of 2,015.5m offered (ISBnews 15:49 → R18).
  - 29 Nov communique: from December, purchases are made only when market conditions require (PAP 15:24 → R30).
- **MPC**
  - Gatnar wants 2x50bp.
  - Zubelewicz sees 3% as the right level.
  - Kropiwnicki is undecided.
  - Hardt: a hike is "fairly likely" (18 Nov) and hikes must continue (23 Nov).
  - Lon: consider a hold (29 Nov).
  - Glapinski made many comments on the zloty (19/24/25 Nov); the market suspected an FX intervention on 24 Nov.
  - Kightley (24 Nov) spoke along the same lines.
  - The next meeting is on 8 Dec.
- **Banks on December**
  - Santander: 50bp (16 Nov), then 75bp (25/26 Nov), with 3% in H1 2022.
  - Citi: 50bp, with 2.75% in 2022.
  - BOS: 25-50bp (22 Nov) and 25bp base case (29 Nov), with 2.25%.
  - Market pricing: up to 2.5% in December and FRA terminal rate around 3.5% (PFR TFI, 24 Nov).
  - PAP consensus for the November CPI flash: 7.3%.
- **Data, actual vs PAP consensus**

  | Release | Actual | PAP consensus |
  |---|---|---|
  | Core CPI | 4.5 | 4.5 |
  | Wages | 8.4 | 8.7 |
  | Employment | 0.5 | 0.5 |
  | Industrial output | 7.8 | 5.2 |
  | PPI | 11.8 | 10.8 |
  | Construction | 4.2 | 3.3 |
  | Retail sales | 6.9 | 6.4 |
  | M3 | 8.6 | 8.4 |
  | Unemployment | 5.5 | 5.5 (MRPiPS estimate) |

  - Other releases (no PAP consensus): BWUK -23.3; GUS inflation expectations 45.2; ESI 107.1; EC inflation expectations 56.6.
- **Fiscal**
  - Anti-inflation shield (25 Nov), about 10bn:
    - fuel excise cut from 20 Dec;
    - VAT cuts on power and gas for January-March;
    - household allowance.
  - CPI impact estimates:
    - Santander: -0.9 to -1.4pp in Q1 2022;
    - Bielski: -1 to -1.5pp;
    - ING: lowers the Q1 peak, raises CPI later;
    - Citi: temporary only.
- **GPWB**: the TBSP.Index change effective 30 Nov (communique 26 Nov, Last-Modified 17:39 CET → R29).
  - No entries or exits.
  - Unit changes: PS1026 +82,597, OK0722 -146,000, WS0922 -1,281,737. These are the 4 Nov switch; the 25 Nov switch is excluded because it settles 29 Nov.
- **BGK**
  - Cancelled the 29 Nov FPC tender (25 Nov 15:00).
  - Placed 450m of FPC0733 off-tender (26 Nov 14:53).
  - The 2021 cap of 39.7bn is almost used.
  - No PFR bond activity.
- **Risks**
  - Belarus border crisis: clashes and sanctions.
  - KPO still blocked; EC sent conditionality letters on 19 Nov, first dated on 22 Nov.
  - CJEU rulings (16 Nov; Turow AG opinion set for 3 Feb).
  - Covid fourth wave: more than 500k people in quarantine.
  - Omicron (25-29 Nov): risk-off on 26 Nov, with SPW about -25bp and WIG20 -3.9%; restrictions for 1-17 Dec.
  - Ratings: no sovereign action in the windows.
- **Market path (PAP FX/FI afternoon table)**

  | Date | DS1023 | PS1026 | DS0432 | EUR/PLN |
  |---|---|---|---|---|
  | 16 Nov 16:39 | 2.809 | 2.99 | 2.92 | 4.6440 |
  | 17 Nov 17:00 | 2.856 | 3.15 | 3.11 | 4.6552 |
  | 18 Nov 15:40 | 2.902 | 3.26 | 3.25 | 4.6600 |
  | 19 Nov 15:53 | 2.864 | 3.26 | 3.25 | 4.6856 |
  | 22 Nov 16:06 | 2.971 | 3.34 | 3.27 | 4.6864 |
  | 23 Nov 16:27 | 3.06 | 3.51 | 3.39 | 4.6983 |
  | 24 Nov 16:03 | 3.084 | 3.54 | 3.40 | 4.6789 |
  | 25 Nov 16:00 | 3.060 | 3.54 | 3.39 | 4.6700 |
  | 26 Nov 15:40 | 2.801 | 3.28 | 3.13 | 4.7121 |
  | 29 Nov 15:58 | 2.801 | 3.27 | 3.16 | 4.6876 |

  - EUR/PLN 12-year highs: 4.6765 (18 Nov), 4.69 (19 Nov), 4.723 (22 Nov).

## Gaps and flags
These are also listed in `meta.gaps`.
- MoF switch-price communique (24 Nov) and the results communique were not retrieved; prices come from the DB.
- ISBnews prints WZ1126 as 972.047m against 972.044m in the DB. The total matches the DB.
- The NBP announcement of the 17 Nov operation was not retrieved. Santander's "~700m offers not accepted" wording is ambiguous.
- November MPC minutes and voting records: not found in the windows, and the publication date is not established.
- The MoF 2021 rating calendar was not retrieved. No sovereign action was found.
- EC conditionality letters are placed in R23. If a PAP item from 19 Nov exists, they would belong in R22.
- Consensus differs between sources (PAP / ISBnews / Santander); all are recorded.
- The two Skuza figures for the JST surplus (>30bn vs 23.40bn) are inconsistent.
- Millennium, PKO and Pekao dailies were not fetched; they appear only through PAP quotes.
- Post-window items are excluded:
  - 30 Nov CPI flash, Q3 GDP structure and December plan;
  - 8 Dec MPC;
  - 9 Dec Glapinski statement on purchases;
  - BGK December calendar.
- The master's note that 17 Nov was the "last 2021 NBP operation" was not used in any wording.
