"""Per-day point-in-time narrative for the 1-23 Dec 2026 reports -> dec/facts_days.json (merged into the day specs by build_specs_dec.py).
Every statement sits in the window in which it was first published (agent_dec_plfacts1/2, agent_dec_global1/2: facts carry window_report_date).
MoF: December plan 30 Nov 15:23 (R 1 Dec); 9 Dec sale offer 7 Dec 15:03 (R 8 Dec), result 9 Dec 11:36 (R 10 Dec); 16 Dec switch offer 14 Dec 15:03
(R 15 Dec), result 16 Dec 12:03 (R 17 Dec). The Q1 2027 / January supply plan was not published by 22 Dec (PAP weekly of 21 Dec slots it for 30 Dec).
NBP: held 3.75% on 2 Dec (decision 15:55, R 3 Dec); the 2027 MPC calendar (first meeting 12-13 Jan) was published in November.
No WZ coupon set in December (3.98% from 25 Nov continues; WZ0330/WZ0930 reset on 25 Mar 2027): no floaters_update.
Index portfolios: the 30 Nov change (loaded by the 1 Dec spec) is in force all month; the 30 Dec communique (28 Dec) is after the last report.
R 11 Dec: no Erste daily on 11 Dec, CDS and the PL-Bund spread are null, so the CDS/spread sentence is dropped (as for 12 Nov).
Trading Economics was unavailable to the global agents: ECB/BoE pricing labels say what the sources state (pricing_dec.py)."""
import copy, json, pathlib, re, sys
SP = pathlib.Path('/tmp/claude-0/s/811493317670/scratchpad')
REPO = pathlib.Path('/home/user/Polish_FixedIncome')
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from wk_dec import WK_PL, AB, US, EZ, UK, GLOB, CZ  # noqa: E402
F0 = json.load(open(REPO / 'data/snapshots/2026-11-30/facts.json'))
Q0 = json.load(open(REPO / 'data/snapshots/2026-11-30/quasi_inputs.json'))
FX = json.load(open(SP / 'agent_dec_fix/fixings_dec.json'))['by_date']
CV = {**json.load(open(SP / 'agent_dec_curves1/curves.json')), **json.load(open(SP / 'agent_dec_curves2/curves.json'))}
P1 = json.load(open(SP / 'agent_dec_plfacts1/facts.json'))
P2 = json.load(open(SP / 'agent_dec_plfacts2/facts.json'))
OPS = {o['date']: o for P in (P1, P2) for o in P['mof_ops'] if isinstance(o, dict) and o.get('lines') and o.get('type') in ('sale', 'switch')}
SA, SW = OPS['2026-12-09'], OPS['2026-12-16']
RS = ['01', '02', '03', '04', '07', '08', '09', '10', '11', '14', '15', '16', '17', '18', '21', '22', '23']
DAYS = [f'2026-12-{d}' for d in RS]
CUTS = ['2026-11-30'] + DAYS[:-1]
WINS = ['30 Nov', '1 Dec', '2 Dec', '3 Dec', '4-6 Dec', '7 Dec', '8 Dec', '9 Dec', '10 Dec', '11-13 Dec', '14 Dec', '15 Dec', '16 Dec', '17 Dec',
        '18-20 Dec', '21 Dec', '22 Dec']
CUT, WIN = dict(zip(DAYS, CUTS)), dict(zip(DAYS, WINS))
ge = lambda R, d: R >= '2026-12-' + d
lab = lambda C: f"{int(C[8:])} {'Nov' if C[5:7] == '11' else 'Dec'}"
A = lambda dt_, ty, ti, no='', sd='': dict(date=dt_, type=ty, title=ti, note=no, source_date=sd)
HEDGE = ("With NBP hikes priced (FRAs above WIBOR 3M), WIBOR 1Y already embeds part of them; the FX-implied PLN rate may still differ from WIBOR 1Y "
         "(bank credit premium, FX-swap basis), so treat these pickups as indicative")


def latest(dct, R):
    k = max([kk for kk in dct if ge(R, kk)], default=None)
    return dct[k] if k else None


def ops_add(R):
    out = []
    if ge(R, '10'):  # 9 Dec sale (results 9 Dec 11:36, additional sale 14:35; settles 11 Dec)
        out.append(dict(date=SA['date'], settle=SA['settlement'], type='S', op='AS',
                        lines=[dict(series=l['series'], sold=l['sold_mn'], demand=l.get('demand_mn'), avg_yld=l.get('avg_yield'), price=l.get('avg_price')) for l in SA['lines'] if l.get('sold_mn')]))
        add = [dict(series=s, sold=q, demand=None, avg_yld=None, price=None) for s, q in SA['additional_sale']['lines'].items() if q]
        if add:
            out.append(dict(date=SA['date'], settle=SA['additional_sale']['settlement'], type='S', op='OB', lines=add))
    if ge(R, '17'):  # 16 Dec switch (results 16 Dec 12:03, settles 18 Dec)
        out.append(dict(date=SW['date'], settle=SW['settlement'], type='S', op='AZ',
                        lines=[dict(series=l['series'], sold=l['sold_mn'], demand=l.get('demand_mn'), avg_yld=l.get('avg_yield'), price=l.get('avg_price')) for l in SW['lines'] if l.get('sold_mn')]))
        out.append(dict(date=SW['date'], settle=SW['settlement'], type='O', op='AZ',
                        lines=[dict(series=l['series'], sold=-l['bought_back_mn'], demand=None, avg_yld=None, price=None) for l in SW['lines_bought_back'] if l.get('bought_back_mn')]))
    return out


ls = {l['series']: l for l in SA['lines']}
SA_COVER = SA['total_demand_mn'] / SA['total_sold_mn']
SALE_TXT = (f" 9 Dec sale: PLN {SA['total_sold_mn']/1000:.2f}bn vs {SA['total_demand_mn']/1000:.2f}bn demand (cover {SA_COVER:.2f}), the highest regular-auction demand since February,"
            f" plus {SA['additional_sale']['total_mn']/1000:.2f}bn; "
            + ", ".join(f"{s} {ls[s]['avg_yield']:.3f}%" for s in ('OK0129', 'PS1031', 'DS1034', 'DS0436', 'WS0437') if ls.get(s, {}).get('avg_yield') and ls[s].get('sold_mn'))
            + f"; floaters NZ0332 {ls['NZ0332']['sold_mn']/1000:.2f}bn.")
bb = {l['series']: l['bought_back_mn'] for l in SW['lines_bought_back']}
sl = {l['series']: l for l in SW['lines']}
SW_COVER = SW['total_demand_mn'] / SW['total_sold_mn']
SW_NET = (SW['total_sold_mn'] - SW['total_bought_back_mn']) / 1000
SW_TXT = (f" 16 Dec switch: PLN {SW['total_sold_mn']/1000:.2f}bn sold (demand {SW['total_demand_mn']/1000:.2f}bn) vs {SW['total_bought_back_mn']/1000:.2f}bn bought back"
          f" (WZ1127 {bb['WZ1127']/1000:.2f}bn, PS0527 {bb['PS0527']/1000:.2f}bn, DS0727 {bb['DS0727']/1000:.2f}bn, OK0127 {bb['OK0127']/1000:.2f}bn), net +{SW_NET:.2f}bn;"
          f" OK0129 {sl['OK0129']['avg_yield']:.3f}%, PS1031 {sl['PS1031']['avg_yield']:.3f}%, DS1033 {sl['DS1033']['avg_yield']:.3f}%, DS0436 {sl['DS0436']['avg_yield']:.3f}%;"
          f" floaters NZ0332 {sl['NZ0332']['sold_mn']/1000:.2f}bn, NZ0928 {sl['NZ0928']['sold_mn']/1000:.2f}bn.")

REGIME = {'01': "Regime: a 9 Dec Fed hike is fully expected; Spain's PP and Vox won a majority; Brent ~$92 after a ~20% fall in November; UST10 4.97%, Bund 3.26%; ",
          '02': "Regime: euro-area flash HICP eased to 3.7% (core 2.4%), but ISM 55.4 and tanker mine blasts in Hormuz lifted UST10 to 5.05% and Bund to 3.32%; ",
          '03': "Regime: mine and tanker attacks in the Gulf keep Brent ~$95; a December Fed hike seen as a 'foregone conclusion'; UST10 5.07%, Bund 3.31%; ",
          '04': "Regime: US claims at a 1969 low and ISM services 55.8; all polled economists expect a 9 Dec Fed hike; DXY >105, UST10 5.09%, Bund 3.30%; ",
          '07': "Regime: US payrolls -6k, yet 94.6% is priced for a 9 Dec Fed hike; Lagarde to leave the ECB in February; UST10 ~5.0%, Bund 3.23%; ",
          '08': "Regime: an AI-led equity slide (Nvidia's 10-Q delay) and TTF -6%; UST10 5.00%, Bund 3.22%, Brent ~$91; ",
          '09': "Regime: Lane backs a December ECB hike to 2.75%; ~95% priced for a 9 Dec Fed hike; UST10 4.98%, Bund 3.20%, Brent ~$90; ",
          '10': "Regime: the Fed hiked to 4.00-4.25% (12-0) with dots for two more hikes in 2027; BoC and RBNZ hiked too; UST10 4.97%, Bund 3.18%; ",
          '11': "Regime: US CPI 3.7% (core 2.9%) as expected keeps ~80% priced for a January Fed hike; a Wall St slump (S&P -2.9%) pulled UST10 to 4.91% and Bund to 3.14%; ",
          '14': "Regime: the AI sell-off spread to Asia and Europe and Brent fell 6% to ~$85 on the IEA outlook; UST10 4.86%, Bund 3.12%; ",
          '15': "Regime: a central-bank week with ECB, BoE and BoJ hikes expected; UST10 4.86%, Bund 3.10%, TTF ~EUR70; ",
          '16': "Regime: US core PPI 4.9% and Williams revived fears of several 2027 Fed hikes and hit stocks; UST10 4.88%, Bund 3.11%, Brent ~$83; ",
          '17': "Regime: soft flash PMIs and UK CPI 3.6%; FedWatch 82.7% for a January hike; DXY 106.6, UST10 4.88%, Bund 3.11%; ",
          '18': "Regime: the ECB hiked to 2.75% and the BoE held 5-4; Iranian tanker strikes lifted oil; UST10 +8bp to 4.98%, Bund +9bp to 3.20%; ",
          '21': "Regime: the BoJ hiked to 1.50% and Fed speakers flagged more 2027 hikes; Iran hit eight tankers in a day (Brent ~$90); UST10 4.98%, Bund 3.17%; ",
          '22': "Regime: FedWatch almost 85% for a January hike; tanker attacks at Basra and in Hormuz keep Brent ~$90; UST10 5.00%, Bund 3.21%; ",
          '23': "Regime: US confidence slumped to 92.2 while a tanker attack off Sohar lifted Brent 3.1% to $93.4; UST10 5.02%, Bund 3.23%; "}

OUT = {'_all': dict(hedge_note=HEDGE)}
for R in DAYS:
    d = R[8:]; C = CUT[R]; w = FX[C]['wibor']; v = CV[R]; fra = v['fra']; L = lab(C)
    x = round((w['3m'] - fra['9x12']) * 100 / 5) * 5
    pr = f"roughly {abs(x)}bp of NBP {'cuts' if x > 0 else 'hikes'}" if abs(x) >= 5 else "no net NBP move"
    fra_s = f"FRAs at the {L} close (1x4 {fra['1x4']:.2f}, 3x6 {fra['3x6']:.2f}, 6x9 {fra['6x9']:.2f}, 9x12 {fra['9x12']:.2f} vs WIBOR 3M {w['3m']:.2f}) price {pr} within 12 months."
    held = ge(R, '03')  # 2 Dec decision (15:55) -> R 3 Dec
    # ---------------- policy
    if held:
        V = ["The MPC held at 3.75% on 2 Dec, as all surveyed centres expected (statement: data-dependent; risks - fiscal policy, energy-price regulation, activity and wages; "
             "the NBP may intervene in FX; November flash CPI 3.1% on fuels, core near 3%)"
             + ("; Glapiński (3 Dec): 'no hike decision', Q1 2027 decisive with hike odds '50/50' - an optimist on no hike if CPN is kept all year; "
                "without CPN CPI could exceed 3.5% in 1H27; no cut in prospect" if ge(R, '04') else "")
             + ("; November minutes (4 Dec): part of members judged an adjustment warranted, one opinion that rates are clearly too low" if ge(R, '07') else "")
             + ("; November vote (17 Dec): a 25bp hike lost 6-4 (Duda, Kotecki, Tyrowicz, Wnorowski for; Tyrowicz alone for 150bp)" if ge(R, '18') else "") + "."]
    else:
        V = ["The MPC held at 3.75% on 4 Nov (November projection: 2027 CPI 3.1-5.3%); the 1-2 Dec meeting decides on 2 Dec, with Glapiński's conference on 3 Dec at 15:00."]
    V.append(latest({'01': "Kurtek (30 Nov): the market now prices one NBP hike, down from three, and none in December; PKO expects stable rates; UniCredit: the NBP the only CEE hiker in 2027.",
                     '02': "PKO (1 Dec): core ~2.9-3.0% with three-month momentum near zero - no second-round effects; FRAs still price ~50bp of 2027 hikes.",
                     '03': "PAP survey (2 Dec): all centres expected 3.75% and the median sees it unchanged to end-2027; Credit Agricole keeps a January hike as base case but sees a rising risk of none; ING: the MPC can keep observing.",
                     '04': "Economists (3 Dec): clearly less hawkish than in November - ING sees a hike only in March 2027 if at all, Erste stable rates probably to end-2027.",
                     '07': "Dąbrowski (4 Dec): doves and hawks clash, part of the Council wants faster disinflation; Commerzbank: a hold is the risk for the zloty; OECD: CPI 3.4% in 2027.",
                     '08': "Wnorowski (7 Dec): with CPN extended hikes much less likely, without it an adjustment (not a cycle) much more likely; Erste: Glapiński may be outvoted; PKO: ~50bp of NBP hikes priced.",
                     '09': "Duda (8 Dec): a preventive adjustment hike (not a cycle) is still on the table, cuts are closed; Pekao: a 2027 hold amid global tightening would be atypical for the NBP.",
                     '10': "mBank (9 Dec): no hikes, GDP 2.9% in 2027; Duda (8 Dec): an adjustment hike still on the table; Wnorowski (7 Dec): a CPN extension lowers hike odds.",
                     '11': "Masłowska (10 Dec): a 25bp hike very probable in Q1 2027, even in January (an adjustment), a cut possible at end-2027; PKO: FRAs push the first fully priced hike to June 2027.",
                     '14': "Banks (11 Dec): yields fall as NBP-hike pricing is unwound amid moderate MPC rhetoric; Masłowska (10 Dec): a Q1 2027 hike very probable.",
                     '15': "Millennium (14 Dec): core ~3.0%, URE tariffs and CPN key for 2027 policy; Masłowska (10 Dec): a Q1 2027 hike very probable.",
                     '16': "Duda (15 Dec): a hike remains one of the main scenarios; Senate hearing - Leszczyna: better to tighten early than too late, wait-and-see now; Piątkowski: price stability first.",
                     '17': "Tyrowicz (16 Dec): a hike is long overdue; EKF consensus (16 Dec): stable rates across the horizon; Duda (15 Dec): a hike remains a main scenario.",
                     '18': "The Senate appointed Leszczyna and Piątkowski to the MPC (17 Dec), replacing Kotecki and Litwiniuk; Tyrowicz (16 Dec): a hike is long overdue.",
                     '21': "IMF (18 Dec): a small precautionary tightening, at most a one-off hike; Erste: a November hike was close but is now less likely.",
                     '22': "Millennium (21 Dec): a CPN extension supports stable rates, though the hike risk remains significant; Erste: the IMF means a single hike, not a cycle.",
                     '23': "Erste (22 Dec): November data do not raise the near-term hike probability; Grant Thornton: no full-year CPN and 75bp of hikes to 4.50% by end-2027; BGK: rates flat through 2027."}, R))
    V.append(("November CPI 3.1% (final, 15 Dec; -0.2% m/m; services 5.3%)" if ge(R, '16') else "November flash CPI 3.1% (30 Nov; 3.3% expected, -0.2% m/m)")
             + ("; core 3.2% (16 Dec), above forecasts (2.9% in October)" if ge(R, '17') else "; core 2.9% in October") + ".")
    V.append(latest({'01': "The CPN fuel package runs to end-2026, its extension pending; Citi (30 Nov): lower CPI raises the chance the government exits CPN in some form.",
                     '04': "Domański (3 Dec): a CPN extension is under consideration; the Sejm froze 2027 household gas prices at 197.29 PLN/MWh.",
                     '08': "Motyka (7 Dec): 2027 household power prices flat or lower; a CPN extension is under consideration (Domański, 3 Dec).",
                     '09': "Motyka (8 Dec): the CPN decision within two weeks, it may be kept; the 2027 gas-price freeze passed the Senate.",
                     '11': "Motyka (10 Dec) recommends at least a partial CPN extension (VAT and/or excise), decision before Christmas.",
                     '21': "URE (18 Dec): the 2027 household power tariff unchanged, distribution -2.2%; the CPN decision is pending (Motyka recommends an extension).",
                     '22': "URE: 2027 power tariff unchanged (18 Dec); a CPN extension reported imminent (Polsat News via Erste, 21 Dec).",
                     '23': "Szlapka (22 Dec): the CPN decision at the 29 Dec cabinet; Masłowski: CPN likely to January/February; the 2027 gas-price freeze signed (22 Dec)."}, R))
    pricing = fra_s + " " + " ".join(V)
    risk = latest({'01': "November flash CPI 3.1% surprised lower and bonds rallied; risks: the 1-2 Dec MPC and Glapiński (3 Dec), the zloty near 4.47, the 9 Dec sale (PLN 8-12bn) and the Fed (9 Dec).",
                   '02': "SPW gave back gains with core markets while the zloty firmed; risks: the 2 Dec MPC, Glapiński (3 Dec), US payrolls (4 Dec), the 9 Dec sale and the Fed (9 Dec).",
                   '03': "The MPC held with an unchanged tone; risks: Glapiński's conference (3 Dec), US payrolls (4 Dec), the 9 Dec sale (PLN 8-12bn) and the Fed (9 Dec).",
                   '04': "Glapiński sounded less hawkish (Q1 hike odds '50/50'); risks: US payrolls (4 Dec), the 9 Dec sale, the Fed (9 Dec) and the CPN decision.",
                   '07': "Hawkish November minutes vs a softer Glapiński; risks: the 9 Dec sale (offer due 7 Dec), BGK FPC (10 Dec), the Fed (9 Dec), the CPN decision and the zloty near 4.45.",
                   '08': "MoF offers PLN 8-12bn in six lines on 9 Dec; risks: the Fed's dots (9 Dec), US CPI and BGK FPC (10 Dec), the CPN decision and the 16 Dec switch.",
                   '09': "The zloty weakened (EUR/PLN 4.455) while yields fell; risks: the 9 Dec sale, the Fed (9 Dec), US CPI and BGK FPC (10 Dec), the 16 Dec switch.",
                   '10': "The 9 Dec sale drew the highest demand since February (cover 1.95) and the Fed hiked after the close; risks: US CPI and BGK FPC (10 Dec), the CPN decision, the 16 Dec switch.",
                   '11': "Yields fell sharply while EUR/PLN returned to its highs (~4.48) on a stronger dollar; risks: the 16 Dec switch (offer due 14 Dec), final and core CPI (15-16 Dec), the ECB and BoE (17 Dec), the CPN decision.",
                   '14': "The 10Y fell to ~6.0%, the lowest since August; risks: October C/A (14 Dec), the 16 Dec switch, final and core CPI (15-16 Dec), the ECB, BoE and CNB (17 Dec), the CPN decision.",
                   '15': "MoF offers a six-line switch for 16 Dec; risks: final CPI (15 Dec), core CPI and the switch (16 Dec), the ECB and BoE (17 Dec), the Senate MPC appointments, the CPN decision.",
                   '16': "Final CPI 3.1% confirmed and the deficit at 76.8% of the cap; risks: the 16 Dec switch and core CPI, the ECB and BoE (17 Dec), the Senate MPC vote and the CPN decision.",
                   '17': f"The switch sold PLN 26.7bn vs 25.4bn bought back (net +{SW_NET:.1f}bn) and core rose to 3.2%; risks: the ECB and BoE (17 Dec), the Senate MPC vote, the CPN decision, USD/PLN at 4.18 (the highest since 2023).",
                   '18': "The November vote (6-4 against +25bp) lifted yields; the ECB hiked and the BoE held; risks: November activity data (21-22 Dec), the CPN decision and thin year-end liquidity.",
                   '21': "The IMF backs a small precautionary hike; risks: November activity data (21-22 Dec), the CPN decision, year-end liquidity and the zloty near 4.44.",
                   '22': "November industry and construction beat while wages slowed; risks: retail sales (22 Dec), the CPN decision, US PCE (23 Dec) and the Q1 2027 supply plan (30 Dec slot).",
                   '23': "Retail sales beat (5.4%); risks: the CPN decision (29 Dec cabinet), US PCE and Q3 GDP (23 Dec), the Q1 2027 supply plan (30 Dec slot), December flash CPI (31 Dec), thin year-end liquidity."}, R)
    nxt = "MPC next: 12-13 Jan" if held else "MPC next: 1-2 Dec"
    policy = dict(nbp_reference=3.75, next_mpc_label=nxt, pricing_text=pricing, risk_text=risk)
    # ---------------- macro
    cpi = dict(v=3.1, m=("Nov (GUS final, 15 Dec; -0.2% m/m)" if ge(R, '16') else "Nov flash (GUS, 30 Nov; 3.3% expected)") + ("; core 3.2%" if ge(R, '17') else "; core 2.9% (Oct)"))
    proj = ("NBP November projection: 2027 CPI 3.1-5.3%, 2028 1.4-4.4% (50% bands); central CPI 3.1% / 4.2% / 2.8% (2026-28), target reached in Q3 2028 with unchanged rates; "
            "a CPN extension would cut 2027 CPI by ~0.9pp; core 3.3% / 2.8% (2027-28, Kightley 18 Nov)"
            + ("; Duda (8 Dec): the NBP expert forecast leaves the outlook unchanged" if ge(R, '09') else "")
            + "; Q3 GDP 3.5% y/y (+0.8% q/q; structure 30 Nov: consumption 2.7%, investment 8.3%)"
            + ("; OECD (4 Dec): GDP 2.8% in 2027, CPI 3.4%" if ge(R, '07') else "")
            + "; EC autumn forecast (17 Nov): GDP 3.5% / 2.7% / 2.7%, HICP 4.4% in 2027"
            + ("; EKF consensus (16 Dec): GDP 3.0% in 2027, CPI 3.2% at end-2027" if ge(R, '17') else "") + ".")
    fiscal = ("2026 deficit cap PLN 271.7bn"
              + ("; budget deficit after November PLN 208.7bn (76.8% of the cap, 15 Dec; CIT +30.4% y/y)" if ge(R, '16') else "; budget deficit after October ~PLN 195.2bn (71.8% of the cap)")
              + "; EC (17 Nov): GG deficit 7.1% / 7.1% / 7.2% (2026-28), debt 70.1% in 2027"
              + ("; Q3 GG (EDP) debt 65.6% of GDP, PDP 54.3% (MoF, 10 Dec)" if ge(R, '11') else "")
              + (latest({'07': "; 2027 budget passed by the Sejm (4 Dec): central deficit up to PLN 281.2bn",
                         '18': "; 2027 budget (central deficit up to PLN 281.2bn) amended by the Senate (17 Dec)",
                         '21': "; 2027 budget (central deficit up to PLN 281.2bn): the Sejm accepted 15 of 19 Senate amendments (18 Dec)"}, R) or "")
              + ("; IMF (18 Dec): GG debt ~67% of GDP in 2026, cut the deficit by ~1% of GDP a year" if ge(R, '21') else "")
              + (latest({'01': "; Domański (30 Nov): tax-threshold bills to return after the PIT/CIT veto",
                         '02': "; Tusk (1 Dec): vetoed tax changes only from 2028; ZUS forgoes a further PLN 5bn of FUS subsidy",
                         '07': "; OECD (4 Dec): start credible consolidation in 2027; Citi: accommodative pre-election policy",
                         '15': "; EC approved the last KPO payment (EUR 12.7bn, 14 Dec); mining tax PLN 7.05bn after October vs 3.2bn planned",
                         '17': "; Citi (16 Dec): the largest fiscal risks in two decades, GG deficit ~6.8% of GDP a year",
                         '23': "; the last KPO payment (~EUR 12.7bn) due 23 Dec (Bartol); ZUS gave up PLN 15bn of the 2026 FUS subsidy"}, R) or "") + ".")
    fin = ("Czarnecki (16 Dec): ~20% of 2027 borrowing needs prefinanced at year-end, gross needs ~PLN 565bn, a Q1 2027 EUR issue planned" if ge(R, '17')
           else "2026 borrowing needs fully financed (MoF, 14 Oct); 2027 pre-financing from switch buybacks ~4% (Drop, 30 Nov)")
    acc = latest({'01': "budget accounts ~PLN 200bn expected at end-November (Drop, 30 Nov)",
                  '09': "budget accounts PLN 208.9bn at end-November, PLN 4.7bn of 2026 redemptions left (MoF, 8 Dec)",
                  '16': "budget accounts PLN 208.9bn at end-November; FX on accounts EUR 8.11bn (12.38bn at end-October; 15 Dec)",
                  '22': "budget accounts PLN 208.9bn and FX EUR 8.11bn at end-November; State Treasury debt PLN 2,351.4bn at end-November (FX 20.2%; 21 Dec)"}, R)
    rat = latest({'01': "S&P A- negative (6 Nov); DBRS A- stable (8 Nov); Fitch A- negative; Moody's A3 stable; Wroński (30 Nov): a downgrade possible in the spring round before the 2027 election.",
                  '18': "S&P A- negative - 2027 review dates 7 May and 5 Nov (17 Dec); Fitch A- negative - Krzywicka: consolidation inevitable and multi-year (Erste, 17 Dec); DBRS A- stable; Moody's A3 stable.",
                  '21': "S&P A- negative (2027 reviews 7 May, 5 Nov); Fitch A- negative (2027 reviews 12 Feb, 6 Aug; 18 Dec); DBRS A- stable; Moody's A3 stable."}, R)
    frisk = (f"{fin}; {acc}" + (SALE_TXT.replace(" 9 Dec sale", "; 9 Dec sale").rstrip('.') if ge(R, '10') else "")
             + (SW_TXT.replace(" 16 Dec switch", "; 16 Dec switch").rstrip('.') if ge(R, '17') else "") + ". " + rat)
    base = (("The NBP held at 3.75% on 2 Dec" if held else "The NBP is at 3.75% (held 4 Nov; decision 2 Dec)") + "; November CPI 3.1% y/y" + ("" if ge(R, '16') else " (flash)")
            + ("; core 3.2%" if ge(R, '17') else "") + "; Q3 GDP 3.5% y/y. Ratings: S&P A- negative, DBRS A- stable, Fitch A- negative, Moody's A3 stable.")
    macro = dict(cpi=cpi, projection_text=proj, fiscal_text=fiscal, fiscal_risk_text=frisk, backdrop_text=base + " " + WK_PL[d] + " Abroad: " + AB[d])
    # ---------------- calendar
    plan = ("MoF December plan (30 Nov): one sale on 9 Dec (PLN 8-12bn in OK0129, PS1031, NZ0332 and DS0436, plus possible other series) and a switch on 16 Dec "
            "(sells the same lines; buys back OK0127, PS0527, DS0727 and WZ1127); no T-bills.")
    if R in ('2026-12-08', '2026-12-09'):
        plan += " 9 Dec offer (7 Dec): PLN 8-12bn in OK0129, PS1031, NZ0332, DS1034, DS0436 and WS0437."
    if ge(R, '10'):
        plan += SALE_TXT
    if R in ('2026-12-15', '2026-12-16'):
        plan += " 16 Dec switch offer (14 Dec): sells NZ0928, OK0129, PS1031, NZ0332, DS1033 and DS0436; buys back OK0127, PS0527, DS0727 and WZ1127."
    if ge(R, '17'):
        plan += SW_TXT + " 2027 auction calendar (16 Dec): three bond auctions a month, the first on 7 Jan."
    if ge(R, '22'):
        plan += " The Q1 2027 and January supply plan is slotted for 30 Dec (PAP weekly, 21 Dec)."
    plan += latest({'01': " BGK FPC sale (26 Nov): PLN 1.45bn (demand 2.00bn) plus 0.30bn additional.",
                    '07': " BGK sold PLN 1.0bn of FPC0931 off-auction at a dirty price of 936.48 per 1,000 (4 Dec), after 1.45bn plus 0.30bn at the 26 Nov tender.",
                    '08': " BGK holds its last FPC tender of the year on 10 Dec (PAP weekly, 7 Dec); FPC0931 1.0bn sold off-auction (4 Dec).",
                    '09': " BGK FPC tender on 10 Dec (FPC0229/0231/0931/0235, up to PLN 1.1bn); FPC0931 1.0bn sold off-auction (4 Dec).",
                    '11': " BGK FPC tender (10 Dec): PLN 1.10bn sold (demand 3.11bn; FPC0235 6.172%) plus 0.25bn additional; FPC0931 1.0bn sold off-auction (4 Dec)."}, R)
    plan += (" GPWB change of 30 Nov (26 Nov): no entries or exits in TBSP, 1-3Y or 1-4Y; NZ0332 enters BWZ." if not ge(R, '07') else "")
    left = [s for s, need in (('9 Dec (sale)', '09'), ('16 Dec (switch)', '16')) if not ge(R, need) or R == f'2026-12-{need}']
    timing = ("The Aug 2025-Feb 2026 pattern (auction-day close the cheapest point of the week) comes from a rally regime; March's sell-off broke it and April's auction days cheapened on average. "
              + (f"Remaining December operations: {', '.join(left)}. " if left else
                 f"December supply is done (the 9 Dec sale, PLN {SA['total_sold_mn']/1000:.2f}bn plus {SA['additional_sale']['total_mn']/1000:.2f}bn additional, and the 16 Dec switch, "
                 f"net +{SW_NET:.2f}bn); the 2027 calendar starts on 7 Jan" + ("; the Q1 2027 plan is slotted for 30 Dec. " if ge(R, '22') else ". "))
              + ("Next MPC 12-13 Jan: " + latest({'03': "the PAP survey median sees no change through 2027 while hawks argue for a Q1 hike.",
                                                 '04': "Glapiński puts Q1 hike odds at '50/50', depending on CPN and energy prices.",
                                                 '07': "the November minutes show part of the Council for an adjustment; Glapiński: Q1 hike odds '50/50'.",
                                                 '11': "Masłowska sees a Q1 hike as very probable, possibly in January; Wnorowski ties the odds to CPN.",
                                                 '18': "the November vote was 6-4 against +25bp; Leszczyna and Piątkowski join the Council.",
                                                 '21': "the IMF backs a one-off hike; the CPN decision is the swing factor."}, R)
                 if held else "Next MPC 1-2 Dec: a hold is the consensus while members debate a Q1 2027 hike."))
    if ge(R, '10'):
        timing += (f" Covers: {SA_COVER:.2f} (9 Dec)" + (f", switch {SW_COVER:.2f} (16 Dec)" if ge(R, '17') else "") + " vs 1.20 (switch), 1.45 and 1.61 in November.")
    ev = [A('2026-12-02', 'MPC', 'MPC decision (1-2 Dec)', 'Hold expected.', 'NBP calendar'),
          A('2026-12-03', 'MPC', 'Glapiński press conference', '15:00.', 'NBP, 30 Nov'),
          A('2026-12-09', 'Auction', 'MoF sale auction PLN 8-12bn', 'OK0129, PS1031, NZ0332, DS1034, DS0436, WS0437.' if ge(R, '08') else 'OK0129, PS1031, NZ0332, DS0436 plus possible other series (plan).',
            'MoF offer, 7 Dec' if ge(R, '08') else 'MoF December plan, 30 Nov'),
          A('2026-12-09', 'CB', 'FOMC decision (8-9 Dec)', 'A 25bp hike is priced.', 'Fed calendar'),
          A('2026-12-14', 'Data', 'NBP October current account', '', 'NBP calendar'),
          A('2026-12-15', 'Data', 'GUS final November CPI', 'Flash 3.1% y/y.', 'GUS calendar'),
          A('2026-12-15', 'CB', 'MNB decision', 'Hold expected (PAP, 14 Dec).' if ge(R, '15') else '', 'MNB calendar'),
          A('2026-12-16', 'Auction', 'MoF switch auction', 'Sells NZ0928, OK0129, PS1031, NZ0332, DS1033, DS0436; buys back OK0127, PS0527, DS0727, WZ1127.' if ge(R, '15')
            else 'Buys back OK0127, PS0527, DS0727, WZ1127 (plan).', 'MoF offer, 14 Dec' if ge(R, '15') else 'MoF December plan, 30 Nov'),
          A('2026-12-16', 'Data', 'NBP core inflation (November)', 'Market ~3% (PAP weekly, 14 Dec).' if ge(R, '15') else 'October 2.9%.', 'NBP calendar'),
          A('2026-12-17', 'CB', 'ECB, BoE and CNB decisions', 'ECB to 2.75% and BoE to 4.25% expected, CNB hold (PAP, 14 Dec).' if ge(R, '15')
            else ('Lane (8 Dec): an ECB hike to 2.75%.' if ge(R, '09') else 'An ECB hike is expected; BoE ~80% priced for a hike (26 Nov).'), 'ECB/BoE/CNB calendars'),
          A('2026-12-21', 'Data', 'GUS November wages, employment, industry, PPI, construction', '', 'GUS calendar'),
          A('2026-12-22', 'Data', 'GUS November retail sales; NBP M3', 'PAP consensus 4.2% y/y (21 Dec).' if ge(R, '22') else '', 'GUS/NBP calendars'),
          A('2026-12-30', 'Index', 'GPWB/TBSP periodic portfolio change', 'Communique due 28 Dec.', 'GPW Benchmark calendar'),
          A('2026-12-31', 'Data', 'GUS December flash CPI', 'Goldman: 3.0% (PAP weekly, 21 Dec).' if ge(R, '22') else '', 'GUS calendar'),
          A('2027-01-13', 'MPC', 'MPC decision (12-13 Jan)', 'Masłowska (10 Dec): a Q1 hike very probable, even in January.' if ge(R, '11') else '', 'NBP 2027 calendar')]
    if ge(R, '08'):
        ev.append(A('2026-12-15', 'MPC', 'Senate hearing of MPC candidates Leszczyna and Piątkowski', 'Appointment vote on the 16-18 Dec Senate agenda.', 'Senate, 7 Dec'))
    if ge(R, '08') and not ge(R, '18'):  # appointed 17 Dec 16:01 (R 18 Dec)
        ev.append(A('2026-12-18', 'MPC', 'Senate vote on two MPC members (16-18 Dec sitting, likely at the end)', 'Leszczyna and Piątkowski would replace Kotecki and Litwiniuk.', 'Senate, 7 Dec'))
    if ge(R, '08') and not ge(R, '11'):
        ev.append(A('2026-12-10', 'Auction', 'BGK FPC tender', 'FPC0229/0231/0931/0235, up to PLN 1.1bn.' if ge(R, '09') else 'The last FPC tender this year.',
                    'BGK offer, 8 Dec' if ge(R, '09') else 'PAP weekly, 7 Dec'))
    if ge(R, '15'):
        ev.append(A('2026-12-18', 'CB', 'BoJ decision', 'A hike to 1.50% expected (PAP, 14 Dec).', 'BoJ calendar'))
    if ge(R, '17'):
        ev.append(A('2027-01-07', 'Auction', 'First 2027 MoF bond auction', 'Three bond auctions a month in 2027.', 'MoF 2027 calendar, 16 Dec'))
    if ge(R, '22'):
        ev.append(A('2026-12-23', 'Data', 'US November PCE and Q3 GDP', 'PCE 3.7%, core 3.3% expected (PAP, 21 Dec).', 'BEA calendar'))
        ev.append(A('2026-12-30', 'Plan', 'MoF and BGK Q1 2027 and January supply', '15:00 slot.', 'PAP weekly, 21 Dec'))
    if ge(R, '23'):
        ev.append(A('2026-12-29', 'Fiscal', 'Cabinet decision on extending the CPN fuel package', 'Szlapka (22 Dec).', 'Government, 22 Dec'))
    ev = sorted(ev, key=lambda e: (e['date'], e['type']))
    calendar = dict(plan_text=plan, timing_text=timing, events=ev)
    # ---------------- core: central banks, CPI
    cp = copy.deepcopy(F0['core_policy'])
    cp['Poland'].update(pricing=f"FRAs ~{abs(x)}bp of {'cuts' if x > 0 else 'hikes'} within 12M ({L} close)" if abs(x) >= 5 else f"FRAs: no net move within 12M ({L} close)")
    if held:
        cp['Poland'].update(last="held 2 Dec 2026 (3.75%)", next="12-13 Jan 2027", tone="wait",
                            stance=latest({'03': "On hold; data-dependent", '04': "On hold; Q1 hike odds '50/50' (Glapiński)", '07': "On hold; minutes: part of members for a hike",
                                           '11': "On hold; a Q1 2027 hike debated", '18': "On hold; November: +25bp lost 6-4"}, R))
    else:
        cp['Poland'].update(last="held 4 Nov 2026 (3.75%)", next="1-2 Dec 2026", stance="On hold; a December hold expected", tone="wait")
    if ge(R, '18'):
        cp['Euro area'].update(rate=2.75, rate_disp="2.75", last="hiked 17 Dec (+25bp to 2.75%, eff. 23 Dec)", next="early 2027", stance="Hiking; meeting-by-meeting", tone="avoid", pricing=EZ[d])
    else:
        cp['Euro area'].update(rate=2.5, rate_disp="2.50", last="held 29 Oct (2.50%, unanimous; a hike discussed)", next="17 Dec 2026",
                               stance="On hold; Lane backs a December hike" if ge(R, '09') else "On hold; a December hike expected", tone="wait", pricing=EZ[d])
    if ge(R, '10'):
        cp['United States'].update(rate=4.125, rate_disp="4.00-4.25", last="hiked 9 Dec (+25bp to 4.00-4.25%, 12-0)", next="Jan 2027", stance="Hiking; dots: two more in 2027", tone="avoid", pricing=US[d])
    else:
        cp['United States'].update(rate=3.875, rate_disp="3.75-4.00", last="held 28 Oct (10-2; Cook, Hammack for +25bp)", next="8-9 Dec 2026", stance="On hold; a December hike priced", tone="wait", pricing=US[d])
    if ge(R, '18'):
        cp['United Kingdom'].update(rate=4.0, rate_disp="4.00", last="held 17 Dec (4.00%, 5-4; four for +25bp)", next="4 Feb 2027", stance="On hold; a February hike possible", tone="wait", pricing=UK[d])
        cp['Czechia'].update(rate=4.0, rate_disp="4.00", last="held 17 Dec (4.00%, 7-0)", next="early 2027", stance="On hold; June and November hikes judged sufficient so far", tone="wait", pricing="no pricing found")
    else:
        cp['United Kingdom'].update(rate=4.0, rate_disp="4.00", last="hiked 5 Nov (+25bp to 4.00%, 8-1; Mann for +50bp)", next="17 Dec 2026",
                                    stance="Hiking; a December hike expected", tone="avoid", pricing=UK[d])
        cp['Czechia'].update(rate=4.0, rate_disp="4.00", last="hiked 5 Nov (+25bp to 4.00%)", next="17 Dec 2026",
                             stance="Hiking; a December hold expected" if ge(R, '15') else "Hiking; CPI peak 3.5% seen in Q1 2027", tone="avoid", pricing="no pricing found")
    if ge(R, '16'):
        cp['Hungary'].update(rate=5.5, rate_disp="5.50", last="held 15 Dec (5.50%)", next="early 2027", stance="On hold; CPI seen at the top of the band by mid-2027", tone="wait", pricing="BUBOR below the base rate")
    else:
        cp['Hungary'].update(rate=5.5, rate_disp="5.50", last="held 17 Nov (5.50%)", next="15 Dec 2026" if ge(R, '15') else "Dec 2026", stance="On hold after four cuts", tone="wait", pricing="BUBOR below the base rate")
    cp['Romania'].update(last="held 12 Nov (6.50%)", next="Jan 2027", pricing="not found")
    cc = copy.deepcopy(F0['core_cpi'])
    cc['Poland'] = dict(v=3.1, m="Nov" + ("" if ge(R, '16') else " flash"))
    cc['Euro area'] = dict(v=3.7, m="Nov (core 2.4)") if ge(R, '18') else (dict(v=3.7, m="Nov flash (core 2.4)") if ge(R, '02') else dict(v=4.0, m="Oct (core 2.6)"))
    cc['United States'] = dict(v=3.7, m="Nov (core 2.9)") if ge(R, '11') else dict(v=3.7, m="Sep (core 2.6); Oct +0.4% m/m, no y/y published")
    cc['United Kingdom'] = dict(v=3.6, m="Nov") if ge(R, '17') else dict(v=3.6, m="Oct (core 2.8)")
    cc['Czechia'] = latest(CZ, R)
    cc['Hungary'] = dict(v=2.2, m="Nov") if ge(R, '09') else dict(v=2.0, m="Oct")
    cc['Romania'] = dict(v=6.9, m="Oct")
    note = (F0['core_policy_note'].split(' Later releases')[0] + " Later releases used where published by the info cut-off (GUS, Eurostat, BLS, ONS, CZSO, KSH, INS; FOMC "
            + ("9 Dec" if ge(R, '10') else "28 Oct") + ", ECB " + ("17 Dec" if ge(R, '18') else "29 Oct") + ", BoE and CNB " + ("17 Dec" if ge(R, '18') else "5 Nov")
            + ", NBR 12 Nov, MNB " + ("15 Dec" if ge(R, '16') else "17 Nov") + "). Romania's November CPI was not retrieved.")
    good = v.get('cds5y') and v.get('pl_bund_10y')
    spr = (f" Poland's 5Y CDS was {v['cds5y']}bp and the 10Y spread to Bunds {v['pl_bund_10y']}bp on benchmark bonds (Erste, {L} close)." if good else "")
    regime = latest(REGIME, R)
    regime += (f"the NBP {'held at 3.75% on 2 Dec' if held else 'is at 3.75% (decision 2 Dec)'} while FRAs price {pr}; the ECB "
               + ("hiked to 2.75% on 17 Dec" if ge(R, '18') else "is at 2.50% (decision 17 Dec)") + ", the Fed "
               + ("hiked to 4.00-4.25% on 9 Dec (12-0)" if ge(R, '10') else "is at 3.75-4.00% (decision 9 Dec)") + ", the BoE "
               + ("held at 4.00% on 17 Dec (5-4)" if ge(R, '18') else "is at 4.00%") + ", the CNB " + ("held at 4.00% on 17 Dec" if ge(R, '18') else "is at 4.00%")
               + " and the MNB " + ("held at 5.50% on 15 Dec." if ge(R, '16') else "is at 5.50%."))
    core_text = regime + spr + " " + GLOB[d]
    tk = list(Q0['takeaways_html'])
    tk[2] = latest({'01': "<b>Supply:</b> BGK sold PLN 1.45bn of FPC on 26 Nov (demand 2.00bn) plus 0.30bn additional, after 2.03bn plus 0.22bn on 13 Nov and EUR 750m for KFD (17 Nov).",
                    '07': "<b>Supply:</b> BGK sold PLN 1.0bn of FPC0931 off-auction at a dirty price of 936.48 per 1,000 (4 Dec, settled 7 Dec), after 1.45bn plus 0.30bn at the 26 Nov tender.",
                    '08': "<b>Supply:</b> BGK holds its last FPC tender of the year on 10 Dec (PAP weekly, 7 Dec); 1.0bn of FPC0931 was sold off-auction on 4 Dec.",
                    '09': "<b>Supply:</b> BGK offers FPC0229/0231/0931/0235 on 10 Dec (up to PLN 1.1bn), its last FPC tender this year; 1.0bn of FPC0931 was sold off-auction on 4 Dec.",
                    '11': "<b>Supply:</b> BGK sold the maximum PLN 1.10bn of FPC on 10 Dec (demand 3.11bn; FPC0235 858m at 6.172%, no FPC0931) plus 0.25bn additional, after 1.0bn of FPC0931 off-auction (4 Dec)."}, R)
    fp = {t: x for t, x in FX[C].get('fpc', {}).items() if t in [r[0] for r in Q0['fixed']]}
    nt = [t for t, x in fp.items() if not x['traded']]
    thin = ([" and ".join(nt) + " did not trade"] if nt else []) + [f"{t} traded {x['vol']:g} bond{'s' if x['vol'] != 1 else ''}" for t, x in fp.items() if x['traded'] and x['vol'] < 10]
    lede = re.sub(r"Prices are thin Catalyst retail closes \([^)]*\)", f"Prices are thin Catalyst retail closes ({L} 2026" + ("; " + ", ".join(thin) if thin else "") + ")", Q0['lede'])
    assert lede != Q0['lede']
    mof_asof = latest({'01': "results to 25 Nov 2026; December plan 30 Nov", '08': "results to 25 Nov 2026; 9 Dec offer 7 Dec", '10': "results to 9 Dec 2026 (sale)", '15': "results to 9 Dec 2026 (sale); 16 Dec switch offer 14 Dec", '17': "results to 16 Dec 2026 (switch)"}, R)
    au = {"MoF auctions & switch results": dict(as_of=mof_asof, published="auction days",
                                                source="MoF wholesale-bond database through November; December offers and results from the MoF PDFs attached to PAP items (gov.pl unreachable when rebuilt, 27 Dec 2026); MoF/PAP communiques",
                                                note="December plan (30 Nov): one sale (9 Dec) and one switch (16 Dec), no T-bills. MoF offers are used only from their first dated mention."
                                                + (" The 9 Dec additional-sale offer size was not published." if ge(R, '10') else "")
                                                + (" Switching prices and any cash purchase after the 16 Dec switch were not found." if ge(R, '17') else "")),
          "Index portfolios (GPWB 1-3Y, 1-4Y, TBSP)": dict(as_of="30 Nov 2026 change (holdings 26 Nov)", published="26 Nov 2026", source="GPW Benchmark 'Portfele obligacji' communique",
                                                          note="No entries or exits in TBSP (19 bonds), 1-3Y or 1-4Y; OK0129 units up in all three; NZ0332 enters BWZ; units match MoF settlements to 26 Nov "
                                                               "(bonds settled on 27 Nov are not included). The 30 Dec change is announced on 28 Dec (GPWB calendar)."),
          "NBP rates, MPC comments, 2026 MPC schedule": dict(as_of=("2 Dec 2026 decision (hold)" if held else "4 Nov 2026 decision (hold)") + "; comments to " + WIN[R], published="<= " + WIN[R].split('-')[-1],
                                                             source="NBP/MPC; PAP/Bloomberg/press interviews (first dated mention)",
                                                             note="2027 MPC calendar (published in November): first meeting 12-13 Jan 2027."
                                                             + (" November voting record published 17 Dec." if ge(R, '18') else "")),
          "Bank views": dict(as_of=f"to {WIN[R]}", published=f"<= {WIN[R].split('-')[-1]}", source="PKO, Erste, Millennium, ING, Pekao, mBank, Credit Agricole, Citi; PAP", note="Only commentary published by the info cut-off."),
          "CPI, core CPI, GDP, NBP projection": dict(as_of="Nov 2026 CPI " + ("final" if ge(R, '16') else "flash") + ("; core Nov" if ge(R, '17') else "; core Oct")
                                                     + "; Q3 GDP (structure); NBP November projection",
                                                     published="30 Nov (flash CPI, GDP structure)" + (", 15 Dec (final CPI)" if ge(R, '16') else "") + (", 16 Dec (core)" if ge(R, '17') else "")
                                                     + "; NBP November projection (no new projection in December)",
                                                     source="GUS, NBP", note=""),
          "Ratings & 2026 review calendar": dict(as_of=f"to {WIN[R]}", published="agency releases", source="S&P, Fitch, Moody's, Scope, DBRS; MoF; PAP", note=rat),
          "Central banks (ECB, Fed, BoE, CNB, MNB, BNR), peer CPI": dict(as_of=f"decisions and prints published by {WIN[R].split('-')[-1]}", published="release dates",
                                                                         source="ECB, Fed, BoE, CNB, MNB, NBR; Eurostat, BLS, ONS, CZSO, KSH, INS; pricing via CME FedWatch and LSEG as quoted by PAP, Odaily, FT",
                                                                         note="Market pricing quoted with its own date; Trading Economics was unavailable when rebuilt, so where no quantified pricing was captured the table says so."),
          "WZ coupons": dict(note="Applied in the floater engine from the 25 Nov close; no WZ coupon was set in December (the WZ0330/WZ0930 reset falls on 25 Mar 2027)."
                             + (" The 16 Dec switch bought back 19.34bn of WZ1127." if ge(R, '17') else "")),
          "Q1 2026 plan, January supply, prefunding, cash": dict(note="Feb-Mar auction dates not found (gov.pl unavailable). The Q1 2027 plan was not published by the info cut-off"
                                                                + (" (PAP weekly of 21 Dec slots it for 30 Dec)" if ge(R, '22') else "") + "."),
          "NOT used (unavailable point-in-time)": dict(source="EUR/CZK/HUF swap curves, EUR/PLN forward points & basis, Poland Eurobond yields, POLSTR index dates published on or after the report date, "
                                                              "live US/Japan yields of the report morning, Trading Economics pricing")}
    nfa = dict(input=f"New facts {WIN[R]} 2026", as_of=WIN[R], published=WIN[R],
               source="PAP feed (strefainwestorow.pl), MoF (PDFs attached to PAP), NBP, GUS, BGK, GPW Benchmark, Eurostat, BLS, CME FedWatch via PAP, Odaily, ECB/Fed/BoE/CNB/MNB/BoJ, rating agencies, bank research",
               note="Facts placed in the window they were first published; PAP summary times are upper bounds.")
    od = dict(policy={'nbp_reference': 3.75, 'nbp_deposit': 3.25, 'nbp_lombard': 4.25,
                      'last_change': "4 Mar 2026 (-25bp, eff. 5 Mar); held 9 Apr, 6 May, 2 Jun, 8 Jul, 9 Sep, 7 Oct" + (", 4 Nov and 2 Dec" if held else " and 4 Nov"),
                      'next_mpc': "2027-01-12/13" if held else "2026-12-01/02"},
              facts=dict(policy=policy, macro=macro, calendar=calendar, core_policy={'_replace': True, '_value': cp}, core_cpi={'_replace': True, '_value': cc}, core_policy_note=note, core_text=core_text),
              quasi_takeaways=tk, quasi_lede=lede, audit_updates=au, new_facts_audit=nfa)
    adds = ops_add(R)
    if adds:
        od['mof_ops_add'] = adds
    OUT[R] = od
json.dump(OUT, open(SP / 'dec/facts_days.json', 'w'), indent=1, ensure_ascii=False)
print('ok', len(OUT) - 1, 'days + _all')
