# Hindsight 2022-04 (April 2022 reports, scored at R+1M / R+3M)

| Idea type | n | 1M worked/failed/flat/n.a. | 1M avg excess % | 3M worked/failed/flat/n.a. | 3M avg excess % |
|---|---|---|---|---|---|
| carry | 19 | 11/8/0/0 | -0.2674 | 5/13/1/0 | -0.9854 |
| rv_switch | 19 | 13/3/3/0 | 0.2928 | 19/0/0/0 | 0.6626 |
| asw_long | 19 | 0/0/0/19 | None | 18/0/0/1 | 1.6525 |
| floater | 19 | 16/0/3/0 | 0.7423 | 6/12/1/0 | 0.0465 |
| linker | 19 | 18/0/0/1 | 0.9163 | 17/0/0/2 | 1.0243 |
| hedged_bund | 19 | 0/0/0/19 | None | 0/0/0/19 | None |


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

## Scores (BondSpot fixings; repo = each report's funding rate; 3M = early-to-late July, after the mid-June peak)

- **RV switch (go): worked, the most robust idea.**
  - 1M 13W/3F/3 flat (+0.29%); 3M 19W/0F (+0.66%).
  - Duration-neutral fitted-curve switches (mostly sell DS0727 / buy PS0527) held up through the June sell-off and the July rally.
- **ASW long (wait): worked at 3M.**
  - 18W/0F, +1.65%. Not available at 1M.
  - Buying the widest long bond (PS0527 / DS0432, ASW +40-90bp) on asset swap paid as the bond-swap spread compressed.
  - The rule kept it at "wait".
- **Linker (wait): worked.** 1M 18W (+0.92%); 3M 17W (+1.02%). IZ0823 indexation at 11-15% CPI. This was not a call the reports made.
- **Floater (go): worked at 1M, faded at 3M.**
  - 1M 16W/0F/3 flat (+0.74%); 3M 6W/12F (+0.05%).
  - The 25 May reset (2.02% to 6.68%) was anticipated and paid in the first month.
  - By July the July rally in fixed-rate bonds and the funding rate eroded the excess.
- **Carry (go): failed.**
  - 1M 11W/8F (-0.27%); 3M 5W/13F (-0.99%).
  - The 2Y sector's carry on an unchanged curve did not cover the further 150bp of hikes (May, June). The front end (DS1023/PS0424) did not
    join the July rally.
- **Hedged Bund:** n.a.

## What was useful
1. **Duration-neutral relative value and asset-swap spreads beat outright views.** RV switches (19/19 at 3M) and ASW longs (18/18 at 3M)
   worked whatever the rate path did. In a market moving 100bp+ a month, they were the ideas to size up.
2. **The FRA-implied path was the right warning against the carry rule.** FRAs priced far more tightening than the consensus. Carry in the
   2Y sector lost at both horizons; the engine's carry rule should be read against the FRA path, not on an unchanged curve.
3. **Floaters ahead of a known coupon reset are a 1-month trade, not a hold.** The 25 May step-up visible in the published WIBOR fixings
   paid in the first month (16/16 non-flat). After the reset, the edge was gone by July.

## Reports

- **2022-04-01**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell DS0727, buy PS0527 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (PS0527, ASW +43bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0524 [go] 1M flat, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-04**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell DS0727, buy PS0527 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (PS0527, ASW +47bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0524 [go] 1M flat, 3M failed; Linker vs nominal: IZ0823 [wait] 1M n/a, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-05**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell DS0727, buy PS0527 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (PS0527, ASW +56bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0524 [go] 1M flat, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-06**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell DS0727, buy PS0527 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (PS0527, ASW +48bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0524 [go] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-07**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell DS0727, buy PS0527 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (PS0527, ASW +51bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0524 [go] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M n/a; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-08**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell DS0727, buy PS0527 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0432, ASW +69bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0524 [go] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-11**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell DS0727, buy PS0527 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS0432, ASW +73bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0524 [go] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-12**: Core: own the best carry-per-risk sector (PS0424, DS1023, PS1024) [go] 1M worked, 3M failed; RV switch: sell DS0727, buy PS0527 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (PS0527, ASW +82bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0524 [go] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-13**: Core: own the best carry-per-risk sector (PS0424, DS1023, PS1024) [go] 1M worked, 3M failed; RV switch: sell DS0727, buy PS0527 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (PS0527, ASW +81bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0524 [go] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-14**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (PS0527, ASW +63bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0524 [go] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-19**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M worked, 3M failed; RV switch: sell DS0727, buy PS0527 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (PS0527, ASW +75bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0525 [go] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-20**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M worked, 3M failed; RV switch: sell PS0425, buy DS0725 [go] 1M flat, 3M worked; Asset-swap long in the widest long bond (PS0527, ASW +87bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0525 [go] 1M worked, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-21**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M worked, 3M failed; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (PS0527, ASW +71bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0525 [go] 1M worked, 3M flat; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-22**: Core: own the best carry-per-risk sector (PS0424, DS1023, PS1024) [go] 1M worked, 3M flat; RV switch: sell PS1026, buy PS0527 [go] 1M failed, 3M worked; Asset-swap long in the widest long bond (PS0527, ASW +62bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0126 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-25**: Core: own the best carry-per-risk sector (PS0424, PS1024, PS0425) [go] 1M worked, 3M worked; RV switch: sell DS0727, buy PS0527 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (PS0527, ASW +52bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0126 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-04-26**: Core: own the best carry-per-risk sector (PS0424, PS1024, PS0425) [go] 1M worked, 3M worked; RV switch: sell PS0425, buy DS0725 [go] 1M flat, 3M worked; Asset-swap long in the widest long bond (DS0432, ASW +51bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0126 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-04-27**: Core: own the best carry-per-risk sector (PS0424, PS1024, PS0425) [go] 1M worked, 3M worked; RV switch: sell PS0425, buy DS0725 [go] 1M failed, 3M worked; Asset-swap long in the widest long bond (DS0432, ASW +42bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0126 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-04-28**: Core: own the best carry-per-risk sector (PS0424, PS1024, PS0425) [go] 1M worked, 3M worked; RV switch: sell PS0425, buy DS0725 [go] 1M failed, 3M worked; Asset-swap long in the widest long bond (PS0527, ASW +43bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0126 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-04-29**: Core: own the best carry-per-risk sector (PS0424, PS1024, PS0425) [go] 1M worked, 3M worked; RV switch: sell PS0425, buy DS0725 [go] 1M flat, 3M worked; Asset-swap long in the widest long bond (DS0432, ASW +38bp) [wait] 1M n/a, 3M worked; No-duration spread: WZ0126 [go] 1M worked, 3M worked; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
