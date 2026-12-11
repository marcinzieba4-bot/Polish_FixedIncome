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
