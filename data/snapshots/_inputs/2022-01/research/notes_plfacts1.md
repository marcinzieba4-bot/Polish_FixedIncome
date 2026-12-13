# PIT facts 30 Dec 2021 - 13 Jan 2022 (reports R 3-14 Jan 2022, part 1) - working notes (agent plfacts1, January)

Outputs (this folder):
- `baseline.json` - state as of I = 29 Dec 2021 23:59 CET (the last 2021 report, R 2021-12-30) plus 2022 schedules known by then. Structure of `2021-12/research/baseline_poland.json` (month-relative keys renamed: `*_to_29_dec`, `flash_cpi_expectation_dec`, `mof.dec_switches`, `mof.january_plan`, `ratings.value.calendar_2022_known_by_29_dec`) + one extra key `schedules_2022` (MPC, GUS, ratings, MoF, GPWB) requested by the brief.
- `facts.json` - schema of `2021-12/research/facts_poland_1.json` (mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta). 95 facts, 9 digests, 10 mof_ops, 14 mpc, 16 data rows.
- Builders `scripts/build.py` (+ `facts_data.py`, `common.py` windows/R mapping, `srcs.py` URL/time lookup), `scripts/baseline.py`; validator `scripts/validate.py`; helpers `wpmerge.py`, `listparse.py`, `art2txt.py`, `show.py`, `skrot.py`.

## Validation (scripts/validate.py vs the December 2021 templates)
facts.json: 0 errors, 43 warnings; baseline.json: 0 errors, 11 warnings. Negative test (int for str, missing `digest`, extra key) caught.
Expected warnings:
- 13 Jan switch: per-line `demand_mn`, `noncomp_*`, `avg_price`, `min_price`, `avg_yield`, `switch_price`, `tendered_mn`, and totals `total_demand_mn`, `sale_bid_to_cover`, `total_tendered_for_buyback_mn` are null (36 nulls) - MoF result attachment not retrieved, no 2022 MoF DB here.
- Renamed month-relative keys: `outstanding_before_mn (January plan)`, `stats_as_of_2021_12_27` (TBSP stats null - no statistics page in the communiques), `calendar_2022`.
- bgk type `no_operations` (new) matched by key list to `calendar_and_cancellation`.
- baseline: renamed keys above, extra `schedules_2022`, extra `note` in the 8 Dec decision value, 2 nulls (consensus n/a).

## Windows (CET)
| R | window |
|---|---|
| 2022-01-03 | 30 Dec-2 Jan |
| 2022-01-04 | 3 Jan |
| 2022-01-05 | 4 Jan |
| 2022-01-07 | 5-6 Jan |
| 2022-01-10 | 7-9 Jan |
| 2022-01-11 | 10 Jan |
| 2022-01-12 | 11 Jan |
| 2022-01-13 | 12 Jan |
| 2022-01-14 | 13 Jan |

## Sources and access (10 Dec 2026)
- **PAP Biznes via strefainwestorow.pl**: listing `wiadomosci?page=N`, pages 2800 (14-17 Jan) ... 2822 (29 Dec); ~30 items/page; feed partial (e.g. 13 Jan ~27 items, no PAP switch-result headline). 142 articles fetched (dl/art, work/arts.json); `<time>` tags give exact Warsaw time. FX/FI morning (~09:40-10:00) and afternoon (~15:30-17:40) pieces carry the quote table: PAP still uses **DS1023 / PS1026 / DS0432** as 2Y/5Y/10Y in January 2022 (+ EUR/PLN, USD/PLN, CHF/PLN, EUR/USD). Skrot digests (evening + 06:0x repeat; weekend ~20:10). Attachments downloadable from `/sites/default/files/zalaczniki/` (Jan plan, Q1 plan, switch offer PDFs in dl/pdf).
- **ISBnews via inwestycje.pl** WordPress API (`/wp-json/wp/v2/posts?after=...&before=...`): 548 posts 29 Dec-14 Jan (work/wp.json). Field `date` = Warsaw local, `date_gmt` = UTC (1h earlier); checked with GUS CPI flash (10:00 release -> date 10:08, date_gmt 09:08). So the API `date` needs no conversion (plfacts2's +1h applied to the article-page `datePublished`, which is UTC - consistent).
- **Santander Bank Polska daily (Codziennik), archived at erste.pl** (`data-item-group-id="01-2022"`; ids 163830 3 Jan, 163833 4 Jan, 163839 5 Jan, 163842 10 Jan, 163858 11 Jan, 163859 12 Jan, 163862 13 Jan). No daily 24 Dec-2 Jan and **none on 7 Jan**. The first January daily (3 Jan) carries market tables headed **31/12/2021** (FX) / last-session data; text: curve +20bp 2Y (3.38%) to +14bp 10Y (3.65%) in the last week of 2021. PDF CreationDate in January carries `+01'00'` (= Warsaw time, 08:24-09:10); do NOT add 1h.
- **gov.pl**: January plan page dated 31.12.2021; annual 2022 issuance calendar page (English slug `treasury-securities-issuance-calendar-for-2023` but content "for 2022", dated 31.12.2021) - plain curl works.
- MoF PDFs: podaz_spw_01_2022.pdf CreationDate 29 Dec 15:25 CET, podaz_spw_1_kw_2022.pdf 29 Dec 15:32 CET (drafts; published 31 Dec), switch offer 11 Jan 11:29 CET.
- Web search only to date documents (2022 annual calendar page date; MPC 2022 schedule adoption 3 Nov 2021 per a later NBP letter). No later facts used.
- Not used: nbp.pl, bgk.pl, pfrsa.pl, gpwbenchmark.pl (no January bond-index communique expected in part 1), bankier.pl.

## Key findings
- **MoF January plan / Q1 plan / annual calendar: first dated PAP 31 Dec 12:03 (R 2022-01-03)**, not baseline (PDFs created 29 Dec 15:25/15:32 = drafts). Jan: switch 13 Jan (sell OK0724/WZ1126/**PS0527**/WZ1131/DS0432; buy PS0422 25,485m, OK0722 26,902m, WS0922 19,075m, WZ1122 27,399m outstanding), **sale auction 27 Jan PLN 3-6bn** (first sale auction since July 2021), no T-bills. Q1: 3-4 sales 16-26bn, 2-3 switches, possible SURE EUR 3bn. Annual calendar: 2 auctions/month (Jan 13/27, Feb 11/24, Mar 11/24). Skuza: >=40% of 2022 needs prefinanced, accounts >80bn; 10 Jan: 92.4bn, ~46%; 13 Jan: ~48% after the switch.
- **13 Jan switch**: offer PAP 11 Jan 15:02 (R 01-12); result ISBnews 13 Jan 13:19 (R 01-14): sold 4,067.258m (OK0724 433.581, WZ1126 2,061.339, PS0527 914.315, WZ1131 52.449, DS0432 605.574) vs bought back 3,859.2m (PS0422 1,886.4, OK0722 313, WS0922 487, WZ1122 1,172.8); net +208m. Totals check out (sum of lines).
- **New series PS0527** (PL0000114393, mat 25 May 2027, issue letter 1/2022 of 4 Jan): first dated 31 Dec 12:03; debut 13 Jan; Catalyst from 18 Jan (GPW 13 Jan 18:45). Coupon **3.75% derived** from the offer's accrued interest 24.35/1000 at 17 Jan settlement (237/365 of a year from 25 May 2021) - no dated text states it (flag).
- Non-market OK0724 taps: second OT0724 3bn (30 Dec, into OK0724 10 Jan), OU0724 260m (30 Dec, 12 Jan), OW0724 59.986m (31 Dec, 14 Jan). Bank Millennium lost DSPW status from 3 Jan.
- **MPC 4 Jan** (PAP 16:05, R 01-05): +50bp as expected - reference 2.25%, lombard 2.75%, deposit 1.75%, rediscount 2.30%, discount 2.35%, effective 5 Jan (PAP text says "2021" - typo); guidance unchanged. **Glapinski 5 Jan 15:00** (R 01-07): would push for another 50bp; keep 50bp rhythm; 3% (even 4%) harmless; CPI dips in Q1, peak >8% ~June; EUR/PLN 4.57 acceptable. Pre-meeting: Glapinski BI article 30 Dec 07:22 (CPI 7.6% avg 2022, peak 8.3% June) (R 01-03).
- MPC people: Kotecki/Litwiniuk Senate hearing 4 Jan; Senate vote postponed to 2-3 Feb (PAP 11 Jan 12:10) then held 12 Jan evening (ISBnews 13:39 notice; PAP 21:10 appointment, R 01-13) - from 26 Jan, first meeting **8 Feb** (first dated mention of the 8 Feb date in my feeds: PAP 11 Jan 12:10). Sejm candidates Ostrowska/Janczyk (12 Jan). Lon (10 Jan): consider ending hikes; Ancyparowicz (7 Jan, via Skrot). Minutes of 8 Dec: 7 Jan 14:03 (R 01-10).
- **Data**: PMI Dec 56.1 vs 54.0; **flash CPI Dec 8.6% vs 8.3%** (+0.9% m/m vs 0.6%; food +2.1% m/m) 7 Jan 10:00; MRiPS unemployment 5.4% (=cons); EC inflation expectations 51.2; reserves EUR 146.58bn; C/A Nov -1,112m vs -1,384m (13 Jan 14:00); budget Jan-Nov surplus 50.38bn (31 Dec 14:21).
- **Fiscal / shield**: 2021 deficit estimates drift - Koscinski 31 Dec <=30bn, 10 Jan ~35bn, Skuza 12 Jan 25-26bn. Shield 2.0 (11 Jan): VAT 0% food and gas, 8% fuels, Feb-Jul; cost 15-20bn; Sejm passed 13 Jan 21:36. Senate amended the 2022 budget (CPI 7.6%) on 12 Jan evening (first dated ISBnews 13 Jan 09:18 -> R 01-14).
- **Market path (PAP FX/FI afternoon quotes on C; DS1023 / PS1026 / DS0432, EUR/PLN)** - intraday PAP quotes, not official closes:

  | C | time | EUR/PLN | DS1023 | PS1026 | DS0432 |
  |---|---|---|---|---|---|
  | 30 Dec | 15:30 | 4.5954 | 3.349 | 3.96 | 3.63 (30 Dec close per PAP 31 Dec: 3.364/3.94/3.65) |
  | 3 Jan | 15:52 | 4.5805 | 3.41 | 3.98 | 3.71 |
  | 4 Jan | 16:26 | 4.5662 | 3.522 | 4.00 | 3.86 |
  | 5 Jan | 17:40 | 4.5665 | 3.506 | 3.96 | 3.85 |
  | 7 Jan | 15:57 | 4.5475 | 3.596 | 4.06 | 3.96 |
  | 10 Jan | 15:35 | 4.5398 | 3.606 | 4.08 | 4.02 |
  | 11 Jan | 16:23 | 4.5406 | 3.480 | 4.02 | 3.98 |
  | 12 Jan | 16:10 | 4.5295 | 3.342 | 3.88 | 3.97 |
  | 13 Jan | 15:35 | 4.5339 | 3.301 | 3.80 | 3.93 |
- **Ratings**: no action or review in the windows; 2022 calendar (baseline): Fitch 18 Feb/22 Jul, S&P 1 Apr/30 Sep, Moody's 29 Apr/28 Oct.
- **BGK/PFR**: nothing in the feeds (no January FPC calendar seen). **GPWB**: 30 Dec change in force for R 01-03 (OK0722 out, 15 bonds); no communique in part 1. **WZ**: no notice; Jan/Jul lines 0.25% until 25 Jan.
- NBP operations: 31 Dec 7-day bills 184.57bn at 1.75%; fine-tuning 3 Jan (17.6bn 2-day), 5 Jan (55.6bn 2-day at 2.25%), 11 Jan (3.5bn 3-day), 12 Jan (3.6bn 2-day). No asset purchases.

## Baseline notes
- Verified brief: reference 1.75% (deposit 1.25%, lombard 2.25%) since 9 Dec; purchases suspended 9 Dec; next MPC 4 Jan (moved, PAP 23 Dec 16:44); Nov CPI 7.8% / core 4.7%; WZ May/Nov 2.02%, Jan/Jul 0.25%; S&P A- stable, Fitch A- stable, Moody's A2 stable.
- 2022 schedules known by I: MPC 2022 schedule adopted 3 Nov 2021 (publication time not captured; only 4 Jan is dated before I; 8 Feb first dated 11 Jan); GUS December flash CPI 7 Jan 10:00 (GUS date quoted by PAP 29 Dec 14:27); rating calendar 2022 (PAP 20/22 Dec); MoF 2022 calendar/plans NOT known by I (31 Dec).

## Flags
- ISBnews WordPress API `date` is Warsaw local (not UTC); article-page `datePublished` is UTC. Brief's "may be UTC" applies to the latter.
- Santander January PDFs: CreationDate offset +01:00 -> local time used as is.
- Santander 3 Jan says Glapinski's peak is in "July" (8.3%); PAP/BI text says June - Santander typo.
- PAP 4 Jan decision article: "Uchwala RPP wchodzi w zycie 5 stycznia 2021 r." - typo for 2022.
- Senate MPC vote: 11 Jan postponement report superseded 12 Jan (vote held) - R 01-12 knew only the postponement.
- Senate budget amendments voted 12 Jan evening but first dated item found 13 Jan 09:18 (strict R 01-14).
- PS0527 coupon derived, not stated. OT0724 30 Dec is a second 3bn tranche under the same code as the 8 Dec issue.
- Ancyparowicz Biznes24 (7 Jan) dated by Skrot 18:25 (upper bound); Lon/Kropiwnicki items in Santander 3 Jan are pre-window (27-28 Dec).
- C/A November consensus: PAP -1,384m, ISBnews -1,400m, PAP weekly ~-2bn, Santander ~-1.1bn / -1.5bn (13 Jan daily).

## Gaps
- 13 Jan switch: switch prices (12 Jan) and the MoF result communique (demand, prices, yields, ZG) not retrieved; 2022 MoF DB not available.
- No PAP switch-result headline (feed partial); NBP main operation of 7 Jan not found.
- No BGK/PFR wholesale news; January FPC calendar not seen.
- GUS 2022 calendar dates other than 7 Jan not dated in a pre-I source; MPC 2022 dates beyond 4 Jan / 8 Feb not used.
- PKO/ING/Pekao/Millennium/mBank dailies not read directly (views via PAP/ISBnews); Santander read.
