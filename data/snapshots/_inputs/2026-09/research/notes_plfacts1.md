# PIT facts 31 Aug - 14 Sep 2026 (report dates 1-15 Sep) - working notes
Output: facts.json (same folder). Keys: mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta. Schema of 2026-08 facts_poland_1.json (scripts/validate_sep.py: 0 errors; 5 warnings = the switch's `outstanding_before_mn (September plan)` key, the month-relative rename of August's `(August plan)` key, as in August). gpwb.effective_change uses `stats_as_of_2026_08_26` (month-relative rename of `stats_as_of_2026_07_28`; adds a B3Y row). No key outside the May-Aug union otherwise.
Builder: scripts/build.py (= b1_head.py MoF/new series/BGK + b2_facts.py facts + b3_tail.py GPWB/WZ/MPC/data/digest/meta). Helpers (from agent_aug_plfacts1/2): listparse.py, fetch_art.sh, h2t.py, rd.py, skrot.py, govlist.py, govpage.py, oh_rows.py (MoF bond DB -> work/oh_sep.json), bs_rows.py (T-bill DB -> work/bs_sep.json), pko_txt.py + pko_focus.py (-> work/pko_focus.txt), mil_focus.py (-> work/mil_focus.txt), gpwblist.py, validate_sep.py.
Raw downloads:
- dl/list: listing p162-185 (p158-161 and p186-188 deleted unread after locating dates). dl/art + dl/txt: 674 PAP items dated 31 Aug-14 Sep (none empty). dl/index.json, dl/titles.txt, work/titles_times.txt.
- dl/gov: komunikaty-dlug p1-3, September plan page (sep_plan.html) + PDF (sep_plan.pdf + .hdr). dl/db: OH.xlsm and BS.xls (+ headers) copied from agent_aug_plfacts2 (downloaded 7 Dec; Last-Modified 25 Nov / 18 Nov).
- dl/res/pko (11 item pages + 11 PDFs), dl/res/mil (11 dailies), dl/res/erste (11 PDFs; 31 Aug-11 Sep copied from agent_sep_curves1/dl/erste, 14 Sep downloaded here). work/res: pdftotext (-layout and raw); work/erste_p1.txt (page-1 commentary).
- dl/gpwb: kal.html (calendar), communique listing offsets 30-50 (0-20 deleted after reading the titles). dl/web: bgk.html (403 page), nbp.html (Imperva block page).
Windows: R1 Sep = 31 Aug, R2 = 1 Sep, R3 = 2 Sep, R4 = 3 Sep, R7 = 4-6 Sep, R8 = 7 Sep, R9 = 8 Sep, R10 = 9 Sep, R11 = 10 Sep, R14 = 11-13 Sep, R15 = 14 Sep.
Timestamps:
- PAP article times exact. PAP Skrot 17:0x/21:xx and weekend digests = upper bound.
- PKO, Millennium and Erste PDFs: raw CreationDate carries +02'00', used as local CEST upper bound.
- gov.pl and GPWB pages = date only; file times (PDF metadata, HTTP Last-Modified) noted where useful. CEST throughout.

## Access tips (7 Dec 2026)
- strefainwestorow listing `https://strefainwestorow.pl/wiadomosci?page=N` (~30 items per page):
  - 31 Aug = p183-185; 1 Sep = p181-183; 2 Sep = p179-181; 3 Sep = p177-179; 4 Sep = p175-177; 6 Sep = p174-175 (weekend Skrot 20:32; 5 Sep no items).
  - 7 Sep = p173-174; 8 Sep = p171-173; 9 Sep = p169-171; 10 Sep = p167-169; 11 Sep = p165-167; 13 Sep = p165 (12 Sep no items); 14 Sep = p162-165; 15 Sep starts p162.
  - Plain curl, xargs -P 16, background run (~25 min this time - slower than in August); 674 items, none empty, no re-fetch needed.
  - All 26 Skrot digests present. 'TYDZIEN W KRAJU' weeklies on 31 Aug, 7 and 14 Sep. No PAP FX/FI pm item on 3 Sep in the listing (its 16:35 quotes appear in the 4 Sep am table).
- PAP feed: again no MoF auction headlines - the 2 Sep switch result only in PAP FX/FI 2 Sep 16:46 (Budzicki), the 16 Sep offer only in the Skrot 14 Sep 17:01; no PMI article (Skrot only); C/A headline only in the Skrot 14 Sep 17:01 (NBP comment on China 14:08 is a separate article); MPC members' Bloomberg/PAP Biznes interviews only in the Skrot.
- MoF `gov.pl/web/finanse/komunikaty-dlug?page=2&size=10`: the only in-window entry is 31.08 (September plan). Pages 1-2 also show later titles (15.09 FX account, 21.09 NZ/PP0931, 22.09 WZ, 28.09 University of Warsaw bonds, 30.09 Q4/October plans, Oct-Dec notices) - titles only.
  - September plan PDF attachment cfa8fe45-...: CreationDate 31 Aug 12:36 CEST (Word LTSC), HTTP Last-Modified 31 Aug 12:40:56 CEST. PAP weekly slot 15:00; first PAP item 15:13 (Drop).
  - gov.pl answered first time (browser UA).
- MoF DBs: `oh_rows.py OH.xlsm 2026-08-30 2026-09-14` -> only the 2 Sep switch (6 S/AZ, 5 O/AZ, 6 S/ZG rows with zero sold). T-bill DB: no rows. Rows after 14 Sep not extracted.
- PKO: listing `centrumanaliz.pkobp.pl/aktualnosci?offset=60` (7-11 Sep) and `offset=65` (31 Aug-4 Sep); 14 Sep is on offset=55 (whose other titles, 15-18 Sep, were seen). 5 items per page (one daily per day). Item pages hold the full text; cdn-netpr PDFs work with `curl -L`. The 7 Sep PDF is `..._2026_09_07_1_.pdf`.
- Millennium `daily26MMDD`: all 11 window days exist; page-3 calendar gives 'Konsensus rynkowy' (CPI, GDP, PMI, C/A).
- Erste: ids/timestamps from agent_sep_curves1/dl/ids.tsv: 169696 (31 Aug) ... 169726 (14 Sep).
- GPWB:
  - Listing `komunikaty-i-uchwaly-gpw?ph_main1_offset=30/40` holds the in-window items (cmn_id 2939 POLCBF 1 Sep, 2941 equity 3 Sep, 2946/2948/2950 XTB corrections 9 Sep, 2952/2954/2956 equity 11 Sep); no Treasury bond-index communique between 27 Aug (2932) and 28 Sep (2970, title only).
  - The listing and calendar needed browser UA + Accept headers and up to 4 retries (first tries returned an empty reply, curl exit 52).
  - Calendar `gpwbenchmark.pl/kalendarium-indeksow`: 31 Aug change; 28 Sep announcement; 30 Sep change.
- Blocked: nbp.pl (Imperva 'Pardon Our Interruption'), bgk.pl (HTTP 403, Cloudflare 'Just a moment').

## Key findings
- MoF September plan (gov.pl 31 Aug; R1):
  - Switch 2 Sep (settle 4 Sep): sells OK0129/NZ0331/PS1031/DS1033/DS0436/NZ0936; buys back PS1026 24,411m, WZ1126 14,974m, OK0127 15,529m, PS0527 24,467m, DS0727 38,929m.
  - Sales 16 Sep (settle 18 Sep) and 23 Sep (settle 25 Sep), 7-12bn each, OK0129/NZ0331/PS1031/DS0436/NZ0936 (+IZ/other). No T-bills. Retail coupons unchanged.
  - Drop: accounts >180bn at end-August. PKO: plan 14-24bn; high supply continues.
- 2 Sep switch (only MoF auction in the windows):
  - Lists = plan (R1); final-offer communique not retrieved; confirmation first dated Millennium 2 Sep 08:39 (R3).
  - Result first dated PAP FX/FI 2 Sep 16:46 (R3): 'MoF placed 4.3bn at demand of only 6bn'. MoF DB: sold 4,262.086m, demand 6,070.669m (cover 1.42), bought back 4,205.688m (tendered 5,950.931m), net +56.398m.
  - PS1031 2,730.641m @96.05 (5.650%); NZ0331 1,179.835m @94.35; OK0129 149.878m @89.355 (4.813%); DS0436 131.004m @94.05 (6.073%); DS1033 68.515m @101.12 (5.796%); NZ0936 2.213m @88.10.
  - Buyback: DS0727 1,484.522m @98.943; PS1026 989.5m @99.519; WZ1126 821.766m @100.118; PS0527 479.9m @100.03; OK0127 430m @98.61. No additional sale. ZG rows: zero sold (unlike August).
  - PKO: MoF cut ~2bn of bids, the smallest switch sale since May 2023.
- 16 Sep sale offer (Skrot 14 Sep 17:01 -> R15): 7-10bn of NZ0928, OK0129, NZ0331, PS1031, DS0436 (max cut from 12bn; NZ0928 added, NZ0936 dropped). Results = part 2.
- Other MoF items:
  - Non-residents +5.2bn to 204.1bn in July (12.4%); turnover 2,776.5bn (31 Aug).
  - MoF report (8 Sep): accounts 188.6bn at end-August; 76.8bn of 2026 debt left to redeem; 75.7bn to transfer; liquidity consolidation 190.6bn; average maturity 4.11y.
  - Retail bonds 8,239.1m in August (9 Sep). PDP Q2 2,147.8bn = 53.3% of GDP; EDP 64.5% (10 Sep). Capex after July 34.6% of plan (10 Sep).
  - Non-auction: CPK requests 7,422m of SPW for 2026 (3 Sep; no transfer in the windows); ME/MAP ask for 4bn of SPW in 2027 for mining (14 Sep).
  - No financing ratio, budget execution after August, FX-account, WZ/NZ notice or foreign issue in the windows.
- New series: none. PS1031 (PL0000119426, 4.75%, 25 Oct 2031) traded from 31 Aug, reopened in the switch; PAP FX/FI tables switched the 5Y benchmark PS0731 -> PS1031 on 14 Sep.
- BGK:
  - USD 2.5bn for the COVID-19 Fund priced 1 Sep (Skrot 2 Sep -> R3): 7.5Y 1bn +90bp, 12Y 1.5bn +120bp over Polish USD sovereigns (PKO 3 Sep).
  - FPC tender 10 Sep: offer PAP 8 Sep 15:01 (R9: FPC0229/0231/0931/0332/0235, min 500m); result Skrot 10 Sep 17:13 (R11): 1,225.66m at 2,131.667m demand + 178.8m additional (four series; split not found). Next tender 24 Sep.
- GPWB: the 27 Aug communique took effect after the 31 Aug session (no entries/exits; R1 first report on the new portfolios); no bond-index communique in the windows; next announcement 28 Sep, change 30 Sep.
- MPC:
  - Glapinski G20 (Skrot 1 Sep 21:03 -> R2): no pre-committed rate path, data-driven.
  - Duda (Bloomberg, Skrot 3 Sep -> R4): hold at least to end-2026; no case for hikes; cut hopes unjustified.
  - Decision 9 Sep 15:57 (R10): hold at 3.75% as expected; statement repeats July's key paragraphs; notes CPI 3.4% and probably higher core.
  - Glapinski 10 Sep (R11): stable 'to year-end, to mid-2027'; a cut 'absolutely unrealistic'; would hike on an upward CPI trend; 3-hike pricing 'tea leaves'; rating may be cut after the elections; 2027 guidelines unchanged.
  - Wnorowski (PKO 11 Sep 08:04 -> R14): hold possibly to end-1H27, risks toward hikes. Kotecki (Skrot 11 Sep 17:02 -> R14): 1-2 hikes if CPI stays >4%; Oct hold. Dabrowski (Skrot 11 Sep 21:06 -> R14): hold to Q2 2027.
  - No minutes or voting records in the windows.
- Data, actual vs consensus:
  - August flash CPI 3.4 / +0.4 m/m vs 3.1 / 0.1 (PAP); fuels +24.2% y/y.
  - Q2 GDP 3.9% (flash 3.8); investment 8.4 vs 7.7.
  - PMI 48.3 vs 49.5 (Millennium/PKO) / 49.8 (Erste).
  - Unemployment 5.9 vs 5.8. Reserves EUR 263.03bn.
  - July C/A -2,419m vs -2,202m (PAP); exports +10.3 vs 8.0, imports +12.6 vs 10.3.
- Fiscal and ratings:
  - 2027 draft follow-ups (PKO/Erste/Millennium 31 Aug; Erste report 2 Sep; Fiscal Council 14 Sep - 55% threshold risk 'very high').
  - Fuel: CPN ended 31 Aug, no extension (Motyka 1 Sep, cost >5bn); Pb95 ~7.63, diesel 8.39 zl/l (e-petrol 4 Sep); diesel may top 9 zl (11 Sep).
  - Windfall tax: future-profit design (Erste 3 Sep); new 60% draft on fuel firms for the 15 Sep government meeting (14 Sep 18:20).
  - PIT/CIT: President's office critical (4 Sep); CIT hike +2.83bn in 2027 (OSR, 3 Sep).
  - Ratings: no action; Moody's review 18 Sep and S&P 6 Nov first dated Erste via PAP 2 Sep 17:31; Fitch's Krzywicka (PKO 11 Sep): little consolidation before 2028.
- Market pricing (PAP and bank dailies):
  - 1 Sep: +50bp of NBP hikes fully priced by May 2027 (PKO); 36% odds of a Sept hike (Millennium).
  - 2 Sep: +25bp by end-2026, +50-75bp in 2027 (PKO's Budzicki). 7 Sep: ~75bp (PKO); almost 3 hikes by end-2027 (Erste).
  - 9 Sep: one hike by end-2026 (Millennium); 75bp by mid-2027 (PKO). 10 Sep: ~75bp within a year (ING); Glapinski: 'tea leaves'.
  - DS0436 (PAP pm): 6.04 (31 Aug 14:00) -> 6.07 (1 Sep) -> 6.14 (2) -> 6.09 (3, from the 4 Sep table) -> 6.08 (4) -> 6.15 (7) -> 6.13 (8) -> 6.17 (9) -> 6.23 (10) -> 6.27 (11) -> 6.40 (14 Sep).
  - PS0728: 4.45 -> 4.48 -> 4.52 -> 4.50 -> 4.48 -> 4.51 -> 4.47 -> 4.52 -> 4.53 -> 4.55 -> 4.70.
  - Bank views: CA - a 25bp hike in Q4 2026 after the November projection; PKO/Millennium/Erste/ING - hold, Millennium/PKO see cuts from mid/2H 2027; Erste - hold through 2027.

## Flags for other agents (incidental, not used in facts.json)
- Erste Codziennik 1 Sep (C = 31 Aug, UK bank holiday): PL IRS block headed 31.08 shows 0 / -1bp changes on most tenors although the text says IRS rose 6-7bp on 31 Aug; the 2 Sep block then shows +11-15bp - consistent with a stale LSEG feed on the UK holiday (precedent 5 May).
- Erste Codziennik 11 Sep: the IRS, FRA and bond blocks headed 10/09/2026 are identical to the 10 Sep issue (headed 09/09/2026) - stale tables (only WIBOR differs).
- PAP FX/FI tables changed the 5Y benchmark from PS0731 to PS1031 on 14 Sep (marked '* zmiana benchmarku'); the 14 Sep am table shows Friday's PS0731 levels (5.64/5.65) under the PS1031 label, and PAP's '5Y +24bp' on 14 Sep partly reflects the switch.

## Not used / outside the windows
- 15 Sep and later:
  - Final August CPI, core CPI, 16/23 Sep sale results and the 23 Sep offer, BGK 24 Sep tender, Moody's decision (18 Sep), budget execution after August, WZ/NZ/PP0931 notices (21-22 Sep), 15.09 FX-account notice, Q4/October plans (30 Sep), GPWB 28 Sep communique.
  - PKO titles 15-18 Sep, gov.pl titles Sep-Dec, GPWB listing items after 14 Sep, strefainwestorow listing pages 158-161: titles seen while locating pages only.
- Pre-window context, not re-used as new facts:
  - August sales and the PS1031 debut (26 Aug), 12 Aug switch, BGK 13/20 Aug tenders (yield/size comparisons only).
  - GPWB 27 Aug communique (restated only as the change effective 31 Aug), 2027 budget adoption (28 Aug), Fitch affirmation (21 Aug), July MPC minutes (27 Aug) and voting (21 Aug).

## Gaps
- MoF switch offer/result communiques not retrieved; switch per-line demand only from the MoF DB.
- BGK: per-series FPC results and the USD bonds' ISINs/coupons not found (bgk.pl 403).
- MPC:
  - Wnorowski's PAP Biznes interview not in the feed - dated by PKO 11 Sep 08:04 (alt R11 if it was out on 10 Sep evening).
  - Fitch analyst Krzywicka's remarks: original source/time not found (PKO 11 Sep).
  - No remarks found from Tyrowicz, Zarzecki, Maslowska, Litwiniuk, Janczyk. nbp.pl blocked: the statement and conference read via PAP.
- Consensus figures:
  - PMI: no PAP consensus (bank calendars 49.5-49.8).
  - C/A: PAP -2,202m vs PKO calendar -2,129m vs Millennium calendar -2,128.5m.
- Not published in the windows: financing ratio of 2026 needs, budget execution after August.
- Inconsistencies:
  - EDP debt Q2: MoF 64.5% vs PKO 64.6%.
  - Labour slack Q2: Eurostat/Erste 5.3% vs PKO 5.4%; the PAP Skrot 11 Sep writes 'II kwartale 2025'.
  - Q2 vacancy rate: GUS/PAP 0.80% vs PKO 0.78% (sa).
  - FPC 2027 issues 'up to 10bn' (fund plan, PAP 31 Aug) vs PKO's August mention of a 30bn 2027 FPC plan.
- Erste 2 Sep / PAP 14 Sep: Moody's review date 18 Sep (Friday evening) - schedule only; outcome not used.
