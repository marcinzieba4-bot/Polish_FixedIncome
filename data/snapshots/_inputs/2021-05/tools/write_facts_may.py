"""Per-day point-in-time narrative for the 30 Apr (entry seed) - 31 May 2021 reports -> SP/may/facts_days.json (merged into the day
specs by build_specs_may.py) and SP/may/seed_base.json (the `base` block of the entry seed spec).
Every statement sits in the window in which it was first published (research/facts_poland_1/2.json, facts_global.json, baseline_poland.json;
notes_*.md give sources and times). MoF offers only from their first dated mention (6 May switch: PAP 4 May 16:01 -> R 5 May; 21 May sale:
PAP 19 May 15:06 -> R 20 May). Results: 6 May switch (ISBnews 13:55 -> R 7 May), 21 May sale (PAP 11:35 -> R 24 May).
WZ May/Nov lines: 0.25% for 25 May-25 Nov 2021 (MoF notice 20 May, PDF 12:03/12:40) -> text from R 21 May, engine from the 26 May report.
Glapinski's conference was Fri 7 May 15:00 (-> R 10 May). Moody's affirmed A2/stable on Fri 30 Apr after the close (-> R 4 May)."""
import json, pathlib, re
HERE = pathlib.Path(__file__).resolve().parent
RES = HERE.parent / 'research'
SP = pathlib.Path('/tmp/claude-0/s/035869046389/scratchpad')
FX = json.load(open(RES / 'fixings.json'))['by_date']
IR = json.load(open(RES / 'curves_irs.json'))
P1 = json.load(open(RES / 'facts_poland_1.json'))
P2 = json.load(open(RES / 'facts_poland_2.json'))
G = json.load(open(RES / 'facts_global.json'))
WK_PL = {R: v.replace('Erste ', 'Erste Group ') for R, v in {**P1['digest'], **P2['digest']}.items()}
strip = lambda s: re.sub(r'^\d{1,2}(?: [A-Z][a-z]{2})?(?:-\d{1,2})? [A-Z][a-z]{2}(?: \([^)]*\))?: ', '', s)
AB = {R: strip(v) for R, v in G['digest'].items()}
GLOB = {R: v.strip() for R, v in G['glob'].items()}
FED, ECB, BOE = G['fed_pricing_by_R'], G['ecb_pricing'], G['boe_pricing']
DAYS = ['2021-04-30', '2021-05-04', '2021-05-05', '2021-05-06', '2021-05-07', '2021-05-10', '2021-05-11', '2021-05-12', '2021-05-13', '2021-05-14',
        '2021-05-17', '2021-05-18', '2021-05-19', '2021-05-20', '2021-05-21', '2021-05-24', '2021-05-25', '2021-05-26', '2021-05-27', '2021-05-28', '2021-05-31']
WINS = ['29 Apr', '30 Apr-3 May', '4 May', '5 May', '6 May', '7-9 May', '10 May', '11 May', '12 May', '13 May', '14-16 May', '17 May', '18 May', '19 May',
        '20 May', '21-23 May', '24 May', '25 May', '26 May', '27 May', '28-30 May']
WIN = dict(zip(DAYS, WINS))
ge = lambda R, md: R >= '2021-' + md
A = lambda d, ty, ti, no='', sd='': dict(date=d, type=ty, title=ti, note=no, source_date=sd)
MON = {'04': 'Apr', '05': 'May'}
lab = lambda C: f"{int(C[8:])} {MON[C[5:7]]}"


def latest(dct, R):
    k = max([kk for kk in dct if ge(R, kk)], default=None)
    return dct[k] if k else None


SW_TXT = (" 6 May switch: PLN 4.43bn sold (PS1026 2.90bn at 1.025%, DS1030 0.86bn at 1.687%, WZ1126 0.65bn, OK0423 0.02bn; demand 5.4bn) vs 4.24bn bought back"
          " (OK0521 2.16bn, PS0422 1.04bn, PS0721 0.81bn, DS1021 0.24bn), net +0.19bn.")
SALE_TXT = (" 21 May sale: PLN 4.00bn sold (offer 4bn) vs 7.89bn demand (cover 1.97) plus 0.57bn additional; OK0423 0.118%, PS1026 1.268%, DS1030 1.841%,"
            " WZ1126 at 100.21 and WZ1131 at 99.20.")

REGIME = {
    '04-30': "Regime: the Fed held on 28 Apr (Powell: not yet time to talk tapering) and the ECB keeps PEPP at a higher Q2 pace; UST10 1.68%, Bund ~-0.20% (13-month high); ",
    '05-04': "Regime: a euro-area double dip (Q1 -0.6%) with HICP up to 1.6%; ISM manufacturing 60.7 on input shortages; ",
    '05-05': "Regime: Yellen's remark that rates may have to rise (later walked back) hit equities; UST10 ~1.59%, Bund ~-0.20%; ",
    '05-07': "Regime: the BoE slowed gilt buying to GBP3.4bn a week (operational) and the CNB held, open to 2021 hikes; ",
    '05-10': "Regime: US payrolls +266k (978k expected) - ultra-loose for longer; UST10 ~1.51%, DXY 90.2; ",
    '05-12': "Regime: CZ (3.1%) and HU (5.1%) CPI surprises and a global equity sell-off; ",
    '05-13': "Regime: US CPI 4.2% (core 3.0%) lifted UST10 to 1.69% and Bund to -0.12%; taper bets for end-2021; ",
    '05-14': "Regime: Bund touched -0.10% (two-year high) as a Fed hike by December 2022 gets priced; ",
    '05-17': "Regime: the ECB account flags a June review of the PEPP pace; US retail sales flat; UST10 ~1.63%; ",
    '05-18': "Regime: the MNB's Virag says a June hike should be considered; OAT 0.30%, Bund ~-0.11%; ",
    '05-20': "Regime: the FOMC minutes open taper talk at upcoming meetings; crypto crash; UST10 1.68%, Bund -0.07% (two-year high); ",
    '05-24': "Regime: record flash PMIs while Lagarde says it is too early to discuss winding down PEPP; Brent ~$65; ",
    '05-25': "Regime: Bund back to ~-0.20% after Lagarde, UST10 1.61%; DXY near its yearly low; ",
    '05-26': "Regime: the MNB held and signalled proactive hikes; Fed doves see temporary inflation; DXY at a four-month low; ",
    '05-27': "Regime: Clarida says taper talk may begin at upcoming meetings; UST10 1.56%, a one-month low; ",
    '05-31': "Regime: US core PCE 3.1% (2.9% expected) revives early-taper bets; UST10 ~1.60%; ",
}

BGK = {'04-30': "BGK sold FPC on 15 Apr (PLN 1.73bn plus 0.13bn additional) and 27 Apr (3.04bn plus 0.07bn), mostly FPC0328.",
       '05-04': "BGK holds FPC tenders on 10 and 24 May, including the new floater FPC0631 (WIBOR 6M + 0.50%).",
       '05-07': "BGK offers the new floater FPC0631 and FPC1140 on 10 May (minimum PLN 1bn).",
       '05-11': "BGK sold PLN 4.19bn of the new floater FPC0631 on 10 May (demand ~5.2bn) plus 0.30bn additional.",
       '05-21': "BGK offers at least PLN 1bn of FPC0631 on 24 May, after 4.19bn plus 0.30bn on 10 May.",
       '05-25': "BGK sold PLN 2.10bn of FPC0631 on 24 May (demand 2.55bn) plus 0.11bn additional, after 4.19bn on 10 May."}
NBPQE = {'04-30': "NBP bought PLN 5.0bn on 29 Apr (DS1030 3.0bn; BGK FPC0328 0.13bn); programme PLN 123.8bn (POLGB 67.1bn, guaranteed 56.7bn).",
         '05-04': "NBP bought PLN 5.0bn on 29 Apr (programme PLN 123.8bn); May operations set for 12 and 26 May.",
         '05-13': "NBP bought PLN 7.97bn on 12 May, the most in 11 months (offer up to 10bn; DS1030 2.30bn, PS1024 1.54bn, PS1026 1.51bn); programme PLN 131.8bn; next 26 May.",
         '05-27': "NBP bought only PLN 2.03bn of BGK FPC0328/FPC0630 on 26 May and no POLGBs (up to 5bn announced); May purchases ~10bn (April 10.4bn)."}
MPCV = {'04-30': "Ancyparowicz (27 Apr): no hike before her term ends (Feb 2022); Gatnar (20 Apr): a 10-15bp hike in 2H21 warranted; Kochalski (15 Apr): 2022 unlikely to warrant hikes.",
        '05-05': "The PAP panel is unanimous for a 5 May hold; Gatnar (20 Apr) wants a 10-15bp hike in 2H21, Ancyparowicz (27 Apr) none before Feb 2022.",
        '05-06': "Pekao reads the statement change as a pre-hike shift (2022 hikes realistic); ING sees 2H22, PKO possibly end-2022; 14 of 19 PAP-surveyed houses expect 2022 hikes.",
        '05-10': "Glapiński (7 May): hikes probably around mid-2022 or a quarter earlier, only after QE ends; stable rates to the end of the MPC term most likely; CPI above 3.5% for months, supply-driven. April minutes: a reserve-ratio hike to 3.5% was rejected; some members eye 2H21 hikes.",
        '05-11': "Gatnar (10 May) wants gradual normalisation (CPI ~5% possible in June); Łon and Ancyparowicz see rates unchanged to the end of the term; Glapiński (7 May): hikes around mid-2022, after QE.",
        '05-13': "Kropiwnicki (12 May) will not back any hike before his term ends (Jan 2022); Gatnar (10 May) wants gradual normalisation; Glapiński (7 May): hikes around mid-2022, after QE.",
        '05-14': "Żyżyński (13 May) floats a one-off 10-15bp hike and an end to QE after restrictions lift; Gatnar a 10-15bp hike in June; Kropiwnicki: no hike before January 2022.",
        '05-17': "Łon (14-16 May): rates unchanged to the end of the term with permanent QE; Żyżyński and Gatnar (13 May): a one-off 10-15bp hike.",
        '05-18': "Gatnar (17 May) repeats the call for a 10-15bp signalling hike; Łon: rates unchanged to the end of the term.",
        '05-19': "Sura (18 May): no hike this term, inflation supply-driven, the November projection is key; Ancyparowicz: QE first, decisions possibly in July; Gatnar: a 10-15bp signalling hike.",
        '05-20': "Hardt (19 May): CPI will not fall below 3.5% in 2021, wants a 15bp hike soon; Sura (18 May): no hike this term.",
        '05-21': "April voting record (20 May): a reserve-ratio hike to 3.5% rejected 3-6 (Gatnar, Hardt, Zubelewicz for); Kochalski: no hikes this term; Hardt (19 May): a 15bp hike soon.",
        '05-24': "Kropiwnicki (21 May): hikes possible with a durable recovery, no second-round effects yet; April votes: a reserve-ratio hike rejected 3-6.",
        '05-25': "Łon (24 May): a hike now very risky, easing not excluded; Kropiwnicki (21 May): hikes possible with a durable recovery.",
        '05-26': "Hardt (25 May): a ~15bp signalling hike soon and the reserve ratio back to 3.5%, no need to end QE first; Łon: CPI transitory, no hikes.",
        '05-28': "Gatnar (27 May): CPI heading toward 5%, the MPC must change its rhetoric and then normalise; Hardt (25 May): a ~15bp hike soon."}
RISK = {'04-30': "10Y at ~1.70%, the highest since April 2020, despite NBP buying; risks: April flash CPI (30 Apr, 4.0% expected), the May supply plan and Moody's (30 Apr), the 5 May MPC.",
        '05-04': "April CPI surprised at 4.3% and the long end sold off ~20bp on the week; risks: PMI (4 May), the 5 May MPC, the 6 May switch, Supreme Court CHF rulings (7 and 11 May).",
        '05-05': "PMI disappointed and yields eased; risks: the 5 May MPC statement, the 6 May switch, the Supreme Court CHF rulings (7 and 11 May).",
        '05-06': "The MPC held but dropped its inflation-at-target line; risks: Glapiński (7 May 15:00), US payrolls (7 May), the 12 May NBP purchase and the Supreme Court CHF rulings.",
        '05-07': "The switch added a net 0.19bn; risks: Glapiński (7 May 15:00), the Supreme Court CHF ruling, US payrolls, the 12 May NBP purchase.",
        '05-10': "Glapiński guided to hikes around mid-2022, after QE; risks: the Supreme Court CHF session (11 May), US CPI (12 May), the 12 May NBP purchase, MPC hawks.",
        '05-12': "5Y hit a 13-month high and the market prices a hike already in 2021; risks: the size of the 12 May NBP purchase, US CPI (12 May), Q1 GDP and April CPI (14 May).",
        '05-13': "NBP bought 7.97bn while US CPI jumped to 4.2%; risks: MPC hawks, Q1 GDP and final April CPI (14 May), core CPI (17 May).",
        '05-14': "10Y touched ~1.95% and two MPC members float a one-off hike; risks: Q1 GDP and final CPI (14 May, 10:00), core CPI (17 May), the 21 May sale.",
        '05-17': "Polski Ład adds demand and inflation risk; risks: core CPI (17 May), the 21 May sale (offer due 19 May), the FOMC minutes (19 May).",
        '05-18': "10Y briefly above 2% and the Bund spread above 210bp; risks: MPC hawks (Gatnar, Hardt), the 21 May sale, the FOMC minutes (19 May).",
        '05-19': "Mid/long end firmer and the CHF ruling postponed; risks: the 21 May offer (19 May), April HICP, the FOMC minutes, US taper talk.",
        '05-20': "MoF offers only PLN 4bn on 21 May and the budget is in surplus; risks: April wages and the April voting record (20 May), US taper talk.",
        '05-21': "EUR/PLN broke 4.50 and supply is light; risks: the 21 May sale, April PPI (21 May), industry and retail (24 May), the 26 May NBP purchase.",
        '05-24': "The 21 May sale was covered ~2x; risks: April industry and retail (24 May), M3 (25 May), the 26 May NBP purchase, US core PCE (28 May).",
        '05-26': "OK0521 redeemed and the zloty near three-month highs; risks: the size of the 26 May NBP purchase, US core PCE (28 May), May flash CPI (31 May).",
        '05-27': "The NBP bought only BGK bonds on 26 May and the market reads a possible start of QE withdrawal; risks: May flash CPI (31 May, ~5% expected), the June supply plan, the 9 Jun MPC.",
        '05-28': "SPW sold off after the small NBP purchase (10Y 1.91%) and banks price hikes in 2021; risks: May flash CPI (31 May), the June plan (31 May), the 9 Jun MPC.",
        '05-31': "10Y eased 3bp on Friday after two days of rises; risks: May flash CPI (31 May, ~5% expected), the June supply plan, the 9 Jun MPC and the next NBP purchase."}
FIN = {'04-30': "MoF: ~60% of 2021 gross needs (PLN 283.6bn) financed at end-March, budget accounts PLN 112.3bn",
       '05-04': "MoF: ~65% of 2021 gross needs financed, cash ~PLN 119bn (Skuza, 30 Apr)",
       '05-07': "MoF: ~67% of 2021 gross needs financed after the 6 May switch",
       '05-10': "MoF: ~67% financed; budget accounts PLN 122.5bn at end-April, PLN 74.2bn left to redeem in 2021",
       '05-24': "MoF: ~71% of 2021 gross needs financed after the 21 May sale"}
RAT = {'04-30': "S&P A- stable (spring review 2 Apr), Fitch A- stable (19 Mar), Moody's A2 stable - review on 30 Apr after the close.",
       '05-04': "Moody's affirmed A2 stable (30 Apr, after the close); S&P A- stable (2 Apr); Fitch A- stable (19 Mar); autumn reviews not yet dated."}


def day(R):
    C = IR[R]['C']; w = FX[C]['wibor']; fra = IR[R]['fra']; L = lab(C); v = IR[R]
    x = round((w['3m'] - fra['9x12']) * 100 / 5) * 5
    pr = f"roughly {abs(x)}bp of NBP {'cuts' if x > 0 else 'hikes'}" if abs(x) >= 5 else "no net NBP move"
    fra_s = f"FRAs at the {L} close (1x4 {fra['1x4']:.2f}, 3x6 {fra['3x6']:.2f}, 6x9 {fra['6x9']:.2f}, 9x12 {fra['9x12']:.2f} vs WIBOR 3M {w['3m']:.2f}) price {pr} within 12 months."
    held = ge(R, '05-06')
    # ---------------- policy
    if held:
        V = ["The MPC held at 0.10% on 5 May but dropped the line that policy 'stabilises inflation at the target in the medium term'; CPI is seen above 3.5% in coming months; purchases and the FX-intervention option stay."]
    else:
        V = ["The MPC held at 0.10% on 7 Apr; Glapiński (9 Apr): rates most likely unchanged to the end of the MPC term (mid-2022), the NBP will not react to supply shocks; decision on Wed 5 May."]
    V.append(latest(MPCV, R))
    V.append(("April CPI 4.3% (final, 14 May; +0.8% m/m)" if ge(R, '05-17') else "April flash CPI 4.3% (30 Apr; 4.0% expected, +0.7% m/m)" if ge(R, '05-04')
              else "March CPI 3.2% (final); April flash due 30 Apr (4.0% expected)")
             + ("; core 3.9% in April (17 May)." if ge(R, '05-18') else "; core 3.9% in March."))
    V.append(latest(NBPQE, R))
    pricing = fra_s + " " + " ".join(V)
    policy = dict(nbp_reference=0.1, next_mpc_label="MPC next: 9 Jun" if held else "MPC next: 5 May", pricing_text=pricing, risk_text=latest(RISK, R))
    # ---------------- macro
    cpi = (dict(v=4.3, m="Apr (GUS final, 14 May; +0.8% m/m)" + ("; core 3.9%" if ge(R, '05-18') else "; core 3.9% (Mar)")) if ge(R, '05-17')
           else dict(v=4.3, m="Apr flash (GUS, 30 Apr; 4.0% expected); core 3.9% (Mar)") if ge(R, '05-04')
           else dict(v=3.2, m="Mar (GUS final, 15 Apr); core 3.9%"))
    proj = ("NBP March projection (8 Mar): CPI 3.1% / 2.8% / 3.2% (2021-23), GDP 4.1% / 5.4% / 5.4%, risks tilted down; next projection in July; "
            "NBP SPF (13 Apr): CPI 3.4% in 2021, reference rate 0.17% in 2022"
            + ("; Q1 GDP flash -1.2% y/y (+0.9% q/q sa; -1.3% expected, 14 May)" if ge(R, '05-17') else "; 2020 GDP -2.7%, Q1 2021 flash due 14 May (~-1% expected)")
            + ("; EC spring forecast (12 May): GDP 4.0% in 2021" if ge(R, '05-13') else "") + ".")
    fiscal = ("2021 central-budget deficit cap PLN 82.3bn"
              + ("; a ~PLN 9.2bn surplus after April" if ge(R, '05-20') else "; deficit after March ~PLN 3.4bn")
              + "; 2020 GG deficit 7.0% of GDP, debt 57.5%"
              + ("; convergence update: 2021 GG deficit 6.9% of GDP" if ge(R, '05-04') else "")
              + ("; EC (12 May): 2021 GG deficit 4.3%, debt 57.1%" if ge(R, '05-13') else "")
              + ("; Polski Ład (15 May): PLN 30k tax-free allowance, a 9% non-deductible health contribution, taxes from 2022" if ge(R, '05-17') else "")
              + ("; PM: Polski Ład costs PLN 40-60bn (~2% of GDP); Kościński: the 2021 deficit may undershoot the cap" if ge(R, '05-19') else "")
              + ("; EU own-resources (Recovery Fund) ratification passed by the Sejm (4 May)" if ge(R, '05-05') else "; the Sejm votes on the EU own-resources ratification on 4 May")
              + ("; ratified by the President (28-30 May)" if ge(R, '05-31') else "") + ".")
    frisk = latest(FIN, R) + "." + (SW_TXT if ge(R, '05-07') else "") + (SALE_TXT if ge(R, '05-24') else "") + " " + latest(RAT, R)
    base = (("The NBP held at 0.10% on 5 May (next 9 Jun)" if held else "The NBP is at 0.10% (held 7 Apr; decision 5 May)")
            + ("; April CPI 4.3% y/y" if ge(R, '05-04') else "; March CPI 3.2% y/y")
            + ("; Q1 GDP -1.2% y/y (flash)" if ge(R, '05-17') else "") + ". Ratings: "
            + ("Moody's A2 stable (affirmed 30 Apr), S&P A- stable, Fitch A- stable." if ge(R, '05-04') else "Moody's A2 stable (review 30 Apr), S&P A- stable, Fitch A- stable."))
    macro = dict(cpi=cpi, projection_text=proj, fiscal_text=fiscal, fiscal_risk_text=frisk, backdrop_text=base + " " + WK_PL[R] + " Abroad: " + AB[R])
    # ---------------- calendar
    if ge(R, '05-04'):
        plan = ("MoF May plan (30 Apr): a switch on 6 May (sells OK0423, PS1026, WZ1126, DS1030, WZ1131; buys back OK0521, PS0721, DS1021, PS0422) "
                "and one sale on 21 May (PLN 4-7bn in the same lines, possibly other WS/IZ); no T-bills.")
    else:
        plan = ("MoF Q2 plan (31 Mar): 3-5 sales of PLN 20-35bn in Q2 and 1-3 switches in May-June buying back 2021-22 maturities; auction dates 6 and 21 May, 11 and 24 Jun. "
                "April: 8 Apr PLN 5.0bn plus 0.41bn additional, 23 Apr 7.0bn plus 0.79bn (OK0423, PS1026, WZ1126, DS1030, WZ1131). The May plan is due 30 Apr.")
    if R in ('2021-05-05', '2021-05-06'):
        plan += " Switch offer (4 May): the plan's lines confirmed, no additions."
    if ge(R, '05-07'):
        plan += SW_TXT
    if R in ('2021-05-20', '2021-05-21'):
        plan += " 21 May offer (19 May): PLN 4bn (the bottom of the plan) in OK0423, PS1026, WZ1126, DS1030 and WZ1131."
    if ge(R, '05-24'):
        plan += SALE_TXT
    if ge(R, '05-26'):
        plan += " OK0521 (~PLN 5.5bn) was redeemed on 25 May."
    plan += " " + latest(BGK, R)
    if R == '2021-04-30':
        plan += " GPWB change effective 30 Apr (28 Apr): PS1026 enters TBSP.Index (17 bonds)."
    if ge(R, '05-28'):
        plan += " GPWB change of 31 May (27 May): no TBSP entries or exits; units up for PS1026, DS1030 and OK0423, down for PS0422. The June plan is due ~31 May."
    left = [s for s, need in (('6 May (switch)', '05-06'), ('21 May (sale)', '05-21')) if not ge(R, need) or R == f'2021-{need}']
    qe_left = [s for s, need in (('12 May', '05-12'), ('26 May', '05-26')) if (not ge(R, need) or R == f'2021-{need}') and ge(R, '05-04')]
    timing = ((f"Remaining May MoF operations: {', '.join(left)}. " if left else "May MoF supply is done (the 6 May switch, net +0.19bn, and PLN 4.0bn sold on 21 May plus 0.57bn additional). ")
              + (f"NBP outright purchases scheduled: {', '.join(qe_left)}. " if qe_left else ("" if R == '2021-04-30' else "Both May NBP purchases are done. "))
              + ("Next MPC 9 Jun (no projection): members are split between a 10-15bp signalling hike and no move this term." if held else "MPC decision 5 May: a hold is expected."))
    ev = []
    if R == '2021-04-30':
        ev += [A('2021-04-30', 'Data', 'GUS April flash CPI', '4.0% expected (PAP).', 'GUS calendar'),
               A('2021-04-30', 'Rating', "Moody's review of Poland (A2, stable)", 'After the close.', 'EU CRA calendar'),
               A('2021-04-30', 'Plan', 'MoF May supply plan', '', 'MoF practice')]
    ev += [A('2021-05-04', 'Data', 'Manufacturing PMI (April)', '', 'Markit calendar'),
           A('2021-05-05', 'MPC', 'MPC decision', 'Hold expected (PAP panel unanimous).' if ge(R, '05-05') else 'Hold expected.', 'NBP 2021 calendar'),
           A('2021-05-06', 'Auction', 'MoF switch auction' if ge(R, '05-04') else 'MoF auction (Q2 plan date)',
             'Sells OK0423, PS1026, WZ1126, DS1030, WZ1131; buys back OK0521, PS0721, DS1021, PS0422.' if ge(R, '05-04') else '',
             ('MoF offer, 4 May' if ge(R, '05-05') else 'MoF May plan, 30 Apr') if ge(R, '05-04') else 'MoF Q2 plan, 31 Mar'),
           A('2021-05-06', 'CB', 'BoE and CNB decisions', '', 'BoE/CNB calendars'),
           A('2021-05-07', 'Legal', 'Supreme Court (7 judges): CHF-loan questions', '', 'PAP, 29 Apr'),
           A('2021-05-11', 'Legal', 'Supreme Court full Civil Chamber: CHF loans', '', 'PAP, 29 Apr'),
           A('2021-05-12', 'Data', 'US CPI (April)', '', 'BLS calendar'),
           A('2021-05-14', 'Data', 'GUS Q1 GDP flash and final April CPI', '', 'GUS calendar'),
           A('2021-05-17', 'Data', 'NBP core inflation (April)', '', 'NBP calendar'),
           A('2021-05-19', 'CB', 'FOMC minutes (27-28 Apr)', '', 'Fed calendar'),
           A('2021-05-20', 'Data', 'GUS April wages and employment', '', 'GUS calendar'),
           A('2021-05-21', 'Auction', 'MoF sale auction PLN ' + ('4bn' if ge(R, '05-20') else '4-7bn'),
             'OK0423, PS1026, WZ1126, DS1030, WZ1131.' if ge(R, '05-20') else 'OK0423, PS1026, WZ1126, DS1030, WZ1131 (plan).',
             'MoF offer, 19 May' if ge(R, '05-20') else ('MoF May plan, 30 Apr' if ge(R, '05-04') else 'MoF Q2 plan, 31 Mar')),
           A('2021-05-24', 'Data', 'GUS April industry and retail sales', '', 'GUS calendar'),
           A('2021-05-25', 'Cash flow', 'OK0521 redemption; WZ May/Nov coupon reset',
             'New coupon 0.25% (MoF, 20 May).' if ge(R, '05-21') else 'WIBOR 6M average of 18-20 May.', 'MoF notice, 20 May' if ge(R, '05-21') else 'bond terms'),
           A('2021-05-25', 'CB', 'MNB decision', '', 'MNB calendar'),
           A('2021-05-31', 'Index', 'GPWB/TBSP periodic portfolio change', 'Communique (27 May): no TBSP entries or exits.' if ge(R, '05-28') else 'Maturity-window changes (see Index section).',
             'GPW Benchmark' + (', 27 May' if ge(R, '05-28') else ' rules')),
           A('2021-05-31', 'Data', 'GUS May flash CPI', '~5% expected.' if ge(R, '05-28') else '', 'GUS calendar'),
           A('2021-05-31', 'Plan', 'MoF June supply plan', '', 'MoF practice'),
           A('2021-06-09', 'MPC', 'MPC decision', '', 'NBP 2021 calendar'),
           A('2021-06-10', 'CB', 'ECB decision (staff projections; PEPP pace)', '', 'ECB calendar'),
           A('2021-06-16', 'CB', 'FOMC decision (SEP)', '', 'Fed calendar')]
    if ge(R, '05-04'):
        ev += [A('2021-05-12', 'NBP', 'NBP outright bond purchase', 'POLGB and guaranteed bonds.', 'NBP May schedule, 30 Apr'),
               A('2021-05-26', 'NBP', 'NBP outright bond purchase', 'POLGB and guaranteed bonds.', 'NBP May schedule, 30 Apr'),
               A('2021-05-10', 'Auction', 'BGK FPC tender', 'Incl. the new floater FPC0631.' if ge(R, '05-07') else '', 'BGK'),
               A('2021-05-24', 'Auction', 'BGK FPC tender', 'FPC0631, minimum PLN 1bn.' if ge(R, '05-21') else '', 'BGK')]
    if ge(R, '05-06'):
        ev.append(A('2021-05-07', 'MPC', 'Glapiński press conference', '15:00.', 'NBP, 5 May'))
    ev = sorted(ev, key=lambda e: (e['date'], e['type']))
    calendar = dict(plan_text=plan, timing_text=timing, events=ev)
    # ---------------- core: central banks, CPI
    poland_pricing = f"FRAs ~{abs(x)}bp of {'cuts' if x > 0 else 'hikes'} within 12M ({L} close)" if abs(x) >= 5 else f"FRAs: no net move within 12M ({L} close)"
    cp = {"Poland": dict(bank="NBP", rate=0.1, rate_disp="0.10", last="held 5 May 2021 (0.10%)" if held else "held 7 Apr 2021 (0.10%)", next="9 Jun 2021" if held else "5 May 2021",
                         stance=latest({'04-30': "On hold; QE ongoing", '05-06': "On hold; target line dropped", '05-10': "On hold; hikes after QE (mid-2022?)",
                                        '05-14': "On hold; hawks float a 10-15bp hike"}, R), tone="wait", pricing=poland_pricing),
          "Euro area": dict(bank="ECB depo", rate=-0.5, rate_disp="-0.50", last="held 22 Apr (PEPP at a higher Q2 pace)", next="10 Jun 2021",
                            stance="On hold; June review of the PEPP pace", tone="wait", pricing=ECB[R]),
          "United States": dict(bank="Fed", rate=0.125, rate_disp="0-0.25", last="held 28 Apr (11-0; QE $120bn/month)", next="15-16 Jun 2021",
                                stance="On hold; taper talk ahead" if ge(R, '05-20') else "On hold; no taper talk yet", tone="wait", pricing=FED[R]),
          "United Kingdom": dict(bank="BoE", rate=0.1, rate_disp="0.10", last="held 6 May (gilt buying slowed to GBP3.4bn/week)" if ge(R, '05-07') else "held 18 Mar (0.10%)",
                                 next="24 Jun 2021" if ge(R, '05-07') else "6 May 2021", stance="On hold; QE pace slowed" if ge(R, '05-07') else "On hold; QE ongoing", tone="wait", pricing=BOE[R]),
          "Czechia": dict(bank="CNB", rate=0.25, rate_disp="0.25", last="held 6 May (0.25%; open to 2021 hikes)" if ge(R, '05-07') else "held 24 Mar (0.25%)",
                          next="23 Jun 2021" if ge(R, '05-07') else "6 May 2021", stance="On hold; hikes later in 2021 possible", tone="wait", pricing="no pricing found"),
          "Hungary": dict(bank="MNB", rate=0.6, rate_disp="0.60", last="held 25 May (0.60%; proactive hikes signalled)" if ge(R, '05-26') else "held 27 Apr (0.60%)",
                          next="22 Jun 2021" if ge(R, '05-26') else "25 May 2021", stance="On hold; a June hike signalled" if ge(R, '05-26') else ("On hold; Virag: a June hike to be considered" if ge(R, '05-18') else "On hold; ready to act on inflation"),
                          tone="avoid" if ge(R, '05-26') else "wait", pricing="no pricing found"),
          "Romania": dict(bank="BNR", rate=1.25, rate_disp="1.25", last="held 12 May (1.25%)" if ge(R, '05-13') else "held 15 Mar (1.25%)", next="Jul 2021" if ge(R, '05-13') else "12 May 2021",
                          stance="On hold", tone="wait", pricing="not found")}
    cc = {"Poland": dict(v=4.3, m="Apr" + ("" if ge(R, '05-17') else " flash")) if ge(R, '05-04') else dict(v=3.2, m="Mar"),
          "Euro area": dict(v=1.6, m="Apr (core 0.7)") if ge(R, '05-20') else (dict(v=1.6, m="Apr flash (core 0.8)") if ge(R, '05-04') else dict(v=1.3, m="Mar (core 0.9)")),
          "United States": dict(v=4.2, m="Apr (core 3.0)") if ge(R, '05-13') else dict(v=2.6, m="Mar (core 1.6)"),
          "United Kingdom": dict(v=1.5, m="Apr (core 1.3)") if ge(R, '05-20') else dict(v=0.7, m="Mar (core 1.1)"),
          "Czechia": dict(v=3.1, m="Apr") if ge(R, '05-12') else dict(v=2.3, m="Mar"),
          "Hungary": dict(v=5.1, m="Apr") if ge(R, '05-12') else dict(v=3.7, m="Mar"),
          "Romania": dict(v=3.24, m="Apr") if ge(R, '05-14') else dict(v=3.05, m="Mar")}
    note = ("Real rate = policy rate − latest CPI. Fed rate = midpoint of the range. Sources: ECB 22 Apr, Fed 28 Apr, BoE " + ("6 May" if ge(R, '05-07') else "18 Mar")
            + ", CNB " + ("6 May" if ge(R, '05-07') else "24 Mar") + ", MNB " + ("25 May" if ge(R, '05-26') else "27 Apr") + ", BNR " + ("12 May" if ge(R, '05-13') else "15 Mar")
            + ", NBP " + ("5 May" if held else "7 Apr") + "; CPI releases (GUS, Eurostat, BLS, ONS, CZSO, KSH, INS) published by the info cut-off. "
            "Pricing labels quote their own publication dates (TE/PAP descriptions; no futures quotes found in window sources).")
    good = v.get('cds5y') is not None and v.get('pl_bund_10y') is not None
    spr = (f" Poland's 5Y CDS was {v['cds5y']}bp and the 10Y spread to Bunds {v['pl_bund_10y']}bp (Santander daily, {L} close)." if good else "")
    regime = latest(REGIME, R) + (f"the NBP {'held at 0.10% on 5 May' if held else 'is at 0.10% (decision 5 May)'} while FRAs price {pr}; the ECB deposit rate is -0.50%, the Fed 0-0.25%, "
                                  f"the BoE 0.10%, the CNB 0.25% and the MNB 0.60%" + (" (proactive hikes signalled on 25 May)." if ge(R, '05-26') else "."))
    core_text = regime + spr + " " + GLOB[R]
    tk = ["<b>Guaranteed FPC/PFR fixed lines trade ~{lo}-{hi}bp over the POLGB curve</b> (average {avg}bp); widest ASW {widest} at {widest_asw}bp. Same State Treasury guarantee as POLGBs.",
          "<b>Best pickup: {best}</b> ({best_sp}bp vs POLGB). The NBP buys BGK and PFR lines in its outright purchases, which supports the guaranteed curve; liquidity is the cost.",
          "<b>Supply:</b> " + latest(BGK, R),
          "<b>Use auctions, not Catalyst:</b> trades are small retail lots and several PFR lines have not traded on Catalyst at all."]
    lede = (f"BGK bonds for the COVID-19 Response Fund (FPC) and PFR bonds carry an explicit State Treasury guarantee, i.e. the same credit as POLGBs. Prices are thin Catalyst closes ({lab(C)} 2021; "
            "lines without any Catalyst trade are listed unpriced), so levels are indicative. Spread vs POLGB = yield minus the fitted POLGB curve for the same cash flows; ASW = yield minus PLN IRS.")
    mof_asof = latest({'04-30': "23 Apr 2021 sale", '05-07': "6 May 2021 switch", '05-24': "21 May 2021 sale"}, R)
    au = {"MoF auctions & switch results": dict(as_of=mof_asof, published="auction days", source="MoF wholesale-bond database (rows whose same-day release PAP/ISBnews confirm); MoF/PAP communiques",
                                                note=("May plan (30 Apr): one switch and one sale, no T-bills. " if ge(R, '05-04') else "Q2 plan (31 Mar). ") + "MoF offers are used only from their first dated mention."),
          "NBP rates, MPC comments, 2021 MPC schedule": dict(as_of=("5 May 2021 decision (hold)" if held else "7 Apr 2021 decision (hold)") + "; comments to " + WIN[R],
                                                             published="<= " + WIN[R].split('-')[-1], source="NBP/MPC; PAP/Bloomberg/press interviews (first dated mention)", note=""),
          "NBP asset purchases": dict(as_of=latest({'04-30': "29 Apr 2021 operation", '05-13': "12 May 2021 operation", '05-27': "26 May 2021 operation"}, R), published="operation days (PAP)",
                                      source="NBP structural open-market operations via PAP", note="Announcement times not established (nbp.pl unavailable); sizes from PAP the same day."),
          "Bank views": dict(as_of=f"to {WIN[R]}", published=f"<= {WIN[R].split('-')[-1]}", source="PKO, Pekao, ING, Millennium, mBank, Santander, Credit Agricole, BNP; PAP", note="Only commentary published by the info cut-off."),
          "CPI, core CPI, GDP, NBP projection": dict(as_of=("Apr 2021 CPI final" if ge(R, '05-17') else "Apr 2021 CPI flash" if ge(R, '05-04') else "Mar 2021 CPI final")
                                                     + ("; core Apr" if ge(R, '05-18') else "; core Mar") + ("; Q1 GDP flash" if ge(R, '05-17') else "; 2020 GDP") + "; NBP March projection",
                                                     published="15 Apr (Mar CPI)" + (", 30 Apr (flash)" if ge(R, '05-04') else "") + (", 14 May (final CPI, GDP)" if ge(R, '05-17') else "")
                                                     + (", 17 May (core)" if ge(R, '05-18') else "") + ", 8 Mar (projection)", source="GUS, NBP", note="Projection bands not captured (nbp.pl unavailable)."),
          "Ratings & 2021 review calendar": dict(as_of=f"to {WIN[R]}", published="agency releases", source="S&P, Fitch, Moody's; PAP; Polskie Radio", note=latest(RAT, R)),
          "Central banks (ECB, Fed, BoE, CNB, MNB, BNR), peer CPI": dict(as_of=f"decisions and prints published by {WIN[R].split('-')[-1]}", published="release dates",
                                                                         source="ECB, Fed, BoE, CNB, MNB, BNR; Eurostat, BLS, ONS, CZSO, KSH, INS; Trading Economics, PAP", note="Market pricing quoted with its own date."),
          "MoF supply plan, financing, cash": dict(as_of=("May 2021 plan (30 Apr)" if ge(R, '05-04') else "Q2 2021 plan (31 Mar)") + "; " + latest(FIN, R).replace("MoF: ", ""),
                                                   published="30 Apr 2021" if ge(R, '05-04') else "31 Mar 2021", source="MoF via PAP / gov.pl", note="")}
    if ge(R, '05-04'):
        au["Index portfolios"] = dict(as_of="30 Apr 2021 change (holdings 27 Apr)", published="28 Apr 2021 (17:24)", source="GPW Benchmark 'Portfele obligacji' communique (TBSP.Index only)",
                                      note="PS1026 enters TBSP.Index (17 bonds); the 1-3Y/1-4Y buckets are rule-based replicas (no official sub-indices in 2021)."
                                      + (" The 31 May communique (27 May: no entries or exits) is quoted in text only." if ge(R, '05-28') else ""))
    if ge(R, '05-21'):
        au["WZ coupons"] = dict(as_of="period from 25 May 2021 (WZ1122-WZ1131 May/Nov lines: 0.25%); Jan/Jul lines 0.25% from 25 Jan", published="20 May 2021 (PDF 12:03)",
                                source="MoF rate notice (WIBOR 6M 18-20 May: 0.25/0.25/0.25)",
                                note="Applied in the floater engine from the 25 May close." + (" OK0521 matured on 25 May." if ge(R, '05-26') else ""))
    nfa = dict(input=f"New facts {WIN[R]} 2021", as_of=WIN[R], published=WIN[R],
               source="PAP Biznes (strefainwestorow.pl), ISBnews, MoF, NBP, GUS, BGK, GPW Benchmark, Santander/PKO/ING/Pekao/Millennium research, Trading Economics, ECB/Fed/BoE/CNB/MNB/BNR, rating agencies",
               note="Facts placed in the window they were first published; PAP summary times are upper bounds.")
    od = dict(policy={'nbp_reference': 0.1, 'nbp_deposit': 0.0, 'nbp_lombard': 0.5,
                      'last_change': "28 May 2020 (-40bp to 0.10%, eff. 29 May 2020); held since, last on " + ("5 May 2021" if held else "7 Apr 2021"),
                      'next_mpc': "2021-06-09" if held else "2021-05-05"},
              facts=dict(policy=policy, macro=macro, calendar=calendar, core_policy={'_replace': True, '_value': cp}, core_cpi={'_replace': True, '_value': cc},
                         core_policy_note=note, core_text=core_text),
              quasi_takeaways=tk, quasi_lede=lede, audit_updates=au, new_facts_audit=nfa)
    return od


AUDIT_EXTRA = ["MoF supply plan, financing, cash", "NBP rates, MPC comments, 2021 MPC schedule", "NBP asset purchases", "Bank views", "CPI, core CPI, GDP, NBP projection",
               "Ratings & 2021 review calendar", "Central banks (ECB, Fed, BoE, CNB, MNB, BNR), peer CPI"]
if __name__ == '__main__':
    OUT = {R: day(R) for R in DAYS}
    (SP / 'may').mkdir(parents=True, exist_ok=True)
    json.dump({R: v for R, v in OUT.items() if R != '2021-04-30'}, open(SP / 'may/facts_days.json', 'w'), indent=1, ensure_ascii=False)
    s = OUT['2021-04-30']
    import importlib.util
    spec = importlib.util.spec_from_file_location('seed', HERE.parents[4] / 'src/seed_snapshot.py'); sd = importlib.util.module_from_spec(spec)
    import sys; sys.path.insert(0, str(HERE.parents[4] / 'src')); spec.loader.exec_module(sd)
    audit = [dict(a) for a in sd.DEFAULT_AUDIT]
    for a in audit:
        if a['input'] == 'BGK FPC prices & plans':
            a['source'] = 'Catalyst daily statistics (GPW); BGK/PFR issue data'
        if a['input'] == 'NOT used (unavailable point-in-time)':
            a.update(note="NBP projection fan bands (nbp.pl unavailable); futures/OIS-based Fed, ECB, BoE pricing (none found in window sources); official TBSP index statistics (not in the 2021 communiques); never-traded PFR lines' Catalyst reference prices.")
    nu = audit.pop()
    for name in AUDIT_EXTRA:
        audit.append(dict(input=name, as_of="", published="", source="", note=""))
    for a in audit:
        if a['input'] in s['audit_updates']:
            a.update(s['audit_updates'][a['input']])
    audit.append(nu)
    f = s['facts']
    base = dict(facts=dict(policy=f['policy'], macro=f['macro'], calendar=f['calendar'], core_policy=f['core_policy']['_value'], core_cpi=f['core_cpi']['_value'],
                           core_policy_note=f['core_policy_note'], core_text=f['core_text'], audit=audit),
                market_inputs={}, core_inputs={'hedge_note': "The FX-implied PLN rate may differ from WIBOR 1Y (bank credit premium, FX-swap basis), so treat these pickups as indicative"},
                quasi_inputs=dict(lede=s['quasi_lede'], takeaways_html=s['quasi_takeaways'],
                                  sources="Catalyst daily statistics (GPW) for C; BGK FPC and PFR issue data (2021 master, quasi_master.json); BGK/PAP tender results; yields recomputed with each bond's coupon schedule."),
                floaters=dict(cpi_scenarios={"2.5% (NBP target)": 2.5, "3.5% (top of the band)": 3.5, "4.5%": 4.5},
                              _sources="IZ0823 scenarios: NBP target 2.5%, the 3.5% top of the tolerance band (central; CPI was 3.2% in March, 4.0% expected for April), 4.5%."))
    json.dump(dict(base=base, policy=s['policy'], new_facts_audit=s['new_facts_audit']), open(SP / 'may/seed_base.json', 'w'), indent=1, ensure_ascii=False)
    print('ok', len(OUT), 'days; seed base written')
