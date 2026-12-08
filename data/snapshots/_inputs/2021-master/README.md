# 2021 master data (session D)

Status: work in progress (see READY when complete). All dates Warsaw time.

| File | Content |
|---|---|
| `calendar_2021.json` | 252 report rows (entry seed R=2020-12-30 + 251 sessions of 2021): R, C, I, window, T+2, time zone, NY gap; non-session weekdays; all BondSpot fixing sessions 20 Aug 2020 - 30 Dec 2021 with the TBSP.Index close. |
| `bonds_master.json` | every bond on the BondSpot fixing 20 Aug 2020 - 30 Dec 2021: fixed-rate (`bonds`, bonds_static fields + isin, first_sale, first_fixing, last_fixing, coupon_source, month-end outstanding), WZ/IZ (`floaters_linkers_on_fixing`), and lines sold but never fixed in 2021 (`sold_not_on_fixing`: DS0432, OK0724, WS0447). |
| `fixing_history_2020-08-24_2021-12-30.json` | `{date: {_tbsp, ticker: [fix_price, fix_yld]}}`, same format as `fixing_history.json`. |
| `bondspot_fixing_full_2020-08-24_2021-12-30.json` | full fixing rows per session (bid/ask price and yield, fixing price/yield, ISIN). |
| `floaters_master.json` | WZ lines (Aug 2020 - Dec 2021): coupon periods with MoF notice dates, WIBOR 6M fixings used, settlement-date outstanding; IZ0823 terms + monthly index ratios. Notes in `research/notes_floaters.md`. |
| `mof_operations_master.json` | every MoF wholesale operation 9 Jul 2020 - 31 Dec 2021 in the `mof_operations_2025H2.json` row schema (+ isin, maturity, coupon, offer_min/max, switch_price on O rows, `published`). No T-bill operations in this period (last T-bill sale 27 Apr 2020; last T-bill matured 31 Mar 2021). |

Operation codes (MoF database): type S = sale, O = buyback leg of a switch. op AS = sale auction, SD = additional sale (sprzedaż
dodatkowa) after an AS, AZ = switch auction, ZG = non-competitive leg at a switch auction, OB = non-market transfer outside auctions
(to BGK statutory fund, public media compensation, universities, ... - funged into OK0423/OK0724; NOT a market operation), PP = PP0931
(3.0bn, 22 Sep 2021, non-marketable). The 2026 engine counts only AS/AZ as auctions; OB/PP should not appear as auctions in reports.

`published`: null = no dated release checked; MoF results are normally published on the operation day (same-day assumption). Month
sessions place a result in the window of its first dated mention.

Tools: `tools/` (fetch_fix2.py fetches the BondSpot archive; build_*.py build the files from the MoF database and the archive).
