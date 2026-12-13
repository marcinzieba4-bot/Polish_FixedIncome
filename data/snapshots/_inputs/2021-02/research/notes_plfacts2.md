# PIT Polish facts, windows 15-25 Feb 2021 (report dates 16-26 Feb 2021) - agent plfacts2 notes

Output: `facts.json` (keys mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta in the schema of 2026-11 `facts_poland_2.json`;
month-relative keys renamed oct->jan: `changes_vs_jan`, `jan_official_stats`, `jan_reference`; unit_changes `{jan, feb, diff}`).
Builder: `scripts/build.py`; validator: `scripts/validate.py` (0 errors, 0 warnings; negative test with a dropped key and a wrong type is caught).
Helpers: `scripts/listparse.py`, `fetch_list.sh`, `fetch_art.sh`, `art2txt.py`, `inw2txt.py`, `show.py`, `sshow.py`.

Windows: R16=15 Feb, R17=16, R18=17, R19=18, R22=19-21, R23=22, R24=23, R25=24, R26=25 Feb. 85 facts (12/6/8/12/9/12/9/11/6).

## Sources and access (8 Dec 2026)
- strefainwestorow.pl (PAP Biznes) listing `?page=N`: 2021 is deep - 15-25 Feb = pages 3370-3395 (30 items/page, ~50-90 items/day in 2021).
  270 relevant articles fetched (dl/art, art.json). Article time = `<time class="pr-1" datetime="HH:MM">`; body = first `field--name-field-body` after `<h1`.
  The 2021 feed has NO MoF offer/result/additional-sale items, no NBP outright-buy items and no GPWB communique copy (checked).
- inwestycje.pl (ISBnews republication) via WordPress REST API: `https://inwestycje.pl/wp-json/wp/v2/posts?after=2021-02-DDT00:00:00&before=2021-02-DDT23:59:59&per_page=100&_fields=id,date,date_gmt,link,title,content`
  (`date` = Warsaw local; 581 posts 15-25 Feb in inw.json). Used for MoF offer/results, NBP outright buy, MPC interviews, pandemic, KPO. Upper-bound times.
- Santander Bank Polska daily (Codziennik), archived at erste.pl (archive items data-item-group-id="02-2021"): 9 PDFs 15-25 Feb in dl/san; CreationDate = upper bound.
- 2021 master: mof_operations_master.json (18 Feb AS/SD lines, OB rows), index_portfolios_2021-01-29/02-26.json + research/index_pdf/Portfel_TBSP.Index_2021_02_24.pdf, fixing_history, bonds_master, supply_plans, quasi_master.
- PKO listing (centrumanaliz) stops at offset 825 (Sep 2023): 2021 PKO dailies not reachable that way. nbp.pl, gov.pl, bgk.pl not used.

## Key findings
- MoF 18 Feb sale (the only Feb sale): offer 4-6bn (plan 4-7bn) first dated ISBnews 16 Feb 15:19 -> R17 (Santander 17 Feb repeats).
  Results ISBnews 11:54 -> R19: 5,403.65m sold, demand 7,848.65m (cover 1.45); OK0423 220 (0.054%), PS1026 2,305 @97.233 (0.75%), WZ1126 1,064 @100.79, DS1030 1,396 @99.10 (1.349%), WZ1131 418.65 (DB 100.159).
  Additional 499.113m (offer 865m per DB; ISBnews 15:00): PS1026 223, WZ1126 190.05, DS1030 48, WZ1131 26.063, OK0423 12. Financing ~53% (MoF to PAP 16:44).
- Non-market MoF zero-coupon issues: OL0423 2.3bn to PKP PLK (17 Feb, ISBnews 12:44 -> R18, assimilated into OK0423 2 Mar) and OF0423 6.6bn to PFR (22 Feb, PAP 12:16 -> R23, assimilated 3 Mar). Recorded as `type: non_market_issue` rows in mof_ops (new type; the master codes them OB in OK0423).
- PS1026 new 5Y line: letter 10/2021 of 10 Feb; first sale 18 Feb; Catalyst from 23 Feb (GPW PAP 22 Feb 15:46); BondSpot fixing only from 6 Apr.
- OK0423 first BondSpot fixing 22 Feb (99.96/0.02%); OK0521 last fixing 24 Feb - dated by the master fixing history (no BondSpot notice found).
- GPWB TBSP.Index change: communique 24 Feb (PDF 13:00:22 CET, Last-Modified 17:30:09 CET per master; no PAP copy) -> R25; effective after 26 Feb; holdings as of 23 Feb.
  OK0423 enters (5,180,475 units, 0.9565%, 17 bonds); PS0425 +2,450,326; DS1030 +2,117,165; DS1021 -273,950. Units reconcile with MoF DB (OL/OF0423 excluded). Weights parsed from the PDF. No stats (null except n).
  The master's published_time (17:30 CET) is confirmed only as far as the master's Last-Modified; I did not re-fetch the PDF headers.
- NBP outright buy 17 Feb (ISBnews 16:10 -> R18): 1,054m of 3,361m offered (PS0425 190, DS0727 235, WS0428 30, DS1029 213, DS1030 386); corrected 19 Feb 13:42 to 1,029m (DS1030 361). Only purchase in the February OMO schedule; no BGK/PFR. 7-day bills 19 Feb 175.4bn.
- MPC: Kightley (15 Feb, FX intervention possible), Zyzynski (PAP 18 Feb 14:12, stable/tiny cut), Kropiwnicki (PAP 18 Feb 14:46, hike possible 2H21), Gatnar (Santander 19 Feb, hike to 0.5% in 2H21), Lon (22 Feb, cut may be needed), Zubelewicz (23 Feb, cut possible; weaker PLN). Minutes of 3 Feb NOT in window (PAP 18 Feb: January minutes latest; press dates them to early March).
- Data (PAP consensus): CPI flash Jan 2.7 (2.4; preliminary, 2019 weights; final + core in March); C/A Dec +0.43bn (1.045); wages 4.8 (5.1); employment -2.0 (-1.1); industry 0.9 (0.6); PPI 0.7 (0.5); construction -10.0 (-8.2); retail -6.0 (-5.0); M3 16.8; unemployment 6.5 (MRPiT 6.5); LFS Q4 3.1; HICP 3.6; ESI 87.0. Q4 GDP flash was 12 Feb (part 1); details 26 Feb+ (outside).
- Pandemic: third wave (19 Feb); Warminsko-Mazurskie lockdown from 27 Feb and national restrictions kept (24 Feb 17:28 -> R25). KPO consultation from 26 Feb (16 Feb), to cabinet within weeks (25 Feb).
- CHF: PKO 6.1-6.7bn, Millennium 4.1-5.1bn, Santander ~2.7bn, Pekao 350-400m loss; Supreme Court resolution scheduled 25 Mar (RF 18 Feb).
- Ratings: no sovereign action; Fitch on Getin Noble (CCC, 23 Feb) and PGNiG only.
- PAP FX/FI close path (DS1030 = 10Y, DS0726 = 5Y, PS0123 = 2Y, EUR/PLN):

  | Date | PS0123 | DS0726 | DS1030 | EUR/PLN |
  |---|---|---|---|---|
  | 15 Feb | 0.112 | 0.69 | 1.34 | 4.4809 |
  | 16 Feb | 0.129 | 0.74 | 1.39 | 4.4955 |
  | 17 Feb | 0.112 | 0.70 | 1.35 | 4.5025 |
  | 18 Feb | 0.11 | 0.71 | 1.36 | 4.4916 |
  | 19 Feb | 0.12 | 0.71 | 1.34 | 4.4839 |
  | 22 Feb | 0.06 | 0.69 | 1.33 | 4.4971 |
  | 23 Feb | 0.05 | 0.69 | 1.32 | 4.5053 |
  | 24 Feb | 0.08 | 0.73 | 1.39 | 4.5201 |
  | 25 Feb | 0.11 | 0.81 | 1.52 | 4.5113 |

## Schema deviations (documented)
- `bgk` = [] (no BGK FPC/PFR issue in the windows; BGK said 29 Jan no February FPC auctions). `wz_coupons` = [] (no WZ reset in February).
- `mof_ops` has two extra rows of new type `non_market_issue` (own key set); the sale row matches the template exactly. Non-competitive fields null.
- `gpwb.indices` holds only `TBSP.Index` (no sub-indices in 2021); official stats null except n; etag null.
- Fact topics add none beyond the template set (pandemic/CHF/KPO under `fiscal`, NBP operations under `rates`).
- `facts` with time 00:00 = date only (BondSpot fixing facts).

## Gaps / flags
- ISBnews demand 7,748.65m vs DB 7,848.65m (PAP 7,849m): ISBnews typo. WZ1131 min price ISBnews 993.00 vs DB 100.159: unresolved, DB used.
- Additional-sale offer 865m from the MoF DB SD row (no dated text source).
- Gatnar: first dated mention is the Santander daily 19 Feb 08:57; if the original appeared on 18 Feb it belongs to R19.
- No January budget estimate, end-January debt or non-resident holdings found in the windows. No 2021 sovereign review calendar established.
- MoF gov.pl communiques and nbp.pl not fetched; BondSpot notices not found.
- Master fixing_history `_tbsp` is constant 2263.31 across Feb dates (looks like a master bug; not used here).
