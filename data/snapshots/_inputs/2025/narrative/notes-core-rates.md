# core-rates.json (2025): sources, gaps and doubts

Content: 70 states and 89 CPI releases. No items, no calendar entries.

| Country | States (start + 2025 meetings) | CPI releases (Dec 2024 to 29 Dec 2025) |
| --- | --- | --- |
| Poland | 12 (1 + 11) | none (out of scope) |
| Euro area | 9 (1 + 8) | 14 (13 flashes + Nov final on 18 Dec 2024 and 17 Dec 2025) |
| United States | 9 (1 + 8) | 12 (no October 2025 CPI was published) |
| United Kingdom | 9 (1 + 8) | 13 |
| Czechia | 9 (1 + 8) | 24 (13 final releases + 11 flash estimates) |
| Hungary | 13 (1 + 12) | 13 |
| Romania | 9 (1 + 8) | 13 |

Validator: `python3 src/narrative.py validate data/snapshots/_inputs/2025/narrative/core-rates.json` reports 0 errors.

Each country's start state is copied unchanged from the latest 2024 state in `2024/narrative/core.json`. Romania's
start is 8 Nov 2024 because the NBR held no December 2024 meeting. Every start state's `next` matches the first 2025
meeting (NBP 16 Jan, ECB 30 Jan, Fed 29 Jan, BoE 6 Feb, CNB 6 Feb, MNB 28 Jan, NBR 15 Jan). After the start state,
every 2025 rate-setting meeting up to 29 Dec 2025 has one state, holds included. The NBR held no meeting after
12 Nov 2025 (its communiqué gives 19 Jan 2026 as the next one).

The December 2024 CPI rows repeat the rows already in the 2024 file, as the "from December 2024" range requires.

## Sources

### States

| Bank | Source | Time used (Warsaw) |
| --- | --- | --- |
| NBP | PAP Biznes flashes reposted on strefainwestorow.pl (`/wiadomosci/YYYYMMDD/...`); 7 May from a strefainwestorow article | page times, 13:34 to 15:55 |
| ECB | ECB monetary policy decision press releases | 14:15 |
| Fed | FOMC statements on federalreserve.gov; SEP tables for median dots | 20:00, except 19 Mar and 29 Oct at 19:00+01:00 (US already/still on DST, Europe not) |
| BoE | Monetary Policy Summary and minutes pages | 13:00 |
| CNB | ČTK (ceskenoviny.cz), ekonomickydenik.cz (26 Mar) and ČT24 (7 May); cnb.cz unreachable | 14:30, the CNB's announcement time |
| MNB | MNB English press releases on the Monetary Council meeting | 14:00 |
| NBR | Economedia articles quoting the NBR communiqué (bnr.ro loads by JavaScript) | Economedia `article:published_time` (UTC) converted to Warsaw, 14:02 to 14:37 |

- **NBP:** each stance is the guidance from Glapiński's press conference after the previous meeting (5 Dec 2024,
  17 Jan, 6 Feb, 13 Mar, 3 Apr, 8 May, 5 Jun, 3 Jul, 4 Sep, 9 Oct, 6 Nov). The press conference for the current
  decision comes the day after `published`, and the communiqué comes after the flash, so neither is used. Decision
  days are the day before the effective dates in `2025/policy.json`. No August meeting was held.
- **Fed:** `rate` is the midpoint of the target range. Dissents are taken from the statements: 19 Mar Waller (against
  the QT change); 30 Jul Bowman and Waller (for -25bp); 17 Sep Miran (-50bp); 29 Oct Miran (-50bp) and Schmid (hold);
  10 Dec Miran (-50bp), Goolsbee and Schmid (hold). The 29 Oct statement announces the end of balance-sheet runoff on
  1 Dec.
- **BoE:** the minutes are published with the decision at 13:00. `pricing` is filled from the minutes' paragraphs on
  market pricing and the Market Participants Survey (MaPS) for Feb, Mar, May, Jun and Aug. For Sep, Nov and Dec I
  found no comparable sentence I could quote, so `pricing` is empty. The 18 Sep state includes the reduction of the
  gilt stock by GBP70bn to GBP488bn over the following 12 months.
- **CNB:** ČTK `datePublished` stamps carry a wrong +02:00 offset in winter, so I did not use them. cnb.cz press
  release URLs found in search results carry epochs of 13:30Z (winter) and 12:30Z (summer), i.e. 14:30 Warsaw.
- **MNB:** all twelve 2025 meetings kept the base rate at 6.50%. The 22 Jul state includes the reserve-ratio increase
  to 8% from 1 Aug.
- **NBR:** all eight 2025 meetings kept the rate at 6.50%. Each `next` is taken from the communiqué line "Următoarea
  ședință ... va avea loc în data de ...".

### CPI

| Country | Source | Time used (Warsaw) |
| --- | --- | --- |
| Euro area | Eurostat euro indicators, flash HICP (`2-DDMMYYYY-ap`); Nov final on 17 Dec 2025 because there is no flash in December | 11:00 |
| United States | BLS CPI news releases (archive URLs `cpi_MMDDYYYY.htm`) | 14:30 (8:30 ET); 12 Mar at 13:30+01:00 (US already on DST) |
| United Kingdom | ONS consumer price inflation bulletins; core = CPI excluding energy, food, alcohol and tobacco | 08:00 (07:00 UK, confirmed on the ONS release calendar entry for Nov 2025) |
| Czechia | CZSO, now at csu.gov.cz: `flash-estimate-of-cpi-<month>-2025` and `consumer-price-indices-inflation-<month>-2025` | 09:00 (assumed, see below) |
| Hungary | KSH first releases (`efarYYMM`, read with WebFetch); core from the release table | 08:30 (assumed, see below) |
| Romania | INS figure as quoted by Economedia | Economedia article stamp |

- **US shutdown:** the federal funding lapse ran from 1 Oct to 12 Nov 2025. The September CPI was delayed from
  15 Oct to 24 Oct 2025 (BLS shutdown FAQ: "from October 15 to October 24"). BLS did not collect October 2025 survey
  data and issued no October CPI release. The November CPI came out on 18 Dec 2025; the BLS FAQ says the November
  indexes came "within 10 days of the originally planned release date". I did not verify the original November date.
  The rows carry these facts in `m`.
- **Euro area:** the 2025 pattern follows the 2024 file: every flash, plus the Nov final in December. The Nov 2025
  final (2.1%) was revised down from the 2.2% flash.
- **Czechia:** the CZSO published its first flash (preliminary) CPI estimate on 6 Feb 2025, for January data, and
  one each month after. Every 2025 flash matched the final release, so the final rows repeat the flash figure. The
  CZSO releases give no core rate, so core is left out.
- **United Kingdom:** the bulletin of 18 Jun 2025 says the April 2025 CPI and CPIH rates were overstated by 0.1pp by
  a Vehicle Excise Duty data error and were not revised. The April row keeps the published 3.5%; the May row notes the
  error in `m`.
- **Romania:** `v` is the INS one-decimal headline. Where Economedia gives the two-decimal figure, `m` adds it as
  "unrounded". For January the two-decimal figure is 4.95%; the INS PDF headline (seen only as a search snippet, as
  insse.ro could not be reached) gives 5.0%, so `v` is 5.0. Feb 5.02 → 5.0, Aug 9.85 → 9.9 and Sep 9.88 → 9.9 are
  roundings of the figures quoted from INS, matching Economedia's own headlines (9.9% for Aug, "below 10%" for Sep).

## Calendars behind `next`

- **NBP:** the 2026 schedule (first meeting 13-14 Jan 2026) was public by 10 Nov 2025 (infor.pl), before the 3 Dec
  state. I could not verify when the 2025 schedule was published.
- **ECB:** the first 2026 meeting is 4-5 Feb 2026. I did not verify the publication date of the 2026 calendar.
- **Fed:** the first 2026 meeting is 27-28 Jan 2026. I did not verify the publication date of the 2026 schedule.
- **BoE:** provisional 2026 dates were published in December 2024 and confirmed in September 2025 (5 Feb 2026 first).
- **CNB:** the 5 Feb 2026 meeting is confirmed by ČTK 2780458. I could not verify when the CNB published its 2025 and
  2026 schedules.
- **MNB:** 27 Jan 2026 comes from the MNB press release on its 2026 meeting schedule, published in 2025 (around
  October-November). I could not verify that the original 2025 schedule listed 27 May.
- **NBR:** taken from each communiqué as quoted on the day.

## Assumptions and doubts

- **KSH 08:30:** the KSH pages show no release time. I assumed 08:30, as in the 2023 and 2024 files. Economx
  carried the 9 Dec 2025 release at 08:37, and the next KSH CPI release (13 Jan 2026) is reported at 08:30.
- **CZSO 09:00:** the CZSO pages show only the date. I assumed 09:00, as in the 2024 file, for both flashes and
  finals. News stamps fit: Seznam Zprávy reported the first flash at 09:16 (6 Feb), Forbes.cz the February flash at
  09:45 (5 Mar).
- **Romanian CPI times:** these are Economedia article times, not the INS release time (insse.ro unreachable). Most
  fall between 08:01 and 08:14 Warsaw. The February data article (13 Mar) is stamped 08:44, later than usual; an
  earlier report may exist.
- **NBR 7 Apr:** Economedia is stamped 14:37+02:00; bursa.ro shows 15:21 with an offset I could not trust. I used
  14:37.
- **NBP 7 May:** I could not find the PAP flash slug. The strefainwestorow article shows 15:55; gazetaprawna.pl shows
  15:58. I used 15:55.
- **CNB votes:** the 7 May and 18 Dec votes are omitted because I could not verify them. The other states give the
  vote as unanimous where ČTK or ekonomickydenik says so.
- **Stances:** stances are short paraphrases of the statement or guidance. They are not quotes, except for phrases in
  single quotes.

## Gaps

- No consensus figure for the 8 Oct NBP decision. The state has no market-expectation clause.
- `pricing` is empty for every bank except the BoE (Feb, Mar, May, Jun, Aug). I found no dated market-pricing figure
  for the other banks that I could verify.
- The publication dates of the NBP 2025, ECB 2026, Fed 2026 and CNB 2025/2026 calendars are unverified (see above).
- The original release date of the November 2025 US CPI is unverified.

## Unreachable sites

- cnb.cz: connection reset and 503, so I used ČTK, ekonomickydenik.cz, ČT24 and novinky.cz instead.
- bnr.ro loads its content by JavaScript, so I used Economedia instead.
- insse.ro: connection reset and 503, so Romanian CPI comes from Economedia.
- bankier.pl (403), biznes.pap.pl (Incapsula) and pap.pl (empty), so NBP flashes come from strefainwestorow.pl.
- bls.gov and ksh.hu refuse curl; I read them with WebFetch.
