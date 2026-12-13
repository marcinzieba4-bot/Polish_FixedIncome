# Notes: core-items.json (global markets note and central-bank calendar, 2024)

Researcher: core-items-2024. Output: `core-items.json` with `items` (topic `core_market`) and `calendar`.
Validated with `python3 src/narrative.py validate data/snapshots/_inputs/2024/narrative/core-items.json`: 0 errors.

## Counts
- Items: 271. 7 late-December-2023 items marked `"context": true`, then by month (2024): Jan 25, Feb 21, Mar 19,
  Apr 24, May 17, Jun 20, Jul 23, Aug 20, Sep 20, Oct 18, Nov 25, Dec 32 (the last item is 27 Dec).
- Calendar: 91 entries. CB 53: Fed 8, ECB 8, BoE 8, CNB 8, MNB 12, NBR 9 (one withdrawn). Data 38: US CPI 13,
  US payrolls 13, euro-area flash HICP 12. CPI and payrolls each include the first release of 2025 (15 Jan and 10 Jan),
  as the 2023 file did for January 2024.

## Sources and time conventions
- PAP Biznes on strefainwestorow.pl (188 items). `published` is the article timestamp (Warsaw time). Series used:
  "DZIEŃ NA RYNKACH" (Asia about 08:20, Europe open about 09:30, midday about 14:00, European close about 18:00, Wall
  Street close about 22:00), "DZIEŃ NA FX/FI" (PLN and Polish bonds), "TYDZIEŃ NA RYNKACH" (Monday about 06:30), the
  separate data headlines (for example PMI), and the daily "Rentowności obligacji wybranych państw (tabela)".
- The yields table (about 06:20, sometimes up to 08:45) shows the latest available closes: columns are current,
  one day, five days, one month, three months and twelve months earlier. Items starting "Latest 10Y yields" are
  published at the table's time but describe the previous session's close. Spreads such as France-Germany are computed
  from the two 10Y values in that table (for example 86bp on 28 Nov = 3.02% - 2.16%).
- Some PAP European-close notes give changes in wrong units (for example "0,02 pb.") or changes that do not match the
  levels. In those cases the item gives levels only (for example 4 Sep Bund, 4 Oct UST, December closes).
- Official releases at their release time: Fed statements 20:00 Warsaw (19:00 on 20 Mar, when only the US was on summer
  time), ECB 14:15, BoE 13:00, MNB 14:00, Eurostat flash HICP 11:00.
- ČTK (ceskenoviny.cz) for CNB decisions: the visible time on the page is used. The JSON-LD `datePublished` carries a
  wrong offset in winter (for example "14:31:16+02:00" on 19 Dec for a story shown at 14:31).
- Economedia `article:published_time` is UTC and was converted to Warsaw time. Agerpres shows Bucharest time, one hour
  ahead of Warsaw (15:08 Bucharest became 14:08 Warsaw on 6 Dec). VOA and Al Jazeera timestamps are UTC and were
  converted.
- After 19 Sep 2024 strefainwestorow.pl carries no "DZIEŃ NA FX/FI" notes. From then on, PLN, USD and HUF moves come
  from the ECB euro reference rates (EXR dataset, EUR/PLN, EUR/USD, EUR/HUF), with `published` 16:00 Warsaw, the
  ECB's usual publication time. Every number was checked against the downloaded ECB series.
- Weekend events: when the first PAP story came on Monday, a dated weekend source is used for the event itself,
  and the Monday PAP item covers only the market reaction. Cases: Iran's attack on Israel (14 Apr, Al Jazeera; its
  `dateModified` 13:41 UTC is used because the page was updated with Sunday details), Macron's dissolution (9 Jun 21:40,
  Al Jazeera), the attempt on Trump's life (14 Jul 02:55, VOA), Biden's withdrawal (21 Jul 19:55, Al Jazeera), the
  Bessent nomination (23 Nov 03:00, VOA), Assad's fall (8 Dec 05:04, Al Jazeera). Moody's downgrade of France:
  VOA/Reuters at 14 Dec 02:24 (Bloomberg dates its story 13 Dec, so the real time is probably a few hours earlier).
  For the Al Jazeera items with a first-publication time, the text keeps to the facts in the headline and lead.
- All numbers in PAP-sourced items were checked by script against the cited article body, and every published time
  against the article timestamp. Four mismatches were fixed: the Feb PMI split into two items, the "577-seat" wording
  dropped, EUR/USD 1.089 on 11 Jul, and the 7 Oct UST item re-sourced to the 22:19 Wall Street close.

## Calendar sources
- Fed: tentative 2024 FOMC schedule, press release of 23 Jun 2023.
- ECB: 25 Jan 2024 appears in the 2023 operational calendar (18 Jul 2022). The other seven meetings use the 2024
  operational calendar of 15 Sep 2023. That is an upper bound: the ECB may have published its meeting dates earlier.
- BoE: "MPC dates for 2024", 15 Dec 2022.
- CNB: dates confirmed (the CNB's 2024 calendar, search snippets, and the decisions in the items), but the publication date of
  "Dates of the CNB Board's meetings in 2024" could not be read because cnb.cz was unreachable (HTTP 503 / no
  connection). `announced` = 2023-12-21 (the last 2023 meeting) is a proxy, flagged in `source_date`.
- MNB: "A Monetáris Tanács 2024. évi ülésrendje", press release of 21 Nov 2023 (rate-setting meetings are the second
  meeting each month; Inflation Report in Mar, Jun, Sep, Dec).
- NBR: each decision statement names the next meeting. Change of schedule: the 13 Feb statement (economica.net,
  13 Feb 15:32 Bucharest) gave 5 Apr. The meeting was held on 4 Apr. The 5 Apr entry has `withdrawn` 2024-04-01 and the
  4 Apr entry `announced` 2024-04-01, taken from the earliest dated source found that gives the new date (PAP week-ahead,
  1 Apr 06:32). The real date of the change is unknown and may be earlier. NBR's 15 Jan 2025 meeting (announced on
  8 Nov 2024, see the 8 Nov item) is not in the calendar because it falls outside 2024.
- BLS: each CPI and Employment Situation release names the next release date; `announced` = previous release date.
  Warsaw times are 13:30 on 12 Mar (CPI) and 1 Nov (payrolls), when only the US was on summer time, otherwise 14:30.
  The January 2025 dates were checked on the 6 Dec and 11 Dec 2024 releases.
- Eurostat: 2024 release calendar news of 2 Jan 2024 (so the 5 Jan flash HICP entry appears only from the 3 Jan
  report). The December 2024 flash (7 Jan 2025) is not included: no announcement date was verified.

## Gaps (left out, not verified in the sources at hand)
- PAP FX/FI notes from 19 Sep 2024: no intraday PLN or Polish-bond reactions to global events after that date. PAP
  coverage on 19 Sep 2024 is almost empty.
- Not found with a dated source in the downloaded set, so left out: Fitch's France outlook to negative (11 Oct),
  Moody's France outlook (25 Oct), the collapse of Germany's coalition (6 Nov), euro-area flash PMIs of 22 Nov,
  Barnier's appointment (5 Sep), the first round of Romania's presidential election (24 Nov), rating actions on Romania
  and Hungary, Romanian bond yields (not in the PAP table).
- cnb.cz, bnr.ro and nbp.pl were unreachable or refused plain requests; web.archive.org was not reachable.
- Fewer items in May and October (17-18) than in other months; no ISM services or JOLTS items.

## Uncertain points
- CNB `announced` proxy (see above); ECB `announced` upper bound; NBR April change date.
- Moody's France time (see above). The Bayrou appointment (13 Dec) uses the PAP 18:33 story; the announcement was
  earlier that day.
- MNB 27 Feb cut: the text says "effective the next day" instead of the date, to pass the forward-date rule.
- The 4 Sep and 4 Oct items use levels only, because the PAP change figures were inconsistent.
- The 16 Dec Scholz item avoids the election date, because the PAP sentence was garbled ("w 23 lutego roku"). The date
  (23 Feb 2025) appears in the 27 Dec item, with `forward_reference`.
