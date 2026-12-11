# Hindsight 2022-06 (June 2022 reports, scored at R+1M / R+3M)

| Idea type | n | 1M worked/failed/flat/n.a. | 1M avg excess % | 3M worked/failed/flat/n.a. | 3M avg excess % |
|---|---|---|---|---|---|
| carry | 21 | 10/10/1/0 | 0.3739 | 20/0/1/0 | 1.5645 |
| rv_switch | 21 | 16/1/4/0 | 0.2828 | 13/2/6/0 | 0.1651 |
| asw_long | 21 | 9/9/2/1 | -0.2076 | 18/1/0/2 | 1.2079 |
| floater | 21 | 8/12/1/0 | -0.1577 | 10/8/3/0 | 0.1357 |
| linker | 21 | 9/9/2/1 | -0.0318 | 16/1/4/0 | 0.3774 |
| hedged_bund | 21 | 0/0/0/21 | None | 0/0/0/21 | None |

## What the reports said at the time vs what happened

The 21 June reports (R 1-30 Jun 2022) were written in the steepest part of the hiking cycle. The NBP hiked 75bp to 6.00% on 8 Jun.
FRAs priced roughly 85-185bp of further hikes within 12 months (peak 185bp at the 20 Jun close). Glapiński's 9 Jun "approaching the end of the cycle" was read as dovish,
while Kotecki asked for at least 100bp in July. The curve sold off to the mid-June highs (10Y above 8% on 20 Jun), then rallied hard
on 21-23 Jun as global recession fears grew.

What happened (hindsight only, from the Jul-Oct 2022 fixings and IRS in `2022-master/hindsight/`):
- The NBP slowed down: +50bp on 7 Jul and +25bp on 7 Sep, then a pause. The terminal rate was well below the ~8% that the June front end priced.
- POLGBs rallied strongly into late July and early August, then sold off again into September and October.
- R+1M (mid/late July) therefore caught the rally for the late-June entries. R+3M (September) still left the front end above its June entry carry.

## Scores (BondSpot fixings; repo = each report's funding rate)

- **Carry (go, 21/21): worked at 3M.** 1M 10W/10F/1 flat, average +0.37%. 3M 20W/0F/1 flat, average +1.56% vs repo. Entries before the
  mid-June peak lost (or were flat) at 1M; every entry from 17 Jun worked at 1M. With 2Y yields of 7-8% against ~4.8-5.7% repo, carry outran the slower
  realised tightening. This is the reverse of December 2021, when the same rule failed on all 21 days.
- **RV switch (go): worked.** 1M 16W/1F/4 flat, +0.28%. 3M 13W/2F/6 flat, +0.17%. The trade was mostly sell PS1024 / buy OK0724 (PS0425 vs DS0725
  on 27-28 Jun). It was again the steadiest idea, with small gains.
- **ASW long (wait): would have worked at 3M.** 1M 9W/9F, -0.21%. 3M 18W/1F, +1.21%. The widest-ASW long bond (DS0727, ASW +2 to +56bp)
  carried a "wait" flag. The spread widening to ~50bp in mid-June was the better entry.
- **Floater (go): mixed.** 1M 8W/12F, -0.16%. 3M 10W/8F/3 flat, +0.14%. Early-June WZ0528/WZ1126 picks failed; the late-June WZ0525/WZ0524
  picks worked. Floater DM moves around the 6.68% reset did not pay as a rule.
- **Linker (wait): 3M positive.** 1M 9W/9F, -0.03%. 3M 16W/1F/4 flat, +0.38%. IZ0823 indexation kept paying as CPI rose further.
- **Hedged Bund (go until 13 Jun, then avoid): not scored.** This needs later snapshots; the coordinator re-runs it after the merge.

## What was useful
1. In a market pricing a terminal rate well above the central bank's own guidance, the carry rule paid once the first sell-off had
   happened. Glapiński's "end of the cycle" signal was the right read of the NBP, even though the market sold off on it at first.
2. Same-duration RV switches remain the most reliable rule across very different regimes (December 2021 and June 2022).
3. The FRA-implied hike count was a contrarian signal at the extreme. At 130-185bp priced (14-22 Jun), the next month rewarded
   duration and carry.

## Reports

- **2022-06-01**: Core: own the best carry-per-risk sector (PS0424, OK0724, PS1024) [go] 1M failed, 3M flat; RV switch: sell PS1024, buy OK0724 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0432, ASW +24bp) [wait] 1M worked, 3M worked; No-duration spread: WZ1126 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-06-02**: Core: own the best carry-per-risk sector (PS0424, OK0724, PS1024) [go] 1M failed, 3M worked; RV switch: sell PS1024, buy OK0724 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0727, ASW +11bp) [wait] 1M failed, 3M n/a; No-duration spread: WZ1126 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-06-03**: Core: own the best carry-per-risk sector (PS0424, OK0724, PS1024) [go] 1M failed, 3M worked; RV switch: sell PS1024, buy OK0724 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0727, ASW +20bp) [wait] 1M failed, 3M worked; No-duration spread: WZ1126 [go] 1M failed, 3M flat; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-06-06**: Core: own the best carry-per-risk sector (PS0424, OK0724, PS1024) [go] 1M failed, 3M worked; RV switch: sell PS1024, buy OK0724 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0727, ASW +21bp) [wait] 1M failed, 3M worked; No-duration spread: WZ1126 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-06-07**: Core: own the best carry-per-risk sector (PS0424, OK0724, PS1024) [go] 1M failed, 3M worked; RV switch: sell PS1024, buy OK0724 [go] 1M worked, 3M flat; Asset-swap long in the widest long bond (DS0727, ASW +17bp) [wait] 1M failed, 3M worked; No-duration spread: WZ1126 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M n/a, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-06-08**: Core: own the best carry-per-risk sector (PS0424, OK0724, PS1024) [go] 1M failed, 3M worked; RV switch: sell PS1024, buy OK0724 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0727, ASW +2bp) [wait] 1M failed, 3M failed; No-duration spread: WZ0528 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-06-09**: Core: own the best carry-per-risk sector (PS0424, OK0724, PS1024) [go] 1M failed, 3M worked; RV switch: sell PS1024, buy OK0724 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0727, ASW +16bp) [wait] 1M failed, 3M worked; No-duration spread: WZ0528 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M flat, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-06-10**: Core: own the best carry-per-risk sector (PS0424, OK0724, PS1024) [go] 1M failed, 3M worked; RV switch: sell PS1024, buy OK0724 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0727, ASW +22bp) [wait] 1M failed, 3M worked; No-duration spread: WZ0528 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M flat, 3M flat; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-06-13**: Core: own the best carry-per-risk sector (PS0424, OK0724, PS1024) [go] 1M failed, 3M worked; RV switch: sell PS1024, buy OK0724 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0727, ASW +25bp) [wait] 1M failed, 3M worked; No-duration spread: WZ0528 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M flat; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-06-14**: Core: own the best carry-per-risk sector (PS0424, OK0724, PS1024) [go] 1M failed, 3M worked; RV switch: sell PS1024, buy OK0724 [go] 1M worked, 3M flat; Asset-swap long in the widest long bond (DS0727, ASW +31bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0528 [go] 1M failed, 3M flat; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-06-15**: Core: own the best carry-per-risk sector (PS0424, OK0724, PS1024) [go] 1M flat, 3M worked; RV switch: sell PS1024, buy OK0724 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0727, ASW +36bp) [wait] 1M failed, 3M worked; No-duration spread: WZ0528 [go] 1M failed, 3M flat; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-06-17**: Core: own the best carry-per-risk sector (PS0424, OK0724, PS1024) [go] 1M worked, 3M worked; RV switch: sell PS1024, buy OK0724 [go] 1M worked, 3M flat; Asset-swap long in the widest long bond (DS0727, ASW +47bp) [wait] 1M flat, 3M worked; No-duration spread: WZ0525 [go] 1M failed, 3M worked; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-06-20**: Core: own the best carry-per-risk sector (PS0424, OK0724, PS1024) [go] 1M worked, 3M worked; RV switch: sell PS1024, buy OK0724 [go] 1M flat, 3M flat; Asset-swap long in the widest long bond (DS0727, ASW +51bp) [wait] 1M worked, 3M worked; No-duration spread: WZ0525 [go] 1M flat, 3M worked; Linker vs nominal: IZ0823 [wait] 1M failed, 3M flat; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-06-21**: Core: own the best carry-per-risk sector (PS0424, OK0724, PS1024) [go] 1M worked, 3M worked; RV switch: sell PS1024, buy OK0724 [go] 1M failed, 3M failed; Asset-swap long in the widest long bond (DS0727, ASW +56bp) [wait] 1M worked, 3M worked; No-duration spread: WZ0525 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M failed, 3M failed; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-06-22**: Core: own the best carry-per-risk sector (PS0424, OK0724, PS1024) [go] 1M worked, 3M worked; RV switch: sell PS1024, buy OK0724 [go] 1M flat, 3M flat; Asset-swap long in the widest long bond (DS0727, ASW +38bp) [wait] 1M worked, 3M n/a; No-duration spread: WZ0525 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M failed, 3M flat; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-06-23**: Core: own the best carry-per-risk sector (PS0424, OK0724, PS1024) [go] 1M worked, 3M worked; RV switch: sell PS1024, buy OK0724 [go] 1M flat, 3M failed; Asset-swap long in the widest long bond (DS0727, ASW +34bp) [wait] 1M worked, 3M worked; No-duration spread: WZ0525 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M failed, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-06-24**: Core: own the best carry-per-risk sector (PS0424, OK0724, PS1024) [go] 1M worked, 3M worked; RV switch: sell PS1024, buy OK0724 [go] 1M flat, 3M flat; Asset-swap long in the widest long bond (DS0727, ASW +49bp) [wait] 1M worked, 3M worked; No-duration spread: WZ0525 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M failed, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-06-27**: Core: own the best carry-per-risk sector (PS0424, OK0724, PS1024) [go] 1M worked, 3M worked; RV switch: sell PS0425, buy DS0725 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0727, ASW +30bp) [wait] 1M flat, 3M worked; No-duration spread: WZ0524 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M failed, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-06-28**: Core: own the best carry-per-risk sector (PS0424, OK0724, PS1024) [go] 1M worked, 3M worked; RV switch: sell PS0425, buy DS0725 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0727, ASW +47bp) [wait] 1M worked, 3M worked; No-duration spread: WZ0524 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M failed, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-06-29**: Core: own the best carry-per-risk sector (PS0424, OK0724, PS1024) [go] 1M worked, 3M worked; RV switch: sell PS1024, buy OK0724 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0727, ASW +36bp) [wait] 1M worked, 3M worked; No-duration spread: WZ0524 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M failed, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-06-30**: Core: own the best carry-per-risk sector (OK0724, PS0424, PS1024) [go] 1M worked, 3M worked; RV switch: sell PS1024, buy OK0724 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0727, ASW +36bp) [wait] 1M worked, 3M worked; No-duration spread: WZ0524 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M failed, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
