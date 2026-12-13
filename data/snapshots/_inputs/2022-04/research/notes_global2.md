# Global PIT facts 14-28 Apr 2022: working notes (agent global2)
Windows (Warsaw publication time, CEST throughout; New York = Warsaw - 6h, so US 08:30 ET = 14:30, FOMC 14:00 ET = 20:00): R0419 = 14-18 Apr (15 Apr Good Friday: no Polish/US/UK/TARGET2 session; 18 Apr Easter Monday: Europe/UK/PL shut, US open); R0420 = 19 Apr; R0421 = 20 Apr; R0422 = 21 Apr; R0425 = 22-24 Apr; R0426 = 25 Apr; R0427 = 26 Apr; R0428 = 27 Apr; R0429 = 28 Apr.
Output: facts_global_2.json (79 facts incl. 10 morning-table facts, 11 fed_pricing rows, 10 cb_decisions, 7 cpi rows, 9 per-R pricing/digest/glob entries, 11 yield tables), built by build/make_json.py from build/data.py and dl/tabs.json (scripts/tabs.py). Schema = 2021-12 facts_global_2.json (top-level keys/order, row keys/order, value types; vote str|null, core float|null). scripts/schema_check.py: SCHEMA OK (also checks: facts sorted, every fact/fed_pricing row inside its window, carried CB/CPI rows published <= 28 Apr, ASCII only, digest <= 450 chars (max 395) starting with the window dates, glob <= 60 with leading space (max 59)). Max fact text 304.
- Topics: markets 29, geopolitics 9, sovereign 12, Fed 8, ECB 6, EZ data 4, BoE 4, US data 2, UK data 1, other CB 3, MNB 1 (no new topic names).
- yield_tables: PAP/Bloomberg "Rentownosci obligacji wybranych panstw" (2021-style slug, no "-tabela"), one per publication day 14, 15, 19-22, 25-29 Apr. Single date header, no per-row stamps -> stamp_EU/stamp_US null; `use` says which closes each holds. The 15 Apr (Good Friday) table = 14 Apr closes, fact only. The 19 Apr table repeats the 14 Apr EU/UK closes (Easter). The 29 Apr table = levels only for R0429. Extra rows (PL 2/5/10Y, HU 3/5Y, CZ 2/5Y, TR, IE, PT, 5Y) kept in dl/tabs.json. TR10 is stuck at 20.90 in every table and DE2 repeats 0.05 on 15-21 Apr (stale Bloomberg feed?) - flag for users of those rows.
- cb_decisions: pre-window ECB 10 Mar, Fed 16 Mar (8-1, Bullard for 50bp), BoE 17 Mar (8-1, Cunliffe hold), MNB 22 Mar, CNB 31 Mar (NOT 30 Mar: 2W repo +50bp to 5.00%, 5-2), BoC 13 Apr. In-window: ECB 14 Apr hold, MNB 26 Apr +100bp to 5.40%, BoJ 28 Apr hold + daily fixed-rate operations, Riksbank 28 Apr +25bp to 0.25%. FOMC 3-4 May, BoE 5 May, CNB 5 May appear only as upcoming events in pricing texts.
- cpi: pre-window EA March flash 7.5/3.0, HU March 8.5/9.1, CZ March 12.7, US March 8.5/6.5, UK March 7.0/5.7; in-window EA March final 7.4/2.9 (21 Apr), DE April flash 7.4 (HICP 7.8; 28 Apr 14:00). No CZ/HU CPI was published in 14-28 Apr (next CZ 10 May, HU April in May).

## Big picture (as sourced, no hindsight)
Going in: Fed 0.25-0.50% after the March hike; US March CPI 8.5%; ECB DFR -0.50% with APP tapering; BoE 0.75%; MNB 4.40%; CNB 5.00%; Bund ~0.8%, UST10 ~2.7%, PL10 ~5.8-6.0%; EU coal embargo agreed, oil embargo under debate; Putin's 31 Mar ruble-payment decree for gas.
- 14-18 Apr: ECB hold, APP to end in Q3, hikes "some time after" (Lagarde: a week or months); July ECB hike and ~60-68bp in 2022 priced; euro -0.9%. US retail sales +0.5%. Bullard (CFR, 18 Apr 22:00 Warsaw): ~3.5% by year-end, 75bp not ruled out. China Q1 GDP 4.8%.
- 19 Apr: global bond sell-off: UST10 ~2.94%, 30Y >3%, Bund 0.92-0.94%, gilt ~1.98%; 215bp more Fed hikes priced (PSL); IMF WEO cuts (world 3.6%, PL 3.7%); USD/JPY 128.7.
- 20 Apr: bond rebound; Kazaks: July possible (~65bp priced); Beige Book.
- 21 Apr: EA HICP 7.4% final; de Guindos/Wunsch/Kazaks; 75% July hike / three 2022 ECB hikes priced; BoE: hike at every meeting, 147bp priced, Mann open to 50bp; Powell (IMF, 19:00): 50bp "on the table" in May.
- 22-24 Apr: three-four 50bp Fed hikes priced; S&P -2.8%; DXY July-2020 high; UK retail sales -1.4%, GfK -38; EA flash PMI 55.8; Macron re-elected (24 Apr 20:00).
- 25 Apr: Beijing Covid curbs, Shanghai -5%; bonds rally; UBS: 2.83% fed funds priced by year-end; BoE 160bp; Ifo 91.8; Dombrovskis: sixth package with oil embargo soon.
- 26 Apr: MNB +100bp to 5.40%; Onet (before 17:00) then PGNiG/Gazprom (evening): Yamal gas to Poland halted from 27 Apr 08:00 over ruble payment; TTF +6% to EUR98; Nasdaq 52-week low.
- 27 Apr: halt confirmed (Poland, Bulgaria); TTF +24% intraday, ~EUR107-110; von der Leyen "blackmail"; Habeck: full stop = 5% recession; EUR/USD lowest since 2017; ECB ~75bp priced.
- 28 Apr: BoJ daily 0.25% fixed-rate buying, USD/JPY ~131; Riksbank surprise hike; DE April CPI 7.4%; US Q1 GDP -1.4% saar; DXY highest since 2003; PL10 6.33%.

## Access (as of 10 Dec 2026)
- **Trading Economics: blocked (HTTP 403 for every news page)**. The 2021 method (TE news IDs) could not be used; not retried with other client settings. Hence fewer US/EZ/UK data facts than in December 2021.
- **strefainwestorow.pl (PAP Biznes)**: listing pages 2610-2648 (`/wiadomosci?page=N`, ~30 slugs/page; dl/list/all.txt, 952 slugs dated 14-29 Apr); 160 articles downloaded (all yield tables, Wall St/Europe closes, US futures, oil, ECB fixings, week-ahead, Lagarde, gas items). Times = article time on the page (exact). Fast, no resets.
- **Pound Sterling Live** (poundsterlinglive.com/eur/<id>): IDs 16760-16899 (4 Apr - 3 May); JSON-LD datePublished/dateModified in BST (+01:00) -> Warsaw +1h. Main numeric source for BoE pricing and some ECB/Fed pricing. Pages modified later are flagged below.
- **Official**: ECB 14 Apr and 10 Mar releases; MNB 26 Apr and 22 Mar releases; BoJ 28 Apr statement; Eurostat 21 Apr PDF (CreationDate 20 Apr 15:03 UTC, i.e. before release); CZSO March CPI (release 11 Apr 09:00); Fed, BoE March pages (HTTP 200). Located by search, not opened: Riksbank 28 Apr release, Destatis PE22_182_611 (HTTP 200), ifo 25 Apr, S&P Global 22 Apr PMI commentary, CNB 31 Mar release, CFR Bullard event page (16:00 EDT start read via fetch). BoC and BLS pages returned 403 (URLs kept, values from memory of the official prints: BoC +50bp to 1.00%, US CPI 8.5/6.5 - flag).
- axios 24 Apr (Macron projections; 20:00 CEST stamp = French 20:00 projection time).

## Timing judgements
- ECB 13:45 (decision), PAP 14:44-16:24 for Lagarde quotes; Bullard CFR 16:00 EDT = 22:00 Warsaw 18 Apr -> R0419 (PAP/PSL report it only on 19 Apr). Powell IMF panel from 19:00 (PAP calendar) -> stamp = PAP 22:09 article, R0422. Beige Book 20:00 (official release time; text from PAP 21 Apr 08:37).
- Gas cut-off: Onet report just before the 17:00 GPW close on 26 Apr (via PAP 18:39), PGNiG communique 26 Apr (PAP 19:19), PM 19:37 -> R0427. Bulgaria's energy ministry announced its notification on Tuesday evening 26 Apr, but my first dated source is PAP 27 Apr 08:50 -> mentioned only in R0428 facts (flag: it was probably public before 23:59 on 26 Apr). Physical halt 27 Apr 08:00, PGNiG confirmation 09:26, TTF spike, Gazprom/vdL statements -> R0428.
- BoJ: stamped with PAP 08:37 (upper bound; statement issued in Tokyo around midday JST = early morning Warsaw). Riksbank 09:30, MNB 14:00, Destatis 14:00, BEA 14:30 (value from PAP 16:39, stamp = source).
- Combined facts carry the time/source of their latest item (e.g. Morawiecki 19:37; World Bank cut moved to the 19:12 PAP close fact).
- Macron: 20:00 projections 24 Apr -> R0425 (PAP has it only on 25 Apr).
- Lagarde's 21-22 Apr remarks (APP end early Q3, hike possibly before year-end) are only known via PAP's 25 Apr 06:32 week-ahead -> used from R0426 only (flag: public earlier, no in-window source found).

## Caveats / conflicts
- **PSL re-versioning**: 16804 (14 Apr, ECB >=68bp; modified 20 Apr), 16810 (19 Apr, BoE "up to 130bp"; modified 22 Apr), 16820 (20 Apr; modified 22 Apr), 16832 (21 Apr, ECB 75% July; modified 25 Apr), 16846 (22 Apr, "four 50bp priced"; modified 25 Apr). Figures read like same-day text but could come from the updates; used and flagged.
- **PAP errors**: 19 Apr 16:27/22:09 print UST10 "2.29%" (+7bp from 2.83-2.87 -> ~2.94%); the IMF growth figures for US/UK/Russia in the 19 Apr PAP texts are garbled (not used; only world and Poland figures used). PAP 21 Apr 22:09 says the market "mostly expected 25bp" in May before Powell, contradicting PSL/CMC pricing of 50bp; recorded with that caveat. PAP names "Pierre Munsch" (= Wunsch, NBB) - written as Wunsch.
- **Fed pricing measures differ**: ">200bp more by year-end" (PAP), "215bp" (PSL), "three/four 50bp hikes" (PAP 22 Apr), "2.83% by year-end" (UBS). No CME FedWatch snapshot dated in the windows.
- **TTF**: PAP intraday quotes only (EUR98 26 Apr; EUR107-110 27 Apr; "+24%" intraday). No settlements.
- **Brent**: PAP futures quotes at article time, not settlements.

## Gaps
- No TE: missing US data (housing, Philly Fed, durable goods 26 Apr, Conference Board 26 Apr, PCE 29 Apr is outside), UK PMIs in numbers, EA consumer confidence, Japan CPI, CBRT/BoK/PBoC (RRR cut 15 Apr) decisions - not filed.
- MNB one-week deposit rate level (weekly tenders 14, 21, 28 Apr) not retrieved.
- No quantified BoE pricing for 26-28 Apr beyond PSL qualitative; no ECB/ESTR forward data.
- Romania (NBR) not covered; NBP/Polish items left to plfacts.
