# PIT facts 29 Dec 2020 - 14 Jan 2021 (report dates 30 Dec 2020 - 15 Jan 2021) - working notes (plfacts1)

Output: `facts.json` (this folder). Keys in template order: mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta;
then, per the brief, `nbp_purchases`, `pfr` and `baseline` (everything known at the entry report R 30 Dec 2020, published before 29 Dec).
Builder: `scripts/build.py` (single file, run `python3 -I scripts/build.py <dir>`). Validator: `scripts/validate.py` -> `work/validate.log`.

## Schema check
0 errors, 9 warnings (all intended), negative test caught:
- New mof_ops types `annual_calendar`, `quarterly_plan` (monthly_plan shape), `debt_statistics`, `green_bonds` (generic plan_status shape).
- The 7 Jan sale uses the full Feb-2026 `sale` shape plus `announced_window_report_date` / `window_report_date` (Nov-template fields).
  Line fields `noncomp_sold_mn` and `min_price` are null (the master has no split).
- `gpwb`: `calendar_2026` -> `calendar_2021`; effective_change drops the sub-index keys (no sub-indices existed in 2021) and adds `unit_changes`, `stats` (null).
- bgk January plan item uses the cooperation_and_funds shape.
- Extra top-level keys `nbp_purchases`, `pfr`, `baseline` (requested; no template). `baseline` is a list of
  {topic, published, time_basis, text, src, window_report_date="2020-12-30", scope}.

## Windows (CET)
| R | window |
|---|---|
| 2020-12-30 | 29 Dec |
| 2021-01-04 | 30 Dec - 3 Jan |
| 2021-01-05 | 4 Jan |
| 2021-01-07 | 5-6 Jan |
| 2021-01-08 | 7 Jan |
| 2021-01-11 | 8-10 Jan |
| 2021-01-12 | 11 Jan |
| 2021-01-13 | 12 Jan |
| 2021-01-14 | 13 Jan |
| 2021-01-15 | 14 Jan |
Facts per window: 7 / 17 / 13 / 8 / 11 / 7 / 8 / 7 / 9 / 7 (94); baseline 27 items.

## Sources and access (8 Dec 2026)
- PAP Biznes via strefainwestorow.pl: the listing `?page=N` holds Jan 2021 at pages ~3436-3463 and Nov-Dec 2020 at ~3463-3560
  (about 2 pages a day). Pages sometimes come back empty, so retry. 4,886 titles were indexed (`work/index.json`).
  226 articles were fetched into `dl/art` and converted to `work/pap_art.jsonl` and `work/pap_base.jsonl`. Article times are exact.
  In 2021 the feed has NO MoF offer or result headline articles, so these come from ISBnews and PAP Skrot/FX-FI.
- ISBnews via inwestycje.pl day archives `/YYYY/MM/DD/` (+`page/N/`), 578 titles; 74 articles in `dl/isb/art`.
  The `article:published_time` value is UTC, so +1h is added (e.g. the CPI flash 09:14 UTC = 10:14 CET; the PFR 14 Jan time matches the master's 14:35).
- gov.pl MoF: the January plan, Q1 plan and 2021 calendar pages (date 31.12.2020). The "Plan finansowania ... styczen 2021" PDF
  (attachment 531dafca..., CreationDate 7 Jan 11:01:36 CET) is in `dl/gov`.
- Santander Codziennik PDFs (archived at erste.pl) were read from `agent_jan_curves1/dl/pdf` for headlines and key lines; they were not re-downloaded.
- 2021-master files: mof_operations_master (7 Jan lines), supply_plans, floaters_master, quasi_master, index_portfolios_2020-12-30.
- Blocked: nbp.pl (403) and bankier.pl (403). isbnews.pl did not respond. NBP and BGK items therefore come from PAP and ISBnews.

## Key findings
- **MPC January meeting was ONE day, Wed 13 Jan** (schedule of 10 Dec 2020), not 12-13 Jan.
  - Hold at 0.10% (PAP 14:52); all 20 PAP-surveyed economists expected it.
  - The statement newly says NBP "may also use FX interventions"; purchases continue; no cut hint.
  - No press conference. Glapinski holds an online conference on 15 Jan 16:00 (announced 11 Jan; part 2).
- **Dovish shock:**
  - Glapinski's preview (posted by NBP on 29 Dec evening): a Q1 cut is possible. On 30 Dec: room for decisive interventions.
  - Sura, Zyzynski (cut to zero), Ancyparowicz and Lon were open to cuts; Gatnar was against.
  - Full interview (5 Jan): stable rates are the base case, NBP has been buying FX since mid-December, March projection is key.
  - EUR/PLN went 4.5651 (29 Dec) -> 4.6164 spike / fixing 4.6148 (31 Dec) -> 4.4964 (7 Jan) -> 4.5464 (14 Jan).
  - 10Y DS1030: 1.24 -> 1.18; 2Y PS0123 0.067 -> 0.03. These are PAP afternoon quotes, not closes.
- **MoF (31 Dec):**
  - Q1: 4-5 sales for 25-35bn; switches only in Feb/Mar.
  - January: 7 Jan 4-6bn and 22 Jan 5-9bn in OK0423/PS0425/DS1030/WZ1126/WZ1131; no T-bills, no switch.
  - More than 30% of 2021 needs was pre-financed.
  - 7 Jan offer: ISBnews 4 Jan 15:14 CET.
  - 7 Jan result: 6,000.685m sold on 11,568.685m demand, plus 485.6m additional. Financing was 36% before and 38% after. These match the master exactly.
- **NBP purchases:**
  - Cumulative 107.1bn (POLGB 53.6, BGK 34.7, PFR 18.9).
  - No operation took place in the windows. One is planned for 20 Jan (schedule of 31 Dec 13:08).
- **BGK:** no FPC auctions in January.
- **PFR:**
  - Borys announced a 5bn issue for 15 Jan on Twitter on 11 Jan.
  - On 14 Jan he said next issues are likely in February.
- **Data:**
  - PMI 51.7 vs 51.6 consensus.
  - CPI flash 2.3% vs 2.6% consensus.
  - MRPiT unemployment 6.2% vs 6.3% consensus.
  - C/A +1,725m vs 1,972.5m consensus.
  - Reserves EUR 125.6bn.
- **Fiscal:**
  - Skuza put the 2020 deficit at about 90bn (11 Jan).
  - Koscinski (14 Jan): below 90bn; GG deficit below 10% of GDP; GDP fall below 3%.
  - The Senate passed the 2021 budget law (deficit 82.3bn) with amendments on 12 Jan.
- **COVID:**
  - National quarantine 28 Dec - 17 Jan, extended on 11 Jan to 31 Jan; grades 1-3 return 18 Jan.
  - Vaccination started 27 Dec; the 70+ group starts 25 Jan.
- **Ratings (baseline):**
  - Moody's A2, S&P A-, Fitch A-, all stable.
  - 2021 review dates: Moody's 30 Apr/29 Oct, Fitch 19 Mar/27 Aug, S&P 2 Apr/1 Oct.
  - No sovereign action in the windows.

## Flags
- Glapinski's 29 Dec preview is placed in R 2020-12-30 on the "Tuesday evening" basis. Its exact time is unknown; the placeholder is 21:00.
  Under a strict PAP-article-time rule (30 Dec 08:44) it would move to R 2021-01-04.
- ISBnews lists WZ0525 among the 7 Jan offer lines, but that is a typo ("five series"). PAP and the master give five lines.
- The PAP Skrot digests at 06:01 re-issue the previous evening's digest. They were used only as upper bounds for items of the previous day.
- PAP FX/FI levels are intraday afternoon quotes (15:10-15:59), not C closes. Closes are for the curves and fix agents.

## Gaps
- No Scope or DBRS ratings were found.
- The 2021 gross borrowing needs (PLN) appear only in a chart, so no dated figure was captured.
- MoF, NBP and BGK original communiques were not fetched (403 or not tried).
- Late-January GUS release dates were not verified from a dated source.
- No 29 Dec Santander daily exists.
