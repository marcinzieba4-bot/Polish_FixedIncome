# In-sample study, Jan 2021 to Dec 2026: what pays after costs in POLGBs

This study tests the ideas the user asked about on the whole 2021–2026 history. The ideas are:
- auctions (the main focus; short-term duration plays allowed);
- reshuffling cheap vs rich bonds;
- the asset-swap spread (ASW = bond yield minus a maturity-matched IRS) and its carry;
- the front-end basis (1–3Y bonds vs IRS);
- curve momentum vs reversion;
- roll-down.

The study runs on the same data as the strategy backtest:
- BondSpot second fixings for every fixed-rate POLGB, 1,509 sessions;
- the TBSP replica's weights;
- NBP rate and repo;
- LSEG/bank-sheet PLN IRS (1–10Y) and WIBOR 6M;
- 151 MoF auction days, with lines, sold/demand and, for 2021, 2022 and 2025, the average price per line.

Code: `src/strategy_insample.py`. Results: `data/strategy/history/insample.json`, and all tables in `data/strategy/history/insample_tables.md`.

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

Gross and net are bp of NAV per year, per 1 dur-yr per leg. Net uses the model costs in section 1, which average about 5.4 ticks per side on the 10Y basket, 4.5 on 5Y and 3 on 2Y.

| Idea | Gross /yr | BE ticks | Net /yr at model costs | Years + at model | 2021–23 / 2024–26 net | Verdict |
|---|---|---|---|---|---|---|
| **Auction cycle in the 10Y**: underweight from close T-3 to close T, overweight T to T+5, every auction | **+208** | **14.5** | **+129** | 5/6 | +469 / +302 | **Trade it.** The strongest and most stable edge. |
| The same, sale days only (fewer, cleaner events) | +136 | 13.7 | +82 | 5/6 | +300 / +192 | Conservative version. |
| 10Y underweight into the auction only (T-3 to T) | +117 | 15.6 | +76 | 5/6 | +305 / +151 | Trade it, or use it as an execution rule for every 10Y purchase. |
| Buy at the auction, not at the previous close (long lines) | 16.4 ticks per purchase | n/a | n/a | n/a | n/a | **Execution rule:** free money for any buyer. |
| 10Y ASW reversion (z > 1 vs 60 sessions), trading 2 sessions late | +66 | 9.3 | +33 | 5/6 | +164 / +35 | Candidate. Mostly 2022; the second half is weaker. |
| Front-end basis reversion (1–3Y vs IRS, 120-session z), 3 sessions late | +57 | 4.2 | +31 | 5/6 | +210 / −23 | Watch only: it died after 2023. |
| 5Y ASW reversion, 2 sessions late | +47 | 5.1 | +18 | 4/6 | +105 / 0 | No: only 2022–23. |
| Reshuffle cheap/rich, threshold state machine (E4 X0, 0.15 dur-yr per bond) | +25 | 5.1 | +8 | 4/6 | +46 / −1 | Keep only as a long-end, big-dislocation rule (section 3). |
| Reshuffle by daily rank | +22 to +27 | 1.7 | −26 | 1/6 | — | No. Turnover kills it. |
| Curve reversion: fade 2s5s over 63 sessions, monthly | +46 | 6.0 | +19 | 3/6 | +137 / −22 | No: 2022 only. |
| Curve momentum (any spread, lookback or holding period) | mostly below 0 (best +23) | at most 1.3 | below 0 | at most 2/6 | — | No: curves mean-revert slowly and do not trend. |
| 2s10s around auctions (steepen into, flatten after) | +60 | 0.9 | −176 | 0/6 | — | No. The 2Y leg costs too many ticks per dur-yr. |
| Auctioned line vs its neighbours | +3 to +15 | 0.5 | below 0 | 0/6 | — | No: 0.6bp, too small. Use it for execution only. |
| Roll-down / carry tilts between 2Y, 5Y and 10Y | −12 to −37 | below 0 | below 0 | at most 3/6 | — | No. On POLGBs carry paid for hike risk that came true in 2021–22. |
| Always long ASW (carry harvest) | 0 (10Y) to +27 (1–3Y) | below 2.7 | −8 to +15 | at most 4/6 | 1–3Y: −52 / +140 | No. The 5Y and 10Y carry was eaten by the structural widening; 1–3Y is a rate-cycle bet. |

**Three things to take away.**
1. **Auctions are a duration story, not a curve or line story.** The yield rise before an auction and the fall after it are large enough to trade in duration. The same move traded as 2s10s or as line-vs-neighbours costs more ticks than it earns.
2. **Trade at the long end.** The cycle is about the same size in bp of yield at 5Y and 10Y. A tick costs fewer bp of yield on a 10Y than on a 5Y or a 2Y, so the 10Y version breaks even at 13–16 ticks per side. The index-basket version breaks even at only 5–7.
3. **Mean reversion is real but slow.** Rich/cheap bonds, curve spreads and ASWs mean-revert over 2–12 weeks, not overnight. Daily rebalancing pays the spread for nothing; trade only big dislocations and hold them for about a month.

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
- **Read the BE column against the model costs.** For a 10Y idea, BE of 8–10 ticks or more is comfortable. For a 2Y idea, BE needs to be at least 4.

## 2. Auctions (main focus)

There are 151 MoF auction days, 21–29 a year: 102 sale-only days and 49 with a switch.

Sources for the lines:
- MoF database rows for 2021–22 and from H2 2025, with sold, demand and average price per line;
- PAP auction-offer and auction-result items for 2023–2025.

T is the auction day; "close T" is the BondSpot second fixing on that day. Changes below are **net of the same year's average daily drift**, so the 2021–22 sell-off does not count as an auction effect.

### 2.1 The supply cycle in outright yields

10Y fitted zero-coupon yield, average change per session around T (bp, de-trended, t-stat in brackets):

| Session | T-5 | T-4 | T-3 | T-2 | T-1 | T | T+1 | T+2 | T+3 | T+4 | T+5 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 10Y | −0.9 (−1.4) | +0.4 | +0.2 | **+1.8 (2.7)** | +0.9 (1.3) | **+1.6 (2.6)** | −1.1 (−1.6) | **−1.5 (−2.0)** | −0.4 | −0.4 | **−1.6 (−2.3)** |
| 5Y | −1.1 (−1.7) | −0.1 | +0.7 | **+1.8 (2.4)** | +0.4 | +1.1 (1.9) | −0.7 | −1.2 (−1.6) | −0.2 | −0.3 | **−1.5 (−2.0)** |

Windows, 10Y, de-trended:
- **Into, close T-3 to close T: +4.2bp** (t 3.2, n 151). That is about **31 ticks** on a 10Y bond with D ≈ 7.4.
- **After, close T to close T+5: −4.9bp** (t −3.2, rallies in 65% of auctions). That is about **36 ticks**.
- Over T-5 to T+5 the two cancel to 0.0bp. This is a cycle: a concession built up before the supply and paid back after. It is not a level shift.

| 10Y, bp de-trended | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| Into, T-3 to T | +0.1 | +11.1 | +6.2 | +3.4 | +3.4 | +2.0 |
| After, T to T+5 | −3.0 | −13.1 | −4.8 | −4.8 | −3.2 | −1.7 |

**Checks.**
- **Placebo.** On the 534 sessions at least 4 sessions from any auction, the same windows show the opposite sign: into −1.9bp (t −2.8), after +1.5bp (t +2.3). Yields drift down between auctions and up into them.
- **Without 2022.** Into +3.0bp (t 3.6); after T to T+3 −2.4bp (t −2.8).
- **The cycle is shrinking.** It was strongest in 2022–23 and is about half that size in 2025–26, still with the right sign every year.

### 2.2 Short-term duration plays, 1 dur-yr

| Trade (calendar, all auctions unless noted) | Gross /yr | Notional traded /yr (× NAV) | BE ticks | Net /yr, model | IR at model costs | Years + at model |
|---|---|---|---|---|---|---|
| 10Y short T-3 to T | +117 | 7.5 | 15.6 | +76 | 1.03 | 5/6 |
| 10Y short T-3 to T, long T to T+3 | +165 | 15.2 | 10.8 | +82 | 0.81 | 4/6 |
| **10Y short T-3 to T, long T to T+5** | **+208** | 14.3 | **14.5** | **+129** | **1.16** | **5/6** |
| 10Y short T-3 to T, long T to T+5, sale days only | +136 | 9.9 | 13.7 | +82 | 0.95 | 5/6 |
| 10Y long T to T+5 | +90 | 6.8 | 13.3 | +53 | 0.56 | 4/6 |
| 10Y long T to T+5, switch days only | +20 | 2.5 | 7.8 | +6 | 0.09 | 4/6 |
| 10Y short T-1 to T | +40 | 7.7 | 5.2 | −2 | −0.05 | 3/6 |
| 5Y short T-3 to T, long T to T+3 | +154 | 25.1 | 6.1 | +48 | 0.46 | 3/6 |
| TBSP-weighted basket, short T-3 to T, long T to T+3 | +145 | 28.6 | 5.1 | +38 | 0.38 | 3/6 |

Per year, net at model costs, bp, for 10Y short T-3 to T plus long T to T+5:

| Version | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| Every auction | −91 | +365 | +196 | +150 | +114 | +38 |
| Sale days only | −57 | +192 | +165 | +97 | +75 | +20 |

- **Start the underweight three sessions before the auction.** Positioning one day before misses most of the move: the T-2 session is the biggest.
- **Trade it in the 10Y.** The 5Y and the index basket earn the same bp but pay 2–3 times more ticks per dur-yr.
- **Switch days.** The underweight into the auction works on switch days too (+5.4bp, t 2.4). The rally after is noisier (−4.8bp mean, −1.6bp median, t −1.3). Sale days carry the cleaner after-move (−4.9bp, t −3.3, rallies in 71%). The sale-only version is the conservative choice.
- **Sizing.** 0.25 dur-yr means selling about 3.3% of NAV in 10Y bonds three sessions before an auction. At the close of T the sleeve buys twice that, to cover the short and go long, and it sells again at the close of T+5. Overlapping auctions add up, to a maximum of 0.5 dur-yr long.
- **Net exposure.** The sleeve is long on 38% of sessions and short on 20%, so on average it is slightly long. That hurt in the 2021–22 sell-off (2021 was its losing year) and is the main risk in a bear market. At 0.25 the sleeve earns about **+52bp a year gross and +32bp net** at model costs, with tracking error of about 28bp a year (IR ≈ 1.1). The sale-only version earns about +34bp gross and +20bp net.

### 2.3 The auction price vs the BondSpot fixing

There are 147 line results with the MoF average price (2021, 2022 and 2025). Both prices are clean, with the same T+2 settlement. Values are in ticks; a positive number means the auction was cheaper.

| | n | vs close T | vs close T-1 | Hedged drift T to T+5 (vs curve) |
|---|---|---|---|---|
| All lines | 147 | −0.8 (median 0) | **+6.4** (t 2.6) | +0.2 |
| <3.5Y | 41 | +2.5 | +0.1 | −0.2 |
| 3.5–6.5Y | 51 | −2.2 | +0.8 | +1.5 |
| **≥6.5Y** | 55 | −1.9 (median 0) | **+16.4** (median 14.4, t 3.1, cheaper in 78% of results) | −0.6 |

- **The auction prices at the close of T, not at a discount to it.** There is no free concession against that day's close.
- **Against the previous close, a long line bought at the auction is about 16 ticks cheaper.** For any buyer of the long end (index extensions, inflows, the overweight leg above), the rule is to wait for the auction or the close of T, never to buy on T-1.
- Auctioned lines do not richen against the curve afterwards (hedged T+5 ≈ 0). The post-auction rally is a curve-level move.

### 2.4 Line-level concession: real, too small to trade

The auctioned lines cheapen against neighbours within ±3Y by **+0.57bp from T-5 to T** (t 3.8, about 2.5 ticks). They give back **0.33bp from T to T+5** (t −2.1, about 1.8 ticks).

A switch trade (underweight the line vs neighbours, then overweight after) earns +3 to +15bp a year per dur-yr against 26–58 × NAV of notional traded. BE is 0.1–0.5 ticks, so the switch trade loses after any realistic cost. **Use it only as an execution rule:** if you must buy the auctioned line, buy it at the auction, not in the week before.

### 2.5 Demand and size do not predict the move after

- Bid-to-cover (n = 95 days with sold and demand) vs the yield change from T to T+3 at the auctioned maturities: correlation −0.01. The terciles are flat (+0.0, −0.2, +0.8bp).
- Size of supply in duration (sold × D): correlation +0.07.

**Do not condition on a "strong" or "weak" auction result.** The concession is paid back whatever the cover ratio.

### 2.6 The curve around auctions

2s10s steepens into auctions (+2.4bp from T-3 to T, t 2.9, 70% of days) and flattens after (−2.1bp from T to T+5, t −2.1).
- The steepening into the auction is strongest when the supply is short or belly (t 3.1).
- The flattening after is strongest on long-heavy sales, where at least 50% of the sold amount is 7Y or longer (−3.3bp from T to T+3, t −2.4, flattened on 68% of days).

As trades, the 2s10s versions earn +41 to +60bp a year gross per dur-yr but break even at **0.9–1.8 ticks**. They lose at model costs every year. The 2Y leg is the problem: 1 dur-yr of 2Y is 0.55 × NAV of notional. This confirms the original rejection of sleeve S3; the outright 10Y version in 2.2 is the one that pays.

## 3. Reshuffling cheap vs rich paper

**How much a flagged bond pays back.** Signal: the 3-session mean residual to the fitted curve, de-meaned within its maturity bucket. Entry is at the next close. Values are average hedged gain in **ticks** (long the cheap bond, short the rich, vs the fitted curve), with t-stats for the 21-session column.

| Bucket, signal size | +1 session | +5 | +10 | +21 sessions |
|---|---|---|---|---|
| 1.5–3.5Y, 4–6bp | 0.3 | 1.2 | 1.9 | 2.8 (t 6.0) |
| 1.5–3.5Y, ≥8bp | −0.2 | 0.9 | 3.0 | 5.0 (t 4.8) |
| 3.5–6.5Y, 4–6bp | 0.0 | 1.5 | 2.5 | 3.7 (t 7.0) |
| 3.5–6.5Y, ≥8bp | 1.2 | 4.0 | 5.5 | 6.8 (t 6.4) |
| 6.5–11Y, 4–6bp | 0.3 | 1.9 | 4.1 | 9.0 (t 5.0) |
| 6.5–11Y, 6–8bp | 2.0 | 3.7 | 7.5 | 9.3 (t 3.0) |
| **6.5–11Y, ≥8bp** | −0.1 | 7.7 | 17.3 | **23.8** (t 5.2, 76% hit) |

Compare each gain with a round trip, which costs 2 × the cost per side: about 6 ticks on 2Y, 9 on 5Y and 12 on 10Y at model costs.
- **Only 10Y-bucket dislocations of about 6bp or more, held for about a month, clear the round trip by a wide margin.**
- A 2Y-bucket switch earns 3–5 ticks and never pays as a stand-alone trade.

| Rule (0.15 dur-yr per flagged bond) | Gross /yr | BE ticks | Net /yr, model | Years + at model | 2021–23 / 2024–26 gross |
|---|---|---|---|---|---|
| Daily rank, top/bottom 1 per bucket | +22 | 1.7 | −26 | 1/6 | +91 / +41 |
| Rank every 21 sessions | +12 | 3.9 | +0.5 | 2/6 | +48 / +26 |
| State machine E4 X0 (current S1) | +25 | 5.1 | +8 | 4/6 | +117 / +32 |
| State machine E8 X0 | +13 | 6.6 | +6 | 4/6 | +66 / +14 |
| E6, 21-session minimum hold, 6.5–11Y only | +2.9 | **9.9** | +1.6 | **5/6** | +13 / +4 |
| Ranked on carry + roll per dur-yr | +0.5 to +5 | <1 | <0 | ≤2/6 | — |

- **The edge has decayed.** The current S1 earned +117bp gross in 2021–23 and +32bp in 2024–26. At model costs it was flat or negative in 2023–2025.
- **Change S1 for the reasons above:**
  - drop the front bucket as a stand-alone trade;
  - require at least 6bp in the 10Y bucket and at least 8bp in the 5Y bucket;
  - hold at least about 21 sessions;
  - raise the size per flagged bond. A long-end signal is rare (0.3 × NAV traded a year at 0.15), so 0.5 dur-yr per bond keeps the turnover small.
- **Use the reshuffle mainly when you trade anyway** (index rebalancing, flows, the auction sleeve). Pick the cheapest bond in the bucket at no extra cost.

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

| Rule, 1 dur-yr | Gross /yr | BE ticks | Net /yr, model | Years + at model | 2021–23 / 2024–26 gross |
|---|---|---|---|---|---|
| 10Y always long ASW | −0.2 | <0 | −8 | 2/6 | −54 / +3 (net) |
| 1–3Y always long ASW | +27 | 2.6 | +15 | 4/6 | −52 / +140 (net) |
| **10Y ASW reversion (z > ±1, 60 sessions), 2 sessions late** | **+66** | **9.3** | **+33** | **5/6** | +279 / +114 |
| 10Y ASW reversion, 3 sessions late | +66 | 9.4 | +34 | 5/6 | +278 / +117 |
| 5Y ASW reversion, 2 sessions late | +47 | 5.1 | +18 | 4/6 | +205 / +76 |
| 1–3Y ASW reversion (120 sessions), 3 sessions late | +57 | 4.2 | +31 | 5/6 | +287 / +52 |
| Box: long ASW in the best-carry segment, short in the worst | +36 | 1.9 | −5 | 2/6 | +196 / +18 |

- **ASW carry does not pay on its own.** Always-long 5Y/10Y ASW is about zero over six years; the steady widening ate the carry. The front-end package is a rate-cycle bet: it lost in the 2021–22 hikes and won in the 2023–25 cuts.
- **ASW mean reversion at the 10Y is the one robust swap idea.** It survives trading 2–3 sessions late, so it is not a timing artefact between swap and bond data, and it was positive in all six years gross. But most of its P&L is 2022, and it was flat in 2026 at model costs.
- **Use it as a hedge switch, not a stand-alone sleeve.** When the 10Y ASW is more than 1 standard deviation wide of its 60-session mean, hold duration in bonds and pay IRS; when it is tight, hold duration in IRS. This is free when you need the duration anyway, as in the auction sleeve or the policy tier.

## 5. Curve: momentum vs reversion

Spreads on the fitted zero curve: 2s5s, 5s10s, 2s10s and the 2s5s10s fly. Lookbacks are 5, 10, 21 and 63 sessions; holding periods 1, 5 and 21 sessions. z-score rules use 60 and 120 sessions with entry at 1, 1.5 and 2 standard deviations.

- **Momentum fails everywhere.** The best momentum rule nets −67bp over six years at model costs, and most lose 100–270bp gross.
- **Reversion is the right sign but slow and expensive.** Only two rules beat model costs by a useful margin:
  - **fade the 63-session change in 2s5s, rebalanced monthly:** +46bp a year gross, BE 6.0 ticks, +19 a year net, but +233 in 2021–23 vs +41 in 2024–26;
  - **2s10s z-score over 120 sessions, entry 1.5:** +28 gross, BE 6.7, +13 net.
- The 2s5s fade also argues against the policy steepener S5a, which lost over the history. If S5a is kept, it should be the rare tier only.

## 6. Roll-down and carry tilts

Carry + roll-down per dur-yr over one month was highest at the front in 2021–22 and 2026, and at the 10Y in 2023–25. Tilting DV01-neutral into the segment with the most carry + roll **lost in every version: −12 to −37bp a year gross.** Picking bonds inside a bucket by carry + roll adds nothing beyond rich/cheap (BE under 1 tick).

On the POLGB curve, carry and roll were mostly pay for rate risk, and that risk came true in 2021–22. **Do not use roll-down as a signal.** Use it only to choose between bonds you would buy anyway.

## 7. What to do with this

1. **Add an auction duration sleeve: the 10Y supply cycle.** On every MoF auction day T (sale or switch, from the published calendar):
   - be **0.25 dur-yr short duration in the 10Y basket from close T-3 to close T**;
   - be **0.25 dur-yr long from close T to close T+5**;
   - this is the user-allowed short-term duration play: it is never on for more than 8 sessions per auction;
   - expect about **+52bp a year gross and +32bp net** at model costs (BE about 14.5 ticks per side), with the edge shrinking in 2025–26 (+38bp net per dur-yr in 2026, i.e. about +10bp at 0.25);
   - use the sale-days-only version (+20bp net) if you want fewer trades;
   - stop it if four consecutive quarters net negative.
2. **Execution rules, free with no extra risk:**
   - Buy long lines at the auction or at the close of T, never on T-1; that is about 16 ticks better on average.
   - Do not add 10Y duration in the three sessions before an auction.
   - Do the index-extension and month-end buying at or after the auction when the calendar allows.
3. **Retune the rich/cheap reshuffle (S1):**
   - long end, at least 6bp, held for at least 21 sessions;
   - 5Y bucket at least 8bp;
   - drop the 2Y bucket as a stand-alone trade.
   It is a small sleeve: keep it for the information it gives in trades you are doing anyway.
4. **Use the 10Y ASW z-score as the bonds-vs-swaps switch** for any duration you need. Do not run it as a stand-alone sleeve until it shows a positive 2027.
5. **Drop:**
   - curve momentum;
   - roll-down and carry tilts;
   - the 2s10s auction trade;
   - line-vs-neighbour switches;
   - always-long ASW;
   - the cross-segment ASW box;
   - front-end basis reversion (dead since 2024).

## 8. Caveats

- **In-sample, with 2022 dominant.** Every swap and curve rule made most of its money in 2022, a year of extreme moves and wide spreads. The auction cycle is the only idea positive in five of six years with a healthy second half. Its 2026 net, +38bp per dur-yr (+20 on sale days only), shows it shrinking, and 2021 was negative.
- **The cost model is a mid-market assumption.** BondSpot screen spreads are 2–4 times wider. Use the BE column: an idea with BE under about 5 ticks per side is not robust to execution.
- **Auction data.**
  - The 2023–2025 lines are parsed from PAP offer and result items; 12 calendar dates without a parsed operation are excluded.
  - Average prices exist only for the MoF-database years (2021, 2022, 2025).
  - New lines that are not yet on the BondSpot fixing drop out of the line-level studies.
- **Fixing time.** "Close" is the BondSpot second fixing, after the MoF auction result. The 2.3 result (auction price = close-of-T price, median 0 ticks) is consistent with that.
- **Swaps.**
  - IRS are bank-sheet or LSEG levels, not BondSpot-synchronous. The 2–3-session-lag tests show the 10Y ASW result is not a timing artefact.
  - The swap leg is a constant-maturity approximation, rolled monthly.
  - WIBOR 6M is used as the floating index for all tenors.
- **Not modelled.** Repo specials, the cost of borrowing a bond to go short (every underweight here stays within the benchmark holding), capacity, and market impact beyond the half-spread.

## 9. Reproduce

```bash
python src/strategy_history.py              # inputs.json: fixings, statics, TBSP units, NBP, rates, auction events
python src/strategy_data.py --rebuild --history   # panel.json (fits, durations, TR; ~13 min)
python src/strategy_insample.py             # insample.json + insample_tables.md (~20 s)
```
