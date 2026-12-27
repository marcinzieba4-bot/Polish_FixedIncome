# POLGB relative-value overlay vs TBSP: strategy design and backtest

Built from the 61 point-in-time desk reports (2 Jan to 31 Mar 2026) and the data behind them. It was then tested out of
sample on BondSpot fixings from 1 Apr to 11 Dec 2026, and on 13 Dec 2026 re-run unchanged over the whole 2021–2026
retrospective archive (section 0). Code: `src/strategy_data.py` (panel) and `src/strategy_backtest.py` (sleeves, engine,
attribution); `src/strategy_history.py` and `src/strategy_history_backtest.py` for the history run. Results:
`data/strategy/backtest.json` and `data/strategy/history/backtest_history.json`. Not investment advice.

**Complete report (13 Dec 2026): [REPORT.md](REPORT.md).** One place for the sleeves that work (S6, S1, S5b, the
execution rules), their results at bid/ask 0.04 / 0.06 / 0.08 / 0.10 in price with switches at one spread, full risk
statistics (drawdowns, VaR, worst months, correlations, stress, cash need), what does not work, TFI limits and
governance. It plans on the 2025–26 record, which is weaker than the six-year average.

**In-sample study (13 Dec 2026): [INSAMPLE.md](INSAMPLE.md).** It covers auctions, rich/cheap reshuffling (also as
active weights vs TBSP), ASW carry, the front-end basis, curve momentum vs reversion and roll-down on 2021–2026, with
costs in ticks (0.01 of price). Its main finding is a 10Y auction-cycle duration sleeve: underweight from T-3 to T,
overweight from T to T+5. It breaks even at about 14 ticks per side. That sleeve is now **S6** and part of the adopted
mix (section 0b).

**Execution costs.** Every result is now also shown at **your costs**: a 0.04 price bid/ask on 5Y paper, i.e. 0.45bp of
yield per side, about 0.9 / 2 / 3.4 ticks at 2Y / 5Y / 10Y. Model costs are about 2.9 / 4.5 / 6 ticks.

## 0. Whole-history test, 2021–2026: read this first

The same rules and parameters were re-run on every session from 4 Jan 2021 to 11 Dec 2026 (1,491 sessions). Inputs are
the archive's BondSpot fixings and all 72 published TBSP.Index portfolios. Jan 2021 – Aug 2025 was never looked at when
the rules were set. That window covers the 2021–22 hiking cycle (0.10% → 6.75%), the 2023 cuts, the 2024 hold and the
2025 easing. The rebuilt TBSP matches the official index within ±4bp in every calendar year (2021 −9.77% vs −9.74%,
2022 −5.00% vs −5.03%, 2023 +12.79% vs +12.80%, 2024 +3.31% vs +3.27%, 2025 +9.52% vs +9.51%, 2026 to 30 Nov +1.77% vs
+1.81%; official figures from the GPW Benchmark year-end "stopy zwrotu" sheets).

What the history changes:

1. **The 2026 result was mostly one regime.** Over six years the frozen rules made **+70bp** at base costs (about +12bp a
   year, IR 0.64). Only **+13bp** of that came in the 4⅔ never-seen years (about +3bp a year). If every trade pays the
   quoted BondSpot bid/ask, scaled month by month, the never-seen years show −43bp. The rare duration tier fired only
   in 2026.
2. **The rich/cheap signal is real every year; the money is decided by execution.** S1 is positive gross in every year
   (+8 to +56bp). The level-reversion correlation is −0.22 to −0.46 in each year. Net of base costs, S1 made +44bp over
   six years (IR 0.61); at quoted-spread costs, −14bp. The high-dispersion year 2022 made most of it.
3. **Trade fewer, larger dislocations (hindsight).** Raising the S1 entry from 4bp to 6–8bp keeps the gross and cuts
   trading costs by about 40%: +45bp over six years at base costs, and positive at quoted-spread costs (+7bp at 6bp,
   +14bp at 8bp) instead of −14bp. Exiting at the bucket median beats later exits over 2021–2026 at every entry level.
4. **Drop S5a.** The 2s5s policy-curve tier lost 10bp gross over the never-seen years and 8bp over six years: noise, and
   it costs money to trade.
5. **The hike guard on the duration tier is what makes it safe.** Without the "no NBP hike in the last 3 months" rule,
   tier 2 would have bought the 2Y three times into the hiking cycle and lost **−102bp**:
   - Oct 2021: −29bp;
   - after Russia's invasion of Ukraine (28 Feb 2022): −39bp;
   - Oct 2022: −34bp.

   With the guard it never fired before 2026. The 1Y-above-NBP+25bp condition also held up: every looser threshold that
   fired in 2021–2025 (one episode each) lost money (−14 to −22bp).
6. **The execution rules hold up.**
   - Auctions: 2s10s steepens into the auction in 5 of 6 years (+1.3 to +3.4bp, T−3 to T−1) and flattens after it.
   - Month-end: 2s10s flattens over the last two sessions of the month in 5 of 6 years (−0.3 to −5.1bp a day, against
     −0.4 to +0.6bp on other days).
   - As standalone trades neither pays: auctions +85bp gross vs 276bp of costs; month-end +44bp vs 63bp.

**Revised strategy (a candidate chosen with hindsight on 2021–2026; it must prove itself forward before sizing up):**
S1 with a 6bp entry and exit at the bucket median, S5b unchanged with its hike guard, no S5a. Results:
- 2021–2026: +95bp at base costs (IR 0.99), +55bp at quoted-spread costs.
- Never-seen years: +39bp and +2bp.

**Two bugs the history exposed (both fixed; 2026 results unchanged to 0.01bp).**
- In the thin 2021–22 curve (17–19 lines), S1 could flag every benchmark bond in a bucket. That left the bucket unhedged
  and leaked duration on 267 sessions. The bucket now nets to zero by shrinking its larger side.
- Four fixings were missing for one session (OK0722 12 Oct 2021, OK0426 22 Feb 2024, DS0432 and DS1033 3 Apr 2025). They
  now carry the previous close, flagged stale and kept out of the curve fit. The 3 Apr 2025 gap had cost the TBSP replica
  about 34bp.

## 0b. Adopted mix, 13 Dec 2026: S1 + S5b + S6 (auction sleeve)

**What changed, and why.**
- The in-sample study found one large, stable edge: the 10Y auction cycle (INSAMPLE.md section 2). It is now sleeve
  **S6** (rule in section 3A). The code keeps the frozen set as `CORE_SLEEVES`; the new set is
  `ADOPTED_SLEEVES = ("rv", "pol_dur", "auc10")` in `src/strategy_backtest.py`.
- S5a is dropped (section 0, item 4).
- **S1 stays at the frozen 4bp entry.** At your costs the 4bp entry beats 6bp and 8bp (INSAMPLE.md section 3). The 6bp
  suggestion in section 0 applies only at model or quoted costs.
- `strategy_backtest.py` gained a `user` cost profile (0.45bp of yield per side at every maturity). That is the
  `cost_profile="user"` argument of `Panel`.

**Whole history, 2021–2026, net bp of NAV vs TBSP.** "× regime" scales costs each month by the quoted BondSpot spread
(section 4b), which stresses 2022.

| Mix | Model costs | Model × regime | **Your costs** | Your costs × regime |
|---|---|---|---|---|
| **Adopted: S1 + S5b + S6** | +300 (IR 1.50) | +169 (IR 0.84) | **+405 (IR 2.03)** | **+339 (IR 1.70)** |
| S6 alone (0.25 dur-yr) | +206 (IR 1.24) | +132 (IR 0.79) | +249 (IR 1.50) | +204 (IR 1.23) |
| S1 + S5b, without S6 | +93 (IR 0.93) | +35 (IR 0.34) | +155 (IR 1.56) | +133 (IR 1.33) |
| S1 alone | +44 (IR 0.61) | −14 | +103 (IR 1.48) | +82 (IR 1.16) |
| Frozen rules (S1 + S5a + S5b) + S6 | +278 (IR 1.34) | +145 (IR 0.69) | +387 (IR 1.87) | +321 (IR 1.55) |
| Frozen rules, for reference | +70 (IR 0.64) | +10 | — | — |

Adopted mix at your costs:
- Tracking error is 34bp a year (budget 75bp) and the worst drawdown −66bp, in 2022.
- Never-seen window (Jan 2021 – Aug 2025): +308bp. Sep 2025 – Dec 2026: +97bp.
- S6 made +313bp gross for 64bp of costs.
- Active duration averaged +0.05 dur-yr. The maximum was +1.0, with S5b and two overlapping S6 windows.
- No bond ever needed a short; the deepest underweight was 90% of the benchmark holding.

Net by year, bp:

| Mix, cost case | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 to 11 Dec |
|---|---|---|---|---|---|---|
| Adopted, your costs | +0.6 | +152.9 | +73.8 | +50.7 | +39.3 | +87.7 |
| Adopted, model costs | −19.7 | +133.9 | +54.1 | +37.4 | +24.3 | +70.6 |
| S6 alone, your costs | −16.9 | +104.8 | +60.4 | +45.2 | +35.5 | +20.1 |
| S1 alone, your costs | +17.6 | +47.9 | +13.4 | +5.1 | +3.7 | +15.8 |

**On the 2026 panel** (the original design data; net bp, model costs / your costs):

| Period | Model costs | Your costs |
|---|---|---|
| Training, Sep 2025 – Mar 2026 | −15.2 | −6.6 |
| Reports window, Jan – Mar 2026 | −18.0 | −14.6 |
| Out of sample, Apr – Dec 2026 | **+88.5** (IR 2.67) | **+102.3** (IR 3.10) |
| Calendar 2026 to 11 Dec | +70.5 | +87.7 |

In the reports window S6 lost 17bp gross. That was the stressed Feb–Mar 2026 period: spreads were wide and the MoF
switched or cancelled auctions on 9 and 18 March. Over Apr–Dec it made +49bp gross. The frozen rules made +57.6bp over
calendar 2026.

**Read this as in-sample.** S6 and the mix were chosen after seeing 2021–2026. The auction cycle passes a placebo test,
holds without 2022 and has the right sign in every year, but it is about half as large in 2025–26 as in 2022–23. Only
results after 11 Dec 2026 can confirm the mix.

**Scaling S6 and execution costs (13 Dec 2026): [AUCTION_LEVERAGE.md](AUCTION_LEVERAGE.md).**
- It tests S6 at 0.25–2.0 dur-yr, at bid/ask of 0.04–0.10 in price, with switches priced at one spread.
- It sets out what a TFI fund may do: an FIO may borrow at most 10% of NAV and may not short-sell.
- Recommendation: run S6 at 0.5 dur-yr. Sell the 10Y underweight into cash, and do the overweight as a 2Y → 10Y switch,
  so no borrowing is needed.
- The mix then nets +85 to +121bp a year (IR 1.4–1.9) depending on cost, with tracking error of 62bp.
- The code default stays at 0.25 with cash funding until that is decided (`PAR["auc10_size"]`, `PAR["auc10_fund"]`).

## Summary of the 2026 design and first test (see section 0 for the 2021–2026 verdict)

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

**S6 Auction cycle in the 10Y (short-term duration; adopted 13 Dec 2026, chosen in-sample, see section 0b).**
- Calendar: every MoF auction day T, sale or switch, from the published calendar.
- From the close of T-3 to the close of T: −0.25 duration-years in the 10Y basket (TBSP members, 6.5–11Y) vs TBSP.
- From the close of T to the close of T+5: +0.25 duration-years.
- Overlapping auctions add up, so the range is −0.25 to +0.5 dur-yr. The sleeve is flat outside these windows.
- Why it works: yields rise about 4bp into supply and fall about 5bp in the five sessions after it, net of drift.
  The cycle is in every year 2021–2026 (INSAMPLE.md section 2).
- Break-even is about 14 ticks per side, against your 3.4 ticks at the 10Y.
- Code: `s6_auction10` in `src/strategy_backtest.py`; parameters `auc10_size`, `auc10_pre`, `auc10_post`.
- Auction dates come from `data/market/mof_operations_2026.json` and the history inputs
  (`data/strategy/history/inputs.json`).
  Add each new MoF operation and rerun `src/strategy_history.py`, or rebuild the panel, or the sleeve will not trade it.
  The December 2026 auctions are not in the data yet.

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
| 18 May – 12 Jun 2026 | 151bp | +33bp | gap 98bp | **+30.9bp** |
| 15 Sep – 30 Nov 2026 | 159bp | +31bp | 1Y back below the NBP rate | **+21.9bp** |

Episode P&L runs from the first traded session (the one after the decision) to two sessions after the exit decision.
An earlier version of this table split the same +52.8bp as +24.5 / +24.4bp by calendar dates.

Active duration was non-zero on 71 of 240 sessions in 2026, and only inside these two episodes.

Monthly alpha (bp): Apr −2.6, May +16.2, Jun +10.8, Jul +2.2, Aug +4.1, Sep −9.5, Oct +16.3, Nov +20.5, Dec (to the
11th) −3.0. S1 was positive in 12 of 16 months, Sep 2025 to Dec 2026.

## 4b. Whole-history results, 2021–2026 (frozen rules)

Base costs as in section 1. "Quoted" scales them each month by that month's median quoted BondSpot bid/ask relative to
Jan–Mar 2026, by maturity bucket. The scale is about 1× in 2021 and 2024, 2.4–3.9× in mid-2022 and 1.4–1.7× in 2023.
Quoted spreads overstate dealer execution, so treat "quoted" as a stress case rather than a forecast.

| Year | NBP | TBSP official | TBSP rebuilt | Portfolio | Alpha | IR | Costs | Alpha at quoted costs | S1 gross | S5a gross | S5b gross |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | 0.10 → 1.75% | −9.74% | −9.77% | −9.82% | −4.9bp | −0.50 | 24bp | −9.1bp | +26.0 | −7.1 | 0 |
| 2022 | 1.75 → 6.75% | −5.03% | −5.00% | −4.66% | **+35.3bp** | 1.77 | 20bp | +3.1bp | +56.5 | 0 | 0 |
| 2023 | 6.75 → 5.75% | +12.80% | +12.79% | +12.78% | −0.9bp | −0.05 | 21bp | −16.3bp | +20.7 | +4.6 | 0 |
| 2024 | 5.75% | +3.27% | +3.31% | +3.17% | −13.5bp | −1.06 | 13bp | −16.3bp | +8.8 | −8.6 | 0 |
| 2025 | 5.75 → 4.00% | +9.51% | +9.52% | +9.48% | −3.4bp | −0.41 | 12bp | −4.6bp | +8.3 | +1.2 | 0 |
| 2026 to 11 Dec | 4.00 → 3.75% | | +2.24% | +2.83% | **+57.6bp** | 1.88 | 17bp | +53.6bp | +19.6 | +2.2 | +52.8 |
| **Never seen: Jan 2021 – Aug 2025** | | | +5.96% | +6.09% | **+12.8bp** | 0.19 | 86bp | −43.3bp | +116.4 | −10.2 | 0 |
| **Full: 2021 – 2026** | | | +11.83% | +12.62% | **+70.3bp** | 0.64 | 107bp | +10.4bp | +139.9 | −7.7 | +52.8 |

Active duration was zero on every session of 2021–2025 and non-zero only during the two 2026 tier-2 episodes. No shorts
were needed; underweights never exceeded 90% of the benchmark holding.

Variants, net bp (base costs / quoted costs):

| Variant | Never seen | 2026 | 2021–2026 |
|---|---|---|---|
| Frozen rules (S1 + S5a + S5b) | +12.8 / −43.3 | +57.6 / +53.6 | +70.3 / +10.4 |
| Frozen without S5a | +34.5 / −20.5 | +58.3 / +54.9 | +93.0 / +34.9 |
| S1 alone, entry 4bp (frozen) | +34.5 / −20.5 | +8.9 / +6.6 | +43.7 / −13.5 |
| S1 alone, entry 6bp (hindsight) | +38.5 / +1.8 | +5.8 / +4.2 | +45.2 / +6.7 |
| S1 alone, entry 8bp (hindsight) | +37.3 / +6.8 | +7.1 / +6.2 | +45.6 / +14.1 |
| Revised: S1 entry 6bp + S5b, no S5a (hindsight) | +38.5 / +1.8 | +55.2 / +52.5 | **+94.6 / +55.1** |
| S5b without the hike guard (gross) | −101.7 | +52.8 | −48.8 |

S1 exits later than the bucket median (1bp or 2bp) lose to the median exit over 2021–2026 at every entry level, and in
most single years.
Full grid: `s1_grid` in `backtest_history.json`.

The reports' evidence, re-tested by year:

| Year | Policy gap range | Rich/cheap reversion corr (20d) | Auctions | 2s10s T−3→T−1 | 2s10s T→T+3 | 2s10s a day, last 2 sessions / other |
|---|---|---|---|---|---|---|
| 2021 | −5 … +252bp | −0.30 | 21 | −0.43 | +0.17 | −1.16 / −0.44 |
| 2022 | −64 … +263bp | −0.36 | 22 | +2.12 | −2.45 | −5.12 / +0.63 |
| 2023 | −214 … −13bp | −0.46 | 23 | +3.40 | −1.65 | +0.59 / −0.02 |
| 2024 | −116 … −5bp | −0.36 | 34 | +3.07 | −0.77 | −2.51 / +0.50 |
| 2025 | −147 … +55bp | −0.22 | 34 | +1.71 | −0.78 | −1.67 / +0.47 |
| 2026 | −34 … +197bp | −0.37 | 29 | +1.27 | −0.65 | −0.31 / +0.16 |

Tier-2 threshold grid on the never-seen window (net bp; episodes in brackets):

| Gap ↓ / 1Y over NBP → | 0bp | 15bp | 25bp | 35bp |
|---|---|---|---|---|
| 100bp | −22.0 (1) | −15.4 (1) | 0 (0) | 0 (0) |
| 125bp | −14.3 (1) | −15.4 (1) | 0 (0) | 0 (0) |
| 150bp | −15.4 (1) | −15.4 (1) | 0 (0) | 0 (0) |
| 175bp | 0 (0) | 0 (0) | 0 (0) | 0 (0) |

The chosen cell (150bp, 25bp) never fired in 2021–2025. The never-seen data cannot confirm tier 2's 2026 gains; it
only shows that the rule stayed out of the way when hikes were real.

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

- Active duration is 0 at all times outside S5b and S6.
  - S5b is capped at +0.5y with a −20bp NAV stop.
  - S6 runs from −0.25y to +0.5y, and only inside its auction windows (close T-3 to close T+5).
  - No other sleeve may carry a net DV01 above ±0.02y (rounding).
- Gross overlay ≤ 1.0 duration-years. Per-bond overlay ≤ 0.2y. Underweight ≤ 90% of the benchmark holding.
- Tracking-error budget: 75bp a year ex ante. Cut sleeve sizes pro rata if realised TE over 60 days exceeds 100bp.
- Liquidity stress: when the quoted BondSpot bid/offer is more than twice its 3-month median (as in Feb–Mar 2026), freeze
  new S1 entries. Exits are still allowed.
- Review triggers: an NBP decision against the market's pricing; MoF switches or cancels auctions (as on 9 and 18 Mar
  2026); rating actions (S&P review on 8 May 2026).

Changes recommended by the 2021–2026 test (section 0). The code keeps the frozen parameters so the record stays clean:
- Keep the S5b hike guard as a hard rule. Without it the tier would have lost 102bp in 2021–22.
- Suspend S5a.
- Run S1 with a 6bp entry as the forward candidate. Track it against the frozen 4bp setting from 12 Dec 2026, and adopt
  it only if it holds up.
- Size S1 to execution quality. It pays at about 1–1.5bp half-spreads and not at quoted BondSpot spreads in stressed
  months: apply the bid/offer freeze above, and fold S1 trades into auction and switch flows where possible.

Added by the in-sample study and the adopted mix (13 Dec 2026, section 0b):
- At your costs (0.45bp of yield per side), keep S1 at the frozen 4bp entry. It nets about +19bp a year, IR 1.5, and
  was positive in all six years. Use the threshold rule, not a continuous tilt against TBSP (INSAMPLE.md section 3.1).
- Run S6 at 0.25 dur-yr. Stop it after four consecutive quarters of negative net P&L.
- Do not tie S6 to the bid/offer freeze above. S6 lost 17bp gross in the Jan–Mar 2026 stress, but its best year was
  the wide-spread year 2022 (+105bp at your costs).
- Execution rules:
  - buy long lines at the auction or the close of T, never on T-1 (about 16 ticks better);
  - add no 10Y duration in the three sessions before an auction;
  - buy bonds joining TBSP during the two weeks after month-end, not at the month-end close (about 6 ticks).

## 8. How to rerun or extend

```bash
pip install -r requirements.txt
python src/fetch_history.py 2026-12-14 2026-12-31 --out data/strategy/fixing_history_full.json   # extend the fixings
python src/strategy_data.py --rebuild        # panel: prices, risk, TR, NSS residuals, TBSP replica (~10 min)
python src/strategy_backtest.py --grid       # sleeves, attribution, cost sensitivity -> data/strategy/backtest.json
```

Whole-history run (2021–2026, from the retrospective archive already in the repository):

```bash
python src/strategy_history.py                    # stitch fixings, statics, TBSP portfolios, NBP path -> data/strategy/history/inputs.json
python src/strategy_data.py --rebuild --history   # 1,580-session panel (about 13 minutes on 4 cores)
python src/strategy_history_backtest.py           # -> data/strategy/history/backtest_history.json
python src/strategy_history_backtest.py --s6      # only the S6 / adopted-mix runs (4 cost cases), merged into the same file (~15 s)
python src/strategy_history_backtest.py --lev     # S6 size x bid/ask 0.04-0.10 x funding, switch pricing -> ["s6_leverage"] (~30 s)
python src/strategy_history_backtest.py --report  # REPORT.md: sleeves + portfolios x bid/ask 0.04-0.10, risk cards -> ["report"] (~10 s)
python src/build_strategy_page.py                 # report page incl. the 2021–2026 section -> dist/strategy/index.html
```

In-sample study (needs the history inputs and panel above):

```bash
python src/strategy_insample.py                   # -> data/strategy/history/insample.json + insample_tables.md (~20 s)
```

**Live run and the daily strategy desk (from 14 Dec 2026).**

The adopted mix (Portfolio B: S1 + S5b + S6 at 0.5 dur-yr, hybrid funding, bid/ask 0.06, switches at one spread) runs
live after every BondSpot close. The result is the "What to do now" card at the top of the dashboard: the trades for
the coming closes with tickets, the reasons, the market background, the book and the record. The "Strategy document"
button on the dashboard opens `REPORT.md` rendered at `/polishfi/strategy/`.

```bash
python src/strategy_live.py            # fetch new fixings, extend the history panel, run, -> data/strategy/live/today.json
python src/build_strategy_desk.py --page <dashboard.html> --out dist/polishfi/index.html   # card + button (idempotent)
python src/build_strategy_doc.py       # REPORT.md -> dist/polishfi/strategy/index.html
python src/publish_strategy_desk.py    # download the live dashboard, insert the card, upload both pages, check live
```

Hand-kept inputs, all in `data/strategy/live/`:
- `events.json`: every MoF sale or switch auction (S6 needs the date three sessions ahead), NBP decisions, the next MPC
  meeting, new TBSP communiqués and statics for any new fixed-rate line. Give each row a source.
- `notes.json`: the day's market background (news, supply, MPC), with sources. The card shows it only when it is dated
  for the same close or later.

`publish_strategy_desk.py` reads its targets from `PFI_S3_BUCKET`, `PFI_S3_PREFIX`, `PFI_CF_DIST` and `PFI_SITE`. They
are not stored in this repository. A weekday scheduled task runs all of this after the close and commits the outputs.
The live run adds the 9 Dec 2026 sale, which the report's inputs (to 25 Nov) did not have. That moves the 2021–2026
total by +0.9bp, to +646bp at 0.06.

To extend: add NBP decisions to `NBP` / `NBP_HIKES` in `strategy_backtest.py`, new GPW Benchmark communiqués to
`data/index_portfolios.json`, and new MoF operations to `data/market/mof_operations_2026.json`.

## 9. Caveats

- Residuals come from my own NSS fit on fixings (correlation 0.89 with the reports' residuals; mean absolute difference
  1.2bp).
- The TBSP replica uses every published portfolio from Nov 2020 to Oct 2026; only Nov 2026 is rebuilt by rule. Its
  calendar-year returns match the official index within ±4bp for 2021–2025 and 2026 to 30 Nov.
- The "quoted" cost case scales costs by the month's median quoted BondSpot bid/ask. That captures the regime (2022
  spreads were 2.4–3.9× the Jan–Mar 2026 level) but overstates what a dealer-facing desk pays.
- The revised strategy in section 0 (S1 entry 6bp, no S5a) was chosen after seeing 2021–2026. Its numbers are in-sample;
  only results after 11 Dec 2026 can confirm it.
- The same holds for S6 and the adopted mix (section 0b). The auction cycle has been shrinking: 2025–26 is about half
  of 2022–23.
- "Your costs" assume a constant 0.45bp of yield per side at every maturity and size. Your 10Y quote and stressed months
  will differ; the "× regime" column shows the stressed case.
- The rare duration tier has two trades in six years, both in 2026. The history shows that its guards kept it out of
  the hiking cycle, not that it makes money in general.
- Costs are modelled, not observed. Floater, ASW, BGK, EUR-basis and linker sleeves are not backtested, because the
  reports have no history of IRS, WIBOR, Eurobond or CPI for those instruments.
- The out-of-sample period has only two S5b episodes. Treat its P&L as one regime, NBP on hold while the market prices
  hikes, not as a stable return stream.
