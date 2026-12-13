# PIT facts 28 Oct - 15 Nov 2021 (report dates 29 Oct seed, 2-16 Nov) - working notes

Output: `facts.json` (same folder). Keys: mof_ops, new_series, bgk, **nbp_purchases** (2021 addition, after bgk), facts, gpwb, wz_coupons, digest, mpc, data, meta.
Schema = 2026-11 `facts_poland_1.json` with month-relative names shifted (`stats_as_of_2021_10_26`, `calendar_2021`, mof_ops type `budget_2022_draft`, bgk type `calendar_and_funds`).

- Builder: `scripts/build.py` (single file; reads 2021-master `mof_operations_master.json`, `index_portfolios_2021-10-29.json`).
- Validator: `scripts/validate.py` (top-level order, per-entry key lists/order matched by key list or type prefix, value types, date-keyed dicts by value type, R placement of every fact against the window map, facts_per_window). Result: **0 errors, 28 warnings**:
  - nullable fields: switch `noncomp_*` (not in the 2021 master), OK0724 price/yield (nothing sold), WZ yields, `data[].consensus` null where no dated consensus exists, `planned_offer_in_monthly_plan_mn` null (switches have no size);
  - documented deviation: `gpwb.effective_change.stats_as_of_2021_10_26` holds only `TBSP` (sub-indices did not exist in 2021; official stats null).
- nbp_purchases entries: `date, type, published, time_basis, window_report_date, detail, src` (5 entries).
- Facts: 91 (per R: 29 Oct 7, 2 Nov 12, 3 Nov 7, 4 Nov 9, 5 Nov 8, 8 Nov 8, 9 Nov 10, 10 Nov 6, 12 Nov 8, 15 Nov 6, 16 Nov 10). mpc 17, data 17, digest 11 (incl. seed).

Raw downloads (dl/):
- `dl/list`: strefainwestorow listing pages 2880-2945 (2890-2924 cover 28 Oct-15 Nov; 1,046 window slugs in `work/urls.txt`).
- `dl/art`: 218 PAP articles (prioritised: all Skrot digests, every DZIEN NA FX/FI, MPC/NBP/MoF/data items, weeklies, calendars). Text: `work/arts.json` (`scripts/h2t.py`, reader `scripts/rd.py`, digest filter `scripts/skr.py`).
- `dl/wp`: inwestycje.pl WP REST API dumps per day 28 Oct-16 Nov (ISBnews + some others; 16 Nov not used) -> `work/wp.json` (`scripts/wpr.py`).
- `dl/gov`: gov.pl November plan page and 4 Nov switch timetable page.
- `dl/res/san`: Santander Codziennik PDFs copied from agent_curves1 (ids 163686-163712; 163711 is an HTML error page) -> `work/res/san_*.txt`.

Windows (Warsaw; CEST to 31 Oct 03:00, CET after):

| R | window |
|---|---|
| 2021-10-29 (seed) | 28 Oct |
| 2021-11-02 | 29 Oct-1 Nov |
| 2021-11-03 | 2 Nov |
| 2021-11-04 | 3 Nov |
| 2021-11-05 | 4 Nov |
| 2021-11-08 | 5-7 Nov |
| 2021-11-09 | 8 Nov |
| 2021-11-10 | 9 Nov |
| 2021-11-12 | 10-11 Nov |
| 2021-11-15 | 12-14 Nov |
| 2021-11-16 | 15 Nov |

Timestamps:
- PAP article times (strefainwestorow `<time>`) exact; PAP Skrot digests = upper bound.
- ISBnews/inwestycje.pl WP `date` is local time = upper bound (release may be minutes earlier).
- Santander PDFs: CreationDate is UTC in the file; +2h on 28/29 Oct, +1h from 2 Nov = upper bound (all ~08:30-09:25 local; Tygodnik 10 Nov 17:05).
- gov.pl: page date only (plan PDF CreationDate 29 Oct 08:42 CEST; first dated mention PAP 15:00).

## Access tips (8 Dec 2026)
- strefainwestorow.pl: listing `?page=N` works (page 2900 ~ 9 Nov 2021, ~30 items/page, order stable), but article pages are slow and return 503/timeouts under load (also via WebFetch). Use xargs -P 3-4, `-m 45`, retries; ~3-8 articles/min. Fetch Skrot + FX/FI first.
- inwestycje.pl WP API `wp-json/wp/v2/posts?after=...&before=...&per_page=100&_fields=date,link,title,content` is fast and complete per day - best second feed (ISBnews has MoF/BGK/NBP/GUS headlines with consensus).
- PAP 'Rentownosci obligacji wybranych panstw' table DOES exist in 2021 (e.g. 28 Oct 06:36, daily ~06:3x-06:5x) - flag for the curves agents.
- Santander daily archive at erste.pl: see agent_curves1/dl/ids_all.tsv; no 12 Nov daily (163711 is broken HTML).

## Key findings
- **MPC 3 Nov** (decision day, one-day meeting; NOT 2-3 Nov): PAP flash 15:56, statement 16:00, Glapinski conference 16:00 the same day (announced 28 Oct 10:06). Reference +75bp to 1.25%, lombard 1.75%, deposit 0.75%, rediscount 1.30%, discount 1.35%, effective 4 Nov; consensus +50bp (PAP 20/20 hike, median 50, range 25-50). No reserve-requirement change reported.
- **Projection**: bands (3 Nov) CPI 4.8-4.9 / 5.1-6.5 / 2.7-4.6; GDP 4.9-5.8 / 3.8-5.9 / 3.8-6.1. Central paths only in the Inflation Report 8 Nov 10:02: CPI 4.9/5.8/3.6, GDP 5.3/4.9/4.9, peak 7.0% Q1 2022.
- **Glapinski**: 'whatever it takes' within 2 years; Dec hike more likely; QE practically stopped (option kept); TVN24 5 Nov 'no more hikes needed' (after January); written PAP answers 15 Nov: further hikes more likely (conditional).
- **MPC voices**: Hardt (28 Oct, 9 Nov), Gatnar, Ancyparowicz (5 Nov), Lon (8 and 15 Nov - dovish), Zyzynski (Bloomberg; 100bp considered in Nov), Sura (9 Nov), Kochalski (10 Nov). Rules change: NBP President controls members' public appearances (MP 10 Nov). Minutes of October were published 21 Oct (pre-window); no voting record in the windows.
- **NBP purchases**: schedule 29 Oct 15:25 - one op 17 Nov (settle 19 Nov); programme 143.66bn (81.86 Treasury / 61.8 guaranteed). No operation in the windows.
- **MoF**: plan 29 Oct (no sales/T-bills; switches 4 and 25 Nov). 4 Nov switch: offer 2 Nov 15:02 (PAP), bids 12:30-13:00, **result first dated ISBnews 13:43 (same day)**: sold 2,054.677m (WZ1126 1,438.124 at 99.20; WZ1131 385.602 at 98.37; DS0432 148.354 at 88.10/3.096%; PS1026 82.597 at 88.32/2.803%; OK0724 0), bought back 1,952.202m (WS0922 1,281.737 at 103.50; PS0422 524.465 at 100.37; OK0722 146 at 98.90); net +102.475m; cash-purchase (ZG) 1.223m extra. Prefinancing 2022 ~8% (29 Oct and after the switch). Accounts 157bn (Skuza) / 158.0bn (Informacja 5 Nov).
- **BGK**: calendar 29 Oct (8 and 29 Nov); 8 Nov tender FPC0631 204.5m + FPC1140 100m (3.601%), demand 304.5m, +8m additional. PFR nothing.
- **Data**: CPI flash 6.8% vs 6.4% (29 Oct); PMI 53.8 vs 53.0 (2 Nov); unemployment 5.5% vs 5.6 (5 Nov); **Q3 GDP flash 5.1% vs 4.8% on 12 Nov (not 15 Nov)**; CPI final 6.8% (m/m 1.1) 15 Nov; C/A -1,339m EUR vs -1,200m 15 Nov.
- **Ratings**: Moody's no update 29 Oct (22:38, A2 stable) - autumn round closed (Fitch 27 Aug, S&P 1 Oct); Moody's 2 Nov report flags institutional erosion/EU tensions (Skrot 4 Nov).
- **Fiscal / shield**: Muller 3 Nov ('anti-inflation shield' in work), Morawiecki 5 and 13-14 Nov ('within days', much in force in December), RMF 15 Nov (fuel margins, fuel taxes). Shield NOT presented by 15 Nov. Polski Lad: Senate 2023 delay (29 Oct) rejected by Sejm (2 Nov); excise hike passed.
- **EU/political**: KPO conditional on judicial commitments (von der Leyen 28 Oct); 'blackmail' (Morawiecki 1 Nov); Belarus border crisis from 8 Nov (Kuznica), NATO Art. 4 considered (14 Nov); Lukashenka gas threat (11 Nov); PG motion to TK against CJEU fines (15 Nov).
- **Market path** (PAP FX/FI): 2Y 2.20% (2 Nov, highest since 2014), 2.31% (3 Nov), >2.70% (4 Nov intraday), ~2.9-3.0% (12 Nov); 10Y >3% on 3 Nov, ~2.84-2.91% 9-12 Nov; EUR/PLN 4.57-4.64, 4.643 on 15 Nov.

## Flags for other agents
- Brief corrections: MPC meeting was one day (3 Nov) with the conference the same day at 16:00; Q3 GDP flash was 12 Nov (window of R 15 Nov), not 15 Nov.
- ISBnews per-line typo: PS0422 534.465m (DB 524.465m; totals match DB).
- MoF switch timetable 4 Nov includes a cash-purchase leg ('zakup gotowkowy') = master `ZG` rows (not non-competitive bids).
- PAP 'Rentownosci obligacji wybranych panstw' exists daily in 2021.
- PAP FX/FI tables quote DS1023 / PS1026 / DS0432 as 2Y/5Y/10Y benchmarks in this period.

## Not used / outside the windows
- 27 Oct items (CJEU fine, budget Jan-Sep, Kightley, Koscinski) only via Santander 28 Oct; October minutes (21 Oct); 21 Oct switch; GPWB 27 Oct communique (restated as effective 29 Oct).
- Post-window: 16 Nov core CPI, 17 Nov NBP operation, 22 Nov WZ notice, 25 Nov switch, GPWB 26/30 Nov, shield presentation, Jan-Oct budget (26 Nov), November minutes/votes.

## Gaps
- Only 218/1,046 PAP window items fetched (site throttling); ISBnews used as the second full feed.
- MoF switch communique PDFs not retrieved (DB per-line data from master); no PAP result headline captured.
- nbp.pl/bgk.pl/bankier.pl not used. Only Santander dailies read directly; other banks via PAP/ISBnews quotes.
- Times of Glapinski's TVN24 interview, Kochalski's and Zyzynski's Bloomberg interviews, Moody's 2 Nov report not captured.
- 2021 spring rating dates not researched; voting records not published in the windows.
