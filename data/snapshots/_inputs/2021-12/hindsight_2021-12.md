# Hindsight 2021-12 (December 2021 reports, scored at R+1M / R+3M)

| Idea type | n | 1M worked/failed/flat/n.a. | 1M avg excess % | 3M worked/failed/flat/n.a. | 3M avg excess % |
|---|---|---|---|---|---|
| carry | 21 | 3/15/3/0 | -0.6416 | 0/21/0/0 | -3.4619 |
| rv_switch | 21 | 20/1/0/0 | 0.542 | 18/0/3/0 | 0.6019 |
| asw_long | 21 | 0/0/0/21 | None | 0/0/0/21 | None |
| floater | 21 | 20/0/1/0 | 0.3196 | 1/20/0/0 | -1.1991 |
| linker | 21 | 19/0/0/2 | 1.4475 | 19/0/0/2 | 3.7586 |
| hedged_bund | 21 | 0/0/0/21 | None | 0/0/0/21 | None |

## What the reports said at the time vs what happened

The 21 December reports (R 1-30 Dec 2021) were written in a hiking cycle. The NBP took the reference rate from 1.25% to 1.75% on 8 Dec.
FRAs priced roughly 80-120bp of further hikes within 12 months. Terminal-rate forecasts rose to ~4% after the URE energy tariffs of 17 Dec,
and in the week before Christmas the curve reached multi-year highs (2Y ~3.2%, 5Y ~3.9%).

What happened (hindsight only, from 2022 data):
- The NBP hiked again: +50bp on 4 Jan 2022, +50bp on 8 Feb, +75bp on 8 Mar.
- CPI rose to ~9-11% in Q1 2022, and the invasion of Ukraine on 24 Feb added a risk-premium shock.
- The front end sold off 200bp or more by late March. The DS1023/PS0424/PS1024 basket's yield was up ~110bp from the 1 Dec entry and ~235bp
  from the 15 Dec entry at R+3M.

## Scores (BondSpot fixings; repo = each report's funding rate)

- **Carry (go, 21/21): failed.** 1M 3W/15F/3 flat, average -0.64%. 3M 0W/21F, average -3.46% vs repo. The rule ranks carry per unit of
  duration on an unchanged curve. With ~100bp of hikes priced, the 2Y sector's carry did not cover the realised tightening. The late-December
  entries, after the 20-30bp sell-off, did better at 1M (3 worked, 3 flat) and still lost at 3M.
- **RV switch (go): worked.** 1M 20W/1F, average +0.54%. 3M 18W/0F/3 flat, average +0.60%. Selling the rich WS0429 against WS0428 at the
  same duration (and PS0425 vs DS0725 on three days) is a duration-neutral fitted-curve trade, and it was the most robust idea of the month.
- **Floater (go 19 / wait 2): worked at 1M (20W, +0.32%), failed at 3M (1W/20F, -1.20%).** The WZ coupons were fixed until 25 Jan / 25 May 2022
  (0.25% / 2.02%), while discount margins widened sharply in Feb-Mar 2022. The no-rate-duration argument held only over one month.
- **Linker IZ0823 vs nominal (wait): would have worked.** 1M 19W, average +1.45%. 3M 19W, average +3.76%. The report's breakeven (~5.2%)
  was well below realised CPI. Under the rule this stayed "wait"; with CPI at a 21-year high and URE tariffs known, the CPI-scenario table
  (CPI 8% column positive) pointed the right way.
- **ASW long and hedged Bund: n/a here.** They need the IRS / core curves at January-March 2022 horizon dates, i.e. later snapshots.
  The coordinator re-runs hindsight after the merge.

## Three most useful conclusions
1. In a hiking cycle with hikes only partly priced, 'carry per unit of risk' on an unchanged curve is a trap. It should be gated by the
   FRA-implied path vs the MPC guidance, or by realised CPI momentum, before it becomes 'go'.
2. Duration-neutral rich/cheap switches from the fitted curve kept working through a 200bp+ sell-off (38 of 42 scores worked, none failed at 3M).
   This is the idea to size up when the macro direction is unclear.
3. With inflation surprises running one way (flash 7.7%, final 7.8%, URE +24%/+54%), the linker leg (IZ0823) was the best risk-reward. The
   'wait' status was too cautious, and the rule should let the CPI-scenario table promote it. WZ floaters helped only until coupons reset
   lagged and DMs widened.

## Data notes
- 2022 horizon prices: BondSpot fixing archive 3 Jan - 8 Apr 2022 (`hindsight_fixings_2022-01-03_2022-04-08.json`, fetched 8 Dec 2026).
- Items needing later snapshots (asw_long, hedged_bund, floater DM change) are null; the coordinator re-runs `src/hindsight.py` for all months.

## Reports


- **2021-12-01**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0727, ASW +15bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0524 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M n/a, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-12-02**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0727, ASW +18bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0126 [go] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-12-03**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0727, ASW +22bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0524 [go] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M n/a, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-12-06**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell PS0425, buy DS0725 [go] 1M worked, 3M flat; Asset-swap long in the widest long bond (DS0727, ASW +21bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0126 [go] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-12-07**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0727, ASW +22bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0126 [go] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-12-08**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0727, ASW +23bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0528 [go] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2021-12-09**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0727, ASW +23bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0528 [go] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2021-12-10**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0727, ASW +15bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0528 [go] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-12-13**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS1029, ASW +14bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0528 [go] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-12-14**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS1029, ASW +13bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0528 [go] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-12-15**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS1029, ASW +13bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ1126 [go] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-12-16**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0727, ASW +14bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ1126 [go] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2021-12-17**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell PS0425, buy DS0725 [go] 1M failed, 3M flat; Asset-swap long in the widest long bond (DS1029, ASW +10bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ1126 [go] 1M flat, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2021-12-20**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0727, ASW +9bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ1126 [go] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-12-21**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M worked, 3M failed; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0727, ASW +7bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ1126 [go] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-12-22**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M worked, 3M failed; RV switch: sell PS0425, buy DS0725 [go] 1M worked, 3M flat; Asset-swap long in the widest long bond (DS0727, ASW +11bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ1126 [go] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-12-23**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M worked, 3M failed; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0727, ASW +23bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ1126 [go] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-12-27**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M flat, 3M failed; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0727, ASW +29bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ1126 [go] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-12-28**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M flat, 3M failed; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0727, ASW +33bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ1126 [wait] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-12-29**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0727, ASW +34bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0528 [go] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2021-12-30**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M flat, 3M failed; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0727, ASW +49bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ1126 [wait] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
