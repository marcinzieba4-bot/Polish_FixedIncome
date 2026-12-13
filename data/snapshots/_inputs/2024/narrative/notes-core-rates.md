# core-rates.json: sources, gaps and doubts

Content: 70 states and 79 CPI releases. No items, no calendar entries.

| Country | States (start + 2024 meetings) | CPI releases (Dec 2023 to Dec 2024) |
| --- | --- | --- |
| Poland | 12 (1 + 11) | none (out of scope) |
| Euro area | 9 (1 + 8) | 14 |
| United States | 9 (1 + 8) | 13 |
| United Kingdom | 9 (1 + 8) | 13 |
| Czechia | 9 (1 + 8) | 13 |
| Hungary | 13 (1 + 12) | 13 |
| Romania | 9 (1 + 8) | 13 |

Validator: `python3 src/narrative.py validate data/snapshots/_inputs/2024/narrative/core-rates.json` reports 0 errors.

Each country's start state is copied unchanged from the latest 2023 state in `2023/narrative/core.json`. Romania's start is 8 Nov 2023 because the NBR held no December meeting. I checked each start state's `next` against the bank's 2024 calendar, and all seven match. After the start state, every 2024 rate-setting meeting up to 29 Dec 2024 has one state, holds included.

The December 2023 CPI rows for the US, UK, Czechia, Hungary and Romania repeat rows that are already in the 2023 file, as the task's "from December 2023" range requires. The Euro-area row for December 2023 is new: it is the Nov final of 19 Dec 2023.

## Sources

### States

| Bank | Source | Time used (Warsaw) |
| --- | --- | --- |
| NBP | PAP Biznes flash articles on strefainwestorow.pl | article times (14:03 to 15:38) |
| ECB | ECB monetary policy decision press releases | 14:15 |
| Fed | FOMC statements on federalreserve.gov; SEP tables for median dots | 20:00, except 20 Mar at 19:00+01:00 (US already on DST) |
| BoE | Monetary Policy Summary pages; Monetary Policy Report (MPR) for market-implied paths | 13:00 |
| CNB | ČTK articles on ceskenoviny.cz (cnb.cz unreachable) | 14:30, the CNB's standard announcement time; cnb.cz URL epochs confirm 14:30 for 8 Feb and 20 Mar |
| MNB | MNB English press releases | 14:00 |
| NBR | Economedia articles quoting the NBR communiqué (bnr.ro loads by JavaScript); economica.net for 13 Feb | Economedia `article:published_time` (UTC) converted to Warsaw time, 14:00 to 14:17 |

- **NBP:** stances use guidance from Glapiński's press conference after the previous meeting (8 Feb, 10 May, 4 Jul, 5 Sep, 3 Oct, 7 Nov). The press conference for the current decision takes place the following day, after `published`. The communiqué comes out at 16:00, after the flash, so I did not use its text either.
- **Fed:** `rate` is the midpoint of the target range.
- **BoE:** `pricing` is filled only in MPR months (Feb, May, Aug, Nov). It gives the market-implied path that conditions the MPR projections, with the forward-curve cut-off date where the MPR states one.
- **CNB:** ČTK `datePublished` stamps carry a wrong +02:00 offset in winter, so I did not use them. The 1 Aug ČTK article is stamped 17:39, a later update, but the decision itself came out at 14:30.

### CPI

| Country | Source | Time used (Warsaw) |
| --- | --- | --- |
| Euro area | Eurostat euro indicators (flash HICP; Nov final on 19 Dec 2023 and 18 Dec 2024, because Eurostat publishes no flash in December) | 11:00 |
| United States | BLS CPI news releases (archive URLs) | 14:30 (8:30 ET); 12 Mar at 13:30+01:00 (US already on DST) |
| United Kingdom | ONS consumer price inflation bulletins; core = CPI excluding energy, food, alcohol and tobacco | 08:00 |
| Czechia | CZSO first release (English page) | 09:00 |
| Hungary | KSH first releases (efarYYMM); Portfolio for Nov and Dec 2023 | 08:30 (assumed, see below) |
| Romania | INS figure as quoted by Economedia | Economedia article stamp |

- **Czechia:** the CZSO published no preliminary CPI estimate in 2024. Its first preliminary estimate covers January 2025 data.
- **Romania:** `v` is the INS one-decimal headline in every row. In 2023 some rows kept Economedia's two-decimal figures. Jul 2024 is 5.4; the article also gives 5.42.

## Calendars behind `next`

- **NBP:** the 2024 schedule was public by 16 Nov 2023 (infor.pl). The `next` of 16 Jan 2025 (15-16 Jan meeting) on the 4 Dec state comes from the 2025 schedule, but I could not verify when that schedule was published.
- **ECB:** the 2025 meeting calendar was public by 19 Jul 2024. The ECB press release of that date says its operational calendars take the Governing Council meetings into account. The next meeting after 12 Dec is 30 Jan 2025.
- **Fed:** the 2025 schedule was released 9 Aug 2024. The next meeting after 18 Dec is 29 Jan 2025.
- **BoE:** the 2024 dates were confirmed 21 Sep 2023. Provisional 2025 dates were published 14 Dec 2023 and confirmed 19 Sep 2024. The next meeting after 19 Dec is 6 Feb 2025.
- **CNB:** the dates follow the CNB schedule. The 6 Feb 2025 meeting is confirmed by ČTK 2628725 (6 Feb 2025). I could not verify when the CNB published its 2024 and 2025 schedules.
- **MNB:** the schedule pages for 2024 and 2025 match the meeting dates used, with 28 Jan 2025 as the first 2025 meeting. I could not verify when either page was published.
- **NBR:** each `next` is taken from the communiqué as quoted on the day ("următoarea ședință ... va avea loc în data de ..."). The 7 Aug `next` is confirmed by Agerpres and Spotmedia.

## Assumptions and doubts

- **NBR 13 Feb 2024:** the communiqué, as quoted by economica.net (15:32 EET), gives the next meeting as 5 Apr 2024, and the state uses that date. The meeting took place on 4 Apr 2024 instead. I found no notice of the change. Search snippets from capital.ro and TVR Info also say 5 Apr, but I could not open those pages (403). The state's `published` time (14:06) is taken from the earlier Economedia flash.
- **KSH 08:30:** the KSH release pages show no release time. I assumed 08:30, as in the 2023 file. The Portfolio article for Dec 2023 data is stamped 09:05.
- **Romanian CPI times:** these are Economedia article times, not the INS release time. Most fall between 08:01 and 08:26. For Oct and Nov data (12 Nov 09:06, 11 Dec 09:12) the stamps are about an hour later, perhaps because the articles came out after the release. INS's exact release time is unverified.
- **Stances:** stances are short paraphrases of the statement or guidance. They are not quotes, except for phrases in single quotes.

## Gaps

- The KSH page for Dec 2023 data (efar2312) returned 404. That row uses the Portfolio article instead (5.5%, core 7.6%).
- The publication dates of the CNB, MNB and NBP 2025 calendars are unverified (see above).
- `pricing` is empty for every bank except the BoE in MPR months. I found no dated market-pricing figure for the other banks that I could verify.

## Unreachable sites

- cnb.cz could not be reached (timeouts and 503), so I used ČTK instead.
- bnr.ro loads its content by JavaScript, so I used Economedia, economica.net, Agerpres and Spotmedia instead.
- capital.ro and tvrinfo.ro returned 403, so I had only search snippets from them.
- KSH and BLS refuse curl, so I read them through a web fetcher.
- Eurostat throttled requests (429) once and worked on retry.
