# notes_irs: PLN IRS hindsight closes, 1 Jul - 14 Oct 2022

Output: `irs_horizons_2022-07_2022-10.json` (same schema as `2021/hindsight/irs_horizons_2021-06_2022-04.json`).
Hindsight only: never used inside a report.

## Source and method
- Santander Bank Polska daily "Codziennik" PDFs, archive https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum
  (groups 07-2022..10-2022; every weekday issue 1 Jul - 20 Oct 2022 is listed, ids 164366..164700).
  Download: https://www.erste.pl/regulation_file_server/timeYYYYMMDDhhmmss/download?id=<id>&lang=pl_PL (curl -L, browser UA),
  fetched 10 Dec 2026; 79 PDFs, all valid (Word 2016, CreationDate ~06:30-06:50 UTC on the publication day).
- `pdftotext -layout`; page-2 block "Rynek stopy procentowej <DD/MM/YYYY>" (some issues DD.MM.YYYY; some issues
  have letter-spaced headings "R yne k s t opy ..." and decimal commas, both normalised). Values: "Stawki IRS na rynku
  miedzybankowym**" PL column 1L,2L,3L,4L,5L,8L,10L (7Y not published) and "Stawki WIBOR" 6M. Source line in PDF: Refinitiv.
- Key = the table's heading date (previous session close), src = "Santander Codziennik of <publication date> (table headed DD/MM/YYYY)".
- Check: for each consecutive pair of tables, level difference vs printed change column (bp) for all 7 tenors and WIBOR 6M.
  All accepted tables agree within 1bp with their predecessor, except where a predecessor was a stale copy (below).

## Coverage
75 Polish sessions in calendar_2022H1.json fixing_sessions 2022-07-01..2022-10-14; 71 filled, 4 missing.
Ranges: 5Y IRS 5.43 (11-12 Aug) - 7.44 (12 Oct); 1Y 7.23-8.12; 10Y 5.14-7.36; WIBOR 6M 7.29-7.49.
(5Y was below 6% from 22 Jul to 19 Aug 2022 - genuine: the post-PMI / weak-data rally; changes columns confirm.)

## Special cases
- 2022-08-12 (Fri): no table headed 12/08. The 16 Aug issue's table is headed 15/08/2022 (Assumption, Polish holiday) with
  every change = 0, so its levels are the 12/08 close; used for 2022-08-12 (flagged in src). The 17 Aug table (headed 16/08)
  changes reconcile with these levels.
- Stale repeated tables (excluded): 15 Jul issue (headed 13/07, identical to 14 Jul issue); 5 Sep issue (headed 01/09, identical
  to 2 Sep issue); 19 Sep issue (headed 16/09 but identical to the 16 Sep issue headed 15/09 -> mislabelled copy); 23 Sep issue
  (headed 22/09 but identical to the 22 Sep issue headed 21/09 -> mislabelled copy); 18 Oct and 20 Oct issues (outside range).
- Missing sessions (no correctly headed table, left out of the JSON): 2022-07-14, 2022-09-02, 2022-09-16, 2022-09-22.
  Values implied by the next table (level minus printed change; +-1bp rounding), NOT in the JSON, for reference only:
  | session | from issue (headed) | 1Y | 2Y | 3Y | 4Y | 5Y | 8Y | 10Y | WIBOR 6M |
  |---|---|---|---|---|---|---|---|---|---|
  | 2022-07-14 | 18 Jul (15/07) | 8.06 | 7.80 | 7.31 | 6.90 | 6.63 | 6.32 | 6.30 | 7.30 |
  | 2022-09-02 | 6 Sep (05/09) | 7.80 | 7.49 | 6.97 | 6.61 | 6.45 | 6.18 | 6.10 | 7.35 |
  | 2022-09-16 | 20 Sep (19/09) | 7.46 | 7.09 | 6.64 | 6.37 | 6.25 | 6.04 | 6.02 | 7.32 |
  | 2022-09-22 | 26 Sep (23/09) | 7.54 | 7.17 | 6.73 | 6.45 | 6.30 | 6.10 | 6.05 | 7.32 |

## Files
PDFs: /tmp/claude-0/s/523821277056/scratchpad/dl/codz22/ (<pubdate>_<id>.pdf); scripts: scratchpad/agents/codz22/parse.py, build.py.
