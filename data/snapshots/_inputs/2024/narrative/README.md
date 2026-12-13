# 2024 commentary inputs

These files hold the dated qualitative facts behind the commentary and the trade-idea risks of the 2024 reports:
MPC decisions and comments, macro data, projections, fiscal and funding notes, MoF supply, ratings, bank views,
session recaps, the event calendar and the central-bank table. `src/narrative.py` composes each report's commentary
only from entries published by that report's information cutoff (23:59 Warsaw time on the evening before the report
date), so a later fact cannot reach an earlier report. `src/check_future_invariance.py` tests this by rebuilding every
report with the later entries removed.

The format is the July–December 2022 one, described in `data/snapshots/_inputs/2022-H2/narrative/README.md`, with
these differences:

- Month files are `2024-01.json` … `2024-12.json`. The January file also holds the late-2023 items needed as starting
  context (the latest MPC decision, CPI, supply plan and the 29 Dec 2023 session recap), marked `"context": true`.
- Warsaw time is UTC+01:00 until 31 Mar 2024 02:00, UTC+02:00 until 27 Oct 2024 03:00 and UTC+01:00 after. The
  validator rejects a timestamp whose offset does not match its date.
- `core.json` starts with each country's state as of 31 Dec 2023.
- The calendar accepts the type `Politics` (elections, government changes).

Check a file with `python src/narrative.py validate <file>`.
