"""Per-day point-in-time narrative for the 2-30 Nov 2026 reports -> nov/facts_days.json (merged into the day specs).
Every statement sits in the window in which it was first published (research/facts_*.json, notes_*.md).
MoF offers only from their first dated mention (12 Nov switch: 9 Nov; 18 Nov sale: 16 Nov; 25 Nov sale: 23 Nov).
WZ May/Nov lines: coupon 3.98% for 25 Nov 2026-25 May 2027 (MoF notice 20 Nov 11:49), applied from the 26 Nov report (first close of the new period).
WZ1126 matured on 25 Nov (it had no BondSpot fixing in November, so the floater engine does not price it)."""
import copy, json, pathlib, sys
SP = pathlib.Path('/tmp/claude-0/s/473097705938/scratchpad')
REPO = pathlib.Path('/home/user/Polish_FixedIncome')
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from wk_nov import WK_PL, AB, US, EZ, UK, GLOB, CZ  # noqa: E402
F0 = json.load(open(REPO / 'data/snapshots/2026-10-30/facts.json'))
Q0 = json.load(open(REPO / 'data/snapshots/2026-10-30/quasi_inputs.json'))
FX = json.load(open(SP / 'agent_octnov_fix/fixings_nov.json'))['by_date']
CV = {**json.load(open(SP / 'agent_nov_curves1/curves.json')), **json.load(open(SP / 'agent_nov_curves2/curves.json'))}
P1 = json.load(open(SP / 'agent_nov_plfacts1/facts.json'))
P2 = json.load(open(SP / 'agent_nov_plfacts2/facts.json'))
OPS = {o['date']: o for P in (P1, P2) for o in P['mof_ops'] if isinstance(o, dict) and o.get('lines') and o.get('type') in ('sale', 'switch')}
SW = OPS['2026-11-12']
RS = ['02', '03', '04', '05', '06', '09', '10', '12', '13', '16', '17', '18', '19', '20', '23', '24', '25', '26', '27', '30']
DAYS = [f'2026-11-{d}' for d in RS]
CUTS = ['2026-10-30'] + DAYS[:-1]
WINS = ['30 Oct-1 Nov', '2 Nov', '3 Nov', '4 Nov', '5 Nov', '6-8 Nov', '9 Nov', '10-11 Nov', '12 Nov', '13-15 Nov', '16 Nov', '17 Nov', '18 Nov', '19 Nov',
        '20-22 Nov', '23 Nov', '24 Nov', '25 Nov', '26 Nov', '27-29 Nov']
CUT, WIN = dict(zip(DAYS, CUTS)), dict(zip(DAYS, WINS))
ge = lambda R, d: R >= '2026-11-' + d
lab = lambda C: f"{int(C[8:])} {'Oct' if C[5:7] == '10' else 'Nov'}"
A = lambda dt_, ty, ti, no='', sd='': dict(date=dt_, type=ty, title=ti, note=no, source_date=sd)
WZ = ('WZ1127', 'WZ0528', 'WZ1128', 'WZ1129', 'WZ1131', 'WZ0533')


def latest(dct, R):
    k = max([kk for kk in dct if ge(R, kk)], default=None)
    return dct[k] if k else None


def ops_add(R):
    out = []
    if ge(R, '13'):  # 12 Nov switch (results 12 Nov 13:54, settles 16 Nov)
        out.append(dict(date='2026-11-12', settle=SW['settlement'], type='S', op='AZ',
                        lines=[dict(series=l['series'], sold=l['sold_mn'], demand=l.get('demand_mn'), avg_yld=l.get('avg_yield'), price=l.get('avg_price')) for l in SW['lines'] if l.get('sold_mn')]))
        out.append(dict(date='2026-11-12', settle=SW['settlement'], type='O', op='AZ',
                        lines=[dict(series=l['series'], sold=-l['bought_back_mn'], demand=None, avg_yld=None, price=None) for l in SW['lines_bought_back'] if l.get('bought_back_mn')]))
    for d, need in (('2026-11-18', '19'), ('2026-11-25', '26')):
        if not ge(R, need):
            continue
        o = OPS[d]
        out.append(dict(date=d, settle=o['settlement'], type='S', op='AS',
                        lines=[dict(series=l['series'], sold=l['sold_mn'], demand=l.get('demand_mn'), avg_yld=l.get('avg_yield'), price=l.get('avg_price')) for l in o['lines'] if l.get('sold_mn')]))
        add = [dict(series=s, sold=q, demand=None, avg_yld=None, price=None) for s, q in o['additional_sale']['lines'].items() if q]
        if add:
            out.append(dict(date=d, settle=o['additional_sale']['settlement'], type='S', op='OB', lines=add))
    return out


def cover(d):
    o = OPS[d]
    return o['total_demand_mn'] / o['total_sold_mn']


def sale_txt(d):
    o = OPS[d]; ls = {l['series']: l for l in o['lines']}
    ys = ", ".join(f"{s} {ls[s]['avg_yield']:.3f}%" for s in ('OK0129', 'PS1031', 'DS1034', 'DS0436', 'WS0447') if s in ls and ls[s].get('avg_yield') and ls[s].get('sold_mn'))
    nz = " and ".join(f"{s} {ls[s]['sold_mn']/1000:.2f}bn" for s in ('NZ0928', 'NZ0332') if s in ls and ls[s].get('sold_mn'))
    return (f" {int(d[8:])} Nov sale: PLN {o['total_sold_mn']/1000:.2f}bn vs {o['total_demand_mn']/1000:.2f}bn demand (cover {cover(d):.2f})"
            f" plus {o['additional_sale']['total_mn']/1000:.2f}bn; {ys}" + (f"; floaters {nz}" if nz else "") + ".")


bb = {l['series']: l['bought_back_mn'] for l in SW['lines_bought_back']}
sl = {l['series']: l for l in SW['lines']}
SW_TXT = (f" 12 Nov switch: PLN {SW['total_sold_mn']/1000:.2f}bn sold (demand {SW['total_demand_mn']/1000:.2f}bn) vs {SW['total_bought_back_mn']/1000:.2f}bn bought back"
          f" (WZ1126 {bb['WZ1126']/1000:.2f}bn, DS0727 {bb['DS0727']/1000:.2f}bn, PS0527 {bb['PS0527']/1000:.2f}bn, OK0127 {bb['OK0127']/1000:.2f}bn), net +{(SW['total_sold_mn']-SW['total_bought_back_mn'])/1000:.2f}bn;"
          f" OK0129 {sl['OK0129']['avg_yield']:.3f}%, PS0131 {sl['PS0131']['avg_yield']:.3f}%, PS1031 {sl['PS1031']['avg_yield']:.3f}%, DS0436 {sl['DS0436']['avg_yield']:.3f}%.")
SOLD = sum(OPS[d]['total_sold_mn'] for d in ('2026-11-18', '2026-11-25')) / 1000
ADDL = sum(OPS[d]['additional_sale']['total_mn'] for d in ('2026-11-18', '2026-11-25')) / 1000

REGIME = {'02': "Regime: the Fed (28 Oct) and ECB (29 Oct) held with December hikes priced; Brent ~$110-118 and TTF at a 2022 high, UST10 ~4.9-5.0%, Bund ~3.34%; ",
          '03': "Regime: oil slumped ~8% on Iran-diplomacy hopes (Brent ~$104); UST10 4.89%, a seven-week low; Bund ~3.3%; ",
          '05': "Regime: the US Democratic sweep and Brent -8% to ~$95 pulled UST10 below 4.9% and Bund to 3.27%; EZ flash HICP 4.0%; ",
          '06': "Regime: the BoE and CNB hiked to 4.00% while an AI-led sell-off kept core yields low (UST10 4.83%, Bund 3.24%); Brent ~$96-98; ",
          '09': "Regime: Brent -12.5% w/w to ~$98, US payrolls +165k and a December Fed hike back above 70%; UST10 ~4.87%; ",
          '10': "Regime: Trump calls more Iran strikes 'highly unlikely'; Brent ~$94; ~81% priced for a December Fed hike, 66% for the ECB; ",
          '12': "Regime: US CPI +0.4% m/m and Waller pushed UST10 above 5% and December Fed odds to ~85-91%; ",
          '13': "Regime: a December Fed hike ~90% priced (10% for 50bp) and a December BoE hike priced; UST10 ~5.0%; ",
          '16': "Regime: US inflation and Hormuz tension lifted core yields (UST10 ~5.1%, Bund 3.38%); the yen near 160; ",
          '17': "Regime: 92% priced for a 9 Dec Fed hike and three or more by end-2027; DXY at a 19-month high, UST10 5.14%; Brent ~$93 on the IEA surplus; ",
          '19': "Regime: hawkish FOMC minutes and EZ core 2.6% (91% for a 17 Dec ECB hike); UST10 ~5.07%, Bund ~3.37%, Brent ~$91; ",
          '23': "Regime: an AI-led equity correction pulled UST10 to 4.95% and Bund to 3.30% while 99% is priced for a December Fed hike; ",
          '24': "Regime: equities rebounded (Nasdaq +6.5%) as Brent fell to ~$89; euro $1.09, sterling $1.30; UST10 ~4.95%, Bund <3.3%; ",
          '26': "Regime: US core PCE 3.3% kept a December Fed hike ~98% priced, yet UST10 fell to 4.81% and Bund to 3.2% (three-month lows) on AI fears and US tariff threats; ",
          '27': "Regime: US Thanksgiving; a hawkish ECB account (DFR 2.76% priced after 17 Dec); Bund 3.25%, Brent ~$95; ",
          '30': "Regime: French and Spanish November inflation eased while a December Fed hike is 99% priced; UST10 ~4.92%, Bund ~3.2%, Brent ~$94-98; "}

OUT = {}
for R in DAYS:
    d = R[8:]; C = CUT[R]; w = FX[C]['wibor']; v = CV[R]; fra = v['fra']; L = lab(C)
    x = round((w['3m'] - fra['9x12']) * 100 / 5) * 5
    pr = f"roughly {abs(x)}bp of NBP {'cuts' if x > 0 else 'hikes'}" if abs(x) >= 5 else "no net NBP move"
    fra_s = f"FRAs at the {L} close (1x4 {fra['1x4']:.2f}, 3x6 {fra['3x6']:.2f}, 6x9 {fra['6x9']:.2f}, 9x12 {fra['9x12']:.2f} vs WIBOR 3M {w['3m']:.2f}) price {pr} within 12 months."
    held = ge(R, '05')
    # ---------------- policy
    if held:
        V = ["The MPC held at 3.75% on 4 Nov (statement: data-dependent; risks - commodities and geopolitics, fiscal policy, energy-price regulation, activity and wages; the NBP may intervene in FX); "
             "the November projection puts 2027 CPI at 3.1-5.3% (July: 1.5-4.0%)"
             + ("; Glapiński (5 Nov): the stance is 'clearly hawkish - we fear we will have to raise rates', one-off or cycle unknown; no decision in December barring extraordinary circumstances." if ge(R, '06') else ".")]
    else:
        V = ["The MPC held at 3.75% on 7 Oct; the 3-4 Nov meeting brings the November projection (decision 4 Nov, Glapiński conference 5 Nov)."]
    V.append(latest({'02': "ING sees hikes, if any, only in Q1 2027; mBank sees core near 3%; Citi (29 Oct): 50-75bp of hikes within six months.",
                     '03': "PAP survey (2 Nov): a hold on 4 Nov and through Q3 2027, one cut in Q4 2027; only 1 of 19 institutions expects a November hike.",
                     '05': "Credit Agricole: the projection supports a 25bp hike in January 2027; others point to planned energy-price freezes.",
                     '06': "Economists: any 2027 hikes ~50bp in total; Erste still sees a good chance of none; Credit Agricole: January.",
                     '09': "Wnorowski (6 Nov): December hike odds considerable, January high; Zarzecki: December not excluded; Tyrowicz: rates 'definitely too low'; October minutes: a significant CPI rise is possible in early 2027.",
                     '12': "Masłowska (10 Nov): the projection gives grounds for a January hike, better to wait for clarity on regulated prices; Wnorowski (6 Nov): December odds considerable.",
                     '13': "Duda (12 Nov): policy will have to tighten if conditions arise; Masłowska (10 Nov): grounds for a January hike.",
                     '16': "Janczyk (13 Nov): a December hold is possible, later decisions depend on administered heat, gas and fuel prices; Erste: a hawkish tone may substitute for a preventive hike.",
                     '19': "Zarzecki (18 Nov): a hike may be needed in Q1 2027; Dąbrowski: no need to hike; Kightley (NBP): projection CPI 4.2% in 2027, target in Q3 2028 with unchanged rates, any hikes would anchor expectations.",
                     '20': "October voting record (19 Nov): only Tyrowicz's +100bp motion, rejected; Litwiniuk: too early to change policy; Zarzecki (18 Nov): a Q1 2027 hike may be needed.",
                     '23': "Tyrowicz (PAP, 20 Nov): rates should be much higher with a hawkish commitment; Dąbrowski (18 Nov): no need to hike; the 2027 MPC calendar starts with 12-13 Jan.",
                     '25': "Dąbrowski (24 Nov): no boom, stable rates the most rational option; Tyrowicz (20 Nov): rates should be much higher; Senate MPC candidates: Piątkowski and Leszczyna.",
                     '27': "Zarzecki will attend the December meeting and leave the MPC in January; Dąbrowski (24 Nov): stable rates the most rational option.",
                     '30': "Banks expect a hold on 1-2 Dec and November flash CPI near 3.4% (30 Nov); the MPC is split between January-hike hawks and Dąbrowski."}, R))
    V.append(("October CPI 3.5% (final, 13 Nov; -0.4% m/m)" if ge(R, '16') else "October flash CPI 3.5% (30 Oct; 3.7% expected, -0.4% m/m)")
             + ("; core 2.9% (16 Nov), below 3% for the first time since March" if ge(R, '17') else "; core 3.1% in September") + ".")
    V.append(latest({'02': "The fuel package (CPN) runs to end-2026, its extension to be decided in December; the windfall fuel tax is in force from 1 Nov.",
                     '06': "The projection assumes the fuel package (CPN) expires at end-2026 (Glapiński, 5 Nov).",
                     '09': "The projection assumes the CPN expires at end-2026; an extension would cut 2027 CPI by ~0.9pp (NBP, 6 Nov).",
                     '18': "The cabinet adopted a 2027 household gas-price cap (17 Nov); a CPN extension decision is due within weeks (Domański).",
                     '19': "ING: a gas and power freeze would take ~0.7pp off 2027 CPI; the 2027 gas-price cap was adopted on 17 Nov; the CPN extension is pending.",
                     '26': "Power-price decisions in mid-December (Motyka, 25 Nov); a 2027 gas-price cap adopted (17 Nov); the CPN extension is pending."}, R))
    pricing = fra_s + " " + " ".join(V)
    risk = latest({'02': "October flash CPI 3.5% surprised lower and bonds rallied; risks: the Constitutional Tribunal dispute and the zloty at 4.40-4.42, the 4 Nov MPC and projection, S&P (6 Nov) and the 12 Nov switch.",
                   '05': "The MPC held and the projection lifted 2027 CPI; risks: Glapiński's conference (5 Nov), S&P (6 Nov), US payrolls, the 12 Nov switch and the 18/25 Nov sales.",
                   '06': "Glapiński turned clearly hawkish while yields fell on safe-haven flows; risks: S&P after tonight's close (Erste expects a negative outlook), US CPI (10 Nov), the 12 Nov switch.",
                   '09': "S&P moved Poland to a negative outlook and DBRS cut to A-; risks: MPC hawks (Wnorowski: December), US CPI (10 Nov), the 12 Nov switch, Q3 GDP and CPI (13 Nov).",
                   '13': "The switch was smaller than PKO expected (net +0.6bn); risks: Q3 GDP, final CPI and the current account (13 Nov), US inflation, Hormuz, the 18 and 25 Nov sales.",
                   '16': "Bonds sold off on US inflation and Hormuz tension; the market prices ~100bp of NBP hikes in 2027 (PKO); risks: core CPI (16 Nov), the 18 Nov sale, October data on 23-24 Nov.",
                   '17': "Core CPI fell to 2.9%; risks: the 18 Nov sale (PLN 8-12bn), the zloty near 4.40, US hike pricing and October data on 23-24 Nov.",
                   '19': "The 18 Nov sale went well (cover 1.45) and hike pricing eased to ~75bp; risks: the zloty near 4.41-4.43, October data (23-24 Nov), the 25 Nov sale and an MPC split.",
                   '23': "EUR/PLN above 4.45 (a three-year low for the zloty); risks: October industry, PPI and wages (23 Nov), retail sales (24 Nov), the 25 Nov sale and the 1-2 Dec MPC.",
                   '24': "Weak October industry and construction vs PPI 8.0%; risks: the zloty near 4.45, the 25 Nov sale (PLN 8-11bn), the WZ1126 redemption and the 1-2 Dec MPC.",
                   '26': "The 25 Nov sale was solid (cover 1.61) and ~1.5 hikes are priced; risks: the zloty at three-year lows (EUR/PLN ~4.48), US PCE and the Fed's December hike, November flash CPI (30 Nov), the 1-2 Dec MPC.",
                   '30': "Yields fell ~20bp on the week and November supply is done; risks: November flash CPI (30 Nov, ~3.4%), the 1-2 Dec MPC, the zloty near 4.47, the December plan, the Fed (9 Dec) and ECB (17 Dec)."}, R)
    nxt = "MPC next: 1-2 Dec" if held else "MPC next: 3-4 Nov"
    policy = dict(nbp_reference=3.75, next_mpc_label=nxt, pricing_text=pricing, risk_text=risk)
    # ---------------- macro
    cpi = dict(v=3.5, m=("Oct (GUS final, 13 Nov; -0.4% m/m)" if ge(R, '16') else "Oct flash (GUS, 30 Oct; 3.7% expected)") + ("; core 2.9%" if ge(R, '17') else "; core 3.1% (Sep)"))
    if held:
        proj = ("NBP November projection (4 Nov): 2027 CPI 3.1-5.3%, 2028 1.4-4.4% (50% bands)"
                + ("; central CPI 3.1% / 4.2% / 2.8% (2026-28), target reached in Q3 2028 with unchanged rates; a CPN extension would cut 2027 CPI by ~0.9pp" if ge(R, '09')
                   else "; PAP midpoints CPI 3.2% / 4.2% / 2.9%, GDP 3.7% / 2.9% / 2.8% (2026-28)")
                + ("; core 3.3% / 2.8% (2027-28, Kightley 18 Nov)" if ge(R, '19') else ""))
    else:
        proj = ("NBP July projection: central CPI 2.9% / 2.7% / 2.2% (2026-28), GDP 3.7% / 2.8% / 3.0%; the November projection comes with the 3-4 Nov MPC"
                + "; IMF (13 Oct): GDP 3.4% / 2.5% (2026-27), CPI 3.2% / 2.8%")
    proj += ("; Q3 GDP flash 3.5% y/y (+0.8% q/q; 3.6% expected, 13 Nov)" if ge(R, '16') else "; Q2 GDP 4.1% y/y (revised)")
    proj += ("; EC autumn forecast (17 Nov): GDP 3.5% / 2.7% / 2.7%, HICP 4.4% in 2027" if ge(R, '18') else "") + "."
    fiscal = ("2026 deficit cap PLN 271.7bn"
              + ("; budget deficit after October ~PLN 195.2bn (71.8% of the cap, 16 Nov)" if ge(R, '17') else "; budget deficit after September PLN 172.2bn (63.4% of the cap)")
              + ("; Domański: 2026 GG deficit ~6.7% of GDP (plan 7.1%)" if ge(R, '09') else "; EDP notification (21 Oct): 2026 GG deficit ~7.1% of GDP")
              + ("; MPC budget opinion (6 Nov): rapidly rising debt threatens stability" if ge(R, '09') else "")
              + ("; EC (17 Nov): GG deficit 7.1% / 7.1% / 7.2% (2026-28), the highest in the EU, debt 70.1% in 2027" if ge(R, '18') else "")
              + ("; MoF: no 2026 budget amendment needed" if ge(R, '23') else "")
              + ("; the EU EDP for Poland held in abeyance (25 Nov)" if ge(R, '26') else "")
              + (latest({'02': "; the windfall fuel tax (~PLN 5.2bn) is in force from 1 Nov", '09': "; the Senate passed the PIT bill (CIT hike and solidarity levy kept)",
                         '30': "; the President will not sign the PIT/CIT bill"}, R) or "") + ".")
    acc = latest({'02': "budget accounts ~PLN 200bn expected at end-October (Drop, 30 Oct)", '17': "FX on budget accounts EUR 12.38bn at end-October (16 Nov)",
                  '27': "FX on budget accounts EUR 12.38bn at end-October; MoF: FX funding is supplementary, FX share of debt up to 25%"}, R)
    rat = latest({'02': "Moody's A3 stable (18 Sep); Fitch A- negative (21 Aug); S&P A- stable - review 6 Nov after the close.",
                  '09': "S&P (6 Nov) affirmed the FC rating at A-, cut the LC rating to A- and moved both outlooks to negative; Morningstar DBRS cut to A- (stable, 8 Nov); Fitch A- negative; Moody's A3 stable.",
                  '24': "S&P A- negative (6 Nov); DBRS A- stable (8 Nov); Fitch A- negative - Arispe (23 Nov): the negative outlook may outlast the 2027 elections; Moody's A3 stable."}, R)
    frisk = f"2026 borrowing needs fully financed (MoF, 14 Oct); {acc}" + (SW_TXT.replace(" 12 Nov switch", "; 12 Nov switch").rstrip('.') if ge(R, '13') else "") + ". " + rat
    base = (("The NBP held at 3.75% on 4 Nov" if held else "The NBP held at 3.75% on 7 Oct (next decision 4 Nov)") + "; October CPI 3.5% y/y" + ("" if ge(R, '16') else " (flash)")
            + "; Q3 GDP " + ("3.5% y/y (flash)" if ge(R, '16') else "due 13 Nov (Q2 4.1%)") + ". Ratings: "
            + ("S&P A- negative, DBRS A- stable, Fitch A- negative, Moody's A3 stable." if ge(R, '09') else "Moody's A3 stable, Fitch A- negative, S&P A- stable (review 6 Nov)."))
    macro = dict(cpi=cpi, projection_text=proj, fiscal_text=fiscal, fiscal_risk_text=frisk, backdrop_text=base + " " + WK_PL[d] + " Abroad: " + AB[d])
    # ---------------- calendar
    plan = ("MoF November plan (30 Oct): a switch on 12 Nov (sells OK0129, PS1031, NZ0332 and DS0436; buys back WZ1126, OK0127, PS0527 and DS0727) and sale auctions on 18 Nov (PLN 7-12bn) "
            "and 25 Nov (PLN 8-14bn) in OK0129, PS1031, NZ0332 and DS0436 - PLN 15-26bn in all; no T-bills.")
    if R in ('2026-11-10', '2026-11-12'):
        plan += " 12 Nov switch offer (9 Nov): sells OK0129, PS0131, PS1031, NZ0332, DS0436 and WS0437; buys back WZ1126, OK0127, PS0527 and DS0727."
    if ge(R, '13'):
        plan += SW_TXT
    if R in ('2026-11-17', '2026-11-18'):
        plan += " 18 Nov offer (16 Nov): PLN 8-12bn in NZ0928, OK0129, PS1031, NZ0332, DS1034 and DS0436."
    if ge(R, '19'):
        plan += sale_txt('2026-11-18')
    if R in ('2026-11-24', '2026-11-25'):
        plan += " 25 Nov offer (23 Nov): PLN 8-11bn in OK0129, PS1031, NZ0332, DS0436 and WS0447."
    if ge(R, '26'):
        plan += sale_txt('2026-11-25') + " WZ1126 matured on 25 Nov."
    plan += latest({'02': " BGK: FPC sale on 29 Oct (PLN 2.94bn plus 0.39bn additional).",
                    '12': " BGK FPC sale on 13 Nov (FPC0229/0231/0931/0235, minimum PLN 0.5bn).",
                    '16': " BGK FPC sale (13 Nov): PLN 2.03bn (demand 2.45bn) plus 0.22bn additional.",
                    '18': " BGK FPC sale (13 Nov): PLN 2.03bn plus 0.22bn additional; BGK priced EUR 750m of 10Y bonds for KFD (17 Nov, 4.841%).",
                    '25': " BGK FPC sale on 26 Nov (FPC0229/0231/0931/0235, minimum PLN 0.5bn); EUR 750m 10Y for KFD priced on 17 Nov.",
                    '27': " BGK FPC sale (26 Nov): PLN 1.45bn (demand 2.00bn) plus 0.30bn additional, after 2.03bn plus 0.22bn on 13 Nov."}, R)
    if ge(R, '27'):
        plan += " GPWB change of 30 Nov (26 Nov): no entries or exits in TBSP, 1-3Y or 1-4Y; NZ0332 enters BWZ; TBSP YTM 5.16% (5.48% on 28 Oct). The December plan is due ~30 Nov."
    left = [s for s, need in (('12 Nov (switch)', '12'), ('18 Nov', '18'), ('25 Nov', '25')) if not ge(R, need) or R == f'2026-11-{need}']
    timing = ("The Aug 2025-Feb 2026 pattern (auction-day close the cheapest point of the week) comes from a rally regime; March's sell-off broke it and April's auction days cheapened on average. "
              + (f"Remaining November operations: {', '.join(left)}. " if left else
                 f"November supply is done (the 12 Nov switch, net +{(SW['total_sold_mn']-SW['total_bought_back_mn'])/1000:.2f}bn, and PLN {SOLD:.1f}bn sold in two sales plus {ADDL:.2f}bn additional); the December plan is due ~30 Nov. ")
              + ("Next MPC 1-2 Dec: a hold is the consensus while members debate a Q1 2027 hike." if held else "MPC 3-4 Nov with the November projection: a hold is expected."))
    if ge(R, '13'):
        timing += (" Covers: switch 1.20 (12 Nov)" + (", 1.45 (18 Nov)" if ge(R, '19') else "") + (", 1.61 (25 Nov)" if ge(R, '26') else "")
                   + " vs 1.69, 1.29 and 1.54 in October.")
    ev = []
    if not held:
        ev.append(A('2026-11-04', 'MPC', 'MPC decision (3-4 Nov) with the November projection', 'Hold expected (PAP survey, 2 Nov).' if ge(R, '03') else 'Hold expected.', 'NBP calendar'))
    ev += [A('2026-11-05', 'MPC', 'Glapiński press conference', '15:00.' if ge(R, '03') else '', 'NBP, 2 Nov' if ge(R, '03') else 'NBP'),
           A('2026-11-05', 'CB', 'BoE and CNB decisions', 'Hikes priced.', 'BoE/CNB calendars'),
           A('2026-11-06', 'Rating', 'S&P review of Poland (A-, stable)', 'After the close.', 'MoF rating calendar'),
           A('2026-11-12', 'Auction', 'MoF switch auction', 'Sells OK0129, PS0131, PS1031, NZ0332, DS0436, WS0437; buys back WZ1126, OK0127, PS0527, DS0727.' if ge(R, '10')
             else 'Buys back WZ1126, OK0127, PS0527, DS0727 (plan).', 'MoF offer, 9 Nov' if ge(R, '10') else 'MoF November plan, 30 Oct'),
           A('2026-11-12', 'CB', 'NBR decision', '', 'NBR calendar'),
           A('2026-11-13', 'Data', 'GUS Q3 GDP flash, final October CPI; NBP September current account', '', 'GUS/NBP calendars'),
           A('2026-11-16', 'Data', 'NBP core inflation (October)', '', 'NBP calendar'),
           A('2026-11-17', 'CB', 'MNB decision', '', 'MNB calendar'),
           A('2026-11-18', 'Auction', 'MoF sale auction PLN ' + ('8-12bn' if ge(R, '17') else '7-12bn'), 'NZ0928, OK0129, PS1031, NZ0332, DS1034, DS0436.' if ge(R, '17') else 'OK0129, PS1031, NZ0332, DS0436 (plan).',
             'MoF offer, 16 Nov' if ge(R, '17') else 'MoF November plan, 30 Oct'),
           A('2026-11-23', 'Data', 'GUS October wages, industry, PPI, construction', '', 'GUS calendar'),
           A('2026-11-24', 'Data', 'GUS October retail sales; NBP M3', '', 'GUS/NBP calendars'),
           A('2026-11-25', 'Auction', 'MoF sale auction PLN ' + ('8-11bn' if ge(R, '24') else '8-14bn'), 'OK0129, PS1031, NZ0332, DS0436, WS0447.' if ge(R, '24') else 'OK0129, PS1031, NZ0332, DS0436 (plan).',
             'MoF offer, 23 Nov' if ge(R, '24') else 'MoF November plan, 30 Oct'),
           A('2026-11-25', 'Cash flow', 'WZ1126 redemption; WZ May/Nov coupon reset', 'New coupon 3.98% (MoF, 20 Nov).' if ge(R, '23') else 'WIBOR 6M average of 18-20 Nov.', 'MoF notice, 20 Nov' if ge(R, '23') else 'bond terms'),
           A('2026-11-30', 'Index', 'GPWB/TBSP periodic portfolio change', 'Communique (26 Nov): NZ0332 enters BWZ; no TBSP entries or exits.' if ge(R, '27') else 'Maturity-window changes (see Index section).',
             'GPW Benchmark' + (', 26 Nov' if ge(R, '27') else ' rules')),
           A('2026-11-30', 'Data', 'GUS November flash CPI', '~3.4% expected.' if ge(R, '30') else '', 'GUS calendar'),
           A('2026-12-02', 'MPC', 'MPC decision (1-2 Dec)', 'Hold expected.' if held else '', 'NBP calendar'),
           A('2026-12-09', 'CB', 'FOMC decision (8-9 Dec)', 'A hike is priced.', 'Fed calendar'),
           A('2026-12-17', 'CB', 'ECB decision', 'A hike is priced.', 'ECB calendar')]
    if ge(R, '12') and not ge(R, '16'):
        ev.append(A('2026-11-13', 'Auction', 'BGK FPC sale', 'FPC0229/0231/0931/0235, minimum PLN 0.5bn.', 'BGK, 10 Nov'))
    if ge(R, '25') and not ge(R, '27'):
        ev.append(A('2026-11-26', 'Auction', 'BGK FPC sale', 'FPC0229/0231/0931/0235, minimum PLN 0.5bn.', 'BGK, 24 Nov'))
    ev = sorted(ev, key=lambda e: (e['date'], e['type']))
    calendar = dict(plan_text=plan, timing_text=timing, events=ev)
    # ---------------- core: central banks, CPI
    cp = copy.deepcopy(F0['core_policy'])
    cp['Poland'].update(pricing=f"FRAs ~{abs(x)}bp of {'cuts' if x > 0 else 'hikes'} within 12M ({L} close)" if abs(x) >= 5 else f"FRAs: no net move within 12M ({L} close)")
    if held:
        cp['Poland'].update(last="held 4 Nov 2026 (3.75%)", next="1-2 Dec 2026", tone="wait",
                            stance=latest({'05': "On hold; projection: CPI 4.2% in 2027", '06': "On hold; 'clearly hawkish' (Glapiński)", '16': "On hold; a Q1 2027 hike debated",
                                           '19': "On hold; the MPC split on 2027 hikes"}, R))
    else:
        cp['Poland'].update(last="held 7 Oct 2026 (3.75%)", next="3-4 Nov 2026", stance="On hold; a November hold expected", tone="wait")
    cp['Euro area'].update(rate=2.5, rate_disp="2.50", last="held 29 Oct (2.50%, unanimous; a hike discussed)", next="17 Dec 2026", stance="On hold; a December hike priced", tone="wait", pricing=EZ[d])
    cp['United States'].update(rate=3.875, rate_disp="3.75-4.00", last="held 28 Oct (10-2; Cook, Hammack for +25bp)", next="8-9 Dec 2026", stance="On hold; a December hike priced", tone="wait", pricing=US[d])
    if ge(R, '06'):
        cp['United Kingdom'].update(rate=4.0, rate_disp="4.00", last="hiked 5 Nov (+25bp to 4.00%, 8-1; Mann for +50bp)", next="Dec 2026", stance="Hiking; more priced for 2027", tone="avoid", pricing=UK[d])
        cp['Czechia'].update(rate=4.0, rate_disp="4.00", last="hiked 5 Nov (+25bp to 4.00%)", next="Dec 2026", stance="Hiking; CPI peak 3.5% seen in Q1 2027", tone="avoid", pricing="no pricing found")
    else:
        cp['United Kingdom'].update(last="held 17 Sep (6-3; Greene, Mann, Pill for +25bp)", next="5 Nov 2026", stance="On hold; a November hike priced", tone="wait", pricing=UK[d])
        cp['Czechia'].update(rate=3.75, rate_disp="3.75", last="held 17 Sep (3.75%, unanimous)", next="5 Nov 2026", stance="On hold; a November hike possible", tone="wait", pricing="no pricing found")
    if ge(R, '18'):
        cp['Hungary'].update(rate=5.5, rate_disp="5.50", last="held 17 Nov (5.50%)", next="Dec 2026", stance="On hold after four cuts", tone="wait", pricing="BUBOR below the base rate")
    else:
        cp['Hungary'].update(rate=5.5, rate_disp="5.50", last="held 20 Oct (5.50%)", next="17 Nov 2026", stance="On hold after four cuts", tone="wait", pricing="BUBOR below the base rate")
    cp['Romania'].update(last="held 12 Nov (6.50%)" if ge(R, '13') else "held 8 Oct (6.50%)", next="Jan 2027" if ge(R, '13') else "12 Nov 2026", pricing="not found")
    cc = copy.deepcopy(F0['core_cpi'])
    cc['Poland'] = dict(v=3.5, m="Oct" + ("" if ge(R, '16') else " flash"))
    cc['Euro area'] = dict(v=4.0, m="Oct (core 2.6)") if ge(R, '19') else (dict(v=4.0, m="Oct flash (core 2.5)") if ge(R, '05') else dict(v=3.8, m="Sep (core 2.5)"))
    cc['United States'] = dict(v=3.7, m="Sep (core 2.6); Oct +0.4% m/m, no y/y published") if ge(R, '12') else dict(v=3.7, m="Sep (core 2.6)")
    cc['United Kingdom'] = dict(v=3.6, m="Oct (core 2.8)") if ge(R, '19') else dict(v=3.5, m="Sep (core 2.8)")
    cc['Czechia'] = latest(CZ, R)
    cc['Hungary'] = dict(v=2.0, m="Oct") if ge(R, '12') else dict(v=1.6, m="Sep")
    cc['Romania'] = dict(v=6.9, m="Oct") if ge(R, '13') else dict(v=6.6, m="Sep")
    note = (F0['core_policy_note'].split(' Later releases')[0] + " Later releases used where published by the info cut-off (GUS, Eurostat, BLS, ONS, CZSO, KSH, INS; FOMC 28 Oct, ECB 29 Oct, BoE and CNB "
            + ("5 Nov" if ge(R, '06') else "17 Sep") + ", NBR " + ("12 Nov" if ge(R, '13') else "8 Oct") + ", MNB " + ("17 Nov" if ge(R, '18') else "20 Oct") + ").")
    good = v.get('cds5y') and v.get('pl_bund_10y')
    spr = (f" Poland's 5Y CDS was {v['cds5y']}bp and the 10Y spread to Bunds {v['pl_bund_10y']}bp on benchmark bonds (Erste, {L} close)." if good else "")
    regime = latest(REGIME, R)
    regime += (f"the NBP {'held at 3.75% on 4 Nov' if held else 'is at 3.75% (decision 4 Nov)'} while FRAs price {pr}; the ECB held at 2.50% on 29 Oct, the Fed held at 3.75-4.00% on 28 Oct (10-2), "
               + ("the BoE and CNB hiked to 4.00% on 5 Nov" if ge(R, '06') else "the BoE (3.75%) and CNB (3.75%) decide on 5 Nov with hikes priced")
               + " and the MNB " + ("held at 5.50% on 17 Nov." if ge(R, '18') else "is at 5.50%."))
    core_text = regime + spr + " " + GLOB[d]
    tk = list(Q0['takeaways_html'])
    tk[2] = latest({'02': "<b>Supply:</b> BGK sold PLN 2.94bn of FPC on 29 Oct (demand 3.21bn) plus 0.39bn additional, after the 15 Oct switch (1.56bn sold, 1.60bn of FPC0427 bought back).",
                    '12': "<b>Supply:</b> BGK offers FPC0229/0231/0931/0235 on 13 Nov (minimum PLN 0.5bn), after PLN 2.94bn plus 0.39bn on 29 Oct.",
                    '16': "<b>Supply:</b> BGK sold PLN 2.03bn of FPC on 13 Nov (demand 2.45bn) plus 0.22bn additional.",
                    '18': "<b>Supply:</b> BGK priced EUR 750m of 10Y bonds for KFD (17 Nov, 4.841%) after selling PLN 2.03bn of FPC on 13 Nov plus 0.22bn additional.",
                    '25': "<b>Supply:</b> BGK offers FPC0229/0231/0931/0235 on 26 Nov (minimum PLN 0.5bn); EUR 750m of 10Y KFD bonds priced on 17 Nov.",
                    '27': "<b>Supply:</b> BGK sold PLN 1.45bn of FPC on 26 Nov (demand 2.00bn) plus 0.30bn additional, after 2.03bn plus 0.22bn on 13 Nov and EUR 750m for KFD (17 Nov)."}, R)
    mof_asof = latest({'02': "28 Oct 2026 sale", '13': "12 Nov 2026 switch", '19': "18 Nov 2026 sale", '26': "25 Nov 2026 sale"}, R)
    au = {"MoF auctions & switch results": dict(as_of=mof_asof, published="auction days", source="MoF wholesale-bond database (rows whose same-day release PAP confirms); MoF/PAP communiques",
                                                note="November plan (30 Oct): one switch and two sales, no T-bills. MoF offers are used only from their first dated mention."),
          "Index portfolios (GPWB 1-3Y, 1-4Y, TBSP)": dict(as_of="30 Oct 2026 change (holdings 28 Oct)", published="28 Oct 2026", source="GPW Benchmark 'Portfele obligacji' communique",
                                                          note="PS0527 leaves TBSP; DS1029 enters 1-3Y, DS1030 enters 1-4Y; units match MoF settlements to 28 Oct."
                                                          + (" The 30 Nov communique (26 Nov: no TBSP entries or exits) is quoted in text only." if ge(R, '27') else "")),
          "NBP rates, MPC comments, 2026 MPC schedule": dict(as_of=("4 Nov 2026 decision (hold)" if held else "7 Oct 2026 decision (hold)") + "; comments to " + WIN[R], published="<= " + WIN[R].split('-')[-1],
                                                             source="NBP/MPC; PAP/Bloomberg/press interviews (first dated mention)", note=""),
          "Bank views": dict(as_of=f"to {WIN[R]}", published=f"<= {WIN[R].split('-')[-1]}", source="PKO, Erste, Millennium, ING, Pekao, mBank, Credit Agricole, Citi; PAP", note="Only commentary published by the info cut-off."),
          "CPI, core CPI, GDP, NBP projection": dict(as_of="Oct 2026 CPI " + ("final" if ge(R, '16') else "flash") + ("; core Oct" if ge(R, '17') else "; core Sep")
                                                     + ("; Q3 GDP flash" if ge(R, '16') else "; Q2 GDP (4.1%)") + ("; NBP November projection" if held else "; NBP July projection"),
                                                     published="30 Oct (flash)" + (", 4 Nov (projection)" if held else "") + (", 13 Nov (final CPI, GDP)" if ge(R, '16') else "") + (", 16 Nov (core)" if ge(R, '17') else ""),
                                                     source="GUS, NBP", note=""),
          "Ratings & 2026 review calendar": dict(as_of=f"to {WIN[R]}", published="agency releases", source="S&P, Fitch, Moody's, Scope, DBRS; MoF; PAP", note=rat),
          "Central banks (ECB, Fed, BoE, CNB, MNB, BNR), peer CPI": dict(as_of=f"decisions and prints published by {WIN[R].split('-')[-1]}", published="release dates",
                                                                         source="ECB, Fed, BoE, CNB, MNB, NBR; Eurostat, BLS, ONS, CZSO, KSH, INS; pricing via CME FedWatch, PAP/LSEG, Trading Economics",
                                                                         note="Market pricing quoted with its own date.")}
    if ge(R, '23'):
        au["WZ coupons"] = dict(as_of="period from 25 Nov 2026 (WZ1127-WZ0533: 3.98%); WZ0330/WZ0930 3.88% from 25 Sep", published="20 Nov 2026 (PDF 11:49)",
                                source="MoF rate notice (WIBOR 6M 18-20 Nov: 3.98/3.98/3.98)",
                                note="Applied in the floater engine from the 25 Nov close; WZ1126 matured on 25 Nov." if ge(R, '26') else "Applied from the 25 Nov close.")
    nfa = dict(input=f"New facts {WIN[R]} 2026", as_of=WIN[R], published=WIN[R],
               source="PAP feed (strefainwestorow.pl), MoF, NBP, GUS, BGK, GPW Benchmark, Eurostat, BLS, CME FedWatch, Trading Economics, Odaily, ECB/Fed/BoE/CNB/MNB/NBR, rating agencies, bank research",
               note="Facts placed in the window they were first published; PAP summary times are upper bounds.")
    od = dict(policy={'nbp_reference': 3.75, 'nbp_deposit': 3.25, 'nbp_lombard': 4.25,
                      'last_change': "4 Mar 2026 (-25bp, eff. 5 Mar); held 9 Apr, 6 May, 2 Jun, 8 Jul, 9 Sep, 7 Oct" + (" and 4 Nov" if held else ""),
                      'next_mpc': "2026-12-01/02" if held else "2026-11-03/04"},
              facts=dict(policy=policy, macro=macro, calendar=calendar, core_policy={'_replace': True, '_value': cp}, core_cpi={'_replace': True, '_value': cc}, core_policy_note=note, core_text=core_text),
              quasi_takeaways=tk, audit_updates=au, new_facts_audit=nfa)
    adds = ops_add(R)
    if adds:
        od['mof_ops_add'] = adds
    if ge(R, '26'):
        od['floaters_update'] = {t: {'coupon': 3.98, 'period_start': '2026-11-25'} for t in WZ}
    OUT[R] = od
json.dump(OUT, open(SP / 'nov/facts_days.json', 'w'), indent=1, ensure_ascii=False)
print('ok', len(OUT))
