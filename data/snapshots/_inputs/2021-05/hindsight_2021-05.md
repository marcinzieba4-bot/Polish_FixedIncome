# Hindsight 2021-05 (May 2021 reports; uses data published after each report date - never shown inside a report)

Method: `src/hindsight.py 2021-05 --irs research/irs_horizons_hindsight.json` (BondSpot fixings from the 2021 master history;
PLN IRS at the horizon dates from the Santander Bank Polska Codziennik tables of June and August 2021, bid). Hedged-Bund ideas
stay n/a until the June/August snapshots exist (coordinator re-run after the merge).

## What the reports said at the time vs what happened

- **The month in one line:** the reports were written into a bear-steepening sell-off driven by inflation (April CPI 4.3%, US CPI
  4.2%), an MPC that dropped its "inflation at target" line (5 May) while staying on hold, and hawkish MPC members floating a
  10-15bp "signalling" hike. 10Y POLGB went from ~1.70% (29 Apr) to ~2.0% (17 May), eased into late May, then jumped again after
  the NBP bought only BGK bonds on 26 May. In June-August yields fell back (10Y ~1.6-1.9%) before the autumn hiking cycle.
- **Carry ("own the best carry-per-risk sector", 3-5Y PS1026/DS0726/DS0725, always "go")**: entries 4-11 May lost 1-2% over
  one month (+30-35bp in yields) and were still negative after 3M; entries from 12 May (yields already +25-30bp) worked at 3M in
  every case (avg 3M excess +0.37% for the month, 14/20 worked). Lesson: the rule fired identically before and after the
  repricing; the useful signal was the *level* (breakeven 70-80bp was exhausted only after mid-May), not the rule itself.
- **RV switch (sell rich OK0423, buy cheap PS0123, ~same duration)**: the most reliable idea - 19/20 worked at 3M, none failed at 1M.
  OK0423 was the auction/NBP-supported 2Y benchmark and stayed rich vs the fitted curve; the residual mean-reverted slowly.
- **Asset-swap long in DS1030 ("wait")**: failed for entries 4-13 May (ASW widened 12-24bp as bonds underperformed swaps on
  QE-taper fears) and 24-26 May, worked for 14-19 May and 28-31 May entries. "Wait" was the right status early in the month.
- **Floater WZ1131 (DM per spread duration)**: early-May entries failed (fixed-rate sell-off widened WZ DMs as well); from 18 May
  they worked. **Linker IZ0823 vs DS1023**: the CPI surprise path (May CPI ~4.7%, later higher) made the linker the steadiest
  winner from mid-May (15/20 worked at 3M).

## Three most useful conclusions

1. Same-duration rich/cheap switches were robust through a regime change; directional carry trades were not - size carry by
   breakeven vs the market's hike pricing, not by carry rank alone.
2. When the MPC changes its statement but holds (5 May) and FRAs price ~25-50bp of hikes, the front-end and belly carry ideas
   needed the sell-off to be largely done (after 12-17 May) before "go" paid off.
3. NBP purchase size was the key swing factor for the long end and ASW (7.97bn on 12 May calmed the market; 2.03bn of BGK only on
   26 May re-widened ASW): the purchase calendar belongs in the risk line of every ASW/duration idea.


| Idea type | n | 1M worked/failed/flat/n.a. | 1M avg excess % | 3M worked/failed/flat/n.a. | 3M avg excess % |
|---|---|---|---|---|---|
| carry | 20 | 6/12/2/0 | -0.5437 | 14/6/0/0 | 0.3713 |
| rv_switch | 20 | 13/0/7/0 | 0.1629 | 19/1/0/0 | 0.2852 |
| asw_long | 20 | 4/13/3/0 | -0.6226 | 8/9/3/0 | -0.2171 |
| floater | 20 | 10/10/0/0 | -0.2806 | 12/5/3/0 | 0.3337 |
| linker | 20 | 12/5/3/0 | 0.1345 | 15/2/3/0 | 0.3288 |
| hedged_bund | 20 | 0/0/0/20 | None | 0/0/0/20 | None |

## Reports

- **2021-05-04**: Core: own the best carry-per-risk sector (PS1026, DS0726, DS0727) [go] 1M failed, 3M failed; RV switch: sell OK0423, buy PS0123 [go] 1M flat, 3M worked; Asset-swap long in the widest long bond (DS1030, ASW −25bp) [wait] 1M failed, 3M failed; No-duration spread: WZ1131 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M failed, 3M flat; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-05-05**: Core: own the best carry-per-risk sector (PS1026, DS0726, DS0727) [go] 1M failed, 3M failed; RV switch: sell OK0423, buy PS0123 [go] 1M flat, 3M worked; Asset-swap long in the widest long bond (DS1030, ASW −22bp) [wait] 1M failed, 3M failed; No-duration spread: WZ1131 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M failed, 3M flat; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-05-06**: Core: own the best carry-per-risk sector (PS1026, DS0726, DS0727) [go] 1M failed, 3M failed; RV switch: sell PS0425, buy DS0725 [go] 1M flat, 3M failed; Asset-swap long in the widest long bond (DS1030, ASW −21bp) [wait] 1M failed, 3M failed; No-duration spread: WZ1131 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M failed, 3M flat; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-05-07**: Core: own the best carry-per-risk sector (PS1026, DS0726, DS0727) [go] 1M failed, 3M failed; RV switch: sell OK0423, buy PS0123 [go] 1M flat, 3M worked; Asset-swap long in the widest long bond (DS1030, ASW −19bp) [wait] 1M failed, 3M failed; No-duration spread: WZ1131 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M failed, 3M failed; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-05-10**: Core: own the best carry-per-risk sector (PS1026, DS0726, DS0727) [go] 1M failed, 3M failed; RV switch: sell OK0423, buy PS0123 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS1030, ASW −17bp) [wait] 1M failed, 3M failed; No-duration spread: WZ1131 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M failed, 3M failed; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-05-11**: Core: own the best carry-per-risk sector (PS1026, DS0726, DS0727) [go] 1M failed, 3M failed; RV switch: sell OK0423, buy PS0123 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS1030, ASW −17bp) [wait] 1M failed, 3M failed; No-duration spread: WZ1131 [go] 1M failed, 3M flat; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-05-12**: Core: own the best carry-per-risk sector (DS0726, PS1026, DS0725) [go] 1M flat, 3M worked; RV switch: sell OK0423, buy PS0123 [go] 1M flat, 3M worked; Asset-swap long in the widest long bond (DS1030, ASW −11bp) [wait] 1M failed, 3M worked; No-duration spread: WZ1131 [go] 1M failed, 3M flat; Linker vs nominal: IZ0823 [wait] 1M flat, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-05-13**: Core: own the best carry-per-risk sector (DS0726, PS1026, DS0725) [go] 1M worked, 3M worked; RV switch: sell OK0423, buy PS0123 [go] 1M flat, 3M worked; Asset-swap long in the widest long bond (DS1030, ASW −10bp) [wait] 1M failed, 3M flat; No-duration spread: WZ1131 [go] 1M failed, 3M flat; Linker vs nominal: IZ0823 [wait] 1M flat, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-05-14**: Core: own the best carry-per-risk sector (DS0725, DS0726, PS1026) [go] 1M worked, 3M worked; RV switch: sell OK0423, buy PS0123 [go] 1M flat, 3M worked; Asset-swap long in the widest long bond (DS1030, ASW +2bp) [wait] 1M flat, 3M worked; No-duration spread: WZ1131 [go] 1M failed, 3M worked; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-05-17**: Core: own the best carry-per-risk sector (DS0725, DS0726, PS1026) [go] 1M worked, 3M worked; RV switch: sell OK0423, buy PS0123 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS1030, ASW −3bp) [wait] 1M flat, 3M worked; No-duration spread: WZ1131 [go] 1M failed, 3M worked; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-05-18**: Core: own the best carry-per-risk sector (DS0725, DS0726, PS0425) [go] 1M worked, 3M worked; RV switch: sell OK0423, buy PS0123 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS1030, ASW +3bp) [wait] 1M worked, 3M worked; No-duration spread: WZ1131 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-05-19**: Core: own the best carry-per-risk sector (DS0725, DS0726, PS0425) [go] 1M worked, 3M worked; RV switch: sell OK0423, buy PS0123 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS1030, ASW −2bp) [wait] 1M worked, 3M worked; No-duration spread: WZ1131 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-05-20**: Core: own the best carry-per-risk sector (DS0725, DS0726, PS1026) [go] 1M flat, 3M worked; RV switch: sell OK0423, buy PS0123 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS1030, ASW −6bp) [wait] 1M flat, 3M flat; No-duration spread: WZ1131 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-05-21**: Core: own the best carry-per-risk sector (DS0726, DS0725, PS1026) [go] 1M failed, 3M worked; RV switch: sell OK0423, buy PS0123 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS1030, ASW −10bp) [wait] 1M failed, 3M flat; No-duration spread: WZ1131 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-05-24**: Core: own the best carry-per-risk sector (DS0726, DS0725, PS1026) [go] 1M failed, 3M worked; RV switch: sell OK0423, buy PS0123 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS1030, ASW −15bp) [wait] 1M failed, 3M failed; No-duration spread: WZ1131 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-05-25**: Core: own the best carry-per-risk sector (DS0726, PS1026, DS0725) [go] 1M failed, 3M worked; RV switch: sell OK0423, buy PS0123 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS1030, ASW −16bp) [wait] 1M failed, 3M failed; No-duration spread: WZ1131 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-05-26**: Core: own the best carry-per-risk sector (DS0726, PS1026, DS0725) [go] 1M failed, 3M worked; RV switch: sell OK0423, buy PS0123 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS1030, ASW −15bp) [wait] 1M failed, 3M failed; No-duration spread: WZ1131 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-05-27**: Core: own the best carry-per-risk sector (DS0726, DS0725, PS1026) [go] 1M failed, 3M worked; RV switch: sell OK0423, buy PS0123 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS1030, ASW −8bp) [wait] 1M failed, 3M worked; No-duration spread: WZ1131 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-05-28**: Core: own the best carry-per-risk sector (DS0725, DS0726, PS0425) [go] 1M failed, 3M worked; RV switch: sell OK0423, buy PS0123 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS1030, ASW 0bp) [wait] 1M worked, 3M worked; No-duration spread: WZ1131 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2021-05-31**: Core: own the best carry-per-risk sector (DS0725, PS0425, DS0726) [go] 1M worked, 3M worked; RV switch: sell OK0423, buy PS0123 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS1030, ASW −2bp) [wait] 1M worked, 3M worked; No-duration spread: WZ1131 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M flat, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
