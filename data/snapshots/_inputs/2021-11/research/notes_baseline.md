# notes_baseline: what was known at I = Thu 28 Oct 2021 23:59 Warsaw (seed R = 29 Oct 2021, C = 28 Oct)

Output: `baseline.json`. It has 8 sections (policy, nbp_purchases, macro, fiscal, ratings, supply, core, market). Each section has a `summary` and dated `items` ({item, value, published, basis, src}, plus optional flag/also/master). The file also has `base_facts_draft`, a draft of `base.facts` whose keys were checked against 2026-10-30/facts.json: the policy, macro, calendar, core_policy, core_cpi, core_policy_note and core_text key sets all match. The draft has 100 dated items.

## Sources and access
- **Main source: inwestycje.pl WordPress REST API.** It republishes the ISBnews wire and some PAP items.
  - `/wp-json/wp/v2/posts?after=2021-08-25&before=2021-10-29&per_page=100&_fields=id,date,title,link,excerpt` returned 2,882 posts in 29 pages. Full texts came from `/posts/<id>`.
  - `date` is Warsaw local time. It is an upper bound for the original release (GUS 10:00, NBP 14:00 and so on).
  - Dumps are in `dl/wp/`, `dl/posts/` and `dl/wp_idx.json`. Scripts are in `scripts/`.
- **api.nbp.pl table A** (EUR, USD, CHF fixings 30 Sep-28 Oct): reachable.
- **BondSpot fixing** for 28 Oct: from SP/raw/bondspot_20211028.json and the master fixing history.
- **Deutsche Bank Polska Poland Daily of 28 Oct** (PDF CreationDate 2021-10-28 09:28 UTC): within I.
- **PKO BP Dziennik of 29 Oct** (CreationDate 2021-10-29 05:41 UTC = 07:41 Warsaw, so after I). Used only for the Datastream closes dated 28 Oct: PL2Y 1.93, PL5Y 2.37, PL10Y 2.90, EUR/PLN 4.6220.
- **Parkiet, 19 Oct 05:20**: WIBOR-futures pricing.
- **Official CB pages**: ECB, Fed, BoE, CNB, MNB, BNR. Located by web search; outcome dates cross-checked.
- **nbp.pl was not used** (blocked, per earlier sessions). NBP decisions are taken from ISBnews/PAP republications.

## Corrections to the brief / master (important)
1. **The 7 Oct switch was CANCELLED** ("Minister finansow ... odwoluje przetarg zamiany obligacji w dniu 7 pazdziernika 2021"; ISBnews 7 Oct 09:36). There are no 7 Oct results, which matches mof_operations_master.json. The 21 Oct switch matches the master exactly: sold 4,242.274m against 3,947.164m bought back.
2. **CNB**: the hike was on **30 Sep** (+75bp to 1.50%, 5-2 vote, effective 1 Oct), not 29 Sep. The next meeting is **Thu 4 Nov**, not 3 Nov; master calendar_2021.json also has 4 Nov.
3. **NBR**: hiked +25bp to 1.50% on 5 Oct (effective 6 Oct). The next board meeting is **9 Nov**, not 8 Nov.
4. **6 Oct NBP hike**: confirmed. Reference rate +40bp to 0.50%, lombard +50bp to 1.00%, deposit 0.00%, rediscount 0.51%, discount 0.52%, effective 7 Oct.
   - The reserve ratio goes from 0.5% to 2.0%. It is stated in the 21 Oct minutes and applies from the 30 Nov maintenance period. I did not verify whether the 6 Oct statement itself mentioned it.
5. **The November NBP outright schedule (one op, 17 Nov) was published 29 Oct**, so it is out of I. The **Moody's 29 Oct outcome** is also out; only the date was known at I.
6. **Anti-inflation shield**: no announcement found by I. The first reports are about 3 Nov ("rzad pracuje") and the presentation on 25 Nov.

## Gaps and flags
- **October MPC voting record**: not published by I (NBP publishes it with a lag), so not included.
- **No PAP/Parkiet pre-November-MPC survey dated ≤ 28 Oct was found.** The Parkiet survey is dated 3 Nov. Expectations come from BNP (18 Oct), Goldman (18 Oct), ING (26 Oct) and the MPC members' remarks.
- **FRA levels at C** are not in this file. They belong to the fixings agent (Santander Codziennik at erste.pl). The only FRA quote here is mBank's FRA 12x15 at 2.12% on 7 Oct 10:33.
- **MNB one-week deposit tender rate** for 21/28 Oct: believed to be 1.80%, not verified.
- **RO CPI** (Sep 6.3%), **CZ/HU CPI release dates** (11 Oct / 8 Oct) and **US core 4.0%**: not re-read in dated sources.
- **Powell's 22 Oct "time to taper" quote and BoE pricing after Bailey (17 Oct)**: no dated source fetched. Kept qualitative.
- **S&P local-currency rating (A)**: recalled, not re-read. Scope/DBRS not researched. No big-three Polish sovereign dates in Nov-Dec 2021 were found.
- **Polish Deal**: the Senate stage was ongoing at I (committee item of 21 Oct). The Sejm passage on 1 Oct and the Senate vote date were not re-read.
- **GUS November 2021 release dates** are approximate (~15/16/19-23 Nov). They need checking against the GUS calendar.
- **MoF Informacja (Oct)** saying 2021 needs were "fully financed": its first-publication date is not established (the PDF was re-generated on 19 Nov). I used the dated ISBnews item of 30 Sep 15:33 (Skuza: 2022 prefinancing about 6%, reserve about 177bn).
- **10Y benchmark**: DS0432 was not on the 2021 BondSpot fixing, so the fixing-based "10Y" is DS1030 at 2.73%. The Datastream PL10Y is 2.90%.
- **TBSP index value**: the raw bondspot file shows 2263.31, a constant placeholder. Not used.
