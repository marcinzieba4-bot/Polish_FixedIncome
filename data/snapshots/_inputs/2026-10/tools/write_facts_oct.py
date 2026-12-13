"""Per-day point-in-time narrative for the 1-30 Oct 2026 reports -> oct/facts_days.json (merged into the day specs).
Every statement below sits in the window in which it was first published (research/facts_*.json, notes_*.md).
MoF offers are used only from their first dated mention (14 Oct offer: 13 Oct; 22 Oct offer: 20 Oct; 28 Oct offer: 26 Oct). The 2 Oct T-bill
result is quoted in text only (as the 10 Jul T-bills). No WZ reset in October (the May/Nov lines reset on 25 Nov)."""
import copy, json, pathlib, sys
SP = pathlib.Path('/tmp/claude-0/s/473097705938/scratchpad')
REPO = pathlib.Path('/home/user/Polish_FixedIncome')
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from wk_oct import WK_PL, AB, US, EZ, UK, GLOB, CZ  # noqa: E402
F0 = json.load(open(REPO / 'data/snapshots/2026-09-30/facts.json'))
Q0 = json.load(open(REPO / 'data/snapshots/2026-09-30/quasi_inputs.json'))
FX = json.load(open(SP / 'agent_octnov_fix/fixings_oct.json'))['by_date']
CV = {**json.load(open(SP / 'agent_oct_curves1/curves.json')), **json.load(open(SP / 'agent_oct_curves2/curves.json'))}
P1 = json.load(open(SP / 'agent_oct_plfacts1/facts.json'))
P2 = json.load(open(SP / 'agent_oct_plfacts2/facts.json'))
OPS = {o['date']: o for P in (P1, P2) for o in P['mof_ops'] if isinstance(o, dict) and o.get('lines') and o.get('type') == 'sale'}
TB = next(o for o in P1['mof_ops'] if o.get('type') == 'tbill_sale')
RS = ['01', '02', '05', '06', '07', '08', '09', '12', '13', '14', '15', '16', '19', '20', '21', '22', '23', '26', '27', '28', '29', '30']
DAYS = [f'2026-10-{d}' for d in RS]
CUTS = ['2026-09-30'] + DAYS[:-1]
WINS = ['30 Sep', '1 Oct', '2-4 Oct', '5 Oct', '6 Oct', '7 Oct', '8 Oct', '9-11 Oct', '12 Oct', '13 Oct', '14 Oct', '15 Oct', '16-18 Oct', '19 Oct',
        '20 Oct', '21 Oct', '22 Oct', '23-25 Oct', '26 Oct', '27 Oct', '28 Oct', '29 Oct']
CUT, WIN = dict(zip(DAYS, CUTS)), dict(zip(DAYS, WINS))
ge = lambda R, d: R >= '2026-10-' + d
lab = lambda C: f"{int(C[8:])} {'Sep' if C[5:7] == '09' else 'Oct'}"
A = lambda dt_, ty, ti, no='', sd='': dict(date=dt_, type=ty, title=ti, note=no, source_date=sd)


def latest(dct, R):
    k = max([kk for kk in dct if ge(R, kk)], default=None)
    return dct[k] if k else None


def ops_add(R):
    out = []
    for d, need in (('2026-10-14', '15'), ('2026-10-22', '23'), ('2026-10-28', '29')):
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
    ys = ", ".join(f"{s} {ls[s]['avg_yield']:.3f}%" for s in ('OK0129', 'PS0730', 'PS1031', 'DS1034', 'DS0436') if s in ls and ls[s].get('avg_yield') and ls[s].get('sold_mn'))
    nz = " and ".join(f"{s} {ls[s]['sold_mn']/1000:.2f}bn" for s in ('NZ0928', 'NZ0332') if s in ls and ls[s].get('sold_mn'))
    return (f" {int(d[8:])} Oct sale: PLN {o['total_sold_mn']/1000:.2f}bn vs {o['total_demand_mn']/1000:.2f}bn demand (cover {cover(d):.2f})"
            f" plus {o['additional_sale']['total_mn']/1000:.2f}bn; {ys}" + (f"; floaters {nz}" if nz else "") + ".")


TB_TXT = (f" 2 Oct 51-week T-bills: PLN {TB['total_sold_mn']/1000:.1f}bn at {TB['lines'][0]['avg_yield']:.2f}% (demand {TB['total_demand_mn']/1000:.2f}bn)"
          f" plus {TB['additional_sale']['total_mn']/1000:.2f}bn additional (MoF database).")
SOLD = sum(OPS[d]['total_sold_mn'] for d in OPS) / 1000
ADDL = sum(OPS[d]['additional_sale']['total_mn'] for d in OPS) / 1000

REGIME = {'01': "Regime: a global long-end sell-off (UST10 ~5.3%, Bund ~3.6%, gilt ~5.4%) with Brent ~$105 and hikes priced at the ECB, BoE and Fed; ",
          '05': "Regime: the bond rout peaked (UST30 5.67%, gilt 5.5%) before weak US payrolls priced out an October Fed hike; Brent ~$100-105; ",
          '07': "Regime: UST10 at a 2002 high (5.35%) then a pause as ECB hike bets eased; Brent ~$100-105; ",
          '09': "Regime: an Iran strike scare lifted Brent to ~$105 while UST10 held ~5.2-5.3%; ",
          '12': "Regime: relief after the US no-strike pledge pared ECB and Fed hike bets; UST10 ~5.2%, Brent ~$100-106; ",
          '15': "Regime: a hot US CPI (3.7%) lifted October Fed hike odds to ~50% and UST10 to 5.33%; Brent ~$105, TTF at a 2022 high; ",
          '16': "Regime: UST10 eased to ~5.10% after the CPI high on an AI-led equity sell-off; a December Fed hike priced; ",
          '19': "Regime: Brent ~$110 on Hormuz strikes, EA CPI 3.8% and a December ECB hike priced; UST10 ~5.1%; ",
          '20': "Regime: French unrest pushed OAT towards 5% (OAT-Bund >150bp) while Brent held above $109; UST10 ~5.1%; ",
          '23': "Regime: UST10 fell to 5.00% and Bunds to 3.34% on haven flows while Brent rose to ~$113 and OAT topped 5%; ",
          '26': "Regime: Brent at a 2022 high ($116-117) on US strike talk; UST10 ~5.0%, Bund ~3.34%; ",
          '27': "Regime: Brent ~$115 as Iran diplomacy began; UST10 ~5.0%, Bund ~3.37%; holds expected from the Fed and ECB; ",
          '29': "Regime: the Fed held 10-2 without a December signal while the BoC hiked; Brent ~$114, UST10 ~5.0%; ",
          '30': "Regime: the ECB held and kept December open; Brent ~$115, UST10 ~5.0%, Bund ~3.34%; "}

OUT = {}
for R in DAYS:
    d = R[8:]; C = CUT[R]; w = FX[C]['wibor']; v = CV[R]; fra = v['fra']; L = lab(C)
    x = round((w['3m'] - fra['9x12']) * 100 / 5) * 5
    pr = f"roughly {abs(x)}bp of NBP {'cuts' if x > 0 else 'hikes'}" if abs(x) >= 5 else "no net NBP move"
    fra_s = f"FRAs at the {L} close (1x4 {fra['1x4']:.2f}, 3x6 {fra['3x6']:.2f}, 6x9 {fra['6x9']:.2f}, 9x12 {fra['9x12']:.2f} vs WIBOR 3M {w['3m']:.2f}) price {pr} within 12 months."
    held = ge(R, '08')
    # ---------------- policy
    if held:
        V = ["The MPC held at 3.75% on 7 Oct (statement: data-dependent; regulatory energy-price decisions added as a risk; the NBP will 'ensure' inflation at target)"
             + ("; Glapiński (8 Oct): October CPI may return near target on the fuel cuts, no second-round effects so far, no November hike foreseen but the MPC is ready to act if the projection worries." if ge(R, '09') else ".")]
    else:
        V = ["The MPC held at 3.75% on 9 Sep; the 6-7 Oct meeting is expected to hold (decision 7 Oct, Glapiński conference 8 Oct)."]
    V.append(latest({'01': "Kotecki (29 Sep): a hike debate from October, a decision in November at the earliest; the NBP's professional forecasters (30 Sep) see rates stable to end-2027.",
                     '05': "Glapiński (speech published 2 Oct): the NBP will not allow above-target inflation to become entrenched; PKO reads the MPC mood as hawkish.",
                     '12': "Kotecki (9 Oct): a 25bp hike motion in November if the projection does not show CPI near 2.5% at the turn of 2027/28; September minutes: some members flag rising inflation expectations.",
                     '13': "Wnorowski (12 Oct): a November hike is on the table (second-round risk, weak zloty); Kotecki (9 Oct): a hike motion in November if the projection misses the target.",
                     '15': "Masłowska (14 Oct): a hike in 2026, more likely in December, cannot be excluded; Dąbrowski: calm observation to end-2026; Wnorowski (12 Oct) weighs November.",
                     '19': "Dąbrowski (16 Oct): no need to hike on current data, a cut even less likely; Masłowska (14 Oct): a December hike cannot be excluded.",
                     '20': "Tyrowicz (Rzeczpospolita, via PKO 19 Oct): inflation is drifting away from target with rising expectations; Dąbrowski (16 Oct): no need to hike.",
                     '21': "Zarzecki (20 Oct): a November hike is not expected but not excluded (weak zloty); Kotecki (20 Oct): a reaction only if second-round effects threaten core.",
                     '26': "September voting record (23 Oct): the only motion, Tyrowicz's for +100bp, was rejected by all others; Zarzecki (20 Oct): November not expected, not excluded.",
                     '28': "NBP institutional uncertainty: four board appointments await the PM's countersignature and Lipiński's term ends 4 Nov; voting record (23 Oct): a lone 100bp hike motion.",
                     '30': "Citi (29 Oct): 50-75bp of NBP hikes within six months; PKO: the first move a cut; the 3-4 Nov MPC brings the November projection."}, R))
    V.append(("September CPI 4.1% (final, 14 Oct; flash 4.0%)" if ge(R, '15') else "September flash CPI 4.0% (30 Sep; 4.1% expected, fuels +36% y/y)")
             + ("; core 3.1% (15 Oct)" if ge(R, '16') else "; core 3.3% in August") + ("; October flash CPI (30 Oct) is seen at ~3.7-3.9% with the fuel cuts" if ge(R, '27') else "") + ".")
    V.append(latest({'01': "The windfall tax awaits the President's signature; a renewed fuel package (CPN) depends on it.",
                     '02': "The President signed the windfall-tax law (1 Oct), opening the way for a renewed fuel package.",
                     '05': "The fuel package (CPN) is back: fuel VAT 8%, lower excise to end-2026 and daily maximum prices; banks see CPI 0.6-0.8pp lower.",
                     '14': "The fuel package runs to end-2026; its extension will be decided in December (Domański, 13 Oct)."}, R))
    pricing = fra_s + " " + " ".join(V)
    risk = latest({'01': "September flash CPI 4.0% with FRAs pricing large hikes; risks: the 7 Oct MPC, oil and the Gulf, US yields near 5% and October supply (three sales, PLN 22-38bn).",
                   '05': "The fuel package lowers the CPI path and hike pricing cooled; risks: the 7 Oct MPC, oil above $100, US yields near 5% and three October sales.",
                   '09': "The MPC held and Glapiński played down a November hike; risks: oil, the zloty near 4.38-4.39, the 14 Oct sale and the November projection.",
                   '13': "The zloty is near a two-year low and Wnorowski weighs a November hike; risks: final CPI and the 14 Oct sale, oil and US yields, the November projection.",
                   '15': "Strong demand at the 14 Oct sale (cover 1.69) and 2026 needs fully financed; risks: core CPI, oil and the Gulf, French debt, the 22 and 28 Oct sales and the November projection.",
                   '21': "Hot industry and PPI vs softer wages and construction while FRAs still price large hikes; risks: the 22 Oct sale (PLN 8-14bn), oil above $110 and French spreads.",
                   '23': "The 22 Oct sale had the weakest cover of the month (1.29); risks: oil at 2022 highs, OAT above 5%, NBP institutional noise, the 28 Oct sale and the November projection.",
                   '28': "The zloty is above 4.40/EUR on NBP institutional uncertainty; risks: the 28 Oct sale, the Fed (28 Oct) and ECB (29 Oct), October flash CPI (30 Oct) and the 3-4 Nov MPC with the projection.",
                   '29': "The 28 Oct sale met solid demand (cover 1.54); risks: the Fed and ECB, October flash CPI (30 Oct, ~3.7%), the 3-4 Nov MPC and projection, S&P (6 Nov).",
                   '30': "Yields eased after the Fed held without a December signal; risks: October flash CPI (30 Oct, ~3.7%), the 3-4 Nov MPC and projection, S&P (6 Nov), oil ~$115."}, R)
    nxt = "MPC next: 3-4 Nov" if held else "MPC next: 6-7 Oct"
    policy = dict(nbp_reference=3.75, next_mpc_label=nxt, pricing_text=pricing, risk_text=risk)
    # ---------------- macro
    cpi = dict(v=4.1 if ge(R, '15') else 4.0, m=("Sep (GUS final, 14 Oct; +0.7% m/m)" if ge(R, '15') else "Sep flash (GUS, 30 Sep; 4.1% expected)") + ("; core 3.1%" if ge(R, '16') else "; core 3.3% (Aug)"))
    proj = ("NBP July projection (8-10 Jul): central paths CPI 2.9% / 2.7% / 2.2% (2026-28), core 3.0% / 3.0% / 2.4%, GDP 3.7% / 2.8% / 3.0%"
            + "; NBP professional forecasters (30 Sep): CPI 3.1% / 3.2% / 2.7%, rates stable to end-2027"
            + ("; IMF (13 Oct): GDP 3.4% / 2.5% (2026-27), CPI 3.2% / 2.8%" if ge(R, '14') else "")
            + ("; GUS (16 Oct): Q2 GDP revised to 4.1% y/y" if ge(R, '19') else "") + ". The November projection (MPC 3-4 Nov) is the next marker.")
    fiscal = (("2025 general-government deficit 7.2% of GDP (EDP, 21 Oct)" if ge(R, '22') else "2025 general-government deficit 7.3% of GDP, debt 59.7%")
              + "; 2026 deficit cap PLN 271.7bn"
              + ("; budget deficit after September PLN 172.2bn (63.4% of the limit, 15 Oct)" if ge(R, '16') else "; budget deficit after August ~PLN 151bn (55.6% of the limit)")
              + "; final 2027 draft (29 Sep): central deficit PLN 281.2bn, GG debt 69.3% of GDP in 2027 and 76.6% in 2030"
              + ("; Fitch (12 Oct): GG deficit 7.3% in 2026 and 7.1% in 2027" if ge(R, '13') else "")
              + ("; EDP notification (21 Oct): 2026 GG deficit ~7.1% of GDP, Q2 debt 64.5%" if ge(R, '22') else "")
              + (latest({'23': "; the Sejm passed the PIT reform but dropped the CIT hike (22 Oct)", '27': "; a Senate committee restored the CIT hike (26 Oct)",
                         '28': "; the Senate restored the CIT hike (27 Oct)"}, R) or "")
              + ("; the fuel package (~PLN 5.2bn) is funded by the windfall tax." if ge(R, '05') else "; the windfall tax awaits the President's signature." if not ge(R, '02') else "; the President signed the windfall tax (1 Oct)."))
    fin = "2026 borrowing needs fully financed (MoF, 14 Oct)" if ge(R, '15') else "2026 borrowing needs ~94% financed (Drop, 30 Sep)"
    acc = "budget accounts PLN 169.7bn at end-September (MoF, 8 Oct)" if ge(R, '09') else "budget accounts ~PLN 170bn expected at end-September (Drop, 30 Sep)"
    rat = latest({'01': "Moody's A3 stable (cut 18 Sep); Fitch A- negative (21 Aug); S&P A- stable - next review 6 Nov.",
                  '13': "Fitch (12 Oct) raised its GG deficit forecasts to 7.3%/7.1% (2026/27), rating A- negative; Moody's A3 stable (18 Sep); S&P A- stable - next review 6 Nov."}, R)
    frisk = (f"{fin}; {acc}" + (TB_TXT.replace(" 2 Oct", "; 2 Oct").rstrip('.') if ge(R, '05') else "")
             + ("; 2027 prefinancing started (~3%, MoF 23 Oct)" if ge(R, '26') else "") + ". " + rat)
    base = (("The NBP held at 3.75% on 7 Oct" if held else "The NBP held at 3.75% on 9 Sep (next decision 7 Oct)") + "; September CPI " + ("4.1%" if ge(R, '15') else "4.0% (flash)")
            + " y/y; Q2 GDP " + ("4.1% (revised)" if ge(R, '19') else "3.9%") + " y/y. Ratings: Moody's A3 stable, Fitch A- negative, S&P A- stable.")
    macro = dict(cpi=cpi, projection_text=proj, fiscal_text=fiscal, fiscal_risk_text=frisk, backdrop_text=base + " " + WK_PL[d] + " Abroad: " + AB[d])
    # ---------------- calendar
    plan = ("MoF October plan (30 Sep): sale auctions on 14, 22 and 28 Oct (PLN 7-12bn, 8-14bn and 7-12bn; OK0129, PS1031, the new NZ0332 floater, DS0436 and possibly others), "
            "no switch; 51-week T-bills on 2 Oct (PLN 2-4bn). Q4 plan: 6-7 sales for PLN 60-90bn and 1-2 switches.")
    if ge(R, '05'):
        plan += TB_TXT
    if R == '2026-10-14':
        plan += " 14 Oct offer (13 Oct): PLN 8-12bn."
    if ge(R, '15'):
        plan += sale_txt('2026-10-14')
    if R in ('2026-10-21', '2026-10-22'):
        plan += " 22 Oct offer (20 Oct): PLN 8-14bn in NZ0928, OK0129, PS1031, NZ0332, DS1034 and DS0436."
    if ge(R, '23'):
        plan += sale_txt('2026-10-22') + " The 22 Oct sale settles on 26 Oct with the PS1026 redemption."
    if R in ('2026-10-27', '2026-10-28'):
        plan += " 28 Oct offer (26 Oct): PLN 8-12bn in NZ0928, OK0129, PS0730, PS1031, NZ0332 and DS0436."
    if ge(R, '29'):
        plan += sale_txt('2026-10-28')
    plan += latest({'01': " BGK: FPC tenders per its Q4 plan.",
                    '14': " BGK FPC switch on 15 Oct (sells FPC0229/0231/0931/0235, buys back FPC0427).",
                    '16': " BGK FPC switch (15 Oct): PLN 1.56bn sold, FPC0427 1.60bn bought back.",
                    '30': " BGK: FPC switch 15 Oct (PLN 1.56bn sold, 1.60bn of FPC0427 bought back); FPC sale 29 Oct PLN 2.94bn plus 0.39bn additional."}, R)
    if ge(R, '29'):
        plan += " GPWB change of 30 Oct (28 Oct): PS0527 leaves TBSP; DS1029 enters GPWB 1-3Y and DS1030 GPWB 1-4Y. The November plan is due 30 Oct."
    left = [s for s, need in (('2 Oct (T-bills)', '02'), ('14 Oct', '14'), ('22 Oct', '22'), ('28 Oct', '28')) if not ge(R, need) or R == f'2026-10-{need}']
    timing = ("The Aug 2025-Feb 2026 pattern (auction-day close the cheapest point of the week) comes from a rally regime; March's sell-off broke it and April's auction days cheapened on average. "
              + (f"Remaining October operations: {', '.join(left)}. " if left else
                 f"October supply is done (PLN {SOLD:.1f}bn sold in three sales plus {ADDL:.2f}bn additional, and PLN 3.0bn of T-bills); the November plan is due 30 Oct. ")
              + ("MPC 6-7 Oct: a hold is expected." if not held else
                 ("Next MPC 3-4 Nov with the November projection: a hold is the consensus while members debate a hike." if ge(R, '13') else "Next MPC 3-4 Nov with the November projection.")))
    if ge(R, '15'):
        timing += " Covers: 1.69 (14 Oct)" + (", 1.29 (22 Oct)" if ge(R, '23') else "") + (", 1.54 (28 Oct)" if ge(R, '29') else "") + " vs 1.60 and 1.88 in September."
    ev = []
    if not held:
        ev.append(A('2026-10-07', 'MPC', 'MPC decision (6-7 Oct)', 'Hold expected.', 'NBP calendar'))
    ev += [A('2026-10-02', 'Auction', 'MoF 51-week T-bill tender', 'PLN 2-4bn (plan).', 'MoF October plan, 30 Sep'),
           A('2026-10-08', 'MPC', 'Glapiński press conference', '15:00.' if ge(R, '06') else '', 'NBP, 5 Oct' if ge(R, '06') else 'NBP'),
           A('2026-10-14', 'Auction', 'MoF sale auction PLN ' + ('8-12bn' if ge(R, '14') else '7-12bn'), 'OK0129, PS1031, NZ0332 (new), DS0436 (plan).',
             'PKO, 13 Oct' if ge(R, '14') else 'MoF October plan, 30 Sep'),
           A('2026-10-14', 'Data', 'GUS final September CPI; NBP August current account', '', 'GUS/NBP calendars'),
           A('2026-10-15', 'Data', 'NBP core inflation (September)', '', 'NBP calendar'),
           A('2026-10-20', 'Data', 'GUS September wages, industry, PPI, construction', '', 'GUS calendar'),
           A('2026-10-20', 'CB', 'MNB decision', '', 'MNB calendar'),
           A('2026-10-22', 'Auction', 'MoF sale auction PLN 8-14bn', 'NZ0928, OK0129, PS1031, NZ0332, DS1034, DS0436.' if ge(R, '21') else 'OK0129, PS1031, NZ0332, DS0436 (plan).',
             'MoF offer, 20 Oct' if ge(R, '21') else 'MoF October plan, 30 Sep'),
           A('2026-10-22', 'Data', 'GUS September retail sales; NBP M3', '', 'GUS/NBP calendars'),
           A('2026-10-26', 'Cash flow', 'PS1026 redemption', 'Matures Sun 25 Oct, paid 26 Oct.', 'bond terms'),
           A('2026-10-28', 'Auction', 'MoF sale auction PLN ' + ('8-12bn' if ge(R, '27') else '7-12bn'),
             'NZ0928, OK0129, PS0730, PS1031, NZ0332, DS0436.' if ge(R, '27') else 'OK0129, PS1031, NZ0332, DS0436 (plan).', 'MoF offer, 26 Oct' if ge(R, '27') else 'MoF October plan, 30 Sep'),
           A('2026-10-28', 'CB', 'FOMC decision (27-28 Oct)', '', 'Fed calendar'),
           A('2026-10-29', 'CB', 'ECB decision', '', 'ECB calendar'),
           A('2026-10-30', 'Index', 'GPWB/TBSP periodic portfolio change', 'Communique (28 Oct): PS0527 leaves TBSP; DS1029 enters 1-3Y, DS1030 enters 1-4Y.' if ge(R, '29') else 'Maturity-window changes (see Index section).',
             'GPW Benchmark' + (', 28 Oct' if ge(R, '29') else ' rules')),
           A('2026-10-30', 'Data', 'GUS October flash CPI', '~3.7-3.9% expected.' if ge(R, '27') else '', 'GUS calendar'),
           A('2026-11-04', 'MPC', 'MPC decision (3-4 Nov) with the November projection', '', 'NBP calendar'),
           A('2026-11-05', 'CB', 'BoE decision', 'A hike is priced.' if ge(R, '19') else '', 'BoE calendar'),
           A('2026-11-06', 'Rating', "S&P review of Poland (A-, stable)", 'After the close.', 'MoF rating calendar')]
    if ge(R, '14') and not ge(R, '16'):
        ev.append(A('2026-10-15', 'Auction', 'BGK FPC switch', 'Sells FPC0229/0231/0931/0235, buys back FPC0427.', 'BGK, 13 Oct'))
    if ge(R, '30'):
        ev.append(A('2026-10-29', 'Auction', 'BGK FPC sale', 'PLN 2.94bn plus 0.39bn additional.', 'BGK, 29 Oct'))
    ev = sorted(ev, key=lambda e: (e['date'], e['type']))
    calendar = dict(plan_text=plan, timing_text=timing, events=ev)
    # ---------------- core: central banks, CPI
    cp = copy.deepcopy(F0['core_policy'])
    cp['Poland'].update(pricing=f"FRAs ~{abs(x)}bp of {'cuts' if x > 0 else 'hikes'} within 12M ({L} close)" if abs(x) >= 5 else f"FRAs: no net move within 12M ({L} close)")
    if held:
        cp['Poland'].update(last="held 7 Oct 2026 (3.75%)", next="3-4 Nov 2026", tone="wait",
                            stance=latest({'08': "On hold; energy-price risk added", '09': "On hold; no November hike foreseen (Glapiński)",
                                           '13': "On hold; November hike debated (Kotecki, Wnorowski)", '19': "On hold; projection-dependent",
                                           '26': "On hold; a lone +100bp motion in September"}, R))
    else:
        cp['Poland'].update(last="held 9 Sep 2026 (3.75%)", next="6-7 Oct 2026", stance="On hold; an October hold expected", tone="wait")
    if ge(R, '30'):
        cp['Euro area'].update(rate=2.5, rate_disp="2.50", last="held 29 Oct (2.50%, unanimous; a hike discussed)", next="Dec 2026", stance="On hold; a December hike in play", tone="wait", pricing=EZ[d])
    else:
        cp['Euro area'].update(rate=2.5, rate_disp="2.50", last="hiked 10 Sep (+25bp to 2.50%)", next="29 Oct 2026", stance="Hiking; meeting-by-meeting", tone="avoid", pricing=EZ[d])
    if ge(R, '29'):
        cp['United States'].update(rate=3.875, rate_disp="3.75-4.00", last="held 28 Oct (10-2; Cook, Hammack for +25bp)", next="Dec 2026", stance="On hold; a December hike priced", tone="wait", pricing=US[d])
    else:
        cp['United States'].update(rate=3.875, rate_disp="3.75-4.00", last="hiked 16 Sep (+25bp, 12-0); dots: one more in 2026", next="27-28 Oct 2026", stance="Hiking", tone="avoid", pricing=US[d])
    cp['United Kingdom'].update(last="held 17 Sep (6-3; Greene, Mann, Pill for +25bp)", next="5 Nov 2026", stance="On hold; a November hike priced", tone="wait", pricing=UK[d])
    cp['Czechia'].update(rate=3.75, rate_disp="3.75", last="held 17 Sep (3.75%, unanimous)", next="Nov 2026", stance="On hold; a November hike possible", tone="wait", pricing="no pricing found")
    if ge(R, '21'):
        cp['Hungary'].update(rate=5.5, rate_disp="5.50", last="held 20 Oct (5.50%)", next="Nov 2026", stance="On hold after four cuts", tone="wait", pricing="BUBOR below the base rate")
    else:
        cp['Hungary'].update(rate=5.5, rate_disp="5.50", last="held 22 Sep (5.50%); target 2.5% from 2028", next="20 Oct 2026", stance="On hold after four cuts", tone="wait", pricing="BUBOR below the base rate")
    cp['Romania'].update(last="held 8 Oct (6.50%)" if ge(R, '09') else "held 10 Aug (6.50%)", next="Nov 2026" if ge(R, '09') else "8 Oct 2026", pricing="not found")
    cc = copy.deepcopy(F0['core_cpi'])
    cc['Poland'] = dict(v=4.1 if ge(R, '15') else 4.0, m="Sep" + ("" if ge(R, '15') else " flash"))
    cc['Euro area'] = dict(v=3.8, m="Sep (core 2.5)") if ge(R, '19') else (dict(v=3.8, m="Sep flash (core 2.5)") if ge(R, '05') else dict(v=3.2, m="Aug (core 2.4)"))
    cc['United States'] = dict(v=3.7, m="Sep (core 2.6)") if ge(R, '15') else dict(v=3.4, m="Aug (core 2.4)")
    cc['United Kingdom'] = dict(v=3.5, m="Sep (core 2.8)") if ge(R, '22') else dict(v=3.1, m="Aug (core 2.6)")
    cc['Czechia'] = latest(CZ, R)
    cc['Hungary'] = dict(v=1.6, m="Sep") if ge(R, '08') else dict(v=1.3, m="Aug")
    cc['Romania'] = dict(v=6.6, m="Sep") if ge(R, '14') else dict(v=6.2, m="Aug")
    note = (F0['core_policy_note'].split(' Later releases')[0] + " Later releases used where published by the info cut-off (GUS, Eurostat, BLS, ONS, CZSO, KSH, INS; FOMC "
            + ("28 Oct" if ge(R, '29') else "16 Sep") + ", ECB " + ("29 Oct" if ge(R, '30') else "10 Sep") + ", BoE 17 Sep, CNB 17 Sep, NBR " + ("8 Oct" if ge(R, '09') else "10 Aug")
            + ", MNB " + ("20 Oct" if ge(R, '21') else "22 Sep") + ").")
    good = v.get('cds5y') and v.get('pl_bund_10y')
    spr = (f" Poland's 5Y CDS was {v['cds5y']}bp and the 10Y spread to Bunds {v['pl_bund_10y']}bp on benchmark bonds (Erste, {L} close)." if good else "")
    regime = latest(REGIME, R)
    regime += (f"the NBP {'held at 3.75% on 7 Oct' if held else 'is at 3.75% (decision 7 Oct)'} while FRAs price {pr}; the ECB " + ("held at 2.50% on 29 Oct" if ge(R, '30') else "is at 2.50%")
               + ", the Fed " + ("held at 3.75-4.00% on 28 Oct (10-2)" if ge(R, '29') else "is at 3.75-4.00% after the September hike") + ", the BoE is at 3.75% with a 5 Nov hike priced"
               + ", the CNB is at 3.75% and the MNB " + ("held at 5.50% on 20 Oct." if ge(R, '21') else "is at 5.50%."))
    core_text = regime + spr + " " + GLOB[d]
    tk = list(Q0['takeaways_html'])
    tk[2] = latest({'01': "<b>Supply:</b> BGK sold PLN 1.46bn of FPC on 24 Sep (demand 1.85bn), after 1.23bn plus 0.18bn on 10 Sep and USD 2.5bn abroad (1 Sep).",
                    '14': "<b>Supply:</b> BGK switch on 15 Oct: sells FPC0229/0231/0931/0235, buys back FPC0427 (its second FPC switch).",
                    '16': "<b>Supply:</b> BGK switch (15 Oct): PLN 1.56bn of FPC0229/0231/0931/0235 sold, 1.60bn of FPC0427 bought back.",
                    '30': "<b>Supply:</b> BGK sold PLN 2.94bn of FPC on 29 Oct (demand 3.21bn) plus 0.39bn additional, after the 15 Oct switch (1.56bn sold, 1.60bn of FPC0427 bought back)."}, R)
    mof_asof = latest({'01': "23 Sep 2026 sale", '15': "14 Oct 2026 sale", '23': "22 Oct 2026 sale", '29': "28 Oct 2026 sale"}, R)
    au = {"MoF auctions & switch results": dict(as_of=mof_asof, published="auction days", source="MoF wholesale-bond database (rows whose same-day release PAP confirms); MoF/PAP communiques",
                                                note="October plan (30 Sep): three sales, no switch, 51-week T-bills on 2 Oct (quoted in text only). MoF offers are used only from their first dated mention."),
          "Index portfolios (GPWB 1-3Y, 1-4Y, TBSP)": dict(as_of="30 Sep 2026 change (holdings 28 Sep)", published="28 Sep 2026", source="GPW Benchmark 'Portfele obligacji' communique",
                                                          note="PS1031 enters TBSP (also B3Y, B5Y); no other entries or exits; units match MoF settlements to 28 Sep."
                                                          + (" The 30 Oct communique (28 Oct: PS0527 leaves TBSP) is quoted in text only." if ge(R, '29') else "")),
          "NBP rates, MPC comments, 2026 MPC schedule": dict(as_of=("7 Oct 2026 decision (hold)" if held else "9 Sep 2026 decision (hold)") + "; comments to " + WIN[R], published="<= " + WIN[R].split('-')[-1],
                                                             source="NBP/MPC; PAP/Bloomberg/press interviews (first dated mention)", note=""),
          "Bank views": dict(as_of=f"to {WIN[R]}", published=f"<= {WIN[R].split('-')[-1]}", source="PKO, Erste, Millennium, ING, Pekao, mBank, Citi; PAP", note="Only commentary published by the info cut-off."),
          "CPI, core CPI, GDP, NBP projection": dict(as_of="Sep 2026 CPI " + ("final" if ge(R, '15') else "flash") + ("; core Sep" if ge(R, '16') else "; core Aug")
                                                     + ("; Q2 GDP (revised 4.1%)" if ge(R, '19') else "; Q2 GDP (3.9%)") + "; NBP July projection",
                                                     published="30 Sep (flash)" + (", 14 Oct (final)" if ge(R, '15') else "") + (", 15 Oct (core)" if ge(R, '16') else "") + (", 16 Oct (GDP)" if ge(R, '19') else ""),
                                                     source="GUS, NBP", note=""),
          "Ratings & 2026 review calendar": dict(as_of=f"to {WIN[R]}", published="agency releases", source="S&P, Fitch, Moody's, Scope, DBRS; MoF; PAP", note=rat),
          "Central banks (ECB, Fed, BoE, CNB, MNB, BNR), peer CPI": dict(as_of=f"decisions and prints published by {WIN[R].split('-')[-1]}", published="release dates",
                                                                         source="ECB, Fed, BoE, CNB, MNB, NBR; Eurostat, BLS, ONS, CZSO, KSH, INS; pricing via CME FedWatch, PAP/LSEG, Trading Economics",
                                                                         note="Market pricing quoted with its own date.")}
    nfa = dict(input=f"New facts {WIN[R]} 2026", as_of=WIN[R], published=WIN[R],
               source="PAP feed (strefainwestorow.pl), MoF, NBP, GUS, BGK, GPW Benchmark, Eurostat, BLS, CME FedWatch, Trading Economics, Odaily, ECB/Fed/BoE/CNB/MNB/NBR, rating agencies, bank research",
               note="Facts placed in the window they were first published; PAP summary times are upper bounds.")
    od = dict(policy={'nbp_reference': 3.75, 'nbp_deposit': 3.25, 'nbp_lombard': 4.25, 'last_change': "4 Mar 2026 (-25bp, eff. 5 Mar); held 9 Apr, 6 May, 2 Jun, 8 Jul, 9 Sep" + (" and 7 Oct" if held else ""),
                      'next_mpc': "2026-11-03/04" if held else "2026-10-06/07"},
              facts=dict(policy=policy, macro=macro, calendar=calendar, core_policy={'_replace': True, '_value': cp}, core_cpi={'_replace': True, '_value': cc}, core_policy_note=note, core_text=core_text),
              quasi_takeaways=tk, audit_updates=au, new_facts_audit=nfa)
    adds = ops_add(R)
    if adds:
        od['mof_ops_add'] = adds
    OUT[R] = od
json.dump(OUT, open(SP / 'oct/facts_days.json', 'w'), indent=1, ensure_ascii=False)
print('ok', len(OUT))
