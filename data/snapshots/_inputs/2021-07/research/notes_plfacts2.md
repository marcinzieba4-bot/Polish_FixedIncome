# PIT facts 15-29 Jul 2021 (report dates 16-30 Jul) - working notes (agent jul_plfacts2)

Output: `facts.json`. Keys and order: mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta. The schema is the one in 2026-09 `facts_poland_2.json`, with the month-relative keys renamed aug->jun (`changes_vs_jun`, `jun_official_stats`, `jun_reference`; unit_changes `{jun, jul, diff}`).
- `gpwb.indices` holds only `TBSP.Index`: in 2021 GPW Benchmark published no other Treasury index (2021-master README).
- Official stats are null: the 2021 communique has no statistics page, and `n` = 17.

Builder: `scripts/build.py`, with `build_facts.py` (the facts list) and `common.py` (URL/window helpers).
Helpers:
- `listparse.py`: strefainwestorow listing -> `work/idx.json`.
- `h2t.py`: article html -> txt.
- `skrot2.py`: Poland lines of the PAP Skrot.
- `oh.py`: MoF DB rows.

`validate.py` checks the output against the 2026-09 template. Result: 0 errors, 1 warning (gpwb has TBSP.Index only).

Windows: R16=15 Jul, R19=16-18, R20=19, R21=20, R22=21, R23=22, R26=23-25, R27=26, R28=27, R29=28, R30=29 Jul.

## Sources / access (8 Dec 2026)
- strefainwestorow listing `wiadomosci?page=N`: 15-29 Jul 2021 = p3081-3113 (30 Jul starts p3087; 9 Jul ends p3122).
  - p3106 dropped on the first pass; it was re-fetched.
  - 1,350 items were indexed; 174 macro/FI items were fetched (`dl/art`, `dl/txt`).
- The PAP feed in strefainwestorow is a SUBSET. It has no MoF auction-offer article, no NBP minutes, and no Glapinski DGP or Zubelewicz Bloomberg article (these appear only in the Skrot digests).
  - MPC statements were cross-located with the PAP compilation of 7 Sep 2021 ("Zestawienie wypowiedzi czlonkow RPP"). That page is post-window and was used only to find and date the in-window statements.
- Santander Bank Polska "Codziennik" (erste.pl archive): ids 163306-163349 for 15-29 Jul. The PDFs are in `dl/erste`.
  - CreationDate 08:28-09:10 CEST on day D -> window D.
- inwestycje.pl (ISBnews) WordPress `datePublished` is UTC. Converted times:
  - MoF offer 21 Jul 15:27:56 CEST.
  - Additional sale 23 Jul 14:49:36.
  - BGK offer/results/additional 26 Jul 15:27, 28 Jul 12:26, 16:21 (quasi_master).
- gov.pl WZ notice: page dated 22.07.2021. The PDF (attachment 17ad2d7b) has CreationDate 22 Jul 10:33:43 CEST and Last-Modified 10:36:50 CEST.
- MoF DB `Obligacje_Hurtowe.xlsm` (d12c559c, Last-Modified 25 Nov 2026) gives the non-competitive amounts and the additional-sale offer: PodazMin 858m.
- GPWB: no reply from this container. The PDF and metadata come from `2021-master/research/index_pdf` and `notes_index.md`.
- Not reachable: nbp.pl (HTTP 403), bankier/BI (not tried, blocked per brief).

## Key findings
- MoF 23 Jul sale (the only July sale; 9 Jul switch = part 1):
  - Offer 4.0-6.5bn (plan 4-8bn), first dated ISBnews 21 Jul 15:27 -> R22.
  - Sold 6,500.2m at 8,831.2m demand (cover 1.36): PS1026 4,591.2m @95.56 (1.126%), WZ1126 800 @100.082, WZ1131 425 @99.693, DS0432 356 @100.602 (1.687%), OK0423 328 @99.44 (0.322%).
  - Additional sale 294.2m (offer 858m). Result PAP 11:40 -> R26.
  - Financing 75% end-June -> ~79%.
- August plan: not in the windows (30 Jul). PKO expected it on Friday.
- WZ0124/WZ0126 coupon 0.25% for 25 Jul 2021-25 Jan 2022 (fixings 19-21 Jul all 0.25%) -> R23.
- NBP outright buy 16 Jul (PAP 14:38 -> R19): 4,364.31m of up to 10bn.
  - POLGBs 3,657m: PS1024 2,328.5, DS0725 803.5, PS1026 205, DS0726 145, DS0727 145, DS1030 30.
  - BGK 707.31m: FPC0630 622.31, FPC0328 85.
  - Programme total 140.2bn.
- BGK 28 Jul FPC tender: 1,083.2m at 2,205.8m demand + 75.3m additional (offer 26 Jul 15:27 -> R27; result -> R29). No PFR activity.
- GPWB TBSP.Index change of 30 Jul: published 28 Jul (not 27) -> R29.
  - No entries or exits.
  - Units: PS1026 +6.30m, OK0423 +3.66m, PS0422 -0.81m.
  - OK0423 +2,235m is unreconciled with the MoF DB (flagged).
- DS1021: last BondSpot fixing 23 Jul. No dated communique was found.
- PAP benchmark change 28 Jul: 2Y OK0423 -> DS1023, 10Y DS1030 -> DS0432. This caused an apparent long-end jump: DS0432 1.68% vs DS1030 1.50% the day before.
- MPC in-window statements:
  - Kochalski 15 Jul.
  - Lon 19 Jul and 26 Jul (dovish).
  - Glapinski: DGP 20 Jul, Sejm 22 Jul (transitory).
  - Zubelewicz 21 Jul (hike needed).
  - June voting record 22 Jul 14:08 (Gatnar/Hardt/Zubelewicz for +15bp).
  - Gatnar 29 Jul (+15bp).
  - Kotecki was not an MPC member in 2021.
  - No July minutes in the windows (published 26 Aug).
- Data vs PAP consensus (June):
  - CPI 4.4 (= flash); core 3.5 (PKO 3.6).
  - Wages 9.8 vs 9.4; employment 2.8 vs 2.7.
  - Industry 18.4 vs 18.9; PPI 7.0 vs 6.9.
  - Construction 4.4 vs 7.1; retail 8.6 vs 8.6.
  - M3 7.4 vs 7.5; unemployment 5.9 vs 5.9.
  - July CPI flash consensus 4.7 (release 30 Jul, outside).
- Fiscal:
  - Budget surplus after June: >25bn (PM 19 Jul), then 28bn (MoF 29 Jul).
  - ST debt 1,133.6bn.
  - Polish Deal tax package 26 Jul: reliefs ~20bn, net budget cost 8bn; OSR -7.135bn for 2022; consultations to 30 Aug.
  - Minimum wage 2022 draft 3,000. KPO talks done at operational level (22 Jul).
- Bank and market views:
  - Hike pricing cooled (PAP weekly 26 Jul; ING 22 Jul) and revived before CPI (Kurtek 29 Jul).
  - Santander: CPI ~4.5% uncomfortable for the MPC, members turning hawkish; PLN-negative (EU dispute, CHF hearing 2 Sep).
  - PKO Trzciolek: yields up as the base case.
- Market path (PAP 10Y): 1.66 (15 Jul) -> 1.64 (16) -> 1.50 (19) -> 1.48 (20) -> 1.55 (21) -> +2-3bp (22) -> ~1.54-1.57 (23) -> 1.51 (26 Jul 15:10) -> DS0432 1.68 (28) -> higher on 29 Jul.
  - EUR/PLN NBP fixings: 4.5777, 4.5865, 4.5877, 4.5983, 4.5983, 4.5773, 4.5747, 4.5858, 4.5936 (PAP 28 Jul 15:29), 4.5866.
- No sovereign rating action in the windows.

## Not used / outside the windows
- 30 Jul items fetched by the listing/fetch step and NOT used: July CPI flash, MoF August plan and 79% statement, NBP August purchase plan, foreign holdings for June, Santander 30 Jul, PAP 30 Jul FX/FI.
- The 7 Sep PAP compilation of MPC statements, the bank.pl 26 Aug minutes article, and web-search hits on later 2021 events were used only to locate and date documents.

## Gaps
See `meta.gaps`. The main ones:
- OK0423 unit discrepancy.
- The NBP offer time is unknown.
- The gov.pl MoF communiques for the FX account, ST debt and budget are not retrieved (Skrot upper bounds are used).
- The DGP and Bloomberg interview times are unknown.
- No core-CPI PAP consensus.
- The GPWB page was not re-fetched.
