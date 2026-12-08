# PIT facts: entry baseline (as of 30 May 2021) + windows 28 May-13 Jun 2021 (reports 31 May-14 Jun) - working notes

Output: facts.json (same folder). Keys: the template keys mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta (same order), plus a final top-level key `baseline`.
Month-relative names follow the template convention: `outstanding_before_mn (June plan)`, `stats_as_of_2021_05_26`, `calendar_2021`.

## Validation
- `scripts/validate.py` compares facts.json with 2026-11 facts_poland_1.json. It checks:
  - top-level order;
  - per-entry key lists and value types for facts, mpc and data;
  - mof_ops and bgk entries, matched by key set;
  - switch line and buyback-line keys;
  - gpwb, new_series, wz_coupons and meta keys;
  - R placement against `meta.windows`, `facts_per_window`, and digest keys.
- Result: 0 errors. There are 4 intended warnings: three buyback lines use `(June plan)` and the gpwb calendar is `calendar_2021`.
- Builder: `scripts/build.py`, a single file.
- Helpers:
  - `fetchlist.sh`: PAP listing pages.
  - `fetch_par.sh` / `fa1.sh`: articles.
  - `h2t.py`: article text into work/txt and work/art.json.
  - `dump.py` / `dump2.py`: window readers.
  - `slugs.py`.
  - `wpcontent.py`: ISBnews content through the inwestycje.pl WP API.

## Sources and access (8 Dec 2026)
- **PAP Biznes feed** (strefainwestorow.pl):
  - Listing pages `?page=3130-3290` cover 14 Apr-6 Jul 2021, about 30 items per page.
  - The site throttles. Parallel -P12 got 502s and stalls. -P5 with curl -m 90 and 3 passes worked, at about 8 s per request.
  - About 430 articles were read (dl/art, work/txt).
  - Listing pages p3145, p3209-3274 (scattered) and p3288 were never retrieved. These are baseline mid-May and July pages. Some PAP items, including possibly a PAP switch-result article for 11 Jun, may be missing for that reason.
- **ISBnews via inwestycje.pl WP REST API** (`/wp-json/wp/v2/posts?after=&before=&per_page=100`):
  - 2,266 posts for 28 Apr-12 Jun.
  - `date` is local time.
  - These are republications, so their times are upper bounds. Some are batch-posted late: the 9 Jun MPC decision shows 20:33, while PAP has it at 16:38.
- **Santander Codziennik PDFs** from the erste.pl archive (dl/sant): issues for 21, 27, 28 and 31 May and 1-11 Jun.
  - CreationDate is in UTC; I converted +2h.
  - **The 10 Jun issue exists** (id 163060, created 08:37 local), contrary to the brief. This is a flag for the curves/pap agents.
- **2021-master** (supply_plans, mof_operations_master, quasi_master, floaters_master, index_portfolios_2021-05-31) was used as given.
- **Ratings**: current ratings and the 2021 calendar come from press summaries (bankier.pl, money.pl via web search) and ISBnews 6 Apr.
- **Not fetched**: nbp.pl, bgk.pl, gpwbenchmark.pl, gov.pl pages (blocked or not needed). NBP, BGK and MoF items were taken from PAP and ISBnews.

## Windows (CEST)

| Report | Window | Facts |
|---|---|---|
| R 31 May | 28-30 May | 7 |
| R 1 Jun | 31 May | 11 |
| R 2 Jun | 1 Jun | 7 |
| R 4 Jun | 2-3 Jun (3 Jun holiday) | 6 |
| R 7 Jun | 4-6 Jun | 4 |
| R 8 Jun | 7 Jun | 6 |
| R 9 Jun | 8 Jun | 5 |
| R 10 Jun | 9 Jun | 7 |
| R 11 Jun | 10 Jun | 5 |
| R 14 Jun | 11-13 Jun | 9 |

Total: 67 facts. There are also 9 data entries, 7 mpc entries, 10 mof_ops entries and 3 bgk entries.

## Key findings
- **June supply plan** (PAP 31 May 15:02; R 1 Jun):
  - No sales and no T-bills.
  - Two switches, 11 and 24 Jun. Lines sold: OK0423, PS1026, WZ1126, WZ1131 and the new DS0432. Lines bought back: PS0721, DS1021, PS0422.
  - Financing about 71%; reserve about 126bn.
- **11 Jun switch**:
  - Offer: PAP 9 Jun 15:06 (R 10 Jun).
  - Result: ISBnews 11 Jun 13:41 and Skrot 19:04 (R 14 Jun).
  - Sold 6,796.345m on demand of 9,074m. Bought back 6,482.716m. Net +313.6m.
  - DS0432 debut: 507m at 99.40 (1.81%) on 1.73bn demand. DS0432 is a new line that was never on the fixing in 2021; it is in new_series.
- **NBP**:
  - The June schedule (PAP 31 May 16:08; R 1 Jun) has only ONE outright buy, on 16 Jun. April and May had two each.
  - Baseline shock: the 26 May operation bought only BGK paper (2.03bn) and no POLGBs.
  - Glapinski said on 11 Jun that all Treasury offers had been rejected as priced "grossly too high".
- **MPC**:
  - 9 Jun hold, PAP 16:38 (R 10 Jun). The statement restored "stabilises inflation at target in the medium term", and economists read it as dovish.
  - May minutes: 11 Jun 14:01.
  - Glapinski conference 11 Jun 15:00 (R 14 Jun): "much too early" to normalise; no signalling hike; QE in full; any future move would be a cycle with QE suspended; July projection is key.
  - Hawkish members: Hardt, 31 May and 1 Jun, called for a 15bp signalling hike in June.
  - Dovish members: Lon (31 May) and Sura (31 May, ISBnews).
- **Data**:

  | Release | Actual | Consensus | R |
  |---|---|---|---|
  | Q1 GDP | -0.9% (investment +1.3% vs -8.6%) | | 1 Jun |
  | May flash CPI | 4.8% | 4.8% | 2 Jun |
  | PMI | 57.2 | 54.0 | 2 Jun |
  | MRPiT unemployment | 6.1% | 6.2% | 7 Jun |

- **Market path** (PAP quotes OK0423 / DS0726 / DS1030):

  | Date | OK0423 | DS0726 | DS1030 | Note |
  |---|---|---|---|---|
  | 1 Jun | 0.27 | 1.26 | 1.86 | |
  | 2 Jun | | | | 2Y at a one-year high of 0.34% |
  | 4 Jun | 0.336 | 1.24 | 1.81 | |
  | 9 Jun | 0.40 | 1.27 | 1.83 | |
  | 10 Jun | 0.33 | 1.22 | 1.76 | |
  | 11 Jun | 0.286 | 1.18 | 1.72 | |

  - Santander FRA 9x12: about 0.65% on 27 May, which prices about 40bp of hikes by Q1 2022. It was 0.70% on 7 Jun, and FRA hike pricing was unwound on 10-11 Jun.
- **Fiscal**:
  - Budget surplus above 9bn after May (Morawiecki, 2 Jun).
  - 2022 budget assumptions: GDP 4.3%, CPI 2.8% (8 Jun).
  - Polski Lad: 10 projects (2 Jun); cost 22.5bn (4 Jun) and 34bn (10 Jun).
  - The own-resources law was signed on 28 May and ratified on 31 May.
- **BGK, 7 Jun**:
  - 1,946m sold on 2,358m demand, plus 328m additional sale. FPC0328 yield 2.151%.
  - Offer: 2 Jun (R 4 Jun). Result: R 8 Jun.
  - No PFR activity.
- **GPWB**: TBSP.Index change effective after the 31 May session (R 1 Jun). Units changed only; 17 bonds.
- **WZ coupons in force**: 0.25% on both the May/Nov and Jan/Jul lines. No notice was published in the windows.

## Baseline (key `baseline`)
- Rates and the 5 May decision and statement: the "stabilises inflation at target" paragraph was dropped.
- Glapinski on 7 May: stability until the end of the MPC term is most likely; hikes around mid-2022 or a quarter earlier, and only after QE ends.
- April minutes and votes: Gatnar, Hardt and Zubelewicz voted for a reserve-ratio hike.
- May remarks by each MPC member.
- Next MPC meeting: 9 Jun.
- FRA pricing.
- QE operations and the cumulative total: 131.8bn after 12 May; about 133.8bn after 26 May (derived).
- April and May data with consensus.
- March projection: CPI 3.1%, 2.8%, 3.2%; GDP 2021 4.1%.
- Fiscal:
  - budget-act deficit cap 82.3bn, from memory/secondary and flagged;
  - end-April budget surplus 9.2m;
  - financing 65% at end-April;
  - Polski Lad;
  - KPO and own-resources ratification.
- Ratings:
  - S&P A-/A stable;
  - Fitch A- stable;
  - Moody's A2 stable;
  - next reviews: Fitch 27 Aug, S&P 1 Oct, Moody's 29 Oct.
- MoF 6 May switch and 21 May sale. The ISBnews PS1026 figure of 2,879.045 is a typo; the DB has 2,897.045, which matches the total.
- The June plan was NOT yet published.
- Bank views; BGK and PFR; non-residents (March: 134.7bn, 16.8%).

## Flags
- Switch result: no PAP article was found (possible listing gap). The fact is placed on ISBnews 13:41 and Skrot 19:04; the same R follows either way.
- Informacja (June edition): the PDF CreationDate is 7 Jun 15:56, but the first dated mention is PAP 8 Jun 08:14. The item is placed at R 9 Jun (strict). If it was posted on 7 Jun, it would belong to R 8 Jun.
- PMI: release time taken as the scheduled 09:00. The PAP consensus is 54.0; ISBnews has 54.5.
- MRPiT May unemployment came out on Saturday 5 Jun, via a Gowin tweet.
- Ratings: the LC detail and the review calendar are secondary sources and are not verified on agency pages.
- Budget-act deficit 82.3bn and the Polski Lad 15 May details (9% health contribution, 30k free amount) come partly from memory. The 30k and the health-contribution path are confirmed by in-window items of 2 and 20 May.
- No consensus was found for April wages and retail sales.

## Gaps
- The May MPC voting record was not seen.
- The NBP cumulative QE total after 26 May is derived.
- PAP baseline listing pages are partly missing for mid-May. ISBnews covers that period.
- nbp.pl, bgk.pl and gpwbenchmark.pl were not fetched.
- The 21 May additional-sale result (569m, DB) has no dated report.

## Post-window, not used
- From 14 Jun onwards:
  - C/A April;
  - final and core CPI for May;
  - the NBP 16 Jun purchase;
  - the 24 Jun switch;
  - the 18 Jun OB transfer;
  - the BGK 30 Jun tender;
  - the S&P rating for PFR (23 Jun);
  - the GPWB 28 Jun communique;
  - the Q3 and July plans;
  - the July MPC meeting and later.
- The 14 Jun PAP FX/FI piece was seen during exploration and was not used.
