# H1 2022 in hindsight: what the 124 daily reports said vs what happened

Hindsight only. This file uses data published after each report date (BondSpot fixings to 14 Oct 2022, PLN IRS from the Santander
daily tables to 14 Oct 2022, later NBP decisions and CPI prints). None of it appears inside a report; the reports use only what was
published before their cut-off.

Scores come from `src/hindsight.py`, re-run by the coordinator after the merge on all 124 snapshots (`hindsight/hindsight_2022-MM.json`,
aggregate `hindsight/hindsight_2022H1.json` from `tools/aggregate_hindsight.py`). Each month's narrative, written by its session before
the merge, is in `_inputs/2022-MM/hindsight_2022-MM.md`. The re-run fills the asset-swap and hedged-Bund items that the month sessions could
not score (their horizons fell in another month), so some numbers differ from the month files.

## The half-year in one paragraph

The series opens at the 30 Dec 2021 close with the NBP at 1.75% and the 2Y (DS1023) at 3.33%, the 5Y (PS1026) at 3.95% and the 10Y (DS1030)
at 3.61%. The FRA strip priced about 155bp of hikes over 12 months.
- The NBP then hiked at every meeting: +50bp (4 Jan), +50bp (8 Feb), +75bp (8 Mar), +100bp (6 Apr), +75bp (5 May), +75bp (8 Jun), to 6.00%.
- CPI went from 8.6% (Dec) to 9.2% (Jan), 10.9-11.0% (Mar), 12.4% (Apr) and 13.9% (May).
- Russia invaded Ukraine on 24 Feb (in the reports from 25 Feb): risk-off, a weaker zloty, an energy shock.
- The front end peaked at the 20 Jun close (2Y OK0724 8.38%, 5Y PS0527 8.42%, 10Y DS0432 8.06%), with FRAs pricing 185bp more. It then
  rallied as global recession fears grew. The series closes at the 29 Jun close: 2Y 7.97%, 5Y (DS0727) 7.47%, 10Y 7.08%.
- After H1 (hindsight data): the NBP slowed to +50bp (7 Jul) and +25bp (7 Sep), then paused at 6.75%: well below the ~8% the June front end priced.

## Scores by idea type and month

Excess return in % over repo (for switches, over the sold bond; for the linker, over its nominal neighbour); worked/failed = beyond
+/-0.10%. 'avoid' ideas are sign-reversed.

### 1M horizon

| Idea type | 01 | 02 | 03 | 04 | 05 | 06 | H1 |
|---|---|---|---|---|---|---|---|
| carry | -0.55 (5W/15F) | -2.56 (0W/20F) | -2.20 (0W/23F) | -0.27 (11W/8F) | -1.71 (5W/16F) | +0.37 (10W/10F) | **-1.18 (31W/92F)** |
| rv_switch | +0.05 (7W/3F) | +0.11 (10W/1F) | +0.17 (16W/4F) | +0.29 (13W/3F) | +0.20 (16W/2F) | +0.28 (16W/1F) | **+0.18 (78W/14F)** |
| asw_long | +0.93 (15W/5F) | -2.00 (1W/19F) | -0.71 (9W/14F) | +1.14 (19W/0F) | +1.89 (19W/0F) | -0.21 (9W/9F) | **+0.13 (72W/47F)** |
| floater | +0.23 (11W/7F) | -1.93 (0W/20F) | -0.28 (3W/14F) | +0.74 (16W/0F) | -0.43 (7W/12F) | -0.16 (8W/12F) | **-0.31 (45W/65F)** |
| linker | +0.57 (13W/0F) | +1.79 (20W/0F) | +1.78 (22W/0F) | +1.05 (18W/0F) | +0.70 (20W/0F) | -0.03 (9W/9F) | **+1.00 (102W/9F)** |
| hedged_bund | +0.37 (17W/2F) | +1.05 (16W/4F) | -0.36 (4W/19F) | -0.08 (7W/7F) | +0.50 (15W/2F) | n/a | **+0.28 (59W/34F)** |

### 3M horizon

| Idea type | 01 | 02 | 03 | 04 | 05 | 06 | H1 |
|---|---|---|---|---|---|---|---|
| carry | -4.94 (0W/20F) | -4.66 (0W/20F) | -3.27 (0W/23F) | -0.99 (5W/13F) | +0.19 (10W/10F) | +1.56 (20W/0F) | **-2.01 (35W/86F)** |
| rv_switch | -0.22 (2W/16F) | -0.19 (3W/14F) | +0.59 (15W/8F) | +0.66 (19W/0F) | +0.41 (18W/2F) | +0.17 (13W/2F) | **+0.24 (70W/42F)** |
| asw_long | -0.35 (6W/10F) | -0.32 (6W/13F) | +2.98 (21W/0F) | +1.65 (18W/0F) | +2.84 (21W/0F) | +1.21 (18W/1F) | **+1.36 (90W/24F)** |
| floater | -2.67 (0W/20F) | -2.62 (0W/20F) | -0.10 (8W/14F) | +0.05 (6W/12F) | -0.06 (6W/12F) | +0.14 (10W/8F) | **-0.85 (30W/86F)** |
| linker | +4.43 (20W/0F) | +4.92 (20W/0F) | +3.54 (22W/0F) | +1.02 (17W/0F) | +0.17 (11W/6F) | +0.38 (16W/1F) | **+2.43 (106W/7F)** |
| hedged_bund | +0.82 (13W/7F) | +1.03 (16W/4F) | -0.36 (4W/17F) | n/a | n/a | n/a | **+0.48 (33W/28F)** |

hedged_bund needs `core.json` of a snapshot at the horizon, so it is n/a where the horizon falls after 30 Jun 2022.

### Verdicts by the status the report gave

| Status | 1M worked/failed/flat/n.a. | 3M worked/failed/flat/n.a. |
|---|---|---|
| go | 201/173/49/11 | 168/214/23/29 |
| wait | 174/56/8/10 | 196/31/13/8 |
| avoid | 12/32/6/12 | 0/28/0/34 |

The labels were inversely informative: 'wait' ideas (the linker and the asset-swap long, which the engine always marks 'wait') worked
far more often than 'go' ideas (carry, floater, most switches).

## Did the 2021 review's rules hold up, and what would have worked? (ex-ante tests)

`tools/gate_tests.py` takes signals only from each report: NBP reference rate, the FRA-priced 12M move and its change over the
previous 10 reports (the 2021 series supplies the January lookback), latest CPI y/y and the linker breakeven. The outcomes are the scores above.
The 2021 rules were written before H1 2022 was scored, so tests 1 and 2 are out of sample.

**1. The 2021 carry rule (downgrade carry when CPI > 3.5% and the FRA strip rose over the last two weeks) did not help.**
CPI was above 3.5% in every report, so the rule reduces to "FRA rising".

| Carry 'go' subset | Reports | 1M avg / worked-failed | 3M avg / worked-failed |
|---|---|---|---|
| all H1 2022 reports | 124 | -1.18% / 31-92 | -2.01% / 35-86 |
| FRA rising over 10 reports (rule: downgrade) | 54 | -0.75% / 18-35 | -1.74% / 20-33 |
| FRA not rising (rule: keep 'go') | 70 | -1.50% / 13-57 | -2.22% / 15-53 |

The entries the rule would have kept lost more than the ones it would have dropped. Month by month the two groups did about
the same (for example March: -3.38% rising, -3.18% not rising at 3M). A two-week change in FRA pricing told nothing about carry.

**2. The 2021 linker rule (promote the linker to 'go' when CPI minus breakeven > 1pp) worked.**

| Linker subset | Reports | 1M avg / worked-failed | 3M avg / worked-failed |
|---|---|---|---|
| CPI minus breakeven > 1.0pp (rule: promote to 'go') | 115 | +0.95% / 93-9 | +2.42% / 97-7 |
| CPI minus breakeven <= 1.0pp | 9 | +1.57% / 9-0 | +2.51% / 9-0 |

CPI ran 0.6-5.4 points above the breakeven (5.8-9.3%), so the rule would have said 'go' in 115 of 124 reports and been right
in 97 of the 104 scored at 3M. In this cycle the threshold did not discriminate (the other 9 reports worked too): the linker was cheap all half-year.

**3. What did separate carry winners from losers: the NBP rate implied 12 months ahead** (reference rate + "12M FRAs price",
both printed in each report). In sample: the thresholds were read after the fact.

| Implied NBP rate in 12M, at entry | Reports | 1M avg / worked-failed | 3M avg / worked-failed |
|---|---|---|---|
| below 5% | 55 | -1.78% / 5-50 | -4.41% / 0-55 |
| 5% - 6.5% | 47 | -1.22% / 14-33 | -0.89% / 15-29 |
| 6.5% and above | 22 | +0.43% / 12-9 | +1.59% / 20-2 |

The size of the priced move alone did not separate them (125-175bp priced: 19 worked / 69 failed at 3M; below 125bp: 15/17).
Caveat: one hiking cycle and 124 overlapping observations. Treat the ~6.5% end-point as a hypothesis to test out of sample
(H2 2022, the 2026 series), not as a proven rule. In 2021 the implied end-point never exceeded 3.5%, and carry lost all year,
which is consistent with it.

## Compared with 2021

- 2021 (`_inputs/2021/HINDSIGHT_2021.md`): carry -2.30% at 3M (22W/222F), RV switches +0.27% (184W/30F), linker +1.96% (219W/0F).
- H1 2022: carry -2.01% (35W/86F), RV switches +0.24% (70W/42F), linker +2.43% (106W/7F), asw_long +1.36% (90W/24F).
- The same three conclusions hold across eighteen months of a hiking cycle: outright carry loses while the market under-prices the
  central bank; same-duration switches make a small, steady gain; the inflation-linked IZ0823 is the best rule-based idea.
- New in 2022: carry turned positive once the implied end-point reached ~6.5% (May-June); asset-swap longs paid from March as bonds
  cheapened against swaps; floaters lost in the risk-off quarter (discount margins widened faster than coupons reset).

## What was useful (what a reader could have acted on at the time)

1. **Inflation protection.** IZ0823 vs its nominal neighbour worked in 106 of 113 scored reports. Its breakeven (6.9-8.8% from March) sat 2-4 points below
   the NBP's own March projection (10.8% for 2022) and below the latest CPI: visible on the day, in the report.
2. **The implied end-point of the NBP path, not the carry table, decided outright duration.** Below ~5% every carry entry lost at 3M; at ~6.5%
   and above, 20 of 22 won. The 2021 "FRA rising" gate did not help.
3. **Same-duration rich/cheap switches**, especially into the newly supplied benchmark (sell DS0727 / buy PS0527 from 11 Mar), were the steadiest idea
   across regimes.
4. **Floaters protect against rate repricing only while spreads hold.** In February-March, WZ discount margins widened with risk-off and supply
   and outweighed the higher coupons; the floater ahead of the known 25 May reset (April entries) was the exception.
5. **Engine rules to revisit for live use** (not changed in the series, to keep it free of hindsight): the linker and asset-swap ideas are
   hard-coded 'wait' whatever their numbers say; the carry idea has no condition on the priced policy path.

## Data notes

- PLN IRS at the horizon: from the H1 snapshots, else `_inputs/2022-master/hindsight/irs_horizons_2022-07_2022-10.json` (71 of 75 sessions;
  14 Jul, 2 Sep, 16 Sep and 22 Sep missing).
- Linker CPI: the latest CPI known at the horizon snapshot, else the report's own CPI (horizons after June).
- March correction before scoring: the March reports' linker CPI scenarios now follow the NBP March projection from R 9 Mar (see
  `_inputs/2022-03/NOTES.md`); the linker's status is 'wait' in every report regardless.
