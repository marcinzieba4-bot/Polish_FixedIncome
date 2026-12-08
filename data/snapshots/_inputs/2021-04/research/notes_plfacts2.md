# PIT facts 15-29 Apr 2021 (report dates R 16-30 Apr 2021) - working notes (agent pl2, session M04)

Output: `facts_poland_2.json`. It uses the schema of `2026-11/research/facts_poland_2.json` with these keys: mof_ops, new_series, bgk, facts, gpwb, wz_coupons, digest, mpc, data, meta, plus the new key `nbp_purchases`. Month-relative keys are renamed oct->mar and nov->apr (changes_vs_mar, mar_official_stats, mar_reference; unit_changes {mar, apr, diff}).

Builder: `scripts/build.py`, with `facts_data.py` (the facts list) and `common.py` (windows, URLs, Skrot times).
- Helpers: `pg.sh` (listing page probe), `listparse.py`, `fetch_art.sh`, `art2txt.py`, `skfocus.py` (keeps only the Polish/economic sections of the Skrot digests).
- Validator: `scripts/validate.py` (compares against the 2026-11 template). Result: **0 errors, 43 warnings**:
  - nulls where 2021 has no data: GPWB weights, official statistics and PDF metadata not in the master; MoF non-competitive splits and min prices; floater yields;
  - plus the extra top-level key `nbp_purchases`.
  - A negative test (deleted key, wrong type) is caught.

Windows: R16 = 15 Apr; R19 = 16-18 Apr; R20 = 19; R21 = 20; R22 = 21; R23 = 22; R26 = 23-25; R27 = 26; R28 = 27; R29 = 28; R30 = 29 Apr. 84 facts (6-10 per window).

Timestamps (CEST):
- PAP articles on strefainwestorow.pl: exact.
- PAP Skrot 18:xx-21:xx and the weekend digest: upper bound.
- Santander Codziennik (erste.pl archive): PDF CreationDate (pdfinfo -isodates, +02), upper bound.
- ISBnews via inwestycje.pl (taken from master quasi_master.json): WordPress post time, upper bound.
- GPWB: master values (Last-Modified 17:24:37 as the upper bound, CreationDate 13:30:38).

## Access
- strefainwestorow.pl:
  - The `?date=` parameter is ignored. The window is on listing pages ~3255-3292 (30 items/page, Dec 2026 numbering). 15 Apr ≈ p3285-3288 and 29 Apr ≈ p3258-3261.
  - Some pages returned "unexpected error" (61 bytes) and were refetched. Page boundaries shift as new items arrive.
  - 184 relevant articles were fetched into dl/art and dl/txt. The article body is the `field--name-field-body` div, and the time is in `<time class="pr-1">`.
- In 2021 the PAP feed on strefainwestorow has no MoF auction headline items; the MoF offer and results appear only in the Skrot digests. It has the FX/FI pieces (twice a day), the data items, MPC interviews and the NBP purchase items.
- inwestycje.pl site search is not date-specific, and guessed slugs returned 404. money.pl listing was not useful.
- Santander dailies: downloaded 11 PDFs (15-29 Apr) from erste.pl using the ids in SP/dl/erste_arch.html (group 04-2021). The 28 Apr 'Eyeopener' (English) was not used.
- WebSearch / bank.pl: the minutes of the 7 Apr MPC meeting were published only in May (bank.pl, 7 May). They are NOT in the windows.

## Key findings
- **MoF 23 Apr sale** (offer 5-7bn; plan 5-8bn):
  - Offer first dated by PAP Skrot 21 Apr 19:34 -> R22. The MoF communique and a timed PAP item were not found.
  - MoF said at 11:40 that results would be delayed "for technical reasons". Results: Skrot 23 Apr 18:40 -> R26.
  - Sold 7,000.168m (the maximum) at demand 8,320.168m (cover 1.19):

    | Line | Sold | Price | Yield |
    |---|---|---|---|
    | PS1026 | 2,557m | 96.45 | 0.915% |
    | DS1030 | 2,266.5m | 97.306 | 1.556% |
    | WZ1126 | 1,151.668m | 101.111 | - |
    | WZ1131 | 621m | 100.657 | - |
    | OK0423 | 404m | 99.911 | 0.045% |

  - Additional sale 786m of the 949m offer (the offer size is from the database only). MoF: ~65% of 2021 needs financed.
  - Per-line data are from the master MoF database and match PAP exactly.
- **No switch or T-bill auction.** OG0423 (496.733m, non-market, assimilated into OK0423 on 6 May) is in new_series. The PS0421 redemption on 25/26 Apr was ~11.86bn per the master; Sutowicz noted PS0421 + OK0521 maturities of ~43bn.
- **May supply plan:** published 30 Apr, post-window (PAP calendar slot only).
- **MoF statements and data:**
  - Deficit after March ~3.4bn (Koscinski, Skrot 21 Apr).
  - FX on budget accounts EUR 12.53bn.
  - State Treasury debt 1,131.7bn end-March (20 Apr 15:10).
  - 82bn deficit is an absolute limit (15 Apr).
- **NBP purchases:**
  - 29 Apr operation confirmed 23 Apr 13:01.
  - On 29 Apr NBP bought 5.0bn (max) of 9.86bn demand: DS1030 3,000, DS0726 1,074, DS0727 325, WS0428 299, PS0425 175, FPC0328 127, FPC0630 0. Results PAP 15:18.
  - April total 10.389bn; cumulative 123.8bn.
  - The 14 Apr operation (5.389bn) is kept as part-1 context.
  - The offered line list has no exact time (Skrot 19:02 upper bound).
- **MPC:**
  - Doves: Kochalski (15 Apr), Lon (16 and 26 Apr), Ancyparowicz (27 Apr).
  - Hawks: Gatnar (20 Apr: +10-15bp in H2) and Hardt (20 Apr).
  - Zyzynski's hint that QE could end in autumn is only via the Santander daily of 28 Apr.
  - No minutes in the windows.
- **Data vs PAP consensus:** CPI 3.2 (flash); core 3.9; HICP 4.4; wages 8.0 vs 5.5; employment -1.3 vs -1.2; industry 18.9 vs 13.5; PPI 3.9 vs 3.4; retail 15.2 vs 10.6; construction -10.8 vs -9.4; M3 14.4 vs 14.0; unemployment 6.4 (MRPiT 6.4); GUS consumer inflation expectations 35.1; ESI 101.6.
- **Ratings:** no sovereign action in the windows. Coverage was limited to:
  - S&P analyst interview (19 Apr);
  - Moody's (20 Apr) and S&P (27 Apr) RRF reports;
  - Fitch on utilities (22 Apr);
  - Moody's review scheduled for the evening of 30 Apr (post-window).
- **BGK FPC sales:**
  - 15 Apr: 1,730.837m + 130m.
  - 27 Apr: 3,036.5m + 73m, auction moved from 28 Apr (notice 23 Apr 12:12).
- **GPWB:**
  - The communique is dated **28 Apr**, not 27 Apr: Last-Modified 17:24 -> R29.
  - PS1026 enters (17 bonds). DS1030 +4,406,500 and OK0423 +607,000; holdings as of 27 Apr.
  - Units reconcile exactly with MoF sales including the 23 Apr sale (settled 27 Apr). PS1026 = 10,305.189m, the total of all sales 18 Feb-23 Apr.
- **Political and fiscal:**
  - CJEU C-19/20 CHF ruling on 29 Apr (first feed item 11:40) was seen as not worse than feared. The SN hearing is on 11 May.
  - PKO 6.7bn CHF settlement fund (23 Apr).
  - KPO: Lewica deal and the cabinet's own-resources bill (27 Apr); KPO to the EC on 30 Apr.
  - Nowy Lad not before 15 May.
  - COVID: regional easing from 26 Apr (21 Apr); May reopening plan (28 Apr).
- **WZ coupons:** none in the windows (empty list).

## Gaps and flags
- No exact times for the MoF offer and results (Skrot upper bounds) or for the NBP 29 Apr line list.
- Min prices and non-competitive splits for the 23 Apr sale are not retrieved.
- Bank research PDFs: only Santander. The views of PKO, ING, Pekao, mBank and Millennium come via PAP FX/FI quotes. No PKO or mBank PDFs.
- No PAP consensus was found for core CPI.
- GPWB was not re-fetched; master values were used.
- Excluded as post-window: everything dated 30 Apr or later, including the April CPI flash, the Moody's review, the May supply plan with Skuza's comments, the NBP May schedule, the BGK May calendar, March foreign holdings, the KPO adoption and the 7 Apr minutes.
