# Working notes: June 2021 fixings (agent "fix")
C = 28 May; 31 May; 1, 2, 4, 7, 8, 9, 10, 11, 14, 15, 16, 17, 18, 21, 22, 23, 24, 25, 28, 29 Jun 2021 (22).
All pages were fetched 2026-12-08 between 12:45 and 13:10 UTC. Later-published files were used only to read the rows dated C. Times are Warsaw (CEST).

Output (same folder): fixings_jun.json. It uses the schema of 2026-11/research/fixings.json and is checked by scripts/verify_schema.py (output in verify_schema.out).
- Top keys by_date / polstr / notes. Every record kind has the template key set in the template key order. The only added keys are wibor.tn and wibor.wibid.tn, placed after "on".
- Type differences vs the November 2026 file:
  - wibor.on/sw and wibid.on/sw are float, because 2021 has real values. November 2026 had null there.
  - fpc[notraded].last_trade_date and last_trade_vol are null in 104 records (lines with no session trade since listing, see below).
- 22 by_date entries; polstr = {} (no POLSTR in 2021); 16 notes. RESULT PASS (key sets and order).
- DOWNSTREAM: wibor.tn is new. Consumers must handle last_trade_date = null for PFR0925/PFR0927/PF10927/PFR0827 (all C) and PFR0330 (C <= 21 Jun).

Run order (all python3 -I; xlrd 2.0.1 is in pylib/, installed with pip --target):
erste_list.py, parse_erste.py (pdftotext -layout in txt/), cat_parse.py, build.py (writes core_jun.json + checks.txt), finalize.py (writes fixings_jun.json), verify_schema.py.
Hand input: gpwb_2021_transcribed.tsv.

## Sources
- WIBOR/WIBID PRIMARY: https://gpwbenchmark.pl/pub/BENCHMARK/files/WIBID_WIBOR/roczne/WIBID_WIBOR_stawki_referencyjne_2021.pdf (linked from https://gpwbenchmark.pl/roczne).
  - HTTP 200 at 12:51 UTC: gpwbenchmark.pl was reachable from this container, contrary to the brief.
  - The PDF (CreationDate 2022-01-12) is an 8-page image-only scan with no OCR available. The rows dated 27 May-29 Jun (page 3 bottom, page 4 top) were transcribed by eye from 300-dpi crops, and the ON/TN/SW block was read twice.
  - Columns: WIBID/WIBOR ON, TN, SW, 2W, 1M, 3M, 6M, 1Y. There is no 9M column in 2021.
  - dl/gpwb/WIBID_WIBOR_Fixing_2021.pdf (1 page, image) was downloaded but not used.
- WIBOR cross-check: Santander Bank Polska daily (Codziennik), archived at erste.pl. The issue used is the first one published after C. Table "Stawki WIBOR" (8 tenors, WIBOR only, value + bp change).
  - All 176 values match the transcription (22 C x 8 tenors). Value minus change equals the previous fixing on every tenor, so the WIBOR side is confirmed.
  - The WIBID side is single source.
  - Ids: 162990, 162999, 163002, 163003, 163006, 163021, 163025, 163060, 163087, 163106, 163136, 163215, 163216, 163220, 163222, 163226, 163228, 163229, 163233, 163237, 163251, 163254. The chain base is 162988.
  - The FX "fixing" column equals NBP table A of C for EUR and USD on all 22 C.
- stooq.pl: not used. It returns a JavaScript proof-of-work page to scripts, which I did not get around. money.pl (404), bankier (Cloudflare 403) and biznesradar (no WIBOR symbols) were also unusable.
- EURIBOR: Bundesbank BBIG1 csv (M01/M03/M06/M12, startPeriod 2021-05-20, endPeriod 2021-07-05; "Stand vom 07.12.2026 13:38:48"). Values exist on all C.
- PRIBOR: CNB year.txt?year=2021. The 2021 file has empty PRIBID fields; idx 12/14/18 = 3M/6M/1Y.
- BUBOR: MNB bubor2.xls, sheet 2021, cols 6/9/15 (Last-Modified 2026-12-08 10:00 GMT).
- NBP: api.nbp.pl tables A 2021-05-25..2021-07-01. Tables 102/A (28 May)..123/A (29 Jun), with no table on 3 Jun.
- Catalyst PRIMARY: gpwcatalyst.pl/pub/CATALYST/statystyki/statystyki_dzienne/catalyst_YYYYMMDD.xls (.xls only in 2021; .xlsx gives 302).
  - 274 sessions from 28 May 2020 to 30 Jun 2021 were downloaded, so that the last trade of the rarely traded PFR lines could be found.
  - Holidays had no file (302): 11 Jun 2020 and 3 Jun 2021, among others.
  - The 'statystyka' header date = C on all 22 C. Turnover is in thousands of PLN and includes accrued interest; it is stored ×1000 as turnover_pln.
- Catalyst cross-check: biznesradar notowania-historyczne pages FPC0427,20; FPC0630,25; FPC0733,20; FPC1140,25; FPC0328,18-19; FPC0631,26; and PFR0627/PFR0330/PFR0927/PF10927/PFR0827 (page 1).
  - 54/54 traded bond-days are identical (O/H/L/C/volume), and there is no biznesradar row on any untraded C.
  - FPC0725, PFR0324, PFR0325 and PFR0925 have no biznesradar page (404), so they are single source.

## Values and flags
- WIBOR is flat:
  - 3M 0.21, 6M 0.25, 1Y 0.26 and SW 0.10 on every C.
  - 1M 0.18, but 0.17 on 28-29 Jun.
  - TN 0.10, but 0.09 on 29 Jun.
  - ON 0.07-0.11.
- WIBID: 1M -0.02, 3M 0.01, 6M 0.05; ON -0.09..-0.06; TN -0.08..-0.06; SW -0.06..-0.05.
- PRIBOR jumps 23->24 Jun (3M 0.46->0.66) after the CNB hike of 23 Jun. BUBOR jumps 22->23 Jun (3M 0.95->1.04) after the MNB hike of 22 Jun. Both are C-dated fixings.
- Brief correction: Codziennik issues DO exist on 10 Jun (163060), 21 Jun (163222) and 25 Jun (163233). Stamps are 08:45-09:39 Warsaw.
- 163003 (4 Jun) is headed 03.06.2021 (PL holiday) and carries the 2 Jun WIBOR and fixing.
- 15 listed lines are in fpc, PFR lines included: FPC0427, FPC0630, FPC0725, FPC0733, FPC1140, FPC0328, FPC0631, PFR0324, PFR0325, PFR0925, PFR0627, PFR0330, PFR0927, PF10927, PFR0827. Every one has a Catalyst row on every C.
  - FPC0631 is a WIBOR floater: its price is not comparable with the fixed lines.
  - PFR1227/PFR0228 are unlisted.
- Traded C counts: FPC0427 14, FPC0630 14, FPC0725 15, FPC0328 10, FPC0733 8, FPC1140 7, PFR0330 1 (22 Jun).
- Not traded on any C:
  - FPC0631 (last trade 21 May 2021 at 99.95)
  - PFR0324 (4 Aug 2020, 102.19)
  - PFR0325 (11 May 2021, 102.25)
  - PFR0627 (11 Feb 2021, 103.00)
- No line traded on 10 Jun.
- Never traded since listing (by C): PFR0925, PFR0927, PF10927, PFR0827, and PFR0330 before 22 Jun. For these, close = Catalyst closing (= reference) price on C, last_trade_date/last_trade_vol = null, with a dedicated note (schema deviation).
- On every other untraded C, the closing/reference price equals the last trade close.
- POLSTR: none in 2021, so polstr = {}.
