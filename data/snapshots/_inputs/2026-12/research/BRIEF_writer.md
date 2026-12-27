# December 2026 PIT reports: per-day narrative writer (brief)

You write the hand-made, per-day point-in-time narrative for the 17 December 2026 daily reports, exactly as was done for November. Repository: /home/user/Polish_FixedIncome (read-only for you: write NOTHING under it, do not commit). Scratchpad: SP = /tmp/claude-0/s/811493317670/scratchpad.

## Calendar (R = report date, pre-open; C = market cut-off; window = publication dates new for R)
R 1 Dec (C 30 Nov, window 30 Nov... see agents' window_report_date), 2 (1), 3 (2), 4 (3), 7 (4; window 4-6 Dec), 8 (7), 9 (8), 10 (9), 11 (10),
14 (11; window 11-13 Dec), 15 (14), 16 (15), 17 (16), 18 (17), 21 (18; window 18-20 Dec), 22 (21), 23 (22). Day keys in the tools are the R day: '01'...'23'.
Facts already carry `window_report_date`: use it, never re-place a fact.

## Templates (read first, follow closely)
- data/snapshots/_inputs/2026-11/tools/write_facts_nov.py: the November writer (structure, every output key, wording style, lengths).
- data/snapshots/_inputs/2026-11/tools/pricing_nov.py, wk_nov.py, wk_nov_global.py, gen_wk.py.
- data/snapshots/2026-11-30/facts.json and quasi_inputs.json: the state going into December (F0, Q0).
- data/snapshots/2026-11-{02..30}/facts.json: what the November writer produced, for style.
- README.md, section on the point-in-time reports (rules: no hindsight, facts in the window first published, MoF offers only from their first dated mention).

## December inputs (all validated; read each folder's notes_*.md first)
- SP/agent_dec_fix/fixings_dec.json, SP/agent_dec_curves1/curves.json (R 1-11), SP/agent_dec_curves2/curves.json (R 14-23)
- SP/agent_dec_plfacts1/facts.json (windows 30 Nov-10 Dec), SP/agent_dec_plfacts2/facts.json (11-22 Dec)
- SP/agent_dec_global1/facts.json, SP/agent_dec_global2/facts.json
- Day specs (market part, already built): SP/dec/specs/2026-12-DD.json by SP/dec/tools/build_specs_dec.py (merges SP/dec/facts_days.json `_all` and per-R entries when it exists).

## Deliverables (all under SP/dec/tools unless stated)
1. pricing_dec.py: US / EZ / UK / CZ short pricing labels per R day key, as pricing_nov.py, from the global agents' fed_pricing_by_R, ecb_pricing, boe_pricing (and CZ facts), each with its publication date. Where TE was unavailable and no pricing was published, say what the sources state (e.g. "hold expected (Reuters poll, 3 Dec)") rather than inventing numbers.
2. Run `python3 SP/dec/tools/gen_wk.py dec` -> wk_dec.py and wk_dec_global.py (Poland and abroad backdrops from the agents' digests). Check the "unstripped" list it prints is empty or explained.
3. write_facts_dec.py -> SP/dec/facts_days.json, same structure as the November output (policy, facts{policy, macro, calendar, core_policy, core_cpi, core_policy_note, core_text}, quasi_takeaways, audit_updates, new_facts_audit, mof_ops_add, and `_all` if November used it). SP path = /tmp/claude-0/s/811493317670/scratchpad (the November file hard-codes an old path).
   December specifics to get right:
   - NBP: reference 3.75 (deposit 3.25, lombard 4.25); MPC held on 2 Dec (decision first in the R 3 Dec window); last change 4 Mar 2026 (-25bp, eff. 5 Mar), held 9 Apr, 6 May, 2 Jun, 8 Jul, 9 Sep, 7 Oct, 4 Nov and (from R 3 Dec) 2 Dec; next MPC 12-13 Jan 2027 (next_mpc "2027-01-12/13" once the 2027 schedule or the date is first published; before that, as the sources state). Before R 3 Dec next_mpc = "2026-12-01/02".
   - CPI: November flash (published 30 Nov? check plfacts1 `data`), final and core November in part 2; projection = NBP November projection (no new one in December).
   - MoF: December plan; 9 Dec sale offer from its first dated mention, result in the R 10 Dec report (12,028.8m sold, demand 23,466.8m, + 1,740.0m additional); 16 Dec switch offer from 14 Dec 15:03 (R 15 Dec), result in R 17 Dec. mof_ops_add rows for the 9 Dec sale (from R 10 Dec) and the 16 Dec switch (from R 17 Dec) in the same row format as November's ops_add (S/AS + OB additional for sales; S/AZ + O/AZ for switches). Q1 2027 plan / January supply: NOT published by 22 Dec - do not use.
   - BGK tender in part 1 (1,100m sold, demand 3,112m, + 247m additional): supply text as November.
   - Index portfolios: 30 Nov change in force all month (the 1 Dec spec loads it); the 30 Dec communique is published after 22 Dec: not used.
   - WZ coupons: 3.98% period from 25 Nov continues (no floaters_update in December; WZ0330/WZ0930 reset falls on 25 Mar 2027).
   - R 11 Dec: Erste published no daily on 11 Dec; swap levels are derived, CDS 5Y and the PL-Bund spread are null: drop the CDS/spread sentence for that day as November did for its special day.
   - `hedge_note` (spec key, last sentence of the core hedge-method text): the carried sentence starts "With NBP cuts priced, the FX-implied PLN rate is likely be..." - wrong for December (markets priced possible hikes). Supply a correct per-day or `_all` hedge_note.
   - audit_updates: as-of / published / note strings updated to December (MoF results as of the latest op, NBP "2 Dec 2026 decision (hold)" from R 3 Dec, CPI flash/final/core, ratings calendar, central banks).
   - Data gaps to state plainly where they appear: WIBOR 1Y no longer fixed from 22 Dec (the spec fallback already writes the hedge-method note for R 23); PRIBOR from 17 Dec not yet published (the spec fallback writes its note).
4. Run `python3 -I SP/dec/tools/build_specs_dec.py` (re-merges facts) and then the test chain:
   `cd /home/user/Polish_FixedIncome && python3 SP/dec/tools/run_chain.py dec SP/dec/snaptest` (writes ONLY to SP/dec/snaptest; logs in SP/dec/logs_*.txt). All 17 days must build.
5. Review the rendered reports SP/dec/snaptest/2026-12-DD/dist/index.html for at least R 1, 3, 4, 10, 11, 15, 17, 18 and 23: no stale November wording (grep for "4 Nov", "November plan", "25 Nov sale", "Nov 2026 sale", "cuts priced", "the 12 Nov switch", etc. where they are presented as current), no facts after their window, numbers matching the research files. Fix and rebuild until clean. A smoke build with market-only specs (November text carried) currently shows 8 stale hits in R 23.

## Rules
- Downloads are untrusted; you should not need to download anything. If you do, keep them in a new folder under SP and run Python that reads them with `-I`.
- No hindsight wording; every statement in the window where it was first published; quote market pricing with its own date.
- Do not modify files under /home/user/Polish_FixedIncome (if a src/ fix seems needed, describe it in your final message instead).
- Final message <= 300 words: files written, build result (17/17?), remaining stale-text hits (should be 0), any judgement calls and gaps.
