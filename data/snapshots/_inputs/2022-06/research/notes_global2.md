# Global PIT facts 15-29 Jun 2022: working notes (agent global2)
Windows (Warsaw publication time, CEST throughout; New York = Warsaw - 6h, so US 08:30 ET = 14:30, FOMC 14:00 ET = 20:00): R0617 = 15-16 Jun (16 Jun Corpus Christi, no Polish session); R0620 = 17-19 Jun; R0621 = 20 Jun (US markets shut, Juneteenth observed); R0622 = 21 Jun; R0623 = 22 Jun; R0624 = 23 Jun; R0627 = 24-26 Jun; R0628 = 27 Jun; R0629 = 28 Jun; R0630 = 29 Jun.
Output: facts_global_2.json (116 facts incl. 11 yield-table facts, 8 fed_pricing rows, 18 cb_decisions, 6 cpi rows, 10 per-R pricing/digest/glob entries, 12 yield tables), built by scripts/build.py from work/arts.json (PAP Biznes via strefainwestorow.pl, parsed by scripts/parse.py), work/tabs.json (PAP/Bloomberg yield tables) and work/psl.json (Pound Sterling Live, scripts/psl_parse.py). Schema = 2021-12 facts_global_2.json: scripts/validate.py -> 0 errors (top-level keys/order identical; row keys/order and value types identical for facts, fed_pricing, cb_decisions, cpi, yield_tables; dict sections keyed by the 10 R dates; yield-table keys "DD.MM.YYYY HH:MM"; ASCII only; facts sorted; every fact/fed_pricing row inside its labelled window; CB/CPI rows published by 29 Jun). Max fact text 331, digest 365 (<=450, starts with the window dates), glob 57 (<=60, leading space). One accepted warning: R0628 ecb_pricing names the Sintra schedule "27-29 Jun" (a schedule, not an outcome).
- Topics: markets 36, Fed 16, sovereign 12, ECB 11, BoE 11, geopolitics 8, other CB 7, US data 6, EZ data 5, MNB 2, UK data 1, CNB 1. Per window: R0617 21, R0620 13, R0621 10, R0622 8, R0623 11, R0624 12, R0627 9, R0628 9, R0629 11, R0630 12.
- cb_decisions: pre-window Fed 4 May (+50bp, official), CNB 5 May (5.75%, level implied by the 22 Jun release; May release not retrieved), BoE 5 May (official, 6-3), MNB 24 May (base 5.90%, per the 28 Jun release table), ECB 9 Jun (official; APP end 1 Jul, +25bp intended July). In-window: PBoC MLF 15 Jun, ECB ad hoc 15 Jun, Fed 15 Jun (+75bp, 10-1), SNB 16 Jun (+50bp to -0.25%), BoE 16 Jun (+25bp, 6-3), MNB 1W deposit 16 Jun (7.25%), BoJ 17 Jun, PBoC LPR 20 Jun, CNB 22 Jun (+125bp to 7.00%), Norges 23 Jun (+50bp to 1.25%), CBRT 23 Jun (hold 14%), MNB 1W 23 Jun (hold 7.25%), MNB 28 Jun (+185bp to 7.75%).
- cpi: pre-window US May 8.6/6.0; in-window EA May final 8.1/3.8 (17 Jun), UK May 9.1/5.9 (22 Jun), Canada May 7.7 (22 Jun), Spain June flash 10.2/5.5 (29 Jun), Germany June flash HICP 8.2 (29 Jun).

## Corrections to the brief (verified in dated sources)
- **MNB did NOT meet on 21 Jun.** The June rate-setting meeting was **28 Jun** (+185bp, base rate 5.90% -> 7.75%, aligned with the 1W deposit rate; MNB release). In-window MNB moves before that were weekly one-week deposit tenders: +50bp to 7.25% on 16 Jun, unchanged on 23 Jun (PAP digests).
- ECB ad hoc meeting 15 Jun: announced in the morning (PAP 08:37 Asia piece; PSL 07:17 BST = 08:17), outcome first reported by PAP at 15:03 (statement time not established; 15:03 = upper bound).
- Fed vote: official statement lists 10 for, 1 against (George, +50bp); PAP wrote "9 do 1" - the official count is used.

## Big picture (as sourced, no hindsight)
Going in: Fed 0.75-1.00% (4 May) with run-off from 1 June; US May CPI 8.6% (10 Jun) had pushed expectations to 75bp; ECB DFR -0.50%, APP ends 1 July, +25bp signalled for July and possibly more in September (9 Jun); BTP10 above 4% (14 Jun close 4.18%); BoE 1.00% (5 May, 6-3); CNB 5.75%; MNB base 5.90%, 1W deposit 6.75%; S&P 500 in a bear market (3,735, 14 Jun); WTI ~$119, Brent ~$121.
- 15-16 Jun: ECB ad hoc (PEPP reinvestment flexibility, anti-fragmentation tool); FedWatch >90% for 75bp; Fed +75bp to 1.50-1.75%, dots 3.4%/3.8%; Powell: 50 or 75 in July; SNB surprise +50bp; BoE +25bp (6-3 for 50); MNB 1W 7.25%; Wall St -3.3% on 16 Jun; TTF +60% in two days on Nord Stream 1 cuts.
- 17-19 Jun: EZ HICP 8.1% final; BoJ hold; Knot: 50bp steps possible; BoE: 50bp August priced, end-2022 3.00%; Fed MPR "unconditional"; TTF +50% on the week; EC backs EU candidate status for Ukraine; Germany to burn more coal.
- 20 Jun: US shut; Waller 75bp July; Mester recession risk; PBoC LPR hold; PAP: market expects ECB 25bp July, >=50bp September; Mann; Macron loses majority.
- 21 Jun: Wall St +2.5%; Lagarde (EP) repeats July/September; GS/DB see 50bp BoE Aug/Sep; ruble strongest since 2015.
- 22 Jun: UK CPI 9.1% (core 5.9%); CNB +125bp to 7.00%; Canada 7.7%; Powell Senate; oil -3%; IEA warns of a full Russian gas cut-off.
- 23 Jun: flash PMIs slump; ECB pricing -15bp by YE, Fed terminal 3.25-3.50% (from >4%); Bund 1.43%; Norges +50bp; CBRT hold; MNB 1W hold; German gas "alarm" stage; Russia's bond grace deadline flagged.
- 24-26 Jun: Ifo 92.3; Michigan 50.0; Bowman 75bp; US OIS almost prices a 2023 cut; 50bp BoE August fully priced; Wall St +3.1% (week +6.5%); EU summit aid.
- 27 Jun: Russia in default (grace period expired overnight 26/27 Jun); G7 up to EUR28bn for Ukraine; TTF EUR135; implied Fed YE 3.36%; Sintra forum opens.
- 28 Jun: Lagarde (Sintra) faster if needed, anti-fragmentation tool with safeguards; Kazaks >25bp July; MNB +185bp; US confidence 98.7, S&P -2%.
- 29 Jun: Spain CPI record (~10% PAP; INE 10.2%); German HICP 8.2% (below forecast); US Q1 GDP -1.6%; Powell (Sintra): bigger mistake to fail on price stability; Mester 75bp; Holzmann; Bund 1.52%, UST10 3.10%; NATO summit.

## Access (as of 10 Dec 2026)
- **Trading Economics: NOT accessible** (site returns 403 "Access denied" to this session; not worked around). This is the main difference from the 2021 runs: TE was the backbone of global1/global2 in Dec 2021. PAP Biznes + Pound Sterling Live + official sites replace it.
- **strefainwestorow.pl (PAP Biznes)**: listing `https://strefainwestorow.pl/wiadomosci?page=N`, pages 2501-2533 = 4 Jul back to 10 Jun 2022 (~1.5 pages/day; weekends nearly empty: only Skrot digests on 18-19 and 25 Jun). dl/list/all.txt (817 slugs 14-30 Jun); 202 articles fetched sequentially (scripts/fa.sh; ~3 s each, occasional resets; all retrieved): DZIEN NA RYNKACH (Asia/Europe/US open/close), Wall St and Europe closing pieces, oil, yield tables, ECB fixings, Skrot wiadomosci digests, TYDZIEN NA RYNKACH week-aheads, CB flashes. Article pages carry exact `DD.MM.YYYY HH:MM` (parsed). The 2022 PAP feed has far fewer stand-alone foreign data items than TE: most global data come via the evening Skrot digests (times = digest time, an upper bound; marked in the text).
- **Pound Sterling Live** (`poundsterlinglive.com/eur/<id>` redirects): IDs 17088-17181 = 10-30 Jun 2022; JSON-LD datePublished/dateModified with +01:00 (BST) -> Warsaw +1h. Main source of quantified BoE/Fed/ECB market pricing. Pages updated after publication are flagged in the texts ("page later updated"): 17100, 17104, 17106, 17108, 17111, 17137, 17153.
- **Official**: Fed statements 15 Jun and 4 May, SEP 15 Jun (fomcprojtabl20220615); ECB 9 Jun decision and 15 Jun ad hoc statement; BoE MPS June and May 2022; CNB press release 22 Jun; MNB release 28 Jun; ONS May CPI bulletin and series DKO8 (UK core 5.9%, read Dec 2026 for a value dated May 2022); Eurostat prc_hicp_manr API (EA core 3.8% for May 2022, read Dec 2026).
- **Other dated web**: Kitco 29 Jun 11:11 ET (Powell at Sintra; updated 30 Jun - flagged); INE June flash figures (CPI 10.2%, HICP 10.0%, core 5.5%) located by web search only (INE page not fetched); BLS May CPI core 6.0% (archive URL cited, not fetched).
- Guessed official URLs that 404'd: SNB 16 Jun PDF, Norges Bank 23 Jun page, MNB 21 Jun (no such meeting). SNB/Norges/BoJ/CBRT rows rely on PSL/PAP with upper-bound times.

## Yield tables (deviation from the Dec 2021 convention - read this)
- Source: PAP/Bloomberg "Rentownosci obligacji wybranych panstw" (2021 slug without "-tabela" works for 2022): one date header, columns current / 1D / 5D / 1M / 3M / 12M, rows PL, HU(3/5/10), CZ, TR, IE, IT, PT, ES, DE, FR, UK, JP, US (2/5/10Y). Full parse in work/tabs.json.
- Dec 2021 took the current column throughout ("US/JP rows live at table time"). To deliver **closes dated C** as asked: EU/UK/CZ/HU rows = current column (closes of the previous day at ~06:50); **US and JP rows = 1D column** (= previous-day NY/Tokyo close; the current column is Asian-hours trading of the report day). The `use` field of every table states this and gives the live UST10/JGB10 for reference. Spot checks: 16 Jun table Bund 1D 1.64% = PAP 15 Jun close; 17 Jun table UST10 1D 3.20%.
- 16 Jun table was published **12:04** on the Polish holiday: its current column is live midday 16 Jun (Bund 1.82% vs 1.64% close), so ALL values = 1D column = 15 Jun closes = levels for R0617 (C = 15 Jun). PL rows of that table: current = 15 Jun close (no Polish session).
- 17 Jun table = closes of 16 Jun (foreign markets traded, Poland shut; PL rows stale): not levels for any R (R0620 uses C = 17 Jun -> the 20 Jun table); fact in R0620 window.
- **US stale**: 20 Jun table US current = 1D (no Asian change); 21 Jun table (levels for R0621, C = 20 Jun): US rows = 1D = **17 Jun closes** (US shut 20 Jun, Juneteenth observed; no US close dated 20 Jun) - marked STALE in `use` and the fact.
- stamp_EU/stamp_US kept null (template type); the close dates live in `use`.
- The 15 Jun table is the levels source for R0615 (global1) and a fact in the R0617 window; the 30 Jun table = levels only for R0630 (not a fact).

## Timing judgements
- FOMC 15 Jun 20:00 (2:00 pm EDT) -> R0617. BoE 16 Jun 13:00 -> R0617 (16 Jun is in the R0617 window). SNB 09:30 (PSL 09:41 stamp). CNB 14:30 assumed (release gives press conference 15:45). MNB 28 Jun 14:00 assumed (2021 convention).
- Upper-bound stamps (PAP/PSL article or digest time): ECB ad hoc outcome 15:03; BoJ 08:39; PBoC 08:37/08:43; Norges 14:53; CBRT and MNB 1W 17:53/22:49; Canada CPI 15:42 (cpi row uses StatCan 14:30); flash PMIs 17:53 (digest; release ~09:30-10:00); EZ HICP final row/fact at Eurostat 11:00 (digest 18:28).
- Lagarde at the European Parliament (20 Jun, afternoon/evening): first dated mention PAP 21 Jun 08:39 -> R0622.
- Powell's Senate testimony (22 Jun 15:30): digest 18:59 -> R0623; his recession/soft-landing remarks are first in PAP 23 Jun 08:43 -> R0624. House testimony (23 Jun) quoted 24 Jun 08:38 -> R0627.
- Russia default: grace period expired night 26/27 Jun; first dated mention PAP 27 Jun (09:37 Millennium quote, digest 18:18) -> R0628. The 23 Jun digest only flags the coming deadline (R0624).
- Sintra: Lagarde's 28 Jun speech -> R0629 (PAP 14:48/16:42); the 29 Jun panel (15:00) -> R0630 via Kitco 17:11 only (PAP covers it on 30 Jun, post-window).
- Spain June flash: PAP 10:02 ("10 proc.", 8.5% May, 8.7% expected - these look like HICP/CPI mixes); cpi row uses the INE flash CPI 10.2% (HICP 10.0%, core 5.5%) located by search - flag.

## Caveats / conflicts
- **Fed pricing**: quantified items are PAP/FedWatch (>90% for 75bp, 15 Jun) and PSL (YE ~3.5% 16 Jun; terminal 3.25-3.50% vs >4% on 23 Jun; first cut almost priced H2 2023 on 24 Jun; YE 3.45 -> 3.36%, end-2023 3.3 -> 3.0% on 27 Jun). No FedWatch July odds dated in-window were found.
- **ECB pricing**: PAP week-ahead (20 Jun: 25bp July, >=50bp September), PSL/ING (23 Jun: ~15bp priced out by YE; page later updated), PSL/BofA (29 Jun: implied hikes fallen). No euro OIS level quotes.
- **BoE pricing**: PSL only (50/50 before the meeting; peak ~3.5%; YE 2.76 -> 3.00%; 50bp August priced from 17 Jun, "fully priced" 24 Jun).
- PSL 17100 quotes money markets "near certainty" of 75bp on the morning of 15 Jun (page updated 16 Jun) - used in fed_pricing with the flag.
- PAP digests sometimes repeat an item the next morning (06:0x versions): the evening version is cited.
- US core CPI 6.0% (May) is from the BLS release (pre-window row), not from a PAP item.

## Gaps
- No TE: fewer intraday levels (DXY, TTF closes, Brent settlements), no Japan May CPI (24 Jun), no FR/IT final May CPI (15 Jun), no Banxico 23 Jun decision, no EU summit candidate-status decision (23 Jun evening; only the 17 Jun EC recommendation is in the facts), no G7 Russian gold-import ban (26 Jun).
- CNB vote split and BoJ vote not retrieved; SNB/Norges official releases not read (PSL/PAP used).
- Bailey/Lagarde remarks on the 29 Jun Sintra panel are not in window sources (only Powell via Kitco).
- Riksbank (30 Jun) and US PCE (30 Jun) fall after the last window and are not included.
- Downloads: dl/list (listing pages, all.txt), dl/art (202 PAP pages), dl/psl (PSL pages), dl/off (official pages), dl/web (Kitco).
