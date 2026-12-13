# Working notes: June 2021 PAP cross-country table and PAP close (agent "pap"; R 31 May entry + 21 June R; C 28 May - 29 Jun)

Output: pap.json in this folder, keyed by R (22 R). Each R holds `C`, optional `flags`, `pap_table`, `pap_close`, with the 2026 key order and types
(curves_pap_1/2.json of 2026-11; the IRS/FRA/Erste keys belong to agent "curves" and are not in this file).

## Schema check
scripts/schema_check.py (schema.log): top-level order (C, flags, pap_table, pap_close), pap_table keys, row codes and order (PL HU CZ TR IE IT PT ES DE FR UK JP US),
row keys (optional `note` last), pap_close keys, leaf types vs the template union. **vs 2026-11 + 2026-02 curves_pap_1/2 (40 R): 0 errors.** Against 2026-11 alone,
the only difference is `pap_close.bonds.*` = number (Nov templates are all null; Feb 2026 templates carry numbers). **Notice (by design): bonds keys are the 2021
benchmarks `OK0423`, `DS0726`, `DS1030` instead of the 2026 `OK0128`, `PS0131`, `DS1035`** (the builder passes pap_close through untouched).
scripts/sim_builder.py replays the PAP part of build_specs_nov.py (live rows dropped, after_C -> [d1, None] + arr[2:], stamps -> "not stamped") and asserts that the
first column written equals each row's c_close and that pap_close numbers are numeric: OK for all 22 R, 11 PLN rows each (sim_builder.log). No alt edition key.

## Sources and access
- **PAP Biznes "Rentowności obligacji wybranych państw" (Bloomberg) exists in 2021** at
  https://strefainwestorow.pl/wiadomosci/YYYYMMDD/rentownosci-obligacji-wybranych-panstw (no "-tabela" suffix). One edition every weekday incl. 3 Jun (PL holiday).
  Same layout as 2026: header "Kraj / Obligacje / Rentowność / <YYYY-MM-DD> / 1D / 5D / 1M / 3M / 12M", HU 3Y, rows PL HU CZ TR IE IT PT ES DE FR UK JP US;
  footer "Rentowności dla typowych obligacji, podane za agencją Bloomberg." **No stamp column in any 2021 edition** (stamp null). So the table did not have to be
  built from historical closes; `url`/`published` point at the PAP edition.
- Saved: dl/tab/YYYYMMDD.html (editions 26 Apr, 27 Apr, 26 May - 9 Jul), parsed by scripts/paptab.py -> paptab_raw.json.
- PAP "DZIEŃ NA FX/FI" pieces: dl/fx/ (all pieces 26 May - 2 Jul; 55 files), parsed by scripts/fxfi.py -> fx_raw.json (fxparse.log).
- strefainwestorow listing https://strefainwestorow.pl/wiadomosci?page=N (8 Dec 2026, 30 items/page): p3000 = 16 Sep 2021, p3120 = 9 Jul, p3137 = 30 Jun,
  p3159 = 18-21 Jun, p3171 = 11-14 Jun, p3183-3184 = 7 Jun, p3196 = 28-31 May, p3205 = 26 May. Links: dl/links.txt. The server is slow (20-60 s/page, 502s);
  one piece (16 Jun 09:30) was missing from my listing and taken from the plfacts agents' listing. 7 Jun re-listed (dl/list2) to confirm there is no afternoon piece.
- Cross-checks only: BondSpot fixing yields from 2021-master/fixing_history_2020-08-24_2021-12-30.json; Bundesbank BBSIS daily Bund yields (dl/bbk, not used
  in the output: its day-to-day changes do not line up with Bloomberg generics). stooq.pl serves a JavaScript proof-of-work page to curl (not used, not bypassed).

## A. pap_table (scripts/build.py, overrides from scripts/mk_overrides.py -> overrides.json; build.log)
- R editions (published, CEST): 31/05 08:11; 01/06 07:38; 02/06 07:54; 04/06 07:40; 07/06 07:46; 08/06 07:31; 09/06 07:40; 10/06 07:34; 11/06 07:42; 14/06 07:02;
  15/06 06:50; 16/06 07:10; 17/06 07:04; 18/06 07:14; 21/06 07:02; 22/06 07:18; 23/06 07:28; 24/06 07:04; 25/06 07:08; 28/06 07:06; 29/06 07:06; 30/06 07:06.
  All before 09:00 of R.
- As-of model (as in 2026): EU/CEE/TR/UK rows: current = close of the previous weekday (= C), 1D = the session before, 5D = a week before. Each row note records
  whether the current col reappears as the next edition's 1D col and the edition a week later's 5D col (scripts/livecheck.py, xcheck.py; later editions are read
  only to confirm the date of a C value). JP/US: live by default (14:xx JST Tokyo session / UST Asian trading), c_close = 1D col, unless every moved tenor
  reappears as the next edition's 1D col (then current = C close: JP on 8, 9, 11, 15, 18, 25 Jun R; US on 7 Jun R). JP/US are not used by the builder.
- PL generics: Bloomberg PL 2Y/5Y/10Y track OK0423 (+2..+6bp over the BondSpot fixing), DS0726 (+1..+4bp), DS1030 (0..+2bp) = the PAP FX/FI benchmarks.
  Each PL note gives C close vs BondSpot fixings vs the last PAP quotes of C.
- **R 4 Jun (C 2 Jun; 3 Jun Corpus Christi):** 4 Jun edition: HU, CZ, TR, IE, IT, PT, ES, DE, FR, UK current = 3 Jun close -> after_C, d1 = 1D col = 2 Jun close
  (equal to the 3 Jun edition's current col for HU/CZ/TR/IE/IT/UK; for PT/ES/DE/FR equal to the 3 Jun edition's 1D col, because that edition, published 08:34 on
  the holiday, carries live 3 Jun euro-area quotes). PL row = exact copy of the 3 Jun edition's PL row (current = 2 Jun close; not after_C). JP/US live with d1 =
  3 Jun close, c_close from the 3 Jun edition 1D col (JP -0.12/-0.09/0.08, US 0.14/0.79/1.59). No alt edition (the 3 Jun edition is part-live). Flagged.
- **R 1 Jun (C 31 May: UK Spring Bank Holiday, US Memorial Day):** UK current = 1D = 28 May close carried; US live, d1 = 28 May close carried. Flagged.
- **R 29 Jun:** PL 2Y and 10Y arrays are unrolled copies of the 28 Jun edition (current 0.38/1.83 = the 28 Jun close per the 30 Jun edition 1D col, but 1D..12M
  one session stale: 1D 0.35/1.78 = 24 Jun). 5Y array is current. Flagged. R 28 Jun PL note explains the same copy from the other side.
- **TR 2Y generic stale/irregular all month:** the next edition usually repeats the 1D value instead of the current one (e.g. 18.08 vs 18.05 for 4-14 Jun);
  noted in each affected TR row ("C close uncertain"); 5Y/10Y verify. Not flagged (TR is peripheral).
- 2 Jun R: euro-area current cols differ from the 3 Jun edition's 1D col (live 3 Jun edition) but equal the 9 Jun edition's 5D col (verified, noted).
- 5D col: Bloomberg's 5D in the 3 and 4 Jun editions skips 31 May (UK/US holiday); not used for verification of those rows.

## B. pap_close (last PAP "DZIEŃ NA FX/FI" piece on C)
- Benchmarks in every piece 26 May - 2 Jul 2021: **2Y OK0423, 5Y DS0726, 10Y DS1030** (not PS1026). bonds = {OK0423, DS0726, DS1030}. FX: EUR/PLN, USD/PLN of the
  same (first) column. Two pieces per day as a rule (morning ~09:30-10:00 with the previous evening's column; afternoon 15:30-18:00).
- Pieces used (C: published, quote time, OK0423/DS0726/DS1030, EUR/PLN, USD/PLN): 28/05 16:26 (16:00) 0.267/1.27/1.87 4.4840 3.6862; 31/05 17:02 (16:42);
  01/06 17:32 (16:58); 02/06 16:34 (16:10); 04/06 17:04 (16:44); **07/06 09:54 (09:42, morning)**; 08/06 16:52 (16:33); 09/06 18:01 (17:38); 10/06 16:18 (16:00);
  11/06 17:20 (16:52); 14/06 15:52 (15:34); 15/06 16:28 (16:09); 16/06 16:16 (16:02); 17/06 16:16 (15:53); 18/06 16:32 (16:12); 21/06 16:26 (16:13);
  22/06 16:40 (16:20); 23/06 15:52 (15:34); 24/06 16:12 (15:52); 25/06 17:30 (16:22); **28/06 16:28 (16:04)**; 29/06 15:58 (15:43). All quotes within 0-2bp of the
  BondSpot fixings except C 29 Jun (15:43 quotes +1/+3/+4bp vs fixings 0.33/1.39/1.77; Bloomberg C close 0.36/1.40/1.76; noted, below the 5bp flag rule).
  R 8 Jun: the morning quotes are within 2bp of the fixings but 5/4/3bp below Bloomberg.
- **R 8 Jun (C 7 Jun): no afternoon piece on strefainwestorow** (listing re-read). pap_close = the 09:54 morning piece, flagged (5/4/3bp below Bloomberg C close).
  Its note quotes, as a cross-check only, the "poniedziałek 15.38" column of the 8 Jun 09:44 piece (published after I).
- **R 29 Jun (C 28 Jun):** the 16:16 piece was published without a table; the 16:28 re-publication (URL "-0") carries it. OK0423 0,35* and DS1030 1,83* with
  footnote "*dane z 28.06.2021" (C-dated), but the 10:00 piece showed the same values with "*Dane z 25.06": possibly carried last quotes (noted, not flagged;
  fixings 0.35/1.82).
- Asterisk footnotes in morning pieces ("*Dane z 26 maja", "*dane z 28 maja", "*dane z 16.06.2021", "*Dane z 25.06") only touch the previous-day columns of the
  pieces used, never the first column, except R 29 Jun above. build.py flags a starred first-column value whose footnote is not dated C (none occurred).

## Flags (pap.json `flags`)
- R 1 Jun: UK/US holiday on C (UK row carried, US d1 carried).
- R 4 Jun: Polish holiday 3 Jun; 10 after_C rows, no alt edition; JP/US c_close from the 3 Jun edition.
- R 8 Jun: pap_close is a morning piece (no afternoon piece on C).
- R 29 Jun: PL 2Y/10Y arrays unrolled (1D..12M one session stale).

## Gaps
- US row: left to the coordinator's Treasury curve (31 May: no Treasury session). JP rows are informational only.
- No other 2021 cross-country source was needed; nothing in the output is built from undated data.
