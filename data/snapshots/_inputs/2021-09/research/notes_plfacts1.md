# PIT Polish facts 30 Aug - 14 Sep 2021 (report dates 31 Aug seed .. 15 Sep) - working notes (agent plfacts1)

Outputs (this folder):
- `baseline_poland.json` - state of knowledge at I = 30 Aug 2021 23:59 (seed R 31 Aug, C 30 Aug), shaped like `data/snapshots/2026-08-31/facts.json`
  (policy, macro, calendar{plan_text, timing_text, events}, core_policy.Poland, core_cpi.Poland) + `sources` (publication dates) + `flags`.
  Key sets of policy/macro/calendar/core_policy.Poland/events equal to the 2026 entry facts.json (checked in scripts/b_baseline.py).
- `facts_poland_1.json` - template schema of `_inputs/2026-09/research/facts_poland_1.json` (mof_ops, new_series, bgk, facts, gpwb, wz_coupons,
  digest, mpc, data, meta); windows 30 Aug (R 31 Aug) .. 14 Sep (R 15 Sep); 91 facts.
- Builder: scripts/build.py (= b_facts.py + b_rest.py + b_tail.py, helpers common.py); baseline scripts/b_baseline.py; validator scripts/validate.py.

## Schema check (scripts/validate.py vs the 2026-09 template, key sets/order/types recursively)
- 0 type errors, 0 key-order warnings. 2 intended key differences, both 2021-specific:
  - `gpwb.calendar_2026` -> `gpwb.calendar_2021` (year-relative rename, like the template's month-relative renames);
  - `gpwb.effective_change`: only TBSP keys (`tbsp_entries/exits/count_after`, `stats_as_of_2021_08_26` with null stats - the 2021
    communique has no statistics page); the b1y3y/b1y4y/b1y5y/b3y5y/b5y/bwz keys dropped because those indices did not exist in 2021 (brief: TBSP only).
- Value-type notes: `mof_ops[16 Sep].offer_mn` and `planned_offer_in_monthly_plan_mn` are null (switch auctions have no supply range; template had
  lists for a sale); `lines_bought_back[].db_nk_fields_raw` = [null, null] (2021 master has no NK fields); `mpc['Others'].window_report_date` = 'n/a'.
- Switch lines use the consumer's field names (series, sold_mn, demand_mn, avg_yield, avg_price; bought_back_mn), checked against write_facts_sep.py.

## Windows / time basis
- 30 Aug -> R 31 Aug (seed; in the facts file only for completeness - the seed itself is built from the baseline); 31 Aug -> 1 Sep; 1 -> 2; 2 -> 3;
  3-5 -> 6; 6 -> 7; 7 -> 8; 8 -> 9; 9 -> 10; 10-12 -> 13; 13 -> 14; 14 -> 15 Sep. CEST throughout.
- PAP (strefainwestorow.pl): `og:updated_time` = displayed time = exact. PAP Skrot (17:5x-18:4x in 2021, not 17:0x) and weekend digests = upper bound.
- ISBnews via inwestycje.pl WP REST API (`/wp-json/wp/v2/posts?after=..&before=..`): WP `date` (local) = upper bound.
- Santander Codziennik (erste.pl archive; agent_curves1/dl/erste PDFs reused read-only): PDF CreationDate raw UTC +2h = CEST upper bound
  (30 Aug 08:41, 31 Aug 08:38, 1 Sep 08:47, 2 Sep 08:30, 3 Sep 08:55, 6 Sep 08:40, 7-10 Sep 08:11-08:12, 13 Sep 08:31, 14 Sep 08:24). Labelled
  "Santander Bank Polska daily (Codziennik) of D Mon 2021, archived at erste.pl".
- gov.pl / GPWB pages: date only (GPWB time = HTTP Last-Modified from 2021-master).

## Access tips (8 Dec 2026)
- strefainwestorow listing `https://strefainwestorow.pl/wiadomosci?page=N` (~30 items/page): 2021 dates sit around p3000 (15-16 Sep = p3000;
  14 Sep p3003-3005; 13 Sep p3005-3007; 10-12 Sep p3007-3009; 9 Sep p3011-12; 8 Sep p3013-14; 7 Sep p3015-17; 6 Sep p3017-19; 3-5 Sep p3020-21;
  2 Sep p3022-24; 1 Sep p3024-26; 31 Aug p3027-29; 30 Aug p3030-32; 27 Aug p3032-34; ... 5 Aug ~p3070). Slow server; xargs -P 8-10 with retries.
  2021 slug for the yield table: `rentownosci-obligacji-wybranych-panstw` (fetched, not used here - curves agents' job).
- strefainwestorow carries only part of the PAP feed: no PAP item for the MoF switch result (ISBnews 12:22 used), no PMI article (Skrot only).
- inwestycje.pl REST API works without auth; `search=` and `after/before` filters (dl/wp, work/wp_all.json: 844 posts 25 Aug-14 Sep).
- gov.pl answered (browser UA, sometimes 2 tries). nbp.pl / bgk.pl not usable (bot protection / 403).
- Raw: dl/list (listing pages p2996-3070), dl/art + dl/txt (~285 PAP articles 5 Aug-14 Sep, filtered by title keywords), dl/wp, dl/gov/sep_plan.html,
  work/san (pdftotext of Santander pages 1-2), work/list.json, work/index.txt.

## Key findings (part 1)
- MoF September plan (PAP 31 Aug 15:03; gov.pl 31.08; R 1 Sep): no sales, no T-bills, switches 2 Sep and 16 Sep (sell OK0724/PS1026/WZ1126/WZ1131/
  DS0432 (+WS/IZ possible on 16 Sep), buy back DS1021 11,620m, PS0422 33,808m, OK0722 28,551m). PDF CreationDate 30 Aug 16:05 - NOT in the seed.
- 2 Sep switch (R 3 Sep; ISBnews 12:22): 4,481.915m sold (DB incl. ZG 4,483.160m; demand 5,607.284m, cover 1.25) vs 4,284.05m bought back
  (tendered 5,353.55m), net +199.1m. New OK0724 only 75.2m at 0.649% (all bids filled), PS1026 1.371%, DS0432 1.868%. Pre-financing 2022 ~5%.
- OK0724 is a NEW line (issue letter 59/2021 of 23 Aug; GPW resolution 862/2021 3 Sep 17:38, trading from 7 Sep) -> new_series.
- 16 Sep switch offer: PAP 14 Sep 15:07 (R 15 Sep) - same five/three lines, no WS/IZ.
- MPC: decision 8 Sep published ~18:05 (PAP 18:08 -> R 9 Sep, after the close), statement 18:30; Governor's conference Thu 9 Sep 15:00
  (announced 6 Sep 15:20) -> R 10 Sep. Next decision 6 Oct. Glapinski's PAP interview 6 Sep 09:30 (R 7 Sep) cooled November-hike pricing.
- Members: Gatnar (31 Aug, gentle start of hikes), Zyzynski (31 Aug, 13 Sep - no hike in 2021), Ancyparowicz (31 Aug, wait for November),
  Lon (6 Sep, no hike Sep/Oct, maybe none in 2021), Hardt (13 Sep, 15bp signalling hike now without ending QE). Glapinski Radio 1 (12 Sep).
- Pricing commentary: PKO 1 Sep 'one of the steepest hike paths'; Santander 6 Sep 'market prices the start of hikes in November'; PKO 7 Sep 'priced
  November hike in question'; Millennium 10 Sep 'first full 25bp hike now discounted for March 2022 vs November'; BNP 10 Sep 'market still assumes
  November possible'. FRA (Santander, bid, C): 9x12 0.85 (30 Aug) -> 1.07 (6 Sep daily, C 3 Sep) -> 0.95 (C 8 Sep) -> 0.85 (C 9 Sep) -> 0.86 (C 13 Sep).
- NBP QE: schedule 31 Aug 16:08 - one outright on 15 Sep (part 2); cumulative 141.25bn. No NBP purchase operation in the windows.
- BGK: September calendar 8 and 22 Sep (Skrot 31 Aug 18:42); 8 Sep tender 2,123m + 61m additional (demand 2,297m) - ISBnews 12:25/14:32.
- GPWB: TBSP change effective 31 Aug (no entries/exits, 17 bonds); no bond-index communique in the windows.
- Ratings: no sovereign action in the windows. Fitch A-/stable affirmed Fri 27 Aug evening (pre-window, baseline); S&P A-/stable next 1 Oct;
  Moody's A2/stable next 29 Oct (2021 sovereign calendars; dates identified via later gov.pl/bankier pages - only the scheduled dates used).
  Fitch on Polski Lad and local governments (7 Sep) is non-sovereign.
- Data: flash CPI 5.4% (cons 5.2) and Q2 GDP 11.1% (investment 5.0% vs 10.7%) 31 Aug 10:02; PMI 56.0 (cons 56.5) 1 Sep; C/A July -1,827m EUR
  (cons -169.5m) 13 Sep 14:11; MRiPS unemployment 5.8% (6 Sep); reserves (7 Sep); PDP/EDP Q2 (10 Sep).
- Fiscal: 2022 draft assumes NBP ref at 0.38% (31 Aug 17:03); Skuza: 2021 needs fully financed (31 Aug); accounts 171.3bn end-Aug (8 Sep);
  Koscinski: 2022 pre-financing ~10%, Q4 plan 30 Sep, foreign issues possible (8 Sep); Polski Lad tax bill adopted 8 Sep (16.5bn net for taxpayers;
  OSR: -82.9bn for public finances over 10y); KPO approval delayed (rule-of-law); FPC debt 122.4bn end-June (13 Sep).

## Flags / gaps
- Brief items not confirmed: "24 Aug non-decision MPC meeting" - no PAP/ISBnews item found; not used. The September supply plan is NOT known at the
  seed (published 31 Aug).
- BGK 8 Sep offer communique not found; offer content first dated PAP FX/FI 8 Sep 11:22 (PKO) - same window as the result.
- PMI consensus: PAP Skrot 56.5 vs PAP weekly 57.4 (earlier).
- PKO's "BGK 2021 limit 39.7bn" (31 Aug) conflicts with the 33.2bn cap of the 5 Mar issue letter; kept as PKO's statement.
- End-August financing ratio (~80%, MoF Informacja) - first publication date not established (supply_plans.json) - not used.
- No remarks found in the windows from Kropiwnicki, Zubelewicz, Sura. September minutes/voting outside.
- NBP 15 Sep outright (PAP 15 Sep), final CPI 15 Sep, core 16 Sep, BGK 22 Sep offer (20 Sep) - outside part 1; listing pages for 15-20 Sep were
  fetched for paging only.
- The PAP weekly of 13 Sep mislabels the July C/A consensus as "sierpniowy" - month taken from the NBP release (July).
