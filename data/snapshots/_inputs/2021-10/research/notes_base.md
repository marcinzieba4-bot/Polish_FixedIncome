# notes_base: baseline as of 29 Sep 2021 23:59 Warsaw (entry seed R = 30 Sep 2021)

Outputs: `baseline.json` (dated facts by part: policy, macro, fiscal, ratings, mof, bgk_pfr, core, window_29sep),
`facts_draft_2021-09-30.json` (2026 facts.json shape; checked programmatically: same keys, key order and types as
data/snapshots/2026-10-30/facts.json), scripts in `scripts/`.

## Sources
- Santander Bank Polska Codziennik/Tygodnik 1-30 Sep 2021 (archived at erste.pl, SP/txt). A daily dated D is used for the
  events of D-1 and before. The 30 Sep daily (uploaded 09:09 on 30 Sep) is used ONLY for the closes dated 29 Sep (tables
  headed 29/09/2021), its 29-Sep event narrative and the calendar/consensus table (as the 2026 convention allows).
- 2021 master files (mof_operations_master, supply_plans, quasi_master, calendar_2021 cb_meetings).
- gov.pl (budget amendment page 23 Sep 09:26; Fitch 27 Aug; Moody's 30 Apr), Forsal/ISBnews (NBP Sept schedule 31 Aug 16:59;
  budget execution 23 Sep 16:15), US Treasury par curve CSV (29 Sep value), BoE Sept summary, NBR Aug release (via
  romania-insider), Scope rating-news snippet, NBP July projection (search snippet: nbp.pl blocked).

## Flags
- September flash CPI is on FRI 1 OCT 2021 (with the PMI), not 30 Sep: Santander weekly of 24 Sep and the 30 Sep calendar.
  The 2021 coordination brief says 30 Sep - please correct (window of R = 4 Oct, not 1 Oct).
- NBP 2021 schedule: one-day meetings 6 Oct, 3 Nov, 8 Dec (not 5-6 Oct / 7-8 Dec). Extra non-decision meeting 28 Sep (unannounced).
- MPC in Sep 2021: Glapinski, Ancyparowicz, Gatnar, Hardt, Kochalski, Kropiwnicki, Lon, Zubelewicz, Zyzynski. Kotecki,
  Dabrowski, Litwiniuk, Wnorowski joined in 2022 - must not appear.
- Q4/October MoF plans: PDF CreationDate 29 Sep 09:31/09:36 but page date 30 Sep -> excluded from this baseline; only the annual
  calendar slots (7, 21 Oct; 4, 25 Nov; 9 Dec, "sale or switch") are usable.
- BGK 2021 FPC pool of PLN 39.7bn is quoted by Santander on 21 Sep; quasi_master dates the 39.7bn cap to 7 Oct.
- UST10: Treasury par 1.55% on 29 Sep; Santander text says "-5bp to 1.50%" (European-close basis). Draft uses 1.55%.
- MPC minutes of 30 Sep: Santander labels them "VIII"; which meeting they cover was not verified.
- October GUS/NBP release days in the events list are scheduled dates; I checked the days against the Santander calendars of
  October (used only for the dates, no content).
- The facts draft `core_policy.tone` uses "tighten" for CNB/MNB (the 2026 file only shows "wait"); check the engine's allowed values.

## Gaps
- NBP cumulative asset purchases at end-Sep 2021 (later figure ~PLN 143.7bn for the whole programme is not point-in-time).
- NBP July projection 50% ranges and core path (nbp.pl blocked).
- Bank economists other than Santander/Fitch/S&P (PKO, ING, mBank, Pekao) for Oct/Nov: not found in dated sources.
- Retail bonds October offer terms; MoF financing % at end-Aug (Informacja wrzesien first publication date unknown).
- Content of the 29 Sep ECB Forum panel (Lagarde/Powell/Bailey/Kuroda); PAP feed of 29 Sep (strefainwestorow timed out).
- Bund 10Y exact 29 Sep close (Santander: ~-0.23%); not cross-checked with Bundesbank.
