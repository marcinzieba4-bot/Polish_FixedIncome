# 2021 in hindsight: what the 251 daily reports said vs what happened

Hindsight only. This file uses data published after each report date (BondSpot fixings to 8 Apr 2022, Santander daily
IRS tables to 8 Apr 2022, the later NBP decisions and CPI prints). None of it appears inside a report; the reports
themselves use only what was published before their cut-off.

Scores come from `src/hindsight.py`, re-run after the merge on all 251 rebuilt snapshots
(`hindsight/hindsight_2021-MM.json`). Each month's narrative, written by its session before the merge, is in
`_inputs/2021-MM/hindsight_2021-MM.md`. Its numbers can differ slightly from the re-run: asset-swap and hedged-Bund items
were n/a there, and the floater rows were refreshed.

## The year in one paragraph

The reports started 2021 at record-low yields: 2Y 0.01%, 5Y 0.41% and 10Y 1.23% (DS1030) at the 30 Dec 2020 close.
The NBP was at 0.10% with QE and FRAs priced small cuts. The MPC and Glapinski said "no hikes this term" until autumn.
The market disagreed early:
- FRAs priced about 15bp of hikes by end-February, 45bp by mid-May, 60-70bp in summer and 100bp by end-September.
- CPI went from 2.4% (Dec 2020) to 4.3% (Apr), 5.5% (Aug) and 7.7-7.8% (Nov).
- The NBP then hiked by 40bp (6 Oct), 75bp (3 Nov) and 50bp (8 Dec), to 1.75%, followed by 2.25% in Jan 2022 and more.

By the 29 Dec 2021 close the 2Y was at 3.31%, the 5Y at 4.04% and the 10Y at 3.59%, a 230-360bp sell-off in twelve
months. Every duration-long idea lost over three months except those entered in May-June.

## Scores by idea type and month

Excess return in % over repo (for switches, over the sold bond; for the linker, over its nominal neighbour); worked/failed
= beyond +/-0.10%.

### Average excess return %, 1M horizon (worked/failed count; 'avoid' ideas sign-reversed)

| Idea type | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | Year |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| carry | -0.82 (1W/15F) | -1.03 (1W/19F) | +0.12 (14W/5F) | -1.47 (0W/18F) | -0.54 (6W/12F) | +0.47 (15W/1F) | +0.27 (14W/3F) | -0.56 (0W/22F) | -2.03 (0W/22F) | -2.48 (0W/21F) | -0.37 (4W/12F) | -0.64 (3W/15F) | **-0.75 (58W/165F)** |
| rv_switch | +0.22 (11W/4F) | +0.53 (20W/0F) | +0.02 (2W/0F) | +0.09 (8W/3F) | +0.16 (13W/0F) | +0.04 (7W/3F) | -0.00 (2W/2F) | +0.15 (17W/0F) | -0.04 (4W/10F) | -0.03 (11W/7F) | -0.20 (2W/11F) | +0.54 (20W/1F) | **+0.12 (117W/41F)** |
| asw_long | +1.78 (19W/0F) | +0.69 (15W/0F) | +0.45 (19W/2F) | -1.19 (0W/19F) | -0.62 (4W/13F) | +0.01 (11W/9F) | +0.49 (17W/4F) | +0.22 (15W/4F) | +0.47 (14W/4F) | -1.15 (0W/21F) | -0.30 (7W/11F) | +0.93 (16W/1F) | **+0.15 (137W/88F)** |
| floater | +0.85 (19W/0F) | +0.26 (16W/0F) | +0.38 (23W/0F) | -1.02 (2W/17F) | -0.28 (10W/10F) | +0.38 (21W/0F) | +0.29 (22W/0F) | +0.07 (8W/2F) | -0.50 (7W/14F) | -1.31 (0W/21F) | -0.05 (5W/7F) | +0.32 (20W/0F) | **-0.05 (153W/71F)** |
| linker | +0.85 (19W/0F) | +0.53 (20W/0F) | +0.45 (22W/0F) | +0.22 (12W/5F) | +0.17 (14W/5F) | -0.07 (0W/10F) | +0.36 (22W/0F) | +0.83 (22W/0F) | +1.84 (18W/0F) | +2.11 (11W/0F) | -0.42 (4W/8F) | +1.45 (19W/0F) | **+0.64 (183W/28F)** |
| hedged_bund | +0.01 (0W/0F) | +0.02 (0W/0F) | +0.04 (0W/0F) | -0.05 (0W/3F) | -0.02 (0W/0F) | -0.02 (0W/0F) | -0.04 (0W/0F) | -0.02 (0W/0F) | +0.34 (15W/7F) | -1.25 (1W/20F) | -0.22 (2W/14F) | n/a (0W/0F) | **-0.11 (18W/44F)** |
| sub1y | +0.02 (0W/0F) | -0.00 (0W/0F) | +0.02 (0W/0F) | +0.05 (0W/0F) |  | -0.01 (0W/0F) | +0.00 (0W/0F) |  | +0.55 (3W/0F) |  |  |  | **+0.05 (3W/0F)** |

### Average excess return %, 3M horizon (worked/failed count; 'avoid' ideas sign-reversed)

| Idea type | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | Year |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| carry | -1.55 (0W/19F) | -2.06 (0W/20F) | -1.42 (0W/23F) | -0.99 (0W/20F) | +0.37 (14W/6F) | +0.03 (8W/6F) | -3.05 (0W/22F) | -6.16 (0W/22F) | -4.74 (0W/22F) | -2.79 (0W/21F) | -1.15 (0W/20F) | -3.46 (0W/21F) | **-2.30 (22W/222F)** |
| rv_switch | +0.52 (19W/0F) | +0.61 (18W/0F) | +0.14 (16W/0F) | +0.28 (18W/2F) | +0.29 (19W/1F) | +0.19 (18W/0F) | +0.16 (15W/0F) | +0.21 (17W/0F) | -0.09 (4W/16F) | +0.01 (7W/9F) | +0.34 (15W/2F) | +0.60 (18W/0F) | **+0.27 (184W/30F)** |
| asw_long | +2.83 (19W/0F) | +0.40 (13W/6F) | -1.20 (0W/23F) | -1.81 (0W/20F) | -0.22 (8W/9F) | +0.65 (21W/0F) | +1.34 (22W/0F) | +0.21 (12W/9F) | -0.16 (8W/11F) | -0.10 (9W/11F) | +1.54 (20W/0F) | +0.70 (16W/3F) | **+0.33 (148W/92F)** |
| floater | +1.59 (19W/0F) | -0.05 (8W/10F) | -0.79 (0W/23F) | -0.82 (0W/20F) | +0.33 (12W/5F) | +0.60 (21W/0F) | -0.29 (8W/13F) | -1.90 (0W/22F) | -2.30 (0W/22F) | -1.45 (4W/17F) | +0.25 (14W/0F) | -1.20 (1W/20F) | **-0.54 (87W/152F)** |
| linker | +1.78 (19W/0F) | +1.43 (20W/0F) | +1.00 (23W/0F) | +0.34 (17W/0F) | +0.51 (18W/0F) | +1.19 (21W/0F) | +3.06 (17W/0F) | +4.61 (15W/0F) | +3.32 (21W/0F) | +2.30 (17W/0F) | +0.90 (12W/0F) | +3.76 (19W/0F) | **+1.96 (219W/0F)** |
| hedged_bund | +0.00 (0W/0F) | -0.01 (1W/3F) | +0.04 (14W/3F) | -0.08 (0W/4F) | -0.08 (0W/8F) | -0.08 (0W/7F) | -0.79 (0W/22F) | -1.47 (2W/20F) | +0.61 (14W/7F) | n/a (0W/0F) | n/a (0W/0F) | n/a (0W/0F) | **-0.22 (31W/74F)** |
| sub1y | +0.04 (0W/0F) | +0.02 (0W/0F) | -0.01 (0W/0F) | -0.00 (0W/0F) |  | +0.01 (0W/0F) | +0.07 (1W/0F) |  | +0.81 (3W/0F) |  |  |  | **+0.07 (4W/0F)** |

### Verdicts by the status the report gave

| Status | 1M worked/failed/flat/n.a. | 3M worked/failed/flat/n.a. |
|---|---|---|
| go | 337/277/179/5 | 323/398/70/7 |
| wait | 327/116/43/23 | 368/98/14/29 |
| avoid | 5/44/176/17 | 4/74/108/56 |

## What the reports got right and wrong

1. **The status ranking was upside down in 2021.** Ideas rated "wait" averaged +1.08% excess at 3M and "go" ideas -0.77%.
   The "wait" ideas were the IZ0823 linker and the DS1030 asset-swap long; the "go" ideas were carry, switches and floaters.
   The rules were tuned for a stable-rate regime. 2021 was a regime change, and the reports' own macro text documented it
   every week.
2. **Carry per unit of risk on an unchanged curve was the worst rule.** It said "go" in all 251 reports: 58 worked and
   165 failed at 1M; 22 worked and 222 failed at 3M, averaging -2.30%. It picked the 1-5Y sector, where the repricing hit
   hardest. It worked only in March, June and July at 1M, and in May at 3M (entries after the May sell-off).
3. **The IZ0823 linker against DS1023 was the best idea, yet it was only ever "wait".** It worked in 219 of 224 scored 3M
   cases and never failed (average +1.96%; +3.1% in H2). The reports showed a breakeven (CPI needed to match the nominal bond) of 3-5%
   while realised CPI ran from 2.4% to 8.6%.
4. **Same-duration RV switches were the reliable "go".** They worked 184 times and failed 30 at 3M (+0.27%). They failed
   only in September-October, when 50-100bp level moves swamped 5-10bp rich/cheap gaps. Examples: WS0429 -> WS0428,
   OK0423 -> PS0123, PS0425 -> DS0725.
5. **WZ floaters were not "no-duration" in a hiking cycle.** They gained in H1 (+0.10% at 3M) but lost in H2 (-1.17% at
   3M). The coupons were fixed at 0.25% six months earlier, so prices fell while WIBOR 6M rose from about 0.26% in summer to about 2.7% by early January 2022,
   until the 25 Nov reset to 2.02%. The November entries, made after that reset, worked at 3M (+0.25%).
6. **The DS1030 asset-swap long ("wait") paid on average (+0.33% at 3M, 148 worked / 92 failed).** It lost in March-April
   and October, when swaps lagged bonds. It won in January, June-July and November-December, when IRS sold off more than
   bonds.
7. **"Avoid" was right on sub-1Y bills but wrong on the hedged Bund in H2.** In the PLN cash slot, a 1Y Bund hedged into
   PLN beat the 1Y POLGB by 0.45% at 1M and 1.38% at 3M in H2. The reports mostly rated it "avoid", because the
   FX-hedged pickup looked small against a POLGB yield that was about to reprice.
8. **FRAs were a floor, not a cap.** In September the strip priced 75-100bp within 12M; the NBP delivered 165bp within
   three months and 340bp within six (3.50% in March 2022).

## Would a gate built from the reports' own numbers have helped? (ex-ante test)

Signals taken from each report only: FRA-priced NBP move and its change over the previous 10 reports, latest CPI y/y,
and the linker breakeven.

| Carry "go" subset | 1M avg / worked-failed | 3M avg / worked-failed |
|---|---|---|
| all 251 reports | -0.75% / 58-165 | -2.30% / 22-222 |
| FRA not rising (10-report change <= 0) | -0.45% / 34-51 | -2.62% / 5-92 |
| FRA rising | -0.92% / 20-84 | -2.52% / 13-94 |
| FRA prices >= 50bp of hikes | -0.93% / 27-91 | -3.03% / 10-109 |
| FRA not rising and CPI <= 3.5% | -0.16% / 12-8 | -1.46% / 0-23 |

| Linker subset | 1M avg / worked-failed | 3M avg / worked-failed |
|---|---|---|
| CPI minus breakeven > 1.0pp (89 reports) | +1.05% / 68-10 | +3.07% / 83-0 |
| CPI minus breakeven <= 1.0pp | +0.38% / 115-18 | +1.31% / 136-0 |

Reading:
- No simple gate made duration carry pay in 2021. The gates only cut the 1M losses. In a year-long repricing, the right
  call was to hold no outright duration: switches, linkers and payer-hedged asset swaps instead.
- The linker gate works as a promotion rule. When latest CPI exceeds the breakeven by more than 1pp, "wait" should become
  "go"; those 89 reports gained 3.07% on average at 3M with no failures.

## Rules to carry forward (for the live dashboard and the 2026 series)

1. **Regime switch on carry.** When CPI is above the NBP band top (3.5%) and the 12M FRA strip has risen over the last
   two weeks, downgrade outright duration carry from "go" to "wait". Express the view through RV switches or payer-hedged
   asset swaps instead.
2. **Promote the linker.** Make the IZ/linker idea "go" when CPI minus breakeven is above 1pp, or when the breakeven sits
   below the upper band of the latest NBP projection.
3. **Price floaters with the coupon lag.** Show the next reset date and the gap between the current coupon and WIBOR 6M,
   and say "no duration" only when that gap is small.
4. **Size RV to the regime.** Require a larger rich/cheap gap (about 10bp or more) when daily level moves are large, as
   in Sep-Oct 2021.
5. **Treat the FRA strip as a floor, not a cap, early in a hiking cycle.** Add a "hikes priced vs CPI gap" line to the
   risk box.
6. **Watch the PLN cash alternative.** When hikes are being priced, prefer bills or a hedged 1Y Bund to a 1Y POLGB.

## Data notes

- Horizons: first BondSpot session on or after R+1M / R+3M. T+2 on both legs. Repo is each report's funding rate.
- n/a cases:
  - hedged Bund at horizons in 2022 (no core.json snapshot after 30 Dec 2021);
  - linker cases where IZ0823 or DS1023 had no fixing price.
- IRS at 2022 horizons: `hindsight/irs_horizons_2021-06_2022-04.json` (merged Santander extracts of the month sessions).
- Fixings in 2022: `_inputs/2021-10/hindsight_inputs/fixing_history_2022-01.json` and
  `_inputs/2021-12/hindsight_fixings_2022-01-03_2022-04-08.json`.
- Year aggregation: `tools/aggregate_hindsight.py` -> `hindsight/hindsight_2021_year.json`.
