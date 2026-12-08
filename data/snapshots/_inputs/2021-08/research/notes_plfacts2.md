# PIT facts 16-30 Aug 2021 (report dates 17-31 Aug 2021) - working notes (agent plfacts2)
Output: facts.json (keys mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta; schema of 2026-11 facts_poland_2.json, month-relative keys renamed oct->jul: changes_vs_jul, jul_official_stats, jul_reference; unit_changes {jul, aug, diff}).
Builder: scripts/build.py (all facts + sections), scripts/validate.py (vs 2026-11 template: 0 errors; 13 warnings = facts whose src is a list where the first-matched template shape has a string - the template itself mixes str/list).
Helpers: scripts/fetch_list.sh, fetch_art.sh, listparse.py, art2txt.py, show.sh.
Windows: R17=16 Aug, R18=17, R19=18, R20=19, R23=20-22, R24=23, R25=24, R26=25, R27=26, R30=27-29, R31=30 Aug. CEST throughout.
Timestamps: PAP article times (strefainwestorow.pl) exact; PAP Skrot digests = upper bound; Santander Codziennik = erste.pl upload path timestamp (upper bound; a daily of morning D sits in the window containing D); GPWB from the 2021 master (HTTP Last-Modified, upper bound); gov.pl page date only.

## Access tips (8 Dec 2026)
- strefainwestorow listing `https://strefainwestorow.pl/wiadomosci?page=N`: 16 Aug 2021 = p3053-3056, 20-23 Aug = p3041-3044, 27-30 Aug = p3030-3033 (~70 items/day; pages drift slowly). 39 pages in dl/list, 249 selected articles in dl/art, text in work/txt, index work/art_index.json. ~9 fetches returned a 61-byte "unexpected error" page - re-fetch.
- PAP attachments in 2021 point to biznes.pap.pl/.../attachment/... and return an HTML stub (switch offer PDF, MPC minutes PDF not retrievable).
- gov.pl komunikaty-dlug: `?page=34&size=10` covers 30.07-15.09.2021 (only 16.08 FX accounts and 31.08 September plan in Aug); size parameter ignored (10/page).
- Santander dailies: SP/dl/santander (pdftotext -layout; calendar columns = consensus, Santander forecast, actual, previous).

## Key findings
- MoF: one operation - 19 Aug switch (offer PAP 17 Aug 15:05 -> R18; results first dated PAP 19 Aug 15:16 -> R20). Sold 4,514.614m (PAP; +0.075m WZ1131 ZG in the master) at 6,070.7m demand: PS1026 1,463.729m @95.35 (1.181%), WZ1131 2,258.032m @99.98, WZ1126 608.611m @100.35, OK0423 172.373m @99.405 (0.358%), DS0432 11.869m @100.53 (1.694%). Bought back 4,386.748m of 5,894.5m offered: OK0722 2,887.974m, DS1021 905.774m, PS0422 593m. MoF: 2021 gross needs ~80% financed, 2022 pre-financing 8.5bn; bond debt after settlement 756,354.225m; ST debt end-July 1,135.1bn; FX accounts EUR 10.2bn.
- September plan: gov.pl 31.08 (outside windows) - not used. No WZ notice in windows. No BGK/PFR auction in windows.
- 2022 draft budget (24 Aug 14:06 -> R25): deficit 30bn, GG 2.8% GDP, debt 55.5%; net needs 48.5bn, gross 212.2bn; GDP 4.6%, CPI 3.3%; MoF 2021 GDP 4.9%; 2021 deficit ~13bn (plan 82.3bn); 2021 net needs 23.5bn (act 113.5bn), gross 196.5bn (PAP 27 Aug 08:02 -> R30). Justification (26 Aug 18:02): 2021 CPI 4.3%, rate path = market (hikes from early 2022 to 1.0%).
- NBP: outright buy 18 Aug 1,053.5m of 2,149.25m offers (max 10bn, 7 lines) -> R19; July MPC minutes + votes 26 Aug 14:02 -> R27 (hike 15bp rejected; Gatnar, Hardt, Zubelewicz for; Kropiwnicki also for lower reserve remuneration); Lon 23 Aug (Skrot) -> R24; 24 Aug non-decision meeting - nothing found.
- Data vs PAP consensus: core 3.7 (3.6 Santander cal.); wages 8.7 (8.9); employment 1.8 (2.0); industry 9.8 (10.5); PPI 8.2 (7.6); retail 3.9 (5.0); construction 3.3 (7.1); M3 8.8 (8.2); unemployment 5.8 (5.8); GUS infl. expectations 32.6; EC 53.5; ESI 104.5.
- Ratings: Fitch affirmed A-/Stable Fri 27 Aug evening (ST IDR F1) -> R30 (first PAP mention weekend Skrot 29 Aug 20:02).
- GPWB: TBSP.Index communique 27 Aug (Last-Modified 17:52 -> R30), effective after 31 Aug session; only switch-driven unit changes (reconciled with the master).
- Politics: EC answer on Disciplinary Chamber (17 Aug Skrot), PiS club 227 MPs, Lewica vs single Polski Lad bill, Polski Lad tax bill to cabinet mid-Sept, Gowin rules out return (30 Aug). KPO not in the budget (upside risk per MoF).

## Gaps / flags
- Switch offer/result PDFs and minutes PDF not retrievable; NBP 18 Aug announcement time unknown; Fitch exact time unknown; Lon interview outlet unknown (Skrot only); no MoF July budget-execution release found (minister statements only); GPWB not re-fetched (master used); Millennium/PKO/Pekao dailies not downloaded directly (quoted via PAP).
- Santander 25 Aug quotes planned 2021 deficit as 85bn (MoF/ING: 82.3bn) - recorded as "(sic)".
