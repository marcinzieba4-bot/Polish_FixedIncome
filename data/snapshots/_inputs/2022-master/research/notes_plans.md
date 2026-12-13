# Notes: MoF supply plans, 2022 calendar and financing progress (H1 2022)

## Sources used
- gov.pl/web/finanse/komunikaty-dlug (list pages 27-33 as of Dec 2026 cover Oct 2021 to Nov 2022). The articles were saved with their PDF attachments and HTTP headers.
- gov.pl/web/finanse/informacja-miesieczna-archiwalne: the monthly "Plan finansowania potrzeb pożyczkowych budżetu państwa i jego uwarunkowania" PDFs for 2021-11, 2021-12 and 2022-01 to 2022-07.
- Time evidence comes from three places:
  - PAP Biznes items and evening digests on strefainwestorow.pl, which carry exact timestamps.
  - ISBnews items on inwestycje.pl. Their JSON-LD datePublished is in UTC and was converted to Warsaw time.
  - prawo.pl and bank.pl, for budget-act dates.
- Budget: Sejm print 1624 (the 2022 draft budget justification) and Sejm print 2653. Print 2653 is the 2023 draft, published later. It was used only to read the borrowing-needs figures of the 2022 budget act.
- Build script: scratchpad agents/plans22/build.py. Downloads: scratchpad dl/plans22/.

## Key findings
- The 2022 calendar was published on 31.12.2021 and lists 23 bond auction dates (see the JSON). Each date is "sale or switch". All 12 H1 dates were used:
  - Jan-Mar and May-Jun: the first date was a switch and the second a sale.
  - April: two sales and no switch.
  - No T-bill auctions were planned in any month from Jan to Jul 2022. T-bills did not return in H1 2022. The quarterly plans only say that bills "may" be used to manage the liquidity reserve.
- Quarterly plans:
  - Q1 (31.12.2021): 3-4 sales, PLN 16-26bn; 2-3 switches.
  - Q2 (31.03.2022): 4-5 sales, PLN 20-35bn; 1-2 switches; buyback of 2022 and 2023 lines.
  - Q3 (30.06.2022): 2-3 sales, PLN 14-25bn; 2-3 switches.
- Monthly sale ranges (PLN bn):
  - Jan 27: 3-6
  - Feb 24: 3-6
  - Mar 24: 3-7
  - Apr 12: 2-4
  - Apr 21: 3-8
  - May 26: 3-7
  - Jun 23: 3-7
  - Jul 28: 4-9
- Offer-list changes:
  - WZ1127 replaced WZ1126 from the March plan.
  - PS1024 replaced OK0724 in the July plan.
  - Buyback lists by month are in the JSON. PS0123 was added in February, OK0423 in May, and WZ0124 and WZ0524 in July.
- Financing progress of 2022 gross needs:
  - 2021: ~8% (31 Oct comment) and ~9% (30 Nov).
  - 31 Dec 2021: "at least 40%" prefinanced.
  - 10 Jan 2022: ~46% at end-2021.
  - 2022 monthly: ~51% (31 Jan), ~55% (28 Feb), ~61% (31 Mar), ~66% (29 Apr), ~75% (31 May, Skuza), ~76% (7 Jun Informacja) and ~84% (30 Jun).
- 2022 budget act borrowing needs: net PLN 58.24bn and gross PLN 221.95bn. The draft had net 59.26bn and gross 222.98bn.
  - The Sejm passed the act on 17.12.2021. The President's signature was reported on 2.2.2022.
  - The debt strategy for 2022-2025 was adopted on 28.09.2021.
  - No revision of 2022 borrowing needs was found among items published by 30.06.2022.

## Timing caveats
- gov.pl shows dates only. The PDF CreationDate and the attachment HTTP Last-Modified mark when a file was created or uploaded. They are lower bounds and not the publication time. The February plan PDF, for example, was uploaded on Saturday 29.01 at 21:35, but the plan was published on Monday 31.01 (ISBnews 15:10).
- Times marked "(latest)" are news timestamps: the MoF release came at or before that time. Times marked "(earliest; upload)" mean that only the upload time is known.
- The usual pattern: the monthly plan and the Skuza comment come out on the last business day of the month, around 12:00-16:40. The Informacja comes out on business days 4-7 of the month.
- Web searches return a cancelled "11 March" switch auction (MoF, 160bn buffer). That is the March 2026 episode. The 11.03.2022 switch took place. Do not use it for 2022.

## Gaps
- No timed news item was found for:
  - the 2022 annual calendar (released with the Q1 plan; PAP 12:03 CET);
  - the July 2022 plan (released with the Q3 plan; PAP 15:08 CEST);
  - the Skuza ~61% (31 Mar) and ~75% (31 May) statements.
- The first publication dates of the February, March and May 2022 Informacja are taken from upload times only.
- bankier.pl returns 403, so no copies could be read there. web.archive.org was not used.
- Per-auction final offers, published 2 days before each auction, were not collected here. One exception is the 10 Jun switch offer, noted in the June entry.
