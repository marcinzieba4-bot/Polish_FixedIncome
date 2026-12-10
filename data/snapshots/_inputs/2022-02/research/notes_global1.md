# Global PIT facts 28 Jan - 13 Feb 2022 (February part 1, seed R 31 Jan + R 1-14 Feb): working notes
Windows (Warsaw publication time, CET throughout; New York = Warsaw - 6h, US 08:30 ET = 14:30, FOMC/White House 14:00 ET = 20:00): R0131 = 28-30 Jan (seed); R0201 = 31 Jan; R0202 = 1 Feb; R0203 = 2 Feb; R0204 = 3 Feb; R0207 = 4-6 Feb; R0208 = 7 Feb; R0209 = 8 Feb; R0210 = 9 Feb; R0211 = 10 Feb; R0214 = 11-13 Feb.
Outputs: facts_global_1.json (63 facts, 12 fed_pricing rows, 11 cb_decisions, 12 cpi rows, 11 per-R pricing/digest/glob entries, 11 yield tables) built by scripts/build.py; baseline_global.json (23 items as of 30 Jan 23:59) by scripts/baseline.py; checked by scripts/validate.py. Closes: scripts/closes.py -> dl/data/closes.json.
- Schema: identical to 2021-12 facts_global_1.json (top-level keys and order, row keys/order, value types; vote str|null, core float|null). Topics as in December plus "ECB" and "CNB" (both used in the December part-2 file). yield_tables keyed "DD.MM.2022 close" by C date (28.01 ... 11.02), as in the December part-1 file.
- digest (<= 450 chars, max 378) starts with the window dates ("28-30 Jan: ", "4-6 Feb: ", "11-13 Feb: "); glob (<= 60, leading space).

## Big picture (as sourced, no hindsight)
Going in (sources dated by 30 Jan): Fed held 0-0.25% on 26 Jan (unanimous), signalled a March hike, purchases end early March; Powell 'of a mind' to hike in March, did not rule out a faster pace. OIS: probability of four 2022 hikes >100% (PSL 28 Jan); Goldman/Danske five. ECB DFR -0.50% (16 Dec: PEPP net purchases end March; APP 40/30/20bn); ~18bp of hikes priced by Dec-22 (NatWest via PSL). BoE 0.25% (16 Dec, 8-1); 25bp on 3 Feb expected, ~113bp over 12 months priced. CNB 3.75% (22 Dec, 5-2), MNB base 2.90% (25 Jan) with 1W deposit 4.30% (27 Jan tender), NBR 2.00% (10 Jan). CPI: US Dec 7.0%/5.5%, EA Dec 5.0%/2.6%, DE Dec 5.3%, UK Dec 5.4%/4.2%, CZ Dec 6.6%, HU Dec 7.4%, RO Dec 8.19%. Ukraine: >100k Russian troops at the border, US/NATO written replies (26 Jan) rejected Russia's core demands, UNSC meeting called for 31 Jan, Austin: Putin has the capability, Lavrov: no war. Brent spot $91.47 (28 Jan).
- 28-30 Jan: post-FOMC repricing; PCE core 4.9%; German Q4 GDP -0.7%; S&P +2.4% Friday; Bostic (FT, weekend): 50bp possible; Stoltenberg: no NATO combat troops for Ukraine.
- 31 Jan: German flash CPI 4.9%/HICP 5.1% (4.3% exp.); EZ Q4 GDP +0.3%; S&P's worst January since 2009; oil's best January in 30 years.
- 1 Feb: RBA ends QE; George/Daly gradual; Johnson and Morawiecki in Kyiv; ISM 57.6, JOLTS 10.9m; BoE priced to 1.35% by December (ING); TTF -11% to EUR75.5.
- 2 Feb: EZ flash HICP 5.1% (4.4% exp.), core 2.3%; ADP -301k; OPEC+ +400k b/d; Putin's first comments (1 Feb); Pentagon: ~3,000 troops to PL/DE/RO.
- 3 Feb: BoE +25bp to 0.50% 5-4 (four for 50bp), passive QT; ECB hold, Lagarde drops 'very unlikely'; CNB +75bp to 4.50% (5-2); Meta -26%, S&P -2.4%; Stoltenberg: 30k Russian troops in Belarus.
- 4-6 Feb: payrolls 467k (Dec revised to 510k), AHE 5.7%; UST2 +12bp to 1.31%; ~50bp ECB hikes priced for 2022; Putin-Xi statement; US 'false flag' claim; Sullivan: invasion could come any moment, ~70% of forces assembled.
- 7 Feb: Knot Q4 hike, Kazaks; Lagarde at EP (gradual); Macron-Putin; Biden-Scholz.
- 8 Feb: Biden: no Nord Stream 2 if Russia invades; UST10 1.96%; UniCredit ECB pricing; BoE +16bp from the vote (Barclays).
- 9 Feb: NBR +50bp to 2.50% (hawkish surprise); Pill; Villeroy; Russian landing ships into the Black Sea.
- 10 Feb: US CPI 7.5%/6.0%; Bullard 100bp by 1 July; 50bp March fully priced (FedWatch ~95%); UST2 1.61%, UST10 2.03%; Lane pushback; Russia-Belarus drills start.
- 11-13 Feb: HU CPI 7.9%/core 7.4%; DE CPI final 4.9%; UK Q4 GDP +1.0%; 175bp of Fed hikes priced (PAP); Lagarde RND; Biden (NBC) and Sullivan (White House 14:00 ET = 20:00 Warsaw): invasion could begin any time, Americans to leave within 24-48h; S&P -1.9%, UST10 1.92%; weekend Biden-Putin call, embassies/KLM.

## Access (as of 10 Dec 2026)
- **Trading Economics** news pages now return HTTP 403 to plain curl (the December 2021 method); NOT used. No workaround attempted.
- **PAP Biznes via strefainwestorow.pl**: listing pages p2750-p2817 read from agent plfacts1's folder (read-only; parsed by scripts/silist.py -> dl/si_index.json, dl/si_list.txt). 172 selected articles 28 Jan-13 Feb fetched sequentially (scripts/sifetch.sh; files already fetched by plfacts1 were copied from its dl/si/art) -> dl/si/art, parsed by scripts/siparse.py -> dl/si_art.json. Times = article time on the page (exact). Used: DZIEN NA RYNKACH (Wall St ~22:10, Europe ~18:10, intraday), Skrot wiadomosci (evening ~18:15-19:00 and 06:0x repeats; weekend 20:0x), TYDZIEN NA RYNKACH, oil items.
- **Pound Sterling Live** IDs 16420-16566 (14 Jan-15 Feb 2022; dl/psl, index dl/psl_idx.json via scripts/pslidx.py): JSON-LD datePublished in UTC (+00:00; GMT in Jan-Feb) -> +1h. Main numeric source for ECB/BoE pricing. Items with a later dateModified used: 16477 (updated 27 Jan 10:08 GMT, pre-window), 16485 (31 Jan 14:32 GMT, same day), 16509, 16515, 16522 (updated 8 Feb 09:52 GMT - its '40bp on a 1-year view' quote is NOT used), 16541 (same day), 16555 (updated 17 Feb - only Bullard background, not used for numbers).
- **Official**: Fed 26 Jan statement; ECB 16 Dec and 3 Feb press releases, 3 Feb press conference transcript, 7 Feb EP hearing page (via search); BoE Dec 2021 and Feb 2022 summaries/minutes; CNB 3 Feb press release (date 3.2.2022, time not shown) and minutes (vote 5-2); CNB 22 Dec via search (press release 00013, vote 5-2); MNB 25 Jan press release; KSH Dec/Jan first releases; CZSO Dec/Jan pages; Destatis PE22_025 (19 Jan), PE22_042 (31 Jan, via search), PE22_057 (11 Feb, via search); White House 11 Feb briefing transcript (2:00 P.M. EST); BNR 9 Feb / 10 Jan pages (content not extractable by curl; figures from search snippets of the BNR text and PAP).
- **Data for closes** (read only for values dated C): US Treasury daily par yield CSV 2022; Bundesbank BBSIS Svensson 2Y/10Y (api.statistiken.bundesbank.de, redirect to /rest/data); BoE IADB IUDSNZC/IUDMNZC; MoF Japan jgbcme_all.csv; ECB eurofxref-hist; EIA RBRTEd.xls.
- Blocked/unusable: tradingeconomics.com (403), bls.gov (403 bot block), bbj.hu (403 to curl; one article read with a fetch tool), apnews (403), bankier.pl (403), cnbc (403), guardian content API (401). romania-insider (429).

## Timing judgements / flags
- Official release times used: Eurostat 11:00, Destatis 08:00 (final)/14:00 (flash), US 14:30 (CPI, payrolls, PCE), ISM 16:00, KSH 08:30, CZSO 09:00, ECB 13:45 (press conference 14:30), BoE 13:00, FOMC 20:00 (19:00 for the 16 Mar meeting after US DST), RBA 04:30.
- **CNB 3 Feb (not 2 Feb as in the brief)**: the decision was taken on Thu 3 Feb (press release dated 3.2.2022; press conference 15:45). Release time 14:30 assumed (as in December). 
- **NBR 9 Feb**: time = PAP Skrot 18:15 (upper bound); BNR release hour not verified. NBR 10 Jan carried with 12:00 as a placeholder hour (date verified, hour not).
- **Bostic FT interview**: FT published over the weekend (US Saturday night; CNBC 30 Jan); placed at 30 Jan 12:00 (hour not established) in the seed window; PAP repeated it 31 Jan 06:33 (calling it 'Friday').
- **Fed speakers 31 Jan (George, Daly)**: first in window sources PAP 1 Feb 08:42/11:32 -> R0202. Mester/Bostic (9 Feb) first PAP 10 Feb 08:38 -> R0211.
- **US 'false flag' claim (Kirby, 3 Feb US afternoon)**: first in window sources PAP Skrot 4 Feb 18:14 -> R0207 (it probably broke on 3 Feb evening Warsaw; conservative placement).
- **Psaki/Belarus, Putin's 1 Feb remarks, Blinken-Lavrov call, Johnson-Putin call**: items that appear only in the 06:0x morning Skrot are dated by that Skrot (upper bound).
- **Bullard (10 Feb) + FedWatch ~95% for 50bp in March**: Reuters/Yahoo pages carry the date only (10 Feb); placed at 10 Feb 19:00 (Bullard's Bloomberg interview came during the US session; equities fell in the afternoon). If a strict upper bound is needed, the first timed source is PAP 11 Feb 11:30 (R0214). This is the only CME FedWatch figure used; it is dated in-window by date only.
- **Lagarde EP hearing 7 Feb**: ECB page dated 7 Feb; 16:45 assumed (afternoon ECON slot); the 'no need for large tightening' wording comes from Reuters copy (CGTN 8 Feb), the 'gradual' line from PAP 8 Feb 09:44/18:13.
- **11 Feb Ukraine warnings**: Blinken (Melbourne, 11 Feb) and Biden NBC interview (aired 10 Feb US evening) first in PAP Skrot 11 Feb 18:38; Sullivan at the White House briefing 14:00 ET = 20:00 Warsaw (transcript); US stocks were still flat at 17:08 (PAP) and fell into the close (PAP 22:25). Reports (PBS/CNN/Bloomberg) of a possible attack next week are cited as reports, per PAP 22:25.
- MNB 1W deposit: 4.30% set at the 27 Jan tender (BBJ 27 Jan 15:20); no dated in-window notice of the 3 and 10 Feb tenders was retrieved (not filed as cb rows).
- JP closes: 11 Feb Tokyo holiday -> JP2/JP10 null in the 11.02 table.

## Caveats / conflicts
- ECB pricing measures differ: '~50bp of 2022 hikes' (PAP/PSL, 4-10 Feb), '10bp priced for June' (Pictet, 4 Feb), 'four 10bp hikes' (ABN AMRO, 11 Feb), 'first 25bp fully priced only by September' (UniCredit, 8 Feb). All recorded with their sources.
- Fed pricing before 10 Feb is mostly qualitative (PAP/PSL); the 7 Feb OIS spread (+130bp by end-2022) is a strategist quote.
- BoE '1.75% by November' (PSL 7 Feb) and 'four hikes' (TD, 1 Feb) are in GBP articles and refer to the BoE.
- Yield tables are not PAP tables: DE = Bundesbank Svensson fit (e.g. 4 Feb 0.09% vs PAP benchmark ~0.19-0.21% intraday; 11 Feb 0.22% vs PAP 0.30%); UK10 = BoE zero-coupon (UK2 null, UK5 in `use`), US = Treasury CMT, JP = MoF. FR/IT/ES/CZ/HU null (PAP 'Rentownosci obligacji wybranych panstw' tables exist for every weekday and can fill them - curves agents).
- Brent: facts quote PAP futures; EIA spot used for closes (e.g. 4 Feb spot $96.86 vs ICE April ~$93.5).

## Gaps
- No TE coverage (403): fewer timed items for 'other CB' (BoC, BCB, CBR 11 Feb hike not filed), EZ secondary data, UNSC 31 Jan session itself (only the scheduling).
- CPI not filed: CZ January (CZSO 14 Feb, global2 window), RO January (mid-Feb), UK January (16 Feb), US PCE beyond Dec; HU December core not retrieved.
- No TTF level for 28 Jan; one TTF quote (1 Feb, EUR75.50, -11%).
- NBR release hours (10 Jan, 9 Feb) not verified.

## Validation
scripts/validate.py against 2021-12 facts_global_1.json and baseline_global.json: top-level keys and order identical; row keys/order/types identical for facts, fed_pricing, cb_decisions (vote str|null), cpi (core float|null), yield_tables (JP2/JP10 null on 11.02); dict sections keyed by the 11 R dates; ASCII only; facts sorted; every fact/FP published inside its labelled window; every R has facts and a fed_pricing row; digest prefix/length, glob length; no cb/cpi row published after 13 Feb; baseline items published by 30 Jan 23:59 (closes excepted). 0 errors, 0 warnings. Max fact text 445, fed_pricing 165, digest 378.
