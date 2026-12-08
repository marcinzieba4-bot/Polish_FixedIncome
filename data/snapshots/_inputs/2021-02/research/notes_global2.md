# Global PIT facts, February 2021 part 2 (R 16 .. 26 Feb; windows 15-25 Feb): working notes
Windows (Warsaw, CET; NY = Warsaw - 6h): R0216 = 15 Feb (US Presidents' Day: US cash bonds shut); R0217 = 16 Feb; R0218 = 17 Feb; R0219 = 18 Feb; R0222 = 19-21 Feb; R0223 = 22 Feb; R0224 = 23 Feb; R0225 = 24 Feb; R0226 = 25 Feb.
Output: facts_global_2.json (39 facts incl. 10 morning-table facts, 4 fed_pricing rows, 10 cb_decisions, 12 cpi rows, 9 yield tables 16-26 Feb). Same build/validation as part 1 (scripts/build.py, validate.py; sources, access and conventions in notes_global1.md).
- Schema note: the 2026-11 part-2 template has no yield_tables key; this file carries it anyway (as requested, same schema as facts_global_1), keyed by table time; the 26 Feb table is levels only for R0226 (25 Feb closes), not a fact.
- cb_decisions: carried rows = the latest decision of each bank known by 14 Feb (NBR 15 Jan, ECB 21 Jan, MNB 26 Jan, Fed 27 Jan, RBA 2 Feb, BoE 4 Feb, CNB 4 Feb, Riksbank 10 Feb), then in-window CBRT hold 17% (18 Feb) and MNB hold 0.60% (23 Feb). No Fed/ECB/BoE/CNB/NBR decision in the windows (NBR: no February meeting; its next date was not established in window sources).
- cpi: previous prints carried from part 1 (marked), then UK January 0.7% (17 Feb), EZ January final 0.9%/core 1.4% (23 Feb), Hungary January core 4.2% (MNB 23 Feb).

## Big picture (as sourced)
- 15 Feb: Texas freeze, WTI >$60 (13-month high), Brent ~$63.4; Bund +5bp to -0.38%; Draghi government sworn in (first mention PAP 15 Feb).
- 16 Feb: UST10 +9bp to 1.30% (February 2020 level), UST30 2.07%, 2s10s 115bp; EZ Q4 GDP -0.6%; ZEW 71.2.
- 17 Feb: UK CPI 0.7%; US retail sales +5.3%, PPI +1.3% m/m; FOMC minutes: "some time" before substantial further progress.
- 18 Feb: ECB account (rising nominal yields to be assessed vs financing conditions); claims 861k; CBRT 17%; Brent ~$65 (highest since Jan 2020).
- 19-21 Feb: flash PMIs (EZ mfg 57.7, services 44.7); Pelosi: House vote by end-February; UST10 1.34%.
- 22 Feb: Lagarde "closely monitoring" nominal yields; Nasdaq -2.5%; UST10 1.37%.
- 23 Feb: Powell (Senate): "a long way" from goals; MNB hold, weekly purchases HUF 60bn; EZ HICP 0.9% final.
- 24 Feb: Powell (House) second day; Dow record; Brent $66.8.
- 25 Feb: bond rout - UST10 >1.6% intraday, 1.54% close, 2Y 0.17%; Bund -0.23%; Nasdaq -3.5%; US GDP 4.1%, claims 730k.

## Timing judgements / caveats
- Lagarde 22 Feb: published at 15:38 Warsaw (FXStreet stamp 14:38 UTC), text from the ECB speech page; PAP mentions it only on 23 Feb.
- Powell 23 Feb: Senate session 16:00 Warsaw; prepared text released at the start (Fed page dated 23 Feb). His House remarks of 24 Feb are first characterised in window sources on 25 Feb (PAP 16:44: no tightening until clear improvement; looks through short-term spikes) - placed in R0226; the R0225 fact uses only 24 Feb items.
- 25 Feb US 7-year auction: no in-window source in the PAP subset; not filed (the yield spike is filed from PAP and Treasury closes). The Senate parliamentarian's minimum-wage ruling (25 Feb evening US) first appears in PAP on 26 Feb: post-window, not filed.
- No RBNZ (24 Feb) or BoK (25 Feb) decision in window sources; not filed.
- fed/ecb/boe pricing labels are dated proxies (Treasury UST2 and 5Y breakeven at C; Schatz/Bund and gilt closes from the PAP table) - see notes_global1.md.
