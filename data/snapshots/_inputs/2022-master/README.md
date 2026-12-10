# H1 2022 master data (session D)

Status: IN PROGRESS (groups are pushed as they are finished; `READY` appears when everything except `hindsight/` is done).
Covers 24 Aug 2020 - 30 Jun 2022 (extends `_inputs/2021-master/`, same file set and schemas). All times Warsaw.

| File | Status | Content |
|---|---|---|
| `calendar_2022H1.json` | sessions done; holidays/CB pending | 124 report rows (R, C, I, window, T+2, tz, NY gap, entry-seed roles), non-session weekdays, BondSpot fixing sessions 24 Aug 2020 - 14 Oct 2022 |
| `fixing_history_2020-08-24_2022-06-30.json` | done | `{date: {_tbsp, ticker: [fix_price, fix_yld]}}`, 465 sessions; 2020-2021 identical to the 2021 master (except `_tbsp`, see below) |
| `bondspot_fixing_full_2020-08-24_2022-06-30.json` | done | full BondSpot fixing rows per session |
| `bonds_master.json` | done | every bond on the fixing 24 Aug 2020 - 30 Jun 2022 + lines sold but never fixed |
| `mof_operations_master.json` | done | every MoF wholesale operation 9 Jul 2020 - 30 Jun 2022 (136 rows; 2020-21 rows identical to the 2021 master), row schema as 2021; `published` null = same-day assumption. No T-bills in the range (Bony_Skarbowe.xls: last sale 27 Apr 2020, next sales from 2025). |

## New lines / redemptions on the BondSpot fixing in H1 2022 (from the archive scan)
- First fixings: DS0432 2022-02-07, PS0527 2022-03-07 (first sale 13 Jan 2022), OK0724 2022-05-02, WZ1127 2022-06-23 (first sale 11 Mar 2022).
  Add each to `bonds_static` from the report whose C >= first fixing (DS0432: R 2022-02-08; PS0527: R 2022-03-08; OK0724: R 2022-05-04).
- Last fixings: PS0422 2022-01-24 (matures 25 Apr), OK0722 2022-04-22 (matures 25 Jul), WS0922 2022-06-22 (matures 23 Sep).
- Sold but never on the fixing to 30 Jun 2022: WS0447 (and WS0437).

## `_tbsp` caveat
The "Wartosc" figure on the BondSpot fixing page is the CURRENT TBSP.Index value (page sidebar), identical on every historical
date; the 2021 master's `_tbsp` / `tbsp_index_close` (2263.31 everywhere) is this artefact. The engine ignores `_tbsp`
(`pit_snapshot` sets it to None); in this master `_tbsp` is null on every date.

Tools: `tools/` (fetch_fix2.py <outdir> <from> <to>; parse_mof.py; build_fix.py; build_bonds22.py; build_cal22.py), run from a scratch
folder holding `dl/bondspot/` and the MoF database.

## MoF operations Jan-Jun 2022 (database)
Switch auctions (AZ, with O buyback legs + ZG non-competitive legs): 13 Jan, 11 Feb, 11 Mar, 12 May, 10 Jun. Sale auctions (AS + SD):
27 Jan, 24 Feb, 24 Mar, 12 Apr, 21 Apr, 26 May, 23 Jun. Non-market transfers (OB): 1 Mar, 21 Mar, 29 Mar, 6 Apr (+ Dec 2021).
New lines: PS0527 (first sale 13 Jan 2022), WZ1127 (11 Mar 2022). Taps of older lines: PS1024 (12/21 Apr, 23 Jun), WS0428 (12/26 May), DS1030 (10 Jun).
