# PIT Polish facts 29 Apr - 13 May 2021 (report dates 30 Apr seed - 14 May) - working notes (agent plfacts1, session M05)

Outputs (this folder):
- `facts_poland_1.json` (identical copy `facts.json`, the name `gen_wk.py` reads). Schema of `2026-11/research/facts_poland_1.json`.
- `baseline.json` - state of knowledge at I = 29 Apr 2021 23:59 for the entry seed (sections: policy, mpc_member_comments_april, projection_march_2021, macro_latest, release_calendar, fiscal, mof, nbp_purchases, bgk_pfr, ratings, bank_views, covid, market_context, gaps; every item = {item, value, date, src, basis}). No template exists for it; shaped to feed `seed_spec.base.facts`.
- scripts/: build.py (facts), baseline.py, validate.py, h2t.py (PAP html -> txt), sk.py/sk2.py (Skrot section extractor).

## Schema check (scripts/validate.py vs 2026-11 template)
0 errors, 23 warnings:
- 16 nullable `consensus` (template also has nulls) and 3 nulls in the plan-only 21 May sale (as in the 2026 plan-only entry).
- `bgk` 'other' (FPC0631 Catalyst admission) has the 2026-10/11 part-2 'other' key list; BGK `additional_sale_lines` non-empty ({FPC0631: 296.2}).
- gpwb deviations (2021 differs): `calendar_2026` -> `calendar_2021`; sub-index keys (b1y3y..bwz) omitted - GPWB had only TBSP.Index in 2021; `stats_as_of_2026_10_28` -> `stats_as_of_2021_04_27` with null stats (2021 communiques have no statistics); added `tbsp_unit_changes`.
- Switch `lines`: `noncomp_*` null (split not in the master; ZG rows listed in `zg_rows_note`); `lines_bought_back` key `outstanding_before_mn (May plan)`; `db_nk_fields_raw` null.
- New topics: `nbp_purchases` (required by the brief), `covid`.

## Sources / access (8 Dec 2026)
- PAP Biznes via strefainwestorow.pl: listing `wiadomosci?page=N` - 29 Apr = p3258-3261, 30 Apr p3255-3258, 1-3 May p3254-3255, 4 May p3251-3254, 5 May p3249-3251, 6 May p3245-3249, 7-9 May p3242-3245, 10 May p3239-3242, 11 May p3237-3239, 12 May p3233-3236, 13 May p3230-3233 (14 May starts p3230). Baseline pages p3262-3302 (6-28 Apr) and p3340-3356 (8-17 Mar). Plain curl with browser UA, xargs -P 8-12; some items return 'unexpected error' (61 bytes) - refetch with retries works. ~330 items converted (dl/txt, `_index.json`).
- 2021 strefainwestorow carries a PAP subset: NO MoF auction communiques (switch offer only in PAP FX/FI 4 May 16:01; result only in Skrot 6 May 18:12), no BGK offer/result headlines, no PMI article (Skrot only), NBP op offers only inside result articles/Skrot.
- ISBnews via inwestycje.pl WordPress API (`/wp-json/wp/v2/posts?after=..&before=..&per_page=100`) - 850 titles 28 Apr-13 May (work/isb_titles.*); post times are republication times = upper bounds. Used for: switch result 13:55, BGK offer/results, NBP May schedule, PMI 12:29, wages Q1, reopening items.
- WebSearch/WebFetch only to date rating actions (gov.pl/finance, Polskie Radio, BBJ). Moody's affirmation 30 Apr (gov.pl list date; Polskie Radio 1 May 08:30).
- Masters reused: supply_plans (May plan, financing), mof_operations_master (6 May switch lines; April sales), quasi_master (BGK/FPC0631, NBP buys of BGK), floaters_master, index_portfolios_2021-04-30.
- Not used: nbp.pl, bgk.pl (blocked earlier), gov.pl MoF communiques, Santander Codziennik PDFs (erste.pl archive) - bank views taken from PAP FX/FI quotes.

## Windows (CEST)
| R | window | facts |
|---|---|---|
| 2021-04-30 (seed) | 29 Apr | 6 |
| 2021-05-04 | 30 Apr-3 May | 10 |
| 2021-05-05 | 4 May | 6 |
| 2021-05-06 | 5 May | 6 |
| 2021-05-07 | 6 May | 5 |
| 2021-05-10 | 7-9 May | 8 |
| 2021-05-11 | 10 May | 6 |
| 2021-05-12 | 11 May | 3 |
| 2021-05-13 | 12 May | 9 |
| 2021-05-14 | 13 May | 5 |

## Key findings
- May plan (gov.pl 30 Apr; PAP 15:10): switch 6 May (sells OK0423/PS1026/WZ1126/DS1030/WZ1131; buys OK0521 7,654m, PS0721 22,863m, DS1021 13,958m, PS0422 39,565m) and one sale 21 May 4-7bn. Skuza: ~65% financed, ~119bn cash end-April.
- Switch 6 May: offer first dated PAP FX/FI 4 May 16:01 (R 05-05); result ISBnews 13:55 (R 05-07): sold 4,428.526m (PS1026 2,897m @1.025%, DS1030 863m @1.687%, WZ1126 653m @101.02, OK0423 16m @0.051%, WZ1131 0), bought back 4,242.876m; net +185.65m; ~67% financed.
- NBP purchases: 29 Apr op 5.0bn (offer max 5bn, 7 lines; DS1030 3.0bn; FPC0328 127m) - cumulative 123.8bn; May schedule 12/26 May (30 Apr 16:22); 12 May op 7.97bn (offer max 10bn; largest in 11 months; DS1030 2.30bn, PS1024 1.54bn, PS1026 1.51bn ...; BGK 277m) - cumulative 131.8bn. Offer announcement times not captured.
- MPC 5 May: hold, decision 17:30 (record late); dropped 'stabilises inflation at target'. Glapinski conference was FRIDAY 7 May 15:00 (not 6 May): hikes ~mid-2022 or a quarter earlier, after QE. April minutes 7 May: reserve-ratio hike motion rejected. Members: Lon, Ancyparowicz (dovish, 10 May), Gatnar (normalise; 13 May: 10-15bp in June), Kropiwnicki (no hikes to Jan 2022, 12 May), Zyzynski (one-off 10-15bp, 13 May).
- Data: flash CPI April 4.3% vs 4.0%; PMI 53.7 vs 55.0; unemployment 6.3% vs 6.2%; Q1 wage +6.6%; EC forecast GDP 4.0%, deficit 4.3%.
- Ratings: Moody's affirmed A2/stable late 30 Apr (R 05-04). Fitch (19 Mar) and S&P (~2 Apr) affirmations are baseline.
- BGK: May calendar 30 Apr; FPC0631 (WIBOR6M+0.50, 2031) offer 6 May, Catalyst admission 7 May, debut 10 May 4,183.67m + 296.2m additional; FPC1140 5m.
- GPWB: TBSP change effective 30 Apr (PS1026 in, 17 bonds), communique 28 Apr (pre-seed).
- Fiscal/politics: APK 30 Apr (GG deficit 6.9%, debt 60.0%); KPO submitted 3 May; Sejm ratified own resources 4 May evening; Senate 27 May.
- Market: 10Y ~1.70% 29 Apr (highest since Apr 2020), >1.72% 30 Apr; 11 May sell-off (5Y 1.20% 13-month high, 10Y ~1.80%); market prices 0.25% by end-2021 and ~1% end-2022 (PKO).

## Flags
- Moody's time: agency release 'late Friday'; JSON uses '2021-04-30 23:00' as an in-day placeholder (same window as the 1 May press item).
- Sejm vote 4 May placed on the vote date (R 05-05); strict first-digest dating (5 May 06:01) would give R 05-06.
- Switch offer: MoF communique not seen; 4 May 16:01 is the first dated mention (normal slot 2 days before).
- Eurostat retail (6 May) and IP (12 May) items are Eurostat re-publications of March data GUS released 21-22 Apr - do not present as new GUS data.
- Brief said Glapinski conference 6 May: it was 7 May 15:00.

## Gaps
- MoF / NBP / BGK primary communiques not retrieved (gov.pl, nbp.pl, bgk.pl); NBP offer times unknown.
- March 2021 projection fan-chart bands; autumn rating dates; 2021 budget cap 82.3bn from public record (not re-fetched); March PMI 54.3 from a later PAP recap.
- Santander Codziennik PDFs not read.
- Noncompetitive split of the 6 May switch unavailable.

## Not used / outside windows
- Post-window: 14 May GDP/CPI, 19/21 May MoF sale, WZ notice ~20 May, BGK 24 May, NBP 26 May, Senate 27 May, GPWB end-May change, June plan. Listing pages 14-17 May and the Skrot of 13 May published 14 May 06:01: titles only.
