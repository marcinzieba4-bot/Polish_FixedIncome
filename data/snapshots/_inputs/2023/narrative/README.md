# 2023 commentary inputs

These files hold the dated qualitative facts behind the commentary and the trade-idea risks of the 2023 reports:
MPC decisions and comments, macro data, projections, fiscal and funding notes, MoF supply, ratings, bank views,
session recaps, the event calendar and the central-bank table. `src/narrative.py` composes each report's commentary
only from entries published by that report's information cutoff (23:59 Warsaw time on the evening before the report
date), so a later fact cannot reach an earlier report. `src/check_future_invariance.py` tests this by rebuilding every
report with the later entries removed.

The format is the July–December 2022 one, described in `data/snapshots/_inputs/2022-H2/narrative/README.md`, with
these differences:

- Month files are `2023-01.json` … `2023-12.json`. The January file also holds the December 2022 items needed as
  starting context (the latest MPC decision, CPI, supply plan and the 30 Dec 2022 session recap), marked
  `"context": true`.
- Warsaw time is UTC+01:00 until 26 Mar 2023 02:00, UTC+02:00 until 29 Oct 2023 03:00 and UTC+01:00 after. The
  validator rejects a timestamp whose offset does not match its date.
- `core.json` starts with each country's state as of 31 Dec 2022.
- The calendar accepts the type `Politics` (elections, government formation).

Check a file with `python src/narrative.py validate <file>`.

`core.json` merges two research files: the central-bank states and peer CPI releases (sources and gaps in
`notes-core-rates.md`) and the global-market items and central-bank calendar (`notes-core-items.md`). The month notes
are `notes-2023-01-02.md` … `notes-2023-11-12.md`.
