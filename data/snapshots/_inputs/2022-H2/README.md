# Poland fixed income, July–December 2022

The six month workstreams produced 127 pre-open reports. Every report uses the prior Warsaw market close, with qualitative releases restricted to 23:59 Warsaw on the evening before the report. Dated historical market tables supply prior-close values. The audit identifies the dates of those observations, the morning editions that reproduce them, and assumptions where official release timestamps were unavailable.

All 127 reports now have swap-dependent analytics. The recovery uses a holiday carry confirmed by GPW Benchmark fixings, prior-session estimates from Santander daily change columns, and December chart estimates validated against directly printed observations. Twelve report pages label their estimated inputs and identify the original source dates. The December 27–29 reports use 2Y, 5Y and 10Y chart estimates plus verified 6M WIBOR. Intermediate rates are interpolated. The 9x12 FRA and derived NBP pricing remain blank on those three reports. Recovery records are in `common/swap-recovery.json` and the validation notes are in `swap-recovery/`.

The November 25 report uses November 23 Catalyst prices because the November 24 workbook first appears after its information cutoff.

Until the November 28 report, the 1–3Y and 1–4Y measures are TBSP-based replicas. November 28–30 use the separately published starting official portfolios for those two buckets and the prevailing TBSP portfolio. The December 1 report uses the November regular rebalance. In all cases quotes are marked to the recorded cutoff close.

## Commentary

The commentary fields (MPC and pricing notes, macro backdrop, fiscal and funding notes, projections, supply plan,
event calendar, central-bank table and core-market note) come from `narrative/`: six month files with 863 dated
Polish facts and 154 calendar entries, and `core.json` with 48 central-bank decisions, 48 foreign CPI releases,
104 core-market items and 70 calendar entries. Each fact carries its first publication time (Warsaw) and source.
`tools/narrative.py` validates the files and composes each report from facts published by 23:59 Warsaw on the evening
before it; calendar entries appear only once their date was public. The research notes (`narrative/notes-*.md`) list
sources, gaps and timing assumptions. Where only a news digest was found, the digest time is used, which is later than
the original release. Release dates are mostly dated from weekly previews, so early-month reports list fewer mid-month
releases than the official calendars would allow. No dated source was found for the 23, 27 and 28 Dec 9x12 FRA closes
(`narrative/fra-9x12-dec.json` is empty).

## Half-year review

These observations use the specified close dates. Each daily report still ends at its own cutoff.

| BondSpot close | PS1024 | DS0727 | DS0432 |
| --- | ---: | ---: | ---: |
| 30 June | 7.47% | 7.31% | 6.86% |
| 29 July | 6.46% | 5.97% | 5.53% |
| 31 August | 6.89% | 6.67% | 6.14% |
| 30 September | 7.35% | 7.33% | 7.09% |
| 21 October | 8.98% | 8.98% | 8.73% |
| 31 October | 8.56% | 8.56% | 8.33% |
| 30 November | 6.89% | 6.83% | 6.58% |
| 29 December | 6.68% | 6.91% | 6.89% |

The October sell-off reversed sharply in November. The longer DS0432 rose 31 bp from the November 30 close to December 29, while PS1024 fell 21 bp, steepening that pair by 52 bp. The dates are consistent for both bonds in each comparison. The NBP reference rate rose from 6.00% to 6.50% in July and 6.75% in September. The September change first appears on September 8.

## Rebuild

Base code comes from the H1 coordinator revision `0c00fbdba8441c7304ab93160f9bdef3c6322dbc`. Static historical masters come from `c09bc6803eb53b31168b39d3d38047a87d86fd7e`. Monthly sources are in `07/` through `12/`. Shared archives and exact portfolio notices are in `common/` and `portfolios/`. `coverage.json` lists the mode and gaps for every report.

From the repository root, using the Python 3.12 environment set up from `requirements.txt`:

```bash
RESEARCH="$PWD/data/snapshots/_inputs/2022-H2"
MASTER="$PWD/data/snapshots/_inputs/2022-master"
OUTPUT="$PWD/dist/replay-2022-h2"
OPENBLAS_NUM_THREADS=1 python "$RESEARCH/tools/build_replay.py" "$RESEARCH" "$PWD" "$MASTER" "$OUTPUT"
```

The generated pages are in `dist/replay-2022-h2/snapshots/YYYY-MM-DD/dist/`. To merge their links with the existing site, run `stage_archive.py` with the repository root, the output directory and a fresh copy of the active archive HTML. The staging command preserves existing links and creates pages under `site/polishfi/`. Publishing requires the site’s existing AWS settings. The publisher checks the archive ETag and uses conditional S3 writes.

The dataset filters source records at report time. Historical evaluation or trade scoring that uses later observations belongs in separate artifacts.
