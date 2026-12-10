# H1 2022 master data (session D)

Status: complete first version (READY) for everything except `hindsight/` (in progress: fixings 1 Jul - 14 Oct 2022 and PLN IRS Jul - Oct 2022 already present).
Covers 24 Aug 2020 - 30 Jun 2022 (extends `_inputs/2021-master/`, same file set and schemas). All times Warsaw.

| File | Status | Content |
|---|---|---|
| `calendar_2022H1.json` | done | 124 report rows (R, C, I, window, T+2, tz, NY gap, entry-seed roles), non-session weekdays, BondSpot fixing sessions 24 Aug 2020 - 14 Oct 2022; PL/US/UK/DE/CZ/HU 2022 holidays; NBP/ECB/FOMC/CNB/MNB/BoE 2022 schedules as first published + dated changes (notes: `research/notes_calendar.md`) |
| `fixing_history_2020-08-24_2022-06-30.json` | done | `{date: {_tbsp, ticker: [fix_price, fix_yld]}}`, 465 sessions; 2020-2021 identical to the 2021 master (except `_tbsp`, see below) |
| `bondspot_fixing_full_2020-08-24_2022-06-30.json` | done | full BondSpot fixing rows per session |
| `bonds_master.json` | done | every bond on the fixing 24 Aug 2020 - 30 Jun 2022 + lines sold but never fixed |
| `index_portfolios_YYYY-MM-DD.json` | done | 7 TBSP.Index changes in force for H1 2022 reports: 2021-12-30 (copy of 2021), 2022-01-31, 02-28, 03-31, 04-29, 05-31, 06-30; key TBSP.Index only; official stats null (none printed); `published_time` = PDF HTTP Last-Modified (17:17-18:05). Entries: DS0432 (Feb), PS0527 (Mar), OK0724 (May); exits: WS0922 (after 28 Feb), PS0123 (after 30 Jun); no change of composition in Jan and Apr - see each file's changes_vs. New Regulamin (res. 9/2022 of 21 Jan 2022, in force 20 Feb 2022, on the website by 27 Jan 12:45): only change = closing value 17:15 -> 17:20 (applied from 20 Jan per notice 20 Jan 17:39); eligibility, PLN 5bn threshold, exit rule and holdings date unchanged, so replica buckets keep their rule. No sub-indices in H1 2022. Units match MoF outstanding (settlement basis) except Mar 2022 DS0432/PS0527 (+29 Mar OB transfers counted). Notes: `research/notes_index.md`. |
| `floaters_master.json` | done | WZ lines alive in 2022 (WZ0124, WZ0126, WZ1122, WZ0524, WZ0525, WZ1126, WZ1127 new 11 Mar 2022, WZ0528, WZ1129, WZ1131; WZ0533 first sold 15 Sep 2022 = post-H1, never in H1 reports): coupon periods to Dec 2022 with MoF notice page dates (time = attachment upload, approx.), the 3 WIBOR 6M fixings: 25 Jan 2022 3.21% (notice 20 Jan), 25 May 2022 6.68% (20 May), 25 Jul 2022 7.30% (20 Jul), 25 Nov 2022 7.56%; WZ1127 first period 2.02% (notice 10 Mar 2022). Month-end outstanding to Dec 2022 (use only month-ends <= C). IZ0823 index ratios to Jan 2023 from GUS CPI with each CPI release date (a ratio is usable only from its GUS release). Use only periods/notices with notice_published <= window_to(R). Notes: `research/notes_floaters.md`. |
| `supply_plans.json` | done | 2022 annual auction calendar (31 Dec 2021, 23 dates), Q1/Q2/Q3 plans (31 Dec 12:03, 31 Mar 15:02, 30 Jun 15:08), monthly plans Jan-Jul 2022 (no T-bills in H1 2022), 15 financing-progress statements (Oct 2021 - Jun 2022: ~46% at end-2021 ... 84%), budget context (act: net 58.24bn, gross 221.95bn; no needs revision published by 30 Jun). Gaps: no times for the annual calendar, July plan and two statements; final auction offers (2 days before each auction) not collected (month sessions). Notes: `research/notes_plans.md`. |
| `quasi_master.json` | done | 17 BGK FPC / PFR lines (no new PLN line in H1 2022); only FPC sale 18 May 2022 (offer 16 May 15:09, result 18 May 12:24, SD 14:44; ISBnews upper bounds); cancelled optional auctions 15 Dec 2021, 27 Apr, 15 Jun 2022; no PFR activity; Fundusz Pomocy EUR 100m placement (Apr/May 2022) has no dated in-window report: do not use. CORRECTION: outstanding paths now include same-day additional sales (PLN 6.40bn on FPC lines in 2020-21 that the 2021 master missed; old paths kept as `outstanding_path_2021_master_auction_only`). Gaps: Jan/Feb 2022 BGK calendars, 18 May prices/yields, FPC0631 coupons from 12 Dec 2021 / 12 Jun 2022. Notes: `research/notes_quasi.md`. |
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

## Hindsight-only (never read when building a report)
`hindsight/fixing_history_2022-07-01_2022-10-14.json` (75 sessions), `hindsight/irs_horizons_2022-07_2022-10.json` (71 of 75 sessions;
missing 14 Jul, 2 Sep, 16 Sep, 22 Sep 2022 - see `hindsight/notes_irs.md`).

## Known gaps / caveats
- MoF results: `published` null (same-day assumption); WZ notices: page date + attachment upload time (approx.).
- TBSP.Index 2022 communiques carry no official statistics (`official` null except `n`).
- IZ0823 ratios recomputed from GUS CPI (+-0.00003).
- Quasi: 2021 master FPC outstanding understated (missing additional sales), corrected here; see quasi notes.
- CB schedules: ECB/MNB schedule publication dates unknown; see `research/notes_calendar.md`.
