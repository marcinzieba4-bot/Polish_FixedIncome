"""Per-day point-in-time narrative for the 29 Jan (entry seed) and 1-26 Feb 2021 reports -> SP/feb/facts_days.json (merged into the specs by
build_specs_feb.py) and SP/feb/seed_base.json (the seed's base block).
Every statement sits in the window in which it was first published (research/facts_poland_*.json, facts_global_*.json, base.json, notes_*.md).
MoF offers only from their first dated mention (4 Feb switch: PAP 2 Feb 18:40 -> R 3 Feb; 18 Feb sale: ISBnews 16 Feb 15:19 -> R 17 Feb).
MoF results (4 Feb switch, 18 Feb sale + additional sale, 17 and 22 Feb non-market OK0423 transfers) enter via mof_ops_add from the master rows:
pit_snapshot keeps a row only when its date <= C, i.e. from the next report (same-day releases confirmed by ISBnews/PAP).
No WZ reset in February (WZ Jan/Jul lines reset 25 Jan, pre-window). TBSP change of 29 Jan loaded by the 1 Feb spec (index_portfolios)."""
import copy, json, pathlib
SP = pathlib.Path('/tmp/claude-0/s/889148265314/scratchpad')
REPO = pathlib.Path('/home/user/Polish_FixedIncome')
RES = REPO / 'data/snapshots/_inputs/2021-02/research'
J = SP / 'feb'
B = json.load(open(RES / 'base.json'))
FX = json.load(open(RES / 'fixings.json'))['by_date']
CV = {**json.load(open(RES / 'curves_pap_1.json')), **json.load(open(RES / 'curves_pap_2.json'))}
P1, P2 = json.load(open(RES / 'facts_poland_1.json')), json.load(open(RES / 'facts_poland_2.json'))
G1, G2 = json.load(open(RES / 'facts_global_1.json')), json.load(open(RES / 'facts_global_2.json'))
WK_PL = {**P1['digest'], **P2['digest']}
AB = {**G1['digest'], **G2['digest']}
GL = {**G1['glob'], **G2['glob']}
MASTER = json.load(open(REPO / 'data/snapshots/_inputs/2021-master/mof_operations_master.json'))
CAL = json.load(open(REPO / 'data/snapshots/_inputs/2021-master/calendar_2021.json'))['reports']
ROWS = [r for r in CAL if '2021-01-29' <= r['R'] <= '2021-02-26']
DAYS = [r['R'] for r in ROWS]
CUT = {r['R']: r['C'] for r in ROWS}
WIN = {r['R']: r['window_from'] + '..' + r['window_to'] for r in ROWS}
MON = {'01': 'Jan', '02': 'Feb', '03': 'Mar'}
lab = lambda d: f"{int(d[8:])} {MON[d[5:7]]}"


def wlab(R):
    r = next(x for x in ROWS if x['R'] == R)
    a, b = r['window_from'], r['window_to']
    return lab(a) if a == b else (f"{int(a[8:])}-{lab(b)}" if a[5:7] == b[5:7] else f"{lab(a)}-{lab(b)}")


def ge(R, md):  # R on or after 2021-MM-DD given as 'MMDD'
    return R >= f"2021-{md[:2]}-{md[2:]}"


def latest(dct, R):
    k = max([kk for kk in dct if ge(R, kk)], default=None)
    return dct[k] if k else None


A = lambda dt_, ty, ti, no='', sd='': dict(date=dt_, type=ty, title=ti, note=no, source_date=sd)

# ---------------- MoF operations of the month (master rows; kept by pit_snapshot only once date <= C)
OPS_ADD = [o for o in MASTER if '2021-01-29' <= o['date'] <= '2021-02-25']
SW_TXT = (" 4 Feb switch (results 4 Feb): PLN 4.51bn sold (demand 5.71bn) vs 4.52bn bought back (OK0521 2.44bn, PS0421 1.26bn, PS0721 0.55bn, DS1021 0.27bn);"
          " OK0423 0.54bn at par (0.000%, the first zero yield at a MoF auction), PS0425 2.45bn at 0.378%, DS1030 0.67bn at 1.206%, WZ1126 0.46bn, WZ1131 0.39bn;"
          " ~51% of 2021 borrowing needs financed.")
SALE_TXT = (" 18 Feb sale (results 18 Feb 11:54): PLN 5.40bn vs 7.85bn demand (cover 1.45; offer 4-6bn) plus 0.50bn additional; debut PS1026 2.31bn at 0.750%,"
            " DS1030 1.40bn at 1.349%, OK0423 0.22bn at 0.054%, WZ1126 1.06bn, WZ1131 0.42bn; ~53% of 2021 needs financed.")


def fra_text(R):
    C = CUT[R]; w = FX[C]['wibor']; fra = CV[R]['fra']
    x = round((w['3m'] - fra['9x12']) * 100 / 5) * 5
    pr = f"roughly {abs(x)}bp of NBP {'cuts' if x > 0 else 'hikes'}" if abs(x) >= 10 else "no net NBP move (bid-side FRAs within ~5bp of WIBOR 3M)"
    s = (f"FRAs at the {lab(C)} close (1x4 {fra['1x4']:.2f}, 3x6 {fra['3x6']:.2f}, 6x9 {fra['6x9']:.2f}, 9x12 {fra['9x12']:.2f} vs WIBOR 3M {w['3m']:.2f}) "
         f"price {pr} within 12 months; IRS 2Y {CV[R]['irs']['2']:.2f}%, 10Y {CV[R]['irs']['10']:.2f}% (bid).")
    return s, x


def build_day(R):
    d = R[5:7] + R[8:]; C = CUT[R]
    fra_s, x = fra_text(R)
    held = ge(R, '0204')
    # ---------------- policy
    V = []
    if held:
        V.append("The MPC held at 0.10% on 3 Feb (deposit 0.00%, lombard 0.50%) with an unchanged statement: the NBP may use FX interventions and keeps buying POLGBs and guaranteed BGK/PFR bonds.")
    else:
        V.append("The MPC held at 0.10% on 13 Jan and for the first time said the NBP may use FX interventions; Glapiński (15 Jan) allows a cut, even below zero, and a return to large-scale QE. Next decision Wed 3 Feb (one-day meeting): a hold is expected.")
    V.append(latest({'0129': "Łon (25 Jan): no cut needed to end-2022; Hardt (21 Jan): no room to cut; Zubelewicz (26 Jan): hike odds 'zero'.",
                     '0204': "Economists see rates unchanged through 2022 (Credit Agricole: first hike in Q1 2023); the market is expected to keep testing the NBP's FX resolve.",
                     '0208': "Glapiński (5 Feb): stable rates most likely for quarters, cuts not excluded, but 'we do not rule out hikes' if needed; CPI may slightly exceed 2.5% from Q2. January minutes: most members open to cuts only on a marked deterioration.",
                     '0209': "After Glapiński the 2Y repriced (PS0123 0.11%, +7bp); Łon (8 Feb): very low rates at least to end-2022; Ancyparowicz: no sign CPI rises much above 2.5%.",
                     '0211': "Pekao (10 Feb): hikes within two years priced fast after Glapiński (5Y IRS +~40bp), partial reversal likely; Kochalski: stability is the baseline, a cut not excluded.",
                     '0212': "Hardt (11 Feb): no cut in any scenario, a very cautious hike hard to exclude if the recovery continues; Kochalski: stability the baseline.",
                     '0216': "Kightley (15 Feb): FX intervention remains possible, the NBP does not want a strong procyclical zloty; banks expect no policy change after January CPI.",
                     '0218': "The NBP's 17 Feb outright buy took PLN 1.05bn of POLGBs (of 3.36bn offered); Szpunar (NBP): negative real rates justified.",
                     '0219': "Zyżyński (18 Feb): rates unchanged for several quarters, a 0.1pt cut not excluded, EUR/PLN should not go much below 4.50; Kropiwnicki: cuts inadvisable, a cautious 2H21 hike possible if inflation risks materialise.",
                     '0222': "MPC split: Gatnar (via Santander, 19 Feb) floats a hike to 0.5% in 2H21; Kropiwnicki: cuts inadvisable; Zyżyński: a 0.1pt cut not excluded.",
                     '0223': "MPC voices diverge: Łon (22 Feb) says another cut may be needed this year; Kropiwnicki repeats cuts are inadvisable; Gatnar floats a 2H21 hike.",
                     '0224': "Zubelewicz (23 Feb): a cut is possible any time if employment falls clearly, further steps to weaken the zloty possible; Łon: a cut may be needed; Gatnar: a 2H21 hike.",
                     '0226': "MPC split between a 2H21 hike (Gatnar, Kropiwnicki) and a possible cut (Łon, Zubelewicz); next decision 3 Mar with the March projection; 3 Feb minutes not yet out."}, R))
    V.append(("January CPI 2.7% (GUS flash, 15 Feb; 2.4% expected, +1.2% m/m; preliminary, on 2019 weights - final on the 2021 basket in March)" if ge(R, '0216')
              else "December CPI 2.4% (final, 15 Jan)" + ("; no January flash this year (basket re-weighting), first print 15 Feb" if ge(R, '0202') else ""))
             + "; core 3.7% (Dec)" + ("; banks see January core near 4%" if ge(R, '0217') else "") + ".")
    pricing = fra_s + " " + " ".join(V)
    risk = latest({'0129': "Risks: the 3 Feb MPC (FX-intervention and negative-rate language), EUR/PLN ~4.55, the MoF February plan (29 Jan), lockdown extended to 14 Feb, US yields ~1.05%.",
                   '0201': "February supply is light (one switch, one 4-7bn sale); risks: the 3 Feb MPC, the 4 Feb switch, EUR/PLN at 4.53 and US reflation (UST10 1.11%).",
                   '0203': "EUR/PLN broke 4.50 (4.48, lowest since mid-December) and the market tests the NBP; risks: the 3 Feb MPC statement, the 4 Feb switch, US yields.",
                   '0204': "The MPC held and repeated its FX-intervention line; risks: the 4 Feb switch, Glapiński's conference (5 Feb 14:00), US payrolls, UST10 1.15%.",
                   '0205': "The switch went smoothly (OK0423 at 0%); risks: Glapiński (5 Feb 14:00), US payrolls and the $1.9tn package, core yields rising.",
                   '0208': "Glapiński did not rule out hikes and the curve sold off with core markets; risks: hike repricing at the short end, UST10 ~1.19%, Brent ~$60.",
                   '0209': "Hike pricing moved into the 2Y; risks: further front-end repricing, US CPI (10 Feb), core yields and reflation.",
                   '0211': "US CPI was soft but global yields keep rising (German 30Y >0%); risks: hike pricing after Glapiński, Q4 GDP (12 Feb), January CPI (15 Feb).",
                   '0215': "Mid/long POLGBs +5bp on Friday with core markets; risks: January CPI (15 Feb, first print on the new basket), the 18 Feb sale, UST10 1.20%.",
                   '0216': "January CPI 2.7% beat 2.4%; risks: core-market sell-off (Bund -0.38%), the 18 Feb sale with the PS1026 debut, the NBP's 17 Feb purchase.",
                   '0217': "UST10 jumped to 1.30% and POLGB 10Y to 1.39%; risks: the 18 Feb sale (4-6bn), the NBP purchase (17 Feb), the FOMC minutes.",
                   '0218': "The NBP bought only PLN 1.05bn; risks: the 18 Feb sale, US data, the reflation trade (UST10 ~1.29%).",
                   '0219': "The sale was covered 1.45x and February supply is done; risks: global reflation (Brent $65), MPC hawks, the zloty at 4.49-4.51.",
                   '0222': "UST10 1.34%, highest since February 2020; risks: core yields, Powell's testimony (23-24 Feb), the third COVID wave.",
                   '0223': "Lagarde is 'closely monitoring' yields; risks: Powell (23-24 Feb), the third wave (restrictions), MPC divergence.",
                   '0224': "Powell stayed dovish and POLGBs held; risks: UST10 1.37%, the third wave, the 26 Feb TBSP change and the March plan.",
                   '0225': "Cases hit 12.1k and restrictions were extended; risks: UST10 1.38% and Brent $66.8, the TBSP change after 26 Feb, the March plan (~26 Feb).",
                   '0226': "A global bond rout lifted DS1030 to 1.52% (highest since May 2020) and EUR/PLN above 4.51; risks: further core-market selling, the March plan, the 3 Mar MPC and projection."}, R)
    policy = dict(nbp_reference=0.1, next_mpc_label="MPC next: 3 Mar" if held else "MPC next: 3 Feb", pricing_text=pricing, risk_text=risk)
    # ---------------- macro
    if ge(R, '0216'):
        cpi = dict(v=2.7, m="Jan flash (GUS, 15 Feb; 2.4% expected; preliminary, 2019 weights); core 3.7% (Dec)")
    else:
        cpi = dict(v=2.4, m="Dec 2020 (GUS final, 15 Jan; +0.1% m/m); core 3.7% (Dec); 2020 average 3.4%")
    proj = ("NBP November 2020 projection (constant rates): CPI 3.4% / 2.6% / 2.7% (2020-22), core 3.9% / 2.8% / 3.0%, GDP -3.5% / 3.1% / 5.7%; the March projection follows the 3 Mar MPC; "
            "NBP survey of forecasters (19 Jan): CPI 2.5%, GDP 3.8% in 2021")
    proj += ("; 2020 GDP -2.8% (GUS preliminary, 29 Jan)" if ge(R, '0201') else "; GUS's preliminary 2020 GDP is due 29 Jan (MoF/PM signal ~-3%)")
    proj += ("; IMF Article IV (8 Feb): GDP 2.7% in 2021, keep policy accommodative, prefer QE to FX intervention" if ge(R, '0209') else "")
    proj += ("; EC winter forecast (11 Feb): GDP 3.1% / 5.1%, HICP 2.3% / 2.9% (2021-22)" if ge(R, '0212') else "")
    proj += ("; Q4 GDP flash -2.8% y/y, -0.7% q/q (12 Feb; -3.0% expected)" if ge(R, '0215') else "; Q3 2020 GDP -1.5% y/y")
    proj += ("; January industry +0.9% y/y, PPI 0.7%, retail sales -6.0%, corporate wages +4.8%, employment -2.0% (sample change)" if ge(R, '0222') else
             "; January industry +0.9% y/y, PPI 0.7%, corporate wages +4.8%" if ge(R, '0219') else
             "; January corporate wages +4.8% y/y, employment -2.0% (sample change)" if ge(R, '0218') else "")
    proj += "."
    fiscal = ("2021 budget act signed 28 Jan: central deficit cap PLN 82.3bn (GDP 4.0%, CPI 1.8% assumed; GG deficit ~5.9% of GDP); gross borrowing needs PLN 283.6bn in the draft"
              + ("; 2020 central deficit PLN 85.0bn (77.7% of the amended plan, MoF 10 Feb)" if ge(R, '0211') else "; 2020 central deficit 'closer to PLN 90bn' (Skuza, 11 Jan; PM 3 Feb: ~84bn)" if ge(R, '0204') else "; 2020 central deficit 'closer to PLN 90bn' (Skuza, 11 Jan)")
              + ("; Q3 2020 GG deficit 2.9% of GDP (MoF, 1 Feb)" if ge(R, '0202') else "")
              + ("; KPO consultations from 26 Feb, Poland's RRF envelope EUR 23.1bn grants" if ge(R, '0215') and not ge(R, '0217') else "; RRF: EUR 24.9bn grants and 34.3bn loans for Poland, KPO consultations from 26 Feb" if ge(R, '0217') else "")
              + ". Off-budget COVID spending runs via BGK's COVID-19 Response Fund (FPC bonds) and PFR's Financial Shield (PFR bonds).")
    fin = latest({'0129': "2021 borrowing needs ~42% financed after the 22 Jan sale; budget accounts PLN 70.4bn at end-December",
                  '0201': "2021 borrowing needs ~42% financed; liquid reserve ~PLN 95bn at end-January (Skuza, 29 Jan)",
                  '0205': "2021 borrowing needs ~51% financed after the 4 Feb switch; ~PLN 95bn of liquidity at end-January",
                  '0208': "2021 borrowing needs ~51% financed after the 4 Feb switch; budget accounts PLN 97.5bn at end-January, 122.2bn of debt maturing in the rest of 2021 (MoF Informacja, 5 Feb)",
                  '0219': "2021 borrowing needs ~53% financed after the 18 Feb sale; budget accounts PLN 97.5bn at end-January (MoF, 5 Feb)"}, R)
    nonres = "non-residents +1.4bn in December to PLN 133.8bn (17.1%; MoF, 29 Jan)" if ge(R, '0201') else None
    rat = "Ratings: S&P A- stable, Fitch A- stable, Moody's A2 stable; the agencies' 2021 calendars have no Poland review before Fitch on 19 Mar (then S&P 2 Apr, Moody's 30 Apr)."
    frisk = fin + (f"; {nonres}" if nonres else "") + ". " + rat
    if ge(R, '0216'):
        cpi_b = "January CPI 2.7% y/y (flash)"
    else:
        cpi_b = "December CPI 2.4% y/y, core 3.7%"
    base_b = (("The NBP held at 0.10% on 3 Feb (next decision 3 Mar, with the March projection)" if held else "The NBP held at 0.10% on 13 Jan (next decision 3 Feb)")
              + f"; {cpi_b}; " + ("Q4 GDP -2.8% y/y (flash)" if ge(R, '0215') else "2020 GDP -2.8% (preliminary)" if ge(R, '0201') else "Q3 GDP -1.5% y/y")
              + ". Ratings: S&P A- stable, Fitch A- stable, Moody's A2 stable.")
    macro = dict(cpi=cpi, projection_text=proj, fiscal_text=fiscal, fiscal_risk_text=frisk, backdrop_text=base_b + " " + WK_PL[R] + " Abroad: " + AB[R])
    # ---------------- calendar
    if not ge(R, '0201'):
        plan = B['facts']['calendar']['plan_text']
    else:
        plan = ("MoF February plan (29 Jan): a switch on 4 Feb (sells OK0423, PS0425, WZ1126, DS1030 and WZ1131; buys back PS0421, OK0521, PS0721 and DS1021) and one sale on 18 Feb"
                " (PLN 4-7bn in OK0423, PS1026, WZ1126, DS1030 and WZ1131, possibly other WS or IZ lines); no T-bills. January: PLN 14.0bn sold plus 1.62bn additional.")
        if R in ('2021-02-03', '2021-02-04'):
            plan += " Switch offer (2 Feb): the plan lines (PS0425, not PS1026, on offer)."
        if ge(R, '0205'):
            plan += SW_TXT
        if R in ('2021-02-17', '2021-02-18'):
            plan += " 18 Feb sale offer (16 Feb): PLN 4-6bn in OK0423, the new 5Y PS1026 (0.25%, Oct 2026), WZ1126, DS1030 and WZ1131."
        if ge(R, '0219'):
            plan += SALE_TXT
        if ge(R, '0218'):
            plan += " Non-market zero-coupon transfers: OL0423 PLN 2.3bn to PKP PLK (17 Feb)" + ("; OF0423 PLN 6.6bn to PFR (22 Feb)" if ge(R, '0223') else "") + ", to be merged into OK0423 in early March."
        plan += latest({'0201': " NBP: one outright purchase in February, on 17 Feb (schedule of 29 Jan). BGK: no FPC tenders in February; PFR0228 (up to PLN 1bn) placed with the EIB.",
                        '0204': " NBP: one outright purchase in February (17 Feb). BGK: no FPC tenders in February; PFR tapped PFR0330 for PLN 1.25bn (3 Feb) after PFR0228 with the EIB.",
                        '0208': " NBP: one outright purchase in February (17 Feb). BGK: no FPC tenders in February; PFR: PFR0330 tap PLN 1.25bn (3 Feb), another EIB placement (up to 1bn) on 12 Feb.",
                        '0218': " NBP outright buy (17 Feb): PLN 1.05bn of POLGBs (PS0425, DS0727, WS0428, DS1029, DS1030) of 3.36bn offered, no BGK/PFR bonds. BGK: no FPC tenders in February.",
                        '0222': " NBP outright buy (17 Feb): PLN 1.03bn of POLGBs (corrected), no BGK/PFR bonds. BGK: no FPC tenders in February.",
                        '0225': " NBP outright buy (17 Feb): PLN 1.03bn of POLGBs, no BGK/PFR bonds; the EIB expects to take another ~PLN 2bn PFR issue in February."}, R)
        if ge(R, '0225'):
            plan += (" GPWB TBSP change of 26 Feb (communique 24 Feb): OK0423 enters (17 bonds); PS0425 and DS1030 units up after the switch and sale, DS1021 down; OK0521 had its last fixing on 24 Feb."
                     " The March plan is due ~26 Feb (Q1 plan: slots 4 and 25 Mar).")
    if not ge(R, '0201'):
        timing = B['facts']['calendar']['timing_text']
    else:
        left = [s for s, need in (('4 Feb (switch)', '0204'), ('18 Feb (sale)', '0218')) if not ge(R, need) or R == f"2021-{need[:2]}-{need[2:]}"]
        timing = ((f"Remaining February operations: {', '.join(left)}. " if left else "February supply is done (the 4 Feb switch, net -0.01bn, and the 18 Feb sale of PLN 5.40bn plus 0.50bn additional); the March plan is due ~26 Feb. ")
                  + ("Next MPC 3 Mar with the March projection." if held else "MPC 3 Feb: a hold is expected.")
                  + " The auction-day pattern is read from the fixing history since Aug 2020 (see the auction study); in the January sales unmet demand moved to the secondary market (ING).")
        if ge(R, '0219'):
            timing += " Covers: switch 1.27 (4 Feb), sale 1.45 (18 Feb) vs ~1.9-2.0 in January."
        elif ge(R, '0205'):
            timing += " Cover: switch 1.27 (4 Feb) vs ~1.9-2.0 at the January sales."
    ev = [A('2021-02-01', 'Data', 'PMI manufacturing (January)', 'December 51.7.', 'IHS Markit calendar'),
          A('2021-02-03', 'MPC', 'MPC decision (one-day meeting)', 'Hold at 0.10% expected.', 'NBP 2021 schedule, 10 Dec 2020'),
          A('2021-02-04', 'Auction', 'MoF switch auction' if ge(R, '0201') else 'MoF auction slot (sale or switch)',
            ('Sells OK0423, PS0425, WZ1126, DS1030, WZ1131; buys back PS0421, OK0521, PS0721, DS1021.' if ge(R, '0203') else 'Buys back 2021 maturities (plan).') if ge(R, '0201') else '',
            'MoF offer, 2 Feb' if ge(R, '0203') else 'MoF February plan, 29 Jan' if ge(R, '0201') else 'MoF 2021 auction calendar, 31 Dec 2020'),
          A('2021-02-04', 'CB', 'BoE and CNB decisions', 'CNB with a new forecast.', 'BoE/CNB calendars'),
          A('2021-02-05', 'Data', 'US January payrolls', '', 'BLS calendar'),
          A('2021-02-12', 'Data', 'GUS Q4 GDP flash', '', 'GUS calendar'),
          A('2021-02-16', 'Data', 'GUS January wages and employment (17 Feb), industry and PPI (18 Feb), retail and construction (19 Feb)', '', 'GUS calendar'),
          A('2021-02-18', 'Auction', 'MoF sale auction PLN ' + ('4-6bn' if ge(R, '0217') else '4-7bn'),
            'OK0423, PS1026 (new 5Y), WZ1126, DS1030, WZ1131.' if ge(R, '0217') else 'OK0423, PS1026, WZ1126, DS1030, WZ1131 (plan).', 'MoF offer, 16 Feb' if ge(R, '0217') else 'MoF February plan, 29 Jan'),
          A('2021-02-23', 'CB', 'MNB decision', '', 'MNB 2021 schedule'),
          A('2021-02-26', 'Index', 'TBSP.Index periodic change (effective after the 26 Feb session)',
            'Communique (24 Feb): OK0423 enters.' if ge(R, '0225') else 'Communique ~24 Feb (3rd session before month-end).', 'GPW Benchmark' + (', 24 Feb' if ge(R, '0225') else ' rules')),
          A('2021-02-26', 'MoF', 'MoF March supply plan (expected)', 'Q1 plan: auction slots 4 and 25 Mar.', 'MoF Q1 plan, 31 Dec 2020'),
          A('2021-03-03', 'MPC', 'MPC decision with the March projection', '', 'NBP 2021 schedule, 10 Dec 2020'),
          A('2021-03-04', 'Auction', 'MoF auction slot (sale or switch)', '', 'MoF 2021 auction calendar, 31 Dec 2020'),
          A('2021-03-11', 'CB', 'ECB decision with staff projections', '', 'ECB calendar'),
          A('2021-03-17', 'CB', 'FOMC decision with SEP', '20:00 Warsaw.', 'Fed calendar'),
          A('2021-03-18', 'CB', 'BoE decision', '', 'BoE calendar'),
          A('2021-03-19', 'Rating', 'Fitch review of Poland (A-, stable)', 'After the close.', 'Fitch 2021 sovereign calendar'),
          A('2021-03-23', 'CB', 'MNB decision', '', 'MNB 2021 schedule'),
          A('2021-03-24', 'CB', 'CNB decision', '', 'CNB 2021 schedule')]
    if ge(R, '0201'):
        ev.append(A('2021-02-17', 'NBP', 'NBP outright purchase (only February operation)', 'POLGBs and/or guaranteed bonds.', 'NBP schedule, 29 Jan'))
    if ge(R, '0202'):
        ev.append(A('2021-02-05', 'MPC', 'Glapiński press conference (14:00, online)', 'January minutes the same day.' if ge(R, '0205') else '', 'NBP, 1 Feb'))
        ev.append(A('2021-02-15', 'Data', 'GUS January CPI (first print on the new basket, 10:00)', 'No end-January flash this year.', 'GUS; PAP calendar 11 Feb' if ge(R, '0212') else 'GUS'))
    if ge(R, '0215'):
        ev.append(A('2021-02-15', 'Data', 'NBP December current account', '', 'NBP calendar'))
        ev.append(A('2021-02-16', 'Auction', 'MoF offer for the 18 Feb sale', '', 'MoF practice (2 days before)'))
    if ge(R, '0219'):
        ev.append(A('2021-03-25', 'Legal', 'Supreme Court resolution on CHF mortgages', 'Bank provisions under way.', 'PAP, 18 Feb'))
    if ge(R, '0222'):
        ev.append(A('2021-02-23', 'CB', "Powell's semi-annual testimony (23-24 Feb)", '', 'US Congress'))
        ev.append(A('2021-02-26', 'Policy', 'KPO public consultation starts', '', 'Government, 16 Feb'))
    ev = sorted([e for e in ev if e['date'] >= R], key=lambda e: (e['date'], e['type']))
    calendar = dict(plan_text=plan, timing_text=timing, events=ev)
    # ---------------- core: central banks, CPI
    cp = copy.deepcopy(B['facts']['core_policy'])
    cp['Poland'].update(pricing=(f"FRAs ~{abs(x)}bp of {'cuts' if x > 0 else 'hikes'} within 12M ({lab(C)} close)" if abs(x) >= 10 else f"FRAs: no net move within 12M ({lab(C)} close)"))
    if held:
        cp['Poland'].update(last="held 3 Feb 2021 (0.10% since 29 May 2020)", next="3 Mar 2021",
                            stance=latest({'0204': "On hold; FX interventions and asset purchases", '0208': "On hold; Glapiński: hikes not ruled out", '0219': "On hold; MPC split (2H21 hike vs cut)"}, R))
    cp['Euro area']['pricing'] = G1['ecb_pricing'].get(R) or G2['ecb_pricing'].get(R) or cp['Euro area']['pricing']
    cp['United States']['pricing'] = G1['fed_pricing_by_R'].get(R) or G2['fed_pricing_by_R'].get(R) or cp['United States']['pricing']
    for k in ('Euro area', 'United States'):
        cp[k]['pricing'] = cp[k]['pricing'][:140].rsplit(' ', 1)[0] + ('...' if len(cp[k]['pricing']) > 140 else '')
    if ge(R, '0205'):
        cp['United Kingdom'].update(last="held 4 Feb (9-0; banks to prepare for negative rates, not a signal)", next="18 Mar 2021", stance="On hold; negative rates prepared, not signalled")
        cp['Czechia'].update(last="held 4 Feb (unanimous)", next="24 Mar 2021", stance="On hold; forecast: hikes from ~mid-2021")
    if ge(R, '0224'):
        cp['Hungary'].update(last="held 23 Feb (0.60%; weekly bond buying raised to HUF 60bn)", next="23 Mar 2021", stance="On hold; more bond buying")
    cc = copy.deepcopy(B['facts']['core_cpi'])
    if ge(R, '0204'):
        cc['Euro area'] = dict(v=0.9, m="Jan flash (core 1.4)" if not ge(R, '0224') else "Jan (core 1.4)")
    if ge(R, '0211'):
        cc['United States'] = dict(v=1.4, m="Jan (core 1.4)")
    if ge(R, '0215'):
        cc['Czechia'] = dict(v=2.2, m="Jan"); cc['Hungary'] = dict(v=2.7, m="Jan" + (" (core 4.2)" if ge(R, '0224') else "")); cc['Romania'] = dict(v=3.0, m="Jan (2.99)")
    if ge(R, '0216'):
        cc['Poland'] = dict(v=2.7, m="Jan flash (core 3.7 Dec)")
    if ge(R, '0218'):
        cc['United Kingdom'] = dict(v=0.7, m="Jan")
    reg = latest({'0129': "Regime: reflation hopes vs lockdowns - the Fed held with $120bn/month QE (27 Jan), the ECB held with PEPP at EUR 1.85tn (21 Jan); UST10 ~1.05%, Bund ~-0.54%; ",
                  '0203': "Regime: US stimulus talks and Draghi lift risk appetite; UST10 ~1.12%, Bund ~-0.49%, Brent ~$58; ",
                  '0205': "Regime: the BoE prepares (not signals) negative rates and the CNB's forecast implies hikes from mid-2021; UST10 1.15%, Bund -0.45%; ",
                  '0208': "Regime: the US budget resolution clears the $1.9tn package; UST10 1.19%, Brent ~$60; ",
                  '0211': "Regime: soft US CPI (1.4%) and Powell's 'far from a strong labor market' vs Brent >$61; UST10 1.15%, Bund -0.45%; ",
                  '0216': "Regime: the reflation trade lifts core yields (Bund -0.38%, Brent ~$63 on the Texas freeze); ",
                  '0217': "Regime: UST10 jumped to 1.30% (February 2020 levels) as inflation expectations rise; Bund -0.34%; ",
                  '0219': "Regime: the ECB will assess rising nominal yields; Brent $65; UST10 ~1.29%; ",
                  '0222': "Regime: UST10 1.34%, highest since February 2020, Bund -0.31%; Pelosi aims to pass the $1.9tn package by end-February; ",
                  '0223': "Regime: Lagarde 'closely monitoring' nominal yields; Nasdaq -2.5% on rising yields; UST10 1.37%; ",
                  '0224': "Regime: Powell (23 Feb): 'a long way' from the goals; the MNB held and raised bond buying; UST10 1.37%; ",
                  '0226': "Regime: a global bond rout - UST10 1.54% (1.6% intraday), Bund -0.23%, Nasdaq -3.5%; "}, R)
    core_text = (reg + ("the NBP held at 0.10% on 3 Feb" if held else "the NBP is at 0.10% (next decision 3 Feb)") + f" while FRAs price {('~' + str(abs(x)) + 'bp of hikes') if x <= -10 else 'no net move'} within 12 months; "
                 + f"the 10Y PL-Bund spread is {CV[R]['pl_bund_10y']}bp (Santander, {lab(C)} close). Poland has the highest CPI and among the lowest real rates in the group." + GL[R].rstrip())
    # ---------------- audit
    au = {"MoF auctions & switch results": dict(as_of=("18 Feb 2021 sale" if ge(R, '0219') else "4 Feb 2021 switch" if ge(R, '0205') else "22 Jan 2021 sale"), published="auction days",
                                                 source="MoF wholesale-bond database (rows confirmed same-day by ISBnews/PAP); MoF/PAP/ISBnews communiques",
                                                 note="February plan (29 Jan): one switch, one sale, no T-bills. MoF offers are used only from their first dated mention." if ge(R, '0201') else "MoF offers are used only from their first dated mention."),
          "NBP rates, MPC comments, 2021 MPC schedule": dict(as_of=("3 Feb 2021 decision (hold)" if held else "13 Jan 2021 decision (hold)") + f"; comments to {lab(C)}", published=f"<= {lab(next(x['window_to'] for x in ROWS if x['R'] == R))}",
                                                               source="NBP/MPC; PAP Biznes, ISBnews, press interviews (first dated mention)", note=""),
          "NBP asset purchases": dict(as_of="17 Feb 2021 operation (corrected 19 Feb)" if ge(R, '0222') else "17 Feb 2021 operation" if ge(R, '0218') else "20 Jan 2021 operation",
                                      published="operation days (ISBnews/PAP)", source="NBP via ISBnews/PAP (nbp.pl not reachable)", note="Purchases of POLGBs and State-Treasury-guaranteed BGK/PFR bonds."),
          "CPI, core CPI, GDP, NBP projection": dict(as_of=("Jan 2021 CPI flash; " if ge(R, '0216') else "Dec 2020 CPI final; ") + "core Dec; " + ("Q4 GDP flash" if ge(R, '0215') else "2020 GDP preliminary" if ge(R, '0201') else "Q3 GDP") + "; NBP November projection",
                                                     published=("15 Feb (CPI flash), " if ge(R, '0216') else "15 Jan (CPI), ") + "18 Jan (core), " + ("12 Feb (GDP)" if ge(R, '0215') else "29 Jan (GDP)" if ge(R, '0201') else "30 Nov 2020 (GDP)"),
                                                     source="GUS, NBP", note="No January flash at end-January (basket re-weighting); the 15 Feb print is preliminary, on 2019 weights." if ge(R, '0202') else ""),
          "Ratings & 2021 review calendar": dict(as_of=f"to {lab(C)}", published="agency releases", source="S&P, Fitch, Moody's; MoF; PAP", note="No rating action on Poland in the windows; first 2021 review Fitch 19 Mar."),
          "Central banks (ECB, Fed, BoE, CNB, MNB, BNR), peer CPI": dict(as_of=f"decisions and prints published by {lab(C)}", published="release dates",
                                                                          source="ECB, Fed, BoE, CNB, MNB, NBR; Eurostat, BLS, ONS, CZSO, KSH, INS; PAP", note="No dated futures/OIS quote in window sources: pricing fields quote dated curve levels instead."),
          "Bank views": dict(as_of=f"to {lab(C)}", published=f"<= {lab(C)}", source="Santander, PKO, ING, Pekao, Millennium, mBank, Credit Agricole; PAP/ISBnews", note="Only commentary published by the info cut-off.")}
    if R == '2021-02-01':
        au["Index portfolios"] = dict(as_of="29 Jan 2021 change (holdings 27 Jan)", published="27 Jan 2021 (18:47)", source="GPW Benchmark 'TBSP.Index (Komunikat)'",
                                      note="PS0425 and DS1030 units up; 16 bonds. GPWB published no 1-3Y/1-4Y sub-index in 2021: the buckets are rule-based replicas of TBSP constituents.")
    if ge(R, '0225'):
        au["Index portfolios"] = dict(as_of="29 Jan 2021 change (holdings 27 Jan)", published="27 Jan 2021 (18:47)", source="GPW Benchmark 'TBSP.Index (Komunikat)'",
                                      note="The 26 Feb change (communique 24 Feb 17:30: OK0423 enters) takes effect after the 26 Feb session and is quoted in text only. Replica 1-3Y/1-4Y buckets.")
    nfa = dict(input=f"New facts {wlab(R)} 2021", as_of=wlab(R), published=wlab(R),
               source="PAP Biznes (strefainwestorow.pl), ISBnews (inwestycje.pl), MoF, NBP, GUS, GPW Benchmark, BGK/PFR, Eurostat, BLS, ONS, Fed/ECB/BoE/CNB/MNB, Santander daily, rating agencies",
               note="Facts placed in the window they were first published; PAP/ISBnews times are upper bounds.")
    qt = copy.deepcopy(B['quasi_inputs']['takeaways_html'])
    qt[2] = latest({'0129': qt[2],
                    '0201': "<b>Supply:</b> no FPC tenders in February (BGK); PFR placed PFR0228 (up to PLN 1bn) with the EIB and plans further issues; NBP's only February outright buy is on 17 Feb.",
                    '0204': "<b>Supply:</b> no FPC tenders in February; PFR tapped PFR0330 for PLN 1.25bn (3 Feb) after the EIB placement of PFR0228; NBP outright buy on 17 Feb.",
                    '0218': "<b>Supply:</b> no FPC tenders in February; PFR tapped PFR0330 (PLN 1.25bn, 3 Feb) plus EIB placements; the NBP's 17 Feb buy took only POLGBs (PLN 1.05bn), no BGK/PFR paper.",
                    '0225': "<b>Supply:</b> no FPC tenders in February; PFR tapped PFR0330 (PLN 1.25bn) and the EIB expects another ~PLN 2bn PFR issue; the NBP's 17 Feb buy took only POLGBs."}, R)
    out = dict(policy=dict(nbp_reference=0.1, nbp_deposit=0.0, nbp_lombard=0.5, last_change="28 May 2020 (-40bp to 0.10%, eff. 29 May 2020); held since, last 3 Feb 2021" if held else "28 May 2020 (-40bp to 0.10%, eff. 29 May 2020); held since, last 13 Jan 2021",
                           next_mpc="2021-03-03" if held else "2021-02-03"),
               facts=dict(policy=policy, macro=macro, calendar=calendar, core_policy={'_replace': True, '_value': cp}, core_cpi={'_replace': True, '_value': cc}, core_text=core_text),
               quasi_takeaways=qt, audit_updates=au, new_facts_audit=nfa)
    return out


def seed_base():
    sk = json.load(open(J / 'audit_skel.json'))
    for a in sk:
        if a['input'] == 'Index portfolios':
            a.update(as_of="30 Dec 2020 change", published="28 Dec 2020", source="GPW Benchmark 'TBSP.Index (Komunikat)'",
                     note="16 bonds. The 29 Jan change (communique 27 Jan 18:47: PS0425 and DS1030 units up) takes effect after the 29 Jan session. GPWB published no 1-3Y/1-4Y sub-index in 2021: the buckets are rule-based replicas of TBSP constituents.")
    extra = [dict(input=k, as_of='', published='', source='', note='') for k in
             ("NBP rates, MPC comments, 2021 MPC schedule", "NBP asset purchases", "CPI, core CPI, GDP, NBP projection", "Ratings & 2021 review calendar",
              "Central banks (ECB, Fed, BoE, CNB, MNB, BNR), peer CPI", "Bank views")]
    extra.append(dict(input="MoF 2021 plans, supply, financing, cash", as_of="Q1 plan and 2021 calendar (31 Dec 2020); February plan (29 Jan)", published="31 Dec 2020; 29 Jan 2021",
                      source="MoF (gov.pl) via PAP/ISBnews; supply_plans.json", note="Monthly plans enter in the window of first publication."))
    i = next(i for i, a in enumerate(sk) if a['input'].startswith('NOT used'))
    sk = sk[:i] + extra + sk[i:]
    f = copy.deepcopy(B['facts']); f['audit'] = sk
    return dict(facts=f, market_inputs={'curve': {'front_anchor': {'tau': 0.25, 'rate': None, 'weight': 0.5}}}, core_inputs=B['core_inputs'],
                quasi_inputs=B['quasi_inputs'], floaters=B['floaters'])


if __name__ == '__main__':
    OUT = {'_all': {'mof_ops_add': OPS_ADD}}
    for R in DAYS:
        OUT[R] = build_day(R)
    # the seed spec: its day facts replace the base texts as on any day; audit_updates apply to the base audit
    json.dump(OUT, open(J / 'facts_days.json', 'w'), indent=1, ensure_ascii=False)
    json.dump(seed_base(), open(J / 'seed_base.json', 'w'), indent=1, ensure_ascii=False)
    for R in DAYS:
        print(R, len(json.dumps(OUT[R], ensure_ascii=False)), OUT[R]['facts']['policy']['pricing_text'][:110])
