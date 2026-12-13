# In-sample study, Jan 2021 to Dec 2026: what pays after costs in POLGBs

This study tests the ideas the user asked about on the whole 2021–2026 history. The ideas are:
- auctions (the main focus; short-term duration plays allowed);
- reshuffling cheap vs rich bonds, including as active weights against the TBSP benchmark;
- the asset-swap spread (ASW = bond yield minus a maturity-matched IRS) and its carry;
- the front-end basis (1–3Y bonds vs IRS);
- curve momentum vs reversion;
- roll-down.

The study runs on the same data as the strategy backtest:
- BondSpot second fixings for every fixed-rate POLGB, 1,509 sessions;
- the TBSP replica's weights;
- NBP rate and repo;
- LSEG/bank-sheet PLN IRS (1–10Y) and WIBOR 6M;
- 154 MoF auction days, with lines, sold/demand and, for 2021, 2022, 2025 and late 2026, the average price per line.

Code: `src/strategy_insample.py`. Results: `data/strategy/history/insample.json`, and all tables in `data/strategy/history/insample_tables.md`.

**Update, 13 Dec 2026.**
- Every result is now priced at **your execution costs** as well as the model costs (section 1.1).
- A new section 3.1 tests rich/cheap as active weights against TBSP.
- The three November 2026 auctions were added (151 → 154 auction days).
- The auction sleeve is now part of the strategy as **S6** (`s6_auction10` in `src/strategy_backtest.py`; see STRATEGY.md).

**Units.**
- Positions are in **duration-years** (dur-yr). Long 1 dur-yr = 1bp of NAV per 1bp fall in yield, so every result below is "bp of NAV per 1 dur-yr of risk".
- **Costs are in ticks.** 1 tick = 0.01 of price per 100 nominal, which equals 1bp of the nominal traded.
- A trade of |Δx| dur-yr in a bond with modified duration D and dirty price P moves |Δx|/D × 100/P of NAV in nominal. At c ticks per side vs the fixing, it costs that nominal × c bp of NAV.
- **BE ticks** is the cost per side at which an idea nets zero. Higher is better.

**Timing.**
- Signals use the close of day t and trade at the close of t+1.
- Auction trades follow the MoF calendar, published in advance.
- Swap data are not synchronous with the BondSpot fixing, so IRS-based signals are also tested trading 2–3 sessions late.

**This is in-sample.** The grids were searched on the full history. Each table therefore shows the two halves (2021–23 vs 2024–26) and the count of positive years. Treat a result as real only if both halves agree.

## 0. Bottom line

Gross and net are bp of NAV per year, per 1 dur-yr per leg (0.15 dur-yr per flagged bond for the reshuffle rows). Net is shown at two cost levels (section 1):
- **your costs:** a 0.04 bid/ask in price on 5Y, i.e. about 0.9 / 2 / 3.4 ticks per side at 2Y / 5Y / 10Y;
- **model costs:** about 2.9 / 4.5 / 6 ticks.

The halves column is the sum over each three-year half, at your costs.

| Idea | Gross /yr | BE ticks | **Net /yr, your costs** | Years + (your costs) | 2021–23 / 2024–26 (your costs) | Net /yr, model costs | Verdict |
|---|---|---|---|---|---|---|---|
| **Auction cycle in the 10Y**: underweight from close T-3 to close T, overweight T to T+5, every auction | **+210** | **14.4** | **+163** (IR 1.45) | 5/6 | +567 / +403 | +131 | **Trade it. Now sleeve S6 of the strategy.** |
| The same, sale days only | +137 | 13.6 | +105 | 5/6 | +352 / +272 | +83 | Conservative version. |
| 10Y underweight into the auction only (T-3 to T) | +117 | 15.2 | +92 (IR 1.23) | **6/6** | +353 / +193 | +75 | The most stable leg. Also an execution rule for every 10Y purchase. |
| Buy at the auction, not at the previous close (long lines) | 16 ticks per purchase | n/a | n/a | n/a | n/a | n/a | **Execution rule:** free money for any buyer. |
| **Rich/cheap vs TBSP, threshold state machine** (S1: E4 X0, 0.15 dur-yr per bond, long-only) | +25 | 5.1 | **+18.6** (IR 1.53, TE 12) | **6/6** | +91 / +20 | +7.7 | **Keep. At your costs it becomes a real sleeve** (section 3.1). |
| Rich/cheap vs TBSP as a continuous tilt (best version) | +24 | 3.2 | +13.8 (IR 1.02) | 6/6 | +75 / +8 | −2.8 | No: the state machine does the same job better. |
| 10Y ASW reversion (z > 1 vs 60 sessions), trading 2 sessions late | +66 | 9.3 | +42 | 6/6 | +194 / +54 | +33 | Use as the bonds-vs-swaps switch. Flat in 2026. |
| Front-end basis reversion (1–3Y vs IRS, 120-session z), 3 sessions late | +57 | 4.2 | +45 | 5/6 | +250 / +17 | +31 | Watch only: mostly 2022, lost in 2024. |
| 5Y ASW reversion, 2 sessions late | +47 | 5.1 | +29 | 4/6 | +143 / +28 | +18 | No: only 2022–23. |
| Curve reversion: fade 2s5s over 63 sessions, monthly | +46 | 6.0 | +36 | 3/6 | +199 / +18 | +19 | No: 2022 only. |
| Reshuffle by daily rank | +22 to +27 | 1.7 | +2 to +8 | 2–4/6 | — | −26 | No. Turnover eats it even at your costs. |
| Curve momentum (any spread, lookback or holding period) | mostly below 0 (best +23) | at most 1.3 | below 0 (best −0.4) | at most 3/6 | — | below 0 | No: curves mean-revert slowly and do not trend. |
| 2s10s around auctions (steepen into, flatten after) | +61 | 0.9 | −37 | 3/6 | −177 / −45 | −181 | No. The 2Y leg costs too many ticks per dur-yr. |
| Auctioned line vs its neighbours | +3 to +14 | 0.5 | −29 to −84 | 0/6 | — | below 0 | No: 0.5bp, too small. Use it for execution only. |
| Roll-down / carry tilts between 2Y, 5Y and 10Y | −12 to −37 | below 0 | −21 to −44 | at most 3/6 | — | below 0 | No. On POLGBs carry paid for hike risk that came true in 2021–22. |
| Always long ASW (carry harvest) | 0 (10Y) to +27 (1–3Y) | below 2.7 | −8 to +17 | at most 4/6 | 1–3Y: −45 / +146 | −8 to +15 | No. The 5Y and 10Y carry was eaten by the structural widening; 1–3Y is a rate-cycle bet. |
| Bonds joining TBSP: buy in the 2 weeks after entry, not at the month-end close | about 6 ticks per purchase | n/a | n/a | n/a | n/a | n/a | **Execution rule** (section 3.1). |

**Four things to take away.**
1. **Auctions are a duration story, not a curve or line story.** The yield rise before an auction and the fall after it are large enough to trade in duration. The same move traded as 2s10s or as line-vs-neighbours costs more ticks than it earns, even at your costs.
2. **Trade at the long end.** The cycle is about the same size in bp of yield at 5Y and 10Y. A tick costs fewer bp of yield on a 10Y than on a 5Y or a 2Y, so the 10Y version breaks even at 14–15 ticks per side and has the best IR. At your costs the 5Y and index-basket versions pay too (about +100 a year per dur-yr), but with lower IR.
3. **At your costs, rich/cheap against TBSP pays every year.** Use the threshold state machine with a long-only floor: +18.6bp a year at 0.15 dur-yr per bond, positive in all six years, worst drawdown −8.5bp. At model costs it was marginal. The edge is smaller in 2024–26 than in 2021–23.
4. **Mean reversion is real but slow.** Rich/cheap bonds, curve spreads and ASWs mean-revert over 2–12 weeks, not overnight. Daily rebalancing pays the spread for nothing; trade only real dislocations and hold them until they close.

## 1. The cost yardstick, in ticks

- **Ticks scale with duration.** A half bid/offer of 1bp of yield is 1.9 ticks on a 2Y, 4.4 ticks on a 5Y and 7.5 ticks on a 10Y. Per dur-yr of risk, a tick is about four times cheaper at the 10Y than at the 2Y. This is why the same signal can pay at the long end and lose at the front.
- **Model costs** are the backtest's base case: a half-spread of 1.5 / 1.0 / 0.75bp of yield for bonds under 3.5Y / 3.5–6.5Y / over 6.5Y. That is about **2.9 / 4.5 / 6 ticks per side** on the typical bond in each bucket. IRS legs: 0.5bp of yield.
- **Screen costs** use half the median quoted BondSpot bid/ask. In the table below the full bid/ask is in ticks and the half is charged:

  | Year | <3.5Y | 3.5–6.5Y | >6.5Y |
  |---|---|---|---|
  | 2021 | 15 | 22 | 33 |
  | 2022 | 33 | 43 | 65 |
  | 2023 | 23 | 30 | 39 |
  | 2024 | 19 | 21 | 24 |
  | 2025 | 17 | 17 | 22 |
  | 2026 | 19 | 22 | 27 |

  The screen is a worst case. Nothing in this study survives it except the 10Y underweight into auctions in calm years.
- **Read the BE column against your costs.** For a 10Y idea, BE of 8 ticks or more is comfortable. For a 2Y idea, BE needs to be at least 2.

### 1.1 Your costs

- **What you pay.** You quote a bid/ask of about **0.04 in price on 5Y paper**: 4 ticks wide, so **2 ticks per side**. With a 5Y modified duration of about 4.4, that is 0.9bp of yield wide, or **0.45bp of yield per side**.
- **Assumption.** The same 0.45bp of yield holds across the curve: about **0.9 ticks per side on a 2Y, 2 on a 5Y and 3.4 on a 10Y** (the "your t" column in the tables file). IRS legs stay at 0.5bp.
  - If your 10Y bid/ask is also about 0.04 in price, 10Y costs are 2 ticks per side, not 3.4, and every 10Y result below improves.
  - Compare any other quote with the BE column.
- **Against the other cases.** Your costs are 30% / 45% / 55% of the model costs at 2Y / 5Y / 10Y. They are a quarter or less of half the screen spread in 2024–26.
- **Stress.** The cost is held constant. In stressed months (2022, Feb–Mar 2026) your quotes will widen too. The "your costs × regime" case in STRATEGY.md scales them each month by the quoted BondSpot spread.

**What changes at your costs.**
1. **The auction cycle gets better:** +163bp a year per dur-yr (from +131). The underweight-into-the-auction leg is positive in all six years.
2. **Rich/cheap vs TBSP becomes a real sleeve.** S1 nets +18.6bp a year, IR 1.5, 6/6 years; at model costs it was +7.7. The front bucket and the 4bp entry now pay. That **reverses the earlier advice** to drop the front bucket and raise the entry to 6bp.
3. **The 5Y and index-basket auction versions pay** (+108 and +99 a year per dur-yr), but the 10Y keeps the highest IR.
4. **Swap and curve reversions improve** (10Y ASW +42, front basis +45, 2s5s fade +36), but they still depend on 2022. None becomes a stand-alone sleeve.
5. **Anything that loses gross stays bad:** curve momentum, roll-down, 2s10s around auctions and line-vs-neighbour switches.

## 2. Auctions (main focus)

There are 154 MoF auction days, 21–32 a year: 104 sale-only days and 50 with a switch.

Sources for the lines:
- MoF database rows for 2021–22 and from H2 2025, with sold, demand and average price per line;
- PAP auction-offer and auction-result items for 2023–2025;
- the Nov 2026 auctions from the desk report inputs.

T is the auction day; "close T" is the BondSpot second fixing on that day. Changes below are **net of the same year's average daily drift**, so the 2021–22 sell-off does not count as an auction effect.

### 2.1 The supply cycle in outright yields

10Y fitted zero-coupon yield, average change per session around T (bp, de-trended, t-stat in brackets):

| Session | T-5 | T-4 | T-3 | T-2 | T-1 | T | T+1 | T+2 | T+3 | T+4 | T+5 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 10Y | −1.0 (−1.6) | +0.4 | +0.2 | **+1.7 (2.6)** | +0.8 (1.3) | **+1.6 (2.7)** | −1.1 (−1.6) | **−1.5 (−2.1)** | −0.5 | −0.3 | **−1.6 (−2.3)** |
| 5Y | −1.2 (−1.9) | −0.1 | +0.8 | **+1.6 (2.3)** | +0.4 | +1.1 (1.9) | −0.7 | −1.2 (−1.7) | −0.3 | −0.2 | **−1.5 (−2.1)** |

Windows, 10Y, de-trended:
- **Into, close T-3 to close T: +4.2bp** (t 3.2, n 154). That is about **31 ticks** on a 10Y bond with D ≈ 7.4.
- **After, close T to close T+5: −4.9bp** (t −3.3, rallies in 66% of auctions). That is about **36 ticks**.
- Over T-5 to T+5 the two cancel to −0.1bp. This is a cycle: a concession built up before the supply and paid back after. It is not a level shift.

| 10Y, bp de-trended | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| Into, T-3 to T | +0.1 | +11.1 | +6.2 | +3.4 | +3.4 | +1.9 |
| After, T to T+5 | −3.0 | −13.1 | −4.8 | −4.8 | −3.2 | −2.4 |

**Checks.**
- **Placebo.** On the 518 sessions at least 4 sessions from any auction, the same windows show the opposite sign: into −1.8bp (t −2.7), after +1.6bp (t +2.4). Yields drift down between auctions and up into them.
- **Without 2022.** Into +3.0bp (t 3.6); after T to T+3 −2.5bp (t −3.0).
- **The cycle is shrinking.** It was strongest in 2022–23 and is about half that size in 2025–26, still with the right sign every year.

### 2.2 Short-term duration plays, 1 dur-yr

| Trade (calendar, all auctions unless noted) | Gross /yr | Notional traded /yr (× NAV) | BE ticks | **Net /yr, your costs** | IR, your costs | Years +, your costs | Net /yr, model | Years +, model |
|---|---|---|---|---|---|---|---|---|
| 10Y short T-3 to T | +117 | 7.7 | 15.2 | +92 | 1.23 | **6/6** | +75 | 5/6 |
| 10Y short T-3 to T, long T to T+3 | +167 | 15.5 | 10.7 | +116 | 1.14 | 5/6 | +83 | 4/6 |
| **10Y short T-3 to T, long T to T+5** | **+210** | 14.6 | **14.4** | **+163** | **1.45** | 5/6 | **+131** | 5/6 |
| 10Y short T-3 to T, long T to T+5, sale days only | +137 | 10.1 | 13.6 | +105 | 1.20 | 5/6 | +83 | 5/6 |
| 10Y long T to T+5 | +94 | 6.9 | 13.6 | +71 | 0.75 | 5/6 | +56 | 5/6 |
| 10Y long T to T+5, switch days only | +20 | 2.6 | 7.7 | +11 | 0.19 | 4/6 | +5 | 4/6 |
| 10Y short T-1 to T | +41 | 7.9 | 5.2 | +15 | 0.38 | 3/6 | −2 | 3/6 |
| 5Y short T-3 to T, long T to T+3 | +156 | 25.6 | 6.1 | +108 | 1.04 | 5/6 | +48 | 3/6 |
| TBSP-weighted basket, short T-3 to T, long T to T+3 | +147 | 29.1 | 5.1 | +99 | 1.00 | 6/6 | +38 | 3/6 |

Net per year, bp, for 10Y short T-3 to T plus long T to T+5:

| Version, cost case | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| Every auction, your costs | −66 | +402 | +231 | +181 | +143 | +80 |
| Every auction, model costs | −91 | +365 | +196 | +150 | +114 | +47 |
| Sale days only, your costs | −49 | +211 | +190 | +121 | +99 | +52 |
| Sale days only, model costs | −57 | +192 | +165 | +97 | +75 | +23 |

- **Start the underweight three sessions before the auction.** Positioning one day before misses most of the move: the T-2 session is the biggest.
- **Trade it in the 10Y.** The 5Y and the index basket earn the same bp but pay 2–3 times more ticks per dur-yr.
- **Switch days.**
  - The underweight into the auction works on switch days too: +5.4bp, t 2.5.
  - The rally after is noisier: −4.8bp mean, −1.7bp median, t −1.4.
  - Sale days carry the cleaner after-move: −5.0bp, t −3.4, rallies in 71%.
  - The sale-only version is the conservative choice.
- **Sizing.**
  - At 0.25 dur-yr, the sleeve sells about 3.3% of NAV in 10Y bonds three sessions before an auction.
  - At the close of T it buys twice that, to cover the short and go long.
  - It sells again at the close of T+5.
  - Overlapping auctions add up, to a maximum of 0.5 dur-yr long.
- **Net exposure.** The sleeve is long on about 40% of sessions and short on 21%, so on average it is slightly long.
  - That hurt in the 2021–22 sell-off; 2021 was its losing year.
  - It is the main risk in a bear market.
- **Expected P&L at 0.25 dur-yr.** About **+53bp a year gross, +41bp net at your costs and +33bp at model costs**, with tracking error of about 28bp a year. The sale-only version earns about +26bp net at your costs.
- **In the strategy engine.** The sleeve as coded (S6) made **+249bp over 2021–2026 at your costs** (IR 1.50), +204bp with your costs scaled by the monthly spread regime, and +206bp at model costs.

### 2.3 The auction price vs the BondSpot fixing

There are 158 line results with the MoF average price (2021, 2022, 2025 and Nov 2026). Both prices are clean, with the same T+2 settlement. Values are in ticks; a positive number means the auction was cheaper.

| | n | vs close T | vs close T-1 | Hedged drift T to T+5 (vs curve) |
|---|---|---|---|---|
| All lines | 158 | −0.6 (median 0) | **+6.6** (t 2.8) | +0.3 |
| <3.5Y | 44 | +2.6 | +0.1 | 0.0 |
| 3.5–6.5Y | 55 | −2.2 | +1.6 | +1.7 |
| **≥6.5Y** | 59 | −1.5 (median 0) | **+16.1** (median 14.4, t 3.2, cheaper in 76% of results) | −0.9 |

- **The auction prices at the close of T, not at a discount to it.** There is no free concession against that day's close.
- **Against the previous close, a long line bought at the auction is about 16 ticks cheaper.** That is roughly five times your 10Y cost per side. For any buyer of the long end (index extensions, inflows, the overweight leg above), the rule is to wait for the auction or the close of T, never to buy on T-1.
- Auctioned lines do not richen against the curve afterwards (hedged T+5 ≈ 0). The post-auction rally is a curve-level move.

### 2.4 Line-level concession: real, too small to trade

The auctioned lines cheapen against neighbours within ±3Y by **+0.54bp from T-5 to T** (t 3.6, about 2.4 ticks). They give back **0.34bp from T to T+5** (t −2.2, about 1.8 ticks).

A switch trade (underweight the line vs neighbours, then overweight after) earns +3 to +14bp a year per dur-yr against 27–59 × NAV of notional traded. BE is 0.1–0.5 ticks, so it loses even at your costs (−29 to −84bp a year). **Use it only as an execution rule:** if you must buy the auctioned line, buy it at the auction, not in the week before.

### 2.5 Demand and size do not predict the move after

- Bid-to-cover (n = 98 days with sold and demand) vs the yield change from T to T+3 at the auctioned maturities: correlation −0.02. The terciles are flat (+0.2, −0.6, +0.5bp).
- Size of supply in duration (sold × D): correlation +0.06.

**Do not condition on a "strong" or "weak" auction result.** The concession is paid back whatever the cover ratio.

### 2.6 The curve around auctions

2s10s steepens into auctions (+2.4bp from T-3 to T, t 3.0, 70% of days) and flattens after (−2.1bp from T to T+5, t −2.1).
- The steepening into the auction is strongest when the supply is short or belly (t 3.3).
- The flattening after is strongest on long-heavy sales, where at least 50% of the sold amount is 7Y or longer (−3.3bp from T to T+3, t −2.4, flattened on 68% of days).

As trades, the 2s10s versions earn +13 to +61bp a year gross per dur-yr but break even at **0.9–1.8 ticks**. They lose at model costs every year and are about zero or negative at your costs (−37 to +2bp a year). The 2Y leg is the problem: 1 dur-yr of 2Y is 0.55 × NAV of notional. This confirms the original rejection of sleeve S3; the outright 10Y version in 2.2 is the one that pays.

## 3. Reshuffling cheap vs rich paper

**How much a flagged bond pays back.**
- Signal: the 3-session mean residual to the fitted curve, de-meaned within its maturity bucket.
- Entry is at the next close.
- Values are the average hedged gain in **ticks** (long the cheap bond, short the rich, vs the fitted curve), with t-stats for the 21-session column.

| Bucket, signal size | +1 session | +5 | +10 | +21 sessions |
|---|---|---|---|---|
| 1.5–3.5Y, 4–6bp | 0.3 | 1.2 | 1.9 | 2.8 (t 6.0) |
| 1.5–3.5Y, ≥8bp | −0.2 | 0.9 | 3.0 | 5.0 (t 4.8) |
| 3.5–6.5Y, 4–6bp | 0.0 | 1.5 | 2.5 | 3.7 (t 7.0) |
| 3.5–6.5Y, ≥8bp | 1.2 | 4.0 | 5.5 | 6.8 (t 6.4) |
| 6.5–11Y, 4–6bp | 0.3 | 1.9 | 4.1 | 9.0 (t 5.0) |
| 6.5–11Y, 6–8bp | 2.0 | 3.7 | 7.5 | 9.3 (t 3.0) |
| **6.5–11Y, ≥8bp** | −0.1 | 7.7 | 17.3 | **23.8** (t 5.2, 76% hit) |

Compare each gain with a round trip, which costs 2 × the cost per side:

| Bucket | Your costs | Model costs |
|---|---|---|
| 2Y | about 1.8 ticks | about 6 ticks |
| 5Y | about 4 ticks | about 9 ticks |
| 10Y | about 7 ticks | about 12 ticks |

- **At your costs, a 4bp-or-more dislocation held for about a month clears the round trip in every bucket.** The 10Y bucket at 8bp or more clears it more than three times over.
- At model costs, only 10Y dislocations of about 6bp or more paid.

| Rule (0.15 dur-yr per flagged bond) | Gross /yr | Notional /yr (× NAV) | BE ticks | **Net /yr, your costs** | IR, your costs | Years +, your costs | Net /yr, model |
|---|---|---|---|---|---|---|---|
| Daily rank, top/bottom 1 per bucket | +22 | 13.0 | 1.7 | +2 | 0.24 | 2/6 | −26 |
| Rank top/bottom 2 every 5 sessions | +24 | 9.1 | 2.6 | +13 | 1.03 | 5/6 | −8 |
| Rank top/bottom 1 every 21 sessions | +12 | 3.2 | 3.9 | +8 | 0.75 | 5/6 | +0.5 |
| **State machine E4 X0 (current S1)** | **+25** | 4.9 | **5.1** | **+18.6** | **1.53** | **6/6** | +7.7 |
| State machine E4 X0, 1.5–3.5Y only | +15 | 3.4 | 4.4 | +11.6 | 1.18 | 5/6 | +4.1 |
| State machine E4 X0, 3.5–11Y only | +10 | 1.9 | 5.3 | +6.7 | 0.66 | 5/6 | +2.6 |
| State machine E6 X0 | +16 | 3.0 | 5.1 | +11.8 | 1.08 | 6/6 | +5.0 |
| State machine E8 X0 | +13 | 2.0 | 6.6 | +10.7 | 1.11 | 5/6 | +6.2 |
| E6, 21-session minimum hold, 6.5–11Y only | +2.9 | 0.3 | **9.9** | +2.2 | 0.55 | 5/6 | +1.6 |
| Ranked on carry + roll per dur-yr | +0.5 to +5 | — | <1 | <0 | <0 | ≤2/6 | <0 |

- **At your costs, the lower entry wins.** E4 beats E6 and E8 because the extra small dislocations it trades now clear the round trip. At model costs the ranking was the other way.
- **The edge has decayed but not gone.** At your costs: +91bp in 2021–23, +20bp in 2024–26. The weak years were 2024 (+4) and 2025 (+2), and 2026 was back to +15.

### 3.1 Rich/cheap against the TBSP benchmark

Every reshuffle rule in this section is run as **active weights against TBSP**, with active return = portfolio − TBSP:
- overweight the cheap bond and underweight the rich one;
- make each maturity bucket DV01-neutral with the benchmark basket of its other bonds, so the overlay carries no duration and no curve bet;
- never underweight a bond by more than 90% of its benchmark holding. A bond outside the index can only be overweighted, so the fund never needs a short or a borrowed bond.

The question is which form of the signal earns the most per unit of tracking error. All results at your costs:

| Form (all long-only vs TBSP, bucket DV01-neutral) | Gross /yr | Notional /yr (× NAV) | BE ticks | Net /yr | IR | TE /yr | Max DD | Years + | 2021 / 22 / 23 / 24 / 25 / 26 |
|---|---|---|---|---|---|---|---|---|---|
| **Threshold state machine** (enter at ±4bp, exit at the bucket median, 0.15 dur-yr per bond = S1) | +25.0 | 4.9 | 5.1 | **+18.6** | **1.53** | 12.2 | **−8.5** | **6/6** | +19 / +56 / +16 / +4 / +2 / +15 |
| Continuous tilt: 0.03 dur-yr per bp beyond 2bp, cap 0.3, re-trade only on a 0.08 change | +23.8 | 7.5 | 3.2 | +13.8 | 1.02 | 13.6 | −19.7 | 6/6 | +12 / +58 / +4 / +1 / +1 / +6 |
| The same tilt, re-trade only on a 0.15 change | +16.5 | 3.6 | 4.6 | +11.6 | 0.93 | 12.5 | −19.9 | 6/6 | +6 / +49 / +4 / +3 / +2 / +4 |
| The same tilt from 0bp, re-trade on a 0.03 change | +36.3 | 17.6 | 2.1 | +12.2 | 0.75 | 16.3 | −19.2 | 5/6 | +9 / +64 / +3 / +1 / −8 / +3 |
| Rank: top/bottom 2 per bucket every 5 sessions | +24.0 | 9.1 | 2.6 | +13.0 | 1.03 | 12.4 | −12.1 | 5/6 | +3 / +39 / +12 / +13 / −5 / +16 |
| Tilt on the 20-session change in the residual, not its level | +9.2 | 7.6 | 1.2 | −0.4 | −0.05 | 7.0 | −17.8 | 2/6 | — |

By bucket (your costs, net /yr, IR):

| Bucket | State machine E4 X0 | Continuous tilt (0.03 beyond 2bp) |
|---|---|---|
| 1.5–3.5Y | +11.6 (1.18) | +6.8 (0.57) |
| 3.5–6.5Y and 6.5–11Y together | +6.7 (0.66) | +6.3 (1.00) for 3.5–6.5Y alone |
| 6.5–11Y alone | +2.2 (0.55), 6bp entry and 21-session hold | −0.4 (−0.17) |

**What this says.**
1. **Playing rich/cheap against TBSP pays at your costs, in the threshold form.** S1 as frozen makes +18.6bp a year with 12bp of tracking error, IR 1.5, positive in all six years, worst drawdown −8.5bp.
2. **Thresholds beat a continuous tilt.** A tilt re-trades every time the residual drifts. It trades more notional for the same gross, so it has a lower BE and a drawdown twice as deep. Its best version earns about 75% of the state machine's net at a lower IR.
3. **Trade the level, not the change.** A tilt on the 20-session change in the residual loses. The signal is the bond's distance from the curve, which mean-reverts. Recent cheapening on its own carries no information.
4. **Most of the money is at the front and the belly.** The 1.5–3.5Y bucket alone gives +11.6 of the +18.6.
   - The 10Y bucket earns nothing as a continuous tilt: its residuals are usually small.
   - It pays only on big dislocations of 8bp or more, which come back about 24 ticks within a month but occur a few times a year.
   - So add size on those events rather than tilting the long end all the time.
5. **Expect +5 to +15bp a year in calm years and more when dispersion is high** (2022, the 2026 new-issue supply). The 2024–25 result (+2 to +4bp a year) is the realistic floor.

**Bonds joining TBSP (n = 21, 2021–2026).** Measured against neighbours from the first session in the index:

| Window | Change vs neighbours | Ticks | t-stat | Share of cases |
|---|---|---|---|---|
| Before entry, T-10 to T | −0.3bp (slight richening) | — | not significant | — |
| T to T+5 | +0.1bp | — | — | — |
| T to T+10 | **+1.1bp** (cheapens) | **about −6 ticks** | 2.0 | 71% |
| T to T+21 | +1.6bp | — | 1.5 | — |

- Trackers that buy an entrant at the month-end close overpay. A benchmarked fund should buy the entrant **during the two weeks after it joins the index, or at its next auction**.
- This is an execution rule, not a sleeve. The gain is about 6 ticks on the entrant's weight, under 1bp of NAV a year.

## 4. Asset-swap carry and the front-end basis

**How P&L is computed.**
- Long ASW = long the bond basket (TBSP members) financed at repo, and pay fixed on an IRS of the same DV01 at the basket's maturity, receiving WIBOR 6M.
- The swap is marked on par-rate changes, including roll-down.
- Carry = (bond yield − repo) − (swap rate − WIBOR 6M).
- WIBOR 6M is fixed for six months on a real swap, so a WIBOR move only reaches the package with a lag. This correction is about 0.46 years × ΔWIBOR. Without it, 2022 front-end carry would be overstated by about 1% of notional.

**Levels.** ASW in bp (+ = bonds cheap vs swaps) / carry in bp a year per dur-yr:

| Segment | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| 1–3Y | −39 / +5 | −32 / +52 | −7 / +18 | −18 / +10 | +15 / +10 | +14 / +20 |
| 5Y | −24 / +6 | +33 / +40 | +58 / +24 | +46 / +20 | +67 / +17 | +70 / +23 |
| 10Y | −10 / +5 | +32 / +22 | +71 / +15 | +61 / +14 | +90 / +13 | +98 / +18 |

POLGBs moved from rich to swaps in 2021 to **+70bp (5Y) and +98bp (10Y) over swaps in 2026**, the widest in the sample. That widening is the deficit and supply story.

| Rule, 1 dur-yr | Gross /yr | BE ticks | **Net /yr, your costs** | Years +, your costs | 2021–23 / 2024–26, your costs | Net /yr, model |
|---|---|---|---|---|---|---|
| 10Y always long ASW | −0.2 | <0 | −8 | 2/6 | −52 / +5 | −8 |
| 1–3Y always long ASW | +27 | 2.6 | +17 | 4/6 | −45 / +146 | +15 |
| **10Y ASW reversion (z > ±1, 60 sessions), 2 sessions late** | **+66** | **9.3** | **+42** | **6/6** | +194 / +54 | +33 |
| 10Y ASW reversion, 3 sessions late | +66 | 9.4 | +42 | 5/6 | +193 / +57 | +34 |
| 5Y ASW reversion, 2 sessions late | +47 | 5.1 | +29 | 4/6 | +143 / +28 | +18 |
| 1–3Y ASW reversion (120 sessions), 3 sessions late | +57 | 4.2 | +45 | 5/6 | +250 / +17 | +31 |
| Box: long ASW in the best-carry segment, short in the worst | +36 | 1.9 | +8 | 3/6 | +113 / −64 | −5 |

- **ASW carry does not pay on its own.** Always-long 5Y/10Y ASW is about zero over six years; the steady widening ate the carry. The front-end package is a rate-cycle bet: it lost in the 2021–22 hikes and won in the 2023–25 cuts.
- **ASW mean reversion at the 10Y is the one robust swap idea.**
  - It survives trading 2–3 sessions late, so it is not a timing artefact between swap and bond data.
  - It was positive in all six years at your costs.
  - But most of its P&L is 2022, and it was flat in 2026 (+0.2).
- **Use it as a hedge switch, not a stand-alone sleeve.**
  - When the 10Y ASW is more than 1 standard deviation wide of its 60-session mean, hold duration in bonds and pay IRS.
  - When it is tight, hold duration in IRS.
  - This costs nothing extra when you need the duration anyway, as in the auction sleeve or the policy tier.

## 5. Curve: momentum vs reversion

Spreads on the fitted zero curve: 2s5s, 5s10s, 2s10s and the 2s5s10s fly. Lookbacks are 5, 10, 21 and 63 sessions; holding periods 1, 5 and 21 sessions. z-score rules use 60 and 120 sessions with entry at 1, 1.5 and 2 standard deviations.

- **Momentum fails everywhere.** The best momentum rule (2s10s, 63-session lookback, monthly) is about zero at your costs (−0.4bp a year). 41 of the 48 momentum rules lose money even before costs.
- **Reversion is the right sign but slow, and it rests on 2022.** At your costs:
  - **fade the 63-session change in 2s5s, rebalanced monthly:** +46bp a year gross, BE 6.0 ticks, +36 a year net, but +199 in 2021–23 vs +18 in 2024–26 and only 3/6 years positive;
  - **2s10s z-score over 120 sessions, entry 1.0:** +35 gross, BE 5.3, +25 net, 4/6 years, +104 / +47 by half.
- The 2s5s fade also argues against the policy steepener S5a, which lost over the history. If S5a is kept, it should be the rare tier only.

## 6. Roll-down and carry tilts

Carry + roll-down per dur-yr over one month was highest at the front in 2021–22 and 2026, and at the 10Y in 2023–25.
- Tilting DV01-neutral into the segment with the most carry + roll **lost in every version: −12 to −37bp a year gross, −21 to −44bp at your costs.**
- Picking bonds inside a bucket by carry + roll adds nothing beyond rich/cheap (BE under 1 tick).

On the POLGB curve, carry and roll were mostly pay for rate risk, and that risk came true in 2021–22. **Do not use roll-down as a signal.** Use it only to choose between bonds you would buy anyway.

## 7. What to do with this

1. **Run the auction duration sleeve, the 10Y supply cycle.** It is now **S6** in the strategy code (`s6_auction10`; parameters `auc10_size`, `auc10_pre`, `auc10_post`) and in the adopted sleeve set. On every MoF auction day T (sale or switch, from the published calendar):
   - be **0.25 dur-yr short duration in the 10Y basket from close T-3 to close T**;
   - be **0.25 dur-yr long from close T to close T+5**;
   - this is the short-term duration play you allowed: it is never on for more than 8 sessions per auction;
   - expect about **+41bp a year net at your costs** (+33 at model costs; BE about 14 ticks per side, against your 3.4), with tracking error of about 28bp;
   - the edge is shrinking: 2026 made +80bp per dur-yr at your costs, about +20bp at 0.25;
   - use the sale-days-only version (+26bp net at your costs) if you want fewer trades;
   - stop it after four consecutive quarters net negative;
   - keep the MoF calendar current. The December 2026 auctions are not in the data yet, so the sleeve holds no position at the 11 Dec close.
2. **Keep the rich/cheap reshuffle against TBSP (S1) as frozen.**
   - Settings: 4bp entry, exit at the bucket median, 0.15 dur-yr per bond, all three buckets, long-only floor at 90% of the benchmark holding.
   - At your costs it nets about +19bp a year, IR 1.5.
   - Do not switch to a continuous tilt or daily ranking.
   - In the 10Y bucket, add size (for example 0.5 dur-yr per bond) on dislocations of 8bp or more and hold about a month.
3. **Execution rules, free with no extra risk:**
   - Buy long lines at the auction or at the close of T, never on T-1; that is about 16 ticks better on average.
   - Do not add 10Y duration in the three sessions before an auction.
   - Buy bonds joining TBSP during the two weeks after month-end, not at the month-end close (about 6 ticks).
   - Do the index-extension and month-end buying at or after the auction when the calendar allows.
4. **Use the 10Y ASW z-score as the bonds-vs-swaps switch** for any duration you need. Do not run it as a stand-alone sleeve until it shows a positive 2027.
5. **Drop:**
   - curve momentum;
   - roll-down and carry tilts;
   - the 2s10s auction trade;
   - line-vs-neighbour switches;
   - always-long ASW;
   - the cross-segment ASW box;
   - front-end basis reversion (lost in 2024, small since).

## 8. Caveats

- **In-sample, with 2022 dominant.** Every swap and curve rule made most of its money in 2022, a year of extreme moves and wide spreads.
  - The auction cycle and the S1 state machine are the only ideas positive in at least five of six years with a healthy second half.
  - The auction cycle is shrinking: its 2026 net was +80bp per dur-yr at your costs and +47 at model costs, and 2021 was negative.
- **Costs.**
  - Your 0.45bp of yield per side is applied at every tenor, every size and every month. Check your 10Y quote (the 10Y results assume 3.4 ticks per side).
  - Allow for wider prices in stress and for size above your normal ticket.
  - BondSpot screen spreads are about 4–10 times wider, more in 2022. Use the BE column: an idea with BE under about 3 ticks per side at the 5Y (5 at the 10Y) is not robust to execution.
- **Auction data.**
  - The 2023–2025 lines are parsed from PAP offer and result items; 12 calendar dates without a parsed operation are excluded.
  - Average prices exist only for the MoF-database years (2021, 2022, 2025) and Nov 2026.
  - New lines that are not yet on the BondSpot fixing drop out of the line-level studies.
- **Fixing time.** "Close" is the BondSpot second fixing, after the MoF auction result. The 2.3 result (auction price = close-of-T price, median 0 ticks) is consistent with that.
- **Swaps.**
  - IRS are bank-sheet or LSEG levels, not BondSpot-synchronous. The 2–3-session-lag tests show the 10Y ASW result is not a timing artefact.
  - The swap leg is a constant-maturity approximation, rolled monthly.
  - WIBOR 6M is used as the floating index for all tenors.
- **Index entrants.** The study has only 21 cases. The six-tick effect is significant at about t = 2 and should be treated as an execution preference, not an edge to size.
- **Not modelled.** Repo specials, the cost of borrowing a bond to go short (every underweight here stays within the benchmark holding), capacity, and market impact beyond the half-spread.

## 9. Reproduce

```bash
python src/strategy_history.py              # inputs.json: fixings, statics, TBSP units, NBP, rates, auction events
python src/strategy_data.py --rebuild --history   # panel.json (fits, durations, TR; ~13 min)
python src/strategy_insample.py             # insample.json + insample_tables.md (~20 s)
python src/strategy_history_backtest.py --s6      # S6 and the adopted mix at model / your costs -> backtest_history.json["s6"]
```
