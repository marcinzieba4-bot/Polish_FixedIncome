# notes_baseline: state of knowledge at I = Thu 29 Jul 2021 23:59 Warsaw (seed for R = 30 Jul 2021, C = 29 Jul)

Output: `baseline.json` = `meta`, `base_facts` (drop-in for seed spec `base.facts`; key sets/types checked against
2026-11-27/facts.json: policy, macro (+cpi), calendar (+events), core_policy entries, core_cpi entries all match; `audit: null` so the
engine builds its skeleton; `settlement_note` is a day-spec key: T+2 from C 29 Jul = 3 Aug 2021), `research` (dated detail) and
`sources` (S1-S34, parallel list).

## Sources and access
- Santander Bank Polska daily (Codziennik), archived at erste.pl: 1-29 Jul 2021 downloaded to dl/ (curl erste.pl, HTTP 200);
  publication = path timestamp (upper bound). Main source for Polish data, MPC comments, NBP purchases, MoF/BGK auctions, regional CBs.
- The 30 Jul daily (published 30 Jul 09:43, after I) was read ONLY for page-2 tables headed 29.07.2021 (WIBOR, FRA, IRS, benchmark
  yields, EUR/PLN close, CDS, Bund spread) and to locate 29 Jul events (budget surplus, Destatis flash), which were then cited to
  their own 29 Jul sources. Its July CPI value and later commentary were not used.
- August Santander week-ahead calendars were read for RELEASE DATES only (GUS schedule was public in advance); the values they show
  (post-I) were ignored. Flag: dates of 13 Aug (final CPI + Q2 GDP flash), 16, 18, 19, 20, 23, 24, 31 Aug come from that route.
- Web: bank.pl (MPC statement bands 9 Jul 09:19; S&P 6 Apr), forsal.pl (Moody's + 2021 rating calendar, 1 May 08:25),
  gazetaprawna.pl (budget after June, 29 Jul; HTTP 403 for fetch, date/numbers from search snippet: flag), strefainwestorow.pl
  (MPC 2021 schedule 10 Dec 2020), scoperatings.com (16 Jul no action), nbp.pl/en projection page (central path).
- Masters: supply_plans.json, mof_operations_master.json, quasi_master.json, calendar_2021.json.

## Flags
- The brief said "last MPC decision 6-7 Jul": the 2021 schedule and Santander show a ONE-day meeting on Thu 8 Jul, decision at
  18:15; Glapinski's conference was Fri 9 Jul 15:00; projection details Mon 12 Jul. Next: 24 Aug (non-decision), 8 Sep.
- August MoF supply plan and BGK August calendar were published on 30 Jul (after I): NOT in the baseline (they belong to the
  R 2 Aug window). The master PDF CreationDate 29 Jul 14:12 is not a publication.
- Financing 79%: first dated mention is the MoF statement after the 23 Jul sale (Santander 26 Jul), earlier than the master's 30 Jul item.
- BGK 2021 FPC cap of PLN 39.7bn was already reported on 13 Jul (Santander), earlier than the master's 7 Oct item.
- July projection 2021 CPI central: NBP table 4.2%; Santander/PAP used the band midpoint 4.1%. baseline uses 4.2 central, bands from the statement.
- NBP purchases: cumulative ">140bn" after 16 Jul (Santander 19 Jul; 135.8bn cited 9 Jul). No published purchase calendar found; operations
  irregular (12 May, 26 May, 16 Jun, 16 Jul in the master/dailies). 
- KPO: only pre-window facts (3 May submission, amounts; not approved by I). The Jourova 16 Aug deadline (20 Jul) is about the CJEU
  Disciplinary Chamber order; the link to KPO is press interpretation, not stated as fact.
- Core CB "pricing" fields: no dated market-pricing numbers found for Fed/BoE/CNB/MNB; qualitative wording only (Santander).
- UK CPI 2.5% (ONS 14 Jul), DE July flash 3.8% (Destatis 29 Jul), Fed/ECB/BoE/CNB decision details: official releases, values from
  knowledge, cross-checked with Santander where it reported them; Q1 GDP -0.9% consistent with Santander calendars.
- DBRS: no Poland action/calendar found for 2021 (null). Scope A+ stable: next date not found.
- Jackson Hole 26-28 Aug: KC Fed planned dates; format announcement date not verified.
- Dates of MPC members' remarks = day of the remark as reported in the next-morning daily (Zubelewicz 30 Jun, Lon 19/26 Jul, Gatnar 28 Jul).

## Gaps
- No direct NBP/MoF/GUS pages (nbp.pl 403); MPC statement wording via bank.pl summary.
- Market pricing of Fed/ECB not quantified; BUBOR/PRIBOR not part of this task.
