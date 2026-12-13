# PIT Polish facts 25 Feb - 14 Mar 2022 (seed R 28 Feb + reports 1-15 Mar 2022) - working notes (agent plfacts1)

Outputs (this folder):
- `baseline_poland.json` - state as of I = 27 Feb 2022 23:59 CET for the seed R 2022-02-28 (schema of 2021-12 `baseline_poland.json`; month-relative keys renamed, see Validation).
- `facts_poland_1.json` - schema of 2021-12 `facts_poland_1.json` (mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta). 98 facts, 12 digests (R 2022-02-28 ... 2022-03-15).
- Builders: `scripts/baseline.py`, `scripts/facts.py` (fact list), `scripts/assemble.py` (full file). Validators: `scripts/validate.py` (baseline), `scripts/validate_facts.py`, `scripts/checkurls.py` (every inwestycje/strefainwestorow URL checked against the fetched post list / PAP listing). Helpers: `wpfetch.sh`, `wpmerge.py`, `wpshow.py`, `listfetch.sh`, `listparse.py`, `artfetch.sh`, `art2txt.py`.

## Validation
- Baseline vs 2021-12 template: 0 errors. Renamed keys: `mpc_communication_to_27_feb`, `flash_cpi_expectation_feb`, `ratings.calendar_2022_after_27_feb`, `mof.borrowing_needs_2022`, `mof.feb_auctions` (was `nov_switches`; holds the 11 Feb operation and the 24 Feb sale), `mof.march_plan`, `bgk_pfr.march`, `nbp_asset_purchases.nbp_omo` (was `nbp_29_nov_communique`), `market_narrative_to_27_feb`, `calendar_upcoming_as_of_27_feb`. EXTRA key `nbp_after_24_feb` (NBP war measures, asked for in the task). Nulls: `feb_auctions[0].bought_back_mn` (unknown), several calendar `time`.
- Facts vs template: 0 errors, 50 warnings (all nulls/expected): 11 Mar switch prices/yields/demand/tendered/outstanding null (MoF attachment and 2022 MoF DB not available); PS0527 ISIN null (not in 2021 master); `lines_bought_back.tendered_mn` replaces `tendered_mn (DB PodazMax)` (no DB); `outstanding_before_mn (March plan)` month-relative; extra mof_ops type `war_fiscal_measures` (keys of `eu_funds` + window); gpwb `calendar_2022`, `stats_as_of_2022_02_23` (null - 2022 PDF has no stats page); bgk[1] fund/type reused as `cooperation_and_funds`.

## Windows (CET throughout; DST 27 Mar is outside part 1)
| R | window |
|---|---|
| 2022-02-28 (seed) | 25-27 Feb |
| 2022-03-01 | 28 Feb |
| 2022-03-02 | 1 Mar |
| 2022-03-03 | 2 Mar |
| 2022-03-04 | 3 Mar |
| 2022-03-07 | 4-6 Mar |
| 2022-03-08 | 7 Mar |
| 2022-03-09 | 8 Mar |
| 2022-03-10 | 9 Mar |
| 2022-03-11 | 10 Mar |
| 2022-03-14 | 11-13 Mar |
| 2022-03-15 | 14 Mar |

## Sources and access (10 Dec 2026)
- **ISBnews on inwestycje.pl** WordPress REST API (`/wp-json/wp/v2/posts?after=..&before=..&per_page=100&_fields=id,date,link,title,content`), per-day sequential fetch: 2,943 posts 28 Dec 2021 - 15 Mar 2022 (`work/wp_all.json`). `date` = Warsaw time (upper bound). No posts on weekends 26-27 Feb.
- **PAP Biznes via strefainwestorow.pl**: listing `/wiadomosci?page=N` - p2720 = 3 Mar 2022, ~1.6 pages/day; fetched p2698-2747 (~16 Mar back to ~11 Feb) + probes. 194 articles fetched (window 24 Feb-15 Mar, `dl/art`, `work/arts.json`); article time from `<time datetime>`. Pages time out under load (other agents fetch the same site). NOTE: 2022 PAP "DZIEN NA FX/FI" pieces no longer carry the 2021-style quote table (DS1023/PS1026/DS0432) - only EUR/PLN intraday quotes; SPW closes therefore from Santander tables.
- **Santander Bank Polska daily (Codziennik), archived at erste.pl**: group ids `"02-2022"`, `"03-2022"` (two-digit month). 27 PDFs 7 Feb-15 Mar; CreationDate 07:17-08:29 UTC (= 08:17-09:29 CET). 2L/5L/10L = DS1023 / DS0726 / DS0432 closes of the previous session; the 24 Feb table repeats 23 Feb (stale, published before the invasion-day session).
- **GPW Benchmark**: listing `komunikaty-i-uchwaly-gpw?ph_main1_offset=540` (cookie jar + Accept-Language pl-PL), communique cmn_id 1742 (24 Feb 2022) and `Portfel_TBSP.Index_2022_02_24.pdf` (Last-Modified 17:04:22 GMT).
- **gov.pl**: WZ coupon notice 25.01-25.07.2022 (page date 20.01.2022).
- 2021-master (repo, read-only): ISINs, FPC outstanding, TBSP method notes. 2022-master not present in this checkout - MoF auction data established from dated news only.
- Not used: nbp.pl, bgk.pl, pfrsa.pl, MoF result attachments, PKO/Pekao/mBank/ING dailies (their views via PAP/ISBnews).

## Key findings
- **Baseline rates** (brief confirmed): reference 2.75%, lombard 3.25%, deposit 2.25%, rediscount 2.80%, discount 2.85% from 9 Feb; reserve ratio raised 2.0% -> 3.5% on 8 Feb (surprise; application date not captured). Jan 4: +50bp to 2.25%. Glapinski 9 Feb: "100%" another hike in March, 50bp right, "asphalt road to 4%", PLN strength wanted, intervention not excluded, may stop converting EU funds.
- **MPC composition**: Kotecki, Litwiniuk (from 26 Jan), Janczyk (Sejm 9 Feb), Dabrowski, Wnorowski (from 21 Feb); Zyzynski to 30 Mar; one Sejm seat vacant (Rudnicki nominated 1 Mar).
- **CPI calendar**: January flash 9.2% (15 Feb, 2021 weights); NO end-February flash - February CPI plus January revision with the 2022 basket on 15 Mar (part 2; PAP weekly 14 Mar consensus 8.1%). Core for January/February after that.
- **MoF**: 24 Feb (invasion day) sale 3,445.2m + 31m additional (baseline). March plan first dated PAP 28 Feb 15:02 (R 2022-03-01): switch 11 Mar, sale 24 Mar 3-7bn, new floater WZ1127, no T-bills. Switch offer PAP 9 Mar 15:02 (R 03-10); result PAP 11 Mar 12:26 (R 03-14): sold 1,593.101m (WZ1127 833.694, PS0527 436.72, DS0432 242.261, OK0724 50.777, WZ1131 29.649) vs bought back 1,462.593m (WS0922 509.927, WZ1122 408.114, OK0722 250, PS0422 227.5, PS0123 67.052). 1 Mar: 1.2bn non-auction issue to PKP PLK. Financing ~55% (28 Feb); accounts 109.2bn end-Feb.
- **NBP and the war**: 24 Feb swap line to NBU up to PLN 4bn; 25 Feb cash statement; 1 Mar 16:22 statement (depreciation inconsistent with fundamentals, ready to react) and FX interventions 1, 2, 4 Mar (amounts undisclosed); MoF converts EU FX on the market (2 Mar). EUR/PLN record ~5.00 on 7 Mar. MPC 8 Mar +75bp to 3.50% (consensus +50bp, pricing up to 125bp); projection CPI 9.3-12.2% (2022); Glapinski 9 Mar: terminal possibly >4.0-4.5%, twice-monthly meetings possible, interventions "worked too little". Inflation Report 11 Mar: CPI 10.8/9.0/4.2%, GDP 4.4/3.0/2.7%.
- **Fiscal/war measures**: Homeland Defence Act (FWSZ at BGK; defence 3% GDP from 2023 per Kaczynski 3 Mar; NBP wants a Treasury guarantee for FWSZ bonds, 8 Mar); refugee special act (government 7 Mar, Sejm 10 Mar, signed/in force 14 Mar; Aid Fund ~8bn for two months; OSR 1.8-3.5bn a year); shield extension announced 12 Mar.
- **Ratings**: Fitch affirmed A- stable 18 Feb (baseline); S&P review 1 Apr (first dated 1 Mar); S&P cut 2022 GDP forecast to 3.6% (9 Mar); JCR affirmed A (14 Mar). Only Russia/Ukraine downgraded.
- **GPWB**: TBSP change announced 24 Feb (baseline), effective after 28 Feb: WS0922 out, DS0432 in, PS0123 units; 15 bonds. New rulebook from 20 Feb 2022 (not read).
- **WZ**: Jan/Jul lines 3.21% (25 Jan-25 Jul); May/Nov lines 2.02% to 25 May. WZ1127 new (Catalyst 14 Mar).
- **Market path (Santander closes DS1023 / DS0726 / DS0432, EUR/PLN)**: 23 Feb 3.69/3.97/3.91; 24 Feb 3.99/4.26/4.07, 4.6934; 25 Feb 3.99/4.18/4.05, 4.6448; 28 Feb 4.08/4.30/4.12, 4.6867; 1 Mar 3.97/4.16/4.05, 4.7400; 2 Mar 4.04/4.25/4.07, 4.7347; 3 Mar 4.10/4.31/4.15, 4.7927; 4 Mar 4.33/4.56/4.38, 4.8459; 7 Mar 4.82/4.99/4.75, 4.9865; 8 Mar 4.87/4.91/4.83, 4.9298; 9 Mar 5.11/5.14/4.86, 4.7678; 10 Mar 5.33/5.36/5.03, 4.7845; 11 Mar 5.38/5.36/4.98, 4.7819; 14 Mar 5.52/5.54/5.11, 4.7373 (curves agents own official closes).

## Flags
- 11 Feb operation (baseline): the February plan called it a switch, but ISBnews (13:06) reports it like a main auction (sold 3,352.1m, demand ~3.78bn, no buyback amounts). Check against the 2022 MoF DB.
- Santander next-morning commentary is used only for values dated C (closes, FRA/IRS moves, "pricing reached 125bp" on 7 Mar); it is labelled in the text.
- Sejm vote on the refugee act dated by ISBnews 10 Mar 09:24 (vote possibly late 9 Mar; no PAP item fetched) -> R 2022-03-11.
- PM's shield extension (Sat 12 Mar) dated by the PAP weekend digest 13 Mar 21:08 -> R 2022-03-14.
- Glapinski conference time first dated by Santander 8 Mar 08:30 (7 Mar daily: no info) -> R 2022-03-09.
- MPC 7-8 Mar schedule: taken as known in the baseline (2022 schedule), but its publication time was not re-captured.
- GDP Q4 second estimate (28 Feb) and PMI (1 Mar) times = GUS/Markit slots (PAP 10:07, ISBnews 09:33 upper bounds).
- ISBnews 28 Feb GS text says "from 5% to 5%" (typo); the 2 Mar headline says 5.5% from 5%.

## Gaps
- MoF switch prices/yields/demand and switch prices for buybacks not retrieved; outstanding of buyback lines per the March plan PDF not retrieved.
- WZ1127 first-period coupon and first BondSpot fixing not established.
- 2022 TBSP rulebook text and its publication date; reserve-ratio application date.
- Moody's 2022 calendar date not found; Senate vote date on the refugee act; Aid Fund financing mechanics (BGK bonds?) not described in sources read.
- No PAP items fetched for 11 Feb (listing reached ~11-12 Feb only).
