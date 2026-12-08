# 2021 master data (session D)

Status: complete first version (READY). Refinements, if any, are appended as new commits. All dates Warsaw time.

| File | Content |
|---|---|
| `calendar_2021.json` | 252 report rows (entry seed R=2020-12-30 + 251 sessions of 2021): R, C, I, window, T+2, time zone, NY gap; non-session weekdays; all BondSpot fixing sessions 20 Aug 2020 - 30 Dec 2021 with the TBSP.Index close. |
| `bonds_master.json` | every bond on the BondSpot fixing 20 Aug 2020 - 30 Dec 2021: fixed-rate (`bonds`, bonds_static fields + isin, first_sale, first_fixing, last_fixing, coupon_source, month-end outstanding), WZ/IZ (`floaters_linkers_on_fixing`), and lines sold but never fixed in 2021 (`sold_not_on_fixing`: DS0432, OK0724, WS0447). |
| `fixing_history_2020-08-24_2021-12-30.json` | `{date: {_tbsp, ticker: [fix_price, fix_yld]}}`, same format as `fixing_history.json`. |
| `bondspot_fixing_full_2020-08-24_2021-12-30.json` | full fixing rows per session (bid/ask price and yield, fixing price/yield, ISIN). |
| `floaters_master.json` | WZ lines (Aug 2020 - Dec 2021): coupon periods with MoF notice dates, WIBOR 6M fixings used, settlement-date outstanding; IZ0823 terms + monthly index ratios. Notes in `research/notes_floaters.md`. |
| `index_portfolios_YYYY-MM-DD.json` | 14 TBSP.Index periodic changes (effective 30 Nov 2020 (in force for the 30 Dec 2020 entry seed), 30 Dec 2020 ... 30 Dec 2021), exact `index_portfolios.json` schema; key `TBSP.Index` ONLY. Official stats are null (2021 communiqués printed only the portfolio table; `n` = bonds in table). `published_time` = PDF HTTP Last-Modified (17:22-18:47 on the communiqué date, 3rd session before month-end). PDFs + rulebook in `research/index_pdf/`, notes in `research/notes_index.md`. Units reconcile with the MoF outstanding. |
| `supply_plans.json` | MoF 2021 annual auction calendar (31 Dec 2020), quarterly plans (Q1-Q4), all 12 monthly supply plans (dates, lines, sale ranges, switch source lines) and 19 financing-progress statements, each with published date (+ time where a PAP/ISBnews stamp bounds it). From August 2021 every auction is a switch; Q4 plan: no sales. |
| `quasi_master.json` | 17 guaranteed quasi lines alive in 2021: BGK FPC fixed (FPC0427, FPC0630, FPC0725, FPC0733, FPC1140, FPC0328 new 10 Mar 2021), FPC floater FPC0631 (WIBOR 6M + 0.50%, from 10 May 2021), PFR (PFR0324, PFR0325, PFR0925, PFR0627, PFR0330, PFR0927, PF10927, PFR0827; unlisted PFR1227, PFR0228): terms, every issue with publication date/time, cumulative outstanding path, Catalyst listing dates, BGK/PFR plans, events; row templates in the `quasi_inputs.json` convention. |
| `mof_operations_master.json` | every MoF wholesale operation 9 Jul 2020 - 31 Dec 2021 in the `mof_operations_2025H2.json` row schema (+ isin, maturity, coupon, offer_min/max, switch_price on O rows, `published`). No T-bill operations in this period (last T-bill sale 27 Apr 2020; last T-bill matured 31 Mar 2021). |

Operation codes (MoF database): type S = sale, O = buyback leg of a switch. op AS = sale auction, SD = additional sale (sprzedaż
dodatkowa) after an AS, AZ = switch auction, ZG = non-competitive leg at a switch auction, OB = non-market transfer outside auctions
(to BGK statutory fund, public media compensation, universities, ... - funged into OK0423/OK0724; NOT a market operation), PP = PP0931
(3.0bn, 22 Sep 2021, non-marketable). The 2026 engine counts only AS/AZ as auctions; OB/PP should not appear as auctions in reports.

`published`: null = no dated release checked; MoF results are normally published on the operation day (same-day assumption). Month
sessions place a result in the window of its first dated mention.

Tools: `tools/` (fetch_fix2.py fetches the BondSpot archive; build_*.py build the files from the MoF database and the archive).

## Sub-indices answer
GPW Benchmark published NO 1-3Y / 1-4Y (or any other) Treasury sub-index in 2021: every bond-index communiqué Dec 2019 - Jun 2022 is
"TBSP.Index (Komunikat)" only; GPWB-B1Y3Y/B1Y4Y/B1Y5Y/B3Y5Y/B5Y were launched from the 28 Nov 2022 session (notice cmn_id 1957,
22 Nov 2022) and GPWB-BWZ first appears in Apr 2023. 2021 reports must show TBSP.Index plus rule-based replicas ("TBSP 1-3Y bucket",
"TBSP 1-4Y bucket": TBSP constituents with 1-3Y / 1-4Y to maturity, TBSP units), labelled as replicas, not published indices.
TBSP rules in force (Regulamin version in force from 30.04.2020): fixed-rate and zero-coupon POLGBs with a BondSpot fixing and > PLN 5bn
outstanding; exit when the last 6 months before maturity begin in the following month; holdings 3rd session before month start.

## Known gaps / caveats
- MoF results: `published` null (same-day assumption); WZ notices: page date only (= day of the 3rd WIBOR 6M fixing used).
- TBSP.Index 2021 communiqués carry no official statistics: `official` fields null except `n`; engine must compute stats itself.
- IZ0823 monthly index ratios recomputed from GUS CPI (+-0.00003 vs MoF tables, not retrievable).
- Quasi: NBP purchase-eligibility notices not fetched (nbp.pl blocked); Sep 2021 BGK offer and 22 Sep additional sale missing; PFR0228 executed size unconfirmed.
- Supply plans / CB schedules: most times unknown (dates only); ECB and MNB schedule publication dates not found.
- New fixed-rate lines on the fixing in 2021: OK0423 (first fixing 22 Feb 2021), PS1026 (6 Apr 2021). DS0432, OK0724, WS0447 were sold but never fixed in 2021.
  Redemptions: PS0421 (last fixing 22 Jan), OK0521 (24 Feb), PS0721 (23 Apr), DS1021 (23 Jul), WZ0121 (last fixing 23 Oct 2020).
