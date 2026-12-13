# core-rates.json: sources, gaps and doubts

Content: 70 states and 78 CPI releases. No items, no calendar entries.

| Country | States (start + 2023 meetings) | CPI releases |
| --- | --- | --- |
| Poland | 12 (1 + 11) | none (out of scope) |
| Euro area | 9 (1 + 8) | 13 |
| United States | 9 (1 + 8) | 13 |
| United Kingdom | 9 (1 + 8) | 13 |
| Czechia | 9 (1 + 8) | 13 |
| Hungary | 13 (1 + 12) | 13 |
| Romania | 9 (1 + 8) | 13 |

Validator: `python3 src/narrative.py validate data/snapshots/_inputs/2023/narrative/core-rates.json` reports 0 errors.

Each country starts with its latest 2022 decision, timed as it was in 2022-H2. Romania's start is 8 Nov 2022 because the NBR had no December meeting. Every 2023 rate-setting meeting up to 28 Dec 2023 has one state, holds included. Non-policy meetings are left out, such as the MNB meeting of 12 Sep 2023 on reserve remuneration.

## Sources

### States

| Bank | Source | Time used (Warsaw) |
| --- | --- | --- |
| NBP | PAP Biznes flash articles on strefainwestorow.pl (nbp.pl returns 403) | article times (14:12 to 16:08) |
| ECB | Monetary policy decision press releases (ecb.mp23MMDD~hash) | 14:15 |
| Fed | FOMC statements (monetary2023MMDDa) and SEP | 20:00; 19:00 +01:00 on 22 Mar and 1 Nov, when US and European clocks differ |
| BoE | Monetary Policy Summary pages, plus the MPR for market-implied paths | 13:00 (12:00 UK) |
| CNB | ČTK articles on ceskenoviny.cz (cnb.cz returned 503 or reset connections) | 14:30, the CNB's usual release time; ČTK stamps are 14:30 to 14:36 |
| MNB | Monetary Council press releases on mnb.hu | 14:00 |
| NBR | Economedia, plus economica.net for 5 Oct; bnr.ro is JS-only and old links redirect | article times (14:00 to 14:11) |

Fed `rate` is the midpoint of the target range. ECB `rate` is the deposit facility rate.

### CPI

| Country | Source | Time used (Warsaw) |
| --- | --- | --- |
| Euro area | Eurostat euro indicators (flash HICP; release PDFs read for core) | 11:00 |
| US | BLS archive releases (read through WebFetch; curl gets 403) | 14:30; 13:30 +01:00 on 14 Mar (US clocks already changed) |
| UK | ONS CPI bulletins (core = CPI excluding energy, food, alcohol and tobacco) | 08:00 (07:00 UK) |
| Czechia | CZSO release pages; release dates read from each page | 09:00 |
| Hungary | KSH first releases for Dec 2022 and Jan 2023; Feb to Nov 2023 from Reuters (Kitco), Portfolio and ING (see gaps) | 08:30 |
| Romania | Economedia article times (insse.ro unreachable) | article times (08:02 to 08:16) |

Checks:
- The euro area starts with the November final HICP of 16 Dec 2022, because Eurostat published no flash in December 2022. The flash series starts on 6 Jan 2023.
- CZSO published no flash CPI estimate in 2023. Its first estimate began with January 2025 data, so the full release is the first release.
- Romanian values keep the decimals Economedia printed: 11.23 for April, one decimal for the other months.

## Calendars behind `next`

Each `next` is the bank's next scheduled meeting. Each 2023 date matches the next state in the file. For meetings in 2024, the table shows when the schedule was published:

| Bank | `next` in last 2023 state | When the schedule was published |
| --- | --- | --- |
| NBP | 2023 dates | published 21 Nov 2022 (infor.pl) |
| NBP | 9 Jan 2024 (8-9 Jan meeting) | 2024 schedule published by 16 Nov 2023 (infor.pl); Interia confirms the 9 Jan decision |
| ECB | 25 Jan 2024 | in the ECB release of 15 Sep 2023 (ecb.pr230915) |
| Fed | 31 Jan 2024 | released 23 Jun 2023 (monetary20230623a) |
| BoE | 1 Feb 2024 | provisional 2024 dates published 15 Dec 2022 |
| CNB | 8 Feb 2024 | a CNB news page lists the 2024 dates; its publication date is unverified (cnb.cz down) |
| MNB | 30 Jan 2024 | listed on the MNB meeting-schedule pages; publication date unverified |
| NBR | 12 Jan 2024 | stated in the NBR communiqué of 8 Nov 2023 |

Each NBR `next` was read from the previous communiqué as quoted in Romanian media: 9 Feb, 4 Apr, 10 May, 5 Jul, 7 Aug, 5 Oct, 8 Nov, 12 Jan 2024.

## Assumptions and doubts

- **Hungary, rate recorded:**
  - Until 26 Sep 2023 the state records the 1-day deposit quick-tender rate (18% until 23 May), which set market rates. The base rate was 13%, which 2022-H2 recorded for 20 Dec 2022.
  - The 18% is not printed in the MNB releases of Dec, Jan or Feb. It rests on two sources: Portfolio (20 Dec 2022, 14:00), which gives the effective overnight deposit rate as 18%; and the MNB release of 23 May 2023, which cuts the rate "from 18 to 17 percent" (from 1 Mar optional reserves earned the quick-tender rate).
  - From 26 Sep the corridor was unified, so the state records the base rate (13.00 effective from 27 Sep). The `bank` field says which rate each state records.
  - 25 Apr 2023 kept the effective rate at 18% but cut the overnight lending rate to 20.50%. This is in the stance.
- **NBP stance timing:** The NBP communiqué comes out at about 16:00 to 16:30, after the PAP flash. So each stance uses only the flash and guidance already public, not the communiqué text.
- **NBP 4 Oct 2023:** timed at 15:16, the strefainwestorow article time. The flash-article URL guesses for October and December returned 404, so the "artykuly" pieces (15:16 and 14:38) are used.
- **CNB 2 Feb 2023:** the ČTK story found is stamped 17:38, and Reuters reported at 14:41 CET. 14:30, the CNB release time, is used.
- **CNB and MNB dates for early 2023:** 2022-H2 marked "2 Feb 2023" (CNB) and "24 Jan 2023" (MNB) as unverified. Both meetings did take place on those dates. When the calendars were published is not verified.
- **Pricing:** filled only where a dated source gives market pricing:
  - the Fed and BoE starting states (kept from 2022-H2);
  - the BoE May, June, August and November states, from the market-implied paths in the MPR and Monetary Policy Summary.
  - All other states leave pricing as "".
- **Hindsight:** stances use only what was known at the decision. No "last hike", "turned out" or similar wording. "Peak" appears only in market-implied paths quoted as of each date.

## Gaps

- **KSH 2023 pages:** the KSH pages for Feb to Nov 2023 now return 404 (the en/first-releases/far/efarYYMM path). Search engines still index them, but they could not be read. For those months the headline and core values and release dates come from:
  - Reuters via Kitco: Feb, Mar, Apr;
  - Portfolio: May to Sep and Nov, with article times from 08:30 to 10:17;
  - ING: Oct (headline 9.9 is also in Portfolio, 10 Nov 09:20).
  - All sources are dated the KSH release day. The 08:30 time is the usual KSH release time and is not confirmed for each month.
- **Romanian times:** official INS release times could not be checked (insse.ro unreachable). The Economedia stamps fall 2 to 16 minutes after 08:00 Warsaw (09:00 Bucharest), the usual INS time. They are used, as in 2022-H2.
- **CZ and RO core:** not given in `m`, as in 2022-H2. The CZSO pages and the Economedia reports used here give the headline rate.
- **CNB communiqué:** not read directly, because cnb.cz was down. Vote splits and guidance come from ČTK.
- **No calendar entries:** CPI release dates for the 2023 file were not added as calendar events, because the task did not ask for them.

## Unreachable sites

cnb.cz, nbp.pl (403), bnr.ro (JS-only), insse.ro, ksh.hu pages for Feb to Nov 2023 (404), web.archive.org (no connection).
