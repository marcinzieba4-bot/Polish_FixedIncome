# Hindsight 2022-02 (February 2022: 20 reports, R 1-28 Feb; scored at R+1M and R+3M with BondSpot fixings to mid-2022)

Never shown inside a report. Scores: `src/hindsight.py` (excess return over repo; flat = |excess| < 0.10%). ASW and hedged-Bund items need
later snapshots and stay n/a until the coordinator re-runs hindsight after the merge.

## What the reports said at the time vs what happened
- **The reports' regime read:** NBP at 2.25% then 2.75% (8 Feb, plus a reserve-ratio rise), FRAs pricing ~150-200bp more within 12 months,
  Glapiński's "4% is an asphalt road", and from 11 Feb a mounting war scare that became the 24 Feb invasion (R 25 Feb onward). The market
  already priced a ~4.75-5% terminal rate by the last week of the month. Yet the reports kept "carry: go" every day, because the rule-based
  idea looks at carry per unit of risk, not at how much tightening the forward curve still under-priced.
- **What happened next (hindsight only):** the front end and belly sold off hard into March-May as the NBP accelerated and CPI rose far above
  the 9.2% January print; the zloty weakened sharply after the invasion and then recovered part of it.

## Scores in one line each
- **Carry (DS1023/PS0424/PS1024), go every day: failed 20/20 at 1M and 3M** (avg -2.6% and -4.7% vs repo). Owning 1-3Y paper into an
  accelerating hiking cycle lost money even with ~150bp of hikes already priced.
- **Floaters (WZ), go every day: failed 20/20** (avg -1.9% / -2.6%). WZ prices fell as discount margins widened (probably the war/risk-off and heavy
  WZ supply at the auctions), and the 6M coupon lag means the May reset only partly compensates within the horizon.
- **Linker (IZ0823), wait every day: would have worked 19-20/20** (avg +1.8% / +4.1%). The CPI indexation was the one hedge that paid; the
  "wait" signal left this on the table.
- **RV switches:** WS0429 -> WS0428 (short-end-of-the-long-end) worked or was flat; PS0425 -> DS0725 mostly flat at 1M and failed at 3M.

## What was useful
1. FRA pricing in the reports was a better guide than the "carry: go" label: the reports quoted 150-200bp of hikes priced, and reality
   delivered more. A carry idea gated on "FRAs under-price the official path" would have switched off.
2. The inflation hedge (IZ0823) was the correct trade from the January CPI print onward; the linker rule needs a breakeven-vs-CPI-path
   trigger rather than waiting.
3. Floater DM is not a free inflation hedge in a risk-off: the WZ idea should be conditioned on spread/liquidity risk.


| Idea type | n | 1M worked/failed/flat/n.a. | 1M avg excess % | 3M worked/failed/flat/n.a. | 3M avg excess % |
|---|---|---|---|---|---|
| carry | 20 | 0/20/0/0 | -2.5633 | 0/20/0/0 | -4.658 |
| rv_switch | 20 | 10/1/9/0 | 0.1121 | 3/14/3/0 | -0.1878 |
| asw_long | 20 | 0/0/0/20 | None | 0/0/0/20 | None |
| floater | 20 | 0/20/0/0 | -1.9302 | 0/20/0/0 | -2.6219 |
| linker | 20 | 19/0/1/0 | 1.7867 | 20/0/0/0 | 4.0598 |
| hedged_bund | 20 | 0/0/0/20 | None | 0/0/0/20 | None |

## Reports

- **2022-02-01**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell PS0425, buy DS0725 [go] 1M flat, 3M failed; Asset-swap long in the widest long bond (DS1030, ASW −7bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ1129 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-02-02**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M flat; Asset-swap long in the widest long bond (DS1029, ASW −8bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0528 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M flat, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-02-03**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS1029, ASW −9bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0528 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-02-04**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M flat; Asset-swap long in the widest long bond (DS1029, ASW −10bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ1129 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [avoid] 1M n/a, 3M n/a
- **2022-02-07**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M worked; Asset-swap long in the widest long bond (DS1029, ASW −14bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ1129 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-02-08**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell PS0425, buy DS0725 [go] 1M flat, 3M failed; Asset-swap long in the widest long bond (DS0432, ASW −4bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ1129 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-02-09**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell PS0425, buy DS0725 [go] 1M flat, 3M failed; Asset-swap long in the widest long bond (DS0432, ASW 0bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ1129 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-02-10**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell WS0429, buy WS0428 [go] 1M flat, 3M failed; Asset-swap long in the widest long bond (DS0432, ASW 0bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0528 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-02-11**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell WS0429, buy WS0428 [go] 1M worked, 3M flat; Asset-swap long in the widest long bond (DS0432, ASW −1bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ1126 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-02-14**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell PS0425, buy DS0725 [go] 1M worked, 3M failed; Asset-swap long in the widest long bond (DS0432, ASW −2bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0528 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-02-15**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell PS0425, buy DS0725 [go] 1M worked, 3M failed; Asset-swap long in the widest long bond (DS0432, ASW −6bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ1126 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-02-16**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell PS0425, buy DS0725 [go] 1M flat, 3M failed; Asset-swap long in the widest long bond (DS1029, ASW −6bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ0528 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-02-17**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell PS0425, buy DS0725 [go] 1M worked, 3M failed; Asset-swap long in the widest long bond (DS1029, ASW −8bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ1131 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-02-18**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell PS0425, buy DS0725 [go] 1M flat, 3M failed; Asset-swap long in the widest long bond (DS1029, ASW −6bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ1131 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-02-21**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell PS0425, buy DS0725 [go] 1M flat, 3M failed; Asset-swap long in the widest long bond (DS1029, ASW −2bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ1126 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-02-22**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell PS0425, buy DS0725 [go] 1M failed, 3M failed; Asset-swap long in the widest long bond (DS0432, ASW +3bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ1126 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-02-23**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell PS0425, buy DS0725 [go] 1M worked, 3M failed; Asset-swap long in the widest long bond (DS1029, ASW +6bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ1126 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-02-24**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell PS0425, buy DS0725 [go] 1M worked, 3M failed; Asset-swap long in the widest long bond (DS0432, ASW +6bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ1126 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-02-25**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell PS0425, buy DS0725 [go] 1M flat, 3M failed; Asset-swap long in the widest long bond (DS0432, ASW +11bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ1126 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
- **2022-02-28**: Core: own the best carry-per-risk sector (DS1023, PS0424, PS1024) [go] 1M failed, 3M failed; RV switch: sell WS0429, buy WS0428 [go] 1M flat, 3M worked; Asset-swap long in the widest long bond (DS1029, ASW +6bp) [wait] 1M n/a, 3M n/a; No-duration spread: WZ1126 [go] 1M failed, 3M failed; Linker vs nominal: IZ0823 [wait] 1M worked, 3M worked; PLN cash: 1Y Bund/Schatz hedged into PLN vs short POLGB [go] 1M n/a, 3M n/a
