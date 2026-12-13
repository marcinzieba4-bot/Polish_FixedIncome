# Notes: core-items.json (2025 global-market items and central-bank calendar)

File: `core-items.json` (core format: keys `items` and `calendar`). Validated with
`python3 src/narrative.py validate data/snapshots/_inputs/2025/narrative/core-items.json`: 0 errors.

## Counts
Items (topic `core_market`), 292 in all:

| Month | Items | Month | Items |
|---|---|---|---|
| 2024-12 (context) | 12 | 2025-07 | 24 |
| 2025-01 | 25 | 2025-08 | 24 |
| 2025-02 | 26 | 2025-09 | 22 |
| 2025-03 | 25 | 2025-10 | 22 |
| 2025-04 | 28 | 2025-11 | 17 |
| 2025-05 | 22 | 2025-12 (to 29 Dec) | 22 |
| 2025-06 | 23 | | |

- The 12 December 2024 items carry `"context": true`. Some are reused from `2024/narrative/core.json`; others are new.
- The last item is dated 29 Dec 2025 18:09.

Calendar, 92 entries:
- **CB (54):**
  - Fed 9 (incl. 28 Jan 2026), ECB 8, BoE 8, CNB 8, MNB 12.
  - NBR 9 (incl. 19 Jan 2026; the NBR held no December meeting).
- **Data (38):**
  - US payrolls 13 and US CPI 13 (incl. the January 2026 releases).
  - Euro-area flash HICP 12.
- Two entries carry `withdrawn`: the original Sep payrolls (3 Oct) and the original Sep CPI (15 Oct).
- Replacement entries:
  - Sep CPI on 24 Oct.
  - Sep payrolls on 20 Nov.
  - Nov payrolls (with Oct payrolls) on 16 Dec.
  - Nov CPI on 18 Dec.

## Sources and time conventions
- **PAP Biznes notes on strefainwestorow.pl:** 221 items.
  - Series used: DZIEŃ NA RYNKACH (European close about 18:00, Wall Street close about 22:00), DZIEŃ NA FX/FI (about 09:30 and 16:30–17:30), TYDZIEŃ NA RYNKACH, and headline/description articles.
  - `published` is the article's own date and time (Warsaw).
  - Where an event became public earlier (US evening news, Friday-evening rating actions), the PAP time is later than first publication. These items are conservative, never early. Examples: Trump's 50-day Russia ultimatum (said 14 Jul, item 15 Jul 06:42), the appeals-court tariff ruling (29 Aug evening, item 31 Aug), S&P France (17 Oct evening, item 18 Oct).
- **Official releases at their scheduled times:**
  - Fed (statement and SEP at 20:00 Warsaw; 19:00 on 19 Mar and 29 Oct, when Europe and the US were on different DST).
  - ECB 14:15, BoE 13:00, MNB 14:00, Eurostat flash HICP 11:00.
- **CNB** (cnb.cz did not respond to any fetch attempt) via Czech media:
  - ČT24 for 6 Feb, 7 May and 18 Dec. ČT24 shows no time, so these items are set to 23:59 with `time_unknown`.
  - E15 for 26 Mar (14:42), Novinky for 25 Jun (14:34), Seznam Zprávy for 24 Sep (14:30), ČTK for 6 Nov (14:31).
  - PAP FX/FI for 7 Aug.
- **NBR** via Romanian press, at the article time:
  - Economedia, Piața Financiară, HotNews.
  - The 8 Aug Piața Financiară post is timed 17:09 Warsaw. The NBR's own release was probably earlier.
- **Fitch France** (12 Sep, late Friday) was not in PAP. The item uses AFP via EWN, 13 Sep 11:56.
- **Polish domestic events are left to the Polish month files:** the Fitch outlook on Poland (5 Sep), Moody's on Poland, the drone incursion (10 Sep) and MPC decisions.

## Calendar method
- `announced` = the date the schedule was public.
  - **Fed:** 2024-08-09 (monetary20240809a).
  - **ECB:** 2024-07-19 (pr240719_1).
  - **BoE:** 2023-12-14 (MPC dates for 2025).
  - **Eurostat:** 2025-01-02 (release calendar news item).
- **NBR (chain):** each meeting date is taken from the previous communiqué, which names the next meeting. 15 Jan 2025 comes from the 8 Nov 2024 communiqué.
- **US CPI and payrolls (chain):** each BLS release names the next release date, so `announced` = the previous release's date.
- **Shutdown changes:**
  - The original Sep payrolls (3 Oct) and Sep CPI (15 Oct) are `withdrawn` on 2025-10-01. That day PAP (14:36) reported that the Labor Department was suspending virtually all operations and the September jobs report would not be published on Friday.
  - New entries:
    - Sep CPI on 24 Oct, announced 10 Oct (BLS reschedule notice).
    - Sep payrolls on 20 Nov, announced 14 Nov (as reported in the PAP week-ahead of 17 Nov).
    - Nov payrolls with Oct payrolls on 16 Dec, announced 19 Nov (NBC News).
    - Nov CPI on 18 Dec, announced 21 Nov (PAP 21 Nov 18:04, which also reports that October CPI will not be published).

## Gaps
- **PAP coverage gaps:**
  - 30 Apr afternoon to 4 May 2025 is missing from the PAP archive.
  - Thin days: 21 Apr, 19 Jun, 15 Aug, 11 Nov, 24–26 Dec.
- **No PAP item, left out:**
  - The Romanian presidential election (May) and the NATO summit / 5% spending pledge (June).
  - The outcome of the UK Autumn Budget (26 Nov).
  - Moody's France outlook action (24 Oct).
  - Rating reviews of Hungary, Romania and Czechia.
- **Rating actions covered:** Moody's US Aaa→Aa1 (17 May), Fitch France AA-→A+ (13 Sep item), S&P France AA-→A+ (18 Oct item).
- **Eurostat:** pages returned HTTP 429 for 3 Jun and 31 Oct. Those flash HICP items use PAP (3 Jun 13:32, 31 Oct 18:11).
- **Not used:** US PCE items for most months. The 28 Mar PAP note was ambiguous. Only Dec 2024 (context) and the delayed September PCE (5 Dec) are in.
- **CEE coverage:** limited to MNB, CNB and NBR decisions plus a few PLN/CEE FX items. No Hungarian or Romanian fiscal or political items.
- **Access:** bankier.pl and nbp.pl refuse plain requests and web.archive.org was unreachable. Neither was needed for this file.

## Uncertain points
- **Original BLS dates omitted:** the originally scheduled Oct payrolls (7 Nov), Nov payrolls (5 Dec), Oct CPI (13 Nov) and Nov CPI (10 Dec) are not in the calendar.
  - No release in the chain named them, and I could not date the publication of the BLS annual 2025 schedule.
  - They are listed on bls.gov (2025 lapse revised release dates). If the annual schedule date is found, they can be added with `announced` = that date and `withdrawn` (Oct/Nov payrolls and Oct CPI on the dates BLS cancelled or rescheduled them).
- **Sep CPI withdrawal date:** 2025-10-01 is inferred from the general DoL suspension. PAP named only the jobs report. A stricter choice would be 10 Oct (the BLS reschedule notice).
- **Sep payrolls `announced` (14 Nov):** taken from the PAP 17 Nov week-ahead. I did not see the BLS notice itself.
- **CNB `announced` = 2024-12-19:** a proxy. The CNB page "Dates of the CNB Board's meetings in 2025" exists, but its publication date could not be read (cnb.cz unreachable).
- **MNB `announced` = 2024-12-31:** an upper bound, not the actual publication date.
- **NBR 12 Nov:** the meeting date comes from the HotNews report of the 8 Oct decision, not the NBR site.
- **Data-quality issues in PAP notes:** some notes contain inconsistent figures, and I left those figures out:
  - 10Y UST change on 22 Aug 18:49.
  - 30Y UST direction on 12 Sep 18:10 and 29 Dec 18:09.
  - Dollar-index direction on 30 Jul 21:41.
  - May US CPI m/m.
  - A Bloomberg-consensus line on 29 Oct 20:46 contradicting the decision.
  - 3 Jul payrolls: PAP labels the 144k prior figure "last week"; the item says "previously".
  - 9 Sep BLS benchmark: PAP wrote that the revision cut "wage" growth by 911,000 in the 12 months to March. The item calls it job growth, since the revision is to payroll employment.
- **Intraday levels:** these are marked as such ("as much as", "around 16:30").
