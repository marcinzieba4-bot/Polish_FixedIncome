# PIT facts 30 Oct - 15 Nov 2026 (report dates 2-16 Nov) - working notes
Output: facts.json (same folder). Keys: mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta. Schema of 2026-09 facts_poland_1.json with month-relative names shifted two months: `outstanding_before_mn (November plan)` and `stats_as_of_2026_10_28`.
- scripts/validate.py checks top-level order, per-entry key lists/order (mof_ops, new_series and bgk matched by type), value types, R placement against the window map and facts_per_window. Result: 0 errors, 7 warnings:
  - 3 are position-based nullable `avg_yield` comparisons. NZ0332 is a floater with no yield in the DB.
  - The 18 Nov plan-only sale has `offer_mn` and `announced_window_report_date` null. Its type 'sale (PLAN ONLY ...)' was matched by prefix to September's 'sale (OFFER ONLY ...)'.
  - BGK `cooperation_and_funds` matches the key list of September's `foreign_issue` entry.
- Builder: scripts/build.py, a single file because `python3 -I` blocks sibling imports. Helpers:
  - listparse.py, fetch_art.sh, h2t.py, rd.sh (article text), skday.py (Skrot domestic lines), skrot.py, fxfi.py (FX/FI text + quote table), govlist.py, erstelist.py, oh_rows.py (MoF bond DB -> work/oh_rows.json), resx.py (bank-daily front pages).

Raw downloads:
- PAP feed:
  - dl/list: strefainwestorow listing p40-p90 (39 pages kept).
  - dl/art + dl/txt: 892 PAP items dated 30 Oct 07:02 - 15 Nov 20:02 (none empty).
  - dl/index.json, work/urls.txt, work/times.json, work/titles_times.txt.
- gov.pl: dl/gov holds komunikaty-dlug p1-3, the November plan page and PDF (+ header). dl/db: OH.xlsm and BS.xls (+ headers), downloaded 7 Dec, Last-Modified 25 Nov / 18 Nov.
- Bank dailies: dl/res/pko (10 item pages + 10 PDFs), dl/res/mil (10 dailies), dl/res/erste (10 PDFs + archive page). work/res holds pdftotext output (raw and -layout).
- dl/gpwb: copied from agent_oct_plfacts2 (Portfele_obligacji_2026_10_28.pdf, pdf.hdr, c3001.html/.hdr) plus kal.html and listing offsets 0-20. work/gpwb_1028.txt is the pdftotext output.

Windows (CET):

| Report | Window |
|---|---|
| R2 | 30 Oct-1 Nov |
| R3 | 2 Nov |
| R4 | 3 Nov |
| R5 | 4 Nov |
| R6 | 5 Nov |
| R9 | 6-8 Nov |
| R10 | 9 Nov |
| R12 | 10-11 Nov (11 Nov is a holiday) |
| R13 | 12 Nov |
| R16 | 13-15 Nov |

Timestamps:
- CET (UTC+1) throughout, since all windows fall after the 25 Oct switch.
- PAP article times are exact. PAP Skrot 17:0x/21:xx and weekend digests are upper bounds.
- PKO, Millennium and Erste PDFs: the raw CreationDate is in UTC, so +1h is used as the local upper bound.
- gov.pl and GPWB pages give the date only; file times (PDF metadata, HTTP Last-Modified) are noted where useful.

## Access tips (7 Dec 2026)
- strefainwestorow listing `https://strefainwestorow.pl/wiadomosci?page=N`:
  - Pages 40-90 cover 30 Oct-15 Nov.
  - Plain curl, xargs -P 16, background run; 892 items, no re-fetch needed.
  - Skrot digests are present for every day: 17:00 and 21:00 on weekdays, single digests on 31 Oct-1 Nov, 7-8 Nov, 11 Nov and 14-15 Nov.
  - 'TYDZIEN W KRAJU' weeklies on 2 and 9 Nov.
- PAP feed: MoF auction communiques do appear as headlines this time:
  - switch offer 9 Nov 15:01
  - switch result 12 Nov 13:54
  - BGK offer 10 Nov 15:01 and BGK result 13 Nov 15:02

  There is no PMI article with consensus (bank calendars used). The C/A headline appears only in the Skrot 13 Nov 17:08, with the NBP commentary at 14:15.
- MoF `gov.pl/web/finanse/komunikaty-dlug`:
  - The only in-window entry is 30.10 (November plan). The 16.11 FX-account notice and later items were seen as titles only.
  - The November plan PDF attachment 83b4ec6c-... has CreationDate 29 Oct 15:09:50 CET and HTTP Last-Modified 30 Oct 08:53:41 CET, i.e. uploaded before the 15:00 slot.
- MoF DB: `oh_rows.py` over 2026-10-29..2026-11-15 returns only the 12 Nov switch:
  - 6 S/AZ rows, 4 O/AZ rows, and 6 S/ZG rows with zero sold.
  - No SD (additional sale) rows and no T-bill rows.
- PKO:
  - centrumanaliz item pages and cdn PDFs.
  - The 9 Nov PDF was regenerated at 16:08 CET, but PAP FX/FI 09:51 already quotes its text.
- Erste: ids 169850-169889, with the upload time in the URL (time2026MMDDhhmmss). The 13 Nov file was uploaded 13:04 (created 08:36).
- Millennium: `daily26MMDD` exists for all 10 window days. The 13 Nov file has Last-Modified 13:06 (created 08:44).
- GPWB: no Treasury bond-index communique in the windows. The calendar gives 26 Nov announcement / 30 Nov change and 28 Dec / 30 Dec.
- Not used: nbp.pl and bgk.pl (blocked in earlier months; NBP/BGK items taken from PAP).

## Key findings
- MoF November plan (gov.pl 30 Oct; R2):
  - Switch 12 Nov (settle 16 Nov): sells OK0129/PS1031/NZ0332/DS0436 plus possible others; buys back WZ1126 14,152m, OK0127 15,099m, PS0527 23,987m and DS0727 37,444m.
  - Sales 18 Nov (7-12bn) and 25 Nov (8-14bn), 15-26bn in total. No T-bills; retail terms unchanged.
  - PKO (30 Oct) had expected ~30bn including a ~7bn switch.
  - Drop: budget accounts ~200bn at end-October.
- 12 Nov switch (the only MoF auction in the windows):
  - Offer (PAP 9 Nov 15:01; R10) added PS0131 and WS0437 to the plan list. It came a day before the 'Tue 15:00' slot in the PAP weekly.
  - Result (13:54; R13): sold 8,110.128m on demand of 9,767.681m. Per line, sold and price/yield:

    | Line | Sold (m) | Price / yield |
    |---|---|---|
    | OK0129 | 2,945.575 | 4.865% |
    | PS1031 | 2,415.925 | 5.653% |
    | NZ0332 | 1,077.859 | 92.88 |
    | PS0131 | 1,069.413 | 5.491% |
    | DS0436 | 518.537 | 6.181% |
    | WS0437 | 82.819 | 6.282% |

  - Bought back 7,532.825m:

    | Line | Bought back (m) | Switch price |
    |---|---|---|
    | WZ1126 | 4,387.921 | 100.01 |
    | DS0727 | 2,036.454 | 99.267 |
    | PS0527 | 1,073.450 | 100.096 |
    | OK0127 | 35.0 | 99.337 |

  - Net new supply +577m. PKO had expected >8bn sold. DB totals equal PAP's.
- BGK FPC 13 Nov (offer 10 Nov 15:01; R12):
  - Sold 2,027.110m on demand of 2,448.110m, plus an additional sale of 218.9m (PAP 15:02; R16).
  - Per-series data not found.
- GPWB: the change announced 28 Oct took effect after the 30 Oct session (R2):
  - TBSP: PS0527 out, 19 bonds remain.
  - B1Y3Y +DS1029; B1Y4Y +DS1030; B1Y5Y +PS1031; B3Y5Y +PS1031/-DS1029; B3Y -DS1029; B5Y -PS1031; BWZ unchanged.
  - TBSP stats as of 28 Oct: YTM 5.48%, mod dur 3.65, value 957.5bn.
- Ratings:
  - S&P, Friday 6 Nov evening (after the 21:02 Skrot; PAP article 8 Nov 19:16; R9): FC A- affirmed, LC cut A -> A-, both outlooks to negative. Deficits >6% of GDP; net debt ~70% by end-decade.
  - DBRS: cut to A-, outlook stable (was negative). PAP 8 Nov 19:19; R9.
  - S&P put Pekao's outlook on negative (9 Nov 17:13).
  - Before the decision, PKO expected no change, while Erste and Millennium expected or flagged a negative outlook.
- MPC/NBP:
  - 4 Nov hold at 3.75% (R5). Projection CPI 2027 3.1-5.3% (central 4.2), 2028 1.4-4.4% (2.8); back at target in Q3 2028.
  - Glapinski 5 Nov (R6): 'clearly hawkish, we fear we will have to raise rates'; December customarily no move.
  - Hawkish comments: Tyrowicz, Wnorowski and Zarzecki (6 Nov; R9), Maslowska (January rather than December; 10 Nov; R12), Duda (12 Nov; R13), Janczyk (December hold possible; 13 Nov; R16).
  - October minutes and the MPC opinion on the 2027 budget (6 Nov; R9).
  - NBP board: countersignature 3 Nov (R4), appointments and Senate dismissals of Kotecki/Litwiniuk 6 Nov (R9). Senate MPC nominations run 9-25 Nov (R10).
- Data:

  | Release | Actual | Expected | R |
  |---|---|---|---|
  | CPI flash | 3.5% | 3.7% | R2 |
  | PMI | 50.0 | ~49.4 | R3 |
  | Q3 wages | 6.2% | 5.7% | R10 |
  | Unemployment | 5.8% | 5.8% | R10 |
  | GDP flash | 3.5% | 3.6% | R16 |
  | CPI final | 3.5% (core seen <3%) | | R16 |
  | C/A Sep | EUR -718m | -2,579m | R16 |

- Fiscal:
  - Windfall fuel tax from 1 Nov (~5.2bn).
  - Domanski: 2026 GG deficit ~6.7% of GDP vs the 7.1% plan (6 Nov; R9).
  - 2027 household gas cap of 197.29 PLN/MWh (draft, 13 Nov; R16).
  - SAFE: 6bn for the uniformed services (10 Nov).
  - KPO payment of 55bn expected ~20 Nov (6 Nov).
- Market path: OK0129 / PS1031 / DS0436 PAP quotes, and EUR/PLN:

  | Time | OK0129 | PS1031 | DS0436 | EUR/PLN |
  |---|---|---|---|---|
  | 30 Oct 16:40 | 4.98% | 5.82% | 6.33% | |
  | 5 Nov 17:00 | 4.72% | 5.55% | 6.08% | |
  | 9 Nov 17:00 | 4.79% | 5.61% | 6.13% | |
  | 12 Nov 15:35 | 4.86% | 5.67% | 6.19% | |
  | 13 Nov 15:36 | 4.97% | 5.80% | 6.31% | |

  EUR/PLN peaked at ~4.42-4.4258 (2-3 Nov) and stood at 4.406 on 13 Nov.

## Flags for other agents (incidental, not used in facts.json)
- Bank close tables show a 2Y benchmark roll that is not a market move: PKO 2 Nov close at 5.02% (+42bp); Millennium 3 Nov close at 4.94% (+35bp).
- The TK crisis (30 Oct onwards) is political background for PLN. Commerzbank is the most bearish on PLN in CE3, and IBRiS shows 77.8% saying the crisis lowers credibility.
- PKO 13 Nov: the market prices almost 100bp of NBP hikes over 2027.

## Not used / outside the windows
- Pre-window, context only:
  - October sales (14/22/28 Oct), including the NZ0332 debut.
  - GPWB 28 Oct communique, restated as the change effective 30 Oct.
  - Q4 plan; earlier Fitch and Moody's decisions.
  - WZ notices of 20 May and 22 Sep.
- GUS revision of Q2 GDP to 4.1% (Q1 3.7%): its date is not established. PAP 9 Nov calls it 'recent', and the MPC used 4.1% on 4 Nov. Treated as known context.
- Post-window: 18/25 Nov sales, FX-account notice 16.11, WZ notice ~20 Nov, GPWB 26/30 Nov, SKRM 16 Nov, core CPI 16 Nov, Q3 GDP details 30 Nov, November voting record. Bank-daily titles and listing items after 15 Nov were seen as titles only.

## Gaps
- MoF switch communique attachments were not retrieved; per-line data comes from the MoF DB.
- BGK FPC per-series results were not found.
- Exact release times for S&P and DBRS were not captured.
- No financing-ratio or budget-execution update was published in the windows.
- No PMI consensus article; C/A consensus differs by source.
- nbp.pl and bgk.pl were not used.
- PKO 9 Nov, Erste 13 Nov and Millennium 13 Nov PDFs are re-uploads; their morning content is assumed unchanged.
