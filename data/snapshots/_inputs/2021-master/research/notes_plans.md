# Notes: MoF supply plans and 2021 calendars

## Sources used
- gov.pl/web/finanse/komunikaty-dlug (list pages 31-38 show Dec 2020 to Dec 2021). Saved HTML: dl/kd/, articles: dl/art/, PDFs: dl/pdf/
- gov.pl/web/finanse/informacja-miesieczna-archiwalne: monthly "Plan finansowania potrzeb pożyczkowych budżetu państwa i jego uwarunkowania" PDFs, 2020-12 to 2022-01 (dl/im/)
- Time evidence: PAP Biznes items republished on strefainwestorow.pl (with timestamps); PAP and ISBnews items on forsal.pl
- Fed press release of 2 Jul 2020; BoE news of 17 Sep 2020; CNB news of 10 Dec 2020; MNB 2021 meetings page; SIFMA US holiday archive

## Key findings
- Annual calendar 2021 (published 31.12.2020) lists 23 bond auction dates. Each date is "sale OR switch"; the split was fixed only in the monthly plans.
- Q1 plan: 4-5 sale auctions, PLN 25-35bn. Q2: 3-5, PLN 20-35bn. Q3: 1-2, PLN 4-13bn. Q4: no sales, 5 switches.
- Monthly plans are published on the last business day of the prior month. Sale ranges are in supply_plans.json.
- From August 2021 every auction was a switch (Jul 23 was the last sale). The 5 Aug calendar date was not used.

## Timing caveats
- gov.pl shows a date only. PDF CreationDate is usually 0-3 days before the publication date (draft creation), so it is not the publication time.
- The Aug, Sep and Oct 2021 Informacja PDFs were re-generated on 2021-11-19, so their CreationDate cannot be used.
- Times marked "(latest)" are news timestamps, so the MoF release came at or before that time.
- Practice: the monthly supply plan, with the deputy minister's comment on the % of needs financed, comes out on the last business day of the month, mostly in the afternoon. The monthly Informacja PDF comes out around business day 5 of the month.

## Gaps
- No exact times for most monthly and quarterly releases. A PAP Biznes archive search was not feasible: web.archive.org is blocked from this sandbox, bankier.pl returns 403, and nbp.pl is blocked by Incapsula.
- Per-auction announcements (final offer published 2 days before each auction, e.g. switch offer 21.10.2021) were not collected.
- First publication dates of the Sep and Oct 2021 Informacja are not established.
- No official schedule-publication date found for the ECB 2021 calendar or the MNB 2021 schedule.
- The CNB schedule body was not readable. The dates come from 2021 Board-decision records.
- NBP inflation-report publication dates were only partly verified (projection March, July, November; March projection published 8 Mar 2021).
- The PL GPW, Eurex and CZ/DE holidays are standard calendars and were not checked against 2021 exchange resolutions.
