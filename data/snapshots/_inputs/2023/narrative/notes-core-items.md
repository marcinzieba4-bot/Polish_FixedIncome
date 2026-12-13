# core-items.json: sources, gaps and doubts

Content: 275 `core_market` items and 90 calendar entries.
- Items: 7 late-December 2022 items marked `"context": true`, then 268 items from 2 Jan to 28 Dec 2023, with at least 3 in every week.
- Calendar: 52 CB entries and 38 Data entries.

Validator: `python3 src/narrative.py validate data/snapshots/_inputs/2023/narrative/core-items.json` reports 0 errors (items: 275; calendar events: 90).

## Items by month

| Month | Items |
| --- | --- |
| Dec 2022 (context) | 7 |
| Jan | 23 |
| Feb | 20 |
| Mar | 25 |
| Apr | 20 |
| May | 26 |
| Jun | 27 |
| Jul | 19 |
| Aug | 24 |
| Sep | 21 |
| Oct | 21 |
| Nov | 22 |
| Dec (to 28 Dec) | 20 |

## Sources

| Source | Items | Time used (Warsaw) |
| --- | --- | --- |
| PAP Biznes on strefainwestorow.pl: European close wraps (~18:00), Wall Street wraps (~22:00), intraday wraps, FX/FI notes | 211 | The article timestamp shown on the page. This is usually later than the event, so the timing errs on the safe side. |
| Federal Reserve statements and SEP tables | 12 | 20:00; 19:00 on 22 Mar and 1 Nov, when the US and Europe were on different clock-change dates |
| MNB press releases (mnb.hu) | 12 | 14:00, the usual release time. The pages show no time. |
| BoE Monetary Policy Summary pages | 9 | 13:00 |
| ECB monetary policy decisions | 9 | 14:15 |
| ČTK (ceskenoviny.cz) for the CNB | 8 | The local time shown on the page: 14:30-14:36, except 17:38 for 2 Feb, the earliest story found for that day |
| Economedia for the NBR | 6 | `datePublished`, which is in UTC, converted to Warsaw time. The "Publicat" times on the page are Romanian time, one hour ahead. |
| Eurostat euro indicators (headline flash HICP) | 4 | 11:00 |
| BLS releases | 3 | 14:30; 13:30 on 14 Mar and 3 Nov |
| FINMA | 1 | `time_unknown` (19 Mar UBS/Credit Suisse) |

- Two PAP articles were downloaded separately because they were not in the bulk article set:
  - Biden signs the debt-limit bill, 4 Jun 13:55
  - Moody's cuts the US outlook, 12 Nov 15:16
- An automated check confirmed two things for every PAP item:
  - each number in the text appears in the cited article body, allowing for rounding;
  - `published` equals the article's date and time.
- Every ECB, Fed, BoE and MNB decision was checked against the official page: rates, votes and the SEP medians.

## Calendar

| Entries | Source and `announced` date |
| --- | --- |
| Fed, 8 | FOMC 2023 schedule, 24 Jun 2022 (Fed press release) |
| ECB, 8 | ECB 2023 meeting calendars, 18 Jul 2022 |
| BoE, 8 | Provisional 2023 MPC dates, 16 Dec 2021. No date was moved. |
| CNB, 8 | 21 Dec 2022, a proxy (see below). Every date was confirmed by ČTK decision stories. |
| MNB, 12 | 8 Dec 2022, an upper bound (see below) |
| NBR, 8 | The previous meeting's communiqué or coverage: 8 Nov 2022 (Digi24); 10 Jan, 9 Feb, 4 Apr, 10 May (Economedia); 5 Oct (bnr.ro). Two dates are proxies (see below). |
| US CPI, 13 (Jan 2023 to Jan 2024) | The "next release" date in the previous BLS CPI release |
| US payrolls, 13 (Jan 2023 to Jan 2024) | The "next release" date in the previous BLS Employment Situation release |
| Euro-area flash HICP, 12 (6 Jan to 30 Nov) | Eurostat news of 3 Jan 2023 announcing the 2023 release calendar |

No 2023 meeting or release date was rescheduled, so there are no `withdrawn` entries.

## Assumptions and unverified announcement dates

All of these are proxies at or after the true publication date, so they cannot cause lookahead.
- **CNB `announced` = 21 Dec 2022**, the last 2022 board meeting. cnb.cz ("Dates of the CNB Board's meetings in 2023") returned 503 or timed out with curl and WebFetch.
- **MNB `announced` = 8 Dec 2022.** In the MNB 2022 press list, the schedule release sits after the 24 Nov 2022 financial stability report and before the November underlying-inflation release of about 8 Dec. The exact day is unverified.
- **NBR, two proxies.** The 7 Aug meeting uses `announced` = 5 Jul and the 5 Oct meeting uses `announced` = 7 Aug, each the previous meeting date. The 5 Jul and 7 Aug communiqués were not read. The 10 May and 5 Jul dates are verified: each appears in the previous communiqué as quoted by Economedia.
- **Eurostat:** 3 Jan 2023 is the earliest dated notice of the 2023 calendar found. An earlier publication is possible.
- **BLS "next release" dates:** verified in the 13 Dec 2022 CPI and 2 Dec 2022 Employment Situation releases and assumed for the later ones. bls.gov refuses curl with 403.
- **Euro-area December 2023 flash HICP (5 Jan 2024):** not added. The date of Eurostat's 2024 calendar notice is unknown.
- **MNB decision time:** 14:00 is assumed. The releases on mnb.hu show no time.

## Gaps (left out because no dated source with numbers was found)

- Yellen's 19 Jan letter that the debt limit had been reached. It is absent from the PAP articles downloaded.
- Saudi Arabia's extra voluntary oil cut of 4 Jun. PAP gave no figures that day. The 5 Sep extension is itemised.
- The details of the BoJ's yield-curve-control changes on 28 Jul and 31 Oct. PAP gave only "loosened YCC" (28 Jul) and the rate and forecast (31 Oct). The BoJ meeting of 19 Dec is not itemised.
- Euro-area core HICP from the July flash onward. The Eurostat pages that could be read show the headline only.
- 14 Sep Bund and UST closes. The PAP European close for that day was not in the download set, so only the ECB decision is itemised.
- CNB votes for 3 Aug, 27 Sep and 2 Nov. The ČTK leads give no vote split.
- MNB quick-deposit tender levels for 23 May to 29 Aug. The MNB releases give only "-100bp", so no level is stated.

## Timing caveats (published later than the event; safe)

- FINMA/UBS-Credit Suisse, 19 Mar: no time found, so 23:59 with `time_unknown` is used.
- Fitch rating watch negative on the US, 24 May (US time): PAP, 25 May 08:25.
- Fitch downgrade of the US to AA+, 1 Aug: PAP, 23:48.
- Moody's cut of the US outlook to negative, Friday 10 Nov late evening: PAP, 12 Nov 15:16.
- Weekend news (debt-limit deal, bill signing, shutdown averted): the first PAP article found after the event is used (29 May 09:40; 4 Jun 13:55; 2 Oct 06:16).
- 10Y UST above 5% on 23 Oct: PAP, 14:40, which says "on Monday". The intraday time is unknown.

## Doubts

- **PAP error, US October CPI (14 Nov).** The 14:56 PAP article printed September's figures (3.7% y/y, +0.4% m/m, "above expectations"). The item uses the 18:06 and 22:09 wraps instead (3.2% y/y, 0.0% m/m, core 4.0%).
- **PAP FX note of 23 Aug, 15:13.** It gave the Bund at +8.3bp to 2.616%, which contradicts the wraps (14:42: -9bp to 2.56%; 18:07: -13bp to 2.52%). The 18:07 wrap was used.
- **Odd units in late-December wraps.** The 21 to 29 Dec wraps print yield changes such as "0,056 pb". Only the levels are used for 27 and 28 Dec.
- **"Highest since October" on 17 Aug** is rendered as October 2022.
- **ČTK metadata, 21 Dec.** The `datePublished` meta shows +02:00. The visible "21.12.2023, 14:35" is local winter time, so 14:35+01:00 is used.
- **Rounding:** Stoxx 600 -12.76% in 2022 is given as 12.8%; 86.8% odds as "about 87%"; Brent +3.79% as 3.8%.
- **Fed SEP items** cite the projection table page, released with the statement at 14:00 ET.

## Unreachable or refused sites

- cnb.cz: 503 / timeout
- bnr.ro and bnro.ro: redirect to the home page
- bls.gov by curl: 403
- financialintelligence.ro: 403
- romania-insider.com: 429

Downloads were saved under the scratchpad (`research2023/core-items-2023/`) and read only as data.

The one user memory note seen is about git pushes and did not apply here.
