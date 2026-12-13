# Global PIT facts 16-30 May 2022: working notes (agent global2)
Windows (Warsaw publication time, CEST throughout; New York = Warsaw - 6h, so US 08:30 ET releases = 14:30, FOMC minutes 14:00 ET = 20:00): R0517 = 16 May; R0518 = 17 May; R0519 = 18 May; R0520 = 19 May; R0523 = 20-22 May; R0524 = 23 May; R0525 = 24 May; R0526 = 25 May; R0527 = 26 May; R0530 = 27-29 May; R0531 = 30 May (US Memorial Day: no US close; UK open).
Output: facts.json (70 facts incl. 11 morning-table facts, 7 fed_pricing rows, 13 cb_decisions, 12 cpi rows, 12 yield tables), built by scripts/make_json.py from build/data.py (hand-written rows) and build/tabs.json (parsed PAP/Bloomberg tables). Schema = Dec 2021 facts_global_2.json (which has `yield_tables`): top-level keys/order and row keys/types identical; scripts/validate.py: SCHEMA OK (0 errors). digest <= 450 chars (max 325), glob <= 60 chars with leading space (max 54), ASCII only, every fact/fed_pricing row published inside its labelled window, carried CB/CPI rows noted "pre-window".
- facts: published / window_report_date / topic / text / src. Topics: markets 22, sovereign 11, ECB 9, Fed 7, US data 5, other CB 4, geopolitics 3, BoE 3, EZ data 3, UK data 2, MNB 1 (no CNB fact: no CNB meeting in the windows; next 22 June). Per window 5-8 facts.
- yield_tables: PAP/Bloomberg "Rentownosci obligacji wybranych panstw" tables 16-31 May (same slug as 2021, no "-tabela"). Values = current column; single date header (publication date), no per-row stamps -> stamp_EU/stamp_US null; `use` says which closes they hold. Extra rows (PL/HU 3/5/10Y, CZ 2/5Y, TR, IE, PT, 5Y rows) kept in build/tabs.json; PL10 and TR10 are quoted in the table facts. The 31 May table = levels only for R0531 (not a fact); its US rows are live 31 May Asian trading (US closed 30 May).
- cb_decisions: pre-window ECB 14 Apr (official), MNB 26 Apr (official) and MNB 1W deposit 6.45% (28 Apr, BBJ), Fed 4 May (official), BoE 5 May (official, 6-3), CNB 5 May (official release; 5-2 vote per CNB minutes as summarised in search results), NBR 10 May (official). In-window: PBoC hold 16 May, SARB +50bp 19 May, PBoC 5Y LPR -15bp 20 May, RBNZ +50bp 25 May, CBRT hold and MNB 1W deposit hold 26 May. MNB Monetary Council met on 31 May (outside the windows; NOT 24 May as the brief guessed).
- cpi: pre-window UK Mar, US PCE Mar, EA Apr flash, CZ/HU Apr, US Apr CPI, RO Apr; in-window UK Apr (18 May), EA Apr final (18 May), US PCE Apr (27 May), ES and DE May flash HICP (30 May).

## Big picture (as sourced, no hindsight)
Going in: Fed 0.75-1.00% after +50bp (4 May), QT from 1 June; ECB DFR -0.50%, APP ending in Q3; BoE 1.00% (6-3); CNB 5.75%; MNB base 5.40%, 1W deposit 6.45%; NBR 3.75%; US April CPI 8.3%/6.2%; EA April flash 7.5%. Equities near 52-week lows (S&P six straight weekly losses); DXY ~104-105; Brent ~$110; EU sixth sanctions package (oil embargo) blocked by Hungary.
- 16 May: China April data slump; PBoC hold; Goldman: high US recession risk; EC spring forecast; ECB pricing 95bp by end-2022; Brent $114.
- 17 May: US retail sales +0.9%; Powell (WSJ, 20:00): hikes until 'clear and convincing' evidence; Knot: 25bp July, more possible; ~100bp BoE priced for 2022; equity rebound.
- 18 May: UK CPI 9.0%; EA HICP 7.4% final; Rehn; Wall St rout (S&P -4.0%) on Target/Walmart.
- 19 May: risk-off; Philly Fed 2.6; SARB +50bp; ECB accounts, ~35bp July / ~105bp by year-end.
- 20-22 May: PBoC 5Y LPR -15bp; Kazaks; GfK -40; S&P briefly in bear market.
- 23 May: Lagarde blog (July lift-off, out of negative rates by end-Q3); 108bp of ECB hikes priced; Ifo 93.0.
- 24 May: weak flash PMIs; Villeroy: 50bp not consensus; Snap -43%; UST10 2.72%.
- 25 May: RBNZ +50bp; ~135bp of Fed hikes over 3 meetings; FOMC minutes; Hungary windfall taxes.
- 26 May: ~100bp over June-July still priced; Sunak package; BUX -5.5%; CBRT, MNB 1W hold.
- 27-29 May: PCE 6.3%/4.9%; UMich 58.4; equity rally ends Dow's 8-week slide; Brent $119.
- 30 May: DE HICP 8.7%, ES 8.5%; Waller 50bp for several meetings; Brent >$120; EU summit on the oil embargo.

## Access (as of 10 Dec 2026)
- **Trading Economics: 403 Access denied** for news pages (tradingeconomics.com/.../news/<id>) - the Dec main source is unavailable; not worked around. Consequence: fewer facts (70 vs 133), thinner central-bank speaker and data coverage.
- **strefainwestorow.pl (PAP Biznes)**: listing pages 2545-2592 (/wiadomosci?page=N; 12 May-3 Jun 2022; dl/list/all.txt, 1,096 slugs for 16-31 May); 247 articles downloaded (all market wraps "DZIEN NA RYNKACH", oil, copper, Asia, Europe/US close tables, yield tables 16-31 May, week-ahead 16/23/30 May, daily "Skrot wiadomosci", FX/FI). Times = article <time> tags (exact; og:updated_time agrees). Fast, no blocking.
- **Pound Sterling Live** (poundsterlinglive.com/eur/<id>, IDs 16955-17045 = 12 May-1 Jun; dl/psl_idx.tsv): JSON-LD datePublished/dateModified in BST (+01:00) -> Warsaw +1h. Main numeric source for ECB/BoE pricing. Pages modified later are flagged: 16975 (Knot, modified 2023), 17003/17004/17018 (modified 30 May).
- **Official**: Fed minutes (3-4 May, released 25 May), Fed speech feed (Waller 30 May 11:00 ET), Fed 4 May statement; ECB blog 23 May, ECB 14 Apr decision; BoE May MPS (6-3); CNB 5 May release; MNB 26 Apr release; NBR 10 May release (www2.bnr.ro prid=20958); ONS March/April CPI bulletins; BEA March/April PCE. BLS 403 (US April CPI row sourced to the BLS archive URL without retrieval - value 8.3%/6.2% as widely published 11 May; flag). Eurostat release PDF URL guessed wrong (404); EA April final taken from PAP.
- Web search used only to locate/date documents (MNB 31 May meeting date, MNB 1W 6.45% hold on 26 May via Reuters/Yahoo, CNB vote, NBR release, EU summit timing).

## Timing judgements
- Morning tables: each table is a fact in the window of its publication date and the levels-only source for its own R (16 May table = R0516 levels, R0517-window fact; ...; 31 May table = levels only for R0531).
- Powell 17 May (WSJ Future of Everything, scheduled 20:00 Warsaw per the PAP calendar of 16-17 May) -> R0518; first PAP report 18 May 08:37 (cited as src; stamp = scheduled event time).
- Lagarde blog 23 May: ECB page date only; PSL had it at 10:47 BST (11:47 Warsaw), PAP 11:32 -> stamped 11:32 (upper bound).
- FOMC minutes 25 May 14:00 EDT = 20:00 -> R0526. Waller 30 May 11:00 EDT = 17:00 -> R0531.
- ECB accounts (19 May, 13:30 per ECB practice) only via PSL 19 May 16:18 -> R0520.
- Central-bank decisions without an official retrieved page use the first dated report as an upper bound (SARB PSL 17:58; CBRT/MNB-1W PAP 18:22; PBoC 16 May PAP 08:38); RBNZ (14:00 NZST = 04:00) and PBoC LPR (09:15 Beijing = 03:15) stamped at the official times.
- EU agreement on a partial Russian oil embargo at the 30-31 May summit: reports place the announcement around/after midnight Brussels time (CNN live blog 6:51 pm ET = 00:51 Warsaw 31 May) -> NOT in the R0531 window; only the 30 May 'talks continue, Hungary blocking' state is used. Leave for R 1 June.
- Orban's windfall-tax announcement (25 May) first in window sources PAP 26 May 11:29 -> R0527 (it may have been public on 25 May evening; flag).

## Caveats / conflicts
- **Fed pricing**: quantified figures only from PAP (135bp over three meetings, 25 May; ~100bp over two meetings, 26 May) and PSL (peak ~3.0% by early 2023, as of 24 May). PAP week-ahead 23 May says "50bp in June and May" (typo for July; kept with note). No CME FedWatch snapshots.
- **ECB pricing**: 95bp (16 May), ~105bp and ~35bp July (19 May, Nordea), 108bp / terminal 1.66% (23 May) - all PSL. Rehn 25 May: PAP renders it as a call for a 50bp July hike; other reports not checked - flagged in text.
- **BoE pricing**: ~100bp more in 2022 (17 May), 128bp (23 May), ~60bp by August (24 May), ~2% by year-end (25 May) - PSL quoting various banks; not mutually consistent in horizon.
- **Bund levels** in pricing texts are PAP intraday quotes near the European close; table values (closes) differ by 1-10bp (e.g. 17 May: wrap 1.05% vs table 1.05%; 30 May wrap 1.05% vs table 1.06%).
- **Spain May**: PAP says CPI 8.5% (from 8.3%); this matches HICP (national CPI 8.7%) - row labelled flash HICP.
- **Germany May**: PAP gives HICP 8.7% only; national CPI not in the cited item (core null).
- **UK April core 6.2%**: ONS series DKO8 (not in the bulletin text grepped); EA core 3.5% from PAP.
- **MNB 1W deposit 6.45% (26 May hold)**: level from the Reuters report (Yahoo copy) found by search; PAP gives only "unchanged".

## Gaps
- No TE: missing US Q1 GDP second estimate (26 May), jobless claims levels, US flash PMIs, Canada/Japan CPI, BoK +25bp (26 May), Israel, BI, BoE speakers beyond Bailey's TSC remarks (no 'apocalyptic' food-price quote retrieved), Fed speakers other than Powell, Evans, Bostic, Waller (Bullard, George, Kashkari, Mester, Williams, Brainard not covered), Lagarde 17 May remarks, ECB accounts text.
- No TTF/EU gas prices (PAP did not carry TTF in these wraps); no Gazprom-Finland cut-off (21 May) fact.
- CZ: no CNB meeting; Michl's nomination as CNB governor not sourced in-window. HU core CPI not retrieved; DE April final CPI row omitted (date not verified).
- PAP Europe-close table for 19 May not in the listing (wrap used).
