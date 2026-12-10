# Quasi-sovereign bonds in H1 2022 (BGK FPC, PFR, new BGK funds): research notes

Output: `../quasi_master.json`. It extends `_inputs/2021-master/quasi_master.json` and keeps all of its 2021 content (see the outstanding-path correction below). All times are Europe/Warsaw: CET until 27 Mar 2022 02:00, CEST after that.

## H1 2022 findings (Dec 2021 - 30 Jun 2022)
- **One BGK FPC sale.** Auction on 18 May 2022, with settlement on 20 May (T+2, inferred). This was the only issue, tap or placement of any FPC or PFR line in the period.

  | Line | Auction (m) | Additional sale (m) |
  |---|---|---|
  | FPC0328 | 517 | 23.15 |
  | FPC0631 | 711.5 | 32 |
  | FPC0733 | 2 | none |
  | FPC1140 | 28 | 1 |

  - Auction total 1,258.5m against demand of 1,464.3m. Additional sale total 56.15m.
  - Publication times: offer 16 May 15:09 (PAP via strefainwestorow at 18:19), result 18 May 12:24, additional-sale result 14:44. All ISBnews via inwestycje.pl.
  - DM NWAI totals (FPC0328 540.15, FPC1140 29) agree with the sum of auction and additional sale.
- **Cancelled optional auctions:** 15 Dec 2021 (13 Dec 15:25), 27 Apr 2022 (25 Apr 15:40) and 15 Jun 2022 (13 Jun 15:22). For March 2022, "no auctions planned" (28 Feb 15:15).
- **Monthly calendars found:**
  - April: 31 Mar 15:17.
  - May: 29 Apr 15:14.
  - June: 31 May 15:15.
  - July: 30 Jun 15:48. It lists 5 Jul and an optional 20 Jul auction.
- **No new PLN FPC or PFR line in H1 2022.** There was also no PFR issue or tap, no buyback, no redemption and no Catalyst listing change. The first maturities are PFR0324 (Mar 2024) and FPC0725 (Jul 2025).
- **Fundusz Pomocy (Ukraine aid fund at BGK).** It was created by the act of 12 Mar 2022, Dz.U. 2022 poz. 583 (President's signature reported by ISBnews on 14 Mar at 10:53). Polskie Radio reported on 10 Mar at 16:42 that BGK could issue bonds at home and abroad.
  - The only H1 2022 bond is a EUR 100m placement under issue letter FPU 1/2022, dated 28 Apr 2022. It matures on 5 May 2027, was priced at 995.50, and was placed abroad via NRW.Bank (terms from a search snippet; bgk.pl returns 403).
  - The MF guarantee report as of 30 Jun 2022 confirms it: one foreign Fundusz Pomocy guarantee in Q2 2022, of PLN 656.81m. That report was published after the window.
  - **No dated public mention of this bond inside the window was found.** It is listed in `other_guaranteed_bgk_bonds_h1_2022` and must not appear in reports.
  - There were no PLN Fundusz Pomocy bonds. The EIB solidarity-package tranches came in October 2022 and later, so they are outside the window.
- **FWSZ (armed forces fund at BGK).** It was created by the homeland defence act, with the signature reported on 18 Mar at 14:08. Its 2022 plan is PLN 20bn (reported 22 Jun at 17:26). No FWSZ bonds were issued in H1 2022.
- **NBP.** Purchases have been suspended since 9 Dec 2021, and no purchase was announced or held from January to June 2022. DM NWAI (21 Jun 2022, page date only) gives NBP holdings of 42.0bn of BGK COVID bonds and 19.8bn of PFR bonds.
- **Cross-check from DM NWAI.** BGK COVID bond debt was 134.4bn and PFR's was 73.9bn. Our PLN FPC total is 129.96bn; adding the EUR 1bn of FPC eurobonds (about 4.6bn PLN) gives about 134.5bn. Our PFR total is 72.9bn, so about 1bn is unexplained (possibly a different PFR0228/PFR1227 treatment or accrued items). **Open gap.**
- **MF guarantee report Q2 2022.** It shows four domestic FPC guarantees in Q2 totalling 1,682.4m (principal plus interest), consistent with the four series sold on 18 May.

## Correction to the 2021 master
In the 2021 master, `outstanding_path.cum_bn` summed only the auction or placement sizes. It left out the same-day additional sales: PLN 6.40bn across the FPC lines in 2020-21, for example FPC0630 +1.72bn and FPC0725 +1.99bn.

The 2022 file rebuilds every path so that each additional sale is its own entry, with its own publication time (`kind` field). The old paths are kept verbatim under `outstanding_path_2021_master_auction_only`.

The 134.4bn cross-check above supports including the additional sales: the auction-only total would be 123.5bn. 2021 reports built from the old paths understate FPC outstanding.

## Sources
1. **inwestycje.pl WP REST API.** This is ISBnews, searched for BGK, Przeciwcovid, Funduszu Pomocy, PFR, obligacji, skup obligacji, FWSZ and other terms, for 25 Nov 2021 - 5 Jul 2022. The dumps are in the scratchpad at `dl/quasi22/`. Times are post times, which are upper bounds.
2. **strefainwestorow.pl** (PAP Biznes), for the 16 May offer, which it carries at 18:19.
3. **obligacje.pl:** the FPC0631 coupon schedule and the DM NWAI May-2022 report.
4. **gov.pl MF guarantee reports** as of 30 Jun 2022 and 31 Dec 2022. These are used only to cross-check and date issues; they were not published in the window.
5. **polskieradio24.pl**, 10 Mar 2022 at 16:42.

## Gaps and cautions
- **January and February 2022 BGK FPC calendars** (expected around 30 Dec 2021 and 31 Jan 2022) are not in the ISBnews feed and were not found elsewhere. No January or February auction result exists in any source, and the Q2 guarantee report together with the 2022 totals are consistent with no Q1 sales.
- **18 May 2022 auction details:**
  - Clearing prices and yields were not found. The BGK result communique is on bgk.pl (403), and PAP Biznes and stooq are not reachable.
  - Settlement on 20 May is inferred as T+2.
  - Per-series demand is unknown.
- **FPC0631 coupon rates** for the periods from 12 Dec 2021 and 12 Jun 2022 are not in our sources (the fixing rule is in list emisyjny 2/2021, which was not read). The periods are recorded with `rate_pct: null`.
- **The ISBnews 18 May texts contain misprints**: "1,46 mln zł", "1 464 300 mln", "156,150" and "FPCO733". They were corrected in the notes.
- **The Fundusz Pomocy EUR bond's coupon, ISIN and issue date** were not read.
- **bgk.pl, pfrsa.pl and nbp.pl** are still blocked (403), and web.archive.org is unreachable.
