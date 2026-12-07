"""Per-day point-in-time narrative for the 1-31 Jul 2026 reports -> jul/facts_days.json (merged into the day specs).
Every statement below sits in the window in which it was first published (research/facts_*.json, notes_*.md).
MoF offers are used only from their first dated mention; the 10 Jul T-bill result is the MoF database row (no dated in-window
report; the usual same-day MoF release is assumed, so it enters the 13 Jul report). T-bills and ARP capital transfers are not
added to the bond-auction rows (mof_ops_add)."""
import copy, json, pathlib, sys
SP = pathlib.Path('/tmp/claude-0/-home-user-Polish-FixedIncome/f82df0b1-d4bb-529b-9fb4-ff4ddefccef7/scratchpad')
REPO = pathlib.Path('/home/user/Polish_FixedIncome')
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from wk_jul import WK_PL, AB, US, EZ, UK, GLOB, CZ  # noqa: E402
F0 = json.load(open(REPO / 'data/snapshots/2026-06-30/facts.json'))
Q0 = json.load(open(REPO / 'data/snapshots/2026-06-30/quasi_inputs.json'))
FX = json.load(open(SP / 'agent_jul_fix/fixings.json'))['by_date']
CV = {**json.load(open(SP / 'agent_jul_curves1/curves.json')), **json.load(open(SP / 'agent_jul_curves2/curves.json'))}
P1 = json.load(open(SP / 'agent_jul_plfacts1/facts.json'))
P2 = json.load(open(SP / 'agent_jul_plfacts2/facts.json'))
OPS = {o['date']: o for P in (P1, P2) for o in P['mof_ops'] if isinstance(o, dict) and o.get('lines') and o.get('type') != 'tbill_sale'}
RS = ['01', '02', '03', '06', '07', '08', '09', '10', '13', '14', '15', '16', '17', '20', '21', '22', '23', '24', '27', '28', '29', '30', '31']
DAYS = [f'2026-07-{d}' for d in RS]
CUTS = ['2026-06-30'] + DAYS[:-1]
WINS = ['30 Jun', '1 Jul', '2 Jul', '3-5 Jul', '6 Jul', '7 Jul', '8 Jul', '9 Jul', '10-12 Jul', '13 Jul', '14 Jul', '15 Jul', '16 Jul', '17-19 Jul',
        '20 Jul', '21 Jul', '22 Jul', '23 Jul', '24-26 Jul', '27 Jul', '28 Jul', '29 Jul', '30 Jul']
CUT, WIN = dict(zip(DAYS, CUTS)), dict(zip(DAYS, WINS))
ge = lambda R, d: R >= '2026-07-' + d
lab = lambda C: f"{int(C[8:])} {'Jun' if C[5:7] == '06' else 'Jul'}"
A = lambda dt_, ty, ti, no='', sd='': dict(date=dt_, type=ty, title=ti, note=no, source_date=sd)


def latest(dct, R):
    k = max([kk for kk in dct if ge(R, kk)], default=None)
    return dct[k] if k else None


def ops_add(R):
    out = []
    for d, need in (('2026-07-15', '16'), ('2026-07-23', '24'), ('2026-07-29', '30')):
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
    ys = ", ".join(f"{s} {ls[s]['avg_yield']:.3f}%" for s in ('OK0129', 'PS0130', 'PS0731', 'DS1034', 'DS0436', 'WS0437', 'WS0447') if s in ls and ls[s].get('avg_yield') and ls[s].get('sold_mn'))
    return (f" {int(d[8:])} Jul sale: PLN {o['total_sold_mn']/1000:.2f}bn vs {o['total_demand_mn']/1000:.2f}bn demand (cover {o['total_demand_mn']/o['total_sold_mn']:.2f})"
            f" plus {o['additional_sale']['total_mn']/1000:.2f}bn; {ys}.")


OUT = {}
for R in DAYS:
    d = R[8:]; C = CUT[R]; w = FX[C]['wibor']; v = CV[R]; fra = v['fra']; L = lab(C)
    x = round((w['3m'] - fra['9x12']) * 100 / 5) * 5
    pr = f"roughly {abs(x)}bp of NBP {'cuts' if x > 0 else 'hikes'}" if abs(x) >= 5 else "no net NBP move"
    fra_s = f"FRAs at the {L} close (1x4 {fra['1x4']:.2f}, 3x6 {fra['3x6']:.2f}, 6x9 {fra['6x9']:.2f}, 9x12 {fra['9x12']:.2f} vs WIBOR 3M {w['3m']:.2f}) price {pr} within 12 months."
    held = ge(R, '09')
    # ---------------- policy
    if not held:
        V = ["The MPC held at 3.75% on 2 Jun; the 7-8 Jul meeting, with the NBP July projection, is expected to hold."]
    else:
        V = ["The MPC held at 3.75% on 8 Jul" + ("; July projection central paths: CPI 2.9% / 2.7% / 2.2%, GDP 3.7% / 2.8% / 3.0% (2026-28)" if ge(R, '13')
                                                 else "; the July projection's 50% bands put CPI at 2.4-3.3% (2026) and 1.5-4.0% (2027)")
             + ("; Glapiński (9 Jul): he may propose a 25bp cut after the summer if conditions hold, a 2026 cut 'probable', two ruled out." if ge(R, '10') else ".")]
    V.append(latest({'01': "Duda (18 Jun): stable rates the base case; the May voting record shows Tyrowicz's +100bp motion rejected again.",
                     '07': "PAP survey (6 Jul): a hold on 8 Jul and through 2027, risks tilted to cuts.",
                     '09': "PAP survey (6 Jul): a hold through 2027, risks tilted to cuts; banks see flat rates in 2026.",
                     '13': "Kotecki (10 Jul): grounds to consider a cut later in 2026, no rush; Wnorowski (10 Jul): at most one cut in 2026 and he would struggle to back it; June minutes (10 Jul): the CPI outlook is very uncertain.",
                     '16': "Zarzecki (Bloomberg, first reported 15 Jul): no cut in September or in 2026, a hike likelier if the MPC moves in Q1 2027; Kotecki (10 Jul): grounds for a cut later in 2026.",
                     '17': "Zarzecki (16 Jul): 3.75% at least to the turn of 2026/27, then risks favour hikes; the June voting record shows Tyrowicz's +100bp motion rejected again.",
                     '21': "Masłowska (20 Jul): the projection points to a cut as the next move, probably in 2026, at most one; Zarzecki (16 Jul): a 2026 cut is premature.",
                     '23': "Tyrowicz (22 Jul): real rates are stimulative, no room for cuts; Masłowska (20 Jul): a cut next, at most one.",
                     '24': "Kotecki (23 Jul): with oil above $90 the situation differs from the July projection, September declarations are premature; Tyrowicz (22 Jul): no room for cuts."}, R))
    V.append(("June CPI 2.5% (final, 15 Jul; flash 30 Jun, 2.7% expected)" if ge(R, '16') else "June flash CPI 2.5% (30 Jun; 2.7% expected, -0.5% m/m)")
             + ("; core 3.0% (16 Jul)." if ge(R, '17') else "; core 3.1% in May.") + (" July flash CPI is due 31 Jul (2.8-3.2% expected)." if ge(R, '31') else ""))
    V.append(latest({'01': "VAT 8% on fuel and the price caps expire on 30 June.",
                     '02': "The fuel package ended on 30 June (VAT back to 23%, price caps gone); PKO: +0.4-0.5pp on CPI, Erste ~0.7-0.8pp on July CPI.",
                     '20': "The fuel package ended on 30 June; Tusk (17-19 Jul): the budget cannot keep funding cheap fuel, pump prices are rising again.",
                     '28': "Tusk (27 Jul): regulated fuel prices possible for the last two holiday weeks; a fuel VAT cut is floated.",
                     '30': "Tusk (29 Jul): a fuel price cap is possible; the fuel package ended on 30 June."}, R))
    pricing = fra_s + " " + " ".join(V)
    risk = latest({'01': "June flash CPI 2.5% and the end of the fuel package (July CPI +0.4-0.8pp) frame the 7-8 Jul MPC and projection; risks: oil and the Gulf, heavy Q3 supply (sales 15, 23 and 29 Jul, PLN 22-41bn) and a 6.5-7% deficit.",
                   '09': "The US-Iran interim deal collapsed (8 Jul) and oil rebounded while the MPC held with a benign projection; risks: Gulf escalation and oil, a weaker PLN (EUR/PLN 4.30+), July supply and the deficit.",
                   '10': "Glapiński opened the door to a post-summer cut (9 Jul) while hawks resist and the US-Iran war resumed; risks: oil (Brent back to $76-85), PLN weakness (EUR/PLN 4.33+), three July sales and the deficit.",
                   '20': "Iran stopped implementing the MoU and closed Hormuz again (17-19 Jul): Brent rose towards $87-101 and core yields to multi-year highs; risks: further escalation lifting FRAs back to hikes, the 23 and 29 Jul sales, and July CPI without fuel support.",
                   '27': "A pause in US-Iran fire (24-26 Jul) and ~PLN 32bn of DS0726 cash eased the sell-off; risks: renewed escalation, FRAs pricing hikes again, the 29 Jul sale, July flash CPI (31 Jul) and August supply; the MPC is on its summer break until 8-9 Sep.",
                   '30': "Fighting resumed (29 Jul) and the Fed held with three hike dissents; risks: oil back near $90, weak auction covers (1.12-1.20 in July), July flash CPI (31 Jul) and August supply; the MPC is split between a post-summer cut and hikes in 2027."}, R)
    nxt = "MPC next: 8-9 Sep" if ge(R, '10') else ("MPC next: Sep" if held else "MPC next: 7-8 Jul")
    policy = dict(nbp_reference=3.75, next_mpc_label=nxt, pricing_text=pricing, risk_text=risk)
    # ---------------- macro
    cpi = dict(v=2.5, m=("Jun (GUS final, 15 Jul; -0.5% m/m)" if ge(R, '16') else "Jun flash (GUS, 30 Jun; 2.7% expected)") + ("; core 3.0%" if ge(R, '17') else "; core 3.1% (May)"))
    if ge(R, '13'):
        proj = ("NBP July projection (8-10 Jul): central paths CPI 2.9% / 2.7% / 2.2% (2026-28), core 3.0% / 3.0% / 2.4%, GDP 3.7% / 2.8% / 3.0%; "
                "50% bands CPI 2.4-3.3% (2026), 1.5-4.0% (2027), 0.8-3.9% (2028)")
    elif held:
        proj = "NBP July projection (8 Jul, bands): CPI 2.4-3.3% (2026), 1.5-4.0% (2027), 0.8-3.9% (2028); GDP 3.0-4.4%, 1.8-3.7%, 1.9-4.1% (central paths due 10 Jul)"
    else:
        proj = ("NBP March projection (4 Mar; data to 19 Feb, war excluded): central path CPI 2.3% / 2.4% / 2.3% (2026-28), GDP 3.9% in 2026; "
                "NBP survey of economists (24 Jun): CPI 3.0% / 2.9% (2026-27)")
    proj += (("; IMF (8 Jul): GDP 3.4% / 2.4%" if ge(R, '09') else "") + ("; WIIW (2 Jul): GDP 3.7% in 2026" if ge(R, '03') else "")
             + ("; S&P (28 Jul): GDP 2.9%, deficit 6.9%, debt 65.2%" if ge(R, '29') else "") + (". The next projection is due in November." if held else ". The July projection (8 Jul) is the next marker."))
    fiscal = ("2025 general-government deficit 7.3% of GDP, debt 59.7%; 2026 deficit cap PLN 271.7bn"
              + ("; budget deficit after June PLN 123.7bn (45.5% of the limit, 15 Jul)" if ge(R, '16') else "; budget deficit after May PLN 108.2bn (~40% of the limit)")
              + "; EC (21 May): 2026 GG deficit 6.5%, debt 64.5%; EKF consensus (2 Jun): 6.9%" + ("; Q1 public-sector deficit PLN 15.5bn (GUS, 9 Jul)" if ge(R, '10') else "")
              + ("; Eurostat (21 Jul): Q1 GG debt 61.6% of GDP" if ge(R, '22') else "")
              + latest({'01': "; the Senate amended the fuel windfall tax (25 Jun)", '06': "; the Sejm accepted the Senate amendments to the windfall tax (~PLN 4bn)",
                        '27': "; the President sent the windfall-tax law to the Constitutional Tribunal (24-26 Jul)"}, R)
              + ("; the fuel package (VAT 8%, price caps) expires 30 June" if not ge(R, '02') else "; the fuel package ended on 30 June (cost ~PLN 4.7bn)")
              + ("; MoF: no room for new spending (20 Jul)" if ge(R, '21') else "") + ("; PIT options costed for 2027 (28 Jul)" if ge(R, '29') else "") + ".")
    fin = latest({'01': "~63% (Drop, 30 Jun)", '17': "~66% (MoF, 16 Jul)", '27': "~67% (MoF, after 23 Jul)", '31': "~70% (MoF, 30 Jul)"}, R)
    acc = "budget accounts PLN 259.2bn at end-June (MoF, 6 Jul)" if ge(R, '07') else "budget accounts >PLN 250bn expected at end-June (Drop, 30 Jun)"
    rat = latest({'01': "S&P A-/stable (8 May); Scope A negative (15 May); Fitch A- negative - its CEO (23 Jun) calls public finances the main rating risk; Moody's A2 negative.",
                  '29': "S&P's mid-year review (28 Jul): A-/stable, next review 6 Nov, deficit 6.9%, debt 65.2%; Scope A negative; Fitch A- and Moody's A2 negative outlooks."}, R)
    ds = latest({'06': "; DS0726 matures 25 Jul (last trading 21 Jul, GPW 3 Jul)", '22': "; DS0726 (>PLN 32bn, ING) matures 25 Jul, cash on 27 Jul",
                 '28': "; DS0726 (~PLN 32.2bn) was redeemed on 27 Jul"}, R) or ""
    frisk = (f"2026 needs {fin} financed; {acc}" + ("; 10 Jul 50-week T-bills PLN 4.0bn at 3.750% (MoF database)" if ge(R, '13') else "") + ds + ". " + rat)
    base = (("The NBP held at 3.75% on 8 Jul" if held else "The NBP held at 3.75% on 2 Jun (next MPC 7-8 Jul)") + "; June CPI 2.5% y/y; Q1 GDP 3.5% y/y."
            + " Ratings: Fitch A- negative, Moody's A2 negative, S&P A- stable.")
    macro = dict(cpi=cpi, projection_text=proj, fiscal_text=fiscal, fiscal_risk_text=frisk, backdrop_text=base + " " + WK_PL[d] + " Abroad: " + AB[d])
    # ---------------- calendar
    plan = ("MoF July plan (30 Jun): sale auctions on 15 Jul (PLN 7-13bn), 23 Jul (8-15bn) and 29 Jul (7-13bn) in OK0129, NZ0331, PS0731, DS0436 and NZ0936; "
            "a 50-week T-bill on 10 Jul (2-4bn); no switch. Q3: PLN 60-100bn in 7-8 sales plus 1-2 switches; ~63% of 2026 needs financed.")
    if R == '2026-07-10':
        plan += " 10 Jul T-bill offer (9 Jul): PLN 2-4bn of 50-week bills."
    if ge(R, '13'):
        plan += " 10 Jul T-bill (MoF database): PLN 4.0bn at 3.750% (demand 6.44bn) plus 0.35bn."
    if R in ('2026-07-14', '2026-07-15'):
        plan += " 15 Jul offer (13 Jul): PLN 7-13bn in OK0129, NZ0331, PS0731, DS1034, DS0436, NZ0936 and WS0437."
    if ge(R, '16'):
        plan += sale_txt('2026-07-15')
    if R in ('2026-07-22', '2026-07-23'):
        plan += " 23 Jul offer (21 Jul): PLN 9-13bn in OK0129, PS0130, NZ0331, PS0731, DS0436 and NZ0936."
    if ge(R, '24'):
        plan += sale_txt('2026-07-23')
    if R in ('2026-07-28', '2026-07-29'):
        plan += " 29 Jul offer (27 Jul): PLN 9-13bn in OK0129, NZ0331, PS0731, DS1034, DS0436, NZ0936 and WS0447."
    if ge(R, '30'):
        plan += sale_txt('2026-07-29')
    if ge(R, '15'):
        plan += " Bonds issued to ARP outside auctions: PLN 194m (14 Jul)" + (" and 650m (20 Jul)" if ge(R, '22') else "") + " of OK0129, NZ0331, PS0731 and DS0436."
    plan += latest({'01': " BGK Q3 plan (30 Jun): six FPC tenders (16 and 30 Jul, 13 and 20 Aug, 10 and 24 Sep).",
                    '17': " BGK FPC (16 Jul): PLN 3.04bn sold (demand 3.47bn) plus 0.30bn; next tender 30 Jul.",
                    '29': " BGK FPC (16 Jul): PLN 3.04bn plus 0.30bn; the 30 Jul tender includes a new FPC0931 (min PLN 0.5bn).",
                    '31': " BGK FPC: 16 Jul PLN 3.04bn plus 0.30bn; 30 Jul PLN 2.68bn (demand 4.19bn) plus 0.49bn."}, R)
    if ge(R, '31'):
        plan += " The August supply plan is due 31 Jul."
    left = [s for s, need in (('10 Jul (T-bill)', '10'), ('15 Jul', '15'), ('23 Jul', '23'), ('29 Jul', '29')) if not ge(R, need) or R == f'2026-07-{need}']
    timing = ("The Aug 2025-Feb 2026 pattern (auction-day close the cheapest point of the week) comes from a rally regime; March's sell-off broke it and April's auction days cheapened on average. "
              + (f"Remaining July operations: {', '.join(left)}. " if left else "July supply is done (PLN 33.5bn sold in three sales plus 2.17bn additional, and a PLN 4.0bn T-bill); the August plan is due at end-July. "))
    timing += ("MPC 7-8 Jul (with the July projection): a hold is expected." if not held else
               ("Next MPC 8-9 Sep (moved from early September; Glapiński floated a post-summer cut)." if ge(R, '10') else "Next MPC in September, after the summer break."))
    if ge(R, '16'):
        timing += " Covers: 1.20 (15 Jul)" + (", 1.16 (23 Jul)" if ge(R, '24') else "") + (", 1.12 (29 Jul)" if ge(R, '30') else "") + " vs 1.28-1.52 in June."
    ev = []
    if not held:
        ev.append(A('2026-07-08', 'MPC', 'MPC decision (7-8 Jul) with the NBP July projection', 'Hold expected.', 'NBP; PAP weekly, 29 Jun'))
    ev += [A('2026-07-01', 'Data', 'S&P manufacturing PMI (June)', '', 'S&P calendar'),
           A('2026-07-02', 'Data', 'US June payrolls (US holiday 3 Jul)', '', 'BLS calendar'),
           A('2026-07-09', 'MPC', 'Glapiński press conference', '', 'NBP'),
           A('2026-07-10', 'Auction', 'MoF 50-week T-bill PLN 2-4bn', '', 'MoF July plan, 30 Jun'),
           A('2026-07-14', 'Data', 'US June CPI; NBP May current account', '', 'BLS/NBP calendars'),
           A('2026-07-15', 'Auction', 'MoF sale auction PLN 7-13bn', 'OK0129, NZ0331, PS0731, DS1034, DS0436, NZ0936, WS0437.' if ge(R, '14') else 'OK0129, NZ0331, PS0731, DS0436, NZ0936 (plan).',
             'MoF offer, 13 Jul' if ge(R, '14') else 'MoF July plan, 30 Jun'),
           A('2026-07-15', 'Data', 'GUS final June CPI', '', 'GUS calendar'),
           A('2026-07-16', 'Data', 'NBP core inflation (June)', '', 'NBP calendar'),
           A('2026-07-16', 'Auction', 'BGK FPC tender', '', 'BGK Q3 plan, 30 Jun'),
           A('2026-07-20', 'Data', 'GUS June wages, industry, PPI, construction', '', 'GUS calendar'),
           A('2026-07-22', 'Data', 'GUS June retail sales; NBP M3', '', 'GUS/NBP calendars'),
           A('2026-07-23', 'Auction', 'MoF sale auction PLN ' + ('9-13bn' if ge(R, '22') else '8-15bn'), 'OK0129, PS0130, NZ0331, PS0731, DS0436, NZ0936.' if ge(R, '22') else 'OK0129, NZ0331, PS0731, DS0436, NZ0936 (plan).',
             'MoF offer, 21 Jul' if ge(R, '22') else 'MoF July plan, 30 Jun'),
           A('2026-07-23', 'CB', 'ECB decision (22-23 Jul)', '', 'ECB, 11 Jun'),
           A('2026-07-27', 'Cash flow', 'DS0726 redemption (matures Sat 25 Jul)', '>PLN 32bn (ING, 21 Jul).' if ge(R, '22') else ('Last trading day 21 Jul (GPW, 3 Jul).' if ge(R, '06') else ''), 'bond terms'),
           A('2026-07-29', 'Auction', 'MoF sale auction PLN ' + ('9-13bn' if ge(R, '28') else '7-13bn'), 'OK0129, NZ0331, PS0731, DS1034, DS0436, NZ0936, WS0447.' if ge(R, '28') else 'OK0129, NZ0331, PS0731, DS0436, NZ0936 (plan).',
             'MoF offer, 27 Jul' if ge(R, '28') else 'MoF July plan, 30 Jun'),
           A('2026-07-29', 'CB', 'FOMC decision (28-29 Jul)', '', 'Fed calendar'),
           A('2026-07-30', 'Auction', 'BGK FPC tender', 'Incl. new FPC0931, min PLN 0.5bn.' if ge(R, '29') else '', 'BGK, 28 Jul' if ge(R, '29') else 'BGK Q3 plan, 30 Jun'),
           A('2026-07-31', 'Index', 'GPWB/TBSP periodic portfolio change',
             'Communique (29 Jul): PS0729 joins 1-3Y, PS0730 joins 1-4Y, DS0727 leaves; TBSP YTM 4.83%.' if ge(R, '30') else 'Maturity-window changes (see Index section).',
             'GPW Benchmark' + (', 29 Jul' if ge(R, '30') else ' rules')),
           A('2026-07-31', 'Data', 'GUS July flash CPI', 'Forecasts 2.8-3.2%.' if ge(R, '31') else '', 'GUS calendar')]
    if ge(R, '07'):
        ev.append(A('2026-07-08', 'CB', 'NBR decision', '', 'PAP week ahead, 6 Jul'))
    if ge(R, '21'):
        ev.append(A('2026-07-21', 'CB', 'MNB decision', '', 'PAP week ahead, 20 Jul'))
    if ge(R, '28'):
        ev.append(A('2026-07-30', 'CB', 'BoE decision', 'Hold expected.', 'PAP week ahead, 27 Jul'))
    if ge(R, '31'):
        ev.append(A('2026-07-31', 'Auction', 'MoF August supply plan', '', 'PAP, 30 Jul'))
    if ge(R, '10'):
        ev.append(A('2026-09-09', 'MPC', 'MPC decision (8-9 Sep)', 'Moved from early September.', 'NBP, 9 Jul'))
    ev = sorted(ev, key=lambda e: (e['date'], e['type']))
    calendar = dict(plan_text=plan, timing_text=timing, events=ev)
    # ---------------- core: central banks, CPI
    cp = copy.deepcopy(F0['core_policy'])
    cp['Poland'].update(pricing=f"FRAs ~{abs(x)}bp of {'cuts' if x > 0 else 'hikes'} within 12M ({L} close)" if abs(x) >= 5 else f"FRAs: no net move within 12M ({L} close)")
    if held:
        cp['Poland'].update(last="held 8 Jul 2026 (3.75%)", next="8-9 Sep 2026" if ge(R, '10') else "Sep 2026", tone="wait",
                            stance=latest({'09': "On hold; projection keeps CPI in the band", '10': "On hold; Glapiński floats a post-summer cut",
                                           '17': "On hold; split between a cut (Glapiński, Masłowska) and hikes (Zarzecki)"}, R))
    else:
        cp['Poland'].update(last="held 2 Jun 2026 (3.75%)", next="7-8 Jul 2026", stance="On hold; July projection due", tone="wait")
    if ge(R, '24'):
        cp['Euro area'].update(rate=2.25, rate_disp="2.25", last="held 23 Jul (2.25%)", next="Sep 2026", stance="On hold; September hike priced", tone="wait", pricing=EZ[d])
    else:
        cp['Euro area'].update(rate=2.25, rate_disp="2.25", last="hiked 11 Jun (+25bp to 2.25%)", next="22-23 Jul 2026", stance="Hiking; meeting-by-meeting", tone="avoid", pricing=EZ[d])
    if ge(R, '30'):
        cp['United States'].update(last="held 29 Jul (9-3; Hammack, Kashkari, Logan for +25bp)", next="Sep 2026", stance="On hold; three hawkish dissents", tone="wait", pricing=US[d])
    else:
        cp['United States'].update(last="held 17 Jun (12-0); median dot 3.8% for end-2026", next="28-29 Jul 2026", stance="On hold; dots point to a 2026 hike", tone="wait", pricing=US[d])
    if ge(R, '31'):
        cp['United Kingdom'].update(last="held 30 Jul (6-3; Greene, Mann, Pill for +25bp)", next="Sep 2026", stance="On hold; upside inflation risks", tone="wait", pricing=UK[d])
    else:
        cp['United Kingdom'].update(last="held 18 Jun (7-2, Greene and Pill for +25bp)", next="30 Jul 2026" if ge(R, '28') else "Jul 2026", stance="On hold; hikes priced", tone="wait", pricing=UK[d])
    cp['Czechia'].update(rate=3.75, rate_disp="3.75", last="hiked 18 Jun (+25bp to 3.75%, 6-1)", next="Aug 2026", stance="Hiking (first hike since 2022)", tone="avoid", pricing="no pricing found")
    if ge(R, '22'):
        cp['Hungary'].update(rate=5.75, rate_disp="5.75", last="cut 21 Jul (-25bp to 5.75%)", next="Aug 2026", stance="Easing; one more summer cut possible (Varga)", tone="go", pricing="BUBOR below the base rate")
    else:
        cp['Hungary'].update(rate=6.0, rate_disp="6.00", last="cut 23 Jun (-25bp to 6.00%)", next="Jul 2026", stance="Easing", tone="go", pricing="BUBOR below the base rate")
    if ge(R, '09'):
        cp['Romania'].update(last="held 8 Jul (6.50%)", next="not found", pricing="not found")
    else:
        cp['Romania'].update(last="held 15 May (6.50%)", next="8 Jul 2026" if ge(R, '07') else "not found", pricing="not found")
    cc = copy.deepcopy(F0['core_cpi'])
    cc['Poland'] = dict(v=2.5, m="Jun" + ("" if ge(R, '16') else " flash"))
    cc['Euro area'] = dict(v=2.8, m="Jun (core 2.4)") if ge(R, '20') else (dict(v=2.8, m="Jun flash (core 2.4)") if ge(R, '02') else dict(v=3.2, m="May (core 2.6)"))
    cc['United States'] = dict(v=3.5, m="Jun (core 2.6)") if ge(R, '15') else dict(v=4.2, m="May (core 2.9)")
    cc['United Kingdom'] = dict(v=2.6, m="Jun (core 2.6)") if ge(R, '23') else dict(v=2.8, m="May (core 2.6)")
    cc['Czechia'] = latest(CZ, R)
    cc['Hungary'] = dict(v=1.7, m="Jun") if ge(R, '08') else dict(v=1.8, m="May")
    cc['Romania'] = dict(v=10.4, m="Jun") if ge(R, '14') else dict(v=10.9, m="May")
    note = (F0['core_policy_note'].split(' Later releases')[0] + " Later releases used where published by the info cut-off (GUS, Eurostat, BLS, ONS, CZSO, KSH, INS; FOMC "
            + ("29 Jul" if ge(R, '30') else "17 Jun") + ", ECB " + ("23 Jul" if ge(R, '24') else "11 Jun") + ", BoE " + ("30 Jul" if ge(R, '31') else "18 Jun")
            + ", CNB 18 Jun, NBR " + ("8 Jul" if ge(R, '09') else "15 May") + ", MNB " + ("21 Jul" if ge(R, '22') else "23 Jun") + ").")
    good = v.get('cds5y') and v.get('pl_bund_10y')
    spr = (f" Poland's 5Y CDS was {v['cds5y']}bp and the 10Y spread to Bunds {v['pl_bund_10y']}bp on benchmark bonds (Erste, {L} close)." if good else "")
    regime = latest({'01': "Regime: the US-Iran MoU holding - Brent ~$71-73 after a ~30% Q2 fall, softer June CPI prints; ",
                     '09': "Regime: the US-Iran interim deal collapsed (8 Jul) - strikes, a blockade and Brent back at $76-85; core yields up (Bund ~3.1%, gilt ~4.9-5%); ",
                     '21': "Regime: Hormuz closed again - Brent above $90, Bund ~3.15%, gilt ~5%; ",
                     '24': "Regime: a renewed oil shock - Brent ~$100, Bund at a 15-year high (3.20%), UST10 4.71%; ",
                     '27': "Regime: a pause in US-Iran fire from 24 Jul - Brent back to ~$84-95; ",
                     '30': "Regime: fighting resumed on 29 Jul - Brent ~$90, Bund ~3.15%, UST10 ~4.7%; "}, R)
    regime += (f"the NBP {'held at 3.75% on 8 Jul' if held else 'is at 3.75%'} while FRAs price {pr}; "
               + ("the ECB held at 2.25% on 23 Jul with a September hike priced" if ge(R, '24') else "the ECB (2.25%) is priced for more hikes")
               + ", the Fed " + ("held 9-3 with three hike dissents" if ge(R, '30') else "is priced for a 2026 hike") + ", the BoE " + ("held 6-3" if ge(R, '31') else "is priced for hikes")
               + ", the CNB hiked to 3.75% in June and the MNB " + ("cut to 5.75%." if ge(R, '22') else "is easing (6.00%)."))
    core_text = regime + spr + " " + GLOB[d]
    tk = list(Q0['takeaways_html'])
    tk[2] = latest({'01': "<b>Supply:</b> BGK's Q3 plan (30 Jun): six FPC tenders - 16 and 30 Jul, 13 and 20 Aug, 10 and 24 Sep - including POLSTR-based bonds.",
                    '17': "<b>Supply:</b> BGK sold PLN 3.04bn of FPC on 16 Jul (demand 3.47bn) plus 0.30bn; next tender 30 Jul.",
                    '29': "<b>Supply:</b> BGK offers FPC0229, FPC0231, FPC0332, FPC0235 and a new FPC0931 on 30 Jul (min PLN 0.5bn); 16 Jul: PLN 3.04bn plus 0.30bn.",
                    '31': "<b>Supply:</b> BGK sold PLN 2.68bn of FPC on 30 Jul (demand 4.19bn) plus 0.49bn, after 3.04bn plus 0.30bn on 16 Jul; next tenders 13 and 20 Aug."}, R)
    mof_asof = latest({'01': "24 Jun 2026 sale", '13': "10 Jul 2026 T-bill (bonds: 24 Jun sale)", '16': "15 Jul 2026 sale", '24': "23 Jul 2026 sale", '30': "29 Jul 2026 sale"}, R)
    au = {"MoF auctions & switch results": dict(as_of=mof_asof, published="auction days", source="MoF wholesale-bond database (rows whose same-day release PAP confirms); MoF/PAP communiques",
                                                note="July plan (30 Jun): three sales and a T-bill, no switch. MoF offers are used only from their first dated mention."
                                                + (" The 10 Jul T-bill result is the MoF database row (no dated in-window report found; the usual same-day release is assumed)." if ge(R, '13') else "")
                                                + ((" ARP capital bonds (14" + (" and 20 Jul)" if ge(R, '22') else " Jul)") + " are quoted in text, not added to the auction rows.") if ge(R, '15') else "")),
          "Index portfolios (GPWB 1-3Y, 1-4Y, TBSP)": dict(as_of="30 Jun 2026 change (holdings 25 Jun)", published="26 Jun 2026 (statistics: PDF regenerated 29 Jun)", source="GPW Benchmark 'Portfele obligacji' communique",
                                                          note="OK0129 joined TBSP, 1-3Y and 1-4Y; OK0127 left TBSP; units match MoF settlements to 25 Jun."
                                                          + (" The 31 Jul communique (29 Jul: PS0729 joins 1-3Y, PS0730 joins 1-4Y, DS0727 leaves) is quoted in text only." if ge(R, '30') else "")),
          "NBP rates, MPC comments, 2026 MPC schedule": dict(as_of=("8 Jul 2026 decision (hold)" if held else "2 Jun 2026 decision (hold)") + "; comments to " + WIN[R], published="<= " + WIN[R].split('-')[-1],
                                                             source="NBP/MPC; PAP/Bloomberg/press interviews (first dated mention)",
                                                             note=("September meeting moved to 8-9 Sep (NBP, 9 Jul)." if ge(R, '10') else "")),
          "Bank views": dict(as_of=f"to {WIN[R]}", published=f"<= {WIN[R].split('-')[-1]}", source="PKO, Erste, Millennium, ING, Pekao, Credit Agricole, Citi, BOS; PAP", note="Only commentary published by the info cut-off."),
          "CPI, core CPI, GDP, NBP projection": dict(as_of="Jun 2026 CPI " + ("final" if ge(R, '16') else "flash") + ("; core Jun" if ge(R, '17') else "; core May") + "; Q1 GDP second estimate; NBP "
                                                     + ("July projection" if held else "March projection"),
                                                     published="30 Jun (flash)" + (", 8-10 Jul (projection)" if held else "") + (", 15 Jul (final)" if ge(R, '16') else "") + (", 16 Jul (core)" if ge(R, '17') else ""), source="GUS, NBP", note=""),
          "Ratings & 2026 review calendar": dict(as_of=f"to {WIN[R]}", published="agency releases", source="S&P, Fitch, Moody's, Scope, DBRS; PAP", note=rat),
          "Central banks (ECB, Fed, BoE, CNB, MNB, BNR), peer CPI": dict(as_of=f"decisions and prints published by {WIN[R].split('-')[-1]}", published="release dates", source="ECB, Fed, BoE, CNB, MNB, NBR; Eurostat, BLS, ONS, CZSO, KSH, INS; pricing via CME FedWatch, PAP/LSEG, Trading Economics",
                                                                         note="Market pricing quoted with its own date.")}
    nfa = dict(input=f"New facts {WIN[R]} 2026", as_of=WIN[R], published=WIN[R],
               source="PAP feed (strefainwestorow.pl), MoF, NBP, GUS, BGK, GPW Benchmark, Eurostat, BLS, CME FedWatch, Trading Economics, Odaily, ECB/Fed/BoE/CNB/MNB/NBR, rating agencies, bank research",
               note="Facts placed in the window they were first published; PAP summary times are upper bounds.")
    od = dict(policy={'nbp_reference': 3.75, 'nbp_deposit': 3.25, 'nbp_lombard': 4.25, 'last_change': "4 Mar 2026 (-25bp, eff. 5 Mar); held 9 Apr, 6 May, 2 Jun" + (" and 8 Jul" if held else ""),
                      'next_mpc': "2026-09-08/09" if ge(R, '10') else ("2026-09" if held else "2026-07-07/08")},
              facts=dict(policy=policy, macro=macro, calendar=calendar, core_policy={'_replace': True, '_value': cp}, core_cpi={'_replace': True, '_value': cc}, core_policy_note=note, core_text=core_text),
              quasi_takeaways=tk, audit_updates=au, new_facts_audit=nfa)
    adds = ops_add(R)
    if adds:
        od['mof_ops_add'] = adds
    sn = {'2026-07-31': "T+2 = 3 Aug"}
    if R in sn:
        od['settlement_note'] = sn[R]
    OUT[R] = od
json.dump(OUT, open(SP / 'jul/facts_days.json', 'w'), indent=1, ensure_ascii=False)
print('ok', len(OUT))
