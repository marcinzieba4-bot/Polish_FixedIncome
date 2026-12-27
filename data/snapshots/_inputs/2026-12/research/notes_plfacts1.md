# PL facts 30 Nov - 10 Dec 2026 (report dates 1-11 Dec) - working notes
Output: facts.json (same folder). Keys: mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta. This is the schema of 2026-11 facts_poland_1.json with month-relative names shifted one month: `switch (PLAN ONLY - offer due 14 Dec and auction 16 Dec are outside the windows)`, `switch_or_buyback_or_tbill` (November: `sale_or_tbill`), `stats_as_of_2026_11_26` and `budget_2027_draft` (name kept). The full 9 Dec sale uses the Nov P2 / Oct P1 `sale` shape: lines, additional_sale, total_incl_additional_mn.

Validation: scripts/validate.py, run as `python3 -I validate.py facts.json <Nov P1> <Nov P2> <Oct P1>`. Output is in work/validate_out.txt. **Result: 0 errors, 5 warnings.**
- Checks run:
  - Top-level order.
  - Per-entry key lists and order. mof_ops, new_series and bgk are matched by type, with 'PLAN ONLY' matched by prefix, the sale matched to the Nov P2 / Oct P1 sale, and switch_or_buyback_or_tbill matched to sale_or_tbill.
  - Value types, including the sale lines and additional_sale.
  - fact keys, the `YYYY-MM-DD HH:MM` format, time_basis strings, and topics. Every value must be one November uses.
  - R placement against the window map for facts, mof_ops/bgk announced and results, and mpc.
  - facts_per_window equals the recount.
  - No item after 10 Dec 23:59. ASCII only. Digest length within November's range.
- Warnings:
  - NZ0332 avg_yield is null. It is a floater.
  - additional_sale.offer_mn is null. This appears twice: once as a type warning and once as a flag.
  - The plan-only switch has offer_mn and planned_offer null. Switches carry no fixed supply.
- Consumer check, using the write_facts filter `type in ('sale','switch') and lines`. One op passes: 9 Dec sale, settling 11 Dec.

| Check | Value |
|---|---|
| Line sums: sold | 12,028.8 (= total) |
| Line sums: demand | 23,466.8 (= total) |
| Line sums: NC sold / NC demand | 1,213.0 / 2,115.0 |
| Cover | 1.95 |
| Additional sale | 1,740.0 |
| Total | 13,768.8 |
| AS lines extracted | 6 |
| OB lines extracted | 5 (DS1034 additional = 0, skipped) |
| BGK sold / demand | 1,100 / 3,112 |
| BGK additional | 247 (= line sum) |
| facts | 137 |

- facts per R:

| R | Facts |
|---|---|
| 1 Dec | 22 |
| 2 Dec | 13 |
| 3 Dec | 14 |
| 4 Dec | 13 |
| 7 Dec | 15 |
| 8 Dec | 16 |
| 9 Dec | 17 |
| 10 Dec | 12 |
| 11 Dec | 15 |

- digest: 9 entries, 628-792 characters each, starting with the window label.

Builder: scripts/build.py, run as `python3 -I build.py work/list.json facts.json`. It is a single file, and it resolves PAP URLs from work/list.json by date + slug prefix. Helper scripts:
- fetch.sh (curl, keeps only 200 + non-empty)
- listparse.py
- h2t.py (HTML to text; first line "DD.MM.YYYY HH:MM | title")
- show.py, skrot.py, fxshow.py (FX/FI quote tables)
- pkox.py, erstex.py, bankx.py (bank dailies)

Raw downloads (untrusted; all parsed with `python3 -I`):
- PAP feed:
  - dl/list: 41 strefainwestorow listing pages.
  - dl/art + dl/txt: 895 items. work/art_index.json, work/list.json.
  - work/list.json also holds titles seen while paging past 10 Dec. These were NOT opened.
- dl/att: MoF and BGK PDFs attached to PAP items, plus their pdftotext output:
  - MoF December plan
  - 9 Dec offer and results (two identical copies)
  - additional sale
  - BGK 10 Dec offer, results and additional sale
- Bank dailies:
  - dl/res/pko: 9 item pages, 9 PDFs, pdf_urls.txt.
  - dl/res/erste: 9 PDFs plus the archive page.
  - dl/res/mil: 5 PDFs, 30 Nov-4 Dec.
  - work/res holds pdftotext output, raw and layout.
- dl/gov: one header only. Not reachable.

Windows (CET):

| Report | Window |
|---|---|
| R1 Dec | 30 Nov |
| R2 Dec | 1 Dec |
| R3 Dec | 2 Dec |
| R4 Dec | 3 Dec |
| R7 Dec | 4-6 Dec |
| R8 Dec | 7 Dec |
| R9 Dec | 8 Dec |
| R10 Dec | 9 Dec |
| R11 Dec | 10 Dec |

Timestamps:
- CET (UTC+1) throughout.
- PAP article times are exact. PAP Skrot 17:0x/21:xx and the weekend digest are upper bounds.
- PKO, Millennium and Erste PDFs: the raw CreationDate is UTC, so +1h is the local upper bound.
  - PKO 07:37-08:13, Millennium 08:28-08:46, Erste 08:25-09:00.
  - Erste URL time stamps match the CreationDate within minutes, so no late re-uploads were found.
- PDFs attached to PAP: the CreationDate shows when the content existed. Placement uses the PAP time.

| Document | PDF created | PAP published |
|---|---|---|
| December plan | 30 Nov 11:36 | 15:23 |
| 9 Dec offer | 7 Dec 13:27 | 15:03 |
| 9 Dec results | 9 Dec 11:16 | 11:36 |
| 9 Dec additional sale | 14:22 | 14:35 |
| BGK offer | 7 Dec 11:49 | 8 Dec 15:08 |
| BGK results | 10 Dec 11:28 | 12:03 |
| BGK additional sale | 14:16 | 14:35 |

## Access (27 Dec 2026)
- gov.pl was NOT reachable. 8 attempts on 27 Dec all failed with "curl: (35) Recv failure: Connection reset by peer". Not reached: the MoF December plan page, komunikaty-dlug, Obligacje_Hurtowe.xlsm and Bony_Skarbowe.xls. As a result:
  - Every MoF number comes from the MoF PDFs attached to PAP items and from PAP text.
  - Totals in the PDFs match PAP exactly.
  - OK0129 and PS1031 outstanding reconcile with the November part-2 outstanding plus the sale.
  - Nothing was checked against the MoF DB.
- Millennium dailies 7-10 Dec returned 404 (daily261207-261210 and name variants). PKO and Erste cover those days.
- PAP crawl: 895 of 917 window items fetched. The background fetch stopped at its time limit. The 22 missing items are all company results or stock tables, judged from their titles.
- strefainwestorow throttles. Retries and a small parallel fetch worked.

## Key findings

**MoF December plan** (PAP 30 Nov 15:23, R1 Dec)
- One sale on 9 Dec, settling 11 Dec: 8-12bn of OK0129/PS1031/NZ0332/DS0436 "plus possible other series".
- One switch on 16 Dec, settling 18 Dec. Buyback list: OK0127, PS0527, DS0727 and WZ1127 (outstanding 15,064 / 22,914 / 35,408 / 40,588m).
- No T-bills.
- Retail terms unchanged.
- Drop: accounts ~200bn. The actual figure, reported 8 Dec, was 208.9bn. Pre-financing of 2027 is ~4%.
- The PAP weekly on 30 Nov 06:16 announced the plan with no time slot.

**9 Dec offer** (PAP 7 Dec 15:03, R8 Dec)
- Six lines: the plan lines plus DS1034 and WS0437.
- The weekly's "Mon 15:00" was a slot, not a mention.

**9 Dec result** (PAP 11:36/11:42, R10 Dec)
- 12,028.8 sold of 23,466.8 demand (cover 1.95).

| Line | Yield / price |
|---|---|
| OK0129 | 4.552% |
| PS1031 | 5.429% |
| DS1034 | 5.859% |
| DS0436 | 6.081% |
| WS0437 | 6.177% |
| NZ0332 | 92.560 |

- NC reduction: NZ0332 73.81%, DS0436 51.38%.
- Additional sale (PAP 14:35): 1,740.0, of which DS0436 1,107.5.
- PKO / Budzicki: the highest demand at a regular auction since February 2026.

**BGK**
- FPC0931 non-auction sale of 1.0bn at 936.48 (PAP 4 Dec 08:15, R7 Dec).
- 10 Dec FPC tender:
  - Offer (PAP 8 Dec 15:08, R9 Dec): up to 1.1bn.
  - Result (PAP 12:03, R11 Dec): 1,100 sold of 3,112 demand. FPC0235 858m at 6.172%. FPC0931 nothing sold.
  - Additional sale: 247m.

**MPC**
- 2 Dec: hold at 3.75%, unanimous expectation. The statement did not soften its readiness to act.
- 3 Dec, Glapinski:
  - "No hike decision". Q1 2027 decisive, odds 50/50.
  - Optimist on no hike if CPN is kept for the full year.
  - Without CPN, CPI could exceed 3.5% in 1H27.
  - Gold 700t, next target 800t.
  - Economists read the conference as clearly less hawkish.
- 4 Dec minutes: "part of members" favoured an adjustment; one view that rates are clearly too low.
- Member comments:

| Member | First dated | Gist |
|---|---|---|
| Dabrowski | Erste 4 Dec | doves vs hawks |
| Wnorowski | 7 Dec | CPN extension lowers hike odds |
| Duda | 8 Dec | adjustment hike still on the table |
| Maslowska | 10 Dec | Q1 hike very probable, even January |

**Data**
- Flash CPI November: 3.1% y/y vs 3.3% consensus; -0.2% m/m; fuels -7.6% m/m.
- Q3 GDP 3.5%, consumption 2.7%, GFCF 8.3%.
- PMI 50.5.
- PDP Q3: 2,220.9bn (54.3% of GDP); EDP debt 65.6%.

**Market path** (PAP FX/FI tables)

| Date | OK0129 | PS1031 | DS0436 | EUR/PLN |
|---|---|---|---|---|
| 30 Nov close | 4.55 | 5.47 | 6.04 | |
| 10 Dec close | 4.51 | 5.37 | 5.99 | 4.478 |

## Flags
- **Additional-sale OFFER amount for 9 Dec is unknown.** It is not in the results PDF, the additional-sale PDF, PAP, PKO or Erste. The MoF DB was unreachable. additional_sale.offer_mn = null.
- **Maslowska timing.** The Erste daily of 10 Dec (CreationDate 08:33 CET, URL time 08:39) already reports her view of a hike "even in January". The PAP interview is 12:07. First dated mention: Erste 08:33. Same window (R11 Dec), so placement is unaffected.
- **Dabrowski.** The Newsmax Polska interview date and time were not established. First dated by Erste on 4 Dec 08:39, giving R7 Dec.
- **7 Dec PAP FX/FI pm.** The text says mid-curve yields fell, but the quote table is higher than Friday: OK0129 4.65 / PS1031 5.51 / DS0436 6.12 vs 4.60 / 5.49 / 6.09. PKO on 8 Dec confirms SPW slightly weaker on Monday. Table values used.
- **CPI fuels m/m.** GUS says -7.6%; a PKO tweet quoted by PAP 09:53 says -7.4%. GUS used.
- **Services production, August.** The corrected Eurostat release (PAP 4 Dec 15:29) gives 5.6%; Erste on 7 Dec gives 6.4%. Each fact quotes its own source. September is 6.2% in both.
- **PMI.** There is no PAP article. The first dated mention is the Skrot of 1 Dec 17:13, though the release was 09:00 per bank calendars. Same window.
- **BGK offer PDF.** Created 7 Dec 11:49 but first published 8 Dec 15:08. Placed at R9 Dec.
- **GPWB.** The 26 Nov change took effect after the 30 Nov session: NZ0332 into BWZ, TBSP still 19 bonds. Stats, units and counts were taken from the November part-2 research and not re-downloaded. No Treasury bond-index communique appeared 30 Nov-10 Dec.

## Not used / outside the windows
- Pre-window (context only):
  - President's PIT/CIT and sugar-levy vetoes
  - EC ESI November (Erste 30 Nov restates it)
  - NBP 2025 financial-system development report
  - November auctions, the BGK 26 Nov tender and the WZ coupon notice (~20 Nov)
- Post-window (excluded):
  - switch offer 14 Dec and auction 16 Dec
  - final CPI and core, 15 Dec
  - Senate MPC hearing 15 Dec and vote 16-18 Dec
  - CPN decision
  - MoF Q1 2027 / January plan and the 2027 calendar (part 2)
  - November FX-account notice
  - November retail-bond sales
  - Senate budget vote
  - GPWB 28 Dec communique
  - The Fed's 9 Dec decision (PAP 20:16) is in the window and used. Its market effects come only from the 10 Dec FX/FI items.

## Gaps
- MoF DB and gov.pl not cross-checked (unreachable).
- Additional-sale offer amount not found.
- November retail-bond sales not published in the windows. There was also no explicit 2026 financing ratio and no budget execution after October.
- No December MPC voting record. Votes are published with the minutes, outside the windows.
- Millennium 7-10 Dec missing.
- 22 PAP items not fetched (judged irrelevant).
