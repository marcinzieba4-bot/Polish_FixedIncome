# 2025 point-in-time reports

The 249 pre-open reports use the official BondSpot session calendar, beginning with the December 30, 2024 fixing for the January 2 report. Market observations stop at the previous Warsaw fixing. Information is eligible through the evening before the report date.

## Rebuild

Run from the repository root with its Python dependencies installed.

```bash
python src/build_retrospective.py --year 2025
python src/build_archive.py --year 2025
```

Pass `--month 01` through `--month 12` to build one monthly batch. Each daily snapshot's local `dist` directory contains the report HTML and `model_audit.json`. The archive command adds navigation to the selected year. The publisher defaults to a read-only dry run and matches all report dates against this directory's `sessions.json`.

```bash
python src/publish_retrospective.py --year 2025
```

## Source and model coverage

- The dated BondSpot archives provide 249 second fixings plus 18 December 2024 seed sessions. The fixed issue terms match all dated ticker and ISIN observations. The new issues cite their original Ministry of Finance letters.
- Carry and roll use 3- and 12-month forecasts under an unchanged government curve with each bond's fitted starting Z-spread. Financing uses qualifying general-collateral repo when available. The latest eligible WIBOR T/N bulletin provides the labeled proxy otherwise. The funding and swap panels can therefore use different quote dates when a later bulletin lacks T/N. January 7 has eligible gross returns only. [KDPW settlement calendar](https://www.kdpw.pl/en/public-holidays-2025.html)
- The WZ dataset covers the 11 relevant series and 30 dated coupon periods. Valuation uses verified coupon terms, the official closing price, and a swap curve from the same observation date. The WZ0330 March reset uses three dated WIBOR observations because the surviving Ministry PDF was recreated later. The reports omit marks inside the coupon-entitlement window. January 3, 7 and 8 retain observed prices and published coupons since no matching swap curve was available within the pricing window.
- NZ0928 first sold on November 21. Its eligible BondSpot observations are session bid and ask quotes. Historical POLSTR observations follow the administrator's next-business-day publication convention. The reports show dated benchmark levels and observable quotes. No discount margin is modeled from these inputs. The December 30 trade falls after the final report's market cutoff. [GPW Benchmark methodology](https://gpwbenchmark.pl/pub/BENCHMARK/files/POLSTR/POLSTR_Regulamin_2.06.25.pdf)
- The GPW Benchmark versions cover the December 2024 seed and the 2025 monthly rebalances. The April 4 TBSP duration is unavailable because two constituents lack official second fixings. The captured December 2025 month-end basket became available in January 2026 and is outside the 2025 cutoffs.
- IZ0831 and IZ0836 use their original contractual coupon schedules and eligible dated prices. Their comparison shows real yield and hypothetical 12-month inflation sensitivities. The captured IZ0831 terms became eligible on January 14. Its first report valuation is January 15. Historical settlement index ratios are outside these sensitivities.
- Catalyst rows require dated bulletins and positive electronic trades. Yield and spread estimates also require issue terms, coupon entitlement and maturity support. The June 25 workbook reproduces the June 24 session header, so it is ineligible.
- Ministry monthly supply plans provide the original planned auction dates and ranges. Numerical results use contemporaneous published reports. The auction study uses results and observed earlier yield changes that were eligible at each cutoff.
- CPI records preserve their release vintages. Foreign reference yields use the first verifiable ALFRED vintage and an additional calendar day for Warsaw eligibility. NBP reference exchange rates retain their published table dates. Macro and policy sources are staged in dated monthly batches.
