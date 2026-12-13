# PIT facts 15-29 Oct 2026 (report dates 16-30 Oct) - working notes
Output: facts.json (keys mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta; schema of the September facts_poland_2.json, month-relative keys renamed aug->sep, e.g. changes_vs_sep, sep_official_stats, sep_reference; unit_changes {sep, oct, diff}) and index_portfolios_2026-10-30.json (schema of index_portfolios_2026-09-30.json; changes_vs_2026-09-30).
wz_coupons: no notice in the windows, so the August no-notice shape is used (the September template holds real notices).
Builder: scripts/build.py (+ build_facts.py = the facts list, common.py = URL/window helpers). gpwb_parse.py = PDF text -> work/gpwb_parsed.json; recon.py = GPWB reconciliation -> work/recon.json.
Helpers (rebuilt): fetch_list.sh, listparse.py, fetch_art.sh, art2txt.py, govlist.py, h2t.py, oh_rows.py (MoF DB -> work/oh_oct.json, 24 Sep-5 Nov; work/oh_all.json 2025-26), skrot.py (-> work/skrot_focus.txt), fxshow.py, rd.py.
validate.py (vs the September templates, August no-notice wz_coupons precedent): 0 errors, 7 warnings:
- wz_coupons precedent note.
- additional_sale.total_mn is a float on 28 Oct (1,248.5).
- bgk additional_sale_mn and buyback_offers_mn are numbers here (null in the template).
- Empty template containers (bought_back, leave lists) leave the element types uncheckable.
Raw downloads:
- dl/list (listing p76-120), dl/art + dl/txt (990 PAP items dated 14-29 Oct, NBP rate tables skipped), dl/index_all.json.
- dl/gov (komunikaty-dlug p1-3, October plan page + PDF, Q4 plan page + PDF, September FX-account page).
- dl/db (OH.xlsm, BS.xls + headers).
- dl/att (two BGK result PDFs attached to PAP items 15 and 29 Oct).
- dl/gpwb (Portfele_obligacji_2026_10_28.pdf + pdf.hdr, communique page c3001.html + hdr, calendar kal.html, listing list_0-30, cookie jar).
- dl/res/{pko (listing, item pages, PDFs), mil (11 dailies), erste (archive page, ids.tsv, 11 PDFs)}.
- work/res: pdftotext of all dailies.
Windows: R16=15 Oct, R19=16-18, R20=19, R21=20, R22=21, R23=22, R26=23-25, R27=26, R28=27, R29=28, R30=29 Oct.
Timestamps: PAP article times exact. PAP Skrot 17:0x/21:xx and weekend digests = upper bound. Bank PDF CreationDate = upper bound (pdfinfo -isodates: +02 to 23 Oct, +01 from 26 Oct; both local). gov.pl = date only. GPWB = Last-Modified upper bound, CreationDate lower bound. CEST to Sun 25 Oct 03:00, CET after.

## Access tips (7 Dec 2026)
- strefainwestorow listing `https://strefainwestorow.pl/wiadomosci?page=N`:
  - 15 Oct = p109-111; 16 Oct = p106-109; 19 Oct = p104-106; 20 Oct = p101-104; 21 Oct = p98-101; 22 Oct = p96-98.
  - 23 Oct = p93-96; 26 Oct = p91-93; 27 Oct = p87-91; 28 Oct = p84-87; 29 Oct = p81-84; 30 Oct starts p78-81.
  - Weekends: 18 Oct (weekend Skrot 20:02) and 24-25 Oct (weekend Skrot 25 Oct 20:02), both on the page of the following Monday. No items on 17 Oct.
- PAP feed: unlike September, both MoF sales have headline items (22 Oct 11:42/11:43 opis; 28 Oct 11:50 opis), and so do both offers (20 Oct 15:06; 26 Oct 15:01).
  - The 22 Oct additional sale has its own item (15:29). The 28 Oct additional sale is only in PAP FX/FI 16:59 ('1.2bn') and Skrot 17:06 (1,248.5m).
  - PAP items link their attachments (`/sites/default/files/attachments/...pdf`), so the BGK result PDFs were fetched from there with per-series detail.
- MoF: `gov.pl/web/finanse/komunikaty-dlug?page=1&size=10` holds 30.09 (October plan, Q4 plan) and 15.10 (September FX account). The November plan is dated 30.10, which is post-window.
  - October plan attachment 26d41f12... (Last-Modified 1 Oct 06:41 GMT); Q4 plan 526eace9... (06:40 GMT).
- MoF DB: the same attachments, d12c559c (OH.xlsm, Last-Modified 25 Nov) and 31ac439a (BS.xls, 18 Nov). Both sales match PAP totals exactly.
  - SD PodazMin = additional-sale offer: 1,798m (14 and 22 Oct), 1,740m (28 Oct).
  - No OB/AZ/ZG rows in October.
- PKO: item slugs listed in scripts/common.py. The cdn-netpr PDFs work.
- Millennium: `daily2610DD` exists for all 11 days.
- Erste:
  - Own fetch of the archive page; the shared SP/dl copy was a CloudFront 504.
  - Ids 169824 ... 169844 with time stamps in common.py.
  - The 26 Oct issue was created 10:40 CET (late).
- GPWB:
  - The PDF needs a browser UA, Accept/Accept-Language headers and the cookie jar.
  - The communique page needs `cmn_id=3001&title=<URL-encoded full title>` plus a Referer and cookies. Without the title it returns 9 bytes.
  - Calendar: 28 Oct announcement / 30 Oct change; next 26 Nov / 30 Nov.
- BondSpot (SP/raw/bondspot_*.json): NZ0332 first appears in the quotes on 19 Oct (bid 93.15 / ask 93.40, no fixing).
- Not tried: nbp.pl and bgk.pl, which were HTTP 403 in September.

## Key findings
- MoF supply in the windows: two sales; no switch, buyback or T-bill. The 2 Oct T-bill and the 14 Oct sale are part 1.
  - 22 Oct sale:
    - Offer 8-14bn (= plan), first dated PAP 20 Oct 15:06 -> R21. NZ0928 and DS1034 were added to the plan list.
    - 13,978.76m sold at 18,070.76m demand (cover 1.29). Additional 760m (offer 1,798m).
    - Lines: PS1031 6,356.45m @94.57 (6.037%); NZ0928 2,175m @98.78; OK0129 2,079m @89.224 (5.193%); NZ0332 1,216m @93.105; DS1034 1,172.4m @91.901 (6.317%); DS0436 979.91m @91.61 (6.447%).
    - Additional by series: DS1034 348, DS0436 207, OK0129 177, PS1031 15, NZ0928 13.
    - Result PAP 22 Oct 11:42 -> R23. Settlement 26 Oct, the same day as the PS1026 redemption (23,421.687m outstanding per the DB).
  - 28 Oct sale:
    - Offer 8-12bn (plan 7-12bn; lower bound raised), first dated PAP 26 Oct 15:01 -> R27. PS0730 was added (first sale since 18 Feb).
    - 12,000.05m sold at 18,478.776m demand (cover 1.54). Additional 1,248.5m (offer 1,740m).
    - Lines: PS1031 3,703.05m @95.06 (5.919%); NZ0332 2,287m @92.955; DS0436 1,833m @91.961 (6.395%); PS0730 1,767m @96.35 (5.599%); OK0129 1,400m @89.54 (5.053%); NZ0928 1,010m @98.77.
    - Result PAP 28 Oct 11:50 -> R29. Settlement 30 Oct.
  - October total incl. additional 41,404.21m (14 Oct 13,416.9m in part 1). MoF says 2026 needs are fully financed (14 Oct, part 1); 2027 prefinancing has started at 3% (MoF via PAP, 23 Oct); Erste puts it at ~5% (29 Oct).
  - November plan NOT published by 29 Oct: slot Fri 30 Oct 15:00, gov.pl 30.10.
- New line NZ0332 (PL0000119590, POLSTR floater, Mar 2032; Letter of Issue 102/2026 of 30 Sep).
  - First sold 14 Oct (part 1). GPW resolution 1457/2026 of 15 Oct 17:55 -> R16: Catalyst trading from 19 Oct, last trading day 19 Mar 2032.
  - Re-opened 22 and 28 Oct. Outstanding 4,623.4m settled by 28 Oct, 7,079.4m after 30 Oct.
  - Not added to GPWB-BWZ.
- MoF other items:
  - Budget deficit after September 172.2bn (63.4%; PAP 15 Oct 14:53 -> R16).
  - FX on budget accounts EUR 8.51bn (13.06bn; 15.10).
  - ST debt 2,269.0bn (+0.9% m/m; Skrot 20 Oct 17:06 -> R21).
  - November retail rates unchanged (26 Oct 15:18 -> R27).
  - Windfall tax ~5.2bn (22 Oct).
  - EDP notification 21 Oct: GG deficit 2026 7.06% (PAP calculation), 2025 7.2%; debt 64.5% of GDP in Q2.
  - 12M FX repayments EUR 5,878m.
- Fiscal politics:
  - Sejm rejected the no-confidence motion against Domanski (20 Oct). Tusk asks the President to make Domanski deputy PM (21 Oct).
  - Sejm passed the PIT reform but dropped the 22% CIT for large firms (22 Oct; Erste: -6.2bn in 2027).
  - Senate committee (26 Oct) and Senate (27 Oct) restore the CIT hike and delete the PIT indexation. Drop: indexation would cost 4.1/8.9/13.8bn in 2028-30. PKO: the Sejm version threatens consolidation.
  - Pelczynska-Nalecz left the government (22 Oct).
- Ratings:
  - No Poland sovereign action in the windows. 2026 calendar per earlier records: Fitch 27 Feb/21 Aug, Moody's 20 Mar/18 Sep, S&P 8 May/6 Nov.
  - S&P 6 Nov is confirmed in PKO 22 Oct. Moody's France (23 Oct) and corporate actions (Energa, Kruk, BNP BP) are context only.
- MPC (mostly 'no November hike, not excluded'):
  - Dabrowski 16 Oct: no need to hike, a cut less likely.
  - Kotecki 16 Oct (NBP profit possible) and 20 Oct (react only to second-round effects on core).
  - Tyrowicz via PKO 19 Oct (hawkish). Zarzecki via Bloomberg/Erste 20 Oct (November hike not expected, not excluded; weak PLN).
  - September voting record (PKO 23 Oct 08:15 -> R26): Tyrowicz's 100bp hike motion rejected by all other members.
  - NBP board countersignature pending (16/27 Oct). Lipinski's term ends 4 Nov. Glapinski took over two of his departments (27 Oct).
  - Bank views: Pekao (late reaction risk), Citi (50-75bp of hikes in 6 months), VIG/C-Quadrat (two hikes), PKO Petka-Zagajewska (first move a cut).
- Data, actual vs PAP consensus:
  - Core CPI 3.1 (in line; banks 3.2).
  - Industry 4.6 vs 3.1; PPI 6.1 vs 5.8 (August revised to 4.8); wages 5.9 vs 6.1; employment -0.8 vs -0.8; construction -9.0 vs 2.4.
  - Retail 3.3 vs 4.1 (PKO cites a 3.6 consensus).
  - M3 12.5 (PKO cons. 11.5); unemployment 5.8.
  - GDP Q2 revised to 4.1 (from 3.9); HICP 4.0.
  - GUS price expectations 26.3 (27.2); BWUK -14.0; GUS climate 97.2; Pengab 27.8; NBP Quick Monitoring (27 Oct).
  - October CPI flash consensus 3.7% (due 30 Oct, outside).
- GPWB communique (published 28 Oct -> R29; effective after the 30 Oct session; holdings and stats as of 28 Oct):
  - PS0527 leaves TBSP (19 bonds). DS1029 enters B1Y3Y (7) and leaves B3Y5Y/B3Y. DS1030 enters B1Y4Y (10). PS1031 enters B1Y5Y (13) and B3Y5Y (6) and leaves B5Y (5). B3Y has 11. BWZ is unchanged at 9.
  - Units reconcile exactly with MoF operations settled 29 Sep-28 Oct (scripts/recon.py: OK): PS1031 +11,798,450; OK0129 +3,880,000; DS0436 +2,970,410; DS1034 +1,520,400; NZ0928 +3,363,000.
  - NOT regenerated: CreationDate = ModDate 28 Oct 12:31:06 CET; Last-Modified 17:41:19 CET; 9 pages; sha256 a20ecb22...
  - The HTML communique matches the PDF.
  - Stats: TBSP YTM 5.48% (5.50% on 28 Sep), mod dur 3.65, value 957.5bn; B1Y3Y 4.92%/2.02; B1Y4Y 5.13%/2.45.
- BGK:
  - FPC switch 15 Oct (13:17 -> R16): 1,560.653m sold into 4 lines, FPC0427 1,601.7m bought back @988.90.
  - FPC sale 29 Oct (12:13 -> R30): 2,942.491m at 3,212.491m (FPC0231 5.946%, FPC0235 6.580%), settlement 2 Nov. Additional sale 390.9m (15:28).
- Market path (PAP afternoon quotes, DS0436 / PS1031): 6.24/5.83 (15 Oct), 6.28/5.86 (16), 6.32/5.92 (19), 6.36/5.95 (20), 6.42/6.00 (21), 6.42/6.00 (22), 6.38/5.94 (23), 6.40/5.95 (26), 6.38/5.91 (27), 6.43/5.95 (28), 6.39/5.91 (29 Oct).
  - FLAG for the curves agents: PAP's 2Y quote line switched from PS0728 to OK0129 in the 28 Oct morning table ('zmiana benchmarku'). The 2Y read 4.67 (PS0728, 27 Oct), then 5.10/5.09 (OK0129).
  - EUR/PLN above 4.40 on 27-28 Oct.

## Not used / outside the windows
- 30 Oct and later:
  - CPI flash and the MoF November plan (gov.pl 30.10).
  - Dailies of 30 Oct and later. November PKO/Erste titles were seen while paging the archives; none was opened and none is quoted here.
  - gov.pl titles 30.10-30.11; GPWB 26 Nov communique (cmn_id=3027) and later listing items.
  - MoF DB rows after the 28 Oct trade date; strefainwestorow pages of 30 Oct-2 Nov.
- Part 1 / pre-window, context only:
  - October and Q4 plans (30 Sep); 2 Oct T-bill; 14 Oct sale (reconciliation only).
  - Maslowska and the Fiscal Council (14 Oct); September CPI final (14 Oct); September GPWB portfolio (comparison base).

## Gaps
- September MPC voting record: NBP publication time unknown (no PAP item; nbp.pl not reachable); placed at PKO 23 Oct 08:15, though it was possibly published on 22 Oct.
- Tyrowicz's Rzeczpospolita interview date was not verified (placed at PKO 19 Oct 07:56). Zarzecki's Bloomberg interview is placed at Erste 20 Oct 08:21.
- BGK 29 Oct offer communique (27 Oct slot) was not found in a dated source; the offer content comes from the 29 Oct results PDF. The per-series additional sale and the 15 Oct ZG result were not found.
- No PAP consensus for core CPI, M3 or unemployment (bank figures used). The retail consensus differs between PAP (4.1) and PKO (3.6).
- EC consumer inflation expectations (29 Oct: 26.3 from 27.2) equal the GUS figures of 21 Oct, the same pattern as in September. Flagged.
- PS1026 redemption: no dated in-window publication; the outstanding amount comes from the MoF DB.
