# Auction sleeve S6: leverage, execution costs 0.04–0.10 and switch pricing

13 Dec 2026. A follow-up to [INSAMPLE.md](INSAMPLE.md) (section 2) and [STRATEGY.md](STRATEGY.md) (section 0b).

The question: how far can the 10Y auction cycle (S6) be scaled in a fund run by a TFI, and what does it earn when every trade pays a bid/ask of 0.04, 0.06, 0.08 or 0.10 in price? Throughout, a switch (sell one bond, buy another at the same time) costs the same spread as a single bond, because banks quote switches well.

Code: `lev_runs()` in `src/strategy_history_backtest.py` (`--lev`). Engine options in `src/strategy_backtest.py`: `tick_cost`, `switch_pricing`, `auc10_fund`. Results: `data/strategy/history/backtest_history.json`, key `s6_leverage`.

All results are bp of NAV against TBSP, over 4 Jan 2021 – 11 Dec 2026 (about 5.95 years). They are in-sample: S6 was chosen after seeing this history.

## 0. Bottom line

- **Double S6, from 0.25 to 0.5 duration-years, and do the overweight as a switch out of 2Y bonds.** In the combined strategy (S1 + S5b + S6) that earns:

  | Bid/ask in price | Net per year | IR |
  |---|---|---|
  | 0.04 | +121bp | 1.94 |
  | 0.06 | +109bp | 1.75 |
  | 0.08 | +97bp | 1.56 |
  | 0.10 | +85bp | 1.37 |

  Tracking error is 62bp a year. The worst drawdown is −126bp, and the worst month is June 2022 at −70bp.
- **It needs no leverage in the legal sense:**
  - Before the auction, the sleeve sells 10Y bonds into cash.
  - After the auction, it buys 10Y bonds and pays for them by selling 2Y bonds in the same switch.
  - No loan, no repo and no derivative is involved. Any TFI fund can do it, including a UCITS-type FIO, which may not short-sell or borrow more than 10% of NAV.
- **What limits the size is the benchmark and the risk budget, not the law.**
  - **Benchmark holdings.** The fund can only underweight what TBSP holds. The 2Y bucket runs out from about 0.75 dur-yr, and the 10Y bucket from about 1.0.
  - **Tracking error.** The strategy's 75bp a year budget is reached at about 0.6 dur-yr.
- **Higher costs cut the return but not the sign.** From 0.04 to 0.10, S6 keeps 70–75% of its net return; its IR falls from 1.6 to 1.1. It is positive in five of six years at every cost level, and 2021 is negative at every level.
- **Switch pricing matters most for the rich/cheap sleeve S1.** At 0.10 it is the difference between −0.4bp and +9.9bp a year.
- **Swaps are a weaker substitute.** 10Y IRS show only about 60% of the bond move around auctions. Use IRS only for size beyond what bonds allow.

## 1. Set-up

**Costs.** The bid/ask in price is applied to every bond, so half of it is paid per side:

| Bid/ask in price | Ticks per side |
|---|---|
| 0.04 | 2 |
| 0.06 | 3 |
| 0.08 | 4 |
| 0.10 | 5 |

- Applying the cost flat in price across maturities matches how BondSpot quotes: the median full bid/ask in 2026 was 19 / 22 / 27 ticks at short / mid / long.
- The earlier "your costs" case scaled 0.04 at the 5Y by duration, which gave 3.4 ticks per side at the 10Y. On this grid a 10Y at 3.4 ticks sits between 0.06 and 0.08.

**Switch pricing.** Purchases and sales made at the same close trade as switch packages at the spread of one bond.
- Cost = max(cost of the buys, cost of the sells). The matched part is paid once; only the outright part pays in full.
- This applies at the portfolio level, so it covers S1's cheap-vs-rich switches and S6's 10Y-vs-2Y switch.
- Multi-bond hedges are treated as one package. That is somewhat generous for S1, whose hedge is a small basket.

**Two ways to fund S6.**
- **Cash.** Both legs are outright 10Y trades against cash. The underweight produces cash; the overweight needs cash, i.e. borrowing.
- **Hybrid (recommended).**
  - The underweight from close T-3 to close T sells 10Y bonds into cash.
  - The overweight from close T to close T+5 is a cash-neutral switch: buy the 10Y basket, sell the same market value of the 2Y basket (1.5–3Y bonds).
  - The net duration is the S6 size. The 2Y leg carries about 0.34 dur-yr per 1 dur-yr of S6.

**Long-only floor.** No bond may be underweighted by more than 90% of its benchmark holding. The excess first moves to other bonds in the same bucket, and what does not fit is dropped. Large sizes are therefore cut back by what TBSP holds.

This change to the engine leaves every earlier result unchanged (to 0.001bp). That covers the frozen 2026 record, the adopted mix and all S6 history runs.

## 2. What a TFI fund may do

| | FIO (open-end, UCITS) | SFIO (specialist open-end) | FIZ (closed-end) |
|---|---|---|---|
| Loans and credits | **≤ 10% of NAV**, tenor up to 1 year, from domestic banks or credit institutions (art. 108) | not confirmed here | **≤ 75% of NAV** |
| Short selling | **prohibited** (art. 107 ust. 1 pkt 2) | — | — |
| Derivatives exposure, commitment approach | ≤ 100% of NAV | **≤ 200% of NAV** under FIO rules; **≤ 400%** under FIZ rules | **≤ 400% of NAV**; up to 800% if VaR is used and within its limit |
| VaR | alternative to the commitment approach: absolute ≤ 20% of NAV (99%, 20 days) or relative ≤ 2× the reference portfolio | — | used as a condition for raising the limit to 800%: absolute ≤ 20% of NAV or relative ≤ 2× |
| Repo / sell-buy-back | allowed. The market value received counts in total exposure under the commitment approach | — | — |

Notes on the FIO column:
- The art. 107 short-sale wording is "dokonywać krótkiej sprzedaży".
- The commitment limit, the VaR parameters and the repo treatment are read from a summary of the 2019 regulation, not its verbatim text. Check them before relying on them.
- IRS and bond futures are named as standard derivatives (2019 regulation § 2 pkt 19). Whether a given fund may use them for investment, not only hedging, depends on its statute.

Sources: art. 107 and art. 108 of the Act on investment funds ([arslege.pl, art. 107](https://arslege.pl/ograniczenia-wykonywania-niektorych-czynnosci-przez-fundusz-inwestycyjny-otwarty/k388/a32382/); [art. 108](https://arslege.pl/ograniczenia-w-zakresie-zaciagania-przez-fundusz-inwestycyjny-otwarty-pozyczek-i-kredytow/k388/a32383/)); the MF regulation on TFI operations, Dz.U. 2019 poz. 1312 ([text](https://api.sejm.gov.pl/eli/acts/DU/2019/1312/text.html)); the AIF exposure regulation, Dz.U. 2017 poz. 1443 ([text](https://api.sejm.gov.pl/eli/acts/DU/2017/1443/text.html)); the FIZ loan limit as quoted on [arslege.pl](https://arslege.pl/ustawa-o-funduszach-inwestycyjnych-i-zarzadzaniu-alternatywnymi-funduszami-inwestycyjnymi/k388/a32427/). Confirm against the consolidated act and the fund's statute before using these limits.

**What this means for S6.**

| Way to scale S6 | Counts as | Limit in an FIO | Size it allows | Edge captured |
|---|---|---|---|---|
| **Hybrid: sell 10Y into cash, then switch 2Y → 10Y** | an ordinary bond reallocation | none (no loan, no derivative) | **about 0.75 dur-yr**, set by the benchmark's 2Y and 10Y holdings | 100% of the bond move |
| Cash: buy 10Y with borrowed money (loan or sell-buy-back) | borrowing / repo exposure | loans ≤ 10% of NAV; repo counts in total exposure | about 0.33 dur-yr on loans alone (peak need is 7.5% of NAV at 0.25, 15% at 0.5) | 100% |
| Receive / pay 10Y IRS | derivative, about 13.5% of NAV notional per dur-yr | commitment ≤ 100% of NAV | far more than needed | **about 60%** of the bond move |

The IRS figure comes from the same auction days, de-trended, measured only on days with a fresh swap quote:

| Window | 10Y bond | 10Y IRS | Bond minus IRS |
|---|---|---|---|
| T-3 to T | +4.1bp (t 3.0) | +2.6bp (t 1.7) | +1.6bp (t 2.4) |
| T to T+5 | −4.9bp (t −3.2) | −3.1bp (t −1.9) | −1.8bp (t −2.4) |

Part of the cycle is a bond-versus-swap move: bonds cheapen against swaps into supply and recover after.

**The rare duration tier S5b needs cash.** It is +0.5 dur-yr in 2Y bonds against repo, so when it is on it needs about 31% of NAV in borrowed cash; that was the case on 73 sessions in 2026. An FIO cannot borrow that. Run S5b as a 2Y IRS receiver, or switch into the 2Y out of WZ floaters or T-bills held outside the index.

## 3. S6 on its own

Net bp per year, with IR in brackets, by size (duration-years per auction) and bid/ask:

| Hybrid funding | 0.04 | 0.06 | 0.08 | 0.10 |
|---|---|---|---|---|
| 0.25 | +47 (1.59) | +43 (1.44) | +38 (1.28) | +33 (1.12) |
| **0.5** | **+94 (1.60)** | **+85 (1.44)** | **+76 (1.28)** | **+67 (1.12)** |
| 0.75 | +142 (1.60) | +128 (1.45) | +114 (1.29) | +101 (1.13) |
| 1.0 | +190 (1.61) | +171 (1.45) | +153 (1.29) | +134 (1.13) |
| 1.5 | +264 (1.59) | +238 (1.43) | +212 (1.27) | +186 (1.11) |
| 2.0 | +326 (1.49) | +294 (1.34) | +261 (1.19) | +229 (1.04) |

| Cash funding (needs borrowing) | 0.04 | 0.06 | 0.08 | 0.10 |
|---|---|---|---|---|
| 0.25 | +46 (1.62) | +42 (1.49) | +38 (1.36) | +35 (1.23) |
| 0.5 | +91 (1.63) | +84 (1.49) | +77 (1.36) | +69 (1.23) |
| 0.75 | +137 (1.63) | +126 (1.49) | +115 (1.36) | +104 (1.23) |
| 1.0 | +181 (1.62) | +167 (1.48) | +152 (1.35) | +137 (1.22) |
| 1.5 | +246 (1.58) | +226 (1.44) | +205 (1.31) | +184 (1.18) |
| 2.0 | +294 (1.50) | +269 (1.37) | +244 (1.24) | +218 (1.11) |

- **Hybrid vs cash.** The hybrid earns a little more gross (+111 vs +105bp a year at 0.5). Its 2Y leg gains when the curve flattens after the auction. But it trades about a third more notional (cost 27 vs 22bp a year at 0.06), so it wins at 0.04 and loses slightly at 0.10. The real difference is that it needs no borrowing.
- **Size is linear up to about 1.0 dur-yr.** Beyond that the long-only floor starts cutting the trade and the IR falls (1.45 → 1.34 at 0.06 from 1.0 to 2.0).

Risk, leverage and capacity by size, at bid/ask 0.06:

| Size | TE /yr | Max DD | Worst month (Jun 2022) | 2021 | Hybrid: peak cash needed | Hybrid: days the floor binds | Cash: peak borrowing | Cash: days borrowing > 10% of NAV | Cash: share of the trade done |
|---|---|---|---|---|---|---|---|---|---|
| 0.25 | 30 | −61 | −33 | −18 | 0% | 0 | 7.5% | 0 | 100% |
| **0.5** | **59** | **−121** | **−66** | **−36** | **2%** | **0** | 15% | 21 | 100% |
| 0.75 | 89 | −182 | −100 | −52 | 9% | 10 | 23% | 345 | 100% |
| 1.0 | 118 | −243 | −134 | −67 | 20% | 82 | 30% | 608 | 100% (floor binds 39 days) |
| 1.5 | 167 | −312 | −171 | −114 | 42% | 501 | 45% | 608 | 94% |
| 2.0 | 219 | −393 | −223 | −165 | 64% | 850 | 60% | 608 | 87% |

How much TBSP holds, in duration-years of NAV over 2021–2026 (minimum / median). The fund may underweight 90% of these:

| Bucket | Minimum | Median |
|---|---|---|
| 10Y basket, 8–11Y | 0.31 | 0.80 |
| 6.5–11Y bucket | 0.90 | 1.34 |
| 2Y basket, 1.5–3Y | 0.26 | 0.44 |
| 1.5–3.5Y bucket | 0.46 | 0.68 |

- The hybrid's overweight sells about 0.34 dur-yr of 2Y per 1 dur-yr of S6, doubled when two auctions overlap. That is why the 2Y bucket binds first, at about 0.75.
- When the floor binds, the 2Y leg is cut and the 10Y purchase then needs cash (9% of NAV at 0.75, 20% at 1.0). An FIO could cover up to 10% of NAV with a short-term loan.

## 4. The combined strategy: S1 + S5b + S6 (hybrid)

Net bp per year (IR) by S6 size and bid/ask. Risk columns are at 0.06.

| Mix | 0.04 | 0.06 | 0.08 | 0.10 | TE /yr | Max DD | Worst month | 2021 | Never-seen 2021 – Aug 2025 | 2021–2026 total, 0.06 |
|---|---|---|---|---|---|---|---|---|---|---|
| S1 + S5b, no S6 | +27 (1.58) | +24 (1.41) | +21 (1.23) | +18 (1.06) | 17 | −18 | −8 | +16 | +74 | +140 |
| + S6 0.25 (current) | +74 (2.13) | +66 (1.91) | +59 (1.70) | +52 (1.49) | 35 | −65 | −37 | −3 | +307 | +393 |
| **+ S6 0.5 (recommended)** | **+121 (1.94)** | **+109 (1.75)** | **+97 (1.56)** | **+85 (1.37)** | **62** | **−126** | **−70** | **−21** | **+539** | **+645** |
| + S6 0.75 | +168 (1.84) | +152 (1.66) | +135 (1.48) | +119 (1.30) | 91 | −186 | −104 | −38 | +772 | +897 |
| + S6 1.0 | +215 (1.78) | +194 (1.61) | +173 (1.43) | +152 (1.26) | 121 | −247 | −138 | −55 | +998 | +1,146 |

The recommended mix (S6 at 0.5, hybrid) by year, net bp:

| Bid/ask | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 to 11 Dec | Total |
|---|---|---|---|---|---|---|---|
| 0.04 | −11 | +270 | +155 | +114 | +81 | +107 | +716 |
| 0.06 | −21 | +257 | +143 | +102 | +69 | +94 | +645 |
| 0.08 | −30 | +244 | +130 | +91 | +58 | +81 | +575 |
| 0.10 | −39 | +231 | +118 | +79 | +46 | +68 | +504 |

- **The IR falls as S6 grows,** because S6 adds risk faster than S1's diversification helps. Each extra 0.25 dur-yr adds about +43bp a year and about 28bp of tracking error at 0.06.
- **The 75bp tracking-error budget is reached at about 0.6 dur-yr.** At 0.75 the mix runs 91bp.
- **The bad periods are bear markets.** S6 is net long on about 40% of sessions and short on about 21%. In the 2021 sell-off and in June 2022 the after-auction longs lost. Expect a 2022-style month to cost about 70bp at 0.5.

The chart (cumulative net P&L at bid/ask 0.06) is in the rendered page `dist/auction_leverage/index.html`.

## 5. Switch pricing and the rich/cheap sleeve S1

S1 alone (0.15 dur-yr per flagged bond, all buckets), net bp per year (IR) and cost per year:

| Bid/ask | Each leg pays | Cost /yr | **Switch at one spread** | Cost /yr | Years + (switch) |
|---|---|---|---|---|---|
| 0.04 | +13.9 (1.17) | 9.4 | **+18.0 (1.52)** | 5.3 | 6/6 |
| 0.06 | +9.1 (0.76) | 14.0 | **+15.3 (1.29)** | 7.9 | 6/6 |
| 0.08 | +4.4 (0.36) | 18.7 | **+12.6 (1.06)** | 10.6 | 5/6 |
| 0.10 | −0.4 (−0.03) | 23.4 | **+9.9 (0.83)** | 13.2 | 5/6 |

**Always execute S1 as switches** (sell the rich bond, buy the cheap one in one package). That roughly halves its costs and keeps it positive even at 0.10. Leg by leg, it is dead at 0.10.

## 6. What to do

1. **Run S6 at 0.5 dur-yr per auction with hybrid execution:**
   - at the close of T-3, sell 10Y bonds (about 6.8% of NAV, against the benchmark's 10Y holdings) into cash;
   - at the close of T, buy those 10Y bonds back and switch 2Y → 10Y. For 0.5 dur-yr that is about 9% of NAV of 10Y bought against about 9% of NAV of 1.5–3Y sold;
   - at the close of T+5, switch back 10Y → 2Y.
2. **Go to 0.75 only if** the fund's tracking-error budget is about 90–100bp and a 2022-type drawdown of about −190bp is acceptable. Beyond 0.75, bonds alone run out of benchmark holdings. Add size with 10Y IRS, which capture about 60% of the move, or keep a short-term loan of up to 10% of NAV for the days the 2Y leg is capped.
3. **Ask for switch prices, not two outright prices,** for every S6 and S1 trade. At 0.08–0.10 that is what keeps S1 alive and S6 at an IR above 1.
4. **Fix S5b's funding before it next fires.** It needs about 31% of NAV of cash when on. In an FIO run it as a 2Y IRS receiver, or switch out of floaters or T-bills.
5. **Keep the stop rule:** suspend S6 after four consecutive losing quarters. A suggested extra step, not backtested: cut it back to 0.25 after two.

## 7. Caveats

- **In-sample.** S6 was found on this history. The cycle is about half as big in 2025–26 as in 2022–23, and 2021 lost at every size and cost.
- **Ticket size.** The cost grid is per side, at any size. At 0.5 dur-yr, S6 buys about 16% of NAV of 10Y bonds at the close of T: about 7% to cover the underweight and 9% for the switch. For a large fund, check that the 0.06–0.10 quotes hold at that ticket, especially around auctions.
- **Switch pricing** is an assumption from your bank quotes. The model applies it to every same-close buy and sell, including S1's multi-bond hedges.
- **Legal limits** are from the act and regulations as summarised above, partly from summaries rather than verbatim text. A fund's own statute and the TFI's risk procedures can be stricter. Confirm before changing any fund's limits.
- **Not modelled:** repo specials, the cost of a loan, IRS execution, intraday timing (everything trades at the BondSpot fixing), and market impact beyond the bid/ask.

## 8. Reproduce

```bash
python src/strategy_history_backtest.py --lev   # S6 size x cost x funding, mix, S1 switch pricing -> backtest_history.json["s6_leverage"] (~30 s)
```
