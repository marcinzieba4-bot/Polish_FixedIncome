# Hindsight 2021-11 (November 2021 reports; never shown inside a report)

Scored with `src/hindsight.py` from BondSpot fixings (session D master, to 30 Dec 2021). The 1M horizon (early to late December 2021) is
filled; every 3M horizon (February-March 2022) and the IRS/core-based items (ASW long, hedged Bund) need 2022 data or later snapshots and
are null here: the coordinator re-runs hindsight for the whole year after the merge.

## What the reports said vs what happened
- **Said:** the NBP had just hiked 75bp to 1.25% (3 Nov, vs 50bp expected); FRAs at each close priced roughly 175-225bp of further hikes
  within 12 months; the bank consensus was +50-75bp on 8 Dec; Glapiński alternated between "whatever is necessary" and "further hikes may
  not be needed". The rule-based ideas still said "go" on short-end carry (DS1023, PS0424, PS1024), on a WS0429/WS0428 RV switch and on WZ
  floaters, with "wait" on ASW longs and the linker and "avoid" on hedged Bunds.
- **Happened (hindsight):** November flash CPI came in at 7.7% (30 Nov) and the MPC kept hiking: +50bp to 1.75% on 8 Dec 2021, +50bp to
  2.25% in January 2022 and more in February and March 2022. The 2Y-3Y POLGBs sold off by up to ~1pp between early November and early
  December; the late-November rally (Omicron, 26 Nov) was short-lived. The forward path priced at the time was realised and then exceeded.

## Scores at 1M (20 reports)
- Carry (short-end fixed): 4 worked / 12 failed / 4 flat, average excess -0.37%. It failed on entries of 2-10 and 18-30 Nov and only worked
  for entries of 12-17 Nov, just before the mid-December dip.
- RV switch (sell WS0429 / buy WS0428): 2 / 11 / 7, average -0.20%. The residual did not mean-revert in a month dominated by level moves.
- Floaters (WZ0126 / WZ0524): 5 / 7 / 8, average -0.04%: the least-bad long, and it improved through the month as the 25 Nov reset to 2.02%
  came into the price.
- Linker IZ0823 (a "wait" idea): 4 / 9 / 1 (6 n.a.), average -0.51%.

## Three conclusions to take forward
1. **In a hiking cycle that is already priced, "priced" is not a floor.** The FRA-implied ~2pp of hikes looked generous, but CPI kept
   surprising upward. The carry-per-duration rule, which assumes an unchanged curve, said "go" on the front end all month, and it was the
   worst performer. The reports' own risk line ("the forwards realise or the NBP path changes") was the outcome: a rule that downgrades
   carry to "wait" when CPI surprises up and FRAs are rising would have helped.
2. **Floaters were the right low-risk exposure.** WZ lines lost almost nothing while fixed-rate paper fell, and their coupons reset upward
   with WIBOR 6M (0.25% -> 2.02% on 25 Nov). When the policy path is uncertain and rising, favour floaters, or fixed paper hedged with
   payer swaps or FRAs.
3. **RV signals are weak when level moves dominate.** Small rich/cheap gaps (~5-10bp) were swamped by 50-100bp level moves; size RV
   trades down or require a larger gap in such regimes. The Santander-daily IRS gaps (no issue on 12 Nov, a reprint on 25 Nov) show that
   a second IRS source is worth having for ASW-based ideas.


| Idea type | n | 1M worked/failed/flat/n.a. | 1M avg excess % | 3M worked/failed/flat/n.a. | 3M avg excess % |
|---|---|---|---|---|---|
| carry | 20 | 4/12/4/0 | -0.3745 | 0/0/0/20 | None |
| rv_switch | 20 | 2/11/7/0 | -0.2027 | 0/0/0/20 | None |
| asw_long | 20 | 0/0/0/20 | None | 0/0/0/20 | None |
| floater | 20 | 5/7/8/0 | -0.036 | 0/0/0/20 | None |
| linker | 20 | 4/9/1/6 | -0.5079 | 0/0/0/20 | None |
| hedged_bund | 20 | 0/0/0/20 | None | 0/0/0/20 | None |

## Reports

- **2021-11-02**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M n/a; RV switch: sell WS0429, buy WS0428 [go] 1M failed, 3M n/a; Asset-swap long in the widest long bond (DS1030, ASW −3bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0126 [go] 1M failed, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M n/a, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-11-03**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M n/a; RV switch: sell WS0429, buy WS0428 [go] 1M failed, 3M n/a; Asset-swap long in the widest long bond (DS1030, ASW −6bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0126 [go] 1M failed, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M flat, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-11-04**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M n/a; RV switch: sell WS0429, buy WS0428 [go] 1M failed, 3M n/a; Asset-swap long in the widest long bond (DS1030, ASW −13bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0126 [go] 1M failed, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M n/a, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-11-05**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M n/a; RV switch: sell WS0429, buy WS0428 [go] 1M failed, 3M n/a; Asset-swap long in the widest long bond (DS1030, ASW −5bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0126 [go] 1M failed, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M failed, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-11-08**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M n/a; RV switch: sell WS0429, buy WS0428 [go] 1M failed, 3M n/a; Asset-swap long in the widest long bond (DS1030, ASW −1bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0524 [go] 1M failed, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M failed, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-11-09**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M flat, 3M n/a; RV switch: sell WS0429, buy WS0428 [go] 1M failed, 3M n/a; Asset-swap long in the widest long bond (DS1029, ASW 0bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0524 [go] 1M worked, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M failed, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-11-10**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M n/a; RV switch: sell WS0429, buy WS0428 [go] 1M flat, 3M n/a; Asset-swap long in the widest long bond (DS1030, ASW −4bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0524 [go] 1M flat, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M failed, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-11-12**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M worked, 3M n/a; RV switch: sell WS0429, buy WS0428 [go] 1M flat, 3M n/a; Asset-swap long in the widest long bond (DS1029, ASW −3bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0524 [go] 1M flat, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M n/a, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-11-15**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M worked, 3M n/a; RV switch: sell WS0429, buy WS0428 [go] 1M flat, 3M n/a; Asset-swap long in the widest long bond (DS1029, ASW −4bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0524 [go] 1M flat, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M failed, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-11-16**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M worked, 3M n/a; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M n/a; Asset-swap long in the widest long bond (DS1029, ASW 0bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0524 [go] 1M flat, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M failed, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-11-17**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M worked, 3M n/a; RV switch: sell WS0429, buy WS0428 [go] 1M flat, 3M n/a; Asset-swap long in the widest long bond (DS1030, ASW −2bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0524 [go] 1M flat, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M n/a, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-11-18**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M n/a; RV switch: sell WS0429, buy WS0428 [go] 1M failed, 3M n/a; Asset-swap long in the widest long bond (DS1030, ASW +7bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0524 [go] 1M failed, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M failed, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-11-19**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M flat, 3M n/a; RV switch: sell WS0429, buy WS0428 [go] 1M failed, 3M n/a; Asset-swap long in the widest long bond (DS1030, ASW +17bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0524 [go] 1M failed, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M failed, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-11-22**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M n/a; RV switch: sell WS0429, buy WS0428 [go] 1M failed, 3M n/a; Asset-swap long in the widest long bond (DS1030, ASW +22bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0524 [go] 1M flat, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M failed, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-11-23**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M n/a; RV switch: sell WS0429, buy WS0428 [go] 1M flat, 3M n/a; Asset-swap long in the widest long bond (DS1030, ASW +10bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0524 [go] 1M flat, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M n/a, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-11-24**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M flat, 3M n/a; RV switch: sell WS0429, buy WS0428 [go] 1M flat, 3M n/a; Asset-swap long in the widest long bond (DS1030, ASW +20bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0126 [go] 1M worked, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M worked, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-11-25**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M flat, 3M n/a; RV switch: sell WS0429, buy WS0428 [go] 1M flat, 3M n/a; Asset-swap long in the widest long bond (DS1029, ASW +19bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0126 [go] 1M worked, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M worked, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-11-26**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M n/a; RV switch: sell WS0429, buy WS0428 [go] 1M failed, 3M n/a; Asset-swap long in the widest long bond (DS1029, ASW +16bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0524 [go] 1M flat, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M worked, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-11-29**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M n/a; RV switch: sell WS0429, buy WS0428 [go] 1M failed, 3M n/a; Asset-swap long in the widest long bond (DS0727, ASW +13bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0524 [go] 1M worked, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M worked, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-11-30**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M n/a; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M n/a; Asset-swap long in the widest long bond (DS0727, ASW +22bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0524 [go] 1M worked, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M n/a, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
