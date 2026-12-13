"""Per-day point-in-time narrative for the 1-30 Sep 2026 reports -> sep/facts_days.json (merged into the day specs).
Every statement below sits in the window in which it was first published (research/facts_*.json, notes_*.md).
MoF offers are used only from their first dated mention (16 Sep offer: 14 Sep; 23 Sep offer: 21 Sep). WZ0330/WZ0930 reset to 3.88%
from 25 Sep (MoF notice 22 Sep): floaters_update from the 28 Sep report (first close of the new period)."""
import copy, json, pathlib, sys
SP = pathlib.Path('/tmp/claude-0/-home-user-Polish-FixedIncome/f82df0b1-d4bb-529b-9fb4-ff4ddefccef7/scratchpad')
REPO = pathlib.Path('/home/user/Polish_FixedIncome')
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from wk_sep import WK_PL, AB, US, EZ, UK, GLOB, CZ  # noqa: E402
F0 = json.load(open(REPO / 'data/snapshots/2026-08-31/facts.json'))
Q0 = json.load(open(REPO / 'data/snapshots/2026-08-31/quasi_inputs.json'))
FX = json.load(open(SP / 'agent_sep_fix/fixings.json'))['by_date']
CV = {**json.load(open(SP / 'agent_sep_curves1/curves.json')), **json.load(open(SP / 'agent_sep_curves2/curves.json'))}
P1 = json.load(open(SP / 'agent_sep_plfacts1/facts.json'))
P2 = json.load(open(SP / 'agent_sep_plfacts2/facts.json'))
OPS = {o['date']: o for P in (P1, P2) for o in P['mof_ops'] if isinstance(o, dict) and o.get('lines') and o.get('type') != 'tbill_sale'}
RS = ['01', '02', '03', '04', '07', '08', '09', '10', '11', '14', '15', '16', '17', '18', '21', '22', '23', '24', '25', '28', '29', '30']
DAYS = [f'2026-09-{d}' for d in RS]
CUTS = ['2026-08-31'] + DAYS[:-1]
WINS = ['31 Aug', '1 Sep', '2 Sep', '3 Sep', '4-6 Sep', '7 Sep', '8 Sep', '9 Sep', '10 Sep', '11-13 Sep', '14 Sep', '15 Sep', '16 Sep', '17 Sep',
        '18-20 Sep', '21 Sep', '22 Sep', '23 Sep', '24 Sep', '25-27 Sep', '28 Sep', '29 Sep']
CUT, WIN = dict(zip(DAYS, CUTS)), dict(zip(DAYS, WINS))
ge = lambda R, d: R >= '2026-09-' + d
lab = lambda C: f"{int(C[8:])} {'Aug' if C[5:7] == '08' else 'Sep'}"
A = lambda dt_, ty, ti, no='', sd='': dict(date=dt_, type=ty, title=ti, note=no, source_date=sd)


def latest(dct, R):
    k = max([kk for kk in dct if ge(R, kk)], default=None)
    return dct[k] if k else None


def ops_add(R):
    out = []
    if ge(R, '03'):  # 2 Sep switch (settles 4 Sep)
        o = OPS['2026-09-02']
        out.append(dict(date='2026-09-02', settle=o['settlement'], type='S', op='AZ',
                        lines=[dict(series=l['series'], sold=l['sold_mn'], demand=l.get('demand_mn'), avg_yld=l.get('avg_yield'), price=l.get('avg_price')) for l in o['lines'] if l.get('sold_mn')]))
        out.append(dict(date='2026-09-02', settle=o['settlement'], type='O', op='AZ',
                        lines=[dict(series=l['series'], sold=-l['bought_back_mn'], demand=None, avg_yld=None, price=None) for l in o['lines_bought_back'] if l.get('bought_back_mn')]))
    for d, need in (('2026-09-16', '17'), ('2026-09-23', '24')):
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
    ys = ", ".join(f"{s} {ls[s]['avg_yield']:.3f}%" for s in ('OK0129', 'PS1031', 'DS1034', 'DS0436') if s in ls and ls[s].get('avg_yield') and ls[s].get('sold_mn'))
    return (f" {int(d[8:])} Sep sale: PLN {o['total_sold_mn']/1000:.2f}bn vs {o['total_demand_mn']/1000:.2f}bn demand (cover {o['total_demand_mn']/o['total_sold_mn']:.2f})"
            f" plus {o['additional_sale']['total_mn']/1000:.2f}bn; {ys}.")


SW = OPS['2026-09-02']
SW_TXT = (f" 2 Sep switch (MoF database): PLN {SW['total_sold_mn']/1000:.2f}bn sold (demand {SW['total_demand_mn']/1000:.2f}bn) vs {SW['total_bought_back_mn']/1000:.2f}bn bought back, "
          f"net +{SW['net_new_supply_mn']/1000:.2f}bn; PS1031 5.650%, DS0436 6.073%.")

OUT = {}
for R in DAYS:
    d = R[8:]; C = CUT[R]; w = FX[C]['wibor']; v = CV[R]; fra = v['fra']; L = lab(C)
    x = round((w['3m'] - fra['9x12']) * 100 / 5) * 5
    pr = f"roughly {abs(x)}bp of NBP {'cuts' if x > 0 else 'hikes'}" if abs(x) >= 5 else "no net NBP move"
    fra_s = f"FRAs at the {L} close (1x4 {fra['1x4']:.2f}, 3x6 {fra['3x6']:.2f}, 6x9 {fra['6x9']:.2f}, 9x12 {fra['9x12']:.2f} vs WIBOR 3M {w['3m']:.2f}) price {pr} within 12 months."
    held = ge(R, '10')
    # ---------------- policy
    if held:
        V = ["The MPC held at 3.75% on 9 Sep (statement unchanged: data-dependent, with commodities, fiscal policy and wages as risks)"
             + ("; Glapiński (10 Sep): rates stable to year-end or mid-2027, a cut 'absolutely unrealistic', a hike if an upward CPI trend emerges." if ge(R, '11') else ".")]
    else:
        V = ["The MPC held at 3.75% on 8 Jul; the 8-9 Sep meeting is expected to hold."]
    V.append(latest({'01': "Banks see no NBP cut in 2026 (31 Aug).",
                     '02': "Glapiński (1 Sep, G20): no commitment to any rate path, data-driven.",
                     '04': "Duda (3 Sep): rates on hold at least to end-2026; CPI may briefly exceed 3.5% but that needs no tightening.",
                     '14': "Kotecki (11 Sep): one or two 25bp hikes late 2026/early 2027 if CPI stays above 4%; Wnorowski: risks shifted to hikes; Dąbrowski: hold to Q2 2027.",
                     '16': "Zarzecki (15 Sep): a hike likelier than a cut by 1Q27; Dąbrowski (15 Sep): stable rates to end-1Q27 (~90%); Kotecki (11 Sep): hikes if CPI stays above 4%.",
                     '21': "Janczyk (18 Sep): cuts unrealistic, hikes may be needed because of the Middle East; Zarzecki (15 Sep): a hike likelier than a cut by 1Q27.",
                     '24': "Kotecki (23 Sep): the MPC must hike in small steps if the November projection shows CPI entrenched above 4%; Janczyk (18 Sep): hike risk.",
                     '28': "MPC 2027 guidelines (25 Sep): target unchanged, CPI elevated in 2H26; Kotecki (23 Sep): hikes if CPI is entrenched above 4%.",
                     '29': "Kotecki (cited by PKO, 28 Sep): rates will probably rise more than once; MPC 2027 guidelines (25 Sep): CPI elevated in 2H26.",
                     '30': "Kotecki (29 Sep): a hike debate from October, a decision in November at the earliest; Pekao sees a November hike."}, R))
    V.append(("August CPI 3.4% (final, 15 Sep; flash 31 Aug, 3.1% expected)" if ge(R, '16') else "August flash CPI 3.4% (31 Aug; 3.1% expected, fuels +24% y/y)")
             + ("; core 3.3% (16 Sep)" if ge(R, '17') else "; core 3.1% in July") + ("; September flash CPI (30 Sep) is seen at ~4.0-4.1%" if ge(R, '29') else "") + ".")
    V.append(latest({'01': "The fuel VAT cut and price cap ended on 31 Aug; pump prices are rising.",
                     '02': "No money to extend the fuel package (Motyka, 1 Sep).",
                     '16': "The cabinet re-adopted the windfall tax (~PLN 4bn) to fund a renewed fuel package (Tusk: CPN back if signed).",
                     '18': "The President is tabling his own fuel bill (zero retail fuel tax, margin cap); the windfall tax is back in parliament.",
                     '23': "The President calls the windfall tax unconstitutional (22 Sep); a renewed fuel package depends on it.",
                     '25': "The Senate passed the windfall tax unamended (24 Sep); a renewed fuel package depends on it.",
                     '28': "The Senate passed the windfall tax (24 Sep); Motyka expects the President to sign it."}, R))
    pricing = fra_s + " " + " ".join(V)
    risk = latest({'01': "August CPI jumped to 3.4% (3.1% expected), FRAs price hikes and the 10Y tests 6%; risks: oil and the US-Iran escalation, the 2027 budget (GG deficit 7.1%) and September supply (switch 2 Sep, sales 16 and 23 Sep).",
                   '03': "August CPI 3.4%, FRAs pricing hikes and the 10Y above 6%; risks: oil and the US-Iran escalation, the 2027 budget (GG deficit 7.1%), Moody's review (18 Sep) and the 16 and 23 Sep sales.",
                   '11': "The MPC held but Glapiński ruled out cuts, while the long end follows global yields (Bund >3.4%, UST10 ~4.9%) and Brent >$100; risks: the Fed (16 Sep), Moody's (18 Sep) and the 16 and 23 Sep sales.",
                   '15': "A global bond rout (UST10 >5%) and Brent ~$108 pushed the 10Y to ~6.4%; MPC members talk of hikes if CPI stays above 4%; risks: the Fed (16 Sep), Moody's (18 Sep), the 16 and 23 Sep sales and the 2027 budget.",
                   '21': "Moody's cut Poland to A3 (18 Sep; stable) and the 10Y is ~6.3% with FRAs pricing large hikes; risks: oil and the Gulf, US yields above 5%, the 23 Sep sale, September flash CPI (30 Sep) and the November projection.",
                   '24': "Strong demand at the 23 Sep sale (cover 1.88) did not stop the sell-off and PLN is at a two-year low; risks: US yields at 2007 highs, oil, a 4-handle CPI (30 Sep) and an NBP hike debate.",
                   '29': "The 10Y is back at ~6.4% and FRAs price large hikes; risks: September flash CPI (30 Sep, ~4%), the Q4 supply plan (30 Sep), oil and the US-Iran talks, and the November projection."}, R)
    nxt = "MPC next: Oct" if held else "MPC next: 8-9 Sep"
    policy = dict(nbp_reference=3.75, next_mpc_label=nxt, pricing_text=pricing, risk_text=risk)
    # ---------------- macro
    cpi = dict(v=3.4, m=("Aug (GUS final, 15 Sep; +0.3% m/m)" if ge(R, '16') else "Aug flash (GUS, 31 Aug; 3.1% expected)") + ("; core 3.3%" if ge(R, '17') else "; core 3.1% (Jul)"))
    proj = ("NBP July projection (8-10 Jul): central paths CPI 2.9% / 2.7% / 2.2% (2026-28), core 3.0% / 3.0% / 2.4%, GDP 3.7% / 2.8% / 3.0%"
            + ("; Credit Agricole (7 Sep): CPI near 5% in December, a hike after the November projection" if ge(R, '08') else "")
            + ("; Moody's (18 Sep): GG deficit ~7% in 2026-27, debt 68.9% in 2027" if ge(R, '21') else "") + ". The November projection is the next marker.")
    fiscal = ("2025 general-government deficit 7.3% of GDP, debt 59.7%; 2026 deficit cap PLN 271.7bn"
              + ("; budget deficit after August ~PLN 151bn (55.6% of the limit, 15 Sep)" if ge(R, '16') else "; budget deficit after July PLN 141.1bn (51.9% of the limit)")
              + ("; final 2027 draft (29 Sep): central deficit PLN 281.2bn; debt strategy 2027-30: PDP below 60%, the 55% threshold likely exceeded in 2028" if ge(R, '30')
                 else "; 2027 draft (28 Aug): central deficit PLN 282.6bn, GG deficit 7.1% of GDP in 2026 and 2027, gross needs PLN 565bn")
              + ("; Q2 EDP debt 64.5% of GDP (10 Sep)" if ge(R, '11') else "") + ("; Fiscal Council (14 Sep): the 2027 draft entrenches a deep imbalance" if ge(R, '15') else "")
              + (latest({'16': "; the cabinet re-adopted the windfall tax (15 Sep)", '21': "; the Sejm re-passed the windfall tax", '25': "; the Senate passed the windfall tax (24 Sep)"}, R) or "")
              + "; the fuel VAT cut and price cap ended on 31 Aug.")
    fin = latest({'01': "~75% (MoF, 26 Aug)", '17': "~77% (MoF, 16 Sep)", '24': "~79% (MoF, 23 Sep)"}, R)
    acc = "budget accounts PLN 188.6bn at end-August (MoF, 8 Sep)" if ge(R, '09') else "budget accounts >PLN 180bn expected at end-August (Drop, 31 Aug)"
    rat = latest({'01': "Fitch A- negative (affirmed 21 Aug); S&P A-/stable (next review 6 Nov); Moody's A2 negative; Scope A negative.",
                  '03': "Fitch A- negative (affirmed 21 Aug); S&P A-/stable (next review 6 Nov); Moody's A2 negative - its review is due on 18 Sep.",
                  '21': "Moody's cut Poland to A3 from A2 (18 Sep; outlook stable; its first-ever downgrade of Poland) - all three agencies now at A-/A3; Fitch A- negative (21 Aug); S&P A-/stable (next 6 Nov)."}, R)
    frisk = (f"2026 needs {fin} financed; {acc}" + (SW_TXT.replace(" 2 Sep switch", "; 2 Sep switch").rstrip('.') if ge(R, '03') else "")
             + ("; BGK priced USD 2.5bn of FPC bonds (1 Sep)" if ge(R, '03') else "") + ". " + rat)
    base = (("The NBP held at 3.75% on 9 Sep" if held else "The NBP held at 3.75% on 8 Jul (next decision 9 Sep)") + "; August CPI 3.4% y/y; Q2 GDP 3.9% y/y. Ratings: "
            + ("Moody's A3 stable (cut 18 Sep), Fitch A- negative, S&P A- stable." if ge(R, '21') else "Fitch A- negative, Moody's A2 negative, S&P A- stable."))
    macro = dict(cpi=cpi, projection_text=proj, fiscal_text=fiscal, fiscal_risk_text=frisk, backdrop_text=base + " " + WK_PL[d] + " Abroad: " + AB[d])
    # ---------------- calendar
    plan = ("MoF September plan (31 Aug): a switch on 2 Sep (buys back PS1026, WZ1126, OK0127, PS0527, DS0727) and sale auctions on 16 and 23 Sep (PLN 7-12bn each; "
            "OK0129, NZ0331, PS1031, DS0436, NZ0936); no T-bills.")
    if R == '2026-09-02':
        plan += " 2 Sep switch: sells OK0129, NZ0331, PS1031, DS1033, DS0436 and NZ0936."
    if ge(R, '03'):
        plan += SW_TXT
    if R in ('2026-09-15', '2026-09-16'):
        plan += " 16 Sep offer (14 Sep): PLN 7-10bn in NZ0928, OK0129, NZ0331, PS1031 and DS0436."
    if ge(R, '17'):
        plan += sale_txt('2026-09-16')
    if R in ('2026-09-22', '2026-09-23'):
        plan += " 23 Sep offer (21 Sep): PLN 7-12bn in NZ0928, OK0129, NZ0331, PS1031, DS1034 and DS0436."
    if ge(R, '24'):
        plan += sale_txt('2026-09-23')
    plan += latest({'01': " BGK: FPC tenders on 10 and 24 Sep (Q3 plan).",
                    '03': " BGK priced USD 2.5bn of FPC bonds (1 Sep); FPC tenders on 10 and 24 Sep.",
                    '11': " BGK FPC (10 Sep): PLN 1.23bn (demand 2.13bn) plus 0.18bn; next tender 24 Sep.",
                    '25': " BGK FPC: 10 Sep PLN 1.23bn plus 0.18bn; 24 Sep PLN 1.46bn (demand 1.85bn)."}, R)
    if ge(R, '29'):
        plan += " MoF issued PLN 150m of bonds to the University of Warsaw (28 Sep). The Q4 supply plan is due 30 Sep."
    left = [s for s, need in (('2 Sep (switch)', '02'), ('16 Sep', '16'), ('23 Sep', '23')) if not ge(R, need) or R == f'2026-09-{need}']
    timing = ("The Aug 2025-Feb 2026 pattern (auction-day close the cheapest point of the week) comes from a rally regime; March's sell-off broke it and April's auction days cheapened on average. "
              + (f"Remaining September operations: {', '.join(left)}. " if left else "September supply is done (PLN 22.0bn sold in two sales plus 1.85bn additional, and the 2 Sep switch, net +0.06bn); the Q4 plan is due at end-September. ")
              + ("MPC 8-9 Sep: a hold is expected." if not held else
                 ("Next MPC in October: a hike debate, a decision in November at the earliest (Kotecki, 29 Sep)." if ge(R, '30') else "Next MPC in October; the November projection is the next marker.")))
    if ge(R, '17'):
        timing += " Covers: 1.60 (16 Sep)" + (", 1.88 (23 Sep)" if ge(R, '24') else "") + " vs 1.37-1.61 in August."
    ev = []
    if not held:
        ev.append(A('2026-09-09', 'MPC', 'MPC decision (8-9 Sep)', 'Hold expected.', 'NBP, 9 Jul'))
    ev += [A('2026-09-01', 'Data', 'S&P manufacturing PMI (August)', '', 'S&P calendar'),
           A('2026-09-02', 'Auction', 'MoF switch auction', 'Sells OK0129, NZ0331, PS1031, DS1033, DS0436, NZ0936; buys back PS1026, WZ1126, OK0127, PS0527, DS0727.', 'MoF September plan, 31 Aug'),
           A('2026-09-04', 'Data', 'US August payrolls', '', 'BLS calendar'),
           A('2026-09-10', 'MPC', 'Glapiński press conference', '15:00.' if ge(R, '08') else '', 'NBP, 7 Sep' if ge(R, '08') else 'NBP'),
           A('2026-09-10', 'CB', 'ECB decision', '25bp hike priced.', 'ECB calendar'),
           A('2026-09-10', 'Auction', 'BGK FPC tender', '', 'BGK, 8 Sep' if ge(R, '09') else 'BGK Q3 plan, 30 Jun'),
           A('2026-09-11', 'Data', 'US August CPI', '', 'BLS calendar'),
           A('2026-09-14', 'Data', 'NBP July current account', '', 'NBP calendar'),
           A('2026-09-15', 'Data', 'GUS final August CPI', '', 'GUS calendar'),
           A('2026-09-16', 'Auction', 'MoF sale auction PLN ' + ('7-10bn' if ge(R, '15') else '7-12bn'),
             'NZ0928, OK0129, NZ0331, PS1031, DS0436.' if ge(R, '15') else 'OK0129, NZ0331, PS1031, DS0436, NZ0936 (plan).', 'MoF offer, 14 Sep' if ge(R, '15') else 'MoF September plan, 31 Aug'),
           A('2026-09-16', 'Data', 'NBP core inflation (August)', '', 'NBP calendar'),
           A('2026-09-16', 'CB', 'FOMC decision (15-16 Sep)', '', 'Fed calendar'),
           A('2026-09-17', 'CB', 'BoE and CNB decisions', '', 'BoE/CNB calendars'),
           A('2026-09-18', 'Data', 'GUS August industry, PPI', '', 'GUS calendar'),
           A('2026-09-21', 'Data', 'GUS August wages, construction', '', 'GUS calendar'),
           A('2026-09-22', 'Data', 'GUS August retail sales; NBP M3', '', 'GUS/NBP calendars'),
           A('2026-09-22', 'CB', 'MNB decision', '', 'MNB calendar'),
           A('2026-09-23', 'Auction', 'MoF sale auction PLN 7-12bn', 'NZ0928, OK0129, NZ0331, PS1031, DS1034, DS0436.' if ge(R, '22') else 'OK0129, NZ0331, PS1031, DS0436, NZ0936 (plan).',
             'MoF offer, 21 Sep' if ge(R, '22') else 'MoF September plan, 31 Aug'),
           A('2026-09-24', 'Auction', 'BGK FPC tender', '', 'BGK Q3 plan, 30 Jun'),
           A('2026-09-25', 'Cash flow', 'WZ0330/WZ0930 coupon reset', 'New coupon 3.88% (MoF, 22 Sep).' if ge(R, '23') else 'Set from WIBOR 6M fixings before the MoF notice.', 'bond terms'),
           A('2026-09-30', 'Index', 'GPWB/TBSP periodic portfolio change', 'Communique (28 Sep): PS1031 enters TBSP; TBSP YTM 5.50%.' if ge(R, '29') else 'Maturity-window changes (see Index section).',
             'GPW Benchmark' + (', 28 Sep' if ge(R, '29') else ' rules')),
           A('2026-09-30', 'Data', 'GUS September flash CPI', '~4.0-4.1% expected.' if ge(R, '29') else '', 'GUS calendar')]
    if ge(R, '03'):
        ev.append(A('2026-09-18', 'Rating', "Moody's review of Poland (A2, negative)", 'After the close.', 'Erste, 2 Sep'))
    if ge(R, '17'):
        ev.append(A('2026-10-28', 'CB', 'FOMC decision (27-28 Oct)', '', 'Fed calendar'))
    if ge(R, '29'):
        ev.append(A('2026-09-30', 'Auction', 'MoF Q4 supply plan', '', 'PAP weekly, 28 Sep'))
    ev = sorted(ev, key=lambda e: (e['date'], e['type']))
    calendar = dict(plan_text=plan, timing_text=timing, events=ev)
    # ---------------- core: central banks, CPI
    cp = copy.deepcopy(F0['core_policy'])
    cp['Poland'].update(pricing=f"FRAs ~{abs(x)}bp of {'cuts' if x > 0 else 'hikes'} within 12M ({L} close)" if abs(x) >= 5 else f"FRAs: no net move within 12M ({L} close)")
    if held:
        cp['Poland'].update(last="held 9 Sep 2026 (3.75%)", next="Oct 2026", tone="wait",
                            stance=latest({'10': "On hold; statement unchanged", '11': "On hold; cuts ruled out (Glapiński, 10 Sep)",
                                           '14': "On hold; members flag hikes if CPI stays above 4%", '24': "On hold; hike debate ahead (Kotecki)"}, R))
    else:
        cp['Poland'].update(last="held 8 Jul 2026 (3.75%)", next="8-9 Sep 2026", stance="On hold; a September hold expected", tone="wait")
    if ge(R, '11'):
        cp['Euro area'].update(rate=2.5, rate_disp="2.50", last="hiked 10 Sep (+25bp to 2.50%)", next="Oct 2026", stance="Hiking; meeting-by-meeting", tone="avoid", pricing=EZ[d])
    else:
        cp['Euro area'].update(rate=2.25, rate_disp="2.25", last="held 23 Jul (2.25%)", next="10 Sep 2026", stance="On hold; September hike priced", tone="wait", pricing=EZ[d])
    if ge(R, '17'):
        cp['United States'].update(rate=3.875, rate_disp="3.75-4.00", last="hiked 16 Sep (+25bp, 12-0); dots: one more in 2026", next="27-28 Oct 2026", stance="Hiking", tone="avoid", pricing=US[d])
    else:
        cp['United States'].update(last="held 29 Jul (9-3; Hammack, Kashkari, Logan for +25bp)", next="15-16 Sep 2026", stance="On hold; a September hike priced", tone="wait", pricing=US[d])
    if ge(R, '18'):
        cp['United Kingdom'].update(last="held 17 Sep (6-3; Greene, Mann, Pill for +25bp)", next="Nov 2026", stance="On hold; a November hike priced", tone="wait", pricing=UK[d])
    else:
        cp['United Kingdom'].update(last="held 30 Jul (6-3; Greene, Mann, Pill for +25bp)", next="17 Sep 2026", stance="On hold; upside inflation risks", tone="wait", pricing=UK[d])
    if ge(R, '18'):
        cp['Czechia'].update(rate=3.75, rate_disp="3.75", last="held 17 Sep (3.75%, unanimous)", next="Nov 2026", stance="On hold; a November hike possible", tone="wait", pricing="no pricing found")
    else:
        cp['Czechia'].update(rate=3.75, rate_disp="3.75", last="held 6 Aug (3.75%, 7-0)", next="17 Sep 2026", stance="On hold after the June hike", tone="wait", pricing="no pricing found")
    if ge(R, '23'):
        cp['Hungary'].update(rate=5.5, rate_disp="5.50", last="held 22 Sep (5.50%); target 2.5% from 2028", next="Oct 2026", stance="On hold after four cuts", tone="wait", pricing="BUBOR below the base rate")
    else:
        cp['Hungary'].update(rate=5.5, rate_disp="5.50", last="cut 25 Aug (-25bp to 5.50%)", next="22 Sep 2026", stance="Easing", tone="go", pricing="BUBOR below the base rate")
    cp['Romania'].update(last="held 10 Aug (6.50%)", next="not found", pricing="not found")
    cc = copy.deepcopy(F0['core_cpi'])
    cc['Poland'] = dict(v=3.4, m="Aug" + ("" if ge(R, '16') else " flash"))
    cc['Euro area'] = dict(v=3.2, m="Aug (core 2.4)") if ge(R, '18') else (dict(v=3.3, m="Aug flash (core 2.4)") if ge(R, '02') else dict(v=2.9, m="Jul (core 2.5)"))
    cc['United States'] = dict(v=3.4, m="Aug (core 2.4)") if ge(R, '14') else dict(v=3.4, m="Jul (core 2.5)")
    cc['United Kingdom'] = dict(v=3.1, m="Aug (core 2.6)") if ge(R, '17') else dict(v=2.9, m="Jul (core 2.6)")
    cc['Czechia'] = latest(CZ, R)
    cc['Hungary'] = dict(v=1.3, m="Aug") if ge(R, '09') else dict(v=1.2, m="Jul")
    cc['Romania'] = dict(v=6.2, m="Aug") if ge(R, '14') else dict(v=8.2, m="Jul")
    note = (F0['core_policy_note'].split(' Later releases')[0] + " Later releases used where published by the info cut-off (GUS, Eurostat, BLS, ONS, CZSO, KSH, INS; FOMC "
            + ("16 Sep" if ge(R, '17') else "29 Jul") + ", ECB " + ("10 Sep" if ge(R, '11') else "23 Jul") + ", BoE " + ("17 Sep" if ge(R, '18') else "30 Jul")
            + ", CNB " + ("17 Sep" if ge(R, '18') else "6 Aug") + ", NBR 10 Aug, MNB " + ("22 Sep" if ge(R, '23') else "25 Aug") + ").")
    good = v.get('cds5y') and v.get('pl_bund_10y')
    spr = (f" Poland's 5Y CDS was {v['cds5y']}bp and the 10Y spread to Bunds {v['pl_bund_10y']}bp on benchmark bonds (Erste, {L} close)." if good else "")
    regime = latest({'01': "Regime: US-Iran strikes resumed (30-31 Aug) amid a global long-end sell-off - Bund 3.3-3.4%, gilt >5.25%, Brent ~$90-95; ",
                     '08': "Regime: attacks on Saudi energy sites - Brent toward $100, Bund at a 15-year high; ",
                     '11': "Regime: an oil shock (Brent $108) and global tightening - the ECB hiked to 2.50%, the Fed is priced to hike; ",
                     '15': "Regime: a global bond rout - UST10 above 5% for the first time since 2007, Bund >3.5%, Brent ~$108; ",
                     '17': "Regime: the Fed hiked (16 Sep) and signalled more; UST10 ~5%, Brent $103-108; ",
                     '22': "Regime: Iran's Hormuz offer pulled Brent toward $100, but US yields are back at 2007 highs and the OAT-Bund spread is >100bp; ",
                     '29': "Regime: UST10 5.26%, Bund above 3.6%, Brent ~$105 and hikes priced at the ECB, BoE and Fed; "}, R)
    regime += (f"the NBP {'held at 3.75% on 9 Sep' if held else 'is at 3.75%'} while FRAs price {pr}; the ECB " + ("hiked to 2.50% on 10 Sep" if ge(R, '11') else "(2.25%) is priced for a 10 Sep hike")
               + ", the Fed " + ("hiked to 3.75-4.00% on 16 Sep" if ge(R, '17') else "is priced for a September hike") + ", the BoE " + ("held 6-3 on 17 Sep" if ge(R, '18') else "held 6-3 in July")
               + ", the CNB " + ("held at 3.75% on 17 Sep" if ge(R, '18') else "is at 3.75%") + " and the MNB " + ("held at 5.50% on 22 Sep." if ge(R, '23') else "cut to 5.50% on 25 Aug."))
    core_text = regime + spr + " " + GLOB[d]
    tk = list(Q0['takeaways_html'])
    tk[2] = latest({'01': "<b>Supply:</b> BGK FPC tenders on 10 and 24 Sep (Q3 plan); August tenders: 1.61bn (13 Aug) and 1.48bn (20 Aug) plus additional sales.",
                    '03': "<b>Supply:</b> BGK priced USD 2.5bn of FPC bonds on 1 Sep; FPC tenders on 10 and 24 Sep.",
                    '11': "<b>Supply:</b> BGK sold PLN 1.23bn of FPC on 10 Sep (demand 2.13bn) plus 0.18bn, after USD 2.5bn abroad (1 Sep); next tender 24 Sep.",
                    '25': "<b>Supply:</b> BGK sold PLN 1.46bn of FPC on 24 Sep (demand 1.85bn), after 1.23bn plus 0.18bn on 10 Sep and USD 2.5bn abroad (1 Sep)."}, R)
    mof_asof = latest({'01': "26 Aug 2026 sale", '03': "2 Sep 2026 switch", '17': "16 Sep 2026 sale", '24': "23 Sep 2026 sale"}, R)
    au = {"MoF auctions & switch results": dict(as_of=mof_asof, published="auction days", source="MoF wholesale-bond database (rows whose same-day release PAP confirms); MoF/PAP communiques",
                                                note="September plan (31 Aug): a switch and two sales, no T-bills. MoF offers are used only from their first dated mention."
                                                + (" The University of Warsaw bonds (PLN 150m, 28 Sep) are quoted in text, not added to the auction rows." if ge(R, '29') else "")),
          "Index portfolios (GPWB 1-3Y, 1-4Y, TBSP)": dict(as_of="31 Aug 2026 change (holdings 26 Aug)", published="27 Aug 2026", source="GPW Benchmark 'Portfele obligacji' communique",
                                                          note="No entries or exits; units match MoF settlements to 26 Aug."
                                                          + (" The 30 Sep communique (28 Sep: PS1031 enters TBSP) is quoted in text only." if ge(R, '29') else "")),
          "NBP rates, MPC comments, 2026 MPC schedule": dict(as_of=("9 Sep 2026 decision (hold)" if held else "8 Jul 2026 decision (hold)") + "; comments to " + WIN[R], published="<= " + WIN[R].split('-')[-1],
                                                             source="NBP/MPC; PAP/Bloomberg/press interviews (first dated mention)", note=""),
          "Bank views": dict(as_of=f"to {WIN[R]}", published=f"<= {WIN[R].split('-')[-1]}", source="PKO, Erste, Millennium, ING, Pekao, Credit Agricole, Citi, EY, Noble; PAP", note="Only commentary published by the info cut-off."),
          "CPI, core CPI, GDP, NBP projection": dict(as_of="Aug 2026 CPI " + ("final" if ge(R, '16') else "flash") + ("; core Aug" if ge(R, '17') else "; core Jul") + "; Q2 GDP (revised 3.9%); NBP July projection",
                                                     published="31 Aug (flash, GDP)" + (", 15 Sep (final)" if ge(R, '16') else "") + (", 16 Sep (core)" if ge(R, '17') else ""), source="GUS, NBP", note=""),
          "Ratings & 2026 review calendar": dict(as_of=f"to {WIN[R]}", published="agency releases", source="S&P, Fitch, Moody's, Scope, DBRS; MoF; PAP", note=rat),
          "Central banks (ECB, Fed, BoE, CNB, MNB, BNR), peer CPI": dict(as_of=f"decisions and prints published by {WIN[R].split('-')[-1]}", published="release dates", source="ECB, Fed, BoE, CNB, MNB, NBR; Eurostat, BLS, ONS, CZSO, KSH, INS; pricing via CME FedWatch, PAP/LSEG, Trading Economics",
                                                                         note="Market pricing quoted with its own date.")}
    if ge(R, '23'):
        au["WZ coupons"] = dict(as_of="periods from 25 Sep 2026 (WZ0330/WZ0930: 3.88%); WZ1126-WZ0533 3.96% from 25 May", published="22 Sep 2026 (PDF 11:47)",
                                source="MoF rate notice (WIBOR 6M 18/21/22 Sep: 3.88/3.89/3.88)",
                                note="Applied in the floater engine from the 25 Sep close." if ge(R, '28') else "Applied from the 25 Sep close.")
    nfa = dict(input=f"New facts {WIN[R]} 2026", as_of=WIN[R], published=WIN[R],
               source="PAP feed (strefainwestorow.pl), MoF, NBP, GUS, BGK, GPW Benchmark, Eurostat, BLS, CME FedWatch, Trading Economics, Odaily, ECB/Fed/BoE/CNB/MNB/NBR, rating agencies, bank research",
               note="Facts placed in the window they were first published; PAP summary times are upper bounds.")
    od = dict(policy={'nbp_reference': 3.75, 'nbp_deposit': 3.25, 'nbp_lombard': 4.25, 'last_change': "4 Mar 2026 (-25bp, eff. 5 Mar); held 9 Apr, 6 May, 2 Jun, 8 Jul" + (" and 9 Sep" if held else ""),
                      'next_mpc': "2026-10" if held else "2026-09-08/09"},
              facts=dict(policy=policy, macro=macro, calendar=calendar, core_policy={'_replace': True, '_value': cp}, core_cpi={'_replace': True, '_value': cc}, core_policy_note=note, core_text=core_text),
              quasi_takeaways=tk, audit_updates=au, new_facts_audit=nfa)
    adds = ops_add(R)
    if adds:
        od['mof_ops_add'] = adds
    if ge(R, '28'):
        od['floaters_update'] = {t: {'coupon': 3.88, 'period_start': '2026-09-25'} for t in ('WZ0330', 'WZ0930')}
    if R == '2026-09-30':
        od['settlement_note'] = "T+2 = 1 Oct"
    OUT[R] = od
json.dump(OUT, open(SP / 'sep/facts_days.json', 'w'), indent=1, ensure_ascii=False)
print('ok', len(OUT))
