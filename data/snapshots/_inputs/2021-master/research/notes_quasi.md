# Quasi-sovereign PLN bonds alive in 2021 (BGK/FPC and PFR): research notes

Output: `quasi_research.json` (same folder). All times are Europe/Warsaw.

## What is covered
- **FPC fixed (BGK for the COVID-19 Response Fund):** FPC0427, FPC0630, FPC0725, FPC0733, FPC1140 (all first issued in 2020), FPC0328 (new 10 Mar 2021).
- **FPC floating:** FPC0631, WIBOR 6M + 0.50%, semi-annual (12 Jun/12 Dec), first issued 10 May 2021 with settlement 12 May. It was the only PLN floating FPC line in 2021.
- **PFR (Financial Shield):** PFR0324, PFR0325, PFR0925, PFR0627, PFR0330 (tapped as PFR0330B on 3 Feb 2021), PFR0927, PF10927/PFR092027 (900m, 23 Dec 2020, LOT support), PFR0827 (15 Jan 2021), plus the EIB private placements PFR1227 (500m) and PFR0228 (up to 1bn), which are not listed on Catalyst.
- **The tickers in the brief** that do not exist as PLN FPC or PFR lines in 2020-21: FPC1125, PFR0726 and PFR0327. The probe below found no obligacje.pl pages for them, and no 2020-21 press release or ISIN mentions them. The ISIN sequences PL00005002x0..328 and PLPFR00000xx show no gaps for them.
- **Non-PLN BGK FPC issues:** EUR 500m 2031 (priced 2 Jul 2021) and EUR 500m 7y (priced 7 Oct 2021). These are listed in `events` only.
- **BGK 2021 FPC PLN sales (auction + additional + 2 placements) total about PLN 33.5bn.** That is above the original 33.2bn cap (5 Mar 2021) and below the raised 39.7bn cap (7 Oct 2021). The totals are consistent.

## Sources
1. **inwestycje.pl WordPress REST API** (`/wp-json/wp/v2/posts?search=...&after=2020-03-01&before=2022-01-01`). It republishes the ISBnews wire, plus some PAP items. This is the main source for every BGK/PFR announcement, result and NBP outright-buy result. The JSON field `date` is local Warsaw time (`date_gmt` is +1/+2h earlier). The dumps are saved in `dl/wp*/` and merged into `wp_all.json`.
   - **Basis caveat:** these timestamps are upper bounds. The original BGK/PFR release and the ISBnews wire can be minutes earlier. BGK auction results are due by 12:00 under BGK's own rules, and the ISBnews posts land at about 12:05-13:15. A few posts are batch-published late (e.g. 31 Mar 2021 at 19:06-19:13, 9 Aug 2021 at 20:25), so for those the BGK release time is earlier than shown.
2. **obligacje.pl series pages** (`/pl/obligacja/<TICKER>`) for static terms: ISIN, coupon, margin, coupon dates and maturity. I probed every FPCmmyy/PFRmmyy for yy=21..41, and those pages are saved in `dl/ob/`. The pages are current (2026), so I used them only for static terms. Their outstanding amounts are post-2021 and were not used.
3. **gpwcatalyst.pl instrument pages**, read via WebFetch, for "Data pierwszego notowania".
4. **GPW resolutions** (strefainwestorow.pl GPW feed) and **BGK ESPI timestamps** (stockwatch.pl, fxmag.pl) for Catalyst and regulated-market introductions.
5. **PAP via strefainwestorow.pl** for PFR0330B (3 Feb 2021, 12:42). **bankier.pl** headline for PF10927; bankier returns 403, so its time was not read.

## Gaps and cautions
- **bgk.pl, pfrsa.pl and nbp.pl return 403**, and web.archive.org is unreachable from this sandbox. As a result:
  - Issue letters (listy emisyjne) were not read directly.
  - The FPC0631 margin (0.50%) rests on obligacje.pl plus press text.
  - The NBP pre-operation communiques that list eligible series were not found. ISBnews covers only the monthly schedules and the results.
  - Eligibility is recorded in two ways. The first is the 8 Apr 2020 RPP/NBP communique, which says NBP buys State-Treasury-guaranteed debt (14:16). The second is the results of each outright buy, which show which FPC/PFR series NBP actually bought.
  - NBP bought FPC0328/FPC0630 at every 2021 operation from March to November except 17 Feb. It bought PFR0827 on 20 Jan 2021. No PFR purchases were seen after January 2021.
- **Not captured in the ISBnews feed:**
  - BGK's September 2021 calendar (released at the end of August).
  - The offer announcement for the 8 Sep 2021 auction.
  - The additional-sale result of 22 Sep 2021.
  - The FPC0725 reopening is signalled only by GPW resolution 870/2021 of 7 Sep 2021 (time not read) and by the 8 Sep results.
- **Settlement dates:** "stated" means taken from the BGK offer release. Others are inferred as T+2 (flagged in `settle_basis`). The 27 Sep 2021 FPC0733 placement has no stated settlement date.
- **Demand:** BGK often reports only the total demand across series. In those cases the per-series `demand_mln` is null and the total is given in `note`.
- **FPC0328 maturity:** the issue letter says 12 Mar 2028 (a Sunday). obligacje.pl lists payment on 13 Mar.
- **gpwcatalyst first-quotation dates** for FPC0328 (11 Mar) and FPC0631 (11 May) are one day before settlement. Treat them as the admission date. FPC0725's Catalyst page is gone (matured); 3 Jul 2020 comes from the ESPI "not earlier than" date.
- **PFR settlement dates** are taken as the first coupon-period start on obligacje.pl. For PFR0330B it is unknown.
- **PFR0228:** the executed size is unconfirmed (letter says "up to" 1bn). It is not listed on Catalyst.
- **PFR1227:** the ISIN is unconfirmed (probably PLPFR0000068).
- **ISBnews typos fixed** (noted per item):
  - 1 Jul 2020: the 5y line is labelled FPC0630 but is FPC0725.
  - 15 Jul 2020: "FPC0625" should be FPC0725.
  - 20 Sep 2021: "8 września" and "FPC0325" should read 22 Sep and FPC0725.
  - 6 May 2021: settlement "2 maja" should be 12 May.
- **No post-2021 information is used**, except static terms and current Catalyst first-quote fields, which are historical dates.
