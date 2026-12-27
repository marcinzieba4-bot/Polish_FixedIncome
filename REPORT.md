# POLGB overlay vs TBSP: complete report

13 Dec 2026. This report pulls together [STRATEGY.md](STRATEGY.md), [INSAMPLE.md](INSAMPLE.md) and [AUCTION_LEVERAGE.md](AUCTION_LEVERAGE.md) into one place, and adds a full set of risk statistics under one consistent cost model.

**What is measured.**
- Net active return of an overlay on a TBSP-benchmarked POLGB fund, in bp of NAV, from 4 Jan 2021 to 11 Dec 2026 (1,491 sessions, about 5.95 years).
- Every trade is done at the BondSpot fixing.
- Positions are in duration-years (dur-yr): 1 dur-yr is the DV01 of 100% of NAV in a 1-year-duration bond.

**Costs.**
- A flat bid/ask in price is applied to every bond, and half of it is paid per side. 1 tick = 0.01 in price.

  | Bid/ask | Ticks per side |
  |---|---|
  | 0.04 | 2 |
  | 0.06 | 3 |
  | 0.08 | 4 |
  | 0.10 | 5 |

- A switch (buy one bond, sell another at the same close) costs one spread, because banks quote switches well.
- How to read the grid:
  - 0.04 is your 5Y quote.
  - If that quote holds flat across maturities, read the 0.04 column.
  - If it widens with duration as BondSpot's does, the 10Y trades nearer 0.06–0.08.
  - **0.06 is the planning case** throughout.

**Status.** Everything below is in-sample. S6 was found on this history, and S1's parameters were set on Sep 2025 – Mar 2026. S5b has fired once. Only results after 11 Dec 2026 count as proof.

Code: `report_runs()` in `src/strategy_history_backtest.py` (`--report`). Results: `data/strategy/history/backtest_history.json`, key `report`.

## 0. Bottom line

**Three sleeves work; everything else tested does not.**

| Sleeve | What it does | Share of P&L |
|---|---|---|
| **S6, 10Y auction cycle** | Short 10Y duration into each MoF auction, long for five sessions after it | The core: about 80% of the P&L |
| **S1, rich/cheap vs TBSP** | Duration-neutral switches from rich bonds to cheap ones | Small, steady, positive in every year at 0.04–0.06 |
| **S5b, policy duration tier** | Rare long in the 2Y when the market prices hikes the MPC will not deliver | Fired once (2026, +50bp) |

On top of these sit free execution rules worth 6–16 ticks a trade.

**Recommended set-up, Portfolio B:**
- S6 at 0.5 dur-yr per auction, with hybrid funding (underweight into cash, overweight as a 2Y→10Y switch);
- S1, always executed as switches;
- S5b, done with a 2Y IRS receiver.

*Chart: Portfolio B cumulative net P&L at each bid/ask (rendered page).*

| Bid/ask in price | Ticks per side | Portfolio B net /yr (IR) | Since 2025 | Portfolio A net /yr (IR) | Since 2025 | S1 + S6 0.5, no S5b (IR) | Since 2025 |
|---|---|---|---|---|---|---|---|
| 0.04 | 2 | **+121** (1.94) | +97 | +74 (2.13) | +67 | +113 (1.87) | +71 |
| 0.06 | 3 | **+109** (1.75) | +84 | +67 (1.91) | +59 | +101 (1.67) | +59 |
| 0.08 | 4 | **+97** (1.56) | +72 | +59 (1.70) | +52 | +89 (1.48) | +47 |
| 0.10 | 5 | **+85** (1.37) | +59 | +52 (1.49) | +44 | +77 (1.28) | +35 |

Notes on the table:
- Net is bp of NAV per year. IR is net return over tracking error.
- "Since 2025" is the annualised net from Jan 2025 to 11 Dec 2026.
- Portfolio A is the same mix with S6 at 0.25.

**Six things to take away.**
1. **Plan on the "since 2025" column, not the six-year average.**
   - The auction cycle in 2025–26 is about half its 2022–23 size, and S1 has been weaker since 2023.
   - Without S5b, which may not fire again for years, a realistic plan is **+35 to +70bp a year**, depending on cost. S5b is upside when it fires.
   - The six-year averages (+77 to +113bp without S5b) lean heavily on 2022.
2. **Costs cut the return but never the sign.**
   - Each extra tick per side costs Portfolio B about 12bp a year.
   - It breaks even at **12 ticks per side** (a 0.24 bid/ask), 2.4 times the widest case tested.
   - S6 keeps 71% of its net return from 0.04 to 0.10. S1 keeps 55%, and only because switches are priced at one spread; leg by leg it is dead at 0.10.
3. **The risk is one kind of event:** a fast, large swing in 10Y yields around auctions, mostly a sell-off while S6 is long after an auction.
   - Portfolio B's worst drawdown, −126bp, happened in 10 sessions (10–27 Jun 2022):
     - the 10Y basket yield rose about 150bp in nine sessions while S6 was long;
     - it then fell about 115bp in three sessions while S6 was short into the next auction.
   - Tracking error is 62bp a year (budget 75bp). The worst month is −70bp. 67% of months are positive at 0.06.
   - 2021 is negative at every cost level.
4. **The sleeves diversify.**
   - Daily correlations of sleeve P&L are −0.01 (S1 vs S6), +0.08 (S5b vs S6) and 0.00 (S1 vs S5b).
   - Correlation with the TBSP daily return is +0.20. The overlay is a slight net long on average (+0.13 dur-yr), from S6's after-auction longs.
5. **It fits a UCITS-type FIO, except S5b's cash.**
   - S1 + S6 needs no borrowing beyond 10.5% of NAV at its peak (6.4% at the 95th percentile) and no short sales.
   - S5b in bonds needs 25% of NAV of cash, which an FIO cannot borrow. Do it as a 2Y IRS receiver.
6. **Portfolio A is the lower-risk option, with the better IR** (1.91 at 0.06). It runs half the tracking error (35bp) and half the drawdown (−65bp) for about 60% of the return. Choose it if the fund's TE budget is under about 50bp, or if a −126bp fortnight is not acceptable.

## 1. Set-up

| Item | Setting |
|---|---|
| Universe | The fixed-rate POLGBs in TBSP; the benchmark is a rebuilt TBSP within ±4bp a year of the official index |
| Prices | BondSpot fixing (close) every session; auctions from the MoF calendar |
| P&L | Overlay position × (bond total return − repo) per unit of duration, against TBSP; costs on every change in the net book |
| Costs | Flat bid/ask 0.04 / 0.06 / 0.08 / 0.10 in price, half per side. Purchases and sales at the same close trade as switch packages at one spread: cost = max(buys, sells) |
| Long-only floor | No bond underweighted by more than 90% of its benchmark holding. The excess moves to other bonds in the same bucket; what does not fit is dropped |
| S6 funding | Hybrid: the underweight sells 10Y into cash; the overweight is a cash-neutral switch, buy 10Y and sell 1.5–3Y |
| Risk statistics | From daily net active return. TE = daily SD × √252. VaR/CVaR are the 5% tail of the 72 monthly returns. "Under water" = sessions below the previous high |

## 2. Sleeves that work

*Chart: cumulative net P&L of each sleeve run alone at 0.06 (rendered page).*

### 2.1 S6: the 10Y auction cycle (core)

**Rule.** For every MoF auction day T (sale or switch):
- from the close of T-3 to the close of T: −0.5 dur-yr in the 10Y basket (TBSP members, 6.5–11Y) against TBSP;
- from the close of T to the close of T+5: +0.5 dur-yr;
- overlapping auctions add up. The sleeve is flat outside these windows.

**Why it works.**
- Dealers and investors make room for supply. 10Y yields rise about 4bp into the auction and fall about 5bp over the five sessions after it, net of drift.
- In t-statistics: +4.2bp into the auction (t 3.2) and −4.9bp after it (t −3.3).
- On sessions away from auctions the sign flips (placebo). The cycle holds without 2022 and has the right sign in every year 2021–2026.
- 10Y IRS show only about 60% of the bond move, so this is a bond-supply effect, not a rates view.

**How to execute it at 0.5 dur-yr.**
1. At the close of T-3, sell about 6.8% of NAV of 10Y bonds into cash, from the benchmark's 10Y holdings.
2. At the close of T:
   - buy those bonds back;
   - add a 2Y → 10Y switch: about 9% of NAV of 10Y bought against 9% of 1.5–3Y sold.
3. At the close of T+5, switch back.

No loan, repo, short sale or derivative is needed.

| Bid/ask | Net /yr | IR | Since 2025 /yr | Max DD | Worst month | Months + | Years + | Cost /yr |
|---|---|---|---|---|---|---|---|---|
| 0.04 | +94.5 | 1.60 | +61.3 | −121 | −64 | 62% | 5 of 6 | 18.5 |
| 0.06 | +85.2 | 1.44 | +51.2 | −121 | −66 | 61% | 5 of 6 | 27.8 |
| 0.08 | +76.0 | 1.28 | +41.1 | −122 | −67 | 57% | 5 of 6 | 37.1 |
| 0.10 | +66.7 | 1.13 | +31.0 | −122 | −68 | 57% | 5 of 6 | 46.3 |

Notes:
- S6 at 0.25 is exactly half of these returns and risks, with the same IR. The sleeve is linear up to about 0.75 dur-yr, where the benchmark's 2Y holdings run out.
- By year at 0.06, at 0.5 dur-yr:

  | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
  |---|---|---|---|---|---|
  | −36 | +209 | +133 | +98 | +70 | +30 |

- The trend is down. In 2026 it made only +9bp at 0.10, and at 0.08–0.10 it was under water from May 2025 to Aug–Nov 2026.

**Risk.**
- It is net long on 41% of sessions and net short on 21%.
- In four of its five worst months, 70–90% of the loss came from the after-auction long caught in a sell-off: Aug 2022, Mar 2026, May 2021 and Dec 2021.
- June 2022 was a whipsaw, split evenly:
  - the long lost 32bp as yields rose;
  - the pre-auction short lost 30bp as they fell back.

**Status:** adopted. Recommended size 0.5 (currently 0.25 in the code default).

### 2.2 S1: rich/cheap against TBSP

**Rule.**
- Signal: each bond's 3-session average residual to the fitted NSS curve, minus its bucket median. Buckets: 1.5–3.5Y, 3.5–6.5Y, 6.5–11Y.
- Overweight at +4bp (cheap) or more; underweight at −4bp (rich) or less.
- Size: 0.15 dur-yr per bond. Exit when the residual crosses the bucket median.
- Each bucket is DV01-neutral.
- Long-only: underweights only against what TBSP holds.

**Why it works.**
- New lines under supply trade cheap until the MoF moves on (PS0731, PS1031, DS0436).
- Low-coupon legacy DS lines stay rich on index and ALM demand (DS1029, DS0432, DS1030, DS1033).
- The residual mean-reverts over 2–12 weeks. The level-reversion correlation is −0.22 to −0.46 in every year.

**How to execute it.** Always as a switch: sell the rich bond and buy the cheap one in one package, at one spread. The sleeve trades about 4.7 times NAV of nominal a year.

| Bid/ask | Net /yr | IR | Since 2025 /yr | Max DD | Worst month | Months + | Years + | Cost /yr |
|---|---|---|---|---|---|---|---|---|
| 0.04 | +18.0 | 1.52 | +10.2 | −9 | −5 | 67% | 6 of 6 | 5.4 |
| 0.06 | +15.3 | 1.29 | +8.2 | −10 | −5 | 65% | 6 of 6 | 8.1 |
| 0.08 | +12.6 | 1.06 | +6.2 | −12 | −5 | 64% | 5 of 6 | 10.7 |
| 0.10 | +9.9 | 0.83 | +4.2 | −13 | −5 | 61% | 5 of 6 | 13.4 |

**What the costs do.**
- With switch pricing, the cost is 5–13bp a year. Each leg paying separately would cost 9–23bp.
- That difference turns S1 at 0.10 from −0.4bp to +9.9bp a year.
- The edge is concentrated in high-dispersion years: 2022 made +45bp at 0.06. 2024–25 made +2 to +4bp a year.
- At 0.10 the sleeve was under water from Sep 2023 to Sep 2026.

**Status:** keep at the frozen 4bp entry. Its value is diversification: correlation with S6 is −0.01, and with TBSP −0.21. The money is small.

### 2.3 S5b: policy duration tier (rare)

**Rule.**
- Entry: +0.5 dur-yr in the 2Y basket against repo, only when both hold:
  - the 1y1y forward is more than 150bp above the NBP rate;
  - the 1Y zero is more than 25bp above the NBP rate.

  In words: the market prices hikes against an MPC that is on hold.
- Hike guard: no entry if the NBP has hiked in the last 3 months.
- Exit when any of these happens: the 1Y falls back below the NBP rate; the gap falls under 100bp; the NBP hikes; or a −20bp NAV stop is hit.

| Bid/ask | Net /yr | IR | Since 2025 /yr | Max DD | Worst month | Months + | Years + | Cost /yr |
|---|---|---|---|---|---|---|---|---|
| 0.04 | +8.6 | 0.72 | +26.1 | −18 | −7 | 6% | 1 of 6 | 0.4 |
| 0.06 | +8.4 | 0.70 | +25.6 | −18 | −8 | 6% | 1 of 6 | 0.5 |
| 0.08 | +8.2 | 0.69 | +25.1 | −18 | −8 | 6% | 1 of 6 | 0.7 |
| 0.10 | +8.0 | 0.68 | +24.5 | −18 | −8 | 6% | 1 of 6 | 0.9 |

**How to read it.**
- It fired once: on 71 sessions between 19 May and 30 Nov 2026. It made +50bp. "Months positive" is low because the sleeve is flat in almost every month.
- One episode carries no statistical weight. The case rests on the rule's logic and on what the guard prevented: without the hike guard it would have bought the 2Y three times into the 2021–22 hikes and lost −102bp.
- **Funding:** 0.5 dur-yr of 2Y bonds is about 25% of NAV of cash. Use a 2Y IRS receiver instead (about 26% of NAV notional, inside the FIO's 100% derivatives limit), or shrink it to 0.2 dur-yr in bonds, within the 10% loan limit.

**Status:** keep, with the hike guard as a hard rule. Exclude it from return plans.

### 2.4 Execution rules (free, no extra risk)

| Rule | Value | Evidence |
|---|---|---|
| Buy long lines at the auction or at the close of T, never at the T-1 close | about **16 ticks** per purchase | Auction price vs BondSpot fixing, 2021–2026 (INSAMPLE.md 2.3) |
| Buy bonds joining TBSP in the two weeks after month-end, not at the month-end close | about **6 ticks** | Index entrants cheapen after entry (INSAMPLE.md 3.1) |
| Add no 10Y duration in the three sessions before an auction | the S6 move: about 4bp of yield | INSAMPLE.md 2.1 |
| Ask for a switch price, not two outright prices | halves S1's cost; S6's T and T+5 trades are switches | Section 2.2 |
| Do index-extension and month-end buying at or after the auction | same as row 1 | STRATEGY.md 3B |

### 2.5 Tools in reserve (not in the portfolio numbers)

**10Y asset-swap reversion, used as the bonds-vs-swaps switch.**
- Rule: when the 10Y ASW is more than 1 standard deviation from its 60-session mean, hold duration in bonds if bonds are cheap to swaps, and in IRS if they are rich. Trade it 2 sessions late.
- Results per 1 dur-yr, on the flat grid:

  | Bid/ask | Net /yr | IR | Max DD | Years + | 2026 |
  |---|---|---|---|---|---|
  | 0.04 | +46.4 | 0.68 | −48 | 6 of 6 | +3.3 |
  | 0.06 | +42.7 | 0.62 | −50 | 6 of 6 | +0.3 |
  | 0.08 | +39.0 | 0.57 | −51 | 5 of 6 | −2.7 |
  | 0.10 | +35.2 | 0.51 | −53 | 5 of 6 | −5.7 |

- 60% of the P&L is 2022, and 2026 was flat. Use it only to choose the instrument for duration you need anyway: S5b, or S6 size beyond what bonds allow.

**Front-end basis reversion (1–3Y vs IRS, 120-session z-score).**
- +36 / +29 / +22 / +14bp a year at 0.04 / 0.06 / 0.08 / 0.10.
- Positive years: 5 / 3 / 2 / 2 of 6. Lost −28bp in 2024 at 0.06.
- Watch only.

## 3. Results by cost: every configuration

Net bp a year (IR) at each bid/ask in price. Gross and break-even do not depend on cost.

| Sleeve | 0.04 | 0.06 | 0.08 | 0.10 | Gross /yr | BE ticks per side | Years positive (0.04 / 0.06 / 0.08 / 0.10) | Since 2025 at 0.06 |
|---|---|---|---|---|---|---|---|---|
| S6 auction 0.5 | +94.5 (1.60) | +85.2 (1.44) | +76.0 (1.28) | +66.7 (1.13) | +113.0 | 12.2 | 5 / 5 / 5 / 5 of 6 | +51.2 |
| S6 auction 0.25 | +47.2 (1.59) | +42.6 (1.44) | +38.0 (1.28) | +33.3 (1.12) | +56.5 | 12.2 | 5 / 5 / 5 / 5 of 6 | +25.6 |
| S1 rich/cheap | +18.0 (1.52) | +15.3 (1.29) | +12.6 (1.06) | +9.9 (0.83) | +23.4 | 8.7 | 6 / 6 / 5 / 5 of 6 | +8.2 |
| S5b policy duration | +8.6 (0.72) | +8.4 (0.70) | +8.2 (0.69) | +8.0 (0.68) | +8.9 | 50.7 | 1 / 1 / 1 / 1 of 6 | +25.6 |
| S1 + S6 0.5 (no S5b) | +112.5 (1.87) | +100.8 (1.67) | +89.0 (1.48) | +77.2 (1.28) | +136.0 | 11.6 | 5 / 5 / 5 / 5 of 6 | +58.7 |
| Portfolio A: S1 + S5b + S6 0.25 | +73.9 (2.13) | +66.5 (1.91) | +59.2 (1.70) | +51.9 (1.49) | +88.5 | 12.1 | 6 / 5 / 5 / 5 of 6 | +59.3 |
| Portfolio B: S1 + S5b + S6 0.5 | +121.0 (1.94) | +109.1 (1.75) | +97.2 (1.56) | +85.3 (1.37) | +144.9 | 12.2 | 5 / 5 / 5 / 5 of 6 | +84.2 |

- **Cost per tick:**
  - S6 0.5 loses 9.3bp a year per extra tick per side; S1 loses 2.7bp; Portfolio B loses 11.9bp.
  - Break-even per side: 12.2 ticks for S6 and the portfolios, 8.7 for S1.
- **Leverage is linear.** S6 at 0.5 is exactly twice S6 at 0.25, at the same IR. The mix's IR falls as S6 grows, because S6 adds risk faster than S1 diversifies it.

## 4. Risk statistics

### 4.1 Portfolio B (recommended): S1 + S5b + S6 0.5

*Chart: Portfolio B drawdown from its previous high at 0.06 (rendered page).*

| Measure | **0.04** | **0.06** | **0.08** | **0.10** |
|---|---|---|---|---|
| Net per year, bp | +121.0 | +109.1 | +97.2 | +85.3 |
| Total, 4 Jan 2021 – 11 Dec 2026, bp | +716 | +645 | +575 | +504 |
| Tracking error per year, bp | 62.3 | 62.3 | 62.4 | 62.4 |
| Information ratio | 1.94 | 1.75 | 1.56 | 1.37 |
| Sortino ratio | 3.10 | 2.77 | 2.44 | 2.12 |
| Max drawdown, bp | −124.9 | −125.5 | −126.1 | −126.7 |
| Drawdown peak → trough | 10 Jun 2022 → 27 Jun 2022 | 10 Jun 2022 → 27 Jun 2022 | 10 Jun 2022 → 27 Jun 2022 | 10 Jun 2022 → 27 Jun 2022 |
| Recovered by | 7 Oct 2022 | 7 Oct 2022 | 11 Oct 2022 | 11 Oct 2022 |
| Longest time under water, sessions | 263 (Feb 2021 – Mar 2022) | 266 (Feb 2021 – Mar 2022) | 271 (Feb 2021 – Mar 2022) | 272 (Feb 2021 – Mar 2022) |
| Months positive | 69% | 67% | 62% | 58% |
| Best / worst month, bp | +111 / −69 (Jun 2022) | +109 / −70 (Jun 2022) | +108 / −72 (Jun 2022) | +106 / −73 (Jun 2022) |
| Monthly VaR 95% / CVaR 95%, bp | −20 / −40 | −20 / −41 | −21 / −42 | −22 / −43 |
| Skew of monthly returns | +0.71 | +0.69 | +0.67 | +0.64 |
| Worst / best rolling 12 months, bp | −31 / +319 | −41 / +306 | −50 / +293 | −59 / +279 |
| Years positive | 5 of 6 | 5 of 6 | 5 of 6 | 5 of 6 |
| Correlation with TBSP daily return | +0.20 | +0.20 | +0.20 | +0.20 |
| Gross / cost per year, bp | +145 / 23.8 | +145 / 35.7 | +145 / 47.6 | +145 / 59.5 |
| Nominal traded per year, × NAV | 19.6 | 19.6 | 19.6 | 19.6 |
| Break-even cost, ticks per side | 12.2 | 12.2 | 12.2 | 12.2 |
| Active duration: average / max / min, dur-yr | +0.13 / +1.50 / −0.50 | +0.13 / +1.50 / −0.50 | +0.13 / +1.50 / −0.50 | +0.13 / +1.50 / −0.50 |
| Sessions net long / net short duration | 43% / 21% | 43% / 21% | 43% / 21% | 43% / 21% |
| Cash needed, % of NAV: 95th pct / peak | 9.6 / 31.3 | 9.6 / 31.3 | 9.6 / 31.3 | 9.6 / 31.3 |
| Sessions needing > 10% of NAV in cash | 73 | 73 | 73 | 73 |
| Never-seen Jan 2021 – Aug 2025 / Sep 2025 – Dec 2026, bp | +592 / +123 | +539 / +106 | +486 / +89 | +432 / +72 |

### 4.2 Portfolio A (lower risk): S1 + S5b + S6 0.25

| Measure | 0.04 | 0.06 | 0.08 | 0.10 |
|---|---|---|---|---|
| Net per year, bp | +73.9 | +66.5 | +59.2 | +51.9 |
| Total, 4 Jan 2021 – 11 Dec 2026, bp | +437 | +393 | +350 | +307 |
| Tracking error per year, bp | 34.7 | 34.8 | 34.8 | 34.8 |
| Information ratio | 2.13 | 1.91 | 1.70 | 1.49 |
| Sortino ratio | 3.44 | 3.06 | 2.69 | 2.33 |
| Max drawdown, bp | −64.4 | −64.8 | −65.1 | −65.4 |
| Drawdown peak → trough | 10 Jun 2022 → 27 Jun 2022 | 10 Jun 2022 → 27 Jun 2022 | 10 Jun 2022 → 27 Jun 2022 | 10 Jun 2022 → 27 Jun 2022 |
| Recovered by | 27 Sep 2022 | 4 Oct 2022 | 5 Oct 2022 | 6 Oct 2022 |
| Longest time under water, sessions | 172 (Mar 2021 – Nov 2021) | 263 (Feb 2021 – Mar 2022) | 266 (Feb 2021 – Mar 2022) | 271 (Feb 2021 – Mar 2022) |
| Months positive | 75% | 69% | 67% | 61% |
| Best / worst month, bp | +58 / −36 (Jun 2022) | +57 / −37 (Jun 2022) | +56 / −38 (Jun 2022) | +55 / −38 (Jun 2022) |
| Monthly VaR 95% / CVaR 95%, bp | −9 / −19 | −10 / −20 | −10 / −20 | −10 / −21 |
| Skew of monthly returns | +0.73 | +0.71 | +0.68 | +0.65 |
| Worst / best rolling 12 months, bp | −4 / +184 | −10 / +176 | −17 / +167 | −23 / +159 |
| Years positive | 6 of 6 | 5 of 6 | 5 of 6 | 5 of 6 |
| Correlation with TBSP daily return | +0.18 | +0.18 | +0.18 | +0.18 |
| Gross / cost per year, bp | +89 / 14.6 | +89 / 22.0 | +89 / 29.3 | +89 / 36.6 |
| Nominal traded per year, × NAV | 12.2 | 12.2 | 12.2 | 12.2 |
| Break-even cost, ticks per side | 12.1 | 12.1 | 12.1 | 12.1 |
| Active duration: average / max / min, dur-yr | +0.08 / +1.00 / −0.25 | +0.08 / +1.00 / −0.25 | +0.08 / +1.00 / −0.25 | +0.08 / +1.00 / −0.25 |
| Sessions net long / net short duration | 43% / 21% | 43% / 21% | 43% / 21% | 43% / 21% |
| Cash needed, % of NAV: 95th pct / peak | 9.6 / 31.3 | 9.6 / 31.3 | 9.6 / 31.3 | 9.6 / 31.3 |
| Sessions needing > 10% of NAV in cash | 73 | 73 | 73 | 73 |
| Never-seen Jan 2021 – Aug 2025 / Sep 2025 – Dec 2026, bp | +340 / +97 | +307 / +86 | +274 / +76 | +241 / +66 |

### 4.3 Each sleeve at bid/ask 0.06

| Measure | S6 0.5 | S6 0.25 | S1 | S5b | S1 + S6 0.5 |
|---|---|---|---|---|---|
| Net per year, bp | +85.2 | +42.6 | +15.3 | +8.4 | +100.8 |
| Total, 4 Jan 2021 – 11 Dec 2026, bp | +504 | +252 | +91 | +50 | +596 |
| Tracking error per year, bp | 59.2 | 29.6 | 11.9 | 11.9 | 60.2 |
| Information ratio | 1.44 | 1.44 | 1.29 | 0.70 | 1.67 |
| Sortino ratio | 2.25 | 2.25 | 2.02 | 1.18 | 2.63 |
| Max drawdown, bp | −121.1 | −60.6 | −10.2 | −17.7 | −125.5 |
| Drawdown peak → trough | 10 Jun 2022 → 27 Jun 2022 | 10 Jun 2022 → 27 Jun 2022 | 12 Oct 2021 → 9 Mar 2022 | 22 Sep 2026 → 28 Sep 2026 | 10 Jun 2022 → 27 Jun 2022 |
| Recovered by | 14 Oct 2022 | 14 Oct 2022 | 4 Apr 2022 | 30 Oct 2026 | 7 Oct 2022 |
| Longest time under water, sessions | 271 (Feb 2021 – Mar 2022) | 271 (Feb 2021 – Mar 2022) | 300 (Oct 2024 – Jan 2026) | 27 (Sep 2026 – Oct 2026) | 266 (Feb 2021 – Mar 2022) |
| Months positive | 61% | 61% | 65% | 6% | 67% |
| Best / worst month, bp | +105 / −66 (Jun 2022) | +53 / −33 (Jun 2022) | +14 / −5 (Jul 2021) | +19 / −8 (Sep 2026) | +109 / −70 (Jun 2022) |
| Monthly VaR 95% / CVaR 95%, bp | −22 / −42 | −11 / −21 | −4 / −4 | 0 / −3 | −20 / −41 |
| Skew of monthly returns | +0.74 | +0.75 | +1.42 | +3.64 | +0.77 |
| Worst / best rolling 12 months, bp | −60 / +259 | −30 / +130 | −6 / +50 | −1 / +53 | −41 / +306 |
| Years positive | 5 of 6 | 5 of 6 | 6 of 6 | 1 of 6 | 5 of 6 |
| Correlation with TBSP daily return | +0.22 | +0.22 | −0.21 | +0.17 | +0.18 |
| Gross / cost per year, bp | +113 / 27.8 | +56 / 13.9 | +23 / 8.1 | +9 / 0.5 | +136 / 35.3 |
| Nominal traded per year, × NAV | 15.0 | 7.5 | 4.7 | 0.2 | 19.4 |
| Break-even cost, ticks per side | 12.2 | 12.2 | 8.7 | 50.7 | 11.6 |
| Active duration: average / max / min, dur-yr | +0.10 / +1.00 / −0.50 | +0.05 / +0.50 / −0.25 | 0.00 / 0.00 / 0.00 | +0.02 / +0.50 / 0.00 | +0.10 / +1.00 / −0.50 |
| Sessions net long / net short duration | 41% / 21% | 41% / 21% | 0% / 0% | 5% / 0% | 41% / 21% |
| Cash needed, % of NAV: 95th pct / peak | 0.0 / 2.0 | 0.0 / 0.0 | 6.9 / 10.5 | 0.0 / 25.2 | 6.4 / 10.5 |
| Sessions needing > 10% of NAV in cash | 0 | 0 | 2 | 71 | 2 |
| Never-seen Jan 2021 – Aug 2025 / Sep 2025 – Dec 2026, bp | +463 / +41 | +231 / +20 | +74 / +16 | 0 / +50 | +539 / +57 |

### 4.4 By year, net bp

| Strategy, bid/ask | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 to 11 Dec | Total |
|---|---|---|---|---|---|---|---|
| Portfolio B, 0.04 | −11 | +270 | +155 | +114 | +81 | +107 | **+716** |
| Portfolio B, 0.06 | −21 | +257 | +143 | +102 | +69 | +94 | **+645** |
| Portfolio B, 0.08 | −30 | +244 | +130 | +91 | +58 | +81 | **+575** |
| Portfolio B, 0.10 | −39 | +231 | +118 | +79 | +46 | +68 | **+504** |
| Portfolio A, 0.04 | +4 | +160 | +84 | +60 | +43 | +87 | **+437** |
| Portfolio A, 0.06 | −3 | +151 | +76 | +53 | +36 | +79 | **+393** |
| Portfolio A, 0.08 | −9 | +143 | +69 | +47 | +29 | +72 | **+350** |
| Portfolio A, 0.10 | −15 | +135 | +61 | +40 | +22 | +64 | **+307** |
| S6 auction 0.5, 0.04 | −30 | +219 | +142 | +108 | +79 | +40 | +559 |
| S6 auction 0.5, 0.10 | −48 | +190 | +114 | +78 | +51 | +9 | +394 |
| S1 rich/cheap, 0.04 | +19 | +49 | +13 | +6 | +4 | +16 | +106 |
| S1 rich/cheap, 0.10 | +9 | +38 | +3 | +1 | −3 | +11 | +59 |
| S5b policy duration, 0.04 | 0 | 0 | 0 | 0 | 0 | +51 | +51 |
| S5b policy duration, 0.10 | 0 | 0 | 0 | 0 | 0 | +48 | +48 |

### 4.5 The five worst months for Portfolio B at 0.06

| Month | Net, bp | S6 gross | S1 gross | S5b gross | Costs |
|---|---|---|---|---|---|
| Jun 2022 | −70 | −62 | −4 | 0 | 3.7 |
| Mar 2026 | −39 | −39 | +3 | 0 | 2.0 |
| Aug 2022 | −34 | −37 | +6 | 0 | 2.7 |
| May 2021 | −20 | −20 | +2 | 0 | 2.0 |
| Dec 2021 | −18 | −18 | +3 | 0 | 2.6 |

Every bad month is S6, and S1 was positive in four of the five.

- **June 2022 was a whipsaw.**
  - The 10Y basket yield went from 6.54% on 7 Jun to 8.01% on 20 Jun, while S6 was long after an auction.
  - It then fell back to 6.85% by 23 Jun, while S6 was short into the next one.
  - Each leg lost about 31bp.
- **The other four months:** the after-auction long lost in a sell-off.
- **March 2026:** spreads were wide and the MoF switched or cancelled auctions on 9 and 18 March.

### 4.6 Correlations

| | S1 | S5b | S6 | TBSP daily return |
|---|---|---|---|---|
| S1 | 1 | 0.00 | −0.01 | −0.21 |
| S5b | | 1 | +0.08 | +0.17 |
| S6 | | | 1 | +0.22 |
| Portfolio B | | | | +0.20 |

- Sleeve figures are correlations of daily gross P&L, 2021–2026.
- The beta of Portfolio B's active return to TBSP is 0.026: a +1% TBSP day adds about +2.6bp of alpha. That is the average +0.13 dur-yr long from S6's after-auction windows and S5b.

### 4.7 Stress: an instant parallel yield move at a given exposure

| Exposure | Dur-yr | 25bp move against | 50bp | 100bp |
|---|---|---|---|---|
| One S6 window long (after an auction) | +0.5 | −12.5 | −25 | −50 |
| Two overlapping S6 windows | +1.0 | −25 | −50 | −100 |
| Peak seen: two S6 windows plus S5b | +1.5 | −37.5 | −75 | −150 |
| S6 underweight into an auction, against a rally | −0.5 | −12.5 | −25 | −50 |

Realised worst losses for Portfolio B:

| Horizon | Loss | Date |
|---|---|---|
| 1 session | −26bp | 22 Jun 2022 |
| 5 sessions | −86bp | to 27 Jun 2022 |
| 10 sessions | −126bp | to 27 Jun 2022 |
| 21 sessions | −93bp | to 27 Jun 2022 |

Portfolio A has half those losses. A June-2022 move (+150bp in nine sessions) is the tail to size against.

## 5. Capacity and what a TFI fund may do

| | FIO (UCITS) | SFIO | FIZ |
|---|---|---|---|
| Loans | ≤ 10% of NAV, up to 1 year, from banks (art. 108) | not confirmed | ≤ 75% of NAV |
| Short selling | prohibited (art. 107 ust. 1 pkt 2) | — | — |
| Derivatives exposure, commitment approach | ≤ 100% of NAV | ≤ 200% (FIO rules) or ≤ 400% (FIZ rules) | ≤ 400%; up to 800% with VaR |

Details, sources and the VaR alternative are in [AUCTION_LEVERAGE.md](AUCTION_LEVERAGE.md) section 2. Parts are read from summaries of the regulations, so confirm them against the consolidated act and the fund's statute.

**What this means for the strategy.**
- **S6 and S1 need no leverage in the legal sense.**
  - The underweight sells into cash; the overweight is a switch.
  - S1 + S6 at 0.5 needs at most 10.5% of NAV of cash (6.4% at the 95th percentile, above 10% on 2 sessions). The fund's normal cash buffer or a short bank line covers that.
- **S5b in bonds needs 25% of NAV.** Do it with IRS (section 2.3).
- **The binding limits are the benchmark and the risk budget:**
  - The benchmark's 2Y holdings run out at about 0.75 dur-yr of S6, and the 10Y at about 1.0.
  - The 75bp tracking-error budget is reached at about 0.6 dur-yr of S6.
  - Beyond 0.75, add size with 10Y IRS, which capture about 60% of the move.
- **Ticket size.** At 0.5 dur-yr, S6 buys about 16% of NAV of 10Y bonds at the close of T: 7% to cover the underweight and 9% in the switch. For a large fund, check that 0.06–0.10 quotes hold at that size around auctions.
- **Turnover.** Portfolio B trades about 19.6 times NAV of nominal a year: S6 about 15 times, S1 about 4.7 times.

## 6. What does not work

Tested on 2021–2026 (INSAMPLE.md). Each fails after costs, or works only in 2022.

| Idea | Result | Why it fails |
|---|---|---|
| Curve momentum (any spread, lookback or holding period) | best −0.4bp a year at your costs; 41 of 48 rules lose before costs | POLGB curves mean-revert slowly; they do not trend |
| Curve reversion (fade 2s5s, 2s10s z-score) | +25 to +36 net, but positive in 3–4 of 6 years | Almost all 2022 |
| Roll-down and carry tilts | −21 to −44bp a year | Carry paid for hike risk that came true in 2021–22 |
| 2s10s around auctions | −37bp a year | The 2Y leg costs more ticks per dur-yr than the move pays |
| Auctioned line vs its neighbours | −29 to −84bp a year, positive in 0 of 6 years | The concession is about 0.5bp, too small |
| Always-long ASW (carry harvest) | −8 to +17 | 5Y/10Y carry was eaten by the structural widening; 1–3Y is a rate-cycle bet |
| ASW box across segments | +8, 3 of 6 years | Noise after costs |
| Continuous rich/cheap tilt or daily ranking | +2 to +14, worse than S1 | Pays the spread for no extra signal |
| S5a, policy curve tier (2s5s) | −8bp gross over six years | Dropped |
| Front-end basis reversion | 2–3 of 6 years positive at 0.06–0.10 | Mostly 2022; lost in 2024 |

**One correction to STRATEGY.md section 3C.** The "Long-end ASW carry" sleeve there (buy 10Y bonds and pay IRS when the ASW is above 100bp) was never backtested. The in-sample tests do not support holding ASW for carry: always-long 10Y ASW made −0.2bp a year gross. Treat that sleeve as unproven and use the z-score switch (section 2.5) instead.

## 7. Governance and limits

| Limit | Setting |
|---|---|
| Active duration | 0 outside S5b and S6. S6 from −0.5 to +1.0 dur-yr, only inside its windows (close T-3 to close T+5). S5b up to +0.5. Peak with both: +1.5 |
| Tracking error | 75bp a year ex ante. Cut sleeves pro rata if realised 60-session TE exceeds 100bp |
| S6 stop | Suspend after four consecutive quarters of negative net P&L. Suggested, not backtested: cut to 0.25 after two |
| S5b | Hike guard is a hard rule. −20bp NAV stop, then locked until the gap is back under 100bp |
| S1 | 0.15 dur-yr per bond, ≤ 0.2 per bond overall, DV01-neutral per bucket. Execute only as switches |
| Long-only floor | Underweight ≤ 90% of the benchmark holding; no shorts |
| Cash | S1 + S6 ≤ 10% of NAV; S5b through IRS |
| Calendar | Add every MoF operation to the data before T-3, or S6 does not trade it. The December 2026 auctions are not in the data yet |
| Review triggers | An NBP decision against market pricing; the MoF switching or cancelling auctions; a rating action; S6's rolling 12-month net below −60bp (the worst seen at 0.5 and 0.06) |

## 8. What to do now

The live version of this section is rebuilt after every BondSpot close at the top of the dashboard ("What to do now"), from `src/strategy_live.py`. The list below is the 13 Dec 2026 view.

1. **Choose the risk level.**
   - Portfolio B if the fund accepts about 62bp of TE and a −126bp fortnight.
   - Otherwise Portfolio A: 35bp TE, −65bp worst drawdown.
   - Then set `PAR["auc10_size"]` (0.5 or 0.25) and `PAR["auc10_fund"] = "hybrid"` in `src/strategy_backtest.py`. The code default is still 0.25 with cash funding.
2. **Budget on the recent record.**
   - Portfolio B without S5b: +59bp a year at 0.06 since 2025 (+35 at 0.10, +71 at 0.04).
   - Portfolio A: about +44 to +67bp, including S5b's 2026 episode.
3. **Get switch prices for every S1 and S6 trade.** One tick per side is worth about 12bp a year to Portfolio B.
4. **Apply the execution rules (section 2.4) to all benchmark flows,** not only to the overlay: auction-day buying, and index entrants after month-end.
5. **Set up the 2Y IRS line for S5b before it next fires.** If IRS are not allowed, cap S5b at 0.2 dur-yr in bonds.
6. **Track live from 12 Dec 2026.**
   - Review after Q1 2027. Compare the realised 10Y move with its in-sample average: +4bp into each auction and −5bp over the five sessions after.
   - Cut S6 to 0.25 if the first two quarters are negative.
7. **Research next:** a sell-off brake for S6's after-auction long (the June 2022 problem), tested out of sample before use.

## 9. Caveats

- **In-sample.** S6 and both portfolios were chosen after seeing 2021–2026. The auction cycle passes a placebo test and holds without 2022. But it has halved since 2022–23, and 2021 lost at every size and cost.
- **Concentration.** About 80% of the expected P&L is one effect, the 10Y supply cycle. If the MoF changes how it issues (fewer, larger auctions, more syndications, more switches), the edge can disappear.
- **Costs.** A flat bid/ask at any size is an assumption, and so is switch pricing at one spread. Both come from your bank quotes. Large tickets around auctions may cost more.
- **Not modelled:**
  - repo specials and the cost of a loan;
  - IRS execution;
  - intraday timing (everything trades at the BondSpot fixing);
  - market impact beyond the bid/ask.
- **Benchmark.** The TBSP replica tracks the official index within ±4bp a year; daily differences can be larger.
- **Legal limits** are partly from summaries of the regulations. The fund's statute and the TFI's risk procedures may be stricter.

## 10. Reproduce

```bash
python src/strategy_history_backtest.py --report   # every configuration above x bid/ask 0.04-0.10 -> backtest_history.json["report"] (~10 s)
python src/strategy_history_backtest.py --lev      # S6 size x funding grid -> backtest_history.json["s6_leverage"]
python src/strategy_insample.py                    # in-sample study incl. the flat-grid rows for the ASW switch -> insample.json
```

The charts are in the rendered page `dist/report/index.html`.
