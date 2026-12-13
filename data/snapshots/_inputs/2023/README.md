# 2023 point-in-time reports

The 250 pre-open reports follow the 2022 historical engine's convention. Each report uses the previous Warsaw fixing session for market data and admits published information through the previous calendar date in Warsaw. Month-end analysis on the archive compares rolling benchmark tenors. The last report uses the December 28 close, so the December 29 close falls outside the 2023 report series.

## Build

From the repository root with its Python dependencies installed:

```bash
python src/build_retrospective.py
python src/build_archive.py
```

Pass `--month 01` through `--month 12` to rebuild a single month. Output goes to the ignored `dist` folder of each daily snapshot. The archive combines all snapshots with built pages. `src/publish_retrospective.py` checks the existing website and merges the 2023 section into the deployed archive. It defaults to a read-only dry run.

For an update to published 2023 reports, pass `--replace-from` with a verified copy of the original report directory. The publisher checks the archive and all deployed report bodies, then conditionally writes matching originals when invoked with `--publish`.

The generated `dist/model_audit.json` files retain per-bond model outputs and their dated sources for verification. The website serves the HTML reports.

## Source and coverage rules

- The BondSpot calendar identifies the dates of the second Treasury fixing. The files under `bondspot/` use verified fixing and session dates. The archive's current headline TBSP value is excluded. December 2022 files seed January's earlier-session and rate comparisons.
- Ministry of Finance issue terms are matched to BondSpot observations by ISIN and gated by first sale. Published auction figures are included when recoverable from a contemporary source. Upcoming supply uses dated original monthly plans.
- Index weights use the GPW Benchmark portfolio effective after the market close and the PDF version's earliest verified availability. When a rebalanced version was not yet available by the information cutoff (the February 1–3 and July 3 reports), durations use the latest published version, whose effective date the audit table shows. All 250 reports have a fixing for every constituent in the three displayed baskets.
- Santander Codziennik rates require both a market timestamp and a prior publication date. An eligible lagged bulletin is compared with BondSpot yields from its own quote date. The daily report labels both dates.
- NBP exchange-rate records are keyed by official table date. The BIS policy rate is shown as effective at the market close. EUR and USD swap bids come from the same dated Santander bulletin as the PLN swap quotes. U.S. Treasury par yields use their first archived ALFRED vintage and an additional calendar day to account for the U.S.–Warsaw time difference. The German sovereign curve is omitted because original publication times and revisions could not be verified.
- The twelve month files cite dated releases or identifiable contemporaneous coverage. When the available evidence is a later bulletin, its publication date controls inclusion and the event date is shown separately.

## Carry, floaters and other analytics

- Fixed-rate carry and roll use 3- and 12-month forecasts of returns under an unchanged Nelson–Siegel–Svensson curve. Coupon income, pull-to-par, roll and funding are separate. The bond retains its starting Z-spread. Redemption proceeds are held without reinvestment. Funding uses same-session short general-collateral repo when available and the last eligible WIBOR T/N bulletin as an unsecured scenario proxy otherwise.
- WZ valuations use same-date BondSpot clean prices and a 6M WIBOR swap bootstrap. The valuation date can lag the previous Warsaw fixing because the swap bulletin must be published before the report date. Contractual coupon and payment dates come from the original issue letters. The May and July rates use the last of the independently corroborated WIBOR reset publications. Coupon amounts are eligible only if known by the priced session. The model omits valuations during uncertainty around coupon entitlement.
- IZ0823 real yields use the clean-price convention from the issue rules. The valuation requires settlement before the record date. It prefers the dated fixing, then a same-session transaction, then an indicative midpoint of uncrossed session-best quotes. The sensitivity table models hypothetical reference-index growth through redemption. Actual index ratios and future CPI are outside that calculation.
- Quasi-sovereign prices come from original dated Catalyst daily bulletins and positive-volume electronic transactions. Fixed bonds with supported cash flows have model yield and duration. PFR trades with irregular coupon schedules and BGK marks affected by coupon entitlement are shown as observed prices. Spreads require maturity support from the same-session government curve. The February 6 and March 13 bulletins were timestamped the next day and are ineligible in their corresponding next-session reports.
- Index risk follows the eligible GPW portfolio using cash-flow yields, duration contributions, full repricing under instantaneous shocks and weighted carry. Auction-window estimates use matched daily bond moves through the market cutoff and only auctions with eligible dated results.
- The CPI panel shows the latest verifiable release for each month at the cutoff. The vintages preserve flash, final and weight-revision dates separately.

## Commentary and trade ideas

`narrative/` holds the dated facts behind each report's desk-commentary card and the risk lines of its trade ideas
(format and timing rules: `narrative/README.md`). The research was done on 13 Dec 2026 from contemporaneous dated
sources, mostly PAP Biznes notes reposted on strefainwestorow.pl, the Ministry of Finance, GUS, NBP and central-bank
releases. It holds 2,254 items (including 71 December 2022 context items), 70 central-bank decisions, 78 peer CPI
releases and 460 calendar entries. The `notes-*.md` files list the sources, gaps and doubtful figures of each month.

- Timing: where no separate article was found, an item carries the time of the evening news digest that reported
  it, which is later than the original release and so can only delay an item. Calendar `announced` dates often come
  from weekly previews, which are later than the official calendars.
- Session recaps: 248 of the 250 market cutoffs have one; none was published for 30 Jun. Recaps published the next
  morning reach only later reports. Every recap's direction agrees with the BondSpot fixings of its session, and one
  miscopied PAP figure (PS0728 on 11 Dec) was removed after comparison with the fixing.
- CPI values match `cpi_vintages.json` wherever both record a release.
- Hungary's row shows the one-day deposit rate that set market rates until the corridor was unified on 27 Sep 2023,
  then the base rate.
- The rule-based ideas use only numbers on the page: 12-month carry per year of duration (status from the excess over
  repo), the widest Z-spread gap within 0.35 years of duration, the widest bond–swap spread beyond 5 years, the floater
  with the best discount margin per year of spread duration, the linker breakeven where a nominal neighbour gives one
  (17 reports) and the screen of bonds under a year that yield less than repo.
