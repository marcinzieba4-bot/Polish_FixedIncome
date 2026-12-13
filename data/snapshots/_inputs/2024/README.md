# 2024 point-in-time reports

The 249 reports use the 2024 Treasury BondSpot Poland session calendar and a December 2023 seed. Each edition uses the previous Warsaw session and releases available by the evening before the report date. Each report lists source and observation dates.

## Rebuild

Run from the repository root with its Python dependencies installed.

```bash
python src/build_retrospective.py --year 2024
python src/build_archive.py --year 2024
```

Add `--month 01` through `--month 12` to build one month. Each dated snapshot stores its HTML and numerical audit in its local `dist` directory. The archive command for 2024 adds navigation to the 2024 pages. The publisher defaults to a read-only dry run and checks the exact report dates against this directory's `sessions.json`.

```bash
python src/publish_retrospective.py --year 2024
```

## Source and model coverage

- The dated BondSpot archives provide 249 sessions and 19 December 2023 seed sessions. The May 13 archive records a 09:30 first fixing only. The May 14 report labels indicative carry and curve marks built from that observation. The May 15 report identifies it as the earlier quote in same-bond changes. Swap and floater comparisons and auction-cycle changes require closing fixings.
- Fixed-rate carry and roll use 3- and 12-month forecasts under an unchanged government curve, retaining each bond's fitted starting Z-spread. Coupon income, pull-to-par, roll and financing are separate. A qualifying same-session general-collateral repo rate takes precedence. The last eligible WIBOR T/N bulletin is a financing proxy when that repo rate is unavailable.
- The WZ dataset covers the 12 relevant series and 31 dated coupon periods. Valuation uses a dated second fixing, a same-session 6M WIBOR swap bootstrap and coupon evidence available by the valued session. WZ0124 and WZ0533 have session quotes without eligible second fixings. The November reset and the September WZ0330 reset use independently dated WIBOR observations. The model omits positions in the coupon entitlement window.
- GPW Benchmark versions cover the December 2023 seed and all twelve 2024 rebalance months. The portfolio valuation requires known effective units and eligible constituent fixings.
- IZ0836 uses the original issue letter and contractual coupon schedule. The model uses a dated clean fixing, transaction or indicative session quote and shows 12-month sensitivity under hypothetical index growth. Historical settlement index ratios are outside that calculation.
- Catalyst trades come from original dated daily bulletins. Publication eligibility uses the independently verified Warsaw date. Fixed terms and coupon entitlement gate modeled yields. The government spread is available when the same-session curve brackets the maturity.
- Ministry monthly supply plans establish the dates and indicative ranges shown in the auction pipeline. Results use contemporary dated reports. The event study uses only auction results and matched market changes available by the report cutoff.
- The CPI panel selects the latest eligible release version for each observation month. Broader macro and policy facts are in twelve dated monthly batches. U.S. Treasury par yields use their first available ALFRED vintage and an additional calendar day for Warsaw eligibility. NBP daily reference exchange rates retain their official table dates.

## Commentary and trade ideas

`narrative/` holds the dated facts behind each report's desk-commentary card and the risk lines of its trade ideas
(format and timing rules: `narrative/README.md`). The research was done on 13 Dec 2026 from contemporaneous dated
sources, mostly PAP Biznes notes reposted on strefainwestorow.pl, the Ministry of Finance, GUS, NBP and central-bank
releases. It holds 2,387 items (including 89 items from December 2023 for context), 70 central-bank decisions, 79 peer
CPI releases and 418 calendar entries. The `notes-*.md` files list the sources, gaps and doubtful figures of each month.

- Timing: where no separate article was found, an item carries the time of the evening news digest that reported
  it, which is later than the original release and so can only delay an item. Calendar `announced` dates often come
  from weekly previews, which are later than the official calendars.
- Session recaps: 248 of the 249 market cutoffs have one; none was found for 30 Dec. Recaps published the next
  morning reach only later reports. Recap directions were compared with the BondSpot fixings of each session. The
  10 Jan recap quotes prices at 15:24, before yields rose into the close, and now says it is intraday.
- Source check: 48 randomly chosen items were compared with their sources. All timestamps and figures matched except
  one BGK item (1 Jul), which carried a claim its source does not make; it was cut back to what the source says.
- CPI values match `cpi_vintages.json` wherever both record a release.
- The rule-based ideas use only numbers on the page: 12-month carry per year of duration (status from the excess over
  repo), the widest Z-spread gap within 0.35 years of duration, the widest bond–swap spread beyond 5 years, the floater
  with the best discount margin per year of spread duration and the screen of bonds under a year that yield less than
  repo. No 2024 report has a linker breakeven idea: IZ0836 matures beyond the longest bond in the fitted nominal curve, so no
  breakeven is computed.
