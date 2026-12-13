"""Per-day point-in-time narrative for the 3-31 Aug 2026 reports -> aug/facts_days.json (merged into the day specs).
Every statement below sits in the window in which it was first published (research/facts_*.json, notes_*.md).
MoF offers are used only from their first dated mention (12 Aug switch offer: 11 Aug; 19 Aug offer: 17 Aug; 26 Aug offer: first
reported on the auction morning, so it enters with the result on 27 Aug). MPC summer break: no decision in August."""
import copy, json, pathlib, sys
SP = pathlib.Path('/tmp/claude-0/-home-user-Polish-FixedIncome/f82df0b1-d4bb-529b-9fb4-ff4ddefccef7/scratchpad')
REPO = pathlib.Path('/home/user/Polish_FixedIncome')
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from wk_aug import WK_PL, AB, US, EZ, UK, GLOB, CZ  # noqa: E402
F0 = json.load(open(REPO / 'data/snapshots/2026-07-31/facts.json'))
Q0 = json.load(open(REPO / 'data/snapshots/2026-07-31/quasi_inputs.json'))
FX = json.load(open(SP / 'agent_aug_fix/fixings.json'))['by_date']
CV = {**json.load(open(SP / 'agent_aug_curves1/curves.json')), **json.load(open(SP / 'agent_aug_curves2/curves.json'))}
P1 = json.load(open(SP / 'agent_aug_plfacts1/facts.json'))
P2 = json.load(open(SP / 'agent_aug_plfacts2/facts.json'))
OPS = {o['date']: o for P in (P1, P2) for o in P['mof_ops'] if isinstance(o, dict) and o.get('lines') and o.get('type') != 'tbill_sale'}
RS = ['03', '04', '05', '06', '07', '10', '11', '12', '13', '14', '17', '18', '19', '20', '21', '24', '25', '26', '27', '28', '31']
DAYS = [f'2026-08-{d}' for d in RS]
CUTS = ['2026-07-31'] + DAYS[:-1]
WINS = ['31 Jul-2 Aug', '3 Aug', '4 Aug', '5 Aug', '6 Aug', '7-9 Aug', '10 Aug', '11 Aug', '12 Aug', '13 Aug', '14-16 Aug', '17 Aug', '18 Aug', '19 Aug',
        '20 Aug', '21-23 Aug', '24 Aug', '25 Aug', '26 Aug', '27 Aug', '28-30 Aug']
CUT, WIN = dict(zip(DAYS, CUTS)), dict(zip(DAYS, WINS))
ge = lambda R, d: R >= '2026-08-' + d
lab = lambda C: f"{int(C[8:])} {'Jul' if C[5:7] == '07' else 'Aug'}"
A = lambda dt_, ty, ti, no='', sd='': dict(date=dt_, type=ty, title=ti, note=no, source_date=sd)


def latest(dct, R):
    k = max([kk for kk in dct if ge(R, kk)], default=None)
    return dct[k] if k else None


def ops_add(R):
    out = []
    if ge(R, '13'):  # 12 Aug switch (settles 14 Aug)
        o = OPS['2026-08-12']
        out.append(dict(date='2026-08-12', settle=o['settlement'], type='S', op='AZ',
                        lines=[dict(series=l['series'], sold=l['sold_mn'], demand=l.get('demand_mn'), avg_yld=l.get('avg_yield'), price=l.get('avg_price')) for l in o['lines'] if l.get('sold_mn')]))
        out.append(dict(date='2026-08-12', settle=o['settlement'], type='O', op='AZ',
                        lines=[dict(series=l['series'], sold=-l['bought_back_mn'], demand=None, avg_yld=None, price=None) for l in o['lines_bought_back'] if l.get('bought_back_mn')]))
    for d, need in (('2026-08-19', '20'), ('2026-08-26', '27')):
        if not ge(R, need):
            continue
        o = OPS[d]
        out.append(dict(date=d, settle=o['settlement'], type='S', op='AS',
                        lines=[dict(series=l['series'], sold=l['sold_mn'], demand=l.get('demand_mn'), avg_yld=l.get('avg_yield'), price=l.get('avg_price')) for l in o['lines'] if l.get('sold_mn')]))
        add = [dict(series=s, sold=q, demand=None, avg_yld=None, price=None) for s, q in o['additional_sale']['lines'].items() if q]
        if add:
            out.append(dict(date=d, settle=o['additional_sale']['settlement'], type='S', op='OB', lines=add))
    return out


def sale_txt(d):
    o = OPS[d]; ls = {l['series']: l for l in o['lines']}
    ys = ", ".join(f"{s} {ls[s]['avg_yield']:.3f}%" for s in ('OK0129', 'PS0731', 'PS1031', 'DS1033', 'DS0436') if s in ls and ls[s].get('avg_yield') and ls[s].get('sold_mn'))
    return (f" {int(d[8:])} Aug sale: PLN {o['total_sold_mn']/1000:.2f}bn vs {o['total_demand_mn']/1000:.2f}bn demand (cover {o['total_demand_mn']/o['total_sold_mn']:.2f})"
            f" plus {o['additional_sale']['total_mn']/1000:.2f}bn; {ys}.")


SW = OPS['2026-08-12']
SW_TXT = (f" 12 Aug switch: PLN {SW['total_sold_mn']/1000:.2f}bn sold (demand {SW['total_demand_mn']/1000:.2f}bn, MoF database) vs {SW['total_bought_back_mn']/1000:.2f}bn bought back"
          f" (DS0727 5.48bn), net +{SW['net_new_supply_mn']/1000:.2f}bn; OK0129 4.652%, PS0731 5.277%, DS0436 5.848%.")

OUT = {}
for R in DAYS:
    d = R[8:]; C = CUT[R]; w = FX[C]['wibor']; v = CV[R]; fra = v['fra']; L = lab(C)
    x = round((w['3m'] - fra['9x12']) * 100 / 5) * 5
    pr = f"roughly {abs(x)}bp of NBP {'cuts' if x > 0 else 'hikes'}" if abs(x) >= 5 else "no net NBP move"
    fra_s = f"FRAs at the {L} close (1x4 {fra['1x4']:.2f}, 3x6 {fra['3x6']:.2f}, 6x9 {fra['6x9']:.2f}, 9x12 {fra['9x12']:.2f} vs WIBOR 3M {w['3m']:.2f}) price {pr} within 12 months."
    # ---------------- policy
    V = ["The MPC held at 3.75% on 8 Jul (July projection: CPI 2.9% / 2.7% / 2.2% in 2026-28) and is on its summer break; the next decision is due on 9 Sep."]
    V.append(latest({'03': "Glapiński (9 Jul): a 25bp cut motion possible after the summer; ING (31 Jul): no case for post-summer cut motions.",
                     '14': "Millennium (13 Aug): a September cut is off the table; Kurtek: a year-end cut possible; Glapiński (9 Jul) floated a post-summer cut.",
                     '24': "The July voting record (first reported 21 Aug) shows Tyrowicz's +100bp motion rejected again; banks expect a hold on 9 Sep.",
                     '25': "Kotecki (24 Aug): July data show no inflation pressure, the July CPI rise is fuel-driven, consolidation should be spending-led.",
                     '28': "July minutes (27 Aug): CPI outlook benign, the hold justified, one view that rates are too low; Kotecki (24 Aug): no inflation pressure."}, R))
    V.append(("July CPI 3.0% (final, 13 Aug; +0.8% m/m on fuel after the package ended)" if ge(R, '14') else "July flash CPI 3.0% (31 Jul; as expected, +0.8% m/m on fuel after the package ended)")
             + ("; core 3.1% (14 Aug)" if ge(R, '17') else "; core 3.0% in June") + ("; Q2 GDP flash 3.8% y/y (13 Aug)" if ge(R, '14') else "") + ".")
    V.append(latest({'03': "The fuel package ended on 30 June.",
                     '06': "Partial fuel relief is being considered (Tusk, 5 Aug); a VAT cut to 8% is the quick option.",
                     '14': "Fuel VAT cut to 8% with a price cap for 17-31 Aug (13 Aug; cost ~PLN 0.5bn).",
                     '31': "Motyka (29 Aug): the fuel VAT cut and cap end on 31 Aug, no extension planned."}, R))
    pricing = fra_s + " " + " ".join(V)
    risk = latest({'03': "July CPI is back at 3.0% on fuel and FRAs price a 2027 hike while oil swings with the Iran talks (Brent ~$88-90); risks: Hormuz, August supply (switch 12 Aug, sales 19 and 26 Aug) and the 2027 budget draft (end-August).",
                   '05': "Hormuz deal hopes pulled Brent below $80 and eased yields; risks: the deal failing, the 12 Aug switch and the 19/26 Aug sales, and the 2027 budget draft (end-August).",
                   '11': "No Hormuz deal (10 Aug): Brent back at ~$87-89 and the 10Y toward 5.8%; risks: oil, the 19 and 26 Aug sales and the 2027 budget draft; FRAs price a 2027 hike.",
                   '13': "No Hormuz deal and FRAs pricing a hike by mid-2027 pushed the 10Y toward 5.85%; risks: Fitch's review (21 Aug, A- negative), oil, the 19 and 26 Aug sales and the 2027 budget draft.",
                   '18': "The 10Y is at its highest since May (~5.9%) with a global long-end sell-off and FRAs pricing a hike by 1Q27; risks: Fitch (21 Aug), the 26 Aug sale with the new PS1031, the 2027 budget (28 Aug) and oil.",
                   '24': "Fitch affirmed A- negative (21 Aug); risks: the 2027 budget (28 Aug; GG deficit ~7%), oil and the Iran sanctions, Jackson Hole (28 Aug), the 9 Sep MPC and September supply.",
                   '31': "The 2027 draft keeps the GG deficit at ~7.1% of GDP in 2026-27 with 2027 gross needs of PLN 565bn, and Warsh sounded hawkish (28 Aug); risks: oil and Hormuz, the fuel cut ending 31 Aug, the 9 Sep MPC and September supply."}, R)
    policy = dict(nbp_reference=3.75, next_mpc_label="MPC next: 8-9 Sep", pricing_text=pricing, risk_text=risk)
    # ---------------- macro
    cpi = dict(v=3.0, m=("Jul (GUS final, 13 Aug; +0.8% m/m)" if ge(R, '14') else "Jul flash (GUS, 31 Jul; as expected)") + ("; core 3.1%" if ge(R, '17') else "; core 3.0% (Jun)"))
    proj = ("NBP July projection (8-10 Jul): central paths CPI 2.9% / 2.7% / 2.2% (2026-28), core 3.0% / 3.0% / 2.4%, GDP 3.7% / 2.8% / 3.0%; "
            "50% bands CPI 2.4-3.3% (2026), 1.5-4.0% (2027); S&P (28 Jul): GDP 2.9%, deficit 6.9%" + ("; Credit Agricole (3 Aug): GDP 3.5% in 2026" if ge(R, '04') else "")
            + ("; Fitch (21 Aug): deficit 6.9% / 6.7% of GDP in 2026/27, debt 72.7% by 2028" if ge(R, '24') else "")
            + ("; 2027 budget draft (28 Aug): GDP 3.0%, CPI 2.8%" if ge(R, '31') else "") + ". The next projection is due in November.")
    fiscal = ("2025 general-government deficit 7.3% of GDP, debt 59.7%; 2026 deficit cap PLN 271.7bn"
              + ("; budget deficit after July PLN 141.1bn (51.9% of the limit, 17 Aug)" if ge(R, '18') else "; budget deficit after June PLN 123.7bn (45.5% of the limit)")
              + "; EC (21 May): 2026 GG deficit 6.5%, debt 64.5%"
              + latest({'03': "; the windfall-tax law is at the Constitutional Tribunal", '06': "; a second windfall-tax attempt is planned (Domański, 5 Aug)",
                        '13': "; the windfall tax is to return in the autumn (Motyka, 12 Aug)"}, R)
              + ("; government tax plan (19 Aug): a 24% PIT band and 22% CIT for large firms, meant to be budget-neutral; Tusk: GG deficit capped near 7%" if ge(R, '20') else "")
              + ("; 2027 budget draft (28 Aug): central deficit PLN 282.6bn, GG deficit 7.1% of GDP in 2026 and 2027, gross borrowing needs PLN 565bn" if ge(R, '31') else "")
              + latest({'03': "; the fuel package ended on 30 June", '14': "; fuel VAT 8% and a price cap for 17-31 Aug (cost ~PLN 0.5bn)", '31': "; the fuel VAT cut and cap end on 31 Aug"}, R) + ".")
    fin = latest({'03': "~70% (MoF, 30 Jul)", '10': "~70% (PLN 478.7bn of 688.5bn, MoF via PKO, 7 Aug)", '20': "~73% (MoF, 19 Aug)", '27': "~75% (MoF, 26 Aug)"}, R)
    acc = "budget accounts PLN 228.9bn at end-July (MoF, 6 Aug)" if ge(R, '07') else "budget accounts ~PLN 230bn expected at end-July (Drop, 31 Jul)"
    rat = latest({'03': "S&P A-/stable (mid-year review 28 Jul; next 6 Nov); Scope A negative; Fitch A- and Moody's A2 have negative outlooks.",
                  '13': "S&P A-/stable (next review 6 Nov); Scope A negative; Fitch A- negative - its review is due on 21 Aug; Moody's A2 negative.",
                  '24': "Fitch affirmed A- with a negative outlook (21 Aug; deficit 6.9% / 6.7% of GDP in 2026/27, debt 72.7% by 2028); S&P A-/stable (next 6 Nov); Moody's A2 negative; Scope A negative."}, R)
    frisk = f"2026 needs {fin} financed; {acc}" + (SW_TXT.replace(" 12 Aug switch", "; 12 Aug switch").rstrip('.') if ge(R, '13') else "") + ". " + rat
    base = ("The NBP held at 3.75% on 8 Jul (next decision 9 Sep); July CPI 3.0% y/y; " + ("Q2 GDP 3.8% y/y (flash)." if ge(R, '14') else "Q1 GDP 3.5% y/y.")
            + " Ratings: Fitch A- negative" + (" (affirmed 21 Aug)" if ge(R, '24') else "") + ", Moody's A2 negative, S&P A- stable.")
    macro = dict(cpi=cpi, projection_text=proj, fiscal_text=fiscal, fiscal_risk_text=frisk, backdrop_text=base + " " + WK_PL[d] + " Abroad: " + AB[d])
    # ---------------- calendar
    plan = ("MoF August plan (31 Jul): a switch on 12 Aug (buys back PS1026, WZ1126, OK0127, PS0527, DS0727) and sale auctions on 19 Aug (PLN 7-12bn; OK0129, NZ0331, PS0731, DS0436, NZ0936) "
            "and 26 Aug (7-12bn; incl. a new 5Y PS1031); no T-bills.")
    if R == '2026-08-12':
        plan += " 12 Aug switch offer (11 Aug): sells OK0129, PS0131, NZ0331, PS0731, DS1034, DS0436 and NZ0936."
    if ge(R, '13'):
        plan += SW_TXT
    if R in ('2026-08-18', '2026-08-19'):
        plan += " 19 Aug offer (17 Aug): PLN 7-12bn in OK0129, NZ0331, PS0731, DS1033, DS0436 and NZ0936."
    if ge(R, '20'):
        plan += sale_txt('2026-08-19')
    if ge(R, '27'):
        plan += " 26 Aug offer (first reported on the auction morning): PLN 8-12bn." + sale_txt('2026-08-26') + " The new PS1031 (4.75%, Oct 2031) lists from 31 Aug."
    plan += latest({'03': " BGK: FPC tenders on 13 and 20 Aug (Q3 plan).",
                    '14': " BGK FPC (13 Aug): PLN 1.61bn (demand 2.85bn) plus 0.27bn; next tender 20 Aug.",
                    '21': " BGK FPC: 13 Aug PLN 1.61bn plus 0.27bn; 20 Aug PLN 1.48bn (demand 2.57bn) plus 0.26bn.",
                    '25': " BGK FPC: 13 Aug PLN 1.61bn, 20 Aug 1.48bn (plus additional sales); BGK raised its 2026 FPC issuance plan to PLN 49.5bn (24 Aug)."}, R)
    plan += " The September supply plan is due 31 Aug."
    left = [s for s, need in (('12 Aug (switch)', '12'), ('19 Aug', '19'), ('26 Aug', '26')) if not ge(R, need) or R == f'2026-08-{need}']
    timing = ("The Aug 2025-Feb 2026 pattern (auction-day close the cheapest point of the week) comes from a rally regime; March's sell-off broke it and April's auction days cheapened on average. "
              + (f"Remaining August operations: {', '.join(left)}. " if left else "August supply is done (PLN 24.0bn sold in two sales plus 2.67bn additional, and the 12 Aug switch, net +0.57bn); the September plan is due 31 Aug. ")
              + "Next MPC 8-9 Sep (decision 9 Sep).")
    if ge(R, '20'):
        timing += " Covers: 1.37 (19 Aug)" + (", 1.61 (26 Aug)" if ge(R, '27') else "") + " vs 1.12-1.20 in July."
    ev = [A('2026-08-03', 'Data', 'S&P manufacturing PMI (July)', '', 'S&P calendar'),
          A('2026-08-06', 'CB', 'CNB decision', '', 'CNB calendar'),
          A('2026-08-07', 'Data', 'US July payrolls', '', 'BLS calendar'),
          A('2026-08-10', 'CB', 'NBR decision', '', 'PAP week ahead'),
          A('2026-08-12', 'Auction', 'MoF switch auction', 'Sells OK0129, PS0131, NZ0331, PS0731, DS1034, DS0436, NZ0936; buys back PS1026, WZ1126, OK0127, PS0527, DS0727.' if ge(R, '12')
            else 'Buys back PS1026, WZ1126, OK0127, PS0527, DS0727.', 'MoF offer, 11 Aug' if ge(R, '12') else 'MoF August plan, 31 Jul'),
          A('2026-08-12', 'Data', 'US July CPI', '', 'BLS calendar'),
          A('2026-08-13', 'Data', 'GUS Q2 GDP flash; final July CPI; NBP June current account', '', 'GUS/NBP calendars'),
          A('2026-08-13', 'Auction', 'BGK FPC tender', '', 'BGK Q3 plan, 30 Jun'),
          A('2026-08-14', 'Data', 'NBP core inflation (July)', '', 'NBP calendar'),
          A('2026-08-19', 'Auction', 'MoF sale auction PLN 7-12bn', 'OK0129, NZ0331, PS0731, DS1033, DS0436, NZ0936.' if ge(R, '18') else 'OK0129, NZ0331, PS0731, DS0436, NZ0936 (plan).',
            'MoF offer, 17 Aug' if ge(R, '18') else 'MoF August plan, 31 Jul'),
          A('2026-08-20', 'Data', 'GUS July wages, industry, PPI, construction', '', 'GUS calendar'),
          A('2026-08-20', 'Auction', 'BGK FPC tender', '', 'BGK, 18 Aug' if ge(R, '19') else 'BGK Q3 plan, 30 Jun'),
          A('2026-08-24', 'Data', 'GUS July retail sales; NBP M3', '', 'GUS/NBP calendars'),
          A('2026-08-26', 'Auction', 'MoF sale auction PLN 7-12bn', 'OK0129, NZ0331, PS1031 (new 5Y), DS0436, NZ0936 (plan).', 'MoF August plan, 31 Jul'),
          A('2026-08-31', 'Index', 'GPWB/TBSP periodic portfolio change', 'Communique (27 Aug): no entries or exits; TBSP YTM 4.91%.' if ge(R, '28') else 'Maturity-window changes (see Index section).',
            'GPW Benchmark' + (', 27 Aug' if ge(R, '28') else ' rules')),
          A('2026-08-31', 'Data', 'GUS August flash CPI', '', 'GUS calendar'),
          A('2026-08-31', 'Auction', 'MoF September supply plan', '', 'MoF practice (end of month)'),
          A('2026-09-09', 'MPC', 'MPC decision (8-9 Sep)', 'Hold expected.' if ge(R, '17') else '', 'NBP, 9 Jul'),
          A('2026-09-16', 'CB', 'FOMC decision (15-16 Sep)', '', 'Fed calendar')]
    if ge(R, '13'):
        ev.append(A('2026-08-21', 'Rating', 'Fitch review of Poland (A-, negative)', 'After the close.', 'PKO/Erste, 12 Aug'))
    if ge(R, '19'):
        ev.append(A('2026-08-28', 'Data', '2027 budget draft (cabinet)', '', 'Cabinet, 18 Aug'))
    if ge(R, '24'):
        ev.append(A('2026-08-28', 'CB', 'Jackson Hole: Warsh speech', '16:00 CEST.', 'PAP/TE, 21-23 Aug'))
    if ge(R, '25'):
        ev.append(A('2026-08-25', 'CB', 'MNB decision', '', 'PAP week ahead, 24 Aug'))
    ev = sorted(ev, key=lambda e: (e['date'], e['type']))
    calendar = dict(plan_text=plan, timing_text=timing, events=ev)
    # ---------------- core: central banks, CPI
    cp = copy.deepcopy(F0['core_policy'])
    cp['Poland'].update(pricing=f"FRAs ~{abs(x)}bp of {'cuts' if x > 0 else 'hikes'} within 12M ({L} close)" if abs(x) >= 5 else f"FRAs: no net move within 12M ({L} close)",
                        last="held 8 Jul 2026 (3.75%)", next="8-9 Sep 2026", tone="wait",
                        stance=latest({'03': "On hold; summer break", '14': "On hold; a September cut seen off the table", '28': "On hold; July minutes benign"}, R))
    cp['Euro area'].update(rate=2.25, rate_disp="2.25", last="held 23 Jul (2.25%)", next="Sep 2026", stance="On hold; September hike priced", tone="wait", pricing=EZ[d])
    cp['United States'].update(last="held 29 Jul (9-3; Hammack, Kashkari, Logan for +25bp)", next="15-16 Sep 2026", stance="On hold; three hawkish dissents", tone="wait", pricing=US[d])
    cp['United Kingdom'].update(last="held 30 Jul (6-3; Greene, Mann, Pill for +25bp)", next="Sep 2026", stance="On hold; upside inflation risks", tone="wait", pricing=UK[d])
    if ge(R, '07'):
        cp['Czechia'].update(rate=3.75, rate_disp="3.75", last="held 6 Aug (3.75%, 7-0)", next="Sep 2026", stance="On hold after the June hike", tone="wait", pricing="no pricing found")
    else:
        cp['Czechia'].update(rate=3.75, rate_disp="3.75", last="hiked 18 Jun (+25bp to 3.75%, 6-1)", next="6 Aug 2026", stance="Hiking (first hike since 2022)", tone="avoid", pricing="no pricing found")
    if ge(R, '26'):
        cp['Hungary'].update(rate=5.5, rate_disp="5.50", last="cut 25 Aug (-25bp to 5.50%)", next="Sep 2026", stance="Easing", tone="go", pricing="BUBOR below the base rate")
    else:
        cp['Hungary'].update(rate=5.75, rate_disp="5.75", last="cut 21 Jul (-25bp to 5.75%)", next="Aug 2026", stance="Easing", tone="go", pricing="BUBOR below the base rate")
    if ge(R, '11'):
        cp['Romania'].update(last="held 10 Aug (6.50%)", next="not found", pricing="not found")
    else:
        cp['Romania'].update(last="held 8 Jul (6.50%)", next="10 Aug 2026", pricing="not found")
    cc = copy.deepcopy(F0['core_cpi'])
    cc['Poland'] = dict(v=3.0, m="Jul" + ("" if ge(R, '14') else " flash"))
    cc['Euro area'] = dict(v=2.9, m="Jul (core 2.5)") if ge(R, '20') else dict(v=2.9, m="Jul flash (core 2.5)")
    cc['United States'] = dict(v=3.4, m="Jul (core 2.5)") if ge(R, '13') else dict(v=3.5, m="Jun (core 2.6)")
    cc['United Kingdom'] = dict(v=2.9, m="Jul (core 2.6)") if ge(R, '20') else dict(v=2.6, m="Jun (core 2.6)")
    cc['Czechia'] = latest(CZ, R)
    cc['Hungary'] = dict(v=1.2, m="Jul") if ge(R, '10') else dict(v=1.7, m="Jun")
    cc['Romania'] = dict(v=8.2, m="Jul") if ge(R, '13') else dict(v=10.4, m="Jun")
    note = (F0['core_policy_note'].split(' Later releases')[0] + " Later releases used where published by the info cut-off (GUS, Eurostat, BLS, ONS, CZSO, KSH, INS; FOMC 29 Jul, ECB 23 Jul, BoE 30 Jul, CNB "
            + ("6 Aug" if ge(R, '07') else "18 Jun") + ", NBR " + ("10 Aug" if ge(R, '11') else "8 Jul") + ", MNB " + ("25 Aug" if ge(R, '26') else "21 Jul") + ").")
    good = v.get('cds5y') and v.get('pl_bund_10y')
    spr = (f" Poland's 5Y CDS was {v['cds5y']}bp and the 10Y spread to Bunds {v['pl_bund_10y']}bp on benchmark bonds (Erste, {L} close)." if good else "")
    regime = latest({'03': "Regime: oil-driven - Hormuz shut, Brent ~$88-90, Bund at a 15-year high (3.21%), gilt >5%; ",
                     '04': "Regime: Hormuz deal hopes - Brent down to ~$78-84, core yields off their highs; ",
                     '11': "Regime: no Hormuz deal - Brent back at ~$87-89, Bund near its 15-year high, gilt >5%; ",
                     '18': "Regime: the US-Iran MoU expired amid a global long-end sell-off - Bund >3.25%, UST30 at a 19-year high, Brent ~$90-94; ",
                     '26': "Regime: milder Iran sanctions and ceasefire reports - Brent ~$87-89, core long ends still near their highs (Bund ~3.2%); ",
                     '31': "Regime: Warsh hawkish at Jackson Hole (28 Aug), Bund at a 15-year high (3.28%), Brent ~$89; "}, R)
    regime += (f"the NBP held at 3.75% on 8 Jul (next decision 9 Sep) while FRAs price {pr}; the ECB (2.25%) is priced for a September hike, the Fed held 9-3 with three hike dissents, "
               "the BoE held 6-3, the CNB " + ("held at 3.75% on 6 Aug" if ge(R, '07') else "is at 3.75%") + " and the MNB " + ("cut to 5.50% on 25 Aug." if ge(R, '26') else "cut to 5.75% in July."))
    core_text = regime + spr + " " + GLOB[d]
    tk = list(Q0['takeaways_html'])
    tk[2] = latest({'03': "<b>Supply:</b> BGK sold PLN 2.68bn of FPC on 30 Jul (demand 4.19bn) plus 0.49bn; next tenders 13 and 20 Aug.",
                    '14': "<b>Supply:</b> BGK sold PLN 1.61bn of FPC on 13 Aug (demand 2.85bn) plus 0.27bn; next tender 20 Aug.",
                    '21': "<b>Supply:</b> BGK sold PLN 1.48bn on 20 Aug (demand 2.57bn) plus 0.26bn, after 1.61bn plus 0.27bn on 13 Aug.",
                    '25': "<b>Supply:</b> BGK raised its 2026 FPC issuance plan to PLN 49.5bn (24 Aug); August tenders: 1.61bn (13 Aug) and 1.48bn (20 Aug) plus additional sales."}, R)
    mof_asof = latest({'03': "29 Jul 2026 sale", '13': "12 Aug 2026 switch", '20': "19 Aug 2026 sale", '27': "26 Aug 2026 sale"}, R)
    au = {"MoF auctions & switch results": dict(as_of=mof_asof, published="auction days", source="MoF wholesale-bond database (rows whose same-day release PAP confirms); MoF/PAP communiques",
                                                note="August plan (31 Jul): a switch and two sales, no T-bills. MoF offers are used only from their first dated mention."
                                                + (" The 26 Aug offer was first reported on the auction morning and enters with the result." if ge(R, '27') else "")),
          "Index portfolios (GPWB 1-3Y, 1-4Y, TBSP)": dict(as_of="31 Jul 2026 change (holdings 28 Jul)", published="29 Jul 2026", source="GPW Benchmark 'Portfele obligacji' communique",
                                                          note="PS0729 joined 1-3Y, PS0730 joined 1-4Y, DS0727 left; units match MoF settlements to 28 Jul (incl. ARP bonds)."
                                                          + (" A new GPWB-B3Y index starts on 17 Aug (3 Aug)." if ge(R, '04') else "")
                                                          + (" The 31 Aug communique (27 Aug: no entries or exits) is quoted in text only." if ge(R, '28') else "")),
          "NBP rates, MPC comments, 2026 MPC schedule": dict(as_of="8 Jul 2026 decision (hold); comments to " + WIN[R], published="<= " + WIN[R].split('-')[-1],
                                                             source="NBP/MPC; PAP/Bloomberg/press interviews (first dated mention)",
                                                             note="Summer break; next decision 9 Sep (8-9 Sep meeting)." + (" July minutes published 27 Aug." if ge(R, '28') else "")),
          "Bank views": dict(as_of=f"to {WIN[R]}", published=f"<= {WIN[R].split('-')[-1]}", source="PKO, Erste, Millennium, ING, Pekao, mBank, Citi, BOS, Credit Agricole; PAP", note="Only commentary published by the info cut-off."),
          "CPI, core CPI, GDP, NBP projection": dict(as_of="Jul 2026 CPI " + ("final" if ge(R, '14') else "flash") + ("; core Jul" if ge(R, '17') else "; core Jun") + ("; Q2 GDP flash" if ge(R, '14') else "; Q1 GDP")
                                                     + "; NBP July projection", published="31 Jul (flash)" + (", 13 Aug (final, GDP)" if ge(R, '14') else "") + (", 14 Aug (core)" if ge(R, '17') else ""), source="GUS, NBP", note=""),
          "Ratings & 2026 review calendar": dict(as_of=f"to {WIN[R]}", published="agency releases", source="S&P, Fitch, Moody's, Scope, DBRS; MoF; PAP", note=rat),
          "Central banks (ECB, Fed, BoE, CNB, MNB, BNR), peer CPI": dict(as_of=f"decisions and prints published by {WIN[R].split('-')[-1]}", published="release dates", source="ECB, Fed, BoE, CNB, MNB, NBR; Eurostat, BLS, ONS, CZSO, KSH, INS; pricing via CME FedWatch, PAP/LSEG, Trading Economics",
                                                                         note="Market pricing quoted with its own date.")}
    nfa = dict(input=f"New facts {WIN[R]} 2026", as_of=WIN[R], published=WIN[R],
               source="PAP feed (strefainwestorow.pl), MoF, NBP, GUS, BGK, GPW Benchmark, Eurostat, BLS, CME FedWatch, Trading Economics, Odaily, ECB/Fed/BoE/CNB/MNB/NBR, rating agencies, bank research",
               note="Facts placed in the window they were first published; PAP summary times are upper bounds.")
    od = dict(policy={'nbp_reference': 3.75, 'nbp_deposit': 3.25, 'nbp_lombard': 4.25, 'last_change': "4 Mar 2026 (-25bp, eff. 5 Mar); held 9 Apr, 6 May, 2 Jun and 8 Jul", 'next_mpc': "2026-09-08/09"},
              facts=dict(policy=policy, macro=macro, calendar=calendar, core_policy={'_replace': True, '_value': cp}, core_cpi={'_replace': True, '_value': cc}, core_policy_note=note, core_text=core_text),
              quasi_takeaways=tk, audit_updates=au, new_facts_audit=nfa)
    adds = ops_add(R)
    if adds:
        od['mof_ops_add'] = adds
    if R == '2026-08-31':
        od['settlement_note'] = "T+2 = 1 Sep"
    OUT[R] = od
json.dump(OUT, open(SP / 'aug/facts_days.json', 'w'), indent=1, ensure_ascii=False)
print('ok', len(OUT))
