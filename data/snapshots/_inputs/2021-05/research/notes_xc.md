# notes_xc - foreign/PL sovereign yield table ("pap" block), May 2021 (session M05, agent xc)

Output: xc.json, keyed by R (21 R: seed 2021-04-30 + 20 May reports). Per R: C, source, audit_note, published, url,
data (Polska, Niemcy, USA, Wielka Brytania, Francja, Włochy, Hiszpania, Czechy, Węgry [3Y/5Y/10Y], Japonia, Portugalia, Irlandia, Turcja;
each tenor = [C close, 1 session earlier, 5 sessions earlier, 1M, 3M, 12M], LEVELS in %), flags.
Schema check (scripts in build.py tail / inline check): 21 R, key order as requested, 13 rows x 3 tenors x 6 numbers, 0 nulls.

## 1. The 2021 PAP table exists
- URL pattern in 2021 is WITHOUT the "-tabela" suffix: https://strefainwestorow.pl/wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw
  (the 2026 "-tabela" slug 404s for 2021). Same PAP Biznes/Bloomberg table: columns [date, 1D, 5D, 1M, 3M, 12M], rows PL 2/5/10, HU 3/5/10,
  CZ, TR, IE, IT, PT, ES, DE, FR, UK, JP, US 2/5/10. No row stamps in 2021 (all editions "unstamped" in the 2026 sense).
- The server is slow: non-existent dates and some existing ones time out (HTTP 000) or return 500; retries with -m 250 got every edition
  20 Apr-7 Jun (weekdays) except 13 May on the first passes (fetched on the 3rd try). dl/tab/*.html, parsed into paptab_raw.json (scripts/paptab.py).
- Publication times (page datetime, Warsaw): 29.04 07:36 | 30.04 07:36 | 03.05 08:32 (PL holiday) | 04.05 07:32 | 05.05 07:22 | 06.05 07:34 |
  07.05 07:34 | 10.05 07:32 | 11.05 08:02 | 12.05 07:42 | **13.05 09:04** | 14.05 07:32 | 17.05 07:40 | 18.05 07:38 | 19.05 07:31 | 20.05 07:40 |
  21.05 07:46 | 24.05 07:31 | 25.05 08:01 | 26.05 07:46 | 27.05 07:34 | 28.05 07:38 | 31.05 08:11.

## 2. What the current column is (scripts/xcheck.py, hist_conflicts.log)
- Consecutive-edition check (edition N current = edition N+1 1D col): holds for every PL/CEE/TR/euro/UK row on regular days -> current col = C close
  (previous weekday close). JP and US rows are live R-morning quotes (current != next edition's 1D) -> not used (see 4).
- **3 May edition (08:32, Polish holiday)**: euro/CEE/TR/UK rows are live 3 May quotes (after 08:00 open); its 1D col = 30 Apr close. PL row = 30 Apr close.
- **4 May edition**: foreign current col = 3 May closes (after C = 30 Apr); PL row identical to the 3 May edition (no PL session 3 May).
- **13 May edition (09:04, Ascension Day)**: PL/HU/UK/TR rows regular (current = 12 May close, = 14 May edition 1D col); euro-area (DE, FR, IT, ES, PT, IE)
  and CZ rows live 13 May intraday (their 1D col = 12 May close).
- Small conflicts for 30 Apr closes between the 3 May edition 1D col and the 4 May edition 1D col (HU 10Y 2.72 vs 2.74, CZ 2Y/5Y, IE 2Y/5Y 1bp):
  the earlier-published value (3 May edition) is used.

## 3. Construction per R
- Regular R (19 of 21): the R edition (published 07:22-08:11 on R, pre-open) used as published for PL/euro/CEE/TR/UK rows.
- **R 4 May (C 30 Apr)**: PL as published (4 May edition). Foreign rows rebuilt: C close = 30 Apr (3 May edition 1D col), 1D = 29 Apr (30 Apr edition
  current), 5D = 23 Apr (26 Apr edition current), 1M/3M/12M = 4 May edition cols (they are relative to 3 May, one session after C). Flagged.
- **R 13 May (C 12 May)**: PL/HU/UK/TR as published in the 13 May 09:04 edition (published 4 min after 09:00; only C-dated values read). Euro/CZ rows:
  [13 May edition 1D col (=12 May), 11 May close (12 May edition), 5 May close (6 May edition), 1M/3M/12M of the 13 May edition (relative to 13 May)]. Flagged.
- USA = US Treasury daily par yield curve (home.treasury.gov daily-treasury-rates CSV 2020+2021; 2 Yr / 5 Yr / 10 Yr), Japonia = MoF JGB curve
  (mof.go.jp jgbcme_all.csv; 2Y/5Y/10Y, 3 decimals): [obs on/before C, previous obs, 5th previous obs, last obs <= C-1M, <= C-3M, <= C-12M].
  Cross-check PAP 1D col (prev close) vs official (xcheck_usjp.log, 34 editions): US mean -0.3/-0.8/-0.9bp (max |3|bp); JP mean +0.8/+0.6/+0.1bp
  (one PAP glitch: 30 Apr edition JP 2Y 1D -0.03 vs MoF -0.13).

## 4. Polish rows = Bloomberg PL generics (plbench.log; PAP C close minus BondSpot fixing of C, master fixing_history)
- 2Y ~ OK0423 (+1..+7bp, mean +3.6; PS0123 mean 0 but -5..+6); 5Y ~ **DS0726** (0..+3bp; PS1026 -4..-11bp); 10Y ~ DS1030 (-3..+3bp).
  No benchmark roll visible in May (the 11 May +20bp 5Y jump is a market move: PS1026 fix +16bp on the day).

## 5. Holidays
- 3 May (PL Constitution Day, UK bank holiday): see R 4 May. UK row = 30 Apr close (Bloomberg carried it to 3 May).
- JP: Showa Day 29 Apr (R 30 Apr: MoF 28 Apr close carried), Golden Week 3-5 May (R 5 May, R 6 May: 30 Apr close carried). Flagged.
- Ascension 13 May (C of R 14 May): euro rows printed small/zero changes; used as published, flagged.
- Whit Monday 24 May (C of R 25 May): HU row of the 25 May edition is an exact copy of the 24 May edition (21 May close carried); flagged.
  DE/FR/CZ etc. printed 24 May values (used). UK 31 May holiday is R only, no effect.

## 6. Data-quality flags / gaps
- Turcja 2Y: 17.20 stale Bloomberg print in every edition 4-18 May (1D col fixed at 17.33); kept as published, flagged.
- "all tenors unchanged vs 1D" auto-flags (R 14 and 17 May for some rows) = possible carry/stale prints.
- No nulls. 1M/3M/12M for R 4 May and R 13 May rebuilt rows are one session off (relative to R-edition date), flagged.

## Files
dl/tab/*.html (PAP editions 20 Apr-7 Jun), dl/off/ust2020.csv, ust2021.csv, jgbcm_all.csv; paptab_raw.json; hist_conflicts.log; xcheck_usjp.log;
plbench.log; scripts/paptab.py, xcheck.py, build.py (python3 -I scripts/build.py rebuilds xc.json), plbench.py.
