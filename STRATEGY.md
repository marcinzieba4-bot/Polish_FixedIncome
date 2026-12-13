# POLGB relative-value overlay vs TBSP: strategy design and backtest

Built from the 61 point-in-time desk reports (2 Jan to 31 Mar 2026) and the data behind them. It was then tested out of
sample on BondSpot fixings from 1 Apr to 11 Dec 2026. Code: `src/strategy_data.py` (panel) and
`src/strategy_backtest.py` (sleeves, engine, attribution). Results: `data/strategy/backtest.json`. Not investment advice.

## Summary: what to take from this

1. **Run it as an enhanced TBSP fund, not a duration fund.** Hold the TBSP replica. Add relative-value tilts that are
   DV01-neutral by construction. The only duration position allowed is one rare, rule-based override, capped at +0.5 years.
2. **The duration-neutral edge in POLGB is real but thin.** It earns about +8 to +10bp a year after costs, at an
   information ratio of about 0.7. Rich/cheap residuals do revert (correlation about −0.35 at 5 to 10 days, in both
   periods). But most residuals are 1 to 3bp, against half bid/offers of 0.75 to 1.5bp. **Trade only dislocations of 4bp
   or more, and hold them until they are back to the bucket median.** Any faster trading loses money after costs.
3. **The big payoff is the rare one.** The market sometimes prices NBP hikes that the MPC is not delivering. When the
   1y1y POLGB forward is more than 150bp above the NBP rate *and* even the 1Y zero is more than 25bp above it, go long
   front-end duration (+0.5y, 2Y basket). This fired twice out of sample (18 May to 12 Jun and 15 Sep to 30 Nov 2026)
   and made **+53bp**, with the NBP at 3.75% all year.
4. **Auctions are an execution signal, not a P&L signal.** Line-specific auction concessions average under 0.5bp. The
   auction average yield is within 0.5bp of the same-day fixing. Use the measured supply cycle (2s10s steepens about
   1 to 2bp into the auction and flattens after) to *time* the long-end buying the fund has to do anyway.
5. **Structural carry sleeves pay without a duration view.** All four are live on the 9 Nov 2026 data:
   - WZ floaters instead of rich sub-2Y fixed bonds: +19 to +44bp over the same-maturity asset swap.
   - Long-end asset-swap carry: 10Y ASW is 110 to 118bp.
   - BGK FPC instead of POLGBs: state-guaranteed, +24 to +44bp.
   - EUR issuer basis: POLGBs are 26 to 30bp cheaper than Poland's EUR Eurobonds on a swapped basis, which backs the
     long-end ASW position.

**Backtest, net of costs vs TBSP:** calendar 2026 to 11 Dec, TBSP +2.23%, portfolio +2.81%, **alpha +58bp** (tracking
error 32bp, IR 1.9, max drawdown −18bp). Of that, the duration-neutral part made +8bp and the rare duration tier +53bp.
The training window (Sep 2025 to Mar 2026) was flat (+1.5bp). **Caveat:** I set the tier-2 thresholds after seeing the
whole gap history, so the +53bp is *not* a clean out-of-sample number. The threshold grid (section 5) shows the result
does not depend on that exact choice.

## 1. Mandate and portfolio construction

| Item | Rule |
|---|---|
| Benchmark | TBSP.Index. Rebuilt from GPW Benchmark units: published communiqués where available, otherwise the index rules (leavers inside 6 months of the next change, entrants after 20 fixing sessions, units updated for MoF sales and buybacks). Modified duration matches the reports exactly on known dates (3.754 / 3.745 / 3.595). |
| Core | TBSP replica at market-value weights. |
| Active positions | Expressed in duration-years of NAV (MV weight × modified duration). Each sleeve nets to zero DV01, except tier 2. |
| Long-only | No bond can be underweight by more than 90% of its benchmark holding. The excess moves to other bonds in the same maturity bucket. No shorts were needed on any day of the backtest. |
| Financing | Self-financing overlay: excess P&L = Σ wᵢ (TRᵢ − repo·dt). Repo: report funding rate through Mar 2026, then NBP rate − 25bp. |
| Risk budget | Tracking error 50–75bp a year. Gross overlay about 0.7 duration-years. Active duration 0, or ≤ +0.5y when tier 2 is on. |
| Costs | Half bid/offer per change in position: 1.5bp (under 3.5Y), 1.0bp (3.5–6.5Y), 0.75bp (over 6.5Y), in yield, times duration. A 2× case (about half the quoted BondSpot spread) is in section 5. |
| Timing | Signals use the close of day t. Trades happen at the close of t+1, because the report is read before the open. Calendar trades (auctions, month-end) follow the MoF plan and the index calendar. |

## 2. What the data say: evidence from the reports

| Idea | Test | Training (to Mar 2026) | Out of sample (Apr–Dec 2026) | Verdict |
|---|---|---|---|---|
| Rich/cheap reversion, deviation from own 20-day mean | corr(signal, 10-day forward change) | −0.35 | −0.35 | Real, but too fast and too small: loses after costs at every setting |
| Rich/cheap reversion, level vs fitted NSS curve | corr, 20-day forward | −0.54 | −0.33 | **Traded (S1)**: slow, cheap enough to trade |
| Auction concession in the auctioned line | residual change T−5 → T+3, 136 line-events | +0.3bp | +0.3bp | No edge |
| Buying at auction | auction average yield − same-day fixing | −0.2bp | +0.4bp | No edge |
| Supply cycle on the curve | 2s10s, T−2..T−1 / T+1..T+3 | +2.0 / −0.5bp | +1.0 / −1.7bp | Real but 1–2bp: **execution rule**. Standalone: +6.9bp gross vs 36bp of costs |
| Month-end TBSP extension | 2s10s, last two sessions vs the rest | −0.3 vs +0.2bp a day | (pooled) | About zero after costs: execution rule only |
| 2s5s10s fly reversion | corr(z60, 20-day forward) | −0.79 | +0.02 | **Rejected**: failed out of sample |
| 5s10s reversion | corr(z60, 20-day forward); rule P&L | −0.33; −0.7bp | −0.27; +2.2bp | Rejected: negative after costs in training |
| Curve trades vs level | beta of daily 2s10s change on 5Y | 0.00 | | Curve trades really are duration-neutral |
| NBP policy gap | 1y1y POLGB forward − NBP rate | −30 → +128bp (Mar) | +40 to +196bp | **Traded (S5)** |

The war shock (28 Feb 2026) is the defining in-sample event. FRAs moved from about 40bp of *cuts* to about 75bp of
*hikes*. The 10Y rose about 110bp in March and long-end ASW widened on the cost of the fuel shield. The MPC cut to 3.75%
on 4 Mar and leaned towards holding. The NBP then held at 3.75% at every meeting through 1–2 Dec 2026.

## 3. The strategy: sleeves and rules

### A. Traded and backtested

**S1 Structural rich/cheap (main duration-neutral engine).**
- Signal: the 3-session average residual against the NSS curve fitted to the BondSpot closes (+ means cheap), minus the
  median of its maturity bucket. Buckets: 1.5–3.5Y, 3.5–6.5Y, 6.5–11Y.
- Entry: overweight a bond at +4bp or more; underweight it at −4bp or less. Size: 0.15 duration-years per bond.
- Exit: when the residual crosses back through the bucket median.
- Hedge: each bucket is DV01-neutralised with the benchmark-weighted basket of the bucket's other bonds.
- Parameters: chosen on the training window from an 18-point grid (signal type × entry × exit).
- What it ends up owning: cheap new issues during their supply phase (PS0731 +6 to +12bp, PS1031 +10bp, DS0436). What it
  ends up shorting: low-coupon legacy DS lines that index and ALM demand keep rich (DS1029, DS0432, DS1030, DS1033).

**S5a Policy anchor, curve tier (duration-neutral).**
- Entry: a 2s5s steepener (long 2Y basket, short 5Y basket, 0.25y each) when the 1y1y POLGB forward is more than 75bp
  above the NBP rate and the NBP has not hiked in 3 months.
- Mirror: a flattener when the market prices more than 75bp of cuts.
- Exit: when the gap is back inside 40bp.

**S5b Policy anchor, duration tier (the only outright duration position).**
- Entry: +0.5y in the 2Y basket against repo, only when the gap is over 150bp **and** the 1Y zero is more than 25bp
  above the NBP rate (the market prices hikes within 12 months against a holding MPC).
- Exit when any of these happens:
  - the 1Y zero falls back below the NBP rate;
  - the gap falls under 100bp;
  - the NBP hikes;
  - a −20bp NAV stop is hit (then locked until the gap has been back under 100bp).

### B. Execution overlays (no standalone P&L; they cut costs or add a few bp to trades the fund makes anyway)

1. **Auction-aware execution.** Do the long-end buying the benchmark requires (extension, inflows, coupon reinvestment)
   from the T−1 close to auction day, not after T+1. 2s10s steepens into supply and flattens over T+1..T+3.
2. **New lines.** Take new issues at the auction (PS0731 and PS1031 came 6–10bp cheap to the curve, DS0436 about
   4bp), then let S1 decide how long to keep the overweight.
3. **Index month-end.** Don't sell index leavers at the last close of the month, when every tracker sells. Sub-1Y
   leavers yield below repo (OK0127 / PS0527 / DS0727 at 3.40–3.55% vs repo 3.70% on 9 Nov), so move them into WZ
   floaters or T-bills 3–5 sessions early.
4. **Monthly supply plan.** The MoF plan, published at month-end, says which lines will be under supply. Expect them to
   trade cheap until supply moves to the next line. That is S1's richening phase.

### C. Structural and conditional sleeves (rules plus current reading; the reports lack the history to backtest them)

| Sleeve | Rule | Size | Reading on 9 Nov 2026 | Status |
|---|---|---|---|---|
| **Front-end floater swap** | Replace rich 1–2Y fixed bonds with WZ floaters + receive 1–2Y IRS (or extend in 2–3Y fixed to keep DV01), when the WZ margin over the same-maturity fixed ASW is ≥ +20bp and sub-1Y fixed yields are below repo | up to 10% NAV | WZ1127 +44, WZ0528 +34, WZ1128 +19bp; sub-1Y fixed 3.40–3.55% vs repo 3.70% | **On** (WZ1127, WZ0528) |
| **Long-end ASW carry** | Buy 10Y POLGB, pay 10Y IRS, when 10Y ASW > 100bp and the EUR issuer basis is > +15bp. Take profit below 85bp; stop at +20bp from entry | 0.25 duration-years | 10Y ASW 110–118bp (94 a month earlier); carry ≈ ASW + (WIBOR 6M − repo) ≈ 140bp a year on notional | **On** |
| **EUR issuer basis** | Local premium = POLGB ASW in PLN − Poland EUR Eurobond ASW in EUR at the same maturity. Above +25bp: POLGBs are cheap vs the issuer's own EUR curve, so keep or extend the ASW sleeve; for mandates that allow it, receive the basis (long POLGB swapped, short EUR bond). Below 0: cut the ASW sleeve; Eurobond + CCS can replace up to 5% NAV of long-end holdings | signal / ≤5% NAV | +30bp (Jan-2031), +26bp (Jun-2036); POLGB hedged into EUR yields 18–43bp more than the Eurobond | **On** (supports ASW) |
| **BGK FPC substitution** | Swap duration-matched 2029–2031 POLGBs for State-Treasury-guaranteed BGK FPC lines when the spread is ≥ 20bp. Buy at BGK auctions (no secondary bid/offer) and hold to maturity | ≤5% NAV | FPC0229 +44, FPC0630 +24, FPC0231 +25bp | **On** |
| **IZ breakeven** | Long IZ0836 vs a DV01-matched nominal (DS0436) when the breakeven is more than 1pp below the CPI path in the dashboard's linker scenario (labelled NBP 2027) | 0.15 duration-years | Breakeven 2.53% vs 4.2% (the dashboard's scenario label, not checked against the NBP projection); at that CPI it beats the nominal by about 1.2% over 12M | **On** (small) |

These five sleeves would add an estimated **+10 to +15bp a year** of duration-neutral carry (floater swap about 3–4bp,
ASW about 4–5bp, BGK about 1bp, linker about 1–2bp at the scenario CPI). That is an estimate, not a backtest result.

## 4. Backtest results (net of costs, bp of NAV vs TBSP)

| Period | TBSP | Portfolio | Alpha | Ann. alpha | TE | IR | Max DD | Costs |
|---|---|---|---|---|---|---|---|---|
| Training: Sep 2025 – Mar 2026 | +1.25% | +1.27% | +1.5bp | +3bp | 10bp | 0.30 | −4bp | 7bp |
| Reports window: Jan – Mar 2026 | −1.53% | −1.50% | +2.4bp | +10bp | 11bp | 0.89 | −4bp | 3bp |
| **Out of sample: Apr – Dec 2026** | +3.82% | +4.38% | **+55bp** | +78bp | 37bp | 2.12 | −18bp | 14bp |
| Calendar 2026 to 11 Dec | +2.23% | +2.81% | +58bp | +60bp | 32bp | 1.88 | −18bp | 17bp |

Gross P&L by sleeve. The relative-value book alone, without the duration tier, made +8.2bp net over 2026 (IR 0.69).

| Sleeve | Training | Out of sample | Gross IR (2026) | Standalone costs (2026) |
|---|---|---|---|---|
| S1 structural rich/cheap | +9.8bp | +13.4bp | 2.3 | 10.6bp |
| S5a policy curve | −0.9bp | +3.0bp | 0.3 | 3.3bp |
| S5b policy duration | 0 (never on) | +52.8bp | 1.9 | 3.5bp |

S5b episodes:

| Episode | Gap at entry | 1Y vs NBP at entry | Exit | P&L |
|---|---|---|---|---|
| 18 May – 12 Jun 2026 | 151bp | +33bp | gap 98bp | **+24.5bp** |
| 15 Sep – 30 Nov 2026 | 159bp | +31bp | 1Y back below the NBP rate | **+24.4bp** |

Active duration was non-zero on 71 of 240 sessions in 2026, and only inside these two episodes.

Monthly alpha (bp): Apr −2.6, May +16.2, Jun +10.8, Jul +2.2, Aug +4.1, Sep −9.5, Oct +16.3, Nov +20.5, Dec (to the
11th) −3.0. S1 was positive in 12 of 16 months, Sep 2025 to Dec 2026.

## 5. Robustness

- **Costs.** Halving costs gives +66bp for 2026; doubling them (about half the quoted BondSpot spread) gives +41bp. The
  duration-neutral book goes slightly negative in training at 2× costs. S1 only works at institutional switch
  execution, or folded into trades the fund makes anyway.
- **Tier-2 thresholds.** Out-of-sample net P&L across the grid: gap {100, 125, 150, 175}bp × 1Y-over-NBP {0, 15, 25, 35}bp.

  | Gap ↓ / 1Y over NBP → | 0bp | 15bp | 25bp | 35bp |
  |---|---|---|---|---|
  | 100bp | −14.6 | +40.1 | +34.2 | +46.4 |
  | 125bp | +0.7 | +42.2 | +47.5 | +54.0 |
  | 150bp | +51.5 | +51.5 | +49.3 | +25.5 |
  | 175bp | +27.6 | +27.6 | +27.6 | +32.4 |

  Positive in 15 of 16 cells. The loosest cell (100bp, 0bp) fires in the March sell-off, loses −8.8bp in training and
  −14.6bp out of sample. Requiring the 1Y itself to price hikes is what stops it buying into a sell-off. File:
  `data/strategy/tier2_sensitivity.json`.
- **S1 parameter grid** (`rv_grid` in `backtest.json`). The level signal with exit at the median is positive in both
  windows at 3–4bp entries (+3.0 / +5.0bp and +2.2 / +2.1bp at standalone size). All 12 settings using the deviation
  signal lose money in both windows.

## 6. Positions at the 11 Dec 2026 close

- **Policy.** The gap is 112bp and the 1Y zero is +5bp over the NBP rate (3.75%). S5a is on: 2s5s steepener, long WS0429
  / PS0729 / DS1029 / PS0728 / OK0129, short PS0731 / DS0432 / PS0131 / PS1031. S5b is **off**. It needs the gap over
  150bp and the 1Y more than 25bp over the NBP rate.
- **S1.**
  - Overweight (cheap): WS0429, PS0731 and DS0436, 0.15y each.
  - Underweight (rich): DS0432, DS1030 and DS1033, −0.15y each, and DS1029, −0.135y.
  - Bucket hedges: PS0730, PS0131 and PS1031.
  - Signals in bp: DS0432 −4.9, DS1029 −4.8, DS1030 −4.7 and DS1033 −4.0 (rich); OK0129 +2.4, DS1035 +2.2, PS0731 /
    PS1031 +1.8 (cheap).
- **Structural (9 Nov readings).**
  - Floater swap on WZ1127 and WZ0528.
  - Long-end ASW carry on, around DS0436 / DS1035.
  - BGK FPC0229 / FPC0630 / FPC0231 at auctions.
  - IZ0836 breakeven at small size.
  - EUR basis: stay in local POLGBs.
- TBSP modified duration is 3.57. Portfolio active duration is 0.00.

## 7. Risk limits and governance

- Active duration is 0 at all times outside S5b. S5b is capped at +0.5y with a −20bp NAV stop. No other sleeve may
  carry a net DV01 above ±0.02y (rounding).
- Gross overlay ≤ 1.0 duration-years. Per-bond overlay ≤ 0.2y. Underweight ≤ 90% of the benchmark holding.
- Tracking-error budget: 75bp a year ex ante. Cut sleeve sizes pro rata if realised TE over 60 days exceeds 100bp.
- Liquidity stress: when the quoted BondSpot bid/offer is more than twice its 3-month median (as in Feb–Mar 2026), freeze
  new S1 entries. Exits are still allowed.
- Review triggers: an NBP decision against the market's pricing; MoF switches or cancels auctions (as on 9 and 18 Mar
  2026); rating actions (S&P review on 8 May 2026).

## 8. How to rerun or extend

```bash
pip install -r requirements.txt
python src/fetch_history.py 2026-12-14 2026-12-31 --out data/strategy/fixing_history_full.json   # extend the fixings
python src/strategy_data.py --rebuild        # panel: prices, risk, TR, NSS residuals, TBSP replica (~10 min)
python src/strategy_backtest.py --grid       # sleeves, attribution, cost sensitivity -> data/strategy/backtest.json
```

To extend: add NBP decisions to `NBP` / `NBP_HIKES` in `strategy_backtest.py`, new GPW Benchmark communiqués to
`data/index_portfolios.json`, and new MoF operations to `data/market/mof_operations_2026.json`.

## 9. Caveats

- Residuals come from my own NSS fit on fixings (correlation 0.89 with the reports' residuals; mean absolute difference
  1.2bp).
- The TBSP replica between published communiqués is rebuilt by rule. Its returns are not the official index levels,
  which the BondSpot page does not serve by date.
- Costs are modelled, not observed. Floater, ASW, BGK, EUR-basis and linker sleeves are not backtested, because the
  reports have no history of IRS, WIBOR, Eurobond or CPI for those instruments.
- The out-of-sample period has only two S5b episodes. Treat its P&L as one regime, NBP on hold while the market prices
  hikes, not as a stable return stream.
