# PIT facts 14-30 May 2021 (report dates 17-31 May 2021) - working notes (agent plfacts2, session M05)
Output: facts_poland_2.json (keys mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta; schema of 2026-11/research/facts_poland_2.json; month-relative keys renamed oct->apr / nov->may: changes_vs_apr, apr_official_stats, apr_reference, unit_changes {apr, may, diff}).
Builder: scripts/build.py (+ facts_data.py = facts list, common.py = windows/URL helpers). validate.py: 0 errors, 0 warnings vs the November 2026 template (key sets, order, types; digest/windows keys free). Negative test (wrong type, missing key, extra key) caught (work/neg.json).
Helpers: listparse.py (strefainwestorow listing -> work/list.json), art2txt.py (article HTML -> dl/txt + dl/art_index.json), skfocus.py (Skrot PL lines -> work/skrot_focus.txt).

## Deviations from the 2026 template (2021 differences)
- gpwb.indices holds TBSP.Index only (no sub-indices in 2021); official_stats/apr_official_stats are null except n=17 (2021 communiques print only the portfolio table); holdings with weights parsed from the PDF.
- mof_ops lines: noncomp_sold_mn / noncomp_demand_mn null (NC split not in sources used).
- New fact topic 'nbp_purchases' (NBP outright-buy operations), as requested; other topics as in 2026.
- new_series = one 'NOT NEW (checked)' entry (no new line in the windows).
- Santander Bank Polska Codziennik (archived at erste.pl) replaces Erste/PKO/Millennium dailies.

## Sources / access (8 Dec 2026)
- strefainwestorow.pl listing `wiadomosci?page=N`: 14 May = p3227-3230, 17 May = p3224-3227, 18 = p3221-3224, 19 = p3218-3221, 20 = p3215-3218, 21 = p3212-3215, 22-23 = p3212, 24 = p3209-3212, 25 = p3206-3209, 26 = p3203-3206, 27 = p3199-3203, 28 = p3196-3199, 29-30 = p3196 (offsets drift as new items are added). ~90 PAP items/day (a subset of PAP Biznes). Fetching is slow/throttled (10s per page; xargs -P6 stalled; failed curls left no file - re-fetched with -P3).
- Article time: `<time class="fw-bold" datetime="DD.MM.YYYY">` + `<time class="pr-1" datetime="HH:MM">` (exact PAP time).
- inwestycje.pl WP REST API (ISBnews): `wp-json/wp/v2/posts?after=...&before=...&per_page=100&_fields=id,date,title,link` per day; content via `include=<ids>`. Occasional 'DB connection error' HTML (retry). No weekend posts. `date` = local time = upper bound (often 30-120 min after the source).
- Santander dailies: SP/dl/erste_archiwum.html ids 162631...162988 (14-28 May); pdfinfo -isodates (+02 = local). Daily of R date morning -> window of that day (next R).
- gov.pl: WZ notice page + attachment 07f8da08-53dc-4d0d-845c-3675d983636d (PDF 20 May 12:03:24, Last-Modified 12:40:40 CEST).
- PAP attachments on biznes.pap.pl (MoF offer PDF) return HTML - not retrievable. nbp.pl/bgk.pl not used. GPWB PDF HEAD gave no headers today; Last-Modified from 2021-master.
- 2021-master reused: supply_plans (May plan, financing), mof_operations_master (21 May AS/SD, 6 May switch, OB), quasi_master (FPC0631, NBP buys), floaters_master (WZ), index_portfolios_2021-05-31 (+ PDF in research/index_pdf).

## Windows
R17 = 14-16 May; R18 = 17; R19 = 18; R20 = 19; R21 = 20; R24 = 21-23; R25 = 24; R26 = 25; R27 = 26; R28 = 27; R31 = 28-30 May. CEST throughout.

## Key findings
- MoF supply: one sale in the windows. Offer first dated PAP 19 May 15:06 (-> R20): 4,000m of OK0423/PS1026/WZ1126/DS1030/WZ1131 (plan 4-7bn). 21 May (PAP 11:35 -> R24): 4,000.8m sold at 7,890.3m demand (cover 1.97); OK0423 275.8m 0.118%, PS1026 950m 1.268%, WZ1126 630m @100.21, DS1030 1,071m 1.841%, WZ1131 1,074m @99.20; additional 569m (offer 622m). ~71% of 2021 needs financed (Skrot 21 May 19:16; earlier than the 31 May Skuza comment in supply_plans.json - new first mention).
- OK0521 matured 25 May: ~5,497m (derived), first dated Santander 24 May (-> R25).
- WZ coupon 0.25% for 25 May-25 Nov 2021 (7 lines) - gov.pl 20 May, PDF 12:03 -> R21 (master had date only).
- MoF other: budget surplus 9.2bn after April (first dated Santander 19 May 09:03 -> R20, flagged); FX accounts EUR 10.88bn (17 May); ST debt 1,117.8bn end-April (20 May); bond debt 757.6bn after auction (25 May); June retail rates unchanged (25 May); SURE EUR 1.56bn (25 May ISBnews); EU transfers 2.1bn (27 May); Koscinski: deficit may undershoot 82.3bn (18 May).
- Polski Lad (Sat 15 May -> R17): PLN 30k allowance, 120k threshold, 9% non-deductible health contribution, health 7% GDP; programme cost avg 72.4bn/yr; MoF: GG net cost 5-7bn, PIT -20-22bn, from 2022 (17 May); PM: 40-60bn (~2% GDP) incl. allowance 22bn (18 May); Santander: deputy FM -7.5bn net budget effect.
- MPC: split. Hawks Gatnar (10-15bp; 17 & 27 May), Hardt (15bp soon, reserve ratio 3.5%; 19 & 25 May); doves Lon (no hikes, easing not excluded; 14, 24, 25 May), Sura (no hike this term; 18 May), Ancyparowicz (QE first, July), Kochalski (no hikes this term; Santander 20 May), Kropiwnicki (hikes with durable recovery; 21 May). April votes (20 May 14:12 -> R21): reserve ratio/remuneration motions lost 3-6. No May minutes found.
- NBP purchases: 26 May (-> R27) only 2,030.9m BGK (FPC0328 1,744.2m @1.92%, FPC0630 286.7m @2.61%) of 6,785.79m offered; up to 5bn/8 series announced; no POLGBs. SPW sold off 26-27 May (10Y 1.91%); market reads QE tapering. 12 May op (7.97bn) = part 1.
- Data vs consensus: GDP Q1 -1.2 (-1.3); CPI 4.3 (4.3); core 3.9 (3.8); HICP 5.1; wages 9.9 (10.4); employment 0.9 (1.1); PPI 5.3 (4.9); construction -4.2 (-8.0); industry 44.5 (45.0); retail 21.1 (26.6); M3 11.2 (12.4); unemployment 6.3 (6.3 MRPiT / 6.2 market); GUS inflation expectations down to 30.2 (Santander); ESI 106.7.
- BGK: FPC0631 offer (ISBnews 20 May 16:59 -> R21), result 24 May (ISBnews 12:29 -> R25) 2,095.8m at 2,545.8m + 107m additional; price 986.50. No PFR issue.
- GPWB (27 May -> R28; effective after 31 May): no entries/exits, 17 bonds; PS1026 +3.95m, DS1030 +2.08m, OK0423 +1.16m, PS0422 -1.04m. Units reconcile exactly with MoF DB ops settled 29 Apr-26 May plus the 22 Apr OK0423 OB transfer (496.733m, apparently not in the April portfolio).
- Market path (PAP FX/FI afternoon quotes ~15:45-17:05, not closes):

  | Date | EUR/PLN | OK0423 | DS0726 | DS1030 |
  |---|---|---|---|---|
  | 14 May | 4.5293 | 0.14 | 1.32 | 1.89 |
  | 17 May | 4.5349 | 0.21 | 1.41 | 1.98 |
  | 18 May | 4.5205 | 0.211 | 1.35 | 1.94 |
  | 19 May | 4.5228 | 0.19 | 1.27 | 1.87 |
  | 20 May | 4.5000 | 0.163 | 1.22 | 1.88 |
  | 21 May | 4.4927 | 0.144 | 1.20 | 1.86 |
  | 24 May | 4.4837 | 0.114 | 1.17 | 1.82 |
  | 25 May | 4.4789 | 0.12 | 1.16 | 1.78 |
  | 26 May | 4.4938 | 0.124 | 1.19 | 1.82 |
  | 27 May | 4.4865 | 0.25 | 1.28 | 1.90 |
  | 28 May | 4.4840 | 0.267 | 1.27 | 1.87 |

- CHF loans: SN session of 11 May postponed (opinions sought, 30 days) - part 1, referenced in-window (18-19 May); ZBP 26 May (cases +12k YTD; banks lost 61%); PKO BP RN approved settlement terms 27 May.
- Ratings: no sovereign action or scheduled review found in the windows (only bank/corporate Fitch actions).

## Not used / outside the windows
- 31 May and later: June supply plan (MoF 31 May), May CPI flash, Q1 GDP structure, NBP June purchase plan, BGK June calendar, April foreign SPW holdings (MoF 31 May), Lon/Hardt 31 May-1 Jun, mBank/Pekao/PIE forecast revisions.
- Part 1/background: May plan (30 Apr), 6 May switch, 12 May NBP op, 10 May BGK tender, MPC 5 May decision, Gatnar/Zyzynski 13 May (only via Santander 14 May).

## Gaps / flags
- Budget execution after April: MoF time not found; first dated 19 May 09:03 (Santander) -> R20; could be 18 May evening (R19).
- MoF offer/result PDFs not retrievable (PAP attachments); NC split null; additional-sale offer 622m from the MoF DB only.
- NBP 26 May announcement time unknown (nbp.pl blocked); size first dated PAP 26 May 16:18.
- No May MPC minutes and no sovereign rating events found.
- ISBnews 19 May offer text says 'czwartek, 21 maja' (21 May 2021 was a Friday) - PAP correct.
- ISBnews BGK headline 'popyt 5,55 mld zl' vs body 2,545.8m - body used.
- GUS inflation-expectation index values only via Santander.
- Polski Lad presentation time placeholder 12:00 (Sat 15 May; Skrot 16 May 20:08 upper bound).
