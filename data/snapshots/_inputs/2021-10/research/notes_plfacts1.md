# PIT facts 30 Sep - 14 Oct 2021 (report dates 1-15 Oct, part 1) - agent pl1 notes

Output: `facts.json` (same folder). Same schema as `2026-11/research/facts_poland_1.json` (keys mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta). Month-relative key names shifted, as the November 2026 notes did: `gpwb.effective_change.stats_as_of_2021_09_27` and `gpwb.calendar_2021`.

- Builder: `scripts/build.py`. It holds all content as literals, and article times come from the downloaded PAP pages through `T(slug)`.
- Validator: `scripts/validate.py` checks:
  - top-level key order;
  - each list entry's key list against the Nov-2026 and Sep-2026 templates;
  - value types;
  - gpwb and meta keys;
  - the digest keys against the window report dates;
  - fact placement against the window map;
  - facts_per_window;
  - that nothing is published after 14 Oct 23:59.
- Result: **0 errors, 0 warnings**. Counts: 95 facts, 11 mof_ops, 4 bgk, 14 mpc, 15 data, 11 digest paragraphs.

## Windows (CEST)
| R | window |
|---|---|
| 1 Oct | 30 Sep |
| 4 Oct | 1-3 Oct |
| 5 Oct | 4 Oct |
| 6 Oct | 5 Oct |
| 7 Oct | 6 Oct |
| 8 Oct | 7 Oct |
| 11 Oct | 8-10 Oct |
| 12 Oct | 11 Oct |
| 13 Oct | 12 Oct |
| 14 Oct | 13 Oct |
| 15 Oct | 14 Oct |

## Sources and access (8 Dec 2026)

**PAP Biznes feed (strefainwestorow.pl)**
- The listing `wiadomosci?page=N`: pages 2935-2985 cover 21-24 Sep to 21 Oct 2021, at about 30 items per page (date only in the listing).
- Article pages give exact times (`<time datetime="HH:MM">`).
- The site and proxy were very unstable: tunnels kept closing ("ws_closed_mid_exchange"), with first bytes after about 40 s. Other agents were hitting the same host.
- 179 of 219 targeted items were retrieved, into `dl/art`. Parsed text is in `dl/arts.json`.
- Missing items are mainly secondary FX/FI pieces and a few opinion items.
- Skrot digests were retrieved for every day except the 13 Oct morning, 14 Oct morning and 14 Oct evening editions.

**ISBnews via inwestycje.pl**
- Fetched with a browser UA. Day archives are in `dl/isb/days`; 30 articles are in `dl/isb/art`.
- The JSON-LD `datePublished` is stamped +00:00, and +2h gives CEST. Cross-check: NBP outright result 15:35, the same time the 2021 master quasi file gives.
- Treated as an upper bound.

**Santander Codziennik (shared dl/txt plus daily_parsed.json)**
- Used for narrative and for the bond and FX closes of each C (DS1023, DS0726 and DS0432, plus EUR/PLN close and fixing).
- The daily dated D is placed in the window that contains D.

**gov.pl**
- The komunikaty-dlug list (page 33) shows no auction communiques and no WZ notices in the windows.

**Other**
- The 2021 master files were used for the plans, MoF DB rows, quasi (BGK) data, the TBSP portfolio and the floaters.
- Web search was used only to date the TK hearing and ruling, the S&P review and the EC statement.
- nbp.pl and bgk.pl were not used.

## Key findings

**30 Sep flash CPI correction (coordinator's point, verified).** The September flash CPI was published **Fri 1 Oct 10:00** (PAP 10:01), so it belongs to R 4 Oct, not 30 Sep. It came in at 5.8% y/y (+0.6% m/m) against a PAP consensus of 5.6%.

**MoF plans (30 Sep, R 1 Oct).**
- Timing: PAP 15:06/15:08; the gov.pl page is dated 30.09; the PDFs were created on 29 Sep.
- Q4 plan: no sale auctions, up to five switches.
- October plan: switches on 7 and 21 Oct, selling OK0724/PS1026/WZ1126/WZ1131/DS0432 and buying back PS0422/OK0722/WS0922. No T-bills.

**7 Oct switch: CANCELLED.**
- Offer: PAP 5 Oct 15:05 (R 6 Oct). It covered the same five sale lines and three buyback lines.
- Cancellation: first dated by PAP 7 Oct 08:08 ("Minister ... odwołuje przetarg zamiany obligacji w dniu 7 października 2021 roku"), so it falls in R 8 Oct. ISBnews ran it at 09:36, and the Santander daily of 7 Oct (08:48) also had it.
- The MoF DB has no 7 Oct rows. Flag: the MoF may have posted the notice on the evening of 6 Oct, but none was found. The strict rule puts it in R 8 Oct.
- No MoF auction was held in the windows. The only DB row is the 1 Oct OB (non-auction) issue: 400m into OK0423. PAP's title says OH0423; it was for public-media compensation.

**MPC 6 Oct (R 7 Oct).**
- Timing: PAP 15:26; the statement went up on nbp.pl at 16:00 (PAP 16:11). This was a one-day meeting.
- Rates: reference 0.50% (+40bp), lombard 1.00%, deposit 0.00%, rediscount 0.51%, discount 0.52%, effective 7 Oct.
- Required reserve ratio raised to 2.0% from 0.5%. Its effective date was given only on 11 Oct 07:00: from the maintenance period starting 30 Nov.
- Reserve remuneration stays at the reference rate (0.50% from 7 Oct; NBP 7 Oct 13:38).
- None of 20 economists surveyed by PAP expected a move.
- The statement gives no forward guidance.
- The resolution says all members voted (7 Oct 08:04). Kropiwnicki said on 11 Oct (12:31) that the decision was **unanimous**.

**Glapinski.**
- Kongres 590, 5 Oct evening (PAP 18:06-19:22): "the need to raise rates is approaching". This was the pre-meeting signal (R 6 Oct).
- Press conference, 7 Oct 15:00 (PAP 15:06-17:30; R 8 Oct):
  - the surprise was intended;
  - he deliberately gave no signal of whether this is one-off or a cycle;
  - the NBP will watch the effects for a long time;
  - CPI will be about 6% until year-end;
  - FX intervention is possible;
  - asset purchases are dormant, but the 13 Oct outright will go ahead.
- Polski Kompas gala, 12 Oct 20:20 (R 13 Oct).

**MPC members' comments:**

| Member | Date (R) | Comment |
|---|---|---|
| Hardt | 1 Oct tweet (R 4) | Signalling hike |
| Hardt | 11 Oct, Parkiet (R 12) | Rate to 1.5% |
| Ancyparowicz | 4 Oct (R 5) | |
| Ancyparowicz | 14 Oct 14:15 (R 15) | Not a cycle; hopes nothing more until Feb 2022 |
| Gatnar | 8 Oct (R 11) | |
| Gatnar | 11 Oct, Reuters (R 12) | November hike if the projection shows CPI above 3.5% |
| Kropiwnicki | 11 Oct (R 12) | |
| Lon | 11 Oct (R 12) | Possibly one-off |

Kochalski, Zubelewicz and Zyzynski: nothing found.

**September minutes.** Released 30 Sep 14:00 (R 1 Oct): motions for a 2.00% reference rate and for +15bp were both rejected. NBP 12 Oct 11:49 (R 13 Oct) announced an extra non-decision meeting on 19 Oct and the October minutes for 21 Oct.

**NBP asset purchases.**
- Schedule (30 Sep 16:10): one outright on 13 Oct; cumulative purchases 143.08bn.
- Result (13 Oct 15:35 ISBnews; PAP Skrot):

  | Line | Bought (PLN m) |
  |---|---|
  | DS1023 | 125 |
  | PS1026 | 160 |
  | DS1030 | 15 |
  | FPC0328 | 278 |
  | **Total** | **578** |

  Bids were 1,742m and the settlement value 556.4m. The offer was up to 1bn; its publication time was not established.

**Data:**

| Release | Actual | Consensus |
|---|---|---|
| PMI | 53.4 | 54.7 (PAP) |
| CPI flash | 5.8% | 5.6% |
| Unemployment (MRiPS) | 5.6% | 5.7% |
| C/A Aug (14 Oct 14:00) | -1,686m EUR | -927m |

Also: Q2 BoP revision to +372m (30 Sep); 2020 GDP revised to -2.5% (4 Oct); NBP survey of professional forecasters (11 Oct). The final September CPI is on 15 Oct, outside these windows.

**Ratings.**
- S&P, Fri 1 Oct: no new report; ratings unchanged at A-/A, stable (R 4 Oct).
- Fitch, 8 Oct, comment to PAP 17:08.
- Moody's, report of 8 Oct (PAP Skrot 10 Oct): the TK ruling is credit negative.
- No rating actions in the windows.

**Politics.**
- TK adjourned on 30 Sep (R 1 Oct).
- TK ruling 7 Oct at 17:15; EC statement that evening (R 8 Oct).
- Ruling published in the Journal of Laws on 12 Oct (R 13 Oct).
- KPO still not approved.
- Morawiecki, 6 Oct about 14:00: hopes for an "appropriate" NBP reaction; PLN rallied.

**Fiscal.**
- 2021 budget amendment: deficit 40.4bn (Senate, 8 Oct).
- 2022 budget: deficit 30.9bn, net borrowing needs 59.26bn; sent to committee on 14 Oct.
- Excise hikes planned (8 Oct).
- Budget accounts: 177bn (30 Sep) and 178.1bn (6 Oct).
- No September budget execution was published in the windows.

**BGK.**
- October calendar: 30 Sep 15:52.
- EUR 500m 7Y FPC eurobond priced on 6 Oct (PAP 18:08): MS+45bp, yield 0.432%.
- 11 Oct tender:
  - Offer: 7 Oct 15:02.
  - Sold 588m against 692m demand: FPC0725 1m, FPC0328 10m, FPC0631 411m, FPC0733 166m.
  - Additional sale 11.6m at 14:45.
- FPC cap 39.7bn. No PFR activity.

**GPWB.**
- Change effective after the 30 Sep session (R 1 Oct): PS0422 left TBSP.Index, which now has 16 bonds. The communique was dated 28 Sep and was already known.
- No official stats. Sub-index lists are empty: no sub-indices existed in 2021.
- No communique in the windows.

**WZ.** No notices. All current coupons are 0.25% (master). WIBOR 6M rose from 0.34% to 0.84% after the hike.

**Market path (Santander tables, C closes):**

| Close | DS1023 | DS0726 | DS0432 | EUR/PLN | Note |
|---|---|---|---|---|---|
| 29 Sep | 0.72 | 1.52 | 2.14 | 4.631 | |
| 1 Oct | 0.94 | 1.63 | 2.21 | 4.577 | |
| 5 Oct | 1.09 | 1.74 | 2.25 | 4.617 | |
| 6 Oct | 1.30 | 1.89 | 2.42 | 4.553 | |
| 7 Oct | 1.39 | 1.97 | 2.43 | 4.576 | |
| 11 Oct | 1.53 | 2.24 | 2.53 | 4.583 | |
| 13 Oct | 1.73 | 2.28 | 2.71 | 4.577 | Thin liquidity |
| 14 Oct | 1.65 | 2.15 | 2.55 | 4.568 | |

From 13 Oct, FRA priced about 75bp of hikes by year-end.

## Flags and gaps
- **Benchmark tickers.** The Santander text sometimes quotes a different "2L" benchmark than its table: 0.63% on 30 Sep and 1.31% on 7 Oct in the text, against DS1023 at 0.82% and 1.39% in the table. The digest uses the table tickers.
- **Strict placement.** The switch cancellation goes to R 8 Oct, the EC statement to the evening of 7 Oct, and Moody's to R 11 Oct.
- **BGK offer size.** The ISBnews additional-sale item says the 11 Oct BGK offer was "minimum 1bn", but the 7 Oct offer item says 0.5bn. 0.5bn is used.
- **OH0423 vs OK0423.** PAP calls the 1 Oct issue "OH0423"; the MoF DB and master book it as OB into OK0423.
- **ISBnews times.** These are upper bounds. Several items (Hardt tweet, MoF cash plan, Morawiecki, BGK offer, BGK result, NBP outright) have no PAP time.
- **Release slots.** The GDP 2020 revision, residential prices and PMI use the release slot or the Skrot as an upper bound.
- **PAP items not retrieved** (times would only refine): some FX/FI pieces (5 Oct pm, 11-12 Oct), Kongres 590 earlier items, the BGK investor-structure item, Danske/ING/Millennium opinions (only the Skrot used), the 13 and 14 Oct morning Skrot editions, and the 14 Oct evening Skrot.
- **MoF October Informacja** (2021 needs fully financed): first publication date not established, so it is not used as a window fact.

## Post-window (excluded)
15 Oct final CPI and core inflation; 19 Oct extra MPC meeting; 21 Oct switch offer and result; October minutes; 25 Oct BGK tender; GPWB 27/29 Oct; November plan; 29 Oct flash CPI; Moody's 29 Oct; the November MPC decision. In the Santander 15 Oct daily, only the 14 Oct closes were used.
