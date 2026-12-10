# Floaters (WZ) and linkers (IZ): sources and gaps, Aug 2020 to Dec 2022

This extends `2021-master/research/notes_floaters.md` (all 2020-2021 content is kept unchanged in `floaters_master.json`).
Coverage of the 2022 file: every WZ coupon period with start <= 31 Dec 2022 whose MoF notice was published by Dec 2022;
month-end outstanding through 2022-12-31; IZ0823 index-ratio tables through the January 2023 table (computable 15 Dec 2022).

## WZ lines alive in 2022 (MoF Obligacje_Hurtowe.xlsm, sheet Operacje)
- Jan/Jul: WZ0124, WZ0126. May/Nov: WZ1122 (redeemed 25.11.2022), WZ0524, WZ0525, WZ1126, WZ0528, WZ1129, WZ1131.
- New in 2022: **WZ1127** (PL0000114559, mat. 25.11.2027), first sale 11.03.2022 (switch auction, settles 15.03);
  **WZ0533** (PL0000115028, mat. 25.05.2033), first sale 15.09.2022 (switch auction, settles 19.09).
- No WZ0122, WZ0527 or WZ0532 line exists in the database; WZ1128 first sold 14.03.2023 (out of scope). WZ0121 matured 25.01.2021.
- 2022 operations in WZ: switches buy back WZ1122 (Jan-Nov) and in Jul 2022 also WZ0124 and WZ0524; sales of WZ1126 (Jan-Feb), WZ1131
  (all year), WZ1127 (from Mar), WZ0533 (from Sep); many OB (non-market) transfers in WZ1126/WZ1127/WZ1131/WZ0533, incl. large ones on
  30.12.2022, and two small O/OB rows on 29.12.2022 (WZ1127 -22.229m, WZ1131 -7.410m). OB rows are not auctions (see 2021-master README).
- Outstanding (PLN bn, settlement date) = cumulative sum of SprzedażLubOdkupŁącznie (buyback rows are negative), as in 2021;
  the method reproduces all 2021 values exactly. 0 from maturity.

## WZ coupons 2022 (gov.pl/web/finanse/komunikaty-dlug, list pages 26-31 as of 10.12.2026; local copies in scratchpad dl/floaters/)
| notice page date | period | lines | coupon | WIBOR 6M fixings |
|---|---|---|---|---|
| 20.01.2022 | 25.01-25.07.2022 | WZ0124, WZ0126 | 3.21% (16.05 PLN) | 18.01 3.19, 19.01 3.21, 20.01 3.22 |
| 10.03.2022 | 25.11.2021-25.05.2022 | WZ1127 only | 2.02% | 18/19/22.11.2021 2.01/2.02/2.04 (same as 22.11.2021 notice) |
| 20.05.2022 | 25.05-25.11.2022 | WZ1122, WZ0524, WZ0525, WZ1126, WZ1127, WZ0528, WZ1129, WZ1131 | 6.68% (33.40) | 18.05 6.67, 19.05 6.68, 20.05 6.69 |
| 20.07.2022 | 25.07.2022-25.01.2023 | WZ0124, WZ0126 | 7.30% (36.50) | 18.07 7.30, 19.07 7.30, 20.07 7.29 |
| 12.09.2022 | 25.05-25.11.2022 | WZ0533 only | 6.68% | as 20.05.2022 notice |
| 22.11.2022 | 25.11.2022-25.05.2023 | WZ0524, WZ0525, WZ1126, WZ1127, WZ0528, WZ1129, WZ1131, WZ0533 | 7.56% (37.80) | 18.11 7.58, 21.11 7.56, 22.11 7.54 |
- Record days: 20.07.2022, 22.11.2022, 20.01.2023, 22.05.2023; payment days 25.07.2022 (Mon), 25.11.2022, 25.01.2023, 25.05.2023.
- Rule unchanged: mean of the WIBOR 6M fixings on the 5th/4th/3rd business day before the period start, 2 dp, margin 0
  (all 2022 coupons reproduce: e.g. (7.58+7.56+7.54)/3 = 7.56).
- The 25.01.2023 notice (20.01.2023, 6.99%) is published in 2023 and is NOT in the JSON.
- Timing: gov.pl shows dates only. New in this file: `notice_time` = HTTP Last-Modified of the PDF attachment (approximate upload time,
  Warsaw): 20.01 13:45 CET, 20.05 13:07 CEST, 20.07 13:21 CEST, 22.11 12:14 CET, 10.03 12:32 CET, 12.09 13:01 CEST. The PDF CreationDate
  is the same day 11:11-12:55 (after the ~11:00 WIBOR fixing) except WZ1127 (created 07.03.2022). Last-Modified is not a strict bound
  (the 22.11.2021 PDF shows 30.11.2021, a re-upload). Rule for sessions: known by the evening of the page date.
- New-line notices: the WZ1127 and WZ0533 notices for the running period were published 1 and 3 days before each line's first auction;
  the rate itself was public from the earlier general notice.

## WIBOR 6M cross-check
- stooq.pl / stooq.com (connection reset) and gpwbenchmark.pl (empty reply) were unreachable on 10.12.2026; bankier 403.
- Cross-check source: Santander Bank Polska "Codziennik" PDFs from the erste.pl archive (issue of the next business day, table
  "Stawki WIBOR" = previous day's fixing): issues 19/20/21.01, 19/20/23.05, 19/20/21.07, 21/22/23.11.2022. All 12 fixings in the MoF
  notices match.

## BondSpot fixing (dl/bondspot, 27.12.2021-14.10.2022, holidays as empty files)
- WZ1127: first on the fixing **23.06.2022** (absent 22.06.2022), then every session. So it is on the fixing in H1 2022 for 6 sessions.
- WZ0533: not on the fixing on any session to 14.10.2022.
- WZ1122: last on the fixing 24.08.2022 (still outstanding 15.7bn at end-Sep; matured 25.11.2022).
- All other WZ lines and IZ0823 are on every session. `last_fixing` in the JSON = last fixing <= 2022-06-30 (master range);
  `fixing_note` gives the whole scanned range.

## IZ0823
- Method unchanged (issue letter 28/2008; W chain, 3-month lag, linear daily interpolation, WB 115.14238). The chain continues
  from W(Nov 2021)=156.07013 with GUS m/m CPI from the GUS CSV "miesięczne wskaźniki cen towarów i usług konsumpcyjnych od 1982 roku"
  (stat.gov.pl, downloaded 10.12.2026), each W rounded to 5 dp. `W_monthly_computed` lists W for Oct 2021 to Oct 2022.
- Same caveat as 2021: these are reconstructed values, about ±0.00003 vs the MoF tables, which were not retrieved.
- Each month carries `cpi_m2_release` (GUS flash and final release dates, from stat.gov.pl/kalendarium/MM-YYYY.html) and
  `computable_from`, the final release of the m-2 CPI at 10:00 (GUS standard time, assumed; the kalendarium gives dates only).
- GUS releases (reference month: flash date (m/m) / final date (m/m)):
  - Sep21: 01.10 (100.6) / 15.10.2021 (100.7)
  - Oct21: 29.10 (101.0) / 15.11 (101.1)
  - Nov21: 30.11 (101.0) / 15.12.2021 (101.0)
  - Dec21: 07.01.2022 (100.9) / 14.01 (100.9)
  - Jan22: no flash (basket change); preliminary data 15.02 (101.9), which is still the value in the GUS series
  - Feb22: no flash in the calendar / 15.03 (99.7)
  - Mar22: 01.04 (103.2) / 15.04 (103.3)
  - Apr22: 29.04 (102.0) / 13.05 (102.0)
  - May22: 31.05 (101.7) / 15.06 (101.7)
  - Jun22: 01.07 (101.5) / 15.07 (101.5)
  - Jul22: 29.07 (100.4) / 12.08 (100.5)
  - Aug22: 31.08 (100.8) / 15.09 (100.8)
  - Sep22: 30.09 (101.6) / 14.10 (101.6)
  - Oct22: 31.10 (101.8) / 15.11 (101.8)
  - Nov22: 30.11 (100.7) / 15.12.2022 (100.7)
  - Mar22 and Jul22 flash m/m differ from the final values. For those months the table is exact only from the final release.
- Payment 25.08.2022: SI = 1.50619 (computed), interest about 41.42 PLN per 1000, computable from 15.07.2022.
  The final period runs 25.08.2022-25.08.2023 (record day 22.08.2023, inferred).
- Outstanding: 3.889 bn nominal through 2022. There are no IZ0823 operations, and no other IZ line was alive in 2022 (IZ0836 was first sold in 2024).

## Gaps
- No exact notice publication times (gov.pl shows dates only). The times given are approximate and come from the attachment Last-Modified.
- WZ issue letters were not retrieved. Margin 0 is inferred from coupon = WIBOR mean.
- The MoF IZ0823 index-ratio tables for 2022 were not retrieved, so the values are reconstructed.
