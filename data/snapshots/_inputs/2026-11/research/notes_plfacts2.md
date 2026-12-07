# PIT facts 16-29 Nov 2026 (report dates 17-30 Nov) - working notes
Output: facts.json (keys mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta; schema of the September facts_poland_2.json, month-relative keys renamed aug->oct, e.g. changes_vs_oct, oct_official_stats, oct_reference; unit_changes {oct, nov, diff}) and index_portfolios_2026-11-30.json (schema of index_portfolios_2026-09-30.json; changes_vs_2026-10-30, base = own parse of the 28 Oct communique PDF).
wz_coupons: one entry (the May/Nov WZ lines from 25 Nov), same shape as the September WZ entry. No NZ/PP notice in the windows.
Builder: scripts/build.py (+ facts_data.py = the facts list, build_rest.py = mof_ops/new_series/bgk/wz/mpc/data/digest/meta, common.py = windows, URL and time helpers, gpwb_parse.py = GPWB PDF-text parser). build.py also reconciles the GPWB units with the MoF DB (25 unit changes, 0 mismatches), checks the HTML communique against the PDF (consistent) and checks each PAP-sourced exact time against the article time (0 mismatches after fixes).
validate.py (vs the September templates; July facts_poland_1 for the 'redemption' op type): 0 errors, 3 warnings (redemption shape from July; new op type mof_statements in the budget_fx_account shape; bgk additional_sale_mn numeric where September had null). A negative test (swapped keys, wrong type, missing key) is caught.
Helpers: listparse.py, fetch_list.sh, fetch_art.sh, art2txt.py, h2t.py, govlist.py, oh_rows.py (MoF DB -> work/oh_novwin.json, trade dates 14 Oct-25 Nov), skfocus.py, fxshow.py, ctx.py (regex context grep), bankx.py (PKO/Millennium/Erste Poland extracts).
Raw downloads:
- dl/list (strefainwestorow listing pages p14-75), dl/art + dl/txt (981 PAP items dated 16-29 Nov), work/art_index.json (file, date, time, title, attachments, url).
- dl/att: PAP attachments - MoF offer/result/additional-sale PDFs for 18 and 25 Nov, BGK result and additional-sale PDFs 26 Nov, MoF budget PDF (X 2026), the PAP copy of the GPWB communique.
- dl/gov (komunikaty-dlug p1-3, November plan page + PDF, WZ notices of 20 Nov and 20 May + PDFs + headers, October FX-account page), dl/db (OH.xlsm, BS.xls + headers).
- dl/gpwb (Portfele_obligacji_2026_11_26.pdf and _2026_10_28.pdf + headers, communique pages c3027/c3001, calendar kal.html, listing pages, cookie jar).
- dl/res/{pko (listing offsets 0-25, item pages, PDFs 16-27 Nov), mil (9 dailies; 17 Nov missing), erste (10 PDFs; ids/stamps from SP/agent_nov_curves1/erste_meta.json)}.
Windows: R17=16 Nov, R18=17, R19=18, R20=19, R23=20-22, R24=23, R25=24, R26=25, R27=26, R30=27-29 Nov.
Timestamps: PAP article times exact. PAP Skrot 17:0x/21:xx and weekend digests = upper bound. Erste/Millennium/PKO PDF CreationDate (pdfinfo -isodates shows +01 = local) = upper bound. gov.pl = date only (time 00:00); coupon notices timed by their PDF CreationDate with Last-Modified recorded. GPWB = Last-Modified upper bound; the PAP attachment CreationDate gives the lower bound. CET throughout.

## Access tips (7 Dec 2026)
- strefainwestorow listing `https://strefainwestorow.pl/wiadomosci?page=N` (~30 items/page):
  - 16 Nov = p48-51; 17 Nov = p45-48; 18 Nov = p41-45; 19 Nov = p37-41; 20 Nov = p34-37; 22 Nov = p33 (no items on 21 Nov).
  - 23 Nov = p31-33; 24 Nov = p28-31; 25 Nov = p25-28; 26 Nov = p21-25; 27 Nov = p18-21; 28-29 Nov = p18.
  - Weekend Skrot: 22 Nov 20:19 and 29 Nov 20:02. The 27 Nov 21:00 Skrot needed a re-fetch.
- PAP feed this month HAS auction headline articles with the MoF PDFs attached (offers 16 Nov 15:01 / 23 Nov 15:02, results 18 Nov 11:37 / 25 Nov 11:48, additional sales 18 Nov 17:05 / 25 Nov 14:33). BGK offer (24 Nov 15:01), results (26 Nov 13:37) and additional sale (16:48) also carry PDFs.
  - The GPWB bond communique has a PAP/ESPI copy (26 Nov 17:56) with the PDF attached.
  - Attachment URLs: `https://strefainwestorow.pl/sites/default/files/attachments/<name>`. Use pdfinfo -rawdates/-isodates (plain pdfinfo prints 'UTC' for +01 dates).
- MoF:
  - `gov.pl/web/finanse/komunikaty-dlug?page=1&size=10` holds 16.11 (October FX account), 20.11 (WZ notice) and 30.11 (December plan - post-window). Pages need retries.
  - WZ notice attachment 66b04b92-938a-4190-8e71-8e2ecf22e067 (Last-Modified 13:46:15 GMT); the previous WZ notice (20 May) attachment 3e179d47-...; November plan attachment 83b4ec6c-....
- MoF DB: attachments d12c559c (OH.xlsm, Last-Modified 25 Nov 2026 14:11:04 GMT - includes the 25 Nov sale) and 31ac439a (BS.xls, 18 Nov; last T-bill auction 2 Oct).
  - First AS row PodazMin/Max = offer (8,000-12,000 on 18 Nov; 8,000-11,000 on 25 Nov). SD first row PodazMin = additional-sale offer (1,696; 1,905).
  - Switch rows: TypOperacji 'AZ' with TypTransakcji 'O' (negative amounts) for buybacks and 'S' for sales; 'ZG' rows zero.
- PKO: listing `centrumanaliz.pkobp.pl/aktualnosci?offset=0-25`; daily slugs `dziennik-ekonomiczny-<title>`; PDFs via cdn-netpr (curl -L). The PKO daily calendar table gives previous / consensus / PKO forecast / actual.
- Millennium `daily2611DD`: 17 Nov missing (gap); the Poland bullets are prefixed 'PL:'.
- GPWB:
  - Browser UA + Accept headers; the communique page needs the listing cookies, a Referer and the exact `&title=`.
  - Calendar: 26 Nov announcement, 30 Nov change; next 28 Dec / 30 Dec. The PDF name has no underscore variants: `_2026_11_26` (wrong variants deleted).
- bgk.pl and nbp.pl not used (blocked in earlier months); BGK documents came from PAP attachments.

## Key findings
- MoF supply in the windows: two sales, no switch, buyback or T-bill (12 Nov switch = part 1). Lines from the MoF DB, matching PAP and the MoF PDFs exactly.
  - 18 Nov (plan 7-12bn; offer 8-12bn, first dated PAP 16 Nov 15:01 -> R17; NZ0928 and DS1034 added): 11,991.25m at 17,406.995m demand (cover 1.45); additional 607.95m (offer 1,696m).
    - PS1031 5,323m @95.79 (5.750%); OK0129 2,193m @90.10 (4.890%); NZ0332 1,900m @92.76; DS0436 1,887.25m @92.78 (6.277%); NZ0928 390m @98.86; DS1034 298m @93.356 (6.075%).
    - Additional: OK0129 472, NZ0332 115, NZ0928 19, DS0436 1.95. Results PAP 11:37 -> R19; additional PAP 17:05 -> R19.
  - 25 Nov (plan 8-14bn; offer 8-11bn, first dated PAP 23 Nov 15:02 -> R24; WS0447 added): 11,000.65m at 17,716.65m (cover 1.61); additional 1,882.0m (offer 1,905m).
    - PS1031 5,571.75m @96.305 (5.626%); DS0436 2,242.4m @93.391 (6.187%); OK0129 1,465.5m @90.65 (4.640%); NZ0332 1,418m @92.453; WS0447 303m @73.22 (6.376%).
    - Additional: DS0436 1,212, PS1031 374, NZ0332 267, WS0447 15, OK0129 14. Results PAP 11:48 -> R26.
  - No statement on the share of 2026 needs financed; December plan only on 30 Nov (post-window).
  - WZ1126 matured 25 Nov: ~9,764m (14,152m - 4,387.921m switch buyback; derived), no in-window mention.
- Coupons: WZ1127/WZ0528/WZ1128/WZ1129/WZ1131/WZ0533 3.98% for 25 Nov 2026-25 May 2027 (WIBOR 6M 3.98% on 18/19/20 Nov); gov.pl 20.11, PDF 11:49 CET, Last-Modified 14:46 CET -> R23. Replaces 3.96%. Fixings cross-checked with agent_octnov_fix.
- MoF other items:
  - Budget deficit after October ~195.2bn (71.8%; PAP 16 Nov 16:34 -> R17); 12M 244bn (PKO). No 2026 budget amendment needed (20 Nov).
  - FX on budget accounts EUR 12.38bn end-October (8.51bn). December retail bond offer unchanged (24 Nov 15:17).
  - Szczerbak (26 Nov): FX funding supplementary, FX share target up to 25%; non-resident outflow risk limited (23 Nov).
- Ratings: no sovereign action. Fitch's Arispe (23 Nov 08:57): negative outlook may outlast the 2027 elections; watches the 7.1% 2027 GG deficit. Moody's: Bank Millennium outlook to positive (bank).
- EC: autumn forecast 17 Nov (GDP 3.5/2.7/2.7; HICP 3.3/4.4/3.9; GG deficit 7.1/7.1/7.2; debt 67.7/70.1/73.5). EDP held in abeyance for Poland and seven others (Skrot 25 Nov 17:02).
- MPC/NBP: split.
  - Hawks: Zarzecki (18 Nov: hike may be needed in Q1 2027) and Tyrowicz (interview first dated by Erste 20 Nov 09:01: rates much higher).
  - Doves: Dabrowski (Parkiet 18 Nov; PAP 24 Nov: no boom, stability most rational).
  - Kightley (18 Nov): projection CPI 4.2% in 2027, 2.8% in 2028, target in Q3 2028; hikes would anchor expectations. Litwiniuk (19 Nov): less hope for an NBP profit.
  - October vote: Tyrowicz's 100bp motion rejected. 2027 calendar published 22 Nov. Senate candidates Piatkowski and Leszczyna (motions filed 25 Nov). Zarzecki attends December, leaves for the NBP board on 2 Jan.
  - NBP froze TK accounts (16 Nov); State Tribunal vote for Glapinski not yet scheduled.
  - Market: hikes priced fell from ~100bp (16 Nov) to ~75bp (18 Nov) to ~1.5 hikes (25 Nov).
- Data, actual vs PAP consensus:
  - Core CPI 2.9 (2.9); HICP 3.7.
  - Wages 6.1 vs 6.0; employment -0.7 vs -0.8; PPI 8.0 vs 7.2; construction -9.3 vs -4.1; industry 0.1 vs 2.7; retail 3.5 vs 3.3 (banks quote 3.4).
  - M3 12.1 (PKO 12.1); unemployment 5.8 (MRPiPS 5.8); LFS 3.5%; GUS inflation expectations 25.0 (26.3); BWUK -14.2; composite 97.4; ESI 98.3. EC consumer inflation expectations 25.0 = GUS - flagged.
- Fiscal/energy:
  - 2027 gas cap adopted 17 Nov; power-price decisions due early/mid-December (Motyka); CPN extension decision within weeks (Domanski 17 Nov).
  - President: alcohol excise signed, VAT on drinks vetoed (18 Nov); will not sign the PIT/CIT bill, signed energy-intensive support (27 Nov).
  - EU summit without an MFF deal; ETS revenue to stay in Poland (Tusk 27 Nov).
- GPWB communique (26 Nov -> R27; effective after the 30 Nov session; holdings and stats as of 26 Nov):
  - NZ0332 enters GPWB-BWZ (10,172,259 units, 2.55%); no entries/exits in the fixed-rate indices; TBSP 19 bonds.
  - TBSP units: PS1031 +11.52m, OK0129 +7.05m, DS0436 +4.79m, PS0730 +2.19m, PS0131 +1.07m, DS1034 +0.30m, DS0727 -2.04m; BWZ NZ0928 +1.42m.
  - Units = MoF operations settled 29 Oct-26 Nov (28 Oct sale, 12 Nov switch, 18 Nov sale); the 25 Nov sale (settles 27 Nov) is excluded.
  - Two exports: the PAP attachment was created 15:07:59 CET; the served file was created 16:56:28 CET (Last-Modified 17:39 CET). Content is identical (parsed) - no regeneration issue. The HTML communique matches the PDF.
  - Stats: TBSP YTM 5.16% (5.48% on 28 Oct), mod dur 3.63, value 996.3bn; B1Y3Y 4.55%/1.96; B1Y4Y 4.76%/2.39.
- BGK:
  - FPC tender 26 Nov (offer first dated PAP 24 Nov 15:01 -> R25): 1,451.602m at 2,003.102m demand, plus 298m additional; per-series data from the PAP-attached PDFs (results PAP 13:37 -> R27).
  - KFD EUR 750m 10Y (17 Nov; 4.841%, MS+140bp). Dumicz (18 Nov): FPC 2027 domestic focus.
- Market path (PAP FX/FI close, OK0129 / PS1031 / DS0436 and EUR/PLN):

  | Date | OK0129 | PS1031 | DS0436 | EUR/PLN |
  |---|---|---|---|---|
  | 16 Nov | 4.93 | 5.76 | 6.28 | 4.4004 |
  | 17 Nov | 4.92 | 5.77 | 6.29 | 4.4012 |
  | 18 Nov | 4.85 | 5.74 | 6.27 | 4.4109 |
  | 19 Nov | 4.76 | 5.69 | 6.22 | 4.4314 |
  | 20 Nov | 4.77 | 5.71 | 6.24 | 4.4565 |
  | 23 Nov | 4.65 | 5.61 | 6.14 | 4.4447 |
  | 24 Nov | 4.67 | 5.64 | 6.17 | 4.4563 |
  | 25 Nov | 4.61 | 5.58 | 6.14 | 4.4791 |
  | 26 Nov | 4.59 | 5.57 | 6.13 | 4.4807 |
  | 27 Nov | 4.58 | 5.50 | 6.06 | 4.4695 |

  - EUR/PLN 3-year high ~4.49 on 26 Nov.

## Not used / outside the windows
- 30 Nov and later: November CPI flash, Q3 GDP structure, MoF December plan (gov.pl 30.11), MPC 1-2 Dec, dailies of 30 Nov+, listing pages for 30 Nov+ (seen while locating 27-29 Nov).
- Part 1 / pre-window, context only:
  - November plan (30 Oct) and Q4 plan (30 Sep); 12 Nov switch (reconciliation and WZ1126 only).
  - MPC 3-4 Nov decision and projection (only as cited by Kightley); Q3 GDP flash, final CPI and September C/A (13 Nov; only bank comments of 16 Nov).
  - October NZ0332 sales (history only); October GPWB portfolio (comparison base).

## Gaps
- Millennium 17 Nov daily not retrieved.
- WZ1126 redemption: no in-window mention; amount derived (~9,764m).
- No end-October State Treasury debt estimate and no '% of needs financed' statement found in the windows.
- No sovereign rating action (interview only).
- Skrot-only upper bounds: EDP abeyance (25 Nov), October MPC vote (19 Nov), Dabrowski/Parkiet (18 Nov), Zarzecki resignation and CJEU C-607/25 (26 Nov).
- Tyrowicz interview: first dated by Erste 20 Nov 09:01. A PAP Biznes release on the evening of 19 Nov would make it R20, but nothing in the feed shows one (Skrot 19 Nov 21:02 is silent), so it is placed in R23.
- Consensus discrepancies: retail PAP 3.3% vs 3.4% in PKO/Millennium; PPI PAP 7.2% vs 7.0% in the PKO table (both recorded).
- NZ0332 letter of issue not retrieved; bgk.pl/nbp.pl not used.
- EC consumer inflation expectations equal the GUS figures - probable PAP mix-up, flagged.
