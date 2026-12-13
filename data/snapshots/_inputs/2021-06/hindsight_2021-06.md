# Hindsight June 2021 (M06): what the reports said vs what happened

Hindsight file: it uses data published after each report date (BondSpot fixings to end-September 2021, Santander daily IRS closes for the horizon dates in research/irs_hindsight_horizons.json). It is never shown inside a report. Method: src/hindsight.py docstring (entry = C close, horizons R+1M / R+3M, excess over the report's repo rate, flat = |excess| < 0.10%).

| Idea type | n | 1M worked/failed/flat/n.a. | 1M avg excess % | 3M worked/failed/flat/n.a. | 3M avg excess % |
|---|---|---|---|---|---|
| carry | 21 | 15/1/5/0 | 0.4694 | 8/6/7/0 | 0.031 |
| rv_switch | 21 | 7/3/11/0 | 0.0407 | 18/0/3/0 | 0.1922 |
| asw_long | 21 | 11/9/1/0 | 0.006 | 21/0/0/0 | 0.6515 |
| floater | 21 | 21/0/0/0 | 0.3794 | 21/0/0/0 | 0.6041 |
| linker | 21 | 0/7/14/0 | -0.0485 | 21/0/0/0 | 0.9993 |
| hedged_bund | 21 | 0/0/0/21 | None | 0/0/0/21 | None |
| sub1y | 8 | 0/0/8/0 | -0.0053 | 0/0/8/0 | 0.0121 |

hedged_bund is n/a: it needs core.json snapshots dated at the July/September horizons, so it will be filled when the coordinator re-runs all months after the merge. sub1y: "avoid" ideas are scored with the sign reversed.

## What the reports said at the time
- The NBP was at 0.10% with QE. The 9 Jun statement restored "stabilises inflation at target" and Glapinski (11 Jun) called normalisation "much too early": any hikes would come only after QE ends, around mid-2022.
- FRAs priced about 40-60bp of hikes within 12 months. May CPI was 4.7% (core 4.0%). The 16 Jun NBP outright buy was small (PLN 2.03bn of 5.64bn offered).
- June supply was light: two switches with net new supply of about +0.5bn in total, and no sale auction.
- The rule-based ideas were the same through most of the month:
  - Carry in the 4-5Y sector (DS0725/DS0726/PS0425/PS1024).
  - Relative-value switches: sell OK0423 for PS0123 early in the month, then sell PS0425 for DS0725.
  - WZ floaters (WZ1131/WZ1129) for spread without duration.
  - An asset-swap long in DS1030, rated "wait".
  - IZ0823 against its nominal neighbour, rated "wait".
  - Avoid the hedged 1Y Bund and sub-1Y bills.

## What happened
- **July:** the MPC held on 8 Jul. The 10Y POLGB (DS1030) rallied from 1.77% (29 Jun) to 1.57% (30 Jul), with the 4-5Y sector down 20-30bp. Every 1M carry idea from 2 Jun onward gained, 15 of 21 by more than 0.10% over repo.
- **September:** CPI rose to 5.4% (Aug flash) and 5.8% (Sep flash), and yields reversed. On 30 Sep DS1030 was at 2.05% and OK0423 at 0.68%; the first NBP hike came on 6 Oct, after every 3M horizon. 3M carry was therefore mixed (8 worked, 6 failed): mid-June entries, made after the post-Glapinski rally, lost.
- **Floaters** worked in every report at 1M and 3M (+0.38% / +0.60% average): no rate duration while rate-hike risk was building.
- **Linker:** flat or failed at 1M, but worked in every report at 3M (+1.0% average) as CPI indexation ran at 4.4-5.5% against a breakeven of about 3.6%.

## Most useful conclusions
1. **No-duration and inflation-protected ideas were the robust ones.** WZ floaters worked 21 of 21 at both horizons, and IZ0823 worked 21 of 21 at 3M. With CPI at 4.7% and a dovish NBP that the market partly disbelieved (FRAs ~50bp), owning the WIBOR reset and CPI indexation paid. The linker's breakeven (3.6-3.7%) was well below realised inflation.
2. **Carry on an unchanged curve was right at 1M and a coin-flip at 3M.** The report's "risks" lines (the July projection, CPI above the band, a quiet NBP taper) identified what turned it, so carry ideas should come with a horizon. 4-5Y carry worked best when bought after sell-offs (early June, late June) and worst after the 10-11 Jun rally.
3. **The RV switch and the DS1030 asset swap paid at 3M (18 of 21 and 21 of 21) but were mostly flat at 1M.** The rich/cheap residuals (PS0425 rich, DS0725 cheap) and the negative long-end ASW mean-reverted slowly. They suit a 3M horizon, not a 1-month one. The asset-swap "wait" was too cautious: paying IRS against DS1030 gained about 0.65% on average at 3M as swaps sold off more than bonds.
