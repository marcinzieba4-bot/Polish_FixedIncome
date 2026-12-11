# Hindsight 2022-05: what the May 2022 reports said vs what happened

Hindsight only: never shown inside a report. Scored by `src/hindsight.py` (rule-based ideas of each report at R+1M and R+3M, first BondSpot
session on or after the horizon, excess return over repo, flat if |excess| < 0.10%), with the 2022-master fixing history plus the
hindsight files (Jul-Oct 2022 fixings and PLN IRS). Note: pass each history file with its own `--hist` flag (`--hist A --hist B`); with
`--hist A B` the second file is ignored and every 3M horizon (Aug 2022) is n/a.

## What the reports said at the time
- The NBP had just slowed to +75bp (5.25%, 5 May) against a +100bp consensus; FRAs priced a further ~105-125bp within 12 months and banks a
  6.5-8.5% terminal rate. CPI was 12.4% (April) with core at 7.7%, and the curve was flat-to-inverted (2Y ~6.2-6.6%, 5Y ~6.7-7.0%,
  10Y ~6.5-7.0%). The reports' core idea every day was carry in the 2Y sector (PS0424 / OK0724 / PS1024), an RV switch into the cheap
  points (PS0527, later OK0724 vs PS1024), an ASW long in the widest long bond (DS0432 / PS0527, "wait"), a no-duration WZ spread and
  IZ0823 vs nominal ("wait").

## What happened (BondSpot fixing yields, PS0424 / OK0724 / PS0527 / DS0432)
- 30 May 6.41 / 6.60 / 6.87 / 6.62 -> 14 Jun 7.58 / 7.76 / 7.95 / 7.71: a ~100bp June sell-off (May CPI 13.9%, NBP +75bp to 6.00% on 8 Jun,
  global rates shock after the US CPI/Fed 75bp).
- Then a sharp long-end rally: 2 Aug 6.69 / 6.72 / 6.07 / 5.53 (recession fears, NBP slowing to +50bp in July and +25bp in September),
  before a new sell-off to 14 Oct 7.81 / 8.20 / 8.00 / 7.72.

## Scores (21 reports)
| Idea | 1M (late Jun) | 3M (early Aug) |
|---|---|---|
| Carry in the 2Y sector | 5 worked / 16 failed, avg excess -1.71% (yields +98bp on average) | 10 / 10 / 1 flat, avg +0.19% |
| RV switch (rich/cheap) | 16 / 2 / 3, avg +0.20% | 18 / 2 / 1, avg +0.41% |
| ASW long in the widest long bond ("wait") | n/a (needs later snapshots) | 21 / 0, avg +2.84% (yields -80bp) |
| No-duration WZ spread | 7 / 12 / 2, avg -0.43% | 6 / 12 / 3, avg -0.06% |
| IZ0823 vs nominal ("wait") | 14 / 1 / 6, avg +0.57% | 11 / 6 / 4, avg +0.17% |

## What was useful
1. **Rich/cheap switches were the most reliable signal** (16 of 21 worked at 1M, 18 of 21 at 3M), independent of the large directional moves.
2. **Outright 2Y carry was the wrong trade into June:** the reports' own FRA strip (~105-125bp of further hikes) and the 1y1y/6M-WIBOR-in-6M
   readings (~7.1% / ~8.1-8.5%) already said the front end was priced for more than the curve's carry could absorb; the June CPI/MPC shock
   took yields up ~100bp. Over 3M the carry recovered to flat.
3. **The long end was the better duration risk:** the flagged ASW long in DS0432/PS0527 (status "wait") gained on every report at 3M as
   the curve inverted in the summer rally; a "wait" flag on the long end was too cautious in hindsight, but the 1M path (June) shows why it
   was not a "go" at the time.
4. IZ0823 vs nominal worked at 1M as CPI kept surprising upward (May 13.9%); floaters lagged as WIBOR resets trailed the market's repricing.

## Generated detail

| Idea type | n | 1M worked/failed/flat/n.a. | 1M avg excess % | 3M worked/failed/flat/n.a. | 3M avg excess % |
|---|---|---|---|---|---|
| carry | 21 | 5/16/0/0 | -1.7067 | 10/10/1/0 | 0.1934 |
| rv_switch | 21 | 16/2/3/0 | 0.1969 | 18/2/1/0 | 0.4102 |
| asw_long | 21 | 0/0/0/21 | None | 21/0/0/0 | 2.8399 |
| floater | 21 | 7/12/2/0 | -0.4266 | 6/12/3/0 | -0.0553 |
| linker | 21 | 14/1/6/0 | 0.5719 | 11/6/4/0 | 0.1676 |
| hedged_bund | 21 | 0/0/0/21 | None | 0/0/0/21 | None |

## Reports

- **2022-05-02**: Core: own the best carry-per-risk sector (PS0424, PS1024, PS0425) [go] 1M worked, 3M worked; RV switch: sell PS1026, buy PS0527 [go] 1M failed, 3M worked; Asset-swap long in the widest long bond (DS0432, ASW +48bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0124 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-05-04**: Core: own the best carry-per-risk sector (OK0724, PS0424, PS1024) [go] 1M worked, 3M worked; RV switch: sell PS0424, buy OK0724 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0432, ASW +44bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0124 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M flat, 3M flat; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-05-05**: Core: own the best carry-per-risk sector (OK0724, PS0424, PS1024) [go] 1M worked, 3M worked; RV switch: sell PS0424, buy OK0724 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0432, ASW +44bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0124 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M failed, 3M failed; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-05-06**: Core: own the best carry-per-risk sector (OK0724, PS0424, PS1024) [go] 1M worked, 3M worked; RV switch: sell PS0424, buy OK0724 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (PS0527, ASW +43bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0124 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M flat, 3M failed; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-05-09**: Core: own the best carry-per-risk sector (OK0724, PS0424, PS1024) [go] 1M worked, 3M worked; RV switch: sell PS0424, buy OK0724 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (PS0527, ASW +50bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0525 [go] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M flat, 3M failed; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-05-10**: Core: own the best carry-per-risk sector (OK0724, PS0424, PS1024) [go] 1M failed, 3M worked; RV switch: sell PS0424, buy OK0724 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (PS0527, ASW +44bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0525 [go] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M flat, 3M failed; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-05-11**: Core: own the best carry-per-risk sector (OK0724, PS0424, PS1024) [go] 1M failed, 3M worked; RV switch: sell PS1024, buy OK0724 [go] 1M failed, 3M failed; Asset-swap long in the widest long bond (PS0527, ASW +43bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0525 [go] 1M flat, 3M failed; Linker vs nominal: IZ0823 [wait] 1M flat, 3M failed; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-05-12**: Core: own the best carry-per-risk sector (OK0724, PS0424, PS1024) [go] 1M failed, 3M worked; RV switch: sell PS1026, buy PS0527 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (PS0527, ASW +49bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0525 [go] 1M flat, 3M failed; Linker vs nominal: IZ0823 [wait] 1M flat, 3M failed; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-05-13**: Core: own the best carry-per-risk sector (PS0424, OK0724, PS1024) [go] 1M failed, 3M worked; RV switch: sell PS1026, buy PS0527 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (PS0527, ASW +54bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0126 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M worked, 3M flat; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-05-16**: Core: own the best carry-per-risk sector (PS0424, OK0724, PS1024) [go] 1M failed, 3M worked; RV switch: sell PS1024, buy OK0724 [go] 1M flat, 3M failed; Asset-swap long in the widest long bond (DS0432, ASW +56bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0126 [go] 1M failed, 3M worked; Linker vs nominal: IZ0823 [wait] 1M worked, 3M flat; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-05-17**: Core: own the best carry-per-risk sector (PS0424, OK0724, PS1024) [go] 1M failed, 3M flat; RV switch: sell PS1024, buy OK0724 [go] 1M flat, 3M flat; Asset-swap long in the widest long bond (DS0432, ASW +57bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0528 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-05-18**: Core: own the best carry-per-risk sector (OK0724, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell PS1024, buy OK0724 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0432, ASW +50bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0126 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-05-19**: Core: own the best carry-per-risk sector (OK0724, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell PS1024, buy OK0724 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0432, ASW +52bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0126 [go] 1M failed, 3M flat; Linker vs nominal: IZ0823 [wait] 1M worked, 3M flat; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-05-20**: Core: own the best carry-per-risk sector (OK0724, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell PS1024, buy OK0724 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0432, ASW +54bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0126 [go] 1M failed, 3M flat; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-05-23**: Core: own the best carry-per-risk sector (OK0724, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell PS1024, buy OK0724 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0432, ASW +63bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0126 [go] 1M failed, 3M flat; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-05-24**: Core: own the best carry-per-risk sector (OK0724, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell PS1024, buy OK0724 [go] 1M flat, 3M worked; Asset-swap long in the widest long bond (DS0432, ASW +56bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ1126 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-05-25**: Core: own the best carry-per-risk sector (OK0724, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell PS1024, buy OK0724 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0432, ASW +59bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ1126 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-05-26**: Core: own the best carry-per-risk sector (OK0724, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell PS1024, buy OK0724 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0432, ASW +51bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ1126 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-05-27**: Core: own the best carry-per-risk sector (OK0724, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell PS1024, buy OK0724 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0432, ASW +46bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ1126 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-05-30**: Core: own the best carry-per-risk sector (PS0424, OK0724, PS1024) [go] 1M failed, 3M failed; RV switch: sell PS1024, buy OK0724 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0432, ASW +42bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ1126 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-05-31**: Core: own the best carry-per-risk sector (OK0724, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell PS1024, buy OK0724 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0432, ASW +35bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ1126 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
