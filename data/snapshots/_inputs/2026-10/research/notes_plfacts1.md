# PIT facts 30 Sep - 14 Oct 2026 (report dates 1-15 Oct) - working notes
Output: facts.json (same folder). Keys: mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta - schema of 2026-09 facts_poland_1.json.
- scripts/validate.py: 0 errors.
- 6 warnings, all benign:
  - BGK switch offer: sold/demand/additional are None (results outside the windows).
  - 14 Oct sale: line types are compared with the template's first line, an NZ0928 floater with avg_yield None.
- Month-relative renames: gpwb.effective_change `stats_as_of_2026_08_26` -> `stats_as_of_2026_09_28`.
- mof_ops shapes that differ from Sep P1, because Sep P1 had no such operation:
  - tbill_sale = July P1 shape.
  - full sale with results = Sep P2 shape.
  - switch_or_buyback (n/a) = July P1 shape, replacing Sep P1's `sale_or_tbill`.
- No `switch` entry: there was no switch in October.
- Consumer check (write_facts_sep.py logic): the 14 Oct sale is the only op with lines. Line sums equal the totals (12,004.4 / 20,230.4); additional sale 1,412.5; total 13,416.9.
Builder: scripts/build.py, with build_lib.py (windows, URL helpers, article-time check) and facts_list.py (124 facts).
- The article-time check compares every exact-timestamp fact with the feed time: 0 mismatches.
- Helpers rebuilt:
  - fetch_list.sh, listparse.py, fetch_art.sh;
  - h2t.py (body = `field--name-field-body`);
  - skrot.py (dedup of Skrot paragraphs);
  - oh_rows.py (MoF bond DB -> work/oh_oct1.json);
  - bankx.py (PKO 'POL:' / Millennium 'PL:' paragraphs -> work/bank_pl.txt);
  - fxshow.py (PAP FX/FI tables).
Raw downloads:
- dl/list: strefainwestorow listing p98-140. dl/art + dl/txt: 772 PAP items dated 30 Sep-14 Oct, all with times; work/times.json.
- dl/gov:
  - komunikaty-dlug p1-3;
  - October plan page + PDF (.hdr);
  - Q4 plan page + PDF (.hdr);
  - zmiana-listy-dspw page.
- dl/db: OH.xlsm (bonds) and BS.xls (T-bills), downloaded 7 Dec; Last-Modified 25 Nov / 18 Nov.
- dl/res: pko (list_30-45, item pages, 11 PDFs), mil (11 dailies), erste (archiwum.html + 11 PDFs). work/res: pdftotext.
- dl/gpwb: kal.html, listing offsets 0-30.
Windows: R1 Oct = 30 Sep, R2 = 1 Oct, R5 = 2-4 Oct, R6 = 5 Oct, R7 = 6 Oct, R8 = 7 Oct, R9 = 8 Oct, R12 = 9-11 Oct, R13 = 12 Oct, R14 = 13 Oct, R15 = 14 Oct.
Timestamps:
- PAP article times exact; Skrot 17:0x/21:xx and weekend digests = upper bound.
- PKO/Millennium/Erste PDF CreationDate (+02'00') = local upper bound.
  - Erste 9 Oct (10:55) and 12 Oct (11:01) were created late.
- gov.pl/GPWB pages = date only. MoF DB = trade dates. CEST throughout.

## Access tips (7 Dec 2026)
- strefainwestorow `wiadomosci?page=N` (~30 items/page):
  - 30 Sep = p135-137; 1 Oct = p132-135; 2 Oct = p130-132; 3-4 Oct = p129; 5 Oct = p127-129; 6 Oct = p125-127; 7 Oct = p123-125.
  - 8 Oct = p120-123; 9 Oct = p119-120; 10-11 Oct = p118; 12 Oct = p116-118; 13 Oct = p114-116; 14 Oct = p111-114; 15 Oct starts p111.
  - Article fetch: xargs -P 16, ~8 min, no retries needed.
  - All 26 Skrot digests present (9 Oct has two 17:0x issues). 'Tydzien w kraju' on 5 and 12 Oct.
- The PAP feed has MoF auction headlines this time:
  - 14 Oct 15:14 result with a per-line table;
  - 15:12 additional sale;
  - 17:13 'needs fully financed'.
- The PAP feed has no headline for:
  - the T-bill tender: result only in the Skrot 2 Oct 17:02, offer nowhere;
  - the 14 Oct offer;
  - the BGK switch offer: Skrot 13 Oct only;
  - PMI: Skrot only;
  - Aug C/A: headline only in the Skrot 14 Oct 17:13 (NBP description article 14:01).
- gov.pl answered first time with a browser UA. The komunikaty-dlug entries in the windows are only 30.09 (October plan, Q4 plan) and 02.10 (DSPW change). Later titles were seen only: 15.10 FX account, 20.11 WZ.
- Plan PDFs:
  - October plan, attachment 26d41f12-...: CreationDate 30 Sep 14:15:12.
  - Q4 plan, attachment 526eace9-...: CreationDate 30 Sep 14:20:09.
  - Both: HTTP Last-Modified 1 Oct 08:41/08:40 CEST - a re-upload.
- PKO: `centrumanaliz.pkobp.pl/aktualnosci?offset=30..45`; cdn-netpr PDF ids are listed in work/pko_pdfs.txt.
- Millennium `documents/d/guest/dailyYYMMDD`: all 11 days exist.
- Erste archive page fetched fine on the first try (the shared SP/dl copy was a CloudFront 504). Ids 169761-169821; work/erste_ids.tsv.
- GPWB listing and calendar: browser UA + Accept/Accept-Language headers + cookie jar; worked first time.
- Not tried: bgk.pl and nbp.pl, blocked in earlier months; statement/conference read via PAP.

## Key findings
- MoF October plan + Q4 plan (gov.pl 30.09; content first dated Skrot 30 Sep 17:06; R1):
  - Sales 14 Oct (7-12bn), 22 Oct (8-14bn), 28 Oct (7-12bn) in OK0129/PS1031/NZ0332/DS0436 + other.
  - No switch. 51-week T-bills 2 Oct, 2-4bn. Retail offer unchanged.
  - Q4: 6-7 sales 60-90bn, 1-2 switches.
  - Drop (15:11/15:20): ~94% of 2026 needs financed; accounts ~170bn at end-September; non-residents -2.5bn to 201.6bn.
- T-bill 2 Oct, PL0000006243 (maturity 28 Sep 2027):
  - DB final offer 2-3bn.
  - Sold 3,001m (NK 100) on 4,756m demand at 95.8191 = 4.40%.
  - Additional sale 612m of 658m.
  - Result first dated Skrot 2 Oct 17:02 -> R5. The additional sale is DB only.
- 14 Oct sale (settle 16 Oct):
  - Offer 8-12bn (MoF 12 Oct; first dated PKO 13 Oct 08:04 -> R14).
  - Series NZ0928/OK0129/PS1031/NZ0332/DS0436 first dated Millennium 14 Oct 08:36 -> R15.

    | Line | Sold (NK) | Demand | Price | Yield |
    |---|---|---|---|---|
    | NZ0928 | 1,170 | 3,847 | 98.81 | - |
    | OK0129 | 1,624 (244) | 3,662 | 89.30 | 5.090% |
    | PS1031 | 5,427 (600) | 6,688 | 95.05 | 5.913% |
    | NZ0332 | 2,655.4 (375) | 4,085.4 | 93.25 | - |
    | DS0436 | 1,128 (170) | 1,948 | 92.20 | 6.356% |

  - Total 12,004.4 / 20,230.4 (cover 1.69).
  - Additional sale 1,412.5m of 1,798m (NZ0928 5, NZ0332 752, DS0436 655.5).
  - MoF: 2026 needs fully financed (17:13).
- New line NZ0332 (PL0000119590, POLSTR floater, maturity 25 Mar 2032):
  - Named in the plan 30 Sep; 'nowa seria' in the PAP weekly 12 Oct.
  - First sale 14 Oct.
  - Letter of Issue and GPW admission not found in the windows.
- MoF report (PAP 8 Oct 10:39, R9):
  - accounts 169.7bn;
  - consolidation 193.6bn;
  - 55.2bn still to transfer; 56.1bn of 2026 debt left;
  - average maturity domestic 4.11y, total 5.71y.
- Retail bonds September 7,857.2m (9 Oct, R12).
- BGK:
  - Q4 plan: FPC tenders 29 Oct, 13 and 26 Nov, 10 Dec (Skrot 30 Sep, R1).
  - Switch 15 Oct: sells FPC0229/0231/0931/0235, buys FPC0427 (Skrot 13 Oct, R14). Switch price 988.90 (14 Oct 15:12, R15). Result outside.
- MPC:
  - Decision 7 Oct 15:59: hold at 3.75%, as expected.
  - Statement: new risk 'regulatory energy-price decisions'; 'ensure' instead of 'maintain'.
  - Conference 8 Oct: October CPI may return near target; no second-round effects; no November hike foreseen, but ready.
  - Kotecki 9 Oct: Nov motion if the projection misses. Minutes 9 Oct.
  - Wnorowski 12 Oct: considers a Nov hike. Maslowska 14 Oct: December hike possible. Litwiniuk/Dabrowski 14 Oct.
- Data:

  | Release | Actual | Consensus |
  |---|---|---|
  | Flash CPI | 4.0% | 4.1% |
  | PMI | 49.0 | 48.0 (PKO calendar) |
  | Final CPI | 4.1% | 4.0% |
  | Aug C/A | -3,567m EUR | -2,533m (PAP) |
  | Unemployment | 5.8% | 5.8% |

  - GDP 2025 revised to 3.8%.
- Fiscal:
  - President signed the windfall tax 1 Oct 22:30.
  - CPN restarted 2 Oct (VAT 8% / excise to end-2026; cost 5.24-5.3bn).
  - Final 2027 draft: deficit 281.2bn, net needs 315.96bn.
  - Debt strategy: GG 76.6% in 2030; 55% threshold crossed in 2028.
  - Fitch 12 Oct: GG deficit 7.3% / 7.1% / 6.5%.
  - IMF 13 Oct.
  - Fiscal Council 14 Oct 18:20.
- GPWB: the 28 Sep communique took effect after the 30 Sep session. PS1031 enters TBSP (20 bonds), B3Y (12) and B5Y; no exits. No bond-index communique in the windows.

## Flags for other agents (incidental)
- PAP FX/FI 8 Oct 09:37 table: EUR/PLN '4,4817' at 09:35 - apparently a typo (~4.38); not used.
- PAP FX/FI 13 Oct am published twice (10:05 and 10:21 re-issue).
- Erste 1 Oct says flash CPI 4.0% matched 'consensus' (PAP consensus 4.1%).
- PKO calendar column order is Poprzednio / Konsensus / PKO BP / Odczyt (PMI: consensus 48.0, PKO 48.8).
- PAP 30 Sep 09:56 article says full September CPI on 15 Oct; GUS published it 14 Oct (PAP weekly 12 Oct already said Wednesday). Core was 15 Oct.
- Skrot 30 Sep 17:06 drops Drop's number ('ok. mld zl'); the PAP headline 15:11 says ~170bn.

## Not used / outside the windows
- 15 Oct and later:
  - core CPI;
  - BGK switch result;
  - GDP quarterly revisions (16 Oct);
  - 15.10 FX-account notice;
  - 22/28 Oct offers/results;
  - Erste 15 Oct;
  - NZ0332 admission/first BondSpot fixing (first seen in a shared raw file dated 19 Oct - not used);
  - GPWB 28 Oct.
- Pre-window context only: September sales/switch, 28 Sep GPWB communique (restated as effective 30 Sep), budget/strategy adoption 29 Sep, 10 Jul T-bill (comparison).

## Gaps
- T-bill final offer and additional sale only in the MoF DB (no dated text); MoF T-bill communiques not retrieved.
- 14 Oct offer communique (12 Oct) not retrieved: the amount is dated by PKO 13 Oct, the series only on 14 Oct.
- NZ0332 issue letter and listing not found. BGK switch amounts not found.
- Plan PDFs re-uploaded on 1 Oct (Last-Modified); content matches the Skrot of 30 Sep.
- Wnorowski interview time: first dated PKO 12 Oct 08:15. If it was out on 9-11 Oct it would belong to R12.
- Sejm committee vote on Glapinski (probably 9 Oct): first dated 12 Oct (R13).
- No MPC voting record in the windows. Members without remarks found: Duda, Zarzecki, Janczyk, Tyrowicz.
- Consensus differences for C/A: PAP -2,533m; PKO calendar -2,470m; Millennium -2,700m; Erste -3,600m.
