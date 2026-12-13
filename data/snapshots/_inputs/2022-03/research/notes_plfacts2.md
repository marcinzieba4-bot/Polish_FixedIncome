# PIT facts 15-30 Mar 2022 (report dates 16-31 Mar 2022) - working notes (agent plfacts2)

Output: `facts_poland_2.json` in the schema of `_inputs/2021-12/research/facts_poland_2.json` (keys mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta). Month-relative keys renamed dec->mar / nov->feb: `changes_vs_feb`, `feb_official_stats`, `feb_reference`; unit_changes `{feb, mar, diff}`.
Builder: `scripts/build.py` (+ `common.py` windows/sources/time bases, `gpwb_parse.py` TBSP PDF parser). `scripts/validate.py` vs the template (key sets, order, value types; data-keyed maps checked by value type; mof_ops matched by shape against the 2021-12 part-1/part-2 entries): **0 errors, 26 warnings**, all expected:
- 16 x `data.consensus` null where no consensus exists;
- `mof_ops[0]` type `sale` is a new shape (the 2021-12 files had only a switch): it follows the part-1 switch shape minus the buyback keys (`series_bought_back_offered`, `total_bought_back_mn`, `total_tendered_for_buyback_mn`, `net_new_supply_mn`, `lines_bought_back`, `zg_rows_note`) plus `outstanding_after_auction_mn`; `min_price` filled (uniform price = avg), `avg_yield` null for WZ floaters, `additional_sale.offer_mn` null (no fixed offer);
- `gpwb.pdf_metadata.etag` is a string (header captured this time).
Negative test (wrong type, missing key, extra key, wrong nested type) -> 4 errors caught.
Reconciliation asserts in build.py (GPWB units vs MoF operations): pass.
Facts: 89. Windows: R16=15 Mar, R17=16, R18=17, R21=18-20, R22=21, R23=22, R24=23, R25=24, R28=25-27, R29=28, R30=29, R31=30 Mar.

## Sources and access (10 Dec 2026)
- **PAP Biznes via strefainwestorow.pl**: listing `https://strefainwestorow.pl/wiadomosci?page=N`; p2702 = 14/15 Mar, p2700 = 15 Mar, p2691 = 18-21 Mar, p2678 = 25-28 Mar, p2670 = 30/31 Mar (~2.5 pages/day, 30 items/page). 956 slugs 15-30 Mar; 288 articles fetched (dl/art, work/arts.json via scripts/art2txt.py); article pages carry `<time datetime>` date + HH:MM (exact). Feed is partial (~60-75 items/day). Fetch rate was slow with proxy resets (getart.sh, sequential, retries).
  - FX/FI tables in 2022 use **PS0424 (2Y), PS0527 (5Y), DS0432 (10Y)** + EUR/USD/CHF-PLN, EUR/USD (not DS1023/PS1026 as in 2021).
  - MoF auction attachments are PAP `zalaczniki` PDFs: `41986841_2022.03.24_t_bond_auction_offer.pdf` (CreationDate 22 Mar 12:06 UTC) and `42010075_2022.03.24_t_bond_auction_results.pdf` (24 Mar 10:16 UTC) - dl/mof.
- **ISBnews via inwestycje.pl** WordPress REST API `https://inwestycje.pl/wp-json/wp/v2/posts?after=2022-03-14T18:00:00&before=2022-03-31T08:00:00&per_page=100&page=N&_fields=id,date,date_gmt,link,title,content,categories`: 734 posts (no weekend posts), work/wp.json. **Time zone**: the REST `date` field IS Warsaw local time (verified: GUS CPI 10:00 -> `date` 10:15:24, `date_gmt` 09:15:24; offset 1h for 560 posts to 26 Mar, 2h for 174 posts from 28 Mar). The 2021-12 plfacts2 note ("datePublished is UTC, +1h") refers to the page-level schema `datePublished`, which is UTC; plfacts1 (2021-12) used the REST `date` correctly. Both are consistent - just don't add an hour to the REST `date`.
- **Santander Bank Polska daily (Codziennik), archived at erste.pl**: ids 164061 (15 Mar) ... 164100 (30 Mar), copied from SP/agent_mar_curves2/dl/erste (curves2 downloads); CreationDate 06:39-07:43 UTC (08:12-09:03 local) = upper bound. 164101 (31 Mar) and 164116 (1 Apr) are post-window, not used. Page 3 calendar columns: market / Santander / actual / previous (actual column fills in later issues - used only for consensus).
- **GPW Benchmark**: listing `komunikaty-i-uchwaly-gpw?ph_main1_offset=N` (offset 530 = cmn_id 1772 of 29.03.2022; 540 = 1742 of 24.02.2022) with browser UA + Accept-Language pl-PL + cookie jar + Referer; PDFs `Portfel_TBSP.Index_2022_03_29.pdf` (Last-Modified 29 Mar 15:32:00 GMT) and `..._2022_02_24.pdf` (24 Feb 17:04:22 GMT) in dl/gpwb.
- **gov.pl**: April 2022 plan page dated 31.03.2022 (post-window); March plan page 28.02.2022; WZ Jan/Jul notice of 20.01.2022 (3.21%).
- 2021-master (read only): floaters_master.json (May/Nov WZ coupon 2.02%), quasi_master.json, notes_index.md (fetch tips).
- plfacts1's `baseline_poland.json` read for context only (rates in force before March; ratings calendar).

## Key findings
- **MoF**: one sale auction in the windows, **24 Mar** - offer PAP 22 Mar 15:02 (R23; range narrowed to 3-5bn from 3-7bn); result PAP 24 Mar 11:32 (R25): 3,012.027m sold / 4,001.827m demand - OK0724 56m @88.00 (5.643%), PS0527 1,065.18m @92.00 (5.571%), WZ1127 648m @96.10, WZ1131 231.347m @93.95, DS0432 1,011.5m @73.31 (5.219%); additional sale 16.6m (ISBnews 15:35); ~57% of 2022 gross needs financed (PAP 24 Mar). Non-market issues: 22 Mar 1,995m to public media (R23), 29 Mar 4,916.36m to the Reprivatisation Fund (R30). FX accounts EUR 4.05bn end-Feb (15 Mar). ST debt ~1,144.8bn end-Feb (21 Mar). Budget surplus ~11.2bn after Feb (Skuza 22 Mar). April retail rates +50bp (25 Mar).
- **April plan / Q2 plan: not published by 30 Mar** (PAP 28 Mar: due Thursday 31 Mar; gov.pl page 31.03).
- **No new series** (WZ1127 first sold at the 11 Mar switch, part 1).
- **GPWB**: communique 29 Mar (Last-Modified 17:32 CEST -> R30), effective after 31 Mar: **PS0527 enters** (16 bonds); DS0432 +3,619,286, PS0123 -67,052 units - reconciles exactly with MoF operations (incl. the 29 Mar Reprivatisation issue already inside the "as of 28 Mar" holdings - flagged).
- **Data vs consensus**: Feb CPI 8.5 (PAP 8.1; first print - no Feb flash; Jan revised 9.4); core 6.7 (6.5); C/A Jan -64m (PAP -878.5m); industry 17.6 (15.5); wages 11.7 (9.9); employment 2.2 (2.2); PPI 15.9 (15.2); retail 8.1 (8.1); construction 21.2 (20.9); M3 8.0 (7.9); unemployment 5.5; BWUK -39.0 record low; ESI 97.3.
- **MPC/NBP**: Sura (15 Mar, balanced), Kotecki (16 and 21 Mar, hawkish: April hike certain), Janczyk (18 Mar, dovish), Kochalski (via Santander 23 and 29 Mar: room for more hikes). Tyrowicz is a Senate nominee, not a member. March minutes not published in the windows; next meeting 6 Apr. NBP: NBU USD 1bn swap (21 Mar), UAH exchange (22 Mar), ECB EUR 10bn precautionary swap line + KSF-M (28 Mar).
- **War measures**: Homeland Defence Act (Senate 17 Mar, signed 18 Mar; defence >=3% GDP 2023; BGK Armed Forces Support Fund fed i.a. by Treasury securities/bonds) - no FWSZ bond plans announced; Ukraine special act amendments; anti-Putin shield part 1 (18 Mar); constitutional proposal to exclude defence from the debt limit (21 Mar); PIT reform (24 Mar; 6.8bn/23.8bn); exit from Russian energy (26-30 Mar).
- **Ratings**: no action; Fitch GEO (22 Mar), S&P EMEA outlook GDP 3.6% (29 Mar); S&P review scheduled 1 Apr (post-window).
- **Market path (PAP FX/FI afternoon tables; PS0424 / PS0527 / DS0432, EUR/PLN)**:

  | C | time | EUR/PLN | PS0424 | PS0527 | DS0432 |
  |---|---|---|---|---|---|
  | 15 Mar | 16:19 | 4.7152 | 5.32 | 5.30 | 4.88 |
  | 16 Mar | 16:27 | 4.6864 | 5.162 | 5.07 | 4.72 |
  | 17 Mar | 16:12 | 4.6864 | 5.138 | 5.04 | 4.69 |
  | 18 Mar | 16:07 | 4.7097 | 5.13 | 5.03 | 4.68 |
  | 21 Mar | 16:18 | 4.6984 | 5.303 | 5.23 | 4.86 |
  | 22 Mar | 16:29 | 4.6820 | 5.480 | 5.43 | 5.04 |
  | 23 Mar | 16:22 | 4.7140 | 5.40 | 5.48 | 5.11 |
  | 24 Mar | 16:54 | 4.7399 | 5.67 | 5.73 | 5.37 |
  | 25 Mar | 16:08 | 4.7201 | 5.663 | 5.75 | 5.38 |
  | 28 Mar | 16:18 | 4.709 | 5.786 | 5.89 | 5.49 |
  | 29 Mar | 16:40 | 4.6551 | 5.522 | 5.59 | 5.20 |
  | 30 Mar | 16:38 | 4.6525 | 5.510 | 5.59 | 5.18 |

  Intraday PAP quotes, not official closes (curves agents own closes).

## Flags
- **PAP 24 Mar results article**: its inline HTML table shows February's yields/prices (3.809%, 4.047%, 4.005%; 983/971) - a copy error; MoF results PDF used.
- **Santander 22 Mar** calls the auction "piątkowy" (Friday); the auction was Thursday 24 Mar (offer PDF).
- **GPWB holdings 'as of 28 Mar'** include the Reprivatisation Fund issue first reported 29 Mar 12:30.
- **Consensus mix**: PAP (data articles / FX-FI pieces differ, e.g. industry 15.5 vs 15.8), ISBnews, Santander 'RYNEK' column; C/A consensus -878.5m (PAP) vs -1,600m (ISBnews).
- Kochalski's remarks first dated by Santander (23 Mar 08:22, 29 Mar 08:39); Janczyk's by PAP FX/FI 18 Mar 09:57 (Bloomberg interview time unknown).
- Weekend PAP Skrot of 19-20 Mar is mislabelled "12-13 marca" on strefainwestorow (content = 19-20 Mar).
- February CPI: no flash estimate was published (basket change); 15 Mar is the first print.

## Not used / outside the windows
- 31 Mar+: April/Q2 MoF plans, Santander 31 Mar / 1 Apr, March CPI flash, PMI and S&P review (1 Apr), MPC 6 Apr, March minutes; GPWB communiques of Apr-Jun 2022 (seen while locating cmn_id 1772).
- Part 1/baseline: March plan (28 Feb), 24 Feb auction, 1 Mar PKP PLK issue, 11 Mar switch (used only for the GPWB reconciliation), 8 Mar MPC decision and 9 Mar conference, NBP FX interventions of early March, JCR affirmation (14 Mar), Fitch 18 Feb affirmation.

## Gaps
- strefainwestorow feed partial; original Kochalski interviews not located; no PAP headline for the 24 Mar additional sale (ISBnews); PAP time of the "57% financed" statement not captured (Skrot 18:37 upper bound).
- No BGK bond-issuance plan for the Armed Forces Support Fund or Aid Fund found by 30 Mar.
- BIEC WRP (29 Mar) time = Skrot upper bound; EC ESI time = EC 11:00 slot.
- 2022-master not available in this checkout; MoF operations taken from dated news and MoF PDFs (all first dated in-window).
