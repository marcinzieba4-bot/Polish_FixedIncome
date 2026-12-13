# Global PIT facts 15-29 Oct 2026: working notes
Windows (Warsaw publication time; CEST until Sun 25 Oct 03:00, CET afterwards): R1016 = 15 Oct; R1019 = 16-18 Oct; R1020 = 19 Oct; R1021 = 20 Oct; R1022 = 21 Oct; R1023 = 22 Oct; R1026 = 23-25 Oct; R1027 = 26 Oct; R1028 = 27 Oct; R1029 = 28 Oct; R1030 = 29 Oct. The US stays on EDT until 1 Nov, so in the 26-29 Oct windows US releases come five hours after New York time (08:30 ET = 13:30 CET; FOMC 14:00 ET = 19:00 CET). There were no US, UK or euro-area market holidays in the windows. Hungary had a holiday on 23 Oct, so the HU row of the 26 Oct table is stale (stamped 22.10). PAP's listing has no items dated Sat 17 Oct.

Output: facts.json (123 facts + 12 fed_pricing rows, 26 cb_decisions, 30 cpi rows), built by scripts/make_json.py from work/f_10DD.py (facts F and Fed-pricing rows FP per R) and work/extra.py (pricing dicts, CB decisions, CPI, digest, glob). Schema = the September facts_global_2.json:
- facts: published / window_report_date / topic / text / src. fed_pricing rows: published / text / src / window_report_date.
- fed_pricing_by_R, ecb_pricing, boe_pricing: dicts keyed by R. Each value is a short text naming its source date.
- cb_decisions: {bank, date, decision, rate, vote, published, note, src}. For each bank, the last pre-window decision is carried verbatim from the September file, with the note prefixed "pre-window (September file); ". These are BoK (27 Aug), RBNZ and BoC (2 Sep), CBRT and ECB (10 Sep), CBR (11 Sep), Fed (16 Sep), BoE and CNB (17 Sep), BoJ (18 Sep), PBoC (21 Sep), MNB (22 Sep), SNB, Riksbank and Norges (24 Sep) and RBA (29 Sep).
  - New pre-window row (Part 1 period, TE): NBR held at 6.50% (8 Oct, TE 14:29).
  - In-window decisions:
    - PBoC LPR held at 3.0%/3.5% (20 Oct).
    - MNB held at 5.50% (20 Oct).
    - BoK held at 3.00% (22 Oct).
    - CBRT cut 100bp to 36% (22 Oct).
    - CBR held at 14% (23 Oct).
    - **RBNZ held at 2.75% (28 Oct 02:00 CET). This was a surprise: a hike had been almost fully priced.**
    - **BoC hiked 25bp to 2.50% (28 Oct 14:45), its first hike since 2023.**
    - **Fed held at 3.75-4.00% (28 Oct 19:00). The vote was 10-2, with Cook and Hammack preferring +25bp. Source: the official statement.**
    - **ECB held at DFR 2.50% / MRO 2.65% / MLF 2.90% (29 Oct 14:15). The decision was unanimous; a hike was discussed.**
  - The rows are sorted by date.
  - No BoE, CNB, BoJ, SNB, Riksbank, Norges or RBA decision fell in the windows; the BoJ decides on 30 Oct.
  - Other central banks appear in facts only: Bank Indonesia (BI) held but raised its deposit facility rate, and the Bank of Israel held (21 Oct); the BSP hiked 50bp (22 Oct); the SBP hiked 50bp (26 Oct); Egypt's central bank hiked 100bp and the NBU raised to 16.5% (29 Oct).
- cpi: {country, period, value, core, published, note, src} for EA, DE, ES, FR, IT, US (CPI and PCE), UK, JP, CZ, HU and RO.
  - Previous prints carried from the September file: 12 rows, note "previous print (September file)".
  - Pre-window prints at their original release times (note "pre-window; ..."):
    - FR September flash (30 Sep 08:45), IT flash (30 Sep 11:00), DE flash (30 Sep 14:00), US August PCE (30 Sep 14:30).
    - EA flash 3.8%, core 2.5% (2 Oct 11:00).
    - CZ flash (6 Oct 09:00); HU (7 Oct 08:30).
    - DE final, CZ final and RO (13 Oct); ES final (14 Oct 09:00).
    - US September CPI 3.7%, core 2.6% (14 Oct 14:30).
  - In-window prints: FR final 3.1% (15 Oct), IT final and EA final 3.8% (16 Oct), UK 3.5% (21 Oct), JP 2.1% (23 Oct 01:30), US September PCE 3.6%, core 3.1% (29 Oct 13:30 CET).
  - Rows are grouped in the template's country order.
- digest (<= 450 characters, max 373; each starts with the window dates) and glob (<= 60 characters, leading space, max 53): dicts keyed by R.

How the build checks the file (make_json.py):
- Shorthand sources (te:/od:/pap:) are expanded to full URLs. Every cited TE, Odaily and PAP item must be in the downloaded indexes; the carried September sources and the official Fed URL are exempt.
- Both the row's published time and the cited item's first-publication time (TE: effective time) must fall in the fact's window. CB/CPI rows must be published by 29 Oct 23:59.
- Schema against the September template: top-level keys and their order, item key order, value types, the published format, https sources, topics a subset of the template's, the dict keys equal to the 11 R dates, digest prefixes and length limits, and at least one fact and one fed_pricing row per R.
- Result: **0 timing/source issues, 0 schema failures**.
- A forward-date scan finds 8 mentions, all of scheduled events:
  - BoE 5 Nov (four mentions)
  - French CGT strike 5 Nov
  - Russia-Ukraine talks ~10 Nov
  - BoJ 29-30 Oct
  - BI reserve-requirement dates 1 Nov / 1 Dec
- Length notes against the September maxima:
  - The carried Fed 16 Sep cb note is 491 chars: the September text (462) plus the prefix.
  - fed_pricing text max is 236 (September 234); ecb_pricing max is 208 (September 198).
  - All other maxima are at or below September's (facts text 475 vs 478).

Facts per R: 13, 12, 12, 12, 10, 11, 12, 10, 9, 11, 11.

Topics as in September: markets 49, sovereign 17, geopolitics 13, Fed 11, BoE 9, EZ data 8, US data 8, ECB 7, MNB 1. There is no CNB fact (no Czech decision).

Sources cited: TE 134, PAP 44, Odaily 9, official/other 4: the 28 Oct Fed statement (one fact and the cb row) plus the carried September Fed and BoE rows.

## Big picture (as sourced, no hindsight)
Going in (Part 1 context only; TE/PAP dated 30 Sep-14 Oct):
- **Yields**
  - Global yields hit multi-decade highs at the start of October. UST10 reached 5.33% on 1 Oct (highest since 2002) and 5.35% intraday on 8 Oct; UST30 was ~5.67%. The gilt 10Y touched its highest since July 2007 (1-2 Oct). The Bund 10Y hit a 17-year high (TE, 1-2 Oct; it fell back below 3.55% and 3.5% from there). French yields were at a more-than-two-decade high after their biggest quarterly rise in nearly four decades.
  - UST10 then eased to ~5.2% (13 Oct). The 14 Oct US CPI pushed it back to ~5.3%.
  - 13 Oct closes (14 Oct table): Bund 3.47%, OAT 4.84%, BTP 4.53%, gilt 5.45%; UST10 5.20% live on 14 Oct.
- **Data**
  - US August PCE 3.4%, core 3.0% (30 Sep).
  - Weak September payrolls, +29k (2 Oct).
  - EA September flash HICP 3.8% (3.6% expected).
  - US September CPI 3.7% (core 2.6%, +0.6% m/m) on 14 Oct. After the release about 50% was priced for an October Fed hike (TE).
- **Central banks**
  - September FOMC minutes (7 Oct): all 19 supported the September hike; most saw another hike appropriate by year-end.
  - NBR held at 6.50% (8 Oct).
- **Markets**
  - The euro was at ~1.12-1.13, around 15-16-month lows.
  - Oil and gas on 14 Oct: Brent ~$105, WTI ~$95, TTF ~EUR86; EU gas storage ~74%.
- **Geopolitics**: the US-Iran war and Hormuz attacks continued.

- 15 Oct (R1016):
  - UST10 fell to ~5.10% (three-week low) after the 5.33% CPI-day high, as an AI-led equity sell-off drew safe-haven flows. FedWatch: 27% for an October hike, 67% for +25bp by December (PAP); TE ~73% hold.
  - US data: PPI 6.3% y/y (core +0.7% m/m); retail sales +0.8%.
  - UK August GDP +0.1% (contraction expected), reinforcing a November BoE hike.
  - France September CPI revised up to 3.1%.
  - Bund -6/-8bp to ~3.38-3.41%. Lagarde: no second-round effects; Simkus: a move as early as October possible.
  - Container ship sunk in Hormuz; CNN reported US strike plans on Iran.
  - Brent December ~$106, WTI $97.5, TTF EUR85-87.
- 16-18 Oct (R1019):
  - Warsh (Bangkok): "I don't prejudge meetings", decisions in October/December. FedWatch 85% hold, 82% late Friday. Barclays sees December and January hikes.
  - EA September HICP final 3.8% (core 2.5%); Italy final 4.2%. US IP +0.7%.
  - Brent December +3.6% to $109.7 and WTI >$100 (+11% w/w) on Iranian tanker strikes; Hormuz flows 11.6m b/d vs a 17.15m baseline.
  - Lagarde (Sat): September inflation is mainly energy.
  - Weekend: Trump waived some Russia sanctions; Araghchi's seven-day Hormuz offer stands; mass cost-of-living protests across France.
- 19 Oct (R1020):
  - The French protests turned violent and spread: OAT 10Y 4.94%, BTP 4.57%, euro as low as $1.118; Lecornu ordered partial curfews.
  - Brent >$109, WTI $101-103 as tankers hit mines; IRGC: Hormuz closed except with its authorisation.
  - TTF EUR89.6 (2022 highs); EU storage 74.5% vs an 89.1% five-year average.
  - Fed blackout: ~84% priced for an October hold; October-hike odds 12% (Odaily).
  - China Q3 GDP 4.5%. Ueda: underlying inflation "quite close" to 2%. NAHB 29, lowest since 2012.
  - WSJ: Putin proposed a Trump-Putin-Xi meeting.
- 20 Oct (R1021):
  - UK unemployment fell to 4.7% (4.9% expected); investors see Bank Rate at 4% on 5 Nov.
  - MNB held 5.50%; PBoC LPR unchanged.
  - German PPI 6.7% y/y; ZEW 28.1.
  - Brent >$111 (five-month high) after Houthi attacks on Yanbu/Shaybah. TTF >EUR90 for the first time since December 2022, then ~EUR85 on an unconfirmed Qatar-Pakistan peace-talk report.
  - OAT toward 5%; Moody's review of France due Friday.
  - Romania's Niculescu government confirmed.
  - Fed: ~83% hold and 94% for a December hike (TE); Reuters poll: all 100 economists expect a December hike.
- 21 Oct (R1022):
  - UK September CPI 3.5% (3.4% expected), core 2.8%.
  - OAT 10Y above 5% for the first time since 2002; OAT-Bund ~170bp intraday (TE; table close 159bp). The CGT called a 5 Nov strike.
  - BI held but raised its deposit facility rate; the Bank of Israel held.
  - Brent ~$109 as IRGC mines halted tankers; Rubio: Hormuz shipments near prewar levels.
  - Fed ~85% hold, ~75% December hike.
  - Putin offered to resume trilateral talks around 10 Nov.
- 22 Oct (R1023):
  - UST10 -12bp to 5.00% (one-month low) on the AI-valuation sell-off and reports of US-Israeli strike plans on Iran after the midterms. FedWatch 83.9% hold / 76% December +25bp.
  - Bund -8bp to 3.34%. OAT 5.05% (highest since July 2002); BTP >4.60%.
  - Drone attack on Shaybah; the US ordered staff out of Saudi Arabia. Brent December +2.1% to $111 at the close and >$113 late (highest since early May).
  - CBRT -100bp to 36%; BoK held 3.00%; BSP +50bp.
  - US claims 194k; EA consumer confidence -17.9.
- 23-25 Oct (R1026):
  - Brent to $116-117, the highest since June 2022, above the war's initial peak, on expectations of renewed US strikes.
  - Japan September CPI 2.1% (above target for the first time in nine months).
  - UK GfK -24 (sharpest fall since April 2020); retail sales -0.4%.
  - Flash PMIs: EZ composite 51.9 (four-month low), France 48.4.
  - CBR held 14%. UMich 48.0 (1Y expectations 4.7%).
  - UST10 ~4.97-5.00%; TE ~91% October hold.
  - Moody's affirmed France at Aa3 with a negative outlook (Fri 23:49), against expectations of a downgrade.
  - Weekend: ~410k protested in France; Trump said he would not attack Iran on Sunday; US officials: Iranian plots against US staff at a late stage.
- 26 Oct (R1027):
  - Saudi, Pakistani and Turkish envoys in Tehran: Brent eased to ~$115; Netanyahu ordered the Mossad to topple Tehran's rulers.
  - TTF touched EUR97 (first time since 2022); EU storage 74.6% vs an 89.5% five-year average.
  - OAT back below 5% after Moody's. Ifo 90.2. SBP +50bp. UST10 4.98%.
  - PAP week ahead: Fed Wednesday, ECB Thursday (hold, likely unanimous), BoJ Friday; PAP expected an RBNZ hike and a BoC hold (TE: BoC hike).
- 27 Oct (R1028):
  - Khamenei called for an end to "neither war nor peace"; Brent -1.75% to $113.7.
  - Euro below $1.115 (near its lowest since April 2025, TE); markets price December hikes for both the Fed and the ECB (TE).
  - US durable goods +1.8%; new home sales 676k.
  - Budget previews: living wage ~+4%, GBP20.4bn extra for the National Wealth Fund / British Business Bank.
  - UST10 4.99%, Bund 3.36%.
- 28 Oct (R1029):
  - FOMC held at 3.75-4.00% (10-2; Cook and Hammack for +25bp). "Inflation remains elevated"; no explicit December signal. Warsh: price stability not yet achieved, inflation "too high".
  - BoC +25bp to 2.50%. RBNZ held 2.75% (surprise).
  - Australia September CPI 4.3%.
  - UK budget: fiscal rules kept, OBR headroom GBP15bn; gilt toward 5.3%.
  - TTF EUR100.5 (first time in almost four years); Brent December +2.1% to $116.2.
- 29 Oct (R1030):
  - ECB: Lagarde will step down on 7 Feb 2027 (release 29 Oct morning).
  - ECB held DFR 2.50% unanimously. Lagarde: a hike was discussed, "the direction is quite clear to everyone". After the presser >80% was priced for a December hike (TE 16:53); before the meeting TE had two hikes fully priced by April 2027.
  - The euro touched its weakest since May 2025 (~$1.11), then rebounded to $1.116.
  - US Q3 GDP 3.4%; September PCE 3.6% (core 3.1%); claims 194k.
  - BoE: a November hike fully priced, a second by February (TE); gilt <5.3%.
  - Brent ~$114-116. Vance letter to Iran's Rezaei. Egypt +100bp; NBU 16.5%.

## Access (as of 7 Dec 2026)
- **strefainwestorow listing** (30 items/page):

  | Date | Pages |
  |---|---|
  | 13 Oct | p116-114 |
  | 14 Oct | p114-111 |
  | 15 Oct | p111-109 |
  | 16 Oct | p109-106 |
  | 17 Oct | none |
  | 18 Oct | p106, 2 items (weekend digest 20:02) |
  | 19 Oct | p106-104 |
  | 20 Oct | p104-101 |
  | 21 Oct | p101-98 |
  | 22 Oct | p98-96 |
  | 23 Oct | p96-93 |
  | 24-25 Oct | p93, 3 items (weekend digest 25 Oct 20:02 CET) |
  | 26 Oct | p93-91 |
  | 27 Oct | p91-87 |
  | 28 Oct | p87-84 |
  | 29 Oct | p84-81 |
  | 30 Oct | p81-78 |

  - Pages p076-p116 were fetched: 1,230 listing rows (dl/list/).
  - 1,076 articles for 14-30 Oct were fetched into dl/art. The index is dl/pap_idx.tsv (node, time, URL, title).
  - Readers: scripts/papday.py and brief.py (market numbers plus world-digest lines per day) and tab.py (yield tables to dl/tabs.json, 13 tables 14-30 Oct).
- **Trading Economics**:
  - IDs 587600-597400 (29 Sep to 30 Oct): 9,753 rows with content and 48 placeholders. Files: te_pre0 587600-588299 (29-30 Sep), te_pre 588300-591599, te_win 591600-597400.
  - Index: dl/idx_te.tsv (id, published, effective, headline, body; Warsaw time with the 25 Oct 01:00 UTC switch). Readers: scripts/te.py, teday.py, q.py, pricing.py.
  - The pre-window range (to 14 Oct) was used only for pre-window CB/CPI rows and going-in context.
  - 4,372 items have an effective time in the windows (ids 592070-596464).
  - **Re-versioning caveat**:
    - From 591600 on, 2,293 IDs carry an older datePublished than their position; 524 of them by a calendar day or more. All window checks use the effective time.
    - Only one cited item is shifted, by one minute: 593762, 21 Oct 10:13 to 10:14.
    - Lagarde's step-down appears in 596207 (10:21) but not in its re-issue 596232 (effective 11:08). The PAP time (11:32) is used, which falls in the same window.
- **Odaily newsflash**:
  - IDs 524300-529300 (13 Oct 13:48 to 30 Oct 16:43, Warsaw): 3,070 with content, 1,931 real 404s.
  - Times are JSON-LD UTC +2h, or +1h from 25 Oct 01:00 UTC. Index: dl/idx_od.tsv; readers scripts/od.py, odday.py.
  - Mostly crypto; used for FedWatch numbers, Warsh/Fed headlines and a few weekend items.
- **Official sources**:
  - Read: the Fed statement monetary20261028a.htm (dl/off/fomc_20261028.htm), with the full text and vote.
  - ECB:
    - The guessed press-release URL for 29 Oct returned 404.
    - The ECB RSS feed (dl/off/ecb_rss.xml) now lists only post-window items (account of the 28-29 Oct meeting, later speeches), so it was not used.
    - The ECB decision and press conference are taken from PAP (14:34, 16:03) and TE.
  - No BoE, BoC, RBNZ, CBRT, MNB or PBoC pages were read (TE/PAP only).
- Fetch scripts: scripts/fetch_ids.py (TE/Odaily ID ranges), getlist.py (PAP listing), getart.py and artidx.py (PAP articles), mkidx.py (needs BASE as argv[1]; run without it, it fails silently and leaves the index stale).

## Key series (dates = close date; PAP/Bloomberg morning table, EU rows = previous close; 30 Oct table = levels only)
Order: closes of 14, 15, 16, 19, 20, 21, 22, 23, 26, 27, 28 Oct (tables of 15 Oct ... 29 Oct); in brackets the 29 Oct close from the 30 Oct table.
- **Bund 10Y**:
  - Table: 3.47, 3.41, 3.43, 3.46, 3.40, 3.42, 3.33, 3.35, 3.37, 3.36, 3.37 (3.36). 13 Oct close: 3.47.
  - PAP European close: 3.41, 3.44, 3.46, 3.40, 3.42, 3.34, 3.34 (14:06), 3.37, 3.36, 3.37, 3.35.
  - TE: 3.38%, five-week low (15 Oct); ~3.34%, lowest since 31 Aug (23 Oct); toward 3.3%, two-month low, after the ECB (29 Oct).
- **Schatz**: 3.13, 3.11, 3.11, 3.13, 3.08, 3.13, 3.04, 3.06, 3.11, 3.09, 3.13 (3.08).
- **Spreads vs Bund (10Y, bp)**:
  - OAT: 141, 139, 138, 148, 153, 159, 175, 167, 153, 156, 154 (155).
  - BTP: 108, 107, 106, 111, 112, 116, 125, 122, 112, 114, 115 (114).
  - Spain: 62, 62, 60, 61, 63, 66, 72, 69, 63, 64, 62 (61).
  - OAT 10Y levels: 4.88, 4.80, 4.81, 4.94, 4.93, 5.01, 5.08, 5.02, 4.90, 4.92, 4.91 (4.91). TE: >5% for the first time since 2002 (21 Oct); 5.05%, highest since July 2002 (22 Oct morning); back below 5% after Moody's (26 Oct).
  - PL10-Bund: 288, 284, 286, 288, 297, 302, 307, 304, 307, 303, 307 (304).
- **Gilt 10Y**:
  - Table: 5.42, 5.37, 5.37, 5.43, 5.41, 5.38, 5.33, 5.36, 5.34, 5.35, 5.32 (5.29). 13 Oct close: 5.45.
  - TE: <5.35%, three-week low (15 Oct); 5.44% (20 Oct); toward 5.3% after the budget (28 Oct); <5.3%, lowest in over a month (29 Oct).
  - **Gilt 2Y**: 4.90, 4.89, 4.88, 4.93, 4.96, 4.92, 4.89, 4.91, 4.93, 4.94, 4.95 (4.90).
- **UST10**:
  - Table, live ~06:30-07:40: 5.10 (15 Oct), 5.08, 5.06, 5.12, 5.12, 5.08, 4.97, 4.97, 4.97, 5.02, 5.00 (29 Oct); 30 Oct table 4.92. 14 Oct table: 5.20.
  - PAP European close: 5.10, 5.11 (14:35), 5.14, 5.10, 5.11, 5.00, 4.99, 4.98, 4.99, 5.02, 4.99.
  - TE: 5.33% high on CPI day (14 Oct); a 17bp drop on 22 Oct, the largest one-day fall in more than a year (PAP close: -12bp).
  - **UST30** (PAP close): 5.42, 5.46, 5.47, 5.43, 5.41, 5.32, n/a, 5.29, 5.31, 5.32, 5.33.
  - **UST2** (table): 4.72, 4.74, 4.72, 4.76, 4.79, 4.78, 4.66, 4.67, 4.69, 4.75, 4.69 (4.58).
- **JGB10** (table): 2.93, 2.94, 2.90, 2.91, 2.89, 2.89, 2.80, 2.79, 2.79, 2.83, 2.84 (2.78). TE: below 2.9%, six-week low (22 Oct); -12bp on haven demand (23 Oct).
- **CEE 10Y**:
  - CZ10: 5.33, 5.26, 5.30, 5.34, 5.32, 5.36, 5.40, 5.38, 5.41, 5.39, 5.39 (5.41).
  - HU10: 5.47, 5.38, 5.31, 5.34, 5.46, 5.55, 5.61, 5.61 (stale, 22.10), 5.69, 5.64, 5.50 (5.51).
  - PL10: 6.35, 6.25, 6.29, 6.34, 6.37, 6.44, 6.40, 6.39, 6.44, 6.39, 6.44 (6.40).
- **Brent December** (PAP European close ~18:00 / late ~21-22:00):

  | Date | Close / late |
  |---|---|
  | 15 Oct | 106.26 / ~105.8 |
  | 16 Oct | 106.3 / 109.74 (+3.6%) |
  | 19 Oct | 108.38 / 109.51 |
  | 20 Oct | 107.93 (-1.5%) / TE ~109; TE 111 intraday |
  | 21 Oct | 109.13 / TE >109 |
  | 22 Oct | 111.04 (+2.1%) / TE >113 |
  | 23 Oct | ">117" (PAP 18:06) / TE 116 (15:41) |
  | 26 Oct | 117.31 (18:06, inconsistent) / 115.34 (21:13) |
  | 27 Oct | 113.71 (-1.75%) |
  | 28 Oct | 116.24 (+2.1%) |
  | 29 Oct | 114.29 (-1.2%) / 115.74 (21:20) |

  - WTI: November contract to 19 Oct (97.52, 98.1 / 101.85, 101.08 / 103.50), December from 21 Oct (97.67, 98.16, 102.97 / 101.40, 99.97, 103.50, 101.19 / 102.86). TE quotes are mostly the front WTI month.
  - No exchange settlements were collected.
- **TTF (EUR/MWh)**: the path, in order:
  1. 84.92 morning (15 Oct, PAP), 86.67 close.
  2. 88.12 morning, 89.60 close (19 Oct).
  3. 90.21, the first time above 90 since December 2022 (20 Oct 15:22). The close is 89.18 in PAP, but TE has ~85 (17:33).
  4. 87.46 (21 Oct).
  5. 90.09 (22 Oct).
  6. 96.88, touching 97 (26 Oct morning); 96.76 close.
  7. 95.90 (27 Oct).
  8. 97.75 morning, 100.50 close (28 Oct).
  9. 98.67 (29 Oct).
  - EU storage vs the five-year average (GIE via PAP): 74.0% / 88.9% (15 Oct) -> 74.5% / 89.1% (19 Oct) -> 74.6% / 89.3% (22 Oct) -> 74.6% / 89.5% (26 and 28 Oct; Germany 61.5-61.65%) -> 75.0% / 89.6% (29 Oct).
- **ECB EUR/USD fixings**: 1.1208 (15 Oct), 1.1253 (16 Oct), 1.1225 (19 Oct), 1.1215, 1.1234, 1.1205 (22 Oct), 1.1193 (23 Oct), 1.1188 (26 Oct), 1.1150, 1.1133, 1.1130 (29 Oct).
- **DXY** (PAP close): 102.13, 101.69 (14:35), 101.93, 101.69, 101.77, 101.69, 101.75, 101.98, 102.26, 102.27, 102.02.
- **EUR/USD** (PAP close): 1.1203, 1.1235, 1.1207, 1.1231, 1.1223, n/a, ~1.119, 1.1183, 1.1139, 1.1147, 1.1162. TE: 1.118 low (19 Oct); below 1.115 (27 Oct); ~1.11 (29 Oct after the ECB, weakest since May 2025), then 1.116.
- **GBP/USD**: 1.325, n/a, 1.330, 1.337, 1.339, 1.337, 1.337, 1.335, 1.331, 1.331. TE: one-month high ~1.335 after the labour data (20 Oct).
- **USD/JPY**: 158.2, 157.98, 158.50, 158.17, 158.10, 157.10, 156.86, 157.53, 157.87, 158.18, 157.89.
- **Gold**: 4,169 (+1.5%, 15 Oct); 4,163 (19 Oct); otherwise not captured.
- **30 Oct table (levels only, 29 Oct closes; published after the last window, not a fact)**:
  - Bund 3.36, OAT 4.91 (155bp), BTP 4.50 (114bp), Bonos 3.97 (61bp), gilt 5.29.
  - Schatz 3.08, gilt 2Y 4.90.
  - CZ10 5.41, HU10 5.51, PL10 6.40.
  - Unstamped: UST10 4.92, UST2 4.58, JGB10 2.78.

## Timing judgements
- **Morning tables**: each table is a fact in the window of its publication date (May-September convention). EU rows are the previous close; US and JP rows are live (time-stamped) unless marked otherwise.
  - The 16 and 23 Oct tables (07:39 and 07:35) are unstamped. Their 1D columns equal the previous table's levels, so the EU rows are the 15 and 22 Oct closes.
  - The 26 Oct table's HU row is stamped 22.10 (holiday) and marked stale.
  - The 30 Oct table (07:42) is post-window.
- **FOMC (28 Oct)**: statement 14:00 EDT = 19:00 CET (official) -> R1029. The Warsh presser via Odaily/PAP (19:30-21:08) -> R1029. US data on 27 and 29 Oct at 08:30 EDT = 13:30 CET.
- **ECB (29 Oct)**: decision 14:15 CET (PAP 14:34; TE) -> R1030; press conference from 14:45 (PAP 16:03; TE 16:53) -> R1030.
  - **Lagarde step-down**: ECB release on the morning of 29 Oct; PAP 11:32 used (TE 596207 at 10:21 also has it) -> R1030.
- **Upper bounds from TE item times**: PBoC LPR 20 Oct (03:00 assumed, TE 03:06); BoK 22 Oct (TE 02:59); BSP 22 Oct; NBR 8 Oct (TE 14:29); SBP 26 Oct (TE 12:09); CBE 29 Oct (TE 16:12); NBU 29 Oct (TE 13:06).
- **RBNZ**: 28 Oct 14:00 NZDT = 02:00 CET -> R1029. **BoC**: 28 Oct 09:45 EDT = 14:45 CET -> R1029. **CBR**: 23 Oct 13:30 MSK = 12:30 CEST -> R1026.
- **Moody's France** (affirmation Aa3, negative outlook): Friday evening; first dated mention TE 23 Oct 23:49 -> R1026 (published before the Monday report). The 26 Oct OAT reaction is in R1027.
- **Weekend items**:
  - Lagarde (Odaily, Sat 17 Oct 10:44) and the PAP weekend digest (Sun 18 Oct 20:02) -> R1019.
  - Barrack's "strikes possible this weekend" (Odaily, Sat 24 Oct 02:19) and the PAP weekend digest (Sun 25 Oct 20:02 CET) -> R1026.
  - Odaily Sunday items (Trump 25 Oct 15:36) -> R1026.
- **UK GfK** is released at 00:01 UK time = 01:01 CEST (TE 01:11) on 23 Oct -> R1026, not R1023.
- **JP CPI**: 23 Oct 08:30 JST = 01:30 CEST -> R1026. **AU CPI**: 28 Oct 11:30 AEDT = 01:30 CET -> R1029.
- **US crude stocks**: the 27 Oct 22:04 TE item is the Tuesday-evening industry (API) release; TE does not name it -> R1028. EIA on 28 Oct 15:30 CET -> R1029.
- **UK budget**: Healey's statement on 28 Oct, 12:30 GMT = 13:30 CET -> R1029. TE dates it 29 Oct in one 16 Oct item (28 Oct elsewhere).
- **CET switch**: all times from 25 Oct 03:00 CEST are CET. TE and Odaily UTC stamps are converted with +2h before and +1h after 25 Oct 01:00 UTC. PAP times are taken as printed (Warsaw).
- **Decision/data placeholders (official release times)**:

  | Date | Release (Warsaw time) |
  |---|---|
  | 15 Oct | UK GDP 08:00; FR CPI final 08:45; EZ IP 11:00; US PPI/retail/claims/Empire/Philly 14:30 |
  | 16 Oct | IT CPI final 10:00; EZ HICP final 11:00; US IP 15:15 |
  | 19 Oct | NAHB 16:00 |
  | 20 Oct | UK labour 08:00; DE PPI 08:00; ZEW 11:00; MNB 14:00; US housing starts 14:30 |
  | 21 Oct | UK CPI 08:00 |
  | 22 Oct | CBRT 13:00; US claims 14:30 |
  | 23 Oct | JP CPI 01:30; UK retail 08:00; EZ flash PMI 10:00; UMich final 16:00 |
  | 26 Oct | Ifo 10:00 CET |
  | 27 Oct | US durables 13:30 CET |
  | 28 Oct | AU CPI 01:30; RBNZ 02:00; UK budget 13:30; BoC 14:45; EIA 15:30; FOMC 19:00 CET |
  | 29 Oct | EZ ESI 11:00; US GDP/PCE/claims 13:30; ECB 14:15 CET |

  Pre-window:

  | Date | Release (Warsaw time) |
  |---|---|
  | 30 Sep | FR flash 08:45; IT flash 11:00; DE flash 14:00; US PCE 14:30 |
  | 2 Oct | EA flash 11:00 |
  | 6 Oct | CZ flash 09:00 |
  | 7 Oct | HU 08:30 |
  | 13 Oct | DE final 08:00; RO 08:00; CZ final 09:00 |
  | 14 Oct | ES final 09:00; US CPI 14:30 |
- **Not published by 29 Oct 23:59, so excluded**:
  - October flash CPI for France, Spain, Italy, Germany and Portugal (all 30 Oct; Belgium's 29 Oct print is outside the country set).
  - The euro-area October flash and Q3 GDP.
  - The BoJ decision (30 Oct).
  - The 30 Oct morning table (levels only above).
  - The ECB account and later ECB speeches (RSS).
  - CZ/HU/RO October CPI.
  - Poland-specific items (Polish files).

## Caveats / conflicts
- **BoC/RBNZ previews**: PAP's 26 Oct week ahead expected a BoC hold at 2.25% and an RBNZ hike to 3.0%; TE expected a BoC hike. Both are quoted as previews. The cb rows carry the outcomes: the BoC hiked, and the RBNZ held, which TE called unexpected.
- **EA September HICP**: PAP (16 Oct) gives the flash as 3.7%; TE (2 Oct and 16 Oct) gives 3.8% flash and final. 3.8% is used; the discrepancy is noted in the fact.
- **Brent**: PAP's 26 Oct 18:06 quote ($117.31, +0.5%) conflicts with TE (~$115) and PAP 21:13 ($115.34, -1.2%); the fact flags it. PAP's 23 Oct close says only "above $117".
- **TTF 20 Oct**: PAP close EUR89.18 vs TE "fell >3% to ~EUR85" (17:33); both quoted.
- **OAT-Bund**: TE's "~170bp" on 21 Oct is intraday; the table close is 159bp (175bp on 22 Oct).
- **TE automated France 10Y 4.72% (27 Oct)** is implausible against the table (4.90-4.92%); not used.
- **ECB cycle**: TE says both "the first hike since 2023" and "raised twice in four months"; PAP says +50bp this cycle. PAP's wording is followed.
- **Euro low labels**: TE says "near its lowest since April 2025" (27 and 29 Oct morning) and "weakest since May 2025" (29 Oct after the decision). Both are TE's own labels and are quoted as given.
- **Odaily** gave the FOMC end day as "Thursday" (mistranslation); the official date of 28 Oct is used.
- **Durable goods consensus**: 1.5% (TE) vs 1.9% (PAP); both quoted.
- **Hormuz traffic claims differ**:
  - Energy Secretary Wright: ~80% of pre-war Gulf shipments (20 Oct).
  - Weekly average 11.62m b/d vs a 17.15m baseline (16 Oct).
  - Seven-day average 8.5m b/d (19 Oct).
  - Rubio: near prewar (21 Oct).
  - TE: shipments near prewar (26 Oct).
  - Each is quoted with its source.
- **WTI contract switch** (November to December around 20-21 Oct) makes WTI quotes inconsistent across sources. Brent December is the main oil series.
- **Fed pricing measures**: FedWatch (PAP/Odaily), TE implied probabilities and polls differ (e.g. 22-23 Oct: FedWatch 83.9% hold vs TE ~90-91%). Each is quoted with its source.

## Gaps
- **Fed**: no post-decision FedWatch probability found in the windows (28-29 Oct). No SEP at this meeting. The Warsh presser comes only via Odaily/PAP, with no transcript.
- **ECB**: no official press release or monetary policy statement text (URL 404; RSS post-window). Decision and presser from PAP/TE; no quantified DFR path besides TE's ">80% for December" and "two hikes by April 2027".
- **BoE**: no SONIA levels. Pricing from TE text only; on several days (22, 26, 27, 28 Oct) there is no fresh quantified pricing.
- **US data**: no Conference Board October confidence figure found (27 Oct; only a Trump remark). US flash PMI only as the composite (57.6, TE).
- **CEE**:
  - The MNB vote was not retrieved; the NBR decision is TE only.
  - No CNB decision in the windows.
  - Czech/Romanian politics only via PAP digest lines (Romania's government confirmed 20 Oct).
- **CPI**: no core for CZ or RO; FR core not captured (core None); DE core 2.4% as given by TE. The JP "core" column is ex-fresh food.
- **BoJ**: the decision falls on 30 Oct, outside the windows. The facts only carry pre-meeting signals (Ueda, Koeda; Odaily: December in focus).
- **Prices**: no exchange settlements (Brent, WTI, TTF, gold). TTF closes partly from TE intraday text; gold only on two days; 16 and 23 Oct TTF not captured.
- **Ratings**: Moody's France via TE only (no agency release read); no other European sovereign rating action found in the windows.
