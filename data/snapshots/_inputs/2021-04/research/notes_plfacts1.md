# PIT Polish facts: baseline 30 Mar 2021 + windows R 2021-03-31 .. R 2021-04-15 (agent pl1, session M04)

Output: `facts_poland_1.json` in this folder. It mirrors the 2026-11 template (keys mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta) and adds two top-level 2021 keys: `baseline` (each item has value / as_of / published / src) and `nbp_purchases`.
Build: `scripts/build.py` (single file, run with `python3 -I`). Validation: `scripts/validate.py <template> <output>`.
- Result: 1 error, 1 warning, both intentional.
  - Error: the 8 Apr sale entry uses the template's full-auction key list, which in the template is the switch entry. The template's `sale` key list exists only for a plan-only entry. The bought-back fields are [] or null.
  - Warning: the two extra top-level keys.
- 92 facts, all placed in their windows. Per window: R03-31 8, R04-01 15, R04-06 11, R04-07 7, R04-08 10, R04-09 7, R04-12 12, R04-13 8, R04-14 8, R04-15 6.

## Sources and access (8 Dec 2026)
- **strefainwestorow.pl (PAP Biznes feed).**
  - Listing pages 3268-3368 (1 Mar-26 Apr 2021) are in dl/list and dl/list0.
  - I downloaded 820 window articles (30 Mar-14 Apr) and 281 selected pre-window articles; the text is in work/txt and work/txt0.
  - The server is slow (about 45 s per request). After retries, 5 window and 10 pre-window items are still missing, none of them relevant.
  - Article times are exact. The "Skrot wiadomosci" digests (17:xx-19:xx, and 06:01 the next day) are upper bounds.
- **inwestycje.pl (ISBnews republications).**
  - The JSON-LD `datePublished` is in UTC, so I added 2h for CEST. This matches the master quasi_master times (for example BGK 31 Mar: 11:06Z -> 13:06).
  - Used for the MoF 8 Apr offer, result and additional sale, the BGK offers and results, and the NBP 14 Apr result.
- **Santander Bank Polska dailies (Codziennik), archived at erste.pl.**
  - I read the text files already downloaded by agent_apr_curves (dl/erste/*.txt) and did not re-download them.
  - Time = upload time in the URL (ids.tsv), treated as an upper bound.
  - The texts are only partly legible because chart labels are interleaved, so I used only the headline content.
- Other sources:
  - money.pl: Fitch on 19 Mar, 22:21.
  - bank.pl: S&P research update, 6 Apr 15:03.
  - forsal.pl: the 25 Mar auction, 12:43 CET.
- Not used:
  - nbp.pl (Incapsula), bankier.pl (403), gov.pl (only cited via the master).
  - PKO, ING, Pekao, mBank and Millennium PDFs: their views come from PAP FX/FI quotes, which carry exact times.

## Key findings
- **Baseline (to 30 Mar).**
  - NBP rates: reference 0.10%, lombard 0.50%, deposit 0.00%, rediscount 0.11%.
  - MPC 3 Mar: rates on hold; FX intervention allowed; "lack of PLN adjustment may limit recovery".
  - March projection: CPI 3.1 / 2.8 / 3.2; GDP 4.1 / 5.4 / 5.4; core 2.7 / 2.6 / 3.3.
  - Glapinski's conference was on **Fri 5 Mar, not 4 Mar**. He said the probability of hikes during the MPC term is "zero" and cuts are still possible.
  - CPI Feb 2.4% (core 3.7%); wages 4.5%; IP 2.7%; retail -3.1%; PMI Feb 53.4.
  - MoF: financing about 58% after the 25 Mar sale (6.0bn plus 907m additional sale).
  - NBP QE: about 113.4bn cumulative (derived: the 14 Apr cumulative minus that day's purchase). The last operation was 17 Mar, 3.75bn.
  - Ratings: Fitch A- stable affirmed 19 Mar; S&P A- stable (review due 2 Apr); Moody's A2 stable (review 30 Apr); JCR A stable affirmed 29 Mar.
  - Themes: third COVID wave; CHF Supreme Court session moved to 13 Apr; CJEU ruling 29 Apr; EUR/PLN at a 12-year high of about 4.67; FRA pricing about 1% ref by the end of the horizon (4 Mar).
- **Windows.**
  - CPI flash 3.2% vs 2.9% expected (31 Mar).
  - April plan: 8 Apr 3-5bn, 23 Apr 5-8bn, no switch or T-bills; Q2 20-35bn (31 Mar 15:18).
  - PMI 54.3 vs 55.0. 2020 GG deficit 6.9% and debt 57.5% (1 Apr).
  - S&P published no new report on 2 Apr; rating unchanged.
  - Offer 6 Apr 17:24. MPC 7 Apr: hold, PLN wording softened.
  - 8 Apr auction: 4,999.5m sold on 7,594.5m demand (12:45), plus 409m additional sale (16:36); financing about 62%.
  - Glapinski conference **Fri 9 Apr 15:00** (not 8 Apr): rates on hold to mid-2022, PLN in the "comfort zone", QE more active permanently, NBP profit 8.9bn to the budget.
  - Supreme Court CHF session moved to 11 May (9 Apr).
  - NBP survey CPI 3.4% and Feb C/A +1,619m (13 Apr).
  - NBP outright purchase 5.39bn (14 Apr 14:34).

## Flags and gaps
- MPC 7 Apr: the time of the decision release itself was not captured. The PAP communique story (16:24) is used as the upper bound.
- NBP 14 Apr operation: the time of the pre-announcement of its terms was not found. The terms (8 series, up to 10bn) are as quoted by PAP at 14:34.
- S&P 2 Apr: the exact time was not read (bankier returns 403). It is placed on the Friday evening, R 2021-04-06.
- PMI: the PAP release article is absent. The time is the 09:00 schedule; the FX/FI piece at 09:42 is the upper bound.
- Baseline values not re-dated:
  - GDP Q4 2020 (-2.8% y/y flash; 2020 -2.7%) comes from bank.pl. The 26 Feb GUS release was not checked.
  - Budget deficit limit 82.3bn and net needs 113.5bn: secondary sources.
  - S&P local-currency rating 'A': not re-verified.
  - Moody's 30 Apr and Fitch autumn dates: from press reports. The MoF calendar page was not read.
- Scope and DBRS were not researched.
- For other agents: strefainwestorow carries the "Rentownosci obligacji wybranych panstw" table every morning in 2021 (e.g. /wiadomosci/20210331/rentownosci-obligacji-wybranych-panstw). PAP FX/FI evening pieces ("DZIEN NA FX/FI ...", 16:xx-19:xx) also exist.
- Post-window items (final CPI 15 Apr, core 16 Apr, BGK 15 Apr result, 23 Apr sale, NBP 29 Apr) were excluded. Listing slugs after 14 Apr were seen only while paging.
