# Baseline as of Thu 28 Jan 2021 23:59 Warsaw (agent "base", February 2021 series)

Output: `base.json`. It holds `facts` (= seed spec `base.facts`: policy, macro, calendar, core_policy, core_cpi, core_policy_note, core_text, audit=null), plus `quasi_inputs`, `floaters`, `core_inputs` and `sources`. The seed spec is for R = 2021-01-29, with C = 2021-01-28 and I = 2021-01-28 23:59.

Schema: `facts` was checked programmatically against `2026-10-30/facts.json`. The key sets, key order and value types match, including all 7 core_policy/core_cpi countries in template order. `audit` is null by design (ENGINE_2021: the seed fills a standard skeleton). The quasi lede/takeaways/sources and floaters `_sources` types match the 2026 files. `cpi_scenarios` has 3 entries, and the 2nd is the central one (2.6% = NBP 2021 projection).
Script: `scripts/build_base.py`. Downloads are in `dl/`; the PAP digests are in `dl/sk/`.

## Sources and publication times (all Warsaw, CET)
Main source: the PAP Biznes feed on strefainwestorow.pl. Times are the page `og:updated_time` or the in-page stamp. PAP publishes two daily digests:
- the evening "Skrót wiadomości ... HH.MM";
- a "Skrót wiadomości - <day>" stamped 06:01 the NEXT morning.

The next-morning digest carries the same items, which were first published on the day itself. I used it only for days up to 27 Jan (published by 28 Jan 10:39). For 28 Jan I used only the 28 Jan 18:45 evening digest (stamped 18:58). The 29 Jan 06:01 digest was opened to locate items, and nothing was taken from it that is not also in the 18:58 digest.

| Fact | Published | Basis |
|---|---|---|
| MPC holds 0.10% (ref), 0.00 dep, 0.50 lomb, 0.11 redisc | 13 Jan 14:52 | PAP article stamp |
| MPC statement: NBP "may also use FX interventions"; purchases of POLGB + guaranteed bonds continue; next meeting 3 Feb | 13 Jan 16:16 | PAP article stamp (ISBnews 16:49) |
| PAP survey: 20/20 hold Jan-Feb; 18 hold to end-2021; 2 see a cut to 0% in March | 13 Jan 14:52 | same PAP article |
| Glapiński video conference (Fri 15 Jan 16:00): allows cuts and negative rates (not the base case); FX intervention "significant, incomparable", ready for larger ones; may return to large-scale QE; hikes "not from this time"; supports the banks' common position on CHF loans | 15 Jan 18:48-18:55 | ISBnews posts on inwestycje.pl (WP time = upper bound); PAP digest 18:20 |
| Glapiński OF interview: FX purchases since mid-December; Q1 cut possible if a 3rd wave hits | 30 Dec / 5 Jan 13:17-13:44 | ISBnews |
| Citi: December intervention ~USD 7bn | 11 Jan 15:41 | ISBnews |
| NBP purchases ~PLN 113bn to 18 Jan (Kightley, Sejm committee) | 20 Jan 11:22 | ISBnews |
| Outright buy 20 Jan: PLN 1,494m (DS1030 253, PS0425 312, PFR0827 929); demand 2,946m; offered up to 3bn for 4 series | 20 Jan 14:52 | ISBnews; PAP digest |
| MPC members: Łon (18, 25 Jan), Hardt (18, 21 Jan), Sura (21 Jan), Gatnar (20 Jan), Zubelewicz (26 Jan) | dates given | PAP digests / ISBnews |
| NBP Nov 2020 projection: CPI 3.4/2.6/2.7, core 3.9/2.8/3.0, GDP -3.5/3.1/5.7 | report 10 Nov 2020 | iraport_november2020.pdf Table 4.4 (PDF CreationDate 9 Nov 2020 17:28 UTC) |
| NBP SPF: CPI 2.5%, GDP 3.8% in 2021 | 19 Jan | PAP digest |
| CPI Dec flash 2.3% (7 Jan); final 2.4%, +0.1% m/m, 2020 avg 3.4% (15 Jan); core 3.7% (18 Jan); HICP 3.4% (Eurostat 20 Jan) | dates given | PAP digests |
| Wages Dec +6.6%, employment -1.0% (21 Jan); retail -0.8% const., construction +3.4%, PPI 0.0% (22 Jan); industry +11.2% y/y (25 Jan, cons. 8.6%); unemployment 6.2% (GUS 27 Jan; MRPiT 8 Jan); PMI Dec 51.7 (4 Jan); ESI Jan 82.3, consumer inflation expectations 53.9 (28 Jan) | dates given | PAP digests |
| Q3 2020 GDP -1.5% y/y, +7.9% q/q sa | GUS 30 Nov 2020 | MoF January Informacja table (PDF CreationDate 7 Jan 10:01 UTC) |
| World Bank 3.5%/4.3% (5 Jan); IMF 2.7%/5.1% (26 Jan); Kościński 2020 GDP ~-3% (21 Jan), GG deficit <10% GDP (14 Jan); Skuza 2020 deficit "closer to 90bn" (11 Jan) | dates given | PAP digests |
| 2021 budget signed; deficit cap PLN 82.3bn | 28 Jan (by 18:58) | PAP evening digest |
| Draft 2021 budget: gross borrowing needs 283.6bn, net 113.5bn, GG deficit ~6% GDP | Aug-Sep 2020 | money.pl / forsal (draft); supply_plans.json budget_context |
| MoF sales: 7 Jan 6,000.685m vs 11,568.685m + SD 485.6m; 22 Jan 8,001m vs 15,616m + SD 1,137m; financing ~36% end-2020, ~38% after 7 Jan, ~42% after 22 Jan | 7 Jan / 22 Jan | PAP digests (same day); line yields from mof_operations_master.json |
| Offers: 4-6bn (announced 4 Jan), 6-8bn (announced 20 Jan) | 4 / 20 Jan | PAP digests |
| End-Dec budget accounts 70.4bn, consolidated liquidity 101.9bn, 2021 redemptions 132.4bn, domestic market debt 739.4bn | 7 Jan | PAP digest; MoF Informacja PDF |
| SP debt end-2020 ~1,097.5bn | 20 Jan | PAP digest |
| Restrictions extended to 31 Jan, grades 1-3 back 18 Jan | 7 Jan | PAP digest (n7) |
| Most restrictions to 14 Feb; malls/museums open 1 Feb | 28 Jan (by 18:58) | PAP evening digest |
| COVID 28 Jan: 7,156 cases, 389 deaths, 1,008,253 vaccinations to date | 28 Jan | PAP evening digest |
| Fitch analyst: no further FX interventions expected; consolidation after the pandemic | 26 Jan | PAP digest |
| ECB held, PEPP 1.85tn (21 Jan); Fed held 0-0.25 (27 Jan, statement 20:00 Warsaw), Powell: exit talk premature | 21 / 27 Jan | PAP digests; calendar_2021.json |
| MNB held 0.60% (26 Jan, unanimous); BNR cut to 1.25% (15 Jan, eff. 18 Jan; discretionary calendar); CNB held 0.25% (17 Dec 2020); BoE 0.10% (17 Dec 2020) | dates given | central-bank press releases (located via search) |
| CPI Dec: EA -0.3 (final 20 Jan), US 1.4 (13 Jan), UK 0.6 (20 Jan), CZ 2.3, HU 2.7, RO 2.06 | mid-Jan | PAP digests (EA, US, UK); CNB/KSH/INS pages via search |
| Market 28 Jan: fixings OK0722 -0.03, PS0425 0.37, DS1030 1.17 (master fixing history); NBP EUR/PLN fixing 4.5479; UST10 1.008%, Bund -0.549% (09:36) | 28 Jan | master; PAP 09:54 |
| BGK: no FPC auctions in January, February calendar due 29 Jan | 31 Dec 12:13 | quasi_master.json |
| PFR0827 5.25bn (15 Jan); next issues early February (Borys 14 Jan 14:35) | dates given | quasi_master.json; PAP digest |

## Flags and gaps
- **Preliminary 2020 GDP (calendar event 29 Jan).** The release date comes only from a post-window PAP weekly of 1 Feb that mentions "Friday's GDP publication". I did not reach the GUS 2021 release calendar. The event note contains no outcome. The 1 Feb date in the agent brief ("~1 Feb?") is wrong.
- **January CPI timing.** GUS publishes no flash for January (annual weight update). A GUS spokesperson note says "preliminary January 15 Feb, final Jan+Feb 15 Mar", but the note is undated, so I could not confirm it for 2021 from in-window sources. It is NOT in `events`. The month agents should date the actual releases.
- **Ratings calendar.** The 2021 dates were taken from the later review results: Fitch 19 Mar, S&P 2 Apr, Moody's 30 Apr, then Fitch 27 Aug, S&P 1 Oct and Moody's 29 Oct. The agencies published these calendars in December 2020 under the EU CRA rules, but I did not read the December 2020 documents themselves. No review falls in February. I did not establish the dates of the last 2020 affirmations, so I gave the current ratings only.
- **Gross borrowing needs of PLN 283.6bn.** This is the draft-budget figure. The January MoF Informacja shows it only in a chart, and I could not read the exact number there.
- **No FRA/IRS levels.** These come from the curves agents. `policy.pricing_text` uses the survey only. core_policy `pricing` reads "no pricing found" for the foreign central banks.
- **Foreign CPI release days.** The CZ, HU and RO CPI release days are given as "mid-January" (exact days not verified). The values are confirmed.
- **Items not covered.**
  - EU Recovery Fund / KPO: no in-window Polish news found in the digests. The Dec 2020 MFF/NGEU agreement is not cited in the texts.
  - CHF Supreme Court: only Glapiński (15 Jan) and the KNF (22 Jan) are recorded. Nothing more was used.
  - The NBP February OMO schedule and the MoF/BGK February plans come out 29 Jan, after the cutoff.
- **Glapiński's conference date.** It was Fri 15 Jan, not the 14 Jan given in the brief.
- **Supply plans master.** It records the 22 Jan offer as 5-9bn (January plan). The final offer was 6-8bn (MoF, 20 Jan).
