# PIT facts 29 Jun - 14 Jul 2021 (report dates 30 Jun seed .. 15 Jul) - working notes (agent plfacts1)
Output: facts.json (same folder). Keys: mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta (template order) + `baseline` (extra key requested by the coordinator: state of knowledge at I = 29 Jun 2021 23:59).
Schema check: scripts/validate.py vs 2026-09/10/11 facts_poland_1.json -> 0 errors, 4 warnings (extra `baseline` key; switch `outstanding_before_mn (July plan)` = month-relative rename of the template's `(September plan)` key, x3).
gpwb: `stats_as_of_2021_06_25` (month-relative rename) holds TBSP only with nulls (2021 communiques print no statistics); sub-index keys (b1y3y..bwz) kept empty for schema compatibility - those indices did not exist in 2021.
Builder: scripts/build.py (reads work/txt PAP texts + 2021-master files). Helpers: listparse.py (strefainwestorow listing), h2t.py (article html -> txt with time stamp), skrot.py (PAP Skrot section filter), validate.py.

## Raw downloads
- dl/list: strefainwestorow listing p3111-3165 (15 Jul back to 16 Jun) + probes p2500/3000/3070/3090; dl/list2: p3166-3195 (31 May-16 Jun, baseline).
- dl/art + work/txt: 449 PAP items (selected by title: macro, MPC/NBP, MoF, BGK, FX/FI, Skrot, Tydzien w kraju, calendars) 31 May-14 Jul.
- dl/erste: Santander Codziennik PDFs 28 Jun, 30 Jun, 2, 6, 8, 12, 14 Jul (archive holds only every other session in this period); work/erste raw text.
- NBP API (EUR/USD fixings 25 Jun-14 Jul) read inline, not saved.

## Windows
R 30 Jun = 29 Jun; R 1 Jul = 30 Jun; R 2 Jul = 1 Jul; R 5 Jul = 2-4 Jul; R 6 Jul = 5 Jul; R 7 Jul = 6 Jul; R 8 Jul = 7 Jul; R 9 Jul = 8 Jul; R 12 Jul = 9-11 Jul; R 13 Jul = 12 Jul; R 14 Jul = 13 Jul; R 15 Jul = 14 Jul.

## Timestamps
- PAP article times exact (article page `<time>`). PAP Skrot evening digests (17:55-19:22) = upper bound; morning re-issue 06:02 next day used only for the BGK EUR bond.
- Santander Codziennik CreationDate is UTC in the raw string (e.g. 06:48 UTC) -> CEST +2h (08:48).
- ISBnews via inwestycje.pl = WordPress post time (upper bound), as in quasi_master.
- gov.pl plans: page date only; PDF CreationDates (29 Jun 20:57/21:02) precede publication; PAP article 30 Jun 15:29 = time used.

## Access tips (8 Dec 2026)
- strefainwestorow listing `?page=N`, ~30 items/page, ~2-3 pages per session in mid-2021: 14 Jul = p3113-3116; 13 Jul = p3116-3118; 12 Jul = p3118-3120; 9 Jul = p3120-3123; 8 Jul = p3123-3126; 7 Jul = p3126-3128; 6 Jul = p3128-3130; 5 Jul = p3130-3132; 2 Jul = p3132-3135; 1 Jul = p3135-3137; 30 Jun = p3138-3140; 29 Jun = p3140-3143; 28 Jun = p3143-3145; 1-15 Jun = p3166-3195. First pass with xargs -P12 left ~10% empty pages/articles: rerun loops until no file <5k.
- Article bodies complete (no paywall) incl. tables; PAP Biznes interviews of MPC members (Zubelewicz 30 Jun) sometimes only in the Skrot.
- No PAP article for the Polish manufacturing PMI (Skrot only) or for the 9 Jul switch result (Skrot 18:23 only).
- erste.pl archive: items 06-2021/07-2021 every other session; PDFs direct download OK.
- nbp.pl blocked (not retried); bankier/money not needed.

## Key findings (R = first report)
- MoF Q3 + July plans (30 Jun, R 1 Jul): Q3 1-2 sales PLN 4-13bn + 3-4 switches (2021/22 buybacks); July: switch 9 Jul (sells OK0423/PS1026/WZ1126/WZ1131/DS0432; buys back PS0721 15,370m, DS1021 13,304m, PS0422 35,213m outstanding) and one sale 23 Jul PLN 4-8bn; no T-bills. Skuza: ~75% financed, ~148bn cash.
- 9 Jul switch: offer PAP 7 Jul 15:05 (R 8 Jul); result Skrot 9 Jul 18:23 (R 12 Jul): sold 5,472.674m (demand 6,501.1m; OK0423 0.394%, PS1026 1.375%, DS0432 1.815%, WZ1126 1,448.3m, WZ1131 1,867.7m) + ZG 1.375m; bought back PS0721 3,659.4m @100.058, DS1021 778.3m @101.638, PS0422 811.5m @101.761 = 5,249.156m; ~76% financed.
- MPC 8 Jul (R 9 Jul): hold (0.10%); statement at a record-late 18:15; projection bands CPI 3.8-4.4/2.5-4.1/2.4-4.3, GDP 4.1-5.8/4.2-6.5/4.1-6.5; Inflation Report 12 Jul (R 13 Jul): central CPI 4.2/3.3/3.4, GDP 5.0/5.4/5.3 (March: CPI 3.1/2.8/3.2, GDP 4.1/5.4).
- June minutes 9 Jul 14:02 (R 12 Jul): 15bp hike motion rejected; 'near term' hold. Glapinski conference 9 Jul 15:00 (R 12 Jul): three conditions; QE ends before hikes; CPI >3.5% only in 2021.
- Glapinski Salon24 (2 Jul 13:34) and FT (Sun 4 Jul) -> R 5 Jul; markets: yields +5-6bp on 5 Jul.
- MPC members in windows: Gatnar 30 Jun (15bp hike), Zubelewicz 30 Jun (1.5% understandable), Ancyparowicz 13 Jul TV / 14 Jul PAP. NBP VP Kightley 14 Jul (hiking now a big mistake). Kotecki/Dabrowski were NOT MPC members in 2021.
- NBP QE: July schedule 30 Jun 16:08 (one op 16 Jul, outside part 1); totals 135.8bn nominal (76.45 Treasuries + BGK 39.6 + PFR 19.8), 142.2bn at cost (12 Jul). No NBP purchase operation was announced or held 29 Jun-14 Jul.
- BGK: 30 Jun FPC tender 1,432.846m (+145.9m) at 1,547.846m demand (R 1 Jul); July plan 14/28 Jul; EUR 500m 10Y eurobond 0.607% (communique 1 Jul; R 2 Jul, alt R 5 Jul); 2021 FPC cap raised to 39.7bn (2 Jul 10:44); 14 Jul tender 1,223.193m (+160m) at 1,723.193m (R 15 Jul); 27.02bn issued YTD (13 Jul). PFR: nothing in windows.
- Data: CPI flash 4.4% vs 4.6% (10Y -16bp to 1.65%); PMI 59.4 vs 57.0; unemployment 6.0% vs 5.9%; May C/A +60m vs +1,418.5m; reserves EUR 134.1bn.
- Market: DS1030 1.81 (29 Jun) -> 1.65 (30) -> 1.62 (1 Jul) -> 1.67 (2) -> 1.74 (5) -> 1.68 (6) -> 1.65 (7, 8) -> 1.66 (9) -> 1.67 (12) -> 1.68 (13) -> 1.69 (14 Jul); OK0423 0.344 -> 0.387; EUR/PLN 4.516 -> 4.575 (intraday 4.593 on 14 Jul). Pricing: Santander 30 Jun ~40bp by end-21 / 140bp in 2Y; Pekao 8 Jul FRA ~10bp end-21, ~75bp 2022; NBP survey ref 0.42% end-22.
- GPWB: TBSP change effective after 30 Jun (R 1 Jul): no entries/exits, units PS0422/PS1026/OK0423; next change 30 Jul.
- WZ: no notice; WZ0124/WZ0126 0.25% to 25 Jul (notice ~22 Jul, part 2).
- Non-market: OP0423 (2,235m, 18 Jun) admitted to GPW 30 Jun, assimilated into OK0423 6 Jul; OH0423 550m to public media 1 Jul, assimilated 12 Jul.

## Flags
- BGK EUR bond: communique 1 Jul with no time; first time stamp Skrot 2 Jul 06:02 -> placed R 2 Jul (alt R 5 Jul).
- FT interview: Sunday 4 Jul publication, first PAP stamp 5 Jul 16:48 -> R 5 Jul.
- Ancyparowicz TV 13 Jul dated only by Santander 14 Jul.
- quasi_master puts the 39.7bn FPC cap in Oct 2021; PAP 2 Jul shows it raised on 2 Jul (master inconsistency).
- March projection values read from PAP's July comparison (cross-check only).
- Rating review calendar (Fitch 27 Aug, S&P 1 Oct, Moody's 29 Oct) located via later reports; outcomes not used. Spring: Fitch 19 Mar, S&P 2 Apr, Moody's 30 Apr.
- GPWB June units: master notes units are as printed, not reconciled with the MoF DB.

## Not used / outside
- 15 Jul and later: final CPI 15 Jul, core 16 Jul, NBP 16 Jul operation (ISBnews 16 Jul 15:37: FPC0328 85m, FPC0630 622.31m), Kochalski 15 Jul, 23 Jul sale, WZ notice, GPWB 28 Jul, BGK 28 Jul, Polish Deal draft.
- Web-search snippets on later MPC hikes/Hardt Aug-Oct 2021/later ratings: ignored.

## Gaps
- nbp.pl blocked: statement/report/minutes via PAP; June voting record not in windows.
- MoF switch communiques not fetched; per-line from MoF DB; no PAP headline for the result.
- PMI release time assumed 09:00 (Skrot upper bound).
- No in-window remarks found from Hardt, Kropiwnicki, Lon, Sura, Zyzynski, Kochalski.
- Hike pricing at C only from Santander/Pekao text (no FRA table extracted).
- 2021 budget deficit 82.3bn / net needs 113.5bn not re-verified; GUS July release dates approximate; Scope/DBRS not checked.
