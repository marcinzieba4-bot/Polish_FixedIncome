# Working notes: May 2021 fixings (session M05, agent "fix")
C = 29, 30 Apr; 4, 5, 6, 7, 10, 11, 12, 13, 14, 17, 18, 19, 20, 21, 24, 25, 26, 27, 28 May 2021 (21).
Fetched 2026-12-08 12:48-13:05 UTC. Later-published files were used only to read rows dated C.

Output: fixings.json (by_date x21, polstr {}, wibor6m_resets, notes x14). Validated by scripts/verify_schema.py (verify_schema.out).
Run order: scripts/cat_parse.py (dl/cat -> cat_parsed.json; dl/cat2020 -> cat2020_parsed.json), san_wibor.py (dl/san -> san_parsed.json),
build.py (-> core.json incl. cross-check list), finalize.py (-> fixings.json), verify_schema.py. WIBOR transcription: scripts/wibor_gpwb_2021.py.
All Python under python3 -I; xlrd 2.0.1 in pylib/; tesseract-ocr apt-installed (OCR check only).

## Schema check vs 2026-11 template
Same key order/types for every record kind, except the expected 2021 deviations:
- top: extra key `wibor6m_resets` (between polstr and notes); `polstr` = {}.
- wibor: `tn` added after `on`; on/sw are numbers (fixed in 2021; null only in the Oct/Nov 2026 template).
- wibor.wibid: `tn` and `1y` added (WIBID with the same tenors as WIBOR, as instructed).
- No `9m` key: GPWB had no 9M tenor in 2021 (tenors ON, TN, SW, 2W, 1M, 3M, 6M, 1Y). 2W not stored.
- fpc[notraded]: `last_trade_date` null (with last_trade_vol 0 and a distinct note) for never-traded lines.
- fpc no-trade note: template string only for FPC0427 (biznesradar checked); other lines use the same string without the biznesradar clause.

## Sources and access
- WIBOR/WIBID: https://gpwbenchmark.pl/pub/BENCHMARK/files/WIBID_WIBOR/roczne/WIBID_WIBOR_stawki_referencyjne_2021.pdf
  (listed on gpwbenchmark.pl/roczne; Last-Modified 12 Jan 2022). dane-opoznione only covers the current year.
  Scanned image PDF; page 3 = 26 Apr-22 Jun. Read visually (crops in dl/img) and by OCR after grid removal (dl/img/p3_bw.txt):
  400/400 values 26 Apr-31 May agree except one OCR sign drop (11 May WIBID 1M = -0.01 in the image).
  Monthly-average file WIBID_WIBOR_Fixing_2021.pdf: May row = rounded mean of the transcribed May rows on all 16 columns.
- Santander Bank Polska Codziennik (archived at erste.pl), own downloads in dl/san (ids 162505-162990), table 'Stawki WIBOR'
  O/N..1Y: 168/168 WIBOR values match GPWB; every change column reproduces the previous fixing. 162518 (R=4 May) headed 03.05.2021,
  values = 30 Apr. WIBID single source.
- EURIBOR: Bundesbank BBIG1 csv (Stand 07.12.2026 13:38:48), all C present.
- PRIBOR: CNB year.txt?year=2021 (idx 12/14/18), all C present.
- BUBOR: MNB bubor2.xls sheet 2021 (cols 6/9/15). No row on Mon 24 May (HU Whit Monday): bubor = 21 May fixing, date '2021-05-21', src remark.
- NBP: api.nbp.pl tables A 2021-04-26..2021-06-01; 082/A (29 Apr) .. 102/A (28 May).
- Catalyst: catalyst_YYYYMMDD.xls for every session 4 May 2020 - 31 May 2021 (271 files; lists via POST ajaxindex.php
  action=BSDailyStatistics). Header = C and Last-Modified on C (16:38-17:38 GMT) for all 21 C files.
- MoF WZ notice: gov.pl stopa-procentowa-obligacji-serii-wz-25052021---25112021 + PDF attachment (Last-Modified 20 May 2021 10:40:40 GMT).
- Failed: stooq (JS proof-of-work challenge, not bypassed), web.archive.org (reset), money.pl archive (404), bankier (403),
  biznesradar (connection resets after ~15 pages; only FPC0427 page 20 usable).

## Values (summary)
- WIBOR: ON 0.08-0.11; TN 0.10; SW 0.10-0.11; 1M 0.18; 3M 0.21; 6M 0.24 -> 0.25 and 1Y 0.25 -> 0.26 from 17 May.
  WIBID: ON -0.05..-0.09; TN -0.07..-0.09; SW -0.05/-0.06; 1M -0.01 (-0.02 on 28 May); 3M 0.01; 6M 0.04 -> 0.05; 1Y 0.05 -> 0.06 (17 May).
- EURIBOR 3M -0.529..-0.553, 12M -0.476..-0.483. PRIBOR 3M 0.36 -> 0.39; 6M 0.44 -> 0.53; 1Y 0.58 -> 0.71.
  BUBOR 3M 0.79 -> 0.85 (17 May) -> 0.91 (25 May); 12M 0.91 -> 1.11. NBP EUR 4.4806-4.5829.

## WZ reset 25 May 2021
- WIBOR 6M 17-21 May: 0.25 on each day. Used: 18/19/20 May (5th-3rd business days before 25 May) -> mean 0.25 -> coupon 0.25%
  (1.25 PLN per 1000) for WZ1122, WZ0524, WZ0525, WZ1126, WZ0528, WZ1129, WZ1131.
- MoF notice: page date 20.05.2021; PDF CreationDate 12:03 Warsaw, attachment Last-Modified 12:40:40 Warsaw -> published 20 May
  by 12:40 (upper bound), window of R=21 May. Matches floaters_master.json; time is new (master null).

## Catalyst findings
- Lines per C (quasi_master listing <= C): FPC0427, FPC0630, FPC0725, FPC0733, FPC1140, FPC0328, PFR0324, PFR0325, PFR0925, PFR0627,
  PFR0330, PFR0927, PF10927, PFR0827 (14) on every C; + FPC0631 from 11 May (first in file 11 May; coupon 0.74 = WIBOR 6M 0.24 + 0.50).
- Traded C (of 21): FPC0630 16, FPC0725 14, FPC0427 13, FPC0733 9, FPC1140 9, FPC0328 9, FPC0631 1 (21 May 10 @99.95), PFR0325 1 (11 May 2 @102.25).
- Never traded since listing: PFR0925, PFR0330, PFR0927, PF10927, PFR0827 (close = reference). PFR0324 last trade 4 Aug 2020; PFR0627 11 Feb 2021.
- Not-traded close = reference = last trade close on every bond-day (checked).
- Large/odd prints: FPC0725 11 May 10,000 and 30 Apr 5,800; FPC0630 25 May 7,369 @96.82; FPC0427 19 May 5,028; FPC0328 20 May 5,000;
  FPC0328 14 May 41 @100.49 (outlier vs 98.50/98.00); FPC0630 13 May 1,606 @96.99 (12 May 99.15, 14 May 98.40).
- No off-session FPC/PFR trade on any C. PFR nominal 1,000,000 PLN (GPW ASO), FPC 1,000 PLN (GPW RR).

## Gaps / flags
- WIBOR source is a scanned PDF (visual + OCR double read; WIBOR fully confirmed by Santander; WIBID single source).
- BUBOR C=24 May = 21 May fallback.
- biznesradar cross-check only for FPC0427 (13/13 traded C identical, no rows on no-trade days); other lines single source.
- Santander R=4 May issue headed 03.05.2021 (holiday header; values 30 Apr).
- No GPWB communiqué check for 2021 restatements (annual file dated Jan 2022 is taken as final).
