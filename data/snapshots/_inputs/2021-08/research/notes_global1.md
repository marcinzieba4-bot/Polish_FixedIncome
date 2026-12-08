# Global PIT facts 29 Jul - 15 Aug 2021 (August part 1): working notes
Windows (Warsaw publication time; CEST throughout, New York = Warsaw - 6h, US 08:30 releases = 14:30 Warsaw): R0730 (seed) = 29 Jul (+ earlier = baseline); R0802 = 30 Jul-1 Aug; R0803 = 2 Aug; R0804 = 3 Aug; R0805 = 4 Aug; R0806 = 5 Aug; R0809 = 6-8 Aug; R0810 = 9 Aug; R0811 = 10 Aug; R0812 = 11 Aug; R0813 = 12 Aug; R0816 = 13-15 Aug.
Output: facts.json (61 facts incl. 12 morning-table facts, 12 fed_pricing rows, 10 cb_decisions, 13 cpi rows, 13 yield tables), built by build/make_json.py from tables.json (scripts/tab.py) and the PAP/Santander/official items below; checked by build/validate.py.
- facts: published / window_report_date / topic / text / src; topics as in the 2026 files (Fed, ECB, BoE, CNB, MNB, other CB, US data, EZ data, markets, geopolitics). China items filed under markets; UK GDP under BoE; CZ/HU CPI under CNB.
- fed_pricing_by_R, ecb_pricing, boe_pricing, digest (<= 450 chars, max 332), glob (<= 60, leading space): dicts keyed by the 12 R dates (2021-07-30 ... 2021-08-16).
- cb_decisions: carried = BoE 24 Jun, CNB 23 Jun, ECB 22 Jul (strategy-review guidance), MNB 27 Jul, Fed 28 Jul; in-window = RBA (3 Aug), BCB (4 Aug, placed at first dated mention 5 Aug 16:24), BoE and CNB (5 Aug), Banxico (12 Aug).
- cpi: US (CPI Jun carried, Jul 11 Aug; PCE Jun 30 Jul), Euro area (Jun final carried, Jul flash 30 Jul), Germany (Jun carried, Jul flash 29 Jul, Jul final 11 Aug), UK (Jun carried; Jul due 18 Aug), Czechia and Hungary (Jun carried, Jul 10 Aug).
- yield_tables: the 13 PAP/Bloomberg "Rentownosci obligacji wybranych panstw" tables 29 Jul - 16 Aug keyed by table time, values = current column. 2021 tables carry NO time stamps (stamp_EU/stamp_US null). European rows = previous close (30 Jul table DE10 -0.45 = Santander's 29 Jul Bund close; each 1D column matches the previous table's current column), US/JP live.

## Big picture (as sourced, no hindsight)
Going in (by 29 Jul): FOMC 28 Jul held 0-0.25% unanimously, economy "has made progress", QE $120bn/month, no taper timing (Powell: labour market some way off; near-term inflation risks to the upside); ECB 22 Jul new guidance after the strategy review (DFR -0.50%, PEPP EUR1.85tn to at least March 2022); MNB +30bp to 1.20% (27 Jul, above expectations), CNB 0.50% after its June hike, BoE 0.10% (QE GBP895bn). China's crackdown (tutoring ban, tech antitrust) drove a sharp Hong Kong/China sell-off; Delta spreading (China, Japan, Australia, US).
- 29 Jul: US Q2 GDP 6.5% SAAR (8.5% expected); DE July CPI 3.8% (HICP 3.1%); EZ ESI 119; risk-on, Stoxx record; UST10 1.28% (CMT), Bund -0.45%, Brent $75.8.
- 30 Jul-1 Aug: EZ HICP 2.2% (core 0.7%), EZ GDP +2.0% q/q, DE GDP +1.5%; US PCE 4.0% (core 3.5%); Hang Seng worst week since March 2020; UST10 1.24%.
- 2 Aug: Caixin 50.3, ISM 59.5; Brent -4%; UST10 1.20%, Bund -0.49%. Week ahead: Clarida, Waller; BoE/CNB/RBA/BCB.
- 3 Aug: RBA hold, taper kept; Waller (CNBC interview 2 Aug, PAP 3 Aug): taper announcement after two more strong jobs reports; Wuhan mass testing.
- 4 Aug: Clarida (Fed speech): taper announced later this year, lift-off conditions by end-2022, 2023 lift-off consistent; ADP 330k vs ISM services record 64.1; JGB10 0%.
- 5 Aug: BoE hold (QE 7-1, Saunders), CPI ~4% Q4, QT threshold cut to Bank Rate 0.5%; JPMAM: 0.5% priced for 2024 at the earliest. CNB +25bp to 0.75% (4 for, 1 for +50, 2 for hold). BCB +100bp.
- 6-8 Aug: payrolls +943k, u-rate 5.4%; UST10 1.31%, EUR/USD 1.176, gold -2.3%; oil worst week of 2021; Taliban take first provincial capitals.
- 9 Aug: Kaplan, Bostic for an early gradual taper; JOLTS 10.1m; Brent three-week low ~$68.5-69; Weidmann hawkish on inflation.
- 10 Aug: Senate passes $1tn infrastructure bill 69-30; ZEW slump; CZ CPI 3.4%, HU 4.6%; EUR/USD breaks 1.1755.
- 11 Aug: US CPI 5.4%/core 4.3% (core m/m 0.3% < 0.4%): relief; MNB minutes unanimous; White House urges OPEC+.
- 12 Aug: PPI 7.8%; UK Q2 GDP +4.8%; IEA cuts H2 demand; Banxico +25bp to 4.50% (3-2); Kaplan/Daly/Barkin taper remarks (11 Aug, first dated mention Santander 12 Aug).
- 13-15 Aug: UMich 70.2 (lowest since 2011): UST10 1.29%; Kandahar falls (13 Aug), Taliban enter Kabul (15 Aug).

## Sources and access (8 Dec 2026)
- **strefainwestorow.pl (PAP Biznes feed)**: listing pages 3020-3130 (dl/list, parsed to dl/all.tsv; 5 Jul - 5 Sep 2021, 3,330 items); 2021 listing is paged far back (~page 3,050 for mid-Aug), the server errors under parallel load ("The website encountered an unexpected error"), so fetches ran with 3 workers and retries. ~330 articles in dl/art (53 copied from the plfacts/global2 agents' dl folders to save load), text in art_txt/. Key series: "DZIEN NA RYNKACH" (UST10/Brent/EUR-USD intraday and close), "Skrot wiadomosci" digests (macro prints with consensus), "TYDZIEN NA RYNKACH" (week ahead), oil items, the morning yield table. The free PAP feed has no separate BoE/CNB/BCB headline; decisions come from the DZIEN NA RYNKACH pieces and digests.
- **Santander Bank Polska daily (Codziennik), archived at erste.pl** (SP/dl/santander, read-only): used for Fed speakers (Bullard 4 Aug, Kaplan/Daly/Barkin 11 Aug), CEE CPI reactions, CNB press-conference details, MNB minutes, Bund closes; publication = upload time in the path (upper bound). A Santander daily of day D is only used for facts in the window it falls in (D = next window) or as a cross-check of values/prints published earlier (stated in the text).
- **Official**: Fed (28 Jul statement, Clarida 4 Aug speech), ECB 22 Jul decisions page, BoE August and June summaries, CNB 5 Aug statement, MNB 27 Jul press release, BLS June CPI archive, ONS June CPI bulletin, IEA OMR August 2021; **US Treasury daily par yield curve 2021** (dl/ust2021.csv, fetched today, used only for values dated C: "Treasury CMT" in texts). Banxico vote from Al Jazeera 12 Aug (web search; El Financiero names the dissenters).
- **Trading Economics**: news pages now return a 2 KB stub (no content) from this container: not used. bankier/investing blocked as per the brief.

## Key series (C closes)
Columns: 29 Jul, 30 Jul, 2 Aug, 3 Aug, 4 Aug, 5 Aug, 6 Aug, 9 Aug, 10 Aug, 11 Aug, 12 Aug, 13 Aug.
- **UST10 (Treasury CMT)**: 1.28, 1.24, 1.20, 1.19, 1.19, 1.23, 1.31, 1.33, 1.36, 1.35, 1.36, 1.29. **UST2**: 0.20, 0.19, 0.17, 0.17, 0.17, 0.21, 0.21, 0.23, 0.24, 0.23, 0.23, 0.23.
- **Bund 10Y** (next-morning PAP table): -0.45, -0.46, -0.49, -0.48, -0.50, -0.50, -0.46, -0.46, -0.46, -0.46, -0.46, -0.47. **Schatz**: -0.76, -0.76, -0.78, -0.77, -0.78, -0.78, -0.76, -0.75, -0.75, -0.75, -0.75, -0.74.
- **Gilt 10Y**: 0.57, 0.57, 0.52, 0.52, 0.51, 0.52, 0.61, 0.58, 0.59, 0.57, 0.60, 0.57. **OAT**: -0.09, -0.11, -0.14, -0.13, -0.15, -0.16, -0.12, -0.13, -0.13, -0.13, -0.13, -0.13. **BTP**: 0.63, 0.62, 0.57, 0.57, 0.55, 0.53, 0.57, 0.55, 0.55, 0.57, 0.54, 0.55.
- **CZ10**: 1.71, 1.70, 1.70, 1.69, 1.69, 1.69, 1.71, 1.71, 1.71, 1.81, 1.84, 1.86 (jump on 11 Aug, the day after the CPI surprise). **HU10**: 2.87, 2.86, 2.82, 2.81, 2.77, 2.77, 2.80, 2.83, 2.84, 2.87, 2.86, 2.83. (PL10 in the same tables: 1.72 ... 1.79.)
- **Brent Oct** (PAP European-close quotes, approximate): ~75.8 (Sep contract, 29 Jul), ~76.4, ~72.5, ~72.3, ~70.4, ~71.5, ~70.7, ~68.9, ~70.9, ~70.1, ~71.3, ~71.
- **EUR/USD ECB fixing**: 1.1873, 1.1891, 1.1886, 1.1885, 1.1861, 1.1850, 1.1807, 1.1761, 1.1722, 1.1718, 1.1739, 1.1765.

## Timing judgements
- Morning tables: the table published on the morning of R = levels only for R and a fact in the window it falls in (30 Jul table = levels R0730, fact R0802; 16 Aug table = levels R0816, not a fact here). The 29 Jul table is a fact in R0730 (levels for the 29 Jul report, outside this series).
- Pre-announced data/decisions placed at the official release time (US 14:30/16:00, Eurostat 11:00, Destatis 08:00 (final CPI), 10:00 (GDP flash), 14:00 (CPI flash), ONS 08:00, CZSO 09:00, KSH 08:30, BoE 13:00, CNB 14:30, RBA 06:30, Banxico 20:00, MNB minutes 14:00 per the 27 Jul release). Values cross-checked in same-day PAP items; where the value only appears in the next-morning Santander daily, the text says so.
- Waller's taper remark: interview aired 2 Aug (US time), placed at first dated mention PAP 3 Aug 08:56 (R0804). Kaplan/Daly/Barkin (11 Aug) placed at Santander 12 Aug 08:59 (R0813). Bullard (4 Aug) folded into the Clarida fact (4 Aug 16:00, Fed speech page), labelled as reported by Santander next morning. BCB (4 Aug evening) placed at PAP 5 Aug 16:24 (R0806).
- Taliban advance: weekend items folded into Friday/Sunday facts (PAP weekend digests).

## Caveats / conflicts
- **BoE QE size**: PAP quotes the target as GBP895bn (total APF incl. GBP20bn corporate); BoE: gilt target GBP875bn (7-1), corporate GBP20bn.
- **German July inflation**: national CPI 3.8% (cpi row value), HICP 3.1% (the PAP digest headline).
- **Bund on 10 Aug**: PAP table (11 Aug) shows -0.46% unchanged, Santander says -0.48% (-2bp). Kept the table.
- **UST10 levels**: PAP intraday/close quotes differ from the Treasury CMT by 1-3bp (e.g. 29 Jul PAP 1.26% vs CMT 1.28%; 13 Aug Santander 1.31% vs CMT 1.29%). Texts give both where relevant; series use CMT.
- **MNB 1-week deposit rate**: the 27 Jul release says it rises by the same 30bp at weekly tenders, but the tender level (likely 1.05% if from 0.75%) was not verified: left out of the rate field.
- **US core PCE June 3.5%**: from BEA/Santander summary (below expectations); PAP gives only the headline.
- **CNB vote** published on the day as counts only; names (Benda for +50bp; Dedek, Michl for hold) come from the minutes released 13 Aug: not used (first dated mention in hand is Santander 16 Aug = part 2).
- **ECB pricing**: no quantitative market-pricing quote (OIS/FedWatch-type) for ECB, Fed or BoE in window PAP items apart from JPMAM's BoE remark; fed/ecb/boe_pricing lines are qualitative, sourced to the cited commentary.

## Gaps
- No Trading Economics or wire pricing (FedWatch probabilities) for 2021; taper-timing expectations are from Fed speakers and analyst quotes.
- Not filed: RBI (6 Aug hold), CBRT (12 Aug), NBS/NBR (no decision in window beyond routine), PBoC (no LPR change in window; 9 Jul RRR cut not filed as carried).
- China official NBS PMI (31 Jul) and July PPI not found in window PAP items; left out. China July activity data (16 Aug) and US retail sales (17 Aug) fall in part 2.
- UK July CPI, EZ July final HICP, FOMC minutes (18 Aug), ECB account (19 Aug), Jackson Hole (26-28 Aug) are part 2.

## Validation
build/validate.py against 2026-11 facts_global_1.json: top-level keys and order identical; row key lists and value types identical for facts, fed_pricing, cb_decisions (vote str|null), cpi (core float|null), yield_tables; dict sections keyed by the 12 R dates; ASCII only; facts/fed_pricing sorted and each inside its labelled window; every PAP slug exists in the listing and no PAP source is dated after its fact's window; carried CB/CPI rows published by 29 Jul, in-window rows inside the windows. 0 errors. Warning: "2022" appears only in point-in-time quotes (Clarida/Bullard/Daly lift-off and taper horizons, CNB 2022 forecast).
