# TBSP.Index periodic changes in force 4 Jan 2021 - end Dec 2021 (research notes, 8 Dec 2026)

## Output
- `index_portfolios_YYYY-MM-DD.json` (date = effective date = "po sesji" date of the communique), 13 files:
  2020-12-30 (the one in force on 4 Jan 2021), 2021-01-29, 02-26, 03-31, 04-30, 05-31, 06-30, 07-30, 08-31, 09-30, 10-29, 11-30, 12-30.
- The schema is the 2026 `index_portfolios.json` (`_source`, `source_url`, `published`, `effective`, `next_rebalance`, `official_stats_asof`,
  `indices{TBSP.Index{label, rule, official{...}, units}}`, `changes_vs_<prev effective>{TBSP.Index{enter, leave, unit_changes{t:{<prevmon>,<curmon>,diff}}}}`, `next_rebalance_note`),
  plus the top-level `published_time` and `published_basis` fields.
- The only index key is `TBSP.Index`.
- `pdf/` holds the 13 communique attachments used, the 26 Nov 2020 portfolio (the base for the December 2020 diff) and the TBSP.Index rules (`TBSP.Index_Regulamin_30.04.20.pdf`).
- `parsed.json` / `parsed_prev.json` hold the per-PDF parse (units, shares, ISINs, holdings date).
- Tools are in `tools/` (fl.sh = listing fetch, fc.sh = communique page fetch, lp.py = listing parser, h2t.py, parse.py, build.py).
- Raw downloads are in `dl/` (listing pages `list/`, communique pages `cmn/`, PDFs + headers `pdf/`, `pdf_prev/`, rules `reg/`).

## Sources
- In 2021 GPW Benchmark S.A. was already the administrator of TBSP.Index. BondSpot supplied the input prices (TBSP.Price / TBSP.fixPrice).
- Each change was announced as "TBSP.Index (Komunikat)" in the "Komunikaty indeksowe" list at gpwbenchmark.pl/komunikaty-i-uchwaly-gpw
  (`?ph_main1_offset=N`, 10 items per page; offsets 560-700 cover Dec 2020-Dec 2021).
- The communique page is `komunikaty-i-uchwaly-gpw_czytaj?cmn_id=ID&title=TBSP.Index+%28Komunikat%29`. It needs browser headers, the listing cookies and a Referer.
- The page text names the entries, exits and unit changes. The attached PDF is the "skład portfela po okresowej zmianie".
- 2021 file names are irregular ("Portfel_TBSP.Index_YYYY_MM_DD.pdf", plus "2021_01_27_3_Portfel_TBSP.index.pdf", "28_06_2021_GPWB_kom1_Portfel_TBS.index.pdf" and "2021_09_28_3_Portfel_TBSP_Index.pdf"). The 2026 pattern Portfele_obligacji_YYYY_MM_DD.pdf returns 404 for 2020/2021 dates.
- PDFs are a 1-page Excel export with only the portfolio table (No, ISIN, name, number of bonds, share %). There is no statistics page.
  - The official ytm/mac_dur/mod_dur/maturity/coupon/value_mln are therefore null and `official_stats_asof` is null.
  - `n` = number of bonds in the table.
- PDF fetch: the first curl without Accept-Language got "empty reply"; adding `Accept-Language: pl-PL` and the cookie jar works.

| effective | cmn_id | page date | holdings as of | PDF CreationDate | Last-Modified (Warsaw) | n | changes |
|---|---|---|---|---|---|---|---|
| 2020-12-30 | 1377 | 28.12.2020 | 23 Dec 2020 | 13:22:55 CET | 17:28:43 CET | 16 | PS0721 out; DS1021, DS1030, PS0425 units |
| 2021-01-29 | 1403 | 27.01.2021 | 27 Jan | 15:04:55 CET | 18:47:05 CET | 16 | PS0425, DS1030 units |
| 2021-02-26 | 1436 | 24.02.2021 | 23 Feb | 13:00:22 CET | 17:30:09 CET | 17 | OK0423 in; DS1021, DS1030, PS0425 units |
| 2021-03-31 | 1462 | 29.03.2021 | 26 Mar | 12:10:27 CEST | 18:06:24 CEST | 16 | DS1021 out; DS1030, OK0423 units |
| 2021-04-30 | 1484 | 28.04.2021 | 27 Apr | 13:30:38 CEST | 17:24:37 CEST | 17 | PS1026 in; DS1030, OK0423 units |
| 2021-05-31 | 1511 | 27.05.2021 | 26 May | 13:37:01 CEST | 17:44:12 CEST | 17 | DS1030, OK0423, PS0422, PS1026 units |
| 2021-06-30 | 1528 | 28.06.2021 | 25 Jun | 15:10:56 CEST (Mod 16:11:08) | 18:32:39 CEST | 17 | OK0423, PS0422, PS1026 units |
| 2021-07-30 | 1560 | 28.07.2021 | 27 Jul | 14:27:36 CEST | 17:22:18 CEST | 17 | OK0423, PS0422, PS1026 units |
| 2021-08-31 | 1582 | 27.08.2021 | 26 Aug | 11:56:39 CEST | 17:52:17 CEST | 17 | OK0423, OK0722, PS0422, PS1026 units |
| 2021-09-30 | 1602 | 28.09.2021 | 27 Sep | 13:52:23 CEST | 17:31:18 CEST | 16 | PS0422 out; OK0722, PS1026 units |
| 2021-10-29 | 1631 | 27.10.2021 | 26 Oct | 11:39:50 CEST | 17:27:33 CEST | 16 | OK0423, OK0722, PS1026, WS0922 units |
| 2021-11-30 | 1652 | 26.11.2021 | 25 Nov | 12:00:55 CET | 17:39:15 CET | 16 | OK0722, PS1026, WS0922 units |
| 2021-12-30 | 1690 | 28.12.2021 | 27 Dec | 12:35:41 CET | 17:41:11 CET | 15 | OK0722 out; PS1026, WS0922 units |

- Base for the Dec 2020 diff: cmn_id 1341 (26.11.2020), Portfel_TBSP.Index_2020_11_26.pdf (holdings 25 Nov, 17 bonds; Last-Modified 18:29:36 CET).
- Check: for all 13 files, the set of tickers named in the communique text equals my own diff (entries + exits + unit changes) against the previous PDF.
- Share columns sum to 100% (+/-0.0002).

## Publication times
- The communique pages show a date only.
- `published_time` = HTTP Last-Modified of the attached PDF, converted to Warsaw time. This follows the 2026 convention, where GPWB Last-Modified is treated as the upper bound. The PDF CreationDate (11:39-15:10 local) is the lower bound.
- Every Last-Modified falls on the page date, between 17:22 and 18:47 local, so each communique is in the window of the next session's pre-open report.
- Not checked: PAP/ESPI copies of the 2021 communiques (in 2026 they had them).
- DST: CET until 28 Mar 2021, CEST until 31 Oct 2021, CET after.

## Sub-index answer: no sub-indices existed in 2021
- Every 2021 bond-index communique is titled "TBSP.Index (Komunikat)" and covers only TBSP.Index. The same holds from Dec 2019 to Jun 2022 (listing scanned at offsets 500-990, Dec 2019-Jun 2022).
- No other Treasury bond-index item appears in that period. The only 2020-21 index launch in the list is WIGtechTR (1 Dec 2020).
- Launch evidence: communique cmn_id 1957 of 22 Nov 2022 (title "GPWB-B1Y3Y / GPWB-B1Y4Y / GPWB-B1Y5Y / GPWB-B3Y5Y / GPWB-B5Y (Komunikat)") says:
  "począwszy od sesji w dniu 28 listopada 2022 r. rozpocznie publikację 5 nowych indeksów obligacji: GPWB-B1Y3Y, GPWB-B1Y4Y, GPWB-B1Y5Y, GPWB-B3Y5Y, GPWB-B5Y".
- The archived documentation page also shows the order:
  - the "Regulamin Indeksu TBSP.Index" was in force 30.04.2020-19.02.2022, then a new version 20.02.2022-27.11.2022;
  - the "Regulamin Rodziny Indeksów Obligacji Skarbowych" applies from 28.11.2022.
- GPWB-BWZ first appears in the 26 Apr 2023 periodic communique (it was absent on 29 Mar 2023).
- GPWB-B3Y was launched on 17 Aug 2026.
- Consequence for 2021: the 1-3Y / 1-4Y numbers must be rule-based replicas computed from the TBSP portfolio, labelled as replicas (as the BRIEF foresees). They are not published indices.

## TBSP.Index rules in force in 2021
Source: Regulamin TBSP.Index, text of 30 Apr 2020, uchwała 35/2020, in force 30.04.2020-19.02.2022; pdf/TBSP.Index_Regulamin_30.04.20.pdf.
- Total-return index (prices + accrued interest + coupon reinvestment). Base: 29 Dec 2006 = 1000.
- Universe (3.2.1): MoF fixed-rate and zero-coupon wholesale Treasury bonds with BondSpot reference prices. WZ floaters and IZ linkers are excluded.
- Index value: M = Σ (P_i + O_i)·N_i, where N_i = number of bonds of series i in the portfolio. The units equal outstanding nominal / PLN 1,000.
- Values are published 3 times a day: 10:15 preliminary (1st TBSP.Price session), 16:45 final (2nd session) and 17:15 closing (TBSP.fixPrice).
- Periodic change, monthly (4.4.2):
  - (a) Exit: a bond leaves when its 6-month residual-maturity period starts in the next calendar month. In practice the exit comes about 6.5-7 months before maturity:
    - PS0721 left after 30 Dec 2020;
    - DS1021 after 31 Mar 2021;
    - PS0422 after 30 Sep 2021;
    - OK0722 after 30 Dec 2021.
  - (b) Entry: the bond needs a TBSP.Price on the 2nd session on the holdings date, and nominal value above PLN 5bn:
    - OK0423 entered 26 Feb 2021;
    - PS1026 entered 30 Apr 2021.
  - (c) Unit updates to the outstanding amount.
- Holdings date and timing (4.4.3-4.4.4):
  - holdings are taken as of the 3rd trading day before the start of the month;
  - publication comes at least 2 trading days before the month starts;
  - the change applies from the first trading day of the month, i.e. after the last session of the month.
- Extraordinary change (4.4.6): only if BondSpot delists a series for reasons other than (a). None occurred in 2021: there is no other TBSP item in the listing.

## Gaps / caveats
- Official statistics (YTM, durations, average maturity, coupon, market value) are not in the 2021 communiques: they are null. If needed, compute them from the units and BondSpot fixings and label them as own calculations.
- Units are taken as printed. They were NOT reconciled with the MoF database (Obligacje_Hurtowe.xlsm) here.
- The next_rebalance of the Dec 2021 file (2022-01-31) is derived from rule 4.4.4 and the session calendar, not from any 2022 communique.
- The 2022+ communiques were read only to date the sub-index launches. No post-2021 portfolio content was used.
- WS0429 has only 8,680,338 units all year (as printed). WS0447 is not in any 2021 portfolio (presumably at or below the PLN 5bn threshold; not verified).
