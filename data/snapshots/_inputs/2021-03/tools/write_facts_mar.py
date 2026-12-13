"""Per-day point-in-time narrative for the 26 Feb (entry seed) and 1-31 Mar 2021 reports -> _inputs/2021-03/facts_days.json
(merged into the day specs by build_specs_mar.py; the 26 Feb entry is the seed's day block and, via build_seed_mar.py, its base).
Every statement sits in the window in which it was first published (research/facts_poland_*.json, facts_global_*.json, notes_*.md).
MoF offers only from their first dated mention (4 Mar switch: 2 Mar; 25 Mar sale: 23 Mar). MoF results: PAP same-day items.
NBP: one purchase operation in the month (17 Mar, scheduled since the 26 Feb calendar). No WZ reset in March. GPWB change effective
26 Feb (communique 24 Feb) is loaded on the 1 Mar report; the 31 Mar change (communique 29 Mar) is quoted in text only (in force for April)."""
import copy, json, pathlib
HERE = pathlib.Path(__file__).resolve().parent
IN = HERE.parent
REPO = HERE.parents[4]
RS = IN / 'research'
P1, P2 = json.load(open(RS / 'facts_poland_1.json')), json.load(open(RS / 'facts_poland_2.json'))
G1, G2 = json.load(open(RS / 'facts_global_1.json')), json.load(open(RS / 'facts_global_2.json'))
FX = json.load(open(RS / 'fixings.json'))['by_date']
CV = json.load(open(RS / 'curves_pap_1.json'))
MOF = json.load(open(REPO / 'data/snapshots/_inputs/2021-master/mof_operations_master.json'))
CAL = [r for r in json.load(open(REPO / 'data/snapshots/_inputs/2021-master/calendar_2021.json'))['reports'] if '2021-02-26' <= r['R'] <= '2021-03-31']
DAYS = [r['R'] for r in CAL]
CUT = {r['R']: r['C'] for r in CAL}
MON = {'02': 'Feb', '03': 'Mar'}


def wlab(r):
    a, b = r['window_from'], r['window_to']
    f = lambda d: f"{int(d[8:])} {MON[d[5:7]]}"
    return f(a) if a == b else (f"{int(a[8:])}-{f(b)}" if a[5:7] == b[5:7] else f"{f(a)}-{f(b)}")


WIN = {r['R']: wlab(r) for r in CAL}
ge = lambda R, k: R >= '2021-' + k
lab = lambda C: f"{int(C[8:])} {MON[C[5:7]]}"
A = lambda d, ty, ti, no='', sd='': dict(date=d, type=ty, title=ti, note=no, source_date=sd)
PLD = {**P1['digest'], **P2['digest']}
GD = {**G1['digest'], **G2['digest']}
GLOB = {**G1['glob'], **G2['glob']}
FEDP = {**G1['fed_pricing_by_R'], **G2['fed_pricing_by_R']}


def latest(dct, R):
    k = max([kk for kk in dct if ge(R, kk)], default=None)
    return dct[k] if k else None


def strip(s):  # drop the window label at the start of a digest
    return s.split(': ', 1)[1] if ': ' in s[:22] else s


def ops_add(R):
    """MoF master rows that a report's MoF file gets (date <= C, first dated report in the window): 4 Mar switch (PAP 13:01),
    15 Mar OH0423 transfer (non-market OB, PAP 15:38), 25 Mar sale + additional sale (PAP same day)."""
    need = {'2021-03-04': '03-05', '2021-03-15': '03-16', '2021-03-25': '03-26'}
    out = []
    for o in MOF:
        if o['date'] in need and ge(R, need[o['date']]):
            out.append(o)
    return out


# ------------------------------------------------------------------------------------------------ static texts by date
REGIME = {'02-26': "Regime: a global bond rout (UST10 above 1.6% intraday on 25 Feb, Bund ~-0.23%) on reflation and Powell's patience; Brent ~$67; ",
          '03-01': "Regime: UST10 eased to ~1.46% after the rout; eurodollars price a first Fed hike by March 2023; ECB officials ready to act on yields; ",
          '03-02': "Regime: relief rally (UST10 ~1.44%, Bund -0.34%) after Villeroy said the ECB 'can and must' counter unwarranted tightening; ISM prices at a 2008 high; ",
          '03-04': "Regime: yields up again (UST10 1.49%, Bund -0.29%); ECB talk but no action; ",
          '03-05': "Regime: Powell (4 Mar) did not push back on yields - UST10 ~1.55%, DXY at a three-month high; OPEC+ kept output, Brent ~$67; ",
          '03-08': "Regime: US payrolls +379k took UST10 to 1.6% intraday; the Senate passed the $1.9tn package; the dollar had its best week since October; ",
          '03-09': "Regime: Brent above $70 briefly after attacks on Saudi facilities; UST10 1.60%, EUR/USD 1.185; ",
          '03-10': "Regime: core yields retreated (UST10 1.55%, Bund -0.30%); ",
          '03-11': "Regime: US core CPI 1.3% (a miss) and a solid 10Y auction calmed USTs (~1.52%); the final $1.9tn bill passed the House; ",
          '03-12': "Regime: the ECB (11 Mar) will buy PEPP bonds at a 'significantly higher pace' next quarter; Bund -0.33%, UST10 1.53%; ",
          '03-15': "Regime: UST10 at a fresh one-year high (~1.63%) before the 16-17 Mar FOMC; ",
          '03-16': "Regime: UST10 ~1.62% before the FOMC; markets price about half the FOMC seeing a hike by end-2023 (ING); AstraZeneca shots paused in the EU; ",
          '03-18': "Regime: the FOMC (17 Mar) kept a median of no hike through 2023 but 7 of 18 dots see one by 2023; UST10 ~1.65%, DXY 91.4; ",
          '03-19': "Regime: UST10 hit 1.75% after the Fed; the CBRT hiked 200bp; the BoE held with no signal of faster QE; ",
          '03-22': "Regime: the Fed let the SLR relief lapse; the BoJ widened its 10Y band to +/-0.25%; Erdogan fired the CBRT governor on Saturday; ",
          '03-23': "Regime: the lira fell up to 15% after Agbal's dismissal; haven bid, UST10 1.68%, Bund -0.31%; ",
          '03-24': "Regime: Germany extended its lockdown, oil -6%; the ECB stepped up weekly purchases (EUR 28bn); UST10 1.65%; ",
          '03-25': "Regime: the Suez Canal is blocked; record EZ manufacturing PMI; Powell played down inflation; UST10 ~1.62%, Bund -0.35%; ",
          '03-26': "Regime: a weak US 7Y auction and a four-month dollar high (DXY >92.9); Bund -0.38%; ",
          '03-29': "Regime: US core PCE 1.4%; Suez still shut; UST10 ~1.65%, Bund -0.35%; ",
          '03-30': "Regime: the Archegos unwind hit Nomura and Credit Suisse but not rates; UST10 up to 1.69%; ",
          '03-31': "Regime: UST10 at a 14-month high of 1.78% before Biden's infrastructure plan; German March CPI 1.7%; Bund -0.30%; "}

MPCV = {'02-26': "Economists (PAP 3 Feb) see rates stable for long, possibly to 2023; Zyżyński (18 Feb): rates unchanged for the next few quarters, room for cuts only 10bp; Gatnar (25 Feb) calls cancelling central-bank-held government debt 'logical'.",
        '03-01': "Santander: the FRA curve now prices hikes within two years; economists see stable rates for long; the MoF financed ~53% of 2021 needs.",
        '03-04': "Statement (3 Mar): insufficient PLN adjustment may restrain the recovery; first nod to global optimism and commodity prices. Economists: a hawkish projection but a dovish MPC; Pekao: the market already prices a 2022 hike.",
        '03-08': "Glapiński (5 Mar): probability of a hike this term 'zero', nothing points to hikes in 2021-22, cuts still possible if the pandemic worsens; purchases may continue, PLN strength unwelcome. February minutes: a minority would consider H2 2021 hikes if inflation pressure built.",
        '03-09': "Glapiński (5 Mar): hike probability this term 'zero'. Łon (8 Mar): no hikes needed this term; Gatnar (8 Mar): no hikes this term, drop cut talk. February minutes: some members could consider H2 2021 hikes.",
        '03-12': "NBP (11 Mar): rising yields may weaken its measures; it is considering more flexible and frequent purchase tenders. Glapiński (5 Mar): hike probability this term 'zero'.",
        '03-16': "Łon (15 Mar): a cut proposal not excluded in a bad pandemic scenario; NBP (11 Mar) considers more flexible purchase tenders; the only March operation is on 17 Mar.",
        '03-17': "Banks (16 Mar): Glapiński sees chances of a rate change 'close to zero'; Łon (15 Mar): cuts not excluded in a bad scenario; NBP purchase on 17 Mar.",
        '03-18': "NBP bought PLN 3.75bn on 17 Mar (largest since July 2020; 2.22bn POLGBs incl. DS1030 0.84bn, plus 1.53bn FPC0328). Hardt (17 Mar): long-end tools needed, CPI may exceed 3.5-4%.",
        '03-19': "Gatnar (18 Mar): low rates for long, perhaps 0.5% rather than 0.1%; Łon (18 Mar): a cut less likely, hikes very unlikely this term, rising yields should be countered; NBP bought 3.75bn on 17 Mar.",
        '03-23': "Łon (22 Mar): expansionary policy still needed; Gatnar (18 Mar): rates may go to 0.5% eventually; the 17 Mar purchase was read as NBP leaning against higher yields.",
        '03-24': "Glapiński (DGP, 23 Mar): rates unchanged, no NBP consent to sharp FX or bond-yield moves that would hurt the recovery.",
        '03-26': "Citi (24 Mar): first hike only in September 2022; PKO (25 Mar): hikes priced for 2022-23 are doubtful; Glapiński (23 Mar): no consent to sharp yield moves.",
        '03-29': "Gatnar (26 Mar): CPI ~4% in H2 2021, GDP 4-5%; Citi: first hike only in September 2022; MPC on 7 Apr expected to hold (Santander).",
        '03-30': "Łon (29 Mar): a cut scenario unlikely, watching the March PMI; Gatnar (26 Mar): CPI ~4% in H2 2021; MPC on 7 Apr expected to hold."}

RISK = {'02-26': "The global bond rout pushed the 10Y POLGB above 1.5% (first time since May 2020) and EUR/PLN above 4.51; risks: Q4 GDP (26 Feb), the March MoF plan, the 3 Mar MPC with the March projection, core yields.",
        '03-01': "10Y closed the week ~1.56-1.59% and FRAs price hikes within two years; risks: PMI (1 Mar), the 3 Mar MPC and projection, the 4 Mar switch, UST volatility, EUR/PLN ~4.52.",
        '03-02': "PMI 53.4 with sharply rising prices; risks: the 3 Mar MPC and projection, the 4 Mar switch, Glapiński on 5 Mar, US payrolls, the CHF Supreme Court hearing (25 Mar).",
        '03-04': "The projection lifted 2021 CPI to 2.7-3.6% while the MPC stayed dovish; bonds sold off (10Y ~1.6%); risks: the 4 Mar switch, Glapiński (5 Mar), Powell (4 Mar), payrolls, EUR/PLN 4.55.",
        '03-05': "The switch raised net 0.1bn; IRS kept rising; risks: Glapiński (5 Mar 14:00), US payrolls, EUR/PLN 4.56, the CHF hearing (25 Mar).",
        '03-08': "Glapiński was firmly dovish while the zloty hit a year low (EUR/PLN 4.60) on a strong dollar; risks: the Inflation Report (8 Mar), US CPI (10 Mar), BGK FPC0328 (10 Mar), the ECB (11 Mar).",
        '03-09': "The Inflation Report kept CPI near 3%; risks: US CPI (10 Mar), the BGK FPC0328 tender (10 Mar), the ECB (11 Mar), February CPI after the basket revision (15 Mar).",
        '03-11': "BGK sold 5.55bn of FPC (mostly the new FPC0328); risks: the ECB (11 Mar), February CPI (15 Mar), the NBP purchase (17 Mar), the FOMC (17 Mar), EUR/PLN 4.57.",
        '03-12': "The ECB's faster PEPP and the NBP's yield communiqué pulled 10Y POLGB yields down ~6bp; risks: CPI (15 Mar), the NBP purchase and FOMC (17 Mar), Fitch (19 Mar), lockdown extensions.",
        '03-15': "US yields rose again on Friday (10Y POLGB ~1.55%); risks: CPI Jan+Feb (15 Mar), core (16 Mar), the NBP purchase and FOMC (17 Mar), Fitch (19 Mar), the 25 Mar sale (3-6bn).",
        '03-16': "February CPI 2.4% after the basket revision (below forecasts); risks: core CPI (16 Mar), the NBP purchase and FOMC (17 Mar), Fitch (19 Mar), the CHF hearing, EUR/PLN ~4.59.",
        '03-17': "Core CPI 3.7%; risks: the NBP purchase and the FOMC (17 Mar), the BoE (18 Mar), Fitch (19 Mar), the third wave, EUR/PLN near 4.60.",
        '03-18': "NBP bought 3.75bn; the CHF hearing moved to 13 Apr; a nationwide lockdown from 20 Mar; risks: the post-FOMC UST move, industry/PPI (18 Mar), Fitch (19 Mar).",
        '03-19': "Bonds firmed after the NBP purchase while UST10 hit 1.75%; risks: Fitch (19 Mar, after the close), retail/construction (19 Mar), EUR/PLN at a 2021 high (4.628), the 25 Mar sale.",
        '03-22': "Fitch affirmed A-/stable; EUR/PLN 4.61; risks: the lira shock (Agbal fired), the 25 Mar sale (offer due 23 Mar), the MNB (23 Mar) and CNB (24 Mar), the lockdown.",
        '03-23': "Turkey's shock hit EM; risks: the 25 Mar sale offer (23 Mar), the MNB and CNB, Powell's testimony, EUR/PLN ~4.60.",
        '03-24': "MoF offers 4-6bn on 25 Mar; Glapiński: no consent to sharp yield moves; risks: the sale, EUR/PLN ~4.62, Easter restrictions.",
        '03-25': "EUR/PLN above the 4.628 high before Thursday's 4-6bn sale; risks: the sale, restrictions around Easter, CHF headlines, UST10 ~1.6%.",
        '03-26': "The sale raised 6.0bn plus 0.9bn additional (cover 1.97), ~58% of needs financed; EUR/PLN ~4.645 (highest since 2009 intraday); risks: new restrictions, March flash CPI (31 Mar), S&P (2 Apr).",
        '03-29': "10Y eased to 1.48% after the strong auction while EUR/PLN touched 4.65; risks: March flash CPI (31 Mar, ~2.8-3.0%), PMI (1 Apr), S&P (2 Apr), the MPC (7 Apr), the Q2 MoF plan.",
        '03-30': "EUR/PLN near 4.67 (12-year high); risks: March flash CPI (31 Mar), the BGK FPC tender (31 Mar), the TBSP change (31 Mar), S&P (2 Apr), the Q2/April MoF plan.",
        '03-31': "EUR/PLN up to 4.68, long IRS +9bp; risks: March flash CPI (31 Mar), PMI (1 Apr), S&P (2 Apr), the April plan, the MPC (7 Apr), UST10 at 1.78%."}

SUPPLY_TK = {'02-26': "<b>Supply:</b> no BGK FPC tenders in January-February 2021; the March BGK calendar is due 26 Feb. NBP buys FPC/PFR lines in its purchase operations.",
             '03-01': "<b>Supply:</b> BGK resumes FPC tenders: 10 Mar and an optional 31 Mar, with a new FPC0328 line (BGK, 26 Feb).",
             '03-08': "<b>Supply:</b> FPC0328 issue letter (5 Mar): 1.75% to 2028; 2021 FPC cap PLN 33.2bn; tender on 10 Mar.",
             '03-11': "<b>Supply:</b> BGK sold PLN 5.55bn on 10 Mar (demand 7.85bn): FPC0328 5.23bn at ~1.83%, FPC0733 0.26bn, FPC1140 0.06bn, plus 0.67bn additional.",
             '03-18': "<b>Supply/demand:</b> NBP bought PLN 1.53bn of FPC0328 on 17 Mar (with 2.22bn of POLGBs), after BGK sold 5.55bn plus 0.67bn on 10 Mar.",
             '03-30': "<b>Supply:</b> BGK offers at least PLN 1bn of FPC0328/FPC0733/FPC1140 on 31 Mar (settle 2 Apr), after 5.55bn plus 0.67bn on 10 Mar; NBP bought 1.53bn of FPC0328 on 17 Mar."}


def build(R):
    d = R[5:]; C = CUT[R]; w = FX[C]['wibor']; v = CV[R]; fra = v['fra']; L = lab(C)
    x = round((w['3m'] - fra['9x12']) * 100 / 5) * 5
    pr = f"roughly {abs(x)}bp of NBP {'cuts' if x > 0 else 'hikes'}" if abs(x) >= 5 else "no net NBP move"
    fra_s = (f"FRAs at the {L} close (1x4 {fra['1x4']:.2f}, 3x6 {fra['3x6']:.2f}, 6x9 {fra['6x9']:.2f}, 9x12 {fra['9x12']:.2f} vs WIBOR 3M {w['3m']:.2f}) "
             f"price {pr} within 12 months.")
    held = ge(R, '03-04')
    # ---------------- policy
    if held:
        V = ["The MPC held the reference rate at 0.10% on 3 Mar (lombard 0.50%, deposit 0.00%); asset purchases (POLGB and BGK/PFR bonds) continue and FX interventions remain possible."]
    else:
        V = ["The NBP reference rate is 0.10% since 29 May 2020 (lombard 0.50%, deposit 0.00%); the MPC held on 3 Feb (statement: FX interventions possible, purchases of Treasury and guaranteed bonds continue); next decision 3 Mar with the March projection."]
    V.append(latest(MPCV, R))
    V.append(("February CPI 2.4% y/y (15 Mar, new basket; January revised to 2.6%)" if ge(R, '03-16') else "January CPI 2.7% y/y (preliminary, 15 Feb; 2.4% expected)")
             + ("; core 3.7% in February (3.9% in January)." if ge(R, '03-17') else "; core 3.7% in December (January/February core due 16 Mar)."))
    pricing = fra_s + " " + " ".join(V)
    nxt = "MPC next: 7 Apr" if held else "MPC next: 3 Mar"
    policy = dict(nbp_reference=0.10, next_mpc_label=nxt, pricing_text=pricing, risk_text=latest(RISK, R))
    # ---------------- macro
    cpi = (dict(v=2.4, m="Feb (GUS, 15 Mar; new basket, Jan revised to 2.6%)" + ("; core 3.7%" if ge(R, '03-17') else "; core 3.7% (Dec)")) if ge(R, '03-16')
           else dict(v=2.7, m="Jan preliminary (GUS, 15 Feb; 2.4% expected); core 3.7% (Dec)"))
    if ge(R, '03-09'):
        proj = "NBP March projection (Inflation Report, 8 Mar): central CPI 3.1% / 2.8% / 3.2% (2021-23), GDP 4.1% / 5.4% / 5.4%, core 2.7% / 2.6% / 3.3%; risks tilted down"
    elif held:
        proj = "NBP March projection bands (3 Mar): CPI 2.7-3.6% (2021), 2.0-3.6% (2022), 2.2-4.2% (2023); GDP 2.6-5.3% (2021); the Inflation Report follows on 8 Mar"
    else:
        proj = "NBP November 2020 projection: central CPI 2.6% (2021), 2.7% (2022); GDP 3.1% / 5.7%; the March projection comes with the 3 Mar MPC"
    proj += ("; Q4 2020 GDP -2.8% y/y (26 Feb details: consumption -3.2%, investment -10.9%; 2020 -2.7%)" if ge(R, '03-01') else "; Q4 2020 GDP flash -2.8% y/y (details 26 Feb)")
    proj += ("; Fitch (19 Mar): GDP 4.1% in 2021" if ge(R, '03-22') else "") + "."
    fiscal = ("2021 central-budget deficit cap PLN 82.3bn"
              + ("; central budget surplus PLN 0.9bn after February (Kościński, 25 Mar)" if ge(R, '03-26') else "; January surplus PLN 6.6bn (Kościński, 25 Feb)")
              + ("; State Treasury debt PLN 1,122bn at end-February (FX 24.7%)" if ge(R, '03-23') else ("; State Treasury debt PLN 1,098bn at end-January" if ge(R, '03-02') else ""))
              + ("; Fitch: GG deficit 5.7% of GDP in 2021, 3.7% in 2022" if ge(R, '03-22') else "") + ".")
    fin = latest({'02-26': "2021 borrowing needs ~42% financed at end-January (MoF); accounts ~PLN 95bn",
                  '03-01': "2021 needs ~53% financed, accounts ~PLN 115bn (MoF, 26 Feb)",
                  '03-05': "2021 needs ~55% financed after the 4 Mar switch (MoF)",
                  '03-09': "accounts PLN 118.2bn at end-February, ~54% of needs financed, PLN 116bn left to redeem in 2021 (MoF Informacja, 8 Mar)",
                  '03-26': "~58% of 2021 needs financed after the 25 Mar sale (MoF); accounts PLN 118.2bn at end-February"}, R)
    rat = ("Fitch affirmed A-/stable on 19 Mar (after the close); S&P A- stable (review 2 Apr); Moody's A2 stable (review 30 Apr)." if ge(R, '03-22')
           else "S&P A- stable (review 2 Apr), Fitch A- stable (review 19 Mar), Moody's A2 stable (review 30 Apr).")
    frisk = fin + ("; non-residents held PLN 139.3bn (17.7%) of POLGBs at end-January" if ge(R, '03-01') else "") + ". " + rat
    base = (("The NBP held at 0.10% on 3 Mar" if held else "The NBP is at 0.10% (next decision 3 Mar)") + " and buys POLGBs and BGK/PFR bonds; "
            + ("February CPI 2.4% y/y" if ge(R, '03-16') else "January CPI 2.7% y/y (preliminary)") + "; Q4 2020 GDP -2.8% y/y.")
    macro = dict(cpi=cpi, projection_text=proj, fiscal_text=fiscal, fiscal_risk_text=frisk,
                 backdrop_text=base + " " + PLD[R] + " Abroad: " + strip(GD[R]))
    # ---------------- calendar
    if ge(R, '03-01'):
        plan = ("MoF March plan (26 Feb): a switch on 4 Mar (sells OK0423, PS1026, WZ1126, DS1030, WZ1131; buys back PS0421, OK0521, PS0721, DS1021) "
                "and one sale on 25 Mar of only PLN 3-6bn; no T-bills.")
    else:
        plan = "MoF March plan not yet published (due 26 Feb); the annual calendar has a switch slot on 4 Mar and a sale slot on 25 Mar; Q1 plan: 4-5 sales of PLN 25-35bn, up to two switches."
    if R in ('2021-03-03', '2021-03-04'):
        plan += " Switch lists confirmed by the MoF on 2 Mar."
    if ge(R, '03-05'):
        plan += (" 4 Mar switch: PLN 3.56bn sold (demand 4.82bn; DS1030 2.01bn at 1.557%, PS1026 1.00bn at 0.908%, WZ1126 0.36bn, OK0423 0.11bn, WZ1131 0.09bn) "
                 "vs 3.44bn bought back (PS0421 1.21bn, PS0721 1.18bn, OK0521 1.03bn, DS1021 0.02bn): net +0.12bn.")
    if ge(R, '03-16'):
        plan += " 15 Mar: PLN 0.65bn of OH0423 (fungible with OK0423) transferred to public media - non-market."
    if R in ('2021-03-24', '2021-03-25'):
        plan += " 25 Mar offer (23 Mar): PLN 4-6bn of OK0423, PS1026, WZ1126, DS1030 and WZ1131."
    if ge(R, '03-26'):
        plan += (" 25 Mar sale: the full PLN 6.0bn sold at 11.84bn demand (cover 1.97) - DS1030 2.65bn at 1.489%, PS1026 2.04bn at 0.875%, WZ1131 0.69bn, WZ1126 0.43bn, "
                 "OK0423 0.20bn at 0.041% - plus 0.91bn additional (DS1030 0.63bn, PS1026 0.28bn).")
    if ge(R, '03-31'):
        plan += " The Q2/April supply plan was not yet published by 30 Mar."
    plan += latest({'02-26': " BGK: no FPC tenders in January-February.", '03-01': " BGK FPC tenders 10 Mar and (optional) 31 Mar with a new FPC0328 line.",
                    '03-11': " BGK sold PLN 5.55bn of FPC on 10 Mar plus 0.67bn additional.",
                    '03-18': " BGK sold PLN 5.55bn of FPC on 10 Mar plus 0.67bn additional; NBP bought 1.53bn of FPC0328 on 17 Mar.",
                    '03-30': " BGK offers at least PLN 1bn of FPC0328/0733/1140 on 31 Mar; GPWB change of 31 Mar (29 Mar): DS1021 leaves TBSP.Index."}, R)
    left = [s for s, need in (('4 Mar (switch)', '03-04'), ('25 Mar (sale)', '03-25')) if not ge(R, need) or R == f'2021-{need}']
    timing = ("Auction-day price patterns matter little this month: the MoF is well pre-financed (2020 cash) and March supply is small. "
              + (f"Remaining March MoF operations: {', '.join(left)}. " if left else "March MoF supply is done (net +0.12bn switch, 6.9bn sold on 25 Mar incl. additional); the April plan is due around month-end. ")
              + ("NBP: a single purchase operation on 17 Mar. " if not ge(R, '03-18') else "NBP bought 3.75bn on 17 Mar; more flexible tenders under consideration (11 Mar). ")
              + ("Next MPC 7 Apr: a hold is expected." if held else "MPC 3 Mar with the March projection: a hold is expected."))
    ev = []
    if not held:
        ev.append(A('2021-03-03', 'MPC', 'MPC decision with the March projection', 'Hold expected.', 'NBP calendar (10 Dec 2020)'))
    if not ge(R, '03-08'):
        ev.append(A('2021-03-05', 'MPC', 'Glapiński press conference', '14:00.' if ge(R, '03-02') else 'Date not yet announced.', 'NBP, 1 Mar' if ge(R, '03-02') else 'NBP'))
    if not ge(R, '03-05'):
        ev.append(A('2021-03-04', 'Auction', 'MoF switch auction', 'Sells OK0423, PS1026, WZ1126, DS1030, WZ1131; buys back PS0421, OK0521, PS0721, DS1021.' if ge(R, '03-01') else 'Calendar slot.',
                    'MoF March plan, 26 Feb' if ge(R, '03-01') else 'MoF 2021 calendar'))
    ev += [A('2021-03-08', 'Data', 'NBP Inflation Report', '', 'NBP'), A('2021-03-10', 'Auction', 'BGK FPC tender (new FPC0328)', 'Minimum PLN 1bn.' if ge(R, '03-09') else '', 'BGK, 26 Feb / 8 Mar'),
           A('2021-03-11', 'CB', 'ECB decision with staff projections', '', 'ECB calendar'),
           A('2021-03-15', 'Data', 'GUS CPI January (final) and February', 'New basket weights.', 'GUS calendar'),
           A('2021-03-16', 'Data', 'NBP core inflation (Jan, Feb); January current account', '', 'NBP calendar'),
           A('2021-03-17', 'NBP', 'NBP outright purchase operation', 'The only March operation.', 'NBP, 26 Feb'),
           A('2021-03-17', 'CB', 'FOMC decision with projections', '', 'Fed calendar'),
           A('2021-03-17', 'Data', 'GUS February wages and employment', '', 'GUS calendar'),
           A('2021-03-18', 'CB', 'BoE decision', '', 'BoE calendar'),
           A('2021-03-18', 'Data', 'GUS February industry and PPI', '', 'GUS calendar'),
           A('2021-03-19', 'Data', 'GUS February retail sales and construction', '', 'GUS calendar'),
           A('2021-03-19', 'Rating', 'Fitch review of Poland (A-, stable)', 'After the close.', 'MoF rating calendar'),
           A('2021-03-23', 'CB', 'MNB decision', '', 'MNB calendar'), A('2021-03-24', 'CB', 'CNB decision', '', 'CNB calendar'),
           A('2021-03-25', 'Auction', 'MoF sale auction PLN ' + ('4-6bn' if ge(R, '03-24') else '3-6bn'),
             'OK0423, PS1026, WZ1126, DS1030, WZ1131.' if ge(R, '03-24') else ('Lines and size per the March plan.' if ge(R, '03-01') else 'Calendar slot.'),
             'MoF offer, 23 Mar' if ge(R, '03-24') else ('MoF March plan, 26 Feb' if ge(R, '03-01') else 'MoF 2021 calendar')),
           A('2021-03-31', 'Index', 'GPWB TBSP.Index periodic portfolio change', 'Communique (29 Mar): DS1021 leaves.' if ge(R, '03-30') else 'Maturity-window changes.',
             'GPW Benchmark' + (', 29 Mar' if ge(R, '03-30') else ' rules')),
           A('2021-03-31', 'Data', 'GUS March flash CPI', '~2.8% expected (PAP), Santander 3.0%.' if ge(R, '03-29') else '', 'GUS calendar'),
           A('2021-04-02', 'Rating', 'S&P review of Poland (A-, stable)', '', 'MoF rating calendar'),
           A('2021-04-07', 'MPC', 'MPC decision', 'Hold expected.', 'NBP calendar (10 Dec 2020)'),
           A('2021-04-30', 'Rating', "Moody's review of Poland (A2, stable)", '', 'MoF rating calendar')]
    if not ge(R, '03-18'):
        ev.append(A('2021-03-25', 'Court', 'Supreme Court sitting on CHF mortgage questions', 'Bond- and PLN-relevant (bank legal risk).', 'Supreme Court; banks'))
    else:
        ev.append(A('2021-04-13', 'Court', 'Supreme Court sitting on CHF mortgage questions (moved from 25 Mar)', '', 'Supreme Court, 17 Mar'))
    if ge(R, '03-30'):
        ev.append(A('2021-03-31', 'Auction', 'BGK FPC tender', 'FPC0328/0733/1140, minimum PLN 1bn.', 'BGK, 29 Mar'))
    ev = sorted([e for e in ev if e['date'] >= R], key=lambda e: (e['date'], e['type']))
    calendar = dict(plan_text=plan, timing_text=timing, events=ev)
    # ---------------- core central banks and CPI
    cp = {}
    cp['Poland'] = dict(bank='NBP', rate=0.1, rate_disp='0.10', last="held 3 Mar 2021 (0.10%)" if held else "held 3 Feb 2021 (0.10%)", next="7 Apr 2021" if held else "3 Mar 2021",
                        stance=latest({'02-26': "On hold; buying bonds; FX interventions possible", '03-08': "On hold; Glapiński: hike odds this term 'zero'",
                                       '03-12': "On hold; may step up purchases against rising yields", '03-18': "On hold; bought 3.75bn on 17 Mar"}, R), tone='wait',
                        pricing=(f"FRAs ~{abs(x)}bp of {'cuts' if x > 0 else 'hikes'} within 12M ({L} close)" if abs(x) >= 5 else f"FRAs: no net move within 12M ({L} close)"))
    ecb_last = "held 11 Mar (DFR -0.50%); PEPP pace 'significantly higher' next quarter" if ge(R, '03-12') else "held 21 Jan (DFR -0.50%; PEPP EUR 1,850bn)"
    cp['Euro area'] = dict(bank='ECB depo', rate=-0.5, rate_disp='-0.50', last=ecb_last, next="22 Apr 2021" if ge(R, '03-12') else "11 Mar 2021",
                           stance="Easing via faster PEPP" if ge(R, '03-12') else "Easing (PEPP); watching yields", tone='wait', pricing="no change priced")
    fed_last = "held 17 Mar (0-0.25%); median dots: no hike through 2023" if ge(R, '03-18') else "held 27 Jan (0-0.25%; QE $120bn/month)"
    cp['United States'] = dict(bank='Fed', rate=0.125, rate_disp='0-0.25', last=fed_last, next="27-28 Apr 2021" if ge(R, '03-18') else "16-17 Mar 2021",
                               stance="On hold; QE until substantial further progress", tone='wait',
                               pricing=latest({'02-26': "no hike expected near term", '03-01': "eurodollars: first hike by March 2023 (26 Feb)",
                                               '03-16': "about half the FOMC seen hiking by end-2023 (ING, 15 Mar)", '03-18': "7 of 18 dots see a hike by 2023 (17 Mar)",
                                               '03-23': "first hike priced earlier than the Fed signals (PAP, 22 Mar)"}, R))
    cp['United Kingdom'] = dict(bank='BoE', rate=0.1, rate_disp='0.10', last="held 18 Mar (9-0; APF GBP 895bn)" if ge(R, '03-19') else "held 4 Feb (9-0; negative-rate prep not a signal)",
                                next="6 May 2021" if ge(R, '03-19') else "18 Mar 2021", stance="On hold", tone='wait', pricing="no change priced")
    cp['Czechia'] = dict(bank='CNB', rate=0.25, rate_disp='0.25', last="held 24 Mar (0.25%)" if ge(R, '03-25') else "held 4 Feb (0.25%)", next="6 May 2021" if ge(R, '03-25') else "24 Mar 2021",
                         stance="On hold; hikes discussed for later in 2021", tone='wait', pricing="hikes priced before year-end (PAP, 22 Mar)" if ge(R, '03-23') else "no pricing found")
    cp['Hungary'] = dict(bank='MNB', rate=0.6, rate_disp='0.60', last="held 23 Mar (0.60%); CPI ~5% seen in Q2" if ge(R, '03-24') else "held 23 Feb (0.60%)",
                         next="27 Apr 2021" if ge(R, '03-24') else "23 Mar 2021", stance="On hold", tone='wait', pricing="hikes priced before year-end (PAP, 22 Mar)" if ge(R, '03-23') else "no pricing found")
    cp['Romania'] = dict(bank='NBR', rate=1.25, rate_disp='1.25', last="held 15 Mar (1.25%)" if ge(R, '03-16') else "cut 15 Jan (-25bp to 1.25%)", next="May 2021" if ge(R, '03-16') else "15 Mar 2021",
                         stance="On hold after a January cut", tone='wait', pricing="not found")
    cc = {}
    cc['Poland'] = dict(v=2.4, m="Feb") if ge(R, '03-16') else dict(v=2.7, m="Jan prelim.")
    cc['Euro area'] = dict(v=0.9, m="Feb (core 1.1)") if ge(R, '03-03') else dict(v=0.9, m="Jan (core 1.4)")
    cc['United States'] = dict(v=1.7, m="Feb (core 1.3)") if ge(R, '03-11') else dict(v=1.4, m="Jan (core 1.4)")
    cc['United Kingdom'] = dict(v=0.4, m="Feb (core 0.9)") if ge(R, '03-25') else dict(v=0.7, m="Jan")
    cc['Czechia'] = dict(v=2.1, m="Feb") if ge(R, '03-11') else dict(v=2.2, m="Jan")
    cc['Hungary'] = dict(v=3.1, m="Feb") if ge(R, '03-10') else dict(v=2.7, m="Jan")
    cc['Romania'] = dict(v=3.2, m="Feb") if ge(R, '03-12') else dict(v=3.0, m="Jan")
    note = ("Real rate = policy rate − latest CPI. Fed rate = midpoint of the range. Sources: ECB, Fed, BoE, CNB, MNB, NBR and NBP/MPC decisions; CPI releases "
            "(GUS, Eurostat, BLS, ONS, CZSO, KSH, INS) as published by the info cut-off. Decisions used: ECB " + ("11 Mar" if ge(R, '03-12') else "21 Jan")
            + ", Fed " + ("17 Mar" if ge(R, '03-18') else "27 Jan") + ", BoE " + ("18 Mar" if ge(R, '03-19') else "4 Feb") + ", CNB " + ("24 Mar" if ge(R, '03-25') else "4 Feb")
            + ", MNB " + ("23 Mar" if ge(R, '03-24') else "23 Feb") + ", NBR " + ("15 Mar" if ge(R, '03-16') else "15 Jan") + ", NBP " + ("3 Mar" if held else "3 Feb") + ".")
    good = v.get('cds5y') and v.get('pl_bund_10y')
    spr = (f" Poland's 5Y CDS was {v['cds5y']}bp and the 10Y spread to Bunds {v['pl_bund_10y']}bp (Santander daily, {L} close)." if good
           else (f" The 10Y spread to Bunds was {v['pl_bund_10y']}bp (Santander daily, {L} close)." if v.get('pl_bund_10y') else ""))
    regime = latest(REGIME, R) + (f"the NBP {'held at 0.10% on 3 Mar' if held else 'is at 0.10% (decision 3 Mar)'} while FRAs price {pr}; the ECB "
                                  + ("sped up PEPP on 11 Mar" if ge(R, '03-12') else "is at -0.50% with PEPP") + ", the Fed "
                                  + ("held at 0-0.25% on 17 Mar" if ge(R, '03-18') else "is at 0-0.25% with $120bn/month QE") + ".")
    core_text = regime + spr + " " + GLOB[R].strip()
    tk = ["<b>FPC fixed lines trade ~{lo}-{hi}bp over the POLGB curve</b> (average {avg}bp); widest ASW {widest} at {widest_asw}bp. Same State Treasury guarantee as POLGBs.",
          "<b>Best pickup: {best}</b> ({best_sp}bp vs POLGB). For buy-and-hold books the guarantee makes the pickup attractive; liquidity is the cost, and the NBP is a buyer of these lines in its purchase operations.",
          latest(SUPPLY_TK, R),
          "<b>Use tenders, not Catalyst:</b> trades are small lots and some lines (all PFR) go weeks without a print."]
    mof_asof = latest({'02-26': "18 Feb 2021 sale", '03-05': "4 Mar 2021 switch", '03-26': "25 Mar 2021 sale"}, R)
    au = {"MoF auctions & switch results": dict(as_of=mof_asof, published="auction days", source="MoF wholesale-bond database; PAP Biznes same-day items",
                                                note="March plan (26 Feb): one switch and one sale, no T-bills. MoF offers are used only from their first dated mention; OB rows (non-market transfers of OK0423/OH0423) are not auctions."),
          "NBP rates, MPC comments, NBP purchases": dict(as_of=("3 Mar 2021 decision (hold)" if held else "3 Feb 2021 decision (hold)") + "; comments to " + WIN[R],
                                                          published="<= " + WIN[R].split('-')[-1], source="NBP/MPC; PAP/press interviews (first dated mention); NBP outright-purchase results", note=""),
          "Bank views": dict(as_of=f"to {WIN[R]}", published=f"<= {WIN[R].split('-')[-1]}", source="Santander Bank Polska daily (archived at erste.pl), PKO, Pekao, Citi, ING, Millennium; PAP",
                             note="Only commentary published by the info cut-off."),
          "CPI, core CPI, GDP, NBP projection": dict(as_of=("Feb 2021 CPI" if ge(R, '03-16') else "Jan 2021 CPI (preliminary)") + ("; core Feb" if ge(R, '03-17') else "; core Dec")
                                                     + "; Q4 2020 GDP" + ("; NBP March projection" if held else "; NBP November 2020 projection"),
                                                     published="15 Feb (CPI)" + (", 26 Feb (GDP details)" if ge(R, '03-01') else "") + (", 3 and 8 Mar (projection)" if held else "")
                                                     + (", 15 Mar (CPI)" if ge(R, '03-16') else "") + (", 16 Mar (core)" if ge(R, '03-17') else ""), source="GUS, NBP", note=""),
          "Ratings & 2021 review calendar": dict(as_of=f"to {WIN[R]}", published="agency releases", source="S&P, Fitch, Moody's; MoF rating calendar; PAP", note=rat),
          "Central banks (ECB, Fed, BoE, CNB, MNB, NBR), peer CPI": dict(as_of=f"decisions and prints published by {WIN[R].split('-')[-1]}", published="release dates",
                                                                         source="ECB, Fed, BoE, CNB, MNB, NBR; Eurostat, BLS, ONS, CZSO, KSH, INS; Trading Economics, PAP, Reuters",
                                                                         note="Market pricing quoted with its own date; no quantified OIS pricing found for March 2021.")}
    au["WZ coupons"] = dict(as_of=f"coupons in force at {L} 2021 (no reset in March)", published="MoF rate notices 20 Nov 2020 and 20 Jan 2021", source="MoF rate notices",
                            note="WZ May/Nov lines 0.25% from 25 Nov 2020; WZ Jan/Jul lines 0.25% from 25 Jan 2021 (WIBOR 6M 0.25%). Next resets 25 May / 25 Jul 2021.")
    au["NOT used (unavailable point-in-time)"] = dict(as_of="", published="", source="",
                            note=("PLN IRS 7Y (not in the daily); Poland 5Y CDS " + ("(the Santander cell was frozen at 50bp, so it is not used)" if not v.get('cds5y') else "")
                                  + "; quantified ECB/BoE OIS pricing; official TBSP statistics (2021 communiques print the portfolio only); NBP purchase-offer announcement times (nbp.pl not reachable)."))
    if ge(R, '03-01'):
        au["Index portfolios"] = dict(as_of="26 Feb 2021 change (holdings 23 Feb)", published="24 Feb 2021", source="GPW Benchmark 'TBSP.Index (Komunikat)'",
                                      note="OK0423 enters TBSP.Index (17 bonds); PS0425, DS1030 up, DS1021 down. The communique has no statistics; 1-3Y/1-4Y buckets are replicas."
                                      + (" The 31 Mar change (29 Mar: DS1021 leaves; DS1030, OK0423 up) is quoted in text only." if ge(R, '03-30') else ""))
    nfa = dict(input=f"New facts {WIN[R]} 2021", as_of=WIN[R], published=WIN[R],
               source="PAP Biznes feed (strefainwestorow.pl), MoF, NBP, GUS, BGK, GPW Benchmark, Santander daily, ISBnews, Eurostat, BLS, Trading Economics, ECB/Fed/BoE/CNB/MNB/NBR, rating agencies",
               note="Facts placed in the window they were first published; PAP summary times are upper bounds.")
    od = dict(policy={'nbp_reference': 0.10, 'nbp_deposit': 0.0, 'nbp_lombard': 0.50,
                      'last_change': "28 May 2020 (-40bp to 0.10%, eff. 29 May 2020); held since, last on " + ("3 Mar 2021" if held else "3 Feb 2021"),
                      'next_mpc': "2021-04-07" if held else "2021-03-03"},
              facts=dict(policy=policy, macro=macro, calendar=calendar, core_policy={'_replace': True, '_value': cp}, core_cpi={'_replace': True, '_value': cc},
                         core_policy_note=note, core_text=core_text),
              quasi_takeaways=tk, audit_updates=au, new_facts_audit=nfa)
    adds = ops_add(R)
    if adds:
        od['mof_ops_add'] = adds
    return od


if __name__ == '__main__':
    OUT = {R: build(R) for R in DAYS}
    json.dump(OUT, open(IN / 'facts_days.json', 'w'), indent=1, ensure_ascii=False)
    print('ok', len(OUT))
