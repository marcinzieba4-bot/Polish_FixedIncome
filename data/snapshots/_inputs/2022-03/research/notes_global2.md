# Global PIT facts 15-30 Mar 2022 (March part 2, R 16-31 Mar): working notes (agent global2)
Windows (Warsaw publication time; CET until Sun 27 Mar 02:00, CEST after; New York = Warsaw - 5h for 14-25 Mar, so US 08:30 releases = 13:30 and FOMC 14:00 EDT = 19:00 on 16 Mar; from 28 Mar New York = Warsaw - 6h, US 08:30 = 14:30 CEST; UK = Warsaw - 1h throughout (GMT, then BST)): R0316 = 15 Mar; R0317 = 16 Mar; R0318 = 17 Mar; R0321 = 18-20 Mar; R0322 = 21 Mar; R0323 = 22 Mar; R0324 = 23 Mar; R0325 = 24 Mar; R0328 = 25-27 Mar; R0329 = 28 Mar; R0330 = 29 Mar; R0331 = 30 Mar.
Output: facts_global_2.json (88 facts, 12 fed_pricing rows, 11 cb_decisions, 3 cpi rows, 12 per-R pricing/digest/glob entries, 12 yield tables), built by scripts/build.py; scripts/validate.py.
- Schema: identical to the March part-1 file .../2022-03/research/facts_global_1.json (top-level keys and order incl. `yield_tables`, row keys/order, value types; vote str|null, core float|null; per-R dicts keyed by the 12 R dates; yield-table keys "DD.MM.YYYY close" for the 12 C dates with the same 16 fields). Row keys also equal the 2021-12 facts_global_2.json template (which has no `yield_tables`; part 1 of this month does, so it is kept). validate.py: 0 errors (keys/types, R keys, facts sorted, every fact/fed_pricing row inside its labelled window, cb/cpi rows published 15-30 Mar, ASCII only). Max fact text 351, digest 319 (<=450, starts with window dates), glob 52 (<=60, leading space).
- Deviation from part 1 (by instruction of the caller): cb_decisions and cpi contain ONLY in-window rows - no "carried (pre-window)" rows. The state going in (from part 1): Fed 0-0.25%, ECB DFR -0.50% (10 Mar), BoE 0.50%, CNB 2W repo 4.50% (3 Feb), MNB base 3.40% / 1W deposit 5.85% (10 Mar), NBR policy rate 2.50% (9 Feb; next NBR meeting 6 Apr - no NBR decision in the windows); CPI: US Feb 7.9%/6.4%, EA Feb flash 5.8%/2.7%, CZ Feb 11.1%, HU Feb 8.3%, RO Feb 8.53% (INS, published 11 Mar 2022 per secondary reports; Jan 8.35%) = Romania's latest CPI known by 30 Mar. Add carried rows downstream if the consumer needs them.
- Topics: markets 22, energy 14, geopolitics 9, Fed 7, EZ data 7, US data 6, sovereign 5, other CB 4, MNB 3, sanctions 3, UK data 3, BoE 2, ECB 2, CNB 1.

## Big picture (as sourced, no hindsight)
- 15 Mar: Brent below $100 ($98.97); ZEW -39.3; EU 4th sanctions package (incl. ban on rating services, energy investment); 7 Fed hikes priced; UST10 2.15%.
- 16 Mar: FOMC +25bp (8-1, Bullard 50bp), dots 1.9%/2.8%, QT at a coming meeting; Peskov neutrality comment and FT 15-point plan -> Stoxx +3.1%; China pledges support; Russia $117m coupon due.
- 17 Mar: BoE +25bp to 0.75% (8-1 Cunliffe hold), softer guidance -> 134bp priced falls to 123bp; EA HICP final 5.9% (core 2.7%); MNB 1W held at 5.85%; CBRT 14%; coupons paid (Reuters); S&P Russia CC at 23:47.
- 18-20 Mar: CBR 20%, BoJ hold; Biden-Xi call; best equity week since 2020; Houthi attacks, Germany-Qatar LNG.
- 21 Mar: Powell NABE: >25bp "at a meeting or meetings" -> UST10 2.32% (+18bp); Brent +6%.
- 22 Mar: MNB base +100bp to 4.40% (14:00); Goldman 50bp May/June; ~190bp priced.
- 23 Mar: UK CPI 6.2% (core 5.2%); Spring Statement; Putin gas-for-roubles demand; CNB's Mora backs +50bp to 5%.
- 24 Mar: MNB 1W +30bp to 6.15%; SNB hold, Norges +25bp (0.75%), SARB +25bp (4.25%); flash PMIs; claims 187k; NATO/G7/EU summits (CBR gold curbs); Russia CDS ~90%; 185bp Fed / 40bp ECB priced.
- 25-27 Mar: Ifo 90.8; Russia "first stage complete", Donbas focus; US-EU LNG 15bcm; UST10 2.48%; Biden Warsaw speech; Lagarde: no stagflation.
- 28 Mar: Shanghai lockdown, Brent -5%; G7 rejects rouble payments; US 5s30s inverts; Bailey (Bruegel) cautious; ECB EUR10bn swap line for NBP; ECB ~50bp priced (PAP).
- 29 Mar: Istanbul talks - Russian pledge to cut activity near Kyiv/Chernihiv, Ukraine neutrality offer -> risk-on; 2s10s briefly inverts.
- 30 Mar: scepticism (Pentagon/Kremlin); German flash CPI 7.3% (HICP 7.6%); Harker open to 50bp.

## Access (as of 11 Dec 2026)
- Reused the cut-off run's downloads: 263 PAP Biznes articles (strefainwestorow.pl, 15-31 Mar; dl/art, parsed to dl/arts.json by scripts/arttext.py; article time on page = exact Warsaw publication time), Pound Sterling Live 16686-16756 (dl/psl; JSON-LD datePublished: +00:00 = GMT until 25 Mar, +01:00 = BST from 28 Mar; Warsaw = +1h), official pages in dl/off (FOMC statement 16 Mar, SEP PDF, BoE March MPS/minutes, MNB 22 Mar press release, Powell 21 Mar speech, CNB 31 Mar release - post-window, not used). Treasury CMT CSV and EIA Brent read from global1's dl/data (values dated C only).
- PAP "Skrot wiadomosci" evening digests (18:xx) used for data/CB items without a dedicated article: their time is an upper bound; where the official release time is known (Eurostat 11:00, ONS 07:00 GMT, ZEW/Ifo, US 08:30 ET, SNB 09:30, Norges 10:00, MNB 14:00) the fact is stamped at the official time with the PAP digest as source.
- Web search (to locate/date only): BBJ (MNB 1W 5.85% hold 17 Mar; 6.15% on 24 Mar; MTI), Bankmonitor 17 Mar (5.85% confirmation), Romanian press (RO Feb CPI 8.53%), ECB/BIS (Lagarde 17 Mar speech: optionality, gradualism, flexibility), The National 28 Mar (Bailey at Bruegel). Trading Economics not used (403 per part 1). BBJ pages return 403 to curl; values from search snippets.

## Timing judgements / flags
- MNB weekly tenders 17 and 24 Mar: BBJ reports carry no time in the snippet; stamped 09:00 (tender morning), as part 1 did for 10 Mar.
- Russia's 16 Mar coupon test: FT/MinFin statements of 16 Mar; first timed source in my set is the PAP digest of 17 Mar 06:02; placed in R0317 at 18:00 assumed (flag).
- IEA OMR (3 mb/d warning): report released 16 Mar (10:00 assumed); PAP cites it 17 Mar 07:42 (flag).
- CNB vice-governor Mora (+50bp to 5%): said on 23 Mar per PAP 24 Mar 10:24; stamped 23 Mar 12:00 (time not established, flag). The CNB meeting itself is 31 Mar (after the windows); no CNB decision in window.
- Putin gas-for-roubles (23 Mar): announced at a government meeting around midday Moscow time; first timed source PAP 16:47 used as stamp (upper bound).
- Russian "first stage complete / Donbas" briefing (25 Mar): dated by PAP FX/FI 28 Mar 16:18 ("w piatek"); stamped 25 Mar 16:00 assumed (flag).
- Evans (24 Mar US time) and Harker (29 Mar) remarks: stamped at first timed PAP mention (25 Mar 08:43 -> R0328; 30 Mar 17:30 -> R0331); may have been public before the preceding 23:59.
- UST 2s10s intraday inversion on 29 Mar: first timed source PAP 30 Mar 14:38 -> R0331 (likely reported late 29 Mar; flag). 5s30s inversion on 28 Mar from PAP 14:35.
- Bailey at Bruegel 28 Mar: page date only, 15:00 assumed.
- BoJ 18 Mar: stamped PAP 08:44 (upper bound; BoJ releases around midday Tokyo). CBR 18 Mar 11:30 and CBRT 17 Mar 12:00 assumed from usual release times. SARB stamped PSL 14:36 GMT (upper bound).
- Spring Statement / OBR 7.4%: statement 12:30 GMT = 13:30 CET; PSL article 15:06 GMT.
- German March CPI 7.3%: PAP gives HICP 7.6% (6.8% exp.); the national CPI 7.3% is Destatis' headline (not in a fetched page; flag).
- Weekend digests: PAP's 20 Mar 20:27 digest is mistitled "12-13 marca" but carries 19-20 Mar news.

## Caveats / conflicts
- Fed pricing quotes measure different things (number of 25bp hikes, bp for 2022, May 50bp odds); no CME FedWatch snapshot read directly.
- ECB pricing: only two numbers (ABN AMRO ~40bp, 24 Mar; PAP "five 10bp hikes", 28 Mar) plus a BMO comment (30 Mar); other days qualitative.
- BoE pricing (PSL): 134 -> 123bp after 17 Mar; ~111 (21 Mar), 130 (22 Mar), 138 (23 Mar), ~130 (24 Mar); different articles, not a consistent series.
- PAP 24 Mar 18:07 headline says "w srode" but it is the Thursday close.
- MNB 22 Mar: PAP calls the base rate a "3-month deposit rate" (old naming); the official release (base 4.40%) is used.

## Gaps
- No NBR (Romania) decision or statement found in the windows; Romanian Feb CPI (8.53%, 11 Mar) is pre-window.
- No Czech/Hungarian/Romanian CPI prints fall in 15-30 Mar (next CZ/HU/RO prints in April).
- Spain flash March CPI (29 Mar), Japan Feb CPI (18 Mar), Canada Feb CPI (16 Mar), US housing/Philly Fed, Banxico (24 Mar) and BCB (16 Mar) not covered (no source read).
- ECB speakers beyond Lagarde (Lane, Schnabel, Villeroy, Nagel, Holzmann, Kazaks) not covered; Fed speakers Bullard (18 Mar dissent statement), Waller, Mester, Daly, Williams not covered by a timed source.
- Russian eurobond coupons after 16 Mar (21, 28, 31 Mar) not tracked; Germany gas early-warning (30 Mar) and the Scholz-Putin call of 30 Mar not in the PAP set read.
- TTF levels are intraday quotes from PAP, not settlements; Brent levels are morning/intraday PAP quotes except the 15 Mar close.
