# PIT facts 30 Jun - 14 Jul 2026 (report dates 1-15 Jul) - working notes
Output: facts.json (same folder). Keys: mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta. Schema of 2026-06 facts_poland_1.json (scripts/validate.py: 0 errors; 3 warnings = the T-bill, offer-only sale and new-series entries use keys of the May facts_poland_1 / June facts_poland_2 templates, checked by scripts/validate2.py: no key outside the May+June union).
Builder: scripts/build.py. Helpers: listparse.py (listing -> dl/index.json), h2t.py (HTML -> dl/txt + dl/times.json), rd.py (article reader), skrot.py (Skrot sections -> work/skrot_pl.txt, deduped work/skrot_dedup.txt), govlist.py / govpage.py (gov.pl), oh_rows.py (MoF bond DB -> work/oh_jul.json), bs_rows.py (T-bill DB -> work/bs_jul.json), pko_txt.py (PKO item pages), paras.py, validate.py, validate2.py.
Raw downloads:
- dl/list: listing p248-280. dl/art + dl/txt: 719 PAP items dated 30 Jun-14 Jul. dl/index.json, dl/titles.txt, work/titles_times.txt.
- dl/gov: komunikaty-dlug p1-3, July plan page + PDF, Q3 plan page + PDF, ARP page (14.07). dl/db: OH.xlsm and BS.xls (copied from agent_jun_plfacts1, downloaded 27 Nov).
- dl/res/pko (11 item pages + 11 PDFs), dl/res/mil (11 dailies), dl/res/erste (11 PDFs copied from agent_jul_curves1). work/res: pdftotext (raw and -layout).
- dl/gpwb: kalendarium (kal.html), communique listing pages (offset 0-100), cmn_id 2879 page.
Windows: R1 Jul = 30 Jun, R2 = 1 Jul, R3 = 2 Jul, R6 = 3-5 Jul, R7 = 6 Jul, R8 = 7 Jul, R9 = 8 Jul, R10 = 9 Jul, R13 = 10-12 Jul, R14 = 13 Jul, R15 = 14 Jul.
Timestamps:
- PAP article times are exact. PAP Skrot 17:0x/21:xx = upper bound.
- PKO, Millennium and Erste PDFs: raw CreationDate carries +02'00' (pdfinfo shows it as UTC), used as local CEST upper bound.
- gov.pl and GPWB pages = date only (00:00). CEST throughout.

## Access tips (7 Dec 2026)
- strefainwestorow listing `https://strefainwestorow.pl/wiadomosci?page=N`. Page ranges:
  - 30 Jun = p274-277; 1 Jul = p271-274; 2 Jul = p269-271; 3 Jul = p267-269; 5 Jul = p267 (weekend Skrot only; 4 Jul no items).
  - 6 Jul = p265-267; 7 Jul = p263-265; 8 Jul = p261-263; 9 Jul = p259-261; 10 Jul = p257-259; 12 Jul = p256-257 (11 Jul no items).
  - 13 Jul = p254-256; 14 Jul = p253-254; 15 Jul starts p253.
  - Plain curl, xargs -P 16, background run (~4 min). 23 items came back empty the first time; one re-fetch pass fixed all.
- The PAP feed again lacks MoF auction headlines: the T-bill offer and the 15 Jul offer are only in the Skrot; no PMI article; C/A headline only in the Skrot (NBP export/import comment 14:02). No 'TYDZIEN W KRAJU' weekly on 6 Jul (only the global 'TYDZIEN NA RYNKACH').
- MoF `gov.pl/web/finanse/komunikaty-dlug?page=2/3&size=10`: in-window entries are 30.06 (July plan; Q3 plan) and 14.07 (ARP bonds). Pages 1-2 hold later notices: titles only seen.
  - July plan PDF attachment dff9ee49-...: CreationDate 29 Jun 16:04 CEST, Last-Modified 30 Jun 13:54 CEST. Q3 plan PDF 6b5203b7-...: CreationDate 29 Jun 15:12, Last-Modified 30 Jun 13:53. Both 'Microsoft: Print To PDF'.
  - gov.pl answered first time today (no retry needed).
- MoF DBs: re-used the 27 Nov copies (OH Last-Modified 25 Nov, BS 18 Nov). BS.xls needs xlrd (installed). Only rows dated 29 Jun-14 Jul were read for use; the DS0726 operation history (2025-26) was read to derive its outstanding. WS0437 history was listed to check it is not new - that listing also showed a 15 Jul row (not used).
- PKO: listing `centrumanaliz.pkobp.pl/aktualnosci?offset=85-115` covers 19 Jun-6 Aug (5 items per page). Item pages carry `publication-date` and the full text; the cdn-netpr PDFs work again (HTTP 200 with `curl -L`, no 401). Post-window item pages were deleted unread.
- Millennium `daily26MMDD`: all 11 window days exist.
- Erste: ids from agent_jul_curves1/dl/ids.tsv (169544 = 30 Jun ... 169578 = 14 Jul); PDFs copied from that folder.
- GPWB: kalendarium works with a browser UA + Accept headers. The communique listing `komunikaty-i-uchwaly-gpw?ph_main1_offset=60` shows dated teasers; cmn_id 2879 (06.07.2026) opened with the `title` parameter, a Referer and the listing cookies.
- One web search (to date the 10 Jul T-bill result) returned the July plan pages, gov.pl attachments and an Alior 10 Jul daily (offer preview) - no result, nothing post-window used.

## Key findings
- MoF July/Q3 plans (30 Jun; R1):
  - July: sales 15 Jul (7-13bn), 23 Jul (8-15bn), 29 Jul (7-13bn) in OK0129/NZ0331/PS0731/DS0436/NZ0936 (+IZ/other); no switch; 50-week T-bill 10 Jul (2-4bn); retail unchanged.
  - Q3: 7-8 sales, 60-100bn; 1-2 switches (2026/2027 maturities); foreign issues possible.
  - Drop: ~63% financed; accounts >250bn at end-June. MoF report (6 Jul): 259.2bn; 131.1bn of 2026 redemptions left.
- T-bill 10 Jul (PL0000006235, matures 29 Jun 2027, new line):
  - Offer 2-4bn (Skrot 9 Jul 17:01, R10).
  - Result from the MoF DB only: 4,000m sold on 6,440m demand (cover 1.61) at 96.4825 = 3.750% (ACT/360); additional 347m (offer 789m). 8 May bill: 4.151%.
  - Placed in R13 as a SLOT: no dated in-window mention (PAP feed, PKO/Millennium/Erste 13-14 Jul).
  - The entry carries `lines`/`additional_sale.lines` so ops_add picks it up; filter on type 'tbill_sale' if only bond supply is wanted.
- 15 Jul sale offer (Skrot 13 Jul 17:13, R14): 7-13bn of OK0129, NZ0331, PS0731, DS1034, DS0436, NZ0936, WS0437 (DS1034 and WS0437 added vs plan). Entry is offer-only (no lines); results belong to part 2.
- Other MoF items:
  - Non-residents +15.7bn to 206.2bn in May (12.8%) (30 Jun).
  - June retail bonds 8,623.8m (8 Jul).
  - Capex after May 16.99bn (23.3%) (7 Jul).
  - ARP capital: 194m of OK0129 29.1 / NZ0331 48.5 / PS0731 77.6 / DS0436 38.8 transferred 14 Jul (gov.pl 14.07; DB type OB). GPW: OJ taps fungible with those lines from 14 Jul (resolution of 8 Jul) and another batch from 20 Jul (resolution of 14 Jul; amount not public).
  - DS0726: last trading day 21 Jul (GPW 3 Jul); outstanding ~32,202m derived (33,192m in the June plan minus 990m bought on 3 Jun). PKO: July redemption+coupon flows ~57bn (~37bn ex-NBP).
  - No switch, buyback, foreign issue, FX-account, WZ/NZ/PP notice or budget execution after June in the windows.
- MPC:
  - Hold 8 Jul (14:52). Statement 16:00: data-dependent; external commodities/inflation key; fuel regulation dropped from the risk list.
  - Projection bands (PAP 16:08): CPI 2.4-3.3 / 1.5-4.0 / 0.8-3.9; GDP 3.0-4.4 / 1.8-3.7 / 1.9-4.1.
  - Full report 10 Jul 09:01: CPI 2.9/2.7/2.2, core 3.0/3.0/2.4, GDP 3.7/2.8/3.0; ETS2 upside in 2028.
  - Glapinski 9 Jul: may propose a 25bp cut after the summer; a 2026 cut 'probable' to him; two cuts rather out of the question; 'cautious doves'; not worried by weak PLN; gold 632.4t.
  - Kotecki (10 Jul, PAP Biznes): arguments for a cut later in 2026, no rush; projection ends hike talk. Wnorowski (10 Jul, Biznes24): 'huge trouble' backing a cut, at most one in 2026.
  - June minutes (10 Jul 14:03). September meeting moved to 8-9 Sep (9 Jul).
  - No other member remarks and no June voting record seen.
- Data, actual vs consensus:
  - June flash CPI 2.5 / -0.5 m/m vs 2.7 / -0.2 (PAP).
  - PMI 46.1 vs 49.7 (PKO/Millennium calendars; Erste 49.8).
  - Unemployment 5.8 vs 5.8.
  - May C/A -1,071m vs -1,674m (PAP; -1,569m PKO/Millennium); exports +5.5 vs 6.6, imports +3.7 vs 7.9.
  - Reserves EUR 257.6bn. Q1 public-finance deficit 15.494bn (GUS). Q1 C/A +951m (quarterly BoP).
- Fiscal and ratings:
  - CPN ended 30 Jun: VAT back to 23%, price caps gone (first dated: PKO quarterly 30 Jun 13:54 'per media/legal status'; confirmed PKO 1 Jul 08:08).
  - Pb95 +89gr to 6.79 (1 Jul); CPN cost ~4.7bn (MoF, Skrot 1 Jul). Motyka: ready to return to support only on escalation (8, 13, 14 Jul).
  - Windfall tax: Sejm accepted the Senate amendments 3 Jul (60%, ~4bn, capped) - to the President.
  - 2027 budget: MoF to update the WZM macro path (10 Jul); PIT threshold bill (9 Jul); bank-CIT hike floated (14 Jul); 6th KPO revision adopted (14 Jul). IMF GDP 3.4/2.4 (8 Jul).
  - No rating action or scheduled sovereign review found.
- BGK: Q3 plan (30 Jun 15:06) - six FPC tenders 16/30 Jul, 13/20 Aug, 10/24 Sep (FPC0229/0231/0332/0235, maybe POLSTR). No FPC tender in the windows; the 16 Jul offer slot (14 Jul 15:00) was not seen in any text.
- GPWB:
  - The 26 Jun communique took effect after the 30 Jun session (OK0129 into TBSP/B1Y3Y/B1Y4Y/B1Y5Y, OK0127 out; TBSP 19 bonds).
  - Communique 6 Jul: bond-index intraday/final values miscalculated during the 6 Jul session; corrected; published closes correct. Flag for the fixings agent.
  - Next announcement 29 Jul, change 31 Jul.
- Market pricing (PAP and bank dailies):
  - 30 Jun: no NBP hike priced (Millennium). 1 Jul: a cut in H2 2027 appears (PKO).
  - 6 Jul: ~50% odds of a 2027 cut (PKO). 9 Jul: FRAs +10bp, no change priced (Erste).
  - 10 Jul: FRAs 9x12-21x24 -20bp, ~one cut priced for 2026 (Erste); ~-25bp by year-end (Erste via PAP).
  - 13 Jul: FRAs still price a 2026 cut (Millennium). 14 Jul: FRA 6M+ +8-9bp (Erste).
  - DS0436 (PAP pm): 5.27 (30 Jun) -> 5.26 (1 Jul) -> 5.22 (2 Jul) -> 5.21 (3 Jul) -> 5.24 (6 Jul) -> 5.29 (7 Jul) -> 5.39 (8 Jul) -> 5.25 (10 Jul am) / 5.30 (10 Jul pm) -> 5.35 (13 Jul) -> 5.42 (14 Jul).

## Not used / outside the windows
- 15 Jul and later:
  - Final June CPI, 15 Jul sale results (DB rows exist), BGK 16 Jul offer/tender, core CPI, budget after June.
  - FX-account notice and later gov.pl titles; ARP issue of 20 Jul; GPWB items after 14 Jul (incl. a new index launched in August); PKO titles to 6 Aug.
  - These were seen as titles while paging only.
- Pre-window context, not re-used as new facts:
  - June plan, 3 Jun switch (only to derive DS0726), 17/24 Jun sales, BGK 18 Jun switch.
  - GPWB 26 Jun communique (restated only as the change effective 30 Jun); July retail coupons (24 Jun); budget after May.

## Gaps
- 10 Jul T-bill result:
  - The MoF communique was not retrieved and there is no in-window mention.
  - It is placed as a slot in R13; the strict reading gives no in-window placement at all.
- T-bill offer communique (maybe 8 Jul) not retrieved: Skrot 9 Jul 17:01 is an upper bound (alt R9).
- DS0726 outstanding is derived, not quoted.
- Kotecki: Erste 13 Jul paraphrases him as saying the MPC cannot be called dovish. The PAP interview says he 'absolutely agrees' it is dovish. The PAP original is used.
- PKO 10 Jul writes the 10Y target as '4.25%', probably 5.25% (PKO 13 Jul: 5.25%). Recorded with 'sic'.
- PKO 1 Jul gives May CPI as 2.9% and a 2.8% consensus. GUS/PAP say 3.1% and 2.7%; the GUS/PAP figures are used.
- Consensus figures:
  - PMI: no PAP consensus (bank calendars used).
  - C/A: two consensus figures (PAP -1,674m vs PKO/Millennium -1,569m).
  - Unemployment: no explicit PAP consensus.
- nbp.pl not tried (blocked in May/June). No primary NBP documents; the statement, projection and minutes were read via PAP.
- PAP survey on the MPC known only via FX/FI 6 Jul 09:38; no 6 Jul weekly preview in the feed.
- BGK per-tender details not needed (no tender in the windows). bgk.pl not tried.
- The PAP feed on strefainwestorow is a subset of PAP Biznes. Other MPC remarks may be missing (only Glapinski, Kotecki and Wnorowski were found). ING Think, Pekao and mBank notes were not downloaded; their views come via PAP.
