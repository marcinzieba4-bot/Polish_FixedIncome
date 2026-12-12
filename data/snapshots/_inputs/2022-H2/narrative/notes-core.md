# core.json: sources, gaps and doubts

Content: 48 states, 48 CPI releases, 104 `core_market` items (1 from 30 Jun, then 13-20 per month from July to December) and 70 calendar entries (29 CB, 41 Data).

Validator result: `python3 data/snapshots/_inputs/2022-H2/tools/narrative.py validate .../core.json` reports 0 errors.

`preview` runs cleanly on 1 Jul, 29 Sep and 16 Dec.

## Sources

### States

| Bank | Source | Time used (Warsaw) |
| --- | --- | --- |
| ECB | Monetary policy decision press releases | 13:45 until June; 14:15 from 21 Jul (ECB release of 27 Jun 2022) |
| Fed | FOMC statements and SEP | 20:00; 19:00 CET on 2 Nov and 20:00 CET on 14 Dec |
| BoE | Monetary Policy Summary pages | 13:00 |
| MNB | Press releases on mnb.hu | see assumptions |
| NBP | PAP Biznes articles on strefainwestorow.pl | article times |
| CNB | ČTK (ceskenoviny.cz) and e15; cnb.cz did not respond (timeout / 503) | see assumptions |
| NBR | Economedia "BREAKING" articles; bnr.ro content would not load | article times |

Intermediate states:
- Fed:
  - Powell at Jackson Hole, 26 Aug, 16:00 (time confirmed by PAP, 26 Aug 14:19)
  - Powell at Brookings, 30 Nov, 1:30 pm EST = 19:30 CET
- BoE:
  - 9 Sep: decision postponed. Time unknown, so 23:59 is used.
  - 28 Sep: gilt purchases. Time is 12:15, the CNBC timestamp of 6:15 am EDT. This is the earliest dated report found; the official BoE page shows no time.
- NBP: Glapiński on 29 Aug, 6 Oct and 8 Dec.
- MNB: emergency measures on 14 Oct, timed 10:04 from Portfolio. The MNB release says the decision was taken on 13 Oct and took effect at 8:45.

### CPI

| Country | Source | Release time (Warsaw) |
| --- | --- | --- |
| Euro area | Eurostat euro indicators | 11:00 |
| US | BLS archive releases (read via WebFetch; curl gets 403) | 14:30 |
| UK | ONS bulletins | see assumptions |
| Czechia | CZSO | see assumptions |
| Hungary | KSH efarYYMM releases | see assumptions |
| Romania | Economedia article times (insse.ro unreachable) | article times |

### Items

- Mostly PAP Biznes market wraps on strefainwestorow.pl, timed by the article timestamp. This is usually later than the event, so the timing errs on the safe side.
- Some items come from official pages, timed at the official release time:
  - ECB decisions
  - FOMC statements and minutes (20:00)
  - Powell speeches
  - BoE decisions
- Others:
  - CNBC (28 Sep BoE operation)
  - Euronews (Bailey, 11 Oct 19:35 CEST)
- Daily PAP "Rentowności obligacji wybranych państw" tables are used for big moves in Bunds, gilts and USTs. Those items quote "vs the previous reading" because the table does not say which session each column covers.

### Calendar

| Entries | Source; `announced` date |
| --- | --- |
| ECB | 2022 schedule, updated 24 Sep 2021 |
| Fed | 2022 schedule, released 4 Jun 2021 |
| BoE | 2022 dates, published 23 Sep 2021. The 15 Sep meeting is marked withdrawn on 9 Sep, and a new 22 Sep entry is announced on 9 Sep. |
| NBR | Each meeting date is taken from the previous decision's communiqué or coverage (10 May, 6 Jul, 5 Aug, 5 Oct, 8 Nov). |
| CPI | Each release's "next release" date: Eurostat, BLS, ONS, CZSO, KSH. |

## Assumptions (times not printed on the source page)

- ONS 07:00 UK (08:00 Warsaw); CZSO 09:00; KSH 08:30. These are the usual release times.
  - For the 11 Oct KSH release, Portfolio reported the figure at 09:00. 08:30 was kept.
- MNB rate decisions: 14:00.
  - The 12 Jul meeting is 13:00 per Portfolio.
  - The 7 Jul 1W deposit hike is 15:25 per Portfolio.
- CNB decisions: 14:30.
  - ČTK timestamps were 14:32-14:34.
  - The 3 Nov ČTK story is stamped 14:03, which looks too early. 14:30 was kept.
- BoE gilt operation of 10 Oct: no time found, so the item uses 23:59 with `time_unknown`.

## Unverified calendar announcement dates

These use a late proxy date, which cannot cause lookahead:
- **CNB 2022 meeting dates:** `announced` = 22 Jun 2022. The schedule page on cnb.cz was down.
- **MNB 2022 meeting dates:** `announced` = 28 Jun 2022. The schedule page has no date.

Publication dates are also unverified for some 2023 dates used in the `next` field of December states:
- CNB 2 Feb 2023
- MNB 24 Jan 2023

These 2023 dates are verified:
- ECB 2 Feb 2023 (ECB release, 18 Jul 2022)
- Fed 1 Feb 2023 (Fed release, 24 Jun 2022)
- BoE 2 Feb 2023 (provisional, 16 Dec 2021)
- NBR 10 Jan 2023 (Digi24, 8 Nov 2022)
- NBP 4 Jan 2023 (money.pl, 21 Nov 2022)

## Gaps (left out because no dated source with numbers could be reached)

- July:
  - Draghi resignation and Italian spreads
  - Nord Stream 1 restart at ~40% on 21 Jul
  - EU deal on a 15% gas-demand cut, 26 Jul (consilium.europa.eu shows a browser check)
- August: Ofgem price cap, 26 Aug (the page has moved)
- September:
  - G7 oil price cap, 2 Sep
  - UK Energy Price Guarantee, 8 Sep
  - Details of the 23 Sep mini-budget (GBP 45bn tax cuts); only market moves are itemised
  - IMF statement on UK policy, 27 Sep
  - Germany's EUR 200bn energy shield, 29 Sep
- October: BoE adding index-linked gilts, 11 Oct
- December: EU gas price cap, 19 Dec
- Romanian CPI calendar entries: INS release dates could not be verified, so none were added.
- Romanian CPI values have one or two decimals as reported by Economedia; INS was not reachable.
- `pricing` is filled only where a dated source gave market pricing:
  - BoE MPC minutes (16 Jun, 3 Nov, 15 Dec)
  - CNB: CBA's Seidler (4 Aug)
  - Fed: fed funds futures peak 4.88% in May 2023 (PAP, 13 Dec)
  - All others are "".

## Doubts

- The 30 Jun facts snapshot gives the next CNB meeting as "3 Aug 2022". The actual meeting was 4 Aug, which core.json uses.
- Possible PAP errors, worked around:
  - 28 Nov: PAP says an ECB decision is due "this week". This is wrong and was not used.
  - 13 Dec: PAP gives US CPI m/m consensus as 0.6%. This looks like a typo and was left out.
- PAP's statement that US 10Y and Bund yields were "-24bp" and "-21bp" on 3 Oct is used as printed.
- The MNB 14 Oct state uses the Portfolio rates: O/N collateralised lending 25%, quick deposit tender 18%.

## Unreachable or refused sites

- cnb.cz: timeout / 503
- insse.ro
- bnr.ro: content does not load
- consilium.europa.eu: browser check
- bls.gov by curl: 403; WebFetch worked
- reuters.com
- web.archive.org

No user memory was used.
