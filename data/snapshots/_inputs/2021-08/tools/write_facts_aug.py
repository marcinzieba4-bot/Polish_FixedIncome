"""Per-day point-in-time narrative for the 30 Jul (entry seed) and 2-31 Aug 2021 reports -> SP/aug/facts_days.json (merged into the day specs).
Every statement sits in the window in which it was first published (research/facts_*.json, baseline.json, notes_*.md).
Placements: July flash CPI 30 Jul 10:00 (R 2 Aug); MoF August plan 30 Jul 15:03 (R 2 Aug); 19 Aug switch offer 17 Aug 15:05 (R 18 Aug),
results 19 Aug 15:16 (R 20 Aug); NBP purchase 18 Aug 14:06 (R 19 Aug); July minutes 26 Aug 14:02 (R 27 Aug); 2022 draft budget 24 Aug (R 25 Aug);
Fitch affirmation Fri 27 Aug evening (R 30 Aug); GPWB 31 Aug portfolio communique 27 Aug (R 30 Aug, text only; effective after the 31 Aug close).
No MPC decision in August (24 Aug non-decision meeting); no WZ coupon reset in August; the only MoF operation is the 19 Aug switch."""
import copy, json, pathlib
SP = pathlib.Path('/tmp/claude-0/s/601113116367/scratchpad')
HERE = pathlib.Path(__file__).resolve().parent
RES = HERE.parent / 'research'
REPO = HERE.parents[4]
B = json.load(open(RES / 'baseline.json'))['base_facts']
FX = json.load(open(RES / 'fixings.json'))
P = {}
for f in ('facts_poland_1.json', 'facts_poland_2.json'):
    P.update(json.load(open(RES / f))['digest'])
G, GL, FED, ECB, BOE = {}, {}, {}, {}, {}
for f in ('facts_global_1.json', 'facts_global_2.json'):
    if (RES / f).exists():
        g = json.load(open(RES / f))
        G.update(g['digest']); GL.update(g['glob']); FED.update(g['fed_pricing_by_R']); ECB.update(g['ecb_pricing']); BOE.update(g['boe_pricing'])
MOFM = json.load(open(REPO / 'data/snapshots/_inputs/2021-master/mof_operations_master.json'))
DAYS = [('2021-07-30', '2021-07-29', '29 Jul'), ('2021-08-02', '2021-07-30', '30 Jul-1 Aug'), ('2021-08-03', '2021-08-02', '2 Aug'), ('2021-08-04', '2021-08-03', '3 Aug'),
        ('2021-08-05', '2021-08-04', '4 Aug'), ('2021-08-06', '2021-08-05', '5 Aug'), ('2021-08-09', '2021-08-06', '6-8 Aug'), ('2021-08-10', '2021-08-09', '9 Aug'),
        ('2021-08-11', '2021-08-10', '10 Aug'), ('2021-08-12', '2021-08-11', '11 Aug'), ('2021-08-13', '2021-08-12', '12 Aug'), ('2021-08-16', '2021-08-13', '13-15 Aug'),
        ('2021-08-17', '2021-08-16', '16 Aug'), ('2021-08-18', '2021-08-17', '17 Aug'), ('2021-08-19', '2021-08-18', '18 Aug'), ('2021-08-20', '2021-08-19', '19 Aug'),
        ('2021-08-23', '2021-08-20', '20-22 Aug'), ('2021-08-24', '2021-08-23', '23 Aug'), ('2021-08-25', '2021-08-24', '24 Aug'), ('2021-08-26', '2021-08-25', '25 Aug'),
        ('2021-08-27', '2021-08-26', '26 Aug'), ('2021-08-30', '2021-08-27', '27-29 Aug'), ('2021-08-31', '2021-08-30', '30 Aug')]
ge = lambda R, d: R >= d
A = lambda dt_, ty, ti, no='', sd='': dict(date=dt_, type=ty, title=ti, note=no, source_date=sd)


def lab(C):
    m = {'07': 'Jul', '08': 'Aug'}[C[5:7]]
    return f"{int(C[8:])} {m}"


def latest(dct, R):
    k = max([kk for kk in dct if kk <= R], default=None)
    return dct[k] if k else None


SW = [o for o in MOFM if o['date'] == '2021-08-19']
SWS = next(o for o in SW if o['type'] == 'S' and o['op'] == 'AZ')
SWO = next(o for o in SW if o['type'] == 'O' and o['op'] == 'AZ')
sold = sum(l['sold'] for l in SWS['lines']); bought = -sum(l['sold'] for l in SWO['lines'])
demand = sum(l['demand'] or 0 for l in SWS['lines'])
sl = {l['series']: l for l in SWS['lines']}; bl = {l['series']: -l['sold'] for l in SWO['lines']}
SW_TXT = (f" 19 Aug switch: PLN {sold/1000:.2f}bn sold (demand {demand/1000:.2f}bn; PS1026 {sl['PS1026']['sold']/1000:.2f}bn at {sl['PS1026']['avg_yld']:.3f}%, "
          f"WZ1131 {sl['WZ1131']['sold']/1000:.2f}bn, WZ1126 {sl['WZ1126']['sold']/1000:.2f}bn, OK0423 {sl['OK0423']['sold']/1000:.2f}bn at {sl['OK0423']['avg_yld']:.3f}%) "
          f"vs {bought/1000:.2f}bn bought back (OK0722 {bl['OK0722']/1000:.2f}bn, DS1021 {bl['DS1021']/1000:.2f}bn, PS0422 {bl['PS0422']/1000:.2f}bn); "
          "MoF: 2021 needs ~80% financed, 2022 pre-financing PLN 8.5bn.")

MPCV = {'2021-07-30': "Gatnar (29 Jul) wants to start with +15bp; Łon (19 and 26 Jul): no move before the November projection.",
        '2021-08-03': "Hardt and Gatnar (2 Aug) push for prompt normalisation; Ancyparowicz: a hike now would be a 'colossal mistake', October/November at the earliest.",
        '2021-08-05': "Łon (4 Aug): hikes conceivable if the November projection shows CPI above 3.5% for too long and a 2022-23 boom; Hardt and Gatnar want to start now.",
        '2021-08-06': "Hardt (5 Aug): all conditions for normalisation are met; Łon (4 Aug) looks to the November projection; Ancyparowicz: October/November at the earliest.",
        '2021-08-10': "Kropiwnicki (PAP, 9 Aug): a hike in November at the earliest, at most 15bp, after QE ends; Hardt and Gatnar want to start now.",
        '2021-08-12': "Łon (11 Aug): hiking now too risky, no option excluded after November; Kropiwnicki (9 Aug): November at the earliest, at most 15bp.",
        '2021-08-13': "Kropiwnicki (12 Aug) will vote for +15bp in November if the projection confirms growth; Łon (11 Aug): no option excluded after November.",
        '2021-08-16': "Kropiwnicki (12 Aug) will vote for +15bp in November; Pekao and ING see a first move in November, Goldman keeps H2 2022 with risks earlier.",
        '2021-08-19': "NBP outright purchase (18 Aug): only PLN 1.05bn bought (OK0423, PS1026, DS1030, FPC0328, FPC0630) vs up to 10bn offered - QE continues, offers were thin; Kropiwnicki will vote for +15bp in November.",
        '2021-08-24': "Łon (23 Aug) does not prejudge a November hike vote; Kropiwnicki will vote for +15bp in November; NBP purchase of 18 Aug only PLN 1.05bn.",
        '2021-08-27': "July minutes (26 Aug): a +15bp motion failed again (for: Gatnar, Hardt, Zubelewicz); the majority keeps the near-term hold language; Santander: November hike still likely; the 2022 budget assumes market expectations of hikes from early 2022 to 1.0%.",
        '2021-08-31': "July minutes (26 Aug): +15bp rejected again (Gatnar, Hardt, Zubelewicz for); Kropiwnicki will vote for +15bp in November; Credit Agricole sees the first hike only in Q1 2023."}
CPIT = {'2021-07-30': "June CPI 4.4% (final), core 3.5%; July flash due 30 Jul (consensus 4.7%).",
        '2021-08-02': "July flash CPI 5.0% y/y (+0.4% m/m; 4.7% expected) - a ten-year high, the surprise mostly in core; core due 16 Aug.",
        '2021-08-05': "July flash CPI 5.0%; the NBP Quick Monitoring shows record hiring plans and record expected price rises.",
        '2021-08-16': "July CPI 5.0% (final, 13 Aug); Q2 GDP +10.9% y/y (flash, 13 Aug); core due 16 Aug (~3.6-3.7% seen).",
        '2021-08-17': "July CPI 5.0%, core 3.7% (16 Aug; 3.6% expected) - all core measures up.",
        '2021-08-20': "July CPI 5.0%, core 3.7%; PPI 8.2% (7.6% expected), industry +9.8% (10.5%).",
        '2021-08-31': "July CPI 5.0%, core 3.7%; August flash CPI due 31 Aug (consensus 5.1%)."}

OUT = {}
for i, (R, C, WIN) in enumerate(DAYS):
    f = FX[C]; w = f['wibor']; s = f['sant']; fra = s['fra']; L = lab(C)
    x = round((w['3m'] - fra['9x12']) * 100 / 5) * 5
    pr = f"roughly {abs(x)}bp of NBP {'cuts' if x > 0 else 'hikes'}" if abs(x) >= 5 else "no net NBP move"
    fra_s = (f"FRAs at the {L} close (1x4 {fra['1x4']:.2f}, 3x6 {fra['3x6']:.2f}, 6x9 {fra['6x9']:.2f}, 9x12 {fra['9x12']:.2f} vs WIBOR 3M {w['3m']:.2f}) price {pr} within 12 months.")
    held = ("The MPC held at 0.10% on 8 Jul (statement: elevated inflation seen as transitory, asset purchases continue, FX intervention possible) although the July projection lifted CPI to 3.8-4.4% (2021) "
            "and 2.4-4.3% (2023); Glapiński (9 Jul): three conditions for tightening (COVID no longer a serious threat, CPI durably above 3.5%, demand-driven inflation) and QE ends before or with the first hike.")
    pricing = " ".join([fra_s, held, latest(MPCV, R), latest(CPIT, R)])
    risk = latest({
        '2021-07-30': B['policy']['risk_text'],
        '2021-08-02': "July CPI jumped to 5.0% and FRAs rebuilt hike bets while bonds held; the August plan has no sale auction (one switch on 19 Aug); risks: MPC hawks, the zloty near 4.57, the EC rule-of-law deadline (16 Aug), US payrolls (6 Aug).",
        '2021-08-06': "Hawkish MPC voices (Hardt) and the CNB hike pushed FRAs higher while supply stays scarce; risks: US payrolls (6 Aug), US CPI (11 Aug), coalition tension over the media law and taxes.",
        '2021-08-09': "Strong US payrolls lifted IRS 5-7bp and the 10Y POLGB to ~1.80%; risks: the coalition crisis (Gowin), US CPI (11 Aug), Q2 GDP and final CPI (13 Aug).",
        '2021-08-11': "The PM moved to dismiss Gowin - the coalition may lose its majority; risks: the Sejm media-law vote (11 Aug), US CPI (11 Aug), the zloty near 4.58, Q2 GDP (13 Aug).",
        '2021-08-12': "The United Right lost its formal majority and the media law passed amid US criticism; the 10Y spread to Bunds is the widest since March 2020; risks: Q2 GDP and CPI (13 Aug), core CPI (16 Aug), the EC deadline (16 Aug).",
        '2021-08-16': "Q2 GDP +10.9% and CPI 5.0% keep a November hike in play; risks: core CPI (16 Aug), the 19 Aug switch, the NBP purchase (18 Aug), July labour and industry data.",
        '2021-08-18': "The 19 Aug switch is the only August supply; risks: the size of the NBP purchase (18 Aug), FOMC minutes (18 Aug), July wages, industry and PPI (18-19 Aug).",
        '2021-08-20': "The switch was neutral (net +0.13bn) and MoF signals no net supply to year-end; risks: July retail and construction (20 Aug), a stronger dollar after the FOMC minutes, Jackson Hole (27 Aug).",
        '2021-08-23': "Weak July retail sales and construction temper the hike debate; risks: the 2022 draft budget (24 Aug), the MNB (24 Aug), Jackson Hole (27 Aug), Fitch (27 Aug).",
        '2021-08-25': "The 2022 draft budget (deficit PLN 30bn) and a 2021 deficit far below plan support POLGBs; risks: the July MPC minutes (26 Aug), Powell at Jackson Hole and Fitch (27 Aug).",
        '2021-08-27': "The minutes confirm a split MPC (three for +15bp) while long yields rose to a two-week high (10Y ~1.80%); risks: Powell at Jackson Hole and Fitch (27 Aug), August flash CPI (31 Aug).",
        '2021-08-30': "Fitch affirmed A- stable and Powell gave no hike signal; risks: August flash CPI (31 Aug, ~5.1%), the September plan, the 8 Sep MPC, US payrolls (3 Sep).",
        '2021-08-31': "Calm month-end with no supply; risks: August flash CPI and Q2 GDP detail (31 Aug), the September supply plan and NBP purchase calendar, the 8 Sep MPC, US payrolls (3 Sep)."}, R)
    policy = dict(nbp_reference=0.1, next_mpc_label="MPC next: 8 Sep" if ge(R, '2021-08-25') else "MPC next: 24 Aug (no decision); 8 Sep", pricing_text=pricing, risk_text=risk)
    # ---------------- macro
    cpi = (dict(v=4.4, m="Jun (GUS final, 15 Jul); core 3.5%") if R < '2021-08-02' else
           dict(v=5.0, m=("Jul (GUS final, 13 Aug)" if ge(R, '2021-08-16') else "Jul flash (GUS, 30 Jul; 4.7% expected)") + ("; core 3.7%" if ge(R, '2021-08-17') else "; core 3.5% (Jun)")))
    proj = B['macro']['projection_text']
    proj = proj.replace("Q1 GDP -0.9% y/y (GUS, 31 May). ", "Q2 GDP flash +10.9% y/y (+1.9% q/q; 11.0% expected, 13 Aug). " if ge(R, '2021-08-16') else "Q1 GDP -0.9% y/y (GUS, 31 May). ")
    if ge(R, '2021-08-03'):
        proj += " July PMI 57.6 (59.1 expected, 2 Aug)."
    if ge(R, '2021-08-19'):
        proj += " July wages +8.7% (8.9% expected), employment +1.8% (18 Aug)."
    if ge(R, '2021-08-20'):
        proj += " July industry +9.8% (10.5%), PPI 8.2% (7.6%) (19 Aug)."
    if ge(R, '2021-08-23'):
        proj += " July retail sales +3.9% real (5.0%), construction +3.3% (7.1%) (20 Aug)."
    if ge(R, '2021-08-25'):
        proj += " 2022 draft budget (24 Aug): GDP 4.6%, CPI 3.3% in 2022; MoF sees GDP 4.9% in 2021."
    fiscal = B['macro']['fiscal_text']
    if ge(R, '2021-08-19'):
        fiscal = fiscal.replace("the budget showed a surplus of ~PLN 28bn after June", "the PM put the surplus after July above PLN 30bn (18 Aug; ~28bn after June)")
    if ge(R, '2021-08-23'):
        fiscal = fiscal.replace("the PM put the surplus after July above PLN 30bn (18 Aug; ~28bn after June)", "Jan-Jul surplus PLN 35.3bn (Kościński, 20 Aug)")
    if ge(R, '2021-08-25'):
        fiscal += " 2022 draft budget (24 Aug): deficit cap PLN 30bn, GG deficit 2.8% of GDP, net borrowing needs 48.5bn, gross 212.2bn; the 2021 deficit is now seen ~PLN 13bn vs the 82.3bn cap."
    if ge(R, '2021-08-30'):
        fiscal += " 2021 net borrowing needs now PLN 23.5bn (27 Aug); the Polish Deal tax bill goes to the cabinet in mid-September."
    acc = latest({'2021-07-30': "budget accounts PLN 146.8bn at end-June", '2021-08-02': "~PLN 158bn on budget accounts at end-July (Skuza, 30 Jul)",
                  '2021-08-10': "PLN 157.0bn on budget accounts at end-July, 16bn to be transferred to the market by year-end (9 Aug)",
                  '2021-08-17': "PLN 157.0bn on budget accounts at end-July (FX EUR 10.2bn, 16 Aug)"}, R)
    rat = ("Ratings: Fitch affirmed A- stable (27 Aug, after the close); S&P A- stable, Moody's A2 stable, Scope A+ stable; next scheduled: S&P 1 Oct, Moody's 29 Oct." if ge(R, '2021-08-30') else
           "Ratings: S&P A- stable, Moody's A2 stable, Fitch A- stable, Scope A+ stable; next scheduled: Fitch 27 Aug, S&P 1 Oct, Moody's 29 Oct.")
    frisk = (f"2021 gross borrowing needs (PLN 283.6bn) ~{'80' if ge(R, '2021-08-20') else '79'}% financed; {acc}."
             + (" August plan (30 Jul): no sale auctions and no T-bills, one switch on 19 Aug." if ge(R, '2021-08-02') else " The August plan is due at month-end.")
             + (SW_TXT if ge(R, '2021-08-20') else "") + " " + rat)
    if R == '2021-07-30':
        frisk = B['macro']['fiscal_risk_text']
    pol_ = {'2021-07-30': "", '2021-08-11': " Politics: the PM moved to dismiss deputy PM Gowin (10 Aug).",
            '2021-08-12': " Politics: Porozumienie left the coalition and the United Right lost its formal Sejm majority; the media law passed (11 Aug).",
            '2021-08-18': " Politics: the government told the EC the Disciplinary Chamber will be liquidated in its current form (16-17 Aug); PiS club 227 MPs."}
    base = ("The NBP held at 0.10% on 8 Jul (next decision 8 Sep); " + (f"July CPI 5.0% y/y{' (flash)' if not ge(R, '2021-08-16') else ''}" if ge(R, '2021-08-02') else "June CPI 4.4%")
            + ("; Q2 GDP +10.9% y/y (flash)" if ge(R, '2021-08-16') else "") + ". " + rat.replace("Ratings: ", "Ratings: ") + (latest(pol_, R) or ""))
    ab = G.get(R, '')
    macro = dict(cpi=cpi, projection_text=proj, fiscal_text=fiscal, fiscal_risk_text=frisk,
                 backdrop_text=(base + " " + P[R] + (" Abroad: " + ab if ab else "")) if R != '2021-07-30' else B['macro']['backdrop_text'])
    # ---------------- calendar
    plan = ("MoF Q3 plan (30 Jun): 1-2 sale auctions (PLN 4-13bn) and 3-4 switches buying back 2021-22 maturities. July: switch on 9 Jul (PLN 5.47bn sold vs 5.25bn bought back) and sale on 23 Jul "
            "(PLN 6.50bn vs 8.83bn demand plus 0.29bn additional; PS1026 1.126%, DS0432 1.687%).")
    if ge(R, '2021-08-02'):
        plan += (" August plan (30 Jul): NO sale auctions and no T-bills; one switch on 19 Aug selling OK0423, PS1026, WZ1126, WZ1131 and DS0432 and buying back DS1021, PS0422 and OK0722;"
                 " the 5 Aug calendar slot is not used. NBP: one structural purchase operation on 18 Aug (cumulative PLN 140.2bn: 80.1bn POLGBs, 60.1bn BGK/PFR).")
    else:
        plan = B['calendar']['plan_text']
    if R == '2021-08-18' or R == '2021-08-19':
        plan += " 19 Aug switch offer (17 Aug): sells OK0423, PS1026, WZ1126, WZ1131, DS0432; buys back DS1021, PS0422, OK0722."
    if ge(R, '2021-08-19'):
        plan += " NBP purchase (18 Aug): PLN 1.05bn bought of 2.15bn offered (OK0423, PS1026, DS1030, FPC0328, FPC0630)."
    if ge(R, '2021-08-20'):
        plan += SW_TXT
    plan += latest({'2021-08-02': " BGK: one FPC tender on 11 Aug (August calendar, 30 Jul).",
                    '2021-08-10': " BGK offers FPC0328/FPC0631 on 11 Aug (minimum PLN 0.5bn).",
                    '2021-08-12': " BGK sold PLN 0.60bn of FPC (demand 1.27bn) plus 0.11bn additional (11 Aug)."}, R) or ""
    if ge(R, '2021-08-30'):
        plan += " GPWB communique for the 31 Aug change (27 Aug): no TBSP entries or exits, only switch-driven units (PS1026 up, OK0722 down). The September plan is due ~31 Aug."
    if R == '2021-07-30':
        timing = B['calendar']['timing_text']
    else:
        timing = ("No sale auction in August: the only supply is the 19 Aug switch, and MoF signals no net supply to year-end with ~80% of 2021 needs financed. " if ge(R, '2021-08-20') else
                  "No sale auction in August: the only supply is the 19 Aug switch (buys back 2021-22 maturities). ")
        timing += ("The NBP's purchase operations are irregular (18 Aug: only 1.05bn bought). " if ge(R, '2021-08-19') else "The NBP buys once in August (18 Aug). ")
        timing += "Next MPC decision 8 Sep; members point to the November projection for any first hike."
    ev = [e for e in B['calendar']['events'] if e['date'] > C]
    for e in ev:
        if e['type'] == 'MoF' and e['date'] in ('2021-07-30', '2021-08-05') and ge(R, '2021-08-02'):
            e['title'], e['note'] = 'No MoF auction', 'August plan (30 Jul): the 5 Aug slot is not used.'
        if e['type'] == 'MoF' and e['date'] == '2021-08-19' and ge(R, '2021-08-02'):
            e['title'] = 'MoF switch auction'
            e['note'] = ('Sells OK0423, PS1026, WZ1126, WZ1131, DS0432; buys back DS1021, PS0422, OK0722.' if ge(R, '2021-08-18') else 'Buys back DS1021, PS0422, OK0722 (plan).')
            e['source_date'] = 'MoF offer, 17 Aug' if ge(R, '2021-08-18') else 'MoF August plan, 30 Jul'
    ev = [e for e in ev if not (e['type'] == 'MoF' and e['title'] == 'No MoF auction')]
    if ge(R, '2021-08-02'):
        ev.append(A('2021-08-18', 'NBP', 'NBP structural purchase operation (POLGB, BGK, PFR)', 'The only August operation (NBP schedule, 30 Jul).', 'NBP, 30 Jul'))
        ev.append(A('2021-08-11', 'Auction', 'BGK FPC sale', 'FPC0328/FPC0631, minimum PLN 0.5bn.' if ge(R, '2021-08-10') else 'August BGK calendar.', 'BGK, 9 Aug' if ge(R, '2021-08-10') else 'BGK, 30 Jul'))
        ev.append(A('2021-08-31', 'MoF', 'MoF September supply plan', 'Expected at month-end.', 'MoF practice'))
    if ge(R, '2021-08-25'):
        ev.append(A('2021-08-26', 'MPC', 'July MPC minutes and voting records', '', 'NBP calendar'))
    ev = [e for e in ev if e['date'] > C]
    ev = sorted(ev, key=lambda e: (e['date'], e['type']))
    calendar = dict(plan_text=plan, timing_text=timing, events=ev)
    # ---------------- core
    cp = copy.deepcopy(B['core_policy'])
    cp['Poland'].update(pricing=f"FRAs ~{abs(x)}bp of {'cuts' if x > 0 else 'hikes'} within 12M ({L} close)" if abs(x) >= 5 else f"FRAs: no net move within 12M ({L} close)",
                        next="8 Sep 2021" if ge(R, '2021-08-25') else "24 Aug (no decision); 8 Sep 2021",
                        stance=latest({'2021-07-30': "On hold; a minority (3) voted +15bp in June", '2021-08-13': "On hold; Kropiwnicki to back +15bp in November",
                                       '2021-08-27': "On hold; +15bp rejected again in July (3 for)"}, R))
    cp['United States']['pricing'] = (FED.get(R) or cp['United States']['pricing'])[:160]
    cp['Euro area']['pricing'] = (ECB.get(R) or cp['Euro area']['pricing'])[:160]
    cp['United Kingdom']['pricing'] = (BOE.get(R) or cp['United Kingdom']['pricing'])[:160]
    if ge(R, '2021-08-06'):
        cp['United Kingdom'].update(last="held 5 Aug (0.10%, 8-0; APF 7-1)", next="23 Sep 2021", stance="On hold; 'some modest tightening' likely over the forecast period", tone="wait")
        cp['Czechia'].update(rate=0.75, rate_disp="0.75", last="hiked 5 Aug (+25bp to 0.75%)", next="30 Sep 2021", stance="Hiking", tone="avoid")
    if ge(R, '2021-08-25'):
        cp['Hungary'].update(rate=1.5, rate_disp="1.50", last="hiked 24 Aug (+30bp to 1.50%)", next="21 Sep 2021", stance="Hiking until CPI stabilises near 3%", tone="avoid")
    if ge(R, '2021-08-30'):
        cp['United States'].update(stance="On hold; Powell (27 Aug): taper start this year likely, no hike signal")
    cc = copy.deepcopy(B['core_cpi'])
    if ge(R, '2021-08-02'):
        cc['Poland'] = dict(v=5.0, m="Jul" + ("" if ge(R, '2021-08-16') else " flash") + (" (core 3.7)" if ge(R, '2021-08-17') else ""))
        cc['Euro area'] = dict(v=2.2, m="Jul " + ("(final)" if ge(R, '2021-08-19') else "flash") + " (core 0.7)")
    if ge(R, '2021-08-11'):
        cc['Czechia'] = dict(v=3.4, m="Jul"); cc['Hungary'] = dict(v=4.6, m="Jul")
    if ge(R, '2021-08-12'):
        cc['United States'] = dict(v=5.4, m="Jul (core 4.3)")
    if ge(R, '2021-08-19'):
        cc['United Kingdom'] = dict(v=2.0, m="Jul")
    if ge(R, '2021-08-31'):
        cc['Germany'] = dict(v=3.9, m="Aug flash (HICP 3.4)")
    note = (B['core_policy_note'].split(' Sources:')[0] + " Later releases used where published by the info cut-off (GUS, Eurostat, BLS, ONS, CZSO, KSH, Destatis"
            + ("; BoE and CNB 5 Aug" if ge(R, '2021-08-06') else "") + ("; MNB 24 Aug" if ge(R, '2021-08-25') else "") + ").")
    spr = f" Poland's 5Y CDS was {s['cds5y']}bp and the 10Y spread to Bunds {s['pl_bund_10y']}bp (Santander daily, {L} close)."
    regime = latest({'2021-07-30': "Regime: post-FOMC calm (no taper signal on 28 Jul) and a dovish ECB under its new strategy, while CEE central banks tighten; ",
                     '2021-08-02': "Regime: core yields near the year's lows (UST10 ~1.2%, Bund ~-0.46%) on Delta worries while CEE inflation surprises up; ",
                     '2021-08-06': "Regime: the CNB hiked to 0.75% and the BoE flagged modest tightening; core yields still near lows; ",
                     '2021-08-09': "Regime: strong US payrolls revived taper bets and lifted UST10 towards 1.3%; ",
                     '2021-08-12': "Regime: US CPI 5.4% kept the taper debate alive; Bund ~-0.46%; ",
                     '2021-08-17': "Regime: risk-off on weak China data, Delta and Kabul's fall; UST10 1.26%, Bund near six-month lows; ",
                     '2021-08-19': "Regime: the FOMC minutes point to a taper start this year; the dollar at a nine-month high; ",
                     '2021-08-24': "Regime: softer flash PMIs and a Jackson Hole wait; UST10 ~1.25%; ",
                     '2021-08-26': "Regime: core yields up (UST10 1.35%, Bund -0.42%) ahead of Jackson Hole; ",
                     '2021-08-30': "Regime: Powell (27 Aug) sees a taper start this year but no hike signal; UST10 1.31%, Bund -0.42%; "}, R)
    regime += ("the NBP is at 0.10% (next decision 8 Sep) while FRAs price " + pr + "; the ECB held at -0.50% on 22 Jul, the Fed at 0-0.25% on 28 Jul, "
               + ("the CNB hiked to 0.75% on 5 Aug" if ge(R, '2021-08-06') else "the CNB (0.50%) decides on 5 Aug")
               + (" and the MNB to 1.50% on 24 Aug." if ge(R, '2021-08-25') else " and the MNB is at 1.20% after a 27 Jul hike."))
    core_text = regime + spr + (" " + GL[R].strip() if GL.get(R) else "")
    tk = ["<b>BGK FPC and PFR lines yield ~{lo}-{hi}bp over the POLGB curve</b> (average {avg}bp); widest ASW {widest} at {widest_asw}bp. Same State Treasury guarantee as POLGBs; the NBP also buys them.",
          "<b>Best pickup: {best}</b> ({best_sp}bp vs POLGB). For buy-and-hold books the guarantee makes the pickup attractive; liquidity is the cost.",
          latest({'2021-07-30': "<b>Supply:</b> BGK sold PLN 1.08bn of FPC0328/FPC0631 on 28 Jul plus 0.08bn additional; the 2021 FPC cap was raised to PLN 39.7bn.",
                  '2021-08-02': "<b>Supply:</b> one BGK FPC tender in August (11 Aug); BGK sold PLN 1.08bn on 28 Jul plus 0.08bn additional.",
                  '2021-08-10': "<b>Supply:</b> BGK offers FPC0328/FPC0631 on 11 Aug (minimum PLN 0.5bn).",
                  '2021-08-12': "<b>Supply:</b> BGK sold PLN 0.60bn of FPC on 11 Aug (demand 1.27bn) plus 0.11bn additional.",
                  '2021-08-19': "<b>Supply and QE:</b> BGK sold PLN 0.60bn on 11 Aug plus 0.11bn; the NBP bought FPC0328 and FPC0630 in its 18 Aug operation."}, R),
          "<b>Use auctions, not Catalyst:</b> trades are small lots and some lines go weeks without a print."]
    mof_asof = "19 Aug 2021 switch" if ge(R, '2021-08-20') else "23 Jul 2021 sale"
    au = {"MoF auctions & switch results": dict(as_of=mof_asof, published="auction days", source="MoF wholesale-bond database; MoF/PAP communiques (first dated mention)",
                                                note=("August plan (30 Jul): no sales, one switch (19 Aug), no T-bills. " if ge(R, '2021-08-02') else "August plan not yet published. ")
                                                + "MoF offers are used only from their first dated mention."),
          "NBP rates, MPC comments, 2021 MPC schedule": dict(as_of="8 Jul 2021 decision (hold); comments to " + WIN, published="<= " + WIN.split('-')[-1],
                                                             source="NBP/MPC; PAP and press interviews (first dated mention)", note="No MPC decision meeting in August (24 Aug non-decision meeting)."),
          "CPI, core CPI, GDP, NBP projection": dict(as_of=("Jul 2021 CPI " + ("final" if ge(R, '2021-08-16') else "flash") if ge(R, '2021-08-02') else "Jun 2021 CPI")
                                                     + ("; core Jul" if ge(R, '2021-08-17') else "; core Jun") + ("; Q2 GDP flash" if ge(R, '2021-08-16') else "; Q1 GDP") + "; NBP July projection",
                                                     published=("30 Jul (flash)" if ge(R, '2021-08-02') else "15 Jul") + (", 13 Aug (final CPI, GDP)" if ge(R, '2021-08-16') else "")
                                                     + (", 16 Aug (core)" if ge(R, '2021-08-17') else ""), source="GUS, NBP", note=""),
          "Ratings & 2021 review calendar": dict(as_of=f"to {WIN}", published="agency releases", source="S&P, Fitch, Moody's, Scope; MoF; PAP", note=rat.replace("Ratings: ", "")),
          "Central banks (ECB, Fed, BoE, CNB, MNB), peer CPI": dict(as_of=f"decisions and prints published by {WIN.split('-')[-1]}", published="release dates",
                                                                     source="ECB, Fed, BoE, CNB, MNB; Eurostat, BLS, ONS, CZSO, KSH, Destatis; PAP, Trading Economics",
                                                                     note="No quantified futures pricing found in 2021 window sources: pricing lines are qualitative, with their own dates."),
          "Bank views": dict(as_of=f"to {WIN}", published=f"<= {WIN.split('-')[-1]}", source="Santander daily (archived at erste.pl); PKO, ING, Pekao, mBank, Millennium, BNP via PAP",
                             note="Only commentary published by the info cut-off."),
          "Index portfolios": (dict(as_of="30 Jul 2021 change (holdings 27 Jul)", published="28 Jul 2021 (PDF 17:22)", source="GPW Benchmark 'TBSP.Index (Komunikat)' communique",
                                    note="TBSP.Index only (17 bonds; no entries or exits; PS1026 and OK0423 up, PS0422 down). No 1-3Y/1-4Y sub-index existed in 2021: the 1-3Y/1-4Y columns are rule-based replicas."
                                    + (" The 31 Aug change (communique 27 Aug: switch-driven units only) is quoted in text only." if ge(R, '2021-08-30') else ""))
                               if ge(R, '2021-08-02') else
                               dict(as_of="30 Jun 2021 change (holdings 25 Jun)", published="28 Jun 2021", source="GPW Benchmark 'TBSP.Index (Komunikat)' communique",
                                    note="TBSP.Index only. No 1-3Y/1-4Y sub-index existed in 2021: the 1-3Y/1-4Y columns are rule-based replicas. The 30 Jul change (communique 28 Jul) takes effect after this report's cut-off.")),
          "WIBOR": dict(as_of=f"{L} 2021", published=f"{L} 2021 (fixings); read from the Santander daily of {int(R[8:])} {'Jul' if R[5:7] == '07' else 'Aug'} 2021",
                        source="WIBOR fixings (GPW Benchmark) as printed in the Santander Bank Polska daily ('Stawki WIBOR')",
                        note="O/N, T/N, S/W and 1M-1Y fixings of the cut-off day; GPW Benchmark's own history was not reachable. WIBID is not printed in the daily (not used)."),
          "WZ coupons": dict(as_of="coupons in force (Jan/Jul lines reset 25 Jul, May/Nov lines 25 May; no reset in August)", published="22 Jul and 20 May 2021 (MoF notices)",
                             source="MoF rate notices", note="All WZ lines pay 0.25% in the current period (WIBOR 6M 0.25%)."),
          "BGK FPC prices & plans": dict(as_of=f"{L} 2021 Catalyst session", published="Catalyst daily statistics (gpwcatalyst.pl)", source="GPW Catalyst daily statistics files; BGK/PFR releases via PAP/ISBnews",
                                         note="Lines without a trade on the cut-off carry their last session close (flagged stale); PFR0324, PFR0925, PFR0927, PF10927 and PFR0827 had no 2021 session trade and are listed unpriced."),
          "NOT used (unavailable point-in-time)": dict(as_of="", published="", source="",
                                                       note="POLSTR/WIRON (did not exist); WIBID (not in the daily); 7Y IRS (not quoted); TBSP.Index level (BondSpot page shows the current value); official TBSP statistics (not in the 2021 communiques).")}
    nfa = dict(input=f"New facts {WIN} 2021", as_of=WIN, published=WIN,
               source="PAP feed (strefainwestorow.pl), Santander daily (erste.pl archive), MoF, NBP, GUS, BGK, GPW Benchmark, Eurostat, BLS, Trading Economics, ECB/Fed/BoE/CNB/MNB, rating agencies",
               note="Facts placed in the window they were first published; PAP summary times and PDF upload times are upper bounds.")
    od = dict(policy={'nbp_reference': 0.1, 'nbp_deposit': 0.0, 'nbp_lombard': 0.5, 'last_change': "28 May 2020 (-40bp to 0.10%, eff. 29 May 2020); held since, last on 8 Jul 2021",
                      'next_mpc': "2021-09-08"},
              facts=dict(policy=policy, macro=macro, calendar=calendar, core_policy={'_replace': True, '_value': cp}, core_cpi={'_replace': True, '_value': cc},
                         core_policy_note=note, core_text=core_text),
              quasi_takeaways=tk, audit_updates=au, new_facts_audit=nfa,
              hedge_note="The FX-implied PLN rate may differ from WIBOR 1Y (bank credit premium, FX-swap basis), so treat these pickups as indicative")
    if ge(R, '2021-08-20'):
        od['mof_ops_add'] = [{k: v for k, v in o.items() if k in ('date', 'settle', 'type', 'op', 'lines')} for o in SW]
    OUT[R] = od
(SP / 'aug').mkdir(exist_ok=True)
json.dump(OUT, open(SP / 'aug/facts_days.json', 'w'), indent=1, ensure_ascii=False)
print(len(OUT), 'days;', 'global digests for', len(G), 'R')
