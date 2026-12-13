# TBSP.Index periodic changes in force 3 Jan 2022 - end Jun 2022 (+ the 30 Jun 2022 change) (research notes, 10 Dec 2026)

## Output
- `index_portfolios_YYYY-MM-DD.json` (date = effective date = "po sesji" date of the communique), 7 files:
  - 2021-12-30: copied unchanged from `_inputs/2021-master/` (in force for the January 2022 reports; published 28 Dec 2021 17:41 CET);
  - 2022-01-31, 02-28, 03-31, 04-29, 05-31, 06-30.
- The 2022-06-30 change is in force only after the last H1 report (it applies from 1 Jul 2022), but it was published on 28 Jun 2022 (18:00 CEST), so it falls inside the June windows.
- The schema is identical to the 2021 files:
  - top level: `_source`, `source_url`, `published`, `published_time`, `published_basis`, `effective`, `next_rebalance`, `official_stats_asof` (null), `indices{TBSP.Index{label, rule, official{...}, units}}`, `changes_vs_<prev effective>{TBSP.Index{enter, leave, unit_changes{t:{<prevmon>,<curmon>,diff}}}}`, `next_rebalance_note`;
  - the only index key is `TBSP.Index`.
- `research/index_pdf/` holds:
  - the 6 communique attachments (`Portfel_TBSP.Index_2022_MM_DD.pdf`);
  - the rulebook in force from 20 Feb 2022 (`TBSP.Index_Regulamin_21.01.22.pdf`);
  - the 2020 rulebook (`TBSP.Index_Regulamin_30.04.20.pdf`, byte-identical to the 2021 copy).
- Scripts (not in the repo) were in the session scratchpad `agents/tbsp/`: lp.py (listing parser), h2t.py, parse.py, recon.py, build.py, cmpreg.py.

## Sources
- The listing is "Komunikaty indeksowe" at gpwbenchmark.pl/komunikaty-i-uchwaly-gpw (`?ph_main1_offset=N`).
  - Offsets 460-630 were scanned; they cover Jul 2021 - Oct 2022.
  - In Dec 2026, the Jan-Jun 2022 TBSP items sit at offsets ~500-590.
- The communique page is `komunikaty-i-uchwaly-gpw_czytaj?cmn_id=ID&title=TBSP.Index+%28Komunikat%29`. It needs browser headers, the listing cookie jar and a Referer, as in 2021.
- The attachment is `/pub/BENCHMARK/files/PDF/komunikaty_indeksowe/Portfel_TBSP.Index_YYYY_MM_DD.pdf`. The 2022 names are all regular.
- Every PDF is 1 page with the portfolio table only (No, ISIN, name, number of bonds, share %), headed "po okresowej zmianie portfela w dniu ... (wg stanu na ...)".
  - Jan-Apr: Excel export ("Microsoft Excel dla Office/Microsoft 365").
  - May-Jun: "Microsoft: Print To PDF". The layout is the same and there is still no statistics.
- **No official statistics are printed in any H1 2022 communique.** The official ytm/mac_dur/mod_dur/maturity/coupon/value_mln are therefore null, `official_stats_asof` is null, and `n` is the number of bonds in the table.

| effective | cmn_id | page date | holdings as of | PDF CreationDate (Warsaw) | Last-Modified (Warsaw) = published_time | n | changes (communique text = own diff) |
|---|---|---|---|---|---|---|---|
| 2022-01-31 | 1718 | 27.01.2022 | 26 Jan | 11:20:31 CET | 17:17:59 CET | 15 | WS0922 units (-487,000) |
| 2022-02-28 | 1742 | 24.02.2022 | 23 Feb | 15:14:17 CET | 18:04:22 CET | 15 | WS0922 out; DS0432 in (5,649,677); PS0123 units |
| 2022-03-31 | 1772 | 29.03.2022 | 28 Mar | 11:59:09 CEST | 17:32:00 CEST | 16 | PS0527 in (6,962,350); DS0432, PS0123 units |
| 2022-04-29 | 1787 | 27.04.2022 | 26 Apr | 11:54:23 CEST | 17:22:38 CEST | 16 | DS0432, PS0527, PS1024 units |
| 2022-05-31 | 1800 | 27.05.2022 | 26 May | 13:51:17 CEST | 17:28:56 CEST | 17 | OK0724 in (12,643,051); DS0432, OK0423, PS0123, PS0527, WS0428 units |
| 2022-06-30 | 1832 | 28.06.2022 | 27 Jun | 13:30:22 CEST | 18:00:44 CEST | 16 | PS0123 out; DS0432, DS1030, OK0423, OK0724, PS0527, PS1024, WS0428 units |

- Check: for all 6 files, the set of tickers named in the communique text equals my own diff (entries + exits + unit changes) against the previous PDF. The base for January is the 2021-12-30 file.
- Share columns sum to 100% (+/-0.0002).
- The effective dates are the last sessions of each month, as printed in the communiques ("po sesji 31 stycznia / 28 lutego / 31 marca / 29 kwietnia / 31 maja / 30 czerwca 2022").

### July 2022 (outside H1; reference only)
- Communique cmn_id 1866 of 27.07.2022: periodic change after the session of **29 Jul 2022**, attachment Portfel_TBSP.Index_2022_07_27.pdf, HTTP Last-Modified 27 Jul 2022 17:27:16 CEST.
- The text names only unit changes (DS0432, DS1030, OK0423, OK0724, PS0527, PS1024).
- The 2022-06-30 file's `next_rebalance` = 2022-07-29 is derived from rule 4.4.3-4.4.4 and the calendar, not from this later communique.
- This communique is post-window for every H1 report: do not use its content.

## Publication times
- The communique pages show a date only.
- `published_time` = HTTP Last-Modified of the attached PDF, in Warsaw time. This follows the 2021/2026 convention: Last-Modified is the upper bound and the PDF CreationDate (raw `D:...+01'00'/+02'00'`, so already local) is the lower bound.
- All Last-Modified times fall on the page date, between 17:17 and 18:05 local. Each communique therefore reaches the next morning's pre-open report.
- Not checked: PAP/ESPI copies.
- DST: CET until 27 Mar 2022 02:00, CEST after.

## TBSP.Index rulebook in 2022: new version from 20 Feb 2022
- The documentation archive (gpwbenchmark.pl/archiwalna-dokumentacja-indeksow-gieldowych) lists:
  - "Regulamin Indeksu Treasury BondSpot Poland (TBSP.Index) - obowiązywał od 30.04.2020 do 19.02.2022" (`TBSP.Index_Regulamin_30.04.20.pdf`);
  - "... obowiązywał od 20.02.2022 do 27.11.2022" (`TBSP.Index_Regulamin_21.01.22.pdf`).
- The new version was adopted by uchwała 9/2022 of the GPWB Management Board of 21.01.2022, in force 20.02.2022, per its own "Historia zmian" table. Its cover still says "obowiązuje od: 30 kwietnia 2020 / tekst ujedn. z dnia 30 kwietnia 2020" (not updated).
- Publication date:
  - The PDF CreationDate is 27 Jan 2022 09:29:42 CET and the HTTP Last-Modified is 27 Jan 2022 12:45:53 CET, so it was first on the website on 27 Jan 2022, by 12:45 CET (upper bound).
  - No "Komunikaty indeksowe" item announced it: all Jan-Feb 2022 items were scanned.
  - Wayback has no capture of the PDF or of the documentation page in Jan-Feb 2022.
- Related items:
  - The operational notice "Wartość zamknięcia TBSP.Index" (gpwbenchmark.pl/komunikaty-operacyjne, **20 Jan 2022 17:39**) says: "od sesji w dniu 20.01.2022 publikacja wartości zamknięcia indeksu TBSP.Index została przesunięta na godz. 17:20". The reason given is the change in BondSpot's method for TBSP reference prices and the operational risk of receiving the input data. **In practice the 17:20 closing applies from 20 Jan 2022, a month before the rulebook text took effect.**
  - The new benchmark statement (`Oswiadczenie_TBSP.Index_20.02.22.pdf`, "last update 25 January 2022"; CreationDate 25 Feb 2022 11:34 CET, Last-Modified 25 Feb 2022 14:45 CET) was not saved, because only the communiques and the rulebook were in scope. It states the TBSP "kryteria bazowe": fixed/zero-coupon MoF bonds, nominal > PLN 5bn, maturity > 6 months from the next calendar month.
- **Rule changes, stated plainly.** A word-level diff of the two texts shows only these changes:
  1. Pt 4.3.1 c) and 4.3.x: the closing value is published at **17:20** instead of 17:15. The preliminary value (10:15, 1st TBSP.Price session) and the final value (16:45, 2nd session) are unchanged.
  2. Chapter 5 (governance) is rewritten:
     - cyclical review by the Supervisory Committee (Komitet Nadzorczy) at least yearly;
     - a new list of Key Method Elements ("KEM": index type, number of constituents, eligibility rules incl. base criteria, weighting, parametrising data, algorithms, publication rules) with materiality thresholds (average daily change, average volatility, average daily value) and a counterfactual test;
     - new consultation and cessation wording.
  3. Definitions and Committee naming are edited, and the ESG item is removed from the list of rule contents.
- **No change** to:
  - the universe/eligibility (3.2.1: MoF fixed-rate and zero-coupon wholesale bonds with BondSpot reference prices; WZ/IZ excluded);
  - the size threshold (nominal > PLN 5bn);
  - the entry condition (TBSP.Price 2nd-session fixing on the holdings date);
  - the exit rule (leaves when its 6-month residual-maturity period starts in the next calendar month);
  - the holdings date (3rd trading day before the month starts), the publication lead (at least 2 trading days), the effective date (first trading day of the month), the extraordinary-change rule (4.4.6), coupon reinvestment and the index formula.
- **Communiques still print no official statistics** under the new version (see above).
- 2022 exits follow the unchanged rule:
  - WS0922 (matures 25 Sep 2022) left after 28 Feb;
  - PS0123 (matures 25 Jan 2023) left after 30 Jun.
- 2022 entries:
  - DS0432: first BondSpot fixing 7 Feb 2022; MoF outstanding 5.65bn on 23 Feb, against 3.24bn on 26 Jan;
  - PS0527: first fixing 7 Mar 2022; outstanding 2.01bn on 23 Feb and 5.49bn on 28 Mar (6.96bn with the 29 Mar transfer);
  - OK0724: outstanding above 10bn from 31 Dec 2021 (10.52bn on 26 Jan), but its first BondSpot fixing was only on 2 May 2022, so it entered at the 31 May change.
  - First-fixing dates are from `2022-master/fixing_history_2020-08-24_2022-06-30.json`.
- WS0447 (MoF outstanding 3.76bn, never on the fixing) stays out.

## MoF reconciliation
Source: MoF Obligacje_Hurtowe.xlsm, sheet Operacje. The cumulative `SprzedażLubOdkupŁącznie` per series (sales and non-market transfers positive, buybacks/switch-backs negative) was compared with units/1,000, on both a trade-date and a settlement-date basis, as of each holdings date.
- 2021-12-30 (holdings 27 Dec 2021), 2022-01-31, 02-28, 04-29, 06-30: **every series matches exactly** (to the bond).
  - This includes WS0429 at 8,680,338, which settles the open 2021 caveat.
- 2022-05-31: matches exactly on a **settlement basis**. The 26 May auction (settled 30 May) is not included. On a trade-date basis WS0428 (+116,000), PS0527, OK0724 and DS0432 would differ. The units therefore reflect settled outstanding as of the holdings date.
- **Discrepancy 2022-03-31:** DS0432 is +737,454 bonds and PS0527 is +1,474,908 bonds above MoF outstanding at 28 Mar (settled or traded).
  - The excess equals exactly the non-market transfers (TypOperacji "OB") dated 29 Mar 2022, the publication day of the communique, i.e. after the printed holdings date of 28 Mar.
  - The same 29 Mar transfer of OK0724 is irrelevant because OK0724 was not yet in the index.
  - The units are kept as printed. The holdings date effectively included the 29 Mar registrations.
- Other non-market transfers in H1 2022 (MoF notes: OH series for public media on 21 Mar 2022, OG series for universities on 6 Apr 2022, OB to BGK on 29 Jun 2022) are reflected in later portfolios. The 29 Jun BGK transfer is after the 27 Jun holdings date, so it is in the July, not the June, portfolio.

## Sub-index answer: no Treasury sub-index existed in H1 2022
- Every bond-index item in the "Komunikaty indeksowe" list from Jul 2021 to Oct 2022 (offsets 460-630, scanned this session) is "TBSP.Index (Komunikat)". No 1-3Y/1-4Y or other Treasury index item appears. The 2021 scan (offsets 500-990) covered Dec 2019 - Jun 2022 with the same result.
- The archive page shows the TBSP.Index rulebook alone until 27.11.2022, then the "Regulamin Rodziny Indeksów Obligacji Skarbowych".
- GPWB-B1Y3Y / B1Y4Y / B1Y5Y / B3Y5Y / B5Y were launched from the session of 28 Nov 2022 (communique cmn_id 1957 of 22 Nov 2022, see the 2021 notes).
- H1 2022 reports therefore keep the labelled replica buckets ("TBSP 1-3Y bucket" / "TBSP 1-4Y bucket"). The new rulebook does not change eligibility, so the replica rule stays as documented.

## Gaps / caveats
- `published_time` is the Last-Modified upper bound. The page shows no time and no PAP/ESPI copy was checked.
- Rulebook publication is dated only by the file's Last-Modified (27 Jan 2022 12:45 CET). No announcement was found, and a later re-upload cannot be ruled out, but Last-Modified equals the creation day.
- Operational notice of 22 Apr 2022 16:53: publication of "część indeksów" was halted that session because of technical problems. The notice does not say whether TBSP.Index was affected (not followed up).
- Official statistics are not published: compute them from units + BondSpot fixings and label them as own calculations if needed.
