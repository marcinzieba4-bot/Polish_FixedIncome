# Hindsight 2022-04 (April 2022 reports, scored at R+1M / R+3M)

| Idea type | n | 1M worked/failed/flat/n.a. | 1M avg excess % | 3M worked/failed/flat/n.a. | 3M avg excess % |
|---|---|---|---|---|---|
| carry | 19 | 11/8/0/0 | -0.2674 | 0/0/0/19 | None |
| rv_switch | 19 | 13/3/3/0 | 0.2928 | 0/0/0/19 | None |
| asw_long | 19 | 0/0/0/19 | None | 0/0/0/19 | None |
| floater | 19 | 16/0/3/0 | 0.7423 | 0/0/0/19 | None |
| linker | 19 | 18/0/0/1 | 0.9163 | 0/0/0/19 | None |
| hedged_bund | 19 | 0/0/0/19 | None | 0/0/0/19 | None |


3M scores are still null: they need later snapshots, and the coordinator re-runs hindsight after the merge.

## What the reports said at the time vs what happened

The 19 April reports (R 1-29 Apr 2022) were written in the steepest part of the hiking cycle.
- On 6 Apr the NBP hiked 100bp to 4.50%, against a 50bp consensus.
- March CPI came in at 10.9% (flash) and 11.0% (final). March activity data ran far above forecasts.
- FRAs priced roughly 150-250bp of further hikes within 12 months.
- The curve was inverted and sold off ~100bp in the first half of the month (PS0424 5.59% on 1 Apr, 6.53% on 28 Apr).
- The reports flagged the 5 May MPC (75-100bp debated), the April CPI flash, Moody's on 29 Apr, and late in the month the Russian gas cut-off
  and a weaker zloty.

What happened (hindsight only, from later data):
- The NBP kept hiking: +75bp on 5 May (5.25%) and +75bp on 8 Jun (6.00%). CPI kept rising (April 12.4%, May 13.9%).
- The sell-off ran to mid-June: DS0432 7.71%, PS0527 7.95% and PS0424 7.58% at the 14 Jun fixing.
- A sharp rally followed in July. By 1 Aug DS0432 was at 5.36% and PS0527 at 5.89%, below most April levels. DS1023 and PS0424 stayed near 6.5%.
- WZ May/Nov lines reset from 2.02% to 6.68% on 25 May (MoF notice 20 May).

## Scores (BondSpot fixings; repo = each report's funding rate)

- **Floater (go): worked, the best idea of the month.**
  - 1M 16W/0F/3 flat, average +0.74% vs repo.
  - With WIBOR 6M at 5.2-6.8% and the May/Nov coupon still at 2.02%, the reports' DM view anticipated the 25 May reset.
  - Floaters avoided the duration loss.
- **Linker (wait): worked on the numbers.** 1M 18W, average +0.92%: IZ0823 indexation at 11-12% CPI. The rule kept it at "wait", so this was not a call the reports made.
- **RV switch (go): mostly worked.**
  - 1M 13W/3F/3 flat, average +0.29%.
  - Sell DS0727 / buy PS0527 was the most frequent pick and worked on every entry date.
  - The late-month PS0425/DS0725 and PS1026/PS0527 picks were flat or failed: fitted-curve switches were fragile in a fast-moving curve.
- **Carry (go): mixed.**
  - 1M 11W/8F, average -0.27%.
  - Entries before 12 Apr (2Y yields 5.5-6.2%) lost as the front end sold off a further 50-100bp. Entries after 19 Apr, at 6.4-6.6%, mostly worked at 1M.
  - The 3M scores (to mid-July, after the June peak) are still pending.
- **ASW long / hedged Bund:** n.a. at 1M (need later snapshots).

## What was useful
1. **The FRA-implied path was the right warning.** FRAs priced far more tightening than the consensus. Following them (stay short duration,
   prefer floaters) paid; the carry rule on an unchanged curve did not, until yields had overshot.
2. **Floaters ahead of a known coupon reset.** Using WIBOR 6M fixings already published, the reports showed the 25 May step-up from 2.02%.
   This was the most robust signal of the month.
3. **Supply and event flags were accurate.** April supply came on schedule (4.58bn on 12 Apr, 7.54bn on 21 Apr, incl. additional sales). The
   flagged risks (MPC 5 May, CPI flash, the gas cut) were the ones that moved the market. Late-April entries at 6.5%+ in the 2Y sector were
   good carry entries at 1M.

## Reports

- **2022-04-01**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M n/a; RV switch: sell DS0727, buy PS0527 [go] 1M worked, 3M n/a; Asset-swap long in the widest long bond (PS0527, ASW +43bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0524 [go] 1M flat, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M worked, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-04**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M n/a; RV switch: sell DS0727, buy PS0527 [go] 1M worked, 3M n/a; Asset-swap long in the widest long bond (PS0527, ASW +47bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0524 [go] 1M flat, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M n/a, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-05**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M n/a; RV switch: sell DS0727, buy PS0527 [go] 1M worked, 3M n/a; Asset-swap long in the widest long bond (PS0527, ASW +56bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0524 [go] 1M flat, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M worked, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-06**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M n/a; RV switch: sell DS0727, buy PS0527 [go] 1M worked, 3M n/a; Asset-swap long in the widest long bond (PS0527, ASW +48bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0524 [go] 1M worked, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M worked, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-07**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M n/a; RV switch: sell DS0727, buy PS0527 [go] 1M worked, 3M n/a; Asset-swap long in the widest long bond (PS0527, ASW +51bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0524 [go] 1M worked, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M worked, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-08**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M n/a; RV switch: sell DS0727, buy PS0527 [go] 1M worked, 3M n/a; Asset-swap long in the widest long bond (DS0432, ASW +69bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0524 [go] 1M worked, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M worked, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-11**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M n/a; RV switch: sell DS0727, buy PS0527 [go] 1M worked, 3M n/a; Asset-swap long in the widest long bond (DS0432, ASW +73bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0524 [go] 1M worked, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M worked, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-12**: Core: own the best carry-per-risk sector (PS0424, DS1023, PS1024) [go] 1M worked, 3M n/a; RV switch: sell DS0727, buy PS0527 [go] 1M worked, 3M n/a; Asset-swap long in the widest long bond (PS0527, ASW +82bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0524 [go] 1M worked, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M worked, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-13**: Core: own the best carry-per-risk sector (PS0424, DS1023, PS1024) [go] 1M worked, 3M n/a; RV switch: sell DS0727, buy PS0527 [go] 1M worked, 3M n/a; Asset-swap long in the widest long bond (PS0527, ASW +81bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0524 [go] 1M worked, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M worked, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-14**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M n/a; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M n/a; Asset-swap long in the widest long bond (PS0527, ASW +63bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0524 [go] 1M worked, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M worked, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-19**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M worked, 3M n/a; RV switch: sell DS0727, buy PS0527 [go] 1M worked, 3M n/a; Asset-swap long in the widest long bond (PS0527, ASW +75bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0525 [go] 1M worked, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M worked, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-20**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M worked, 3M n/a; RV switch: sell PS0425, buy DS0725 [go] 1M flat, 3M n/a; Asset-swap long in the widest long bond (PS0527, ASW +87bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0525 [go] 1M worked, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M worked, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-21**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M worked, 3M n/a; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M n/a; Asset-swap long in the widest long bond (PS0527, ASW +71bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0525 [go] 1M worked, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M worked, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-22**: Core: own the best carry-per-risk sector (PS0424, DS1023, PS1024) [go] 1M worked, 3M n/a; RV switch: sell PS1026, buy PS0527 [go] 1M failed, 3M n/a; Asset-swap long in the widest long bond (PS0527, ASW +62bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0126 [go] 1M worked, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M worked, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-25**: Core: own the best carry-per-risk sector (PS0424, PS1024, PS0425) [go] 1M worked, 3M n/a; RV switch: sell DS0727, buy PS0527 [go] 1M worked, 3M n/a; Asset-swap long in the widest long bond (PS0527, ASW +52bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0126 [go] 1M worked, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M worked, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-26**: Core: own the best carry-per-risk sector (PS0424, PS1024, PS0425) [go] 1M worked, 3M n/a; RV switch: sell PS0425, buy DS0725 [go] 1M flat, 3M n/a; Asset-swap long in the widest long bond (DS0432, ASW +51bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0126 [go] 1M worked, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M worked, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-04-27**: Core: own the best carry-per-risk sector (PS0424, PS1024, PS0425) [go] 1M worked, 3M n/a; RV switch: sell PS0425, buy DS0725 [go] 1M failed, 3M n/a; Asset-swap long in the widest long bond (DS0432, ASW +42bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0126 [go] 1M worked, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M worked, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-04-28**: Core: own the best carry-per-risk sector (PS0424, PS1024, PS0425) [go] 1M worked, 3M n/a; RV switch: sell PS0425, buy DS0725 [go] 1M failed, 3M n/a; Asset-swap long in the widest long bond (PS0527, ASW +43bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0126 [go] 1M worked, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M worked, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-04-29**: Core: own the best carry-per-risk sector (PS0424, PS1024, PS0425) [go] 1M worked, 3M n/a; RV switch: sell PS0425, buy DS0725 [go] 1M flat, 3M n/a; Asset-swap long in the widest long bond (DS0432, ASW +38bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0126 [go] 1M worked, 3M n/a; Linker vs nominal: IZ0823 [wait] 1M worked, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
