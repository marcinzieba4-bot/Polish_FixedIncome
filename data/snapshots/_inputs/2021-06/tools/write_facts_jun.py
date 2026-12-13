"""Per-day point-in-time narrative for the 31 May (entry) - 30 Jun 2021 reports -> SP/jun/facts_days.json (merged into the day specs
by build_specs_jun.py; the entry R 2021-05-31 block becomes the seed's base.facts).
Every statement sits in the window in which it was first published (research/facts_poland_1/2.json, facts_global.json, notes_*.md).
MoF: June plan 31 May (R 1 Jun); 11 Jun switch offer first dated 9 Jun (R 10 Jun), result 11 Jun 13:41 ISBnews (R 14 Jun);
24 Jun switch offer PAP 22 Jun 15:03 (R 23 Jun), result ISBnews 24 Jun 12:17 (R 25 Jun); 18 Jun non-market OP0423 issue for CPK
(MoF database row 'OB' booked as OK0423; R 21 Jun). Q3/July plans were published 30 Jun: outside every June window.
WZ: no reset in June (May/Nov lines 0.25% from 25 May; Jan/Jul lines reset 25 Jul)."""
import copy
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common_jun import SP, MASTER, RES, ALL, CUT, INFO, WIN, dmy, load  # noqa: E402

FX = load(RES / 'fixings.json')['by_date']
CV = load(RES / 'curves_irs.json')
P1 = load(RES / 'facts_poland_1.json')
P2 = load(RES / 'facts_poland_2.json')
G = load(RES / 'facts_global.json')
DIG = {**P1['digest'], **P2['digest']}
MOF = load(MASTER / 'mof_operations_master.json')
RS = [r for r, c, i, w in ALL]


def ge(R, d):
    """R on or after 2021-MM-DD given as 'MM-DD'."""
    return R >= '2021-' + d


def latest(dct, R):
    k = max([kk for kk in dct if ge(R, kk)], default=None)
    return dct[k] if k else None


def ev(d, ty, ti, no='', sd=''):
    return dict(date=d, type=ty, title=ti, note=no, source_date=sd)


def strip_prefix(t):
    # digests start with 'DD Mon: ' or 'DD-DD Mon: ' (window label)
    i = t.find(': ')
    return t[i + 2:] if 0 < i < 40 else t


# ---------------------------------------------------------------- MoF operations (master rows, placed by first dated mention)
def ops(date, op_types):
    return [copy.deepcopy({k: v for k, v in r.items() if k not in ('published', 'published_basis')}) for r in MOF if r['date'] == date and r['op'] in op_types]


def ops_add(R):
    out = []
    if ge(R, '06-14'):
        out += ops('2021-06-11', ('AZ', 'ZG'))
    if ge(R, '06-21'):
        out += ops('2021-06-18', ('OB',))
    if ge(R, '06-25'):
        out += ops('2021-06-24', ('AZ', 'ZG'))
    return out


def sw_tot(date):
    s = [r for r in MOF if r['date'] == date and r['type'] == 'S' and r['op'] == 'AZ'][0]
    o = [r for r in MOF if r['date'] == date and r['type'] == 'O' and r['op'] == 'AZ'][0]
    sold = sum(l['sold'] for l in s['lines']); dem = sum(l['demand'] or 0 for l in s['lines']); bb = -sum(l['sold'] for l in o['lines'])
    y = {l['series']: l['avg_yld'] for l in s['lines']}
    return sold / 1000, dem / 1000, bb / 1000, y, {l['series']: l['sold'] / 1000 for l in s['lines']}, {l['series']: -l['sold'] / 1000 for l in o['lines']}


S11 = sw_tot('2021-06-11')
S24 = sw_tot('2021-06-24')
SW11 = (f"11 Jun switch: PLN {S11[0]:.2f}bn sold (demand {S11[1]:.2f}bn) - PS1026 {S11[4]['PS1026']:.2f}bn at {S11[3]['PS1026']:.3f}%, WZ1131 {S11[4]['WZ1131']:.2f}bn, "
        f"WZ1126 {S11[4]['WZ1126']:.2f}bn, debut DS0432 {S11[4]['DS0432']:.2f}bn at {S11[3]['DS0432']:.2f}%, OK0423 {S11[4]['OK0423']:.2f}bn at {S11[3]['OK0423']:.3f}% - "
        f"vs {S11[2]:.2f}bn bought back (PS0721 {S11[5]['PS0721']:.2f}bn, PS0422 {S11[5]['PS0422']:.2f}bn, DS1021 {S11[5]['DS1021']:.2f}bn), net +{S11[0] - S11[2]:.2f}bn.")
SW24 = (f"24 Jun switch: PLN {S24[0]:.2f}bn sold (demand {S24[1]:.2f}bn) - PS1026 {S24[4]['PS1026']:.2f}bn at {S24[3]['PS1026']:.3f}%, OK0423 at {S24[3]['OK0423']:.3f}%, "
        f"DS0432 at {S24[3]['DS0432']:.3f}%, WZ1126/WZ1131 {S24[4]['WZ1126'] + S24[4]['WZ1131']:.2f}bn - vs {S24[2]:.2f}bn bought back, net +{S24[0] - S24[2]:.2f}bn; "
        f"MoF: ~75% of 2021 needs financed.")

# ---------------------------------------------------------------- NBP / MPC state
MPC_STATE = {
    '05-31': ("The MPC held at 0.10% on 5 May; the statement dropped the line that policy 'stabilises inflation at target in the medium term'. "
              "Glapinski (7 May): stable rates most likely to the end of this MPC's term (early 2022), hikes around mid-2022 'or a quarter earlier' and only after QE ends. "
              "Hardt, Gatnar and Zyzynski have floated a 10-15bp 'signalling' hike; Lon, Kropiwnicki, Kochalski and Ancyparowicz see no hikes this term. "
              "The 26 May NBP outright buy took only PLN 2.03bn of BGK bonds and no POLGBs (Pekao: intentions unclear)."),
    '06-01': ("The MPC held at 0.10% on 5 May (statement dropped 'stabilises inflation at target'); Glapinski (7 May): hikes around mid-2022 at the earliest, only after QE ends. "
              "The NBP plans a single outright buy in June (16 Jun) after two a month in April-May; the 26 May buy took only BGK bonds. "
              "Hardt (Do Rzeczy): a symbolic 15bp hike soon; Lon: no hikes this term; Sura: end QE first."),
    '06-02': ("The MPC held at 0.10% on 5 May; Glapinski (7 May): hikes around mid-2022 at the earliest, after QE ends. May flash CPI 4.8% (highest since 2011) and PMI 57.2 "
              "fuel hike bets; Hardt: a 15bp signalling hike worth considering in June. The NBP plans one outright buy in June (16 Jun)."),
    '06-04': ("The MPC decides on 9 Jun (hold expected); ING: most members may favour at least a signalling hike; 2Y POLGB at a one-year high on hike bets. "
              "Glapinski (7 May): hikes around mid-2022, after QE ends. May flash CPI 4.8%."),
    '06-08': ("The MPC decides on 9 Jun: a hold is expected; Pekao/Credit Agricole see a hike or a reserve-ratio reversal possible. "
              "PAP tally: Hardt and Gatnar hawkish; Lon, Kropiwnicki, Kochalski dovish; Ancyparowicz waits for the July projection. May flash CPI 4.8%."),
    '06-10': ("The MPC held at 0.10% on 9 Jun and restored 'policy stabilises inflation at target in the medium term', kept QE and FX-intervention language - "
              "read as dovish (PKO: the road to hikes is long). Glapinski speaks on Fri 11 Jun. May flash CPI 4.8%."),
    '06-14': ("The MPC held at 0.10% on 9 Jun. Glapinski (11 Jun): 'much too early' to normalise; a signalling hike rejected; QE continues in full; any future hikes would "
              "come as a cycle, with QE suspended first; the July projection is key. May minutes: the majority wants a durable recovery and demand inflation before hikes."),
    '06-15': ("The MPC held at 0.10% on 9 Jun; Glapinski (11 Jun): 'much too early' to normalise, QE ends before any hike. Doves dominate: Ancyparowicz - hike talk "
              "'completely unjustified'; Lon - wait even to November; Kropiwnicki - hikes only once GDP is back at 2019 levels."),
    '06-16': ("The MPC held at 0.10% on 9 Jun; Glapinski (11 Jun): 'much too early' to normalise. Final May CPI 4.7%; Hardt wants a 15bp signalling hike now, "
              "Gatnar sees June CPI near 5%; the doves (Ancyparowicz, Lon, Kropiwnicki) want to wait for the July projection or longer."),
    '06-17': ("The MPC held at 0.10% on 9 Jun; Glapinski (11 Jun): too early to normalise. The 16 Jun NBP outright buy took only PLN 2.03bn of 5.64bn offered "
              "(limit 10bn) - a 'silent taper' (Pekao, mBank). Core CPI 4.0% (May). Hardt and Gatnar hawkish; most members wait for the July projection."),
    '06-18': ("The MPC held at 0.10% on 9 Jun; the 16 Jun NBP buy (2.03bn of 5.64bn offered) reads as a quiet taper. May votes: the reserve-ratio hike was again backed only "
              "by Gatnar, Hardt and Zubelewicz. Kropiwnicki and Zyzynski: recovery first. Core CPI 4.0%."),
    '06-22': ("The MPC held at 0.10% on 9 Jun; Glapinski: too early to normalise, QE ends first. Lon: inflation eases early in H2; Kochalski: QE cuts come first. "
              "PPI 6.5% and industry +29.8% beat forecasts; the 16 Jun NBP buy was small (2.03bn)."),
    '06-23': ("The MPC held at 0.10% on 9 Jun; Sura: a July hike premature, the November projection is key. Glapinski (11 Jun): too early to normalise. "
              "Retail sales +13.9% and construction +4.7% beat forecasts; the MNB hiked 30bp on 22 Jun."),
    '06-24': ("Glapinski (23 Jun): 'not yet the moment' to react, inflation is supply-driven; Zyzynski backs 'wait and see'. The CNB hiked 25bp on 23 Jun, the MNB 30bp on 22 Jun. "
              "The MPC held at 0.10% on 9 Jun; next decision 8 Jul with the July projection."),
    '06-25': ("Glapinski (24 Jun): the NBP will hike if demand pushes medium-term CPI above target, but QE ends first and talk of change is premature. "
              "The CNB and MNB hiked; the MPC holds at 0.10% to 8 Jul (projection)."),
    '06-28': ("Glapinski (L'Opinion): exit from unconventional policy must be gradual; the NBP will not let abrupt FX or yield moves hurt growth. Gatnar: a 15bp hike "
              "would signal gentle normalisation. The MPC decides on 8 Jul with the July projection."),
    '06-29': ("Glapinski: QE ends before hikes, exit gradual; Lon (28 Jun): hikes would now be dangerous; S&P sees first NBP hikes in mid-2022. "
              "The MPC decides on 8 Jul with the July projection."),
    '06-30': ("The MPC decides on 8 Jul with the July projection; Glapinski: QE ends before hikes, exit gradual. Millennium: a hike possible in Q4 2021; Pengab bankers expect "
              "6.06% CPI by December; consumer inflation expectations rose to 54.4. June flash CPI due 30 Jun (PAP median 4.6%)."),
}
RISK = {
    '05-31': "POLGBs sold off after the 26 May NBP buy skipped Treasuries (10Y ~1.9%, near 2%); risks: May flash CPI (1 Jun, ~4.8%), the June supply plan (31 May), the 9 Jun MPC and a hawkish shift in NBP QE.",
    '06-01': "June supply is light (two switches, no sale); risks: May flash CPI and PMI (1 Jun), the single June NBP buy (16 Jun), the 9 Jun MPC.",
    '06-02': "CPI 4.8% and a record PMI lift hike bets at the front end; risks: the 9 Jun MPC statement, US payrolls (4 Jun), the 11 Jun switch.",
    '06-04': "The 2Y yield is at a one-year high on hike bets; risks: US payrolls (4 Jun), the 9 Jun MPC, the 11 Jun switch.",
    '06-07': "POLGBs stable before the MPC; risks: a hawkish 9 Jun statement (BNP: 10Y could test 2%), US CPI (10 Jun), the 11 Jun switch.",
    '06-08': "Hike bets rebuilding before Wednesday's MPC; risks: the statement, the 11 Jun switch and Glapinski's Friday conference.",
    '06-09': "FRA 9x12 up to ~0.70% before today's decision; risks: the MPC statement (a hold expected), US CPI (10 Jun), the 11 Jun switch.",
    '06-10': "A dovish statement after the hold; risks: Glapinski (11 Jun), US CPI and the ECB (10 Jun), the 11 Jun switch.",
    '06-11': "POLGBs rallied 5-7bp on the dovish MPC and light supply; risks: Glapinski today, the switch result, US CPI 5.0% pass-through to core yields.",
    '06-14': "Glapinski's 'too early' rally (10Y -11bp in two days) leaves little hike premium at the front; risks: final May CPI (15 Jun), core CPI and the FOMC (16 Jun), the 16 Jun NBP buy.",
    '06-15': "Doves dominate the MPC and the zloty weakens; risks: final CPI (15 Jun), core CPI, the NBP buy and the FOMC (16 Jun).",
    '06-16': "May CPI 4.7% (peak expected); risks: core CPI, the size of today's NBP buy and the FOMC (16 Jun).",
    '06-17': "A hawkish FOMC (dots: two hikes by 2023) and a small NBP buy (2.03bn); risks: dollar strength on CEE FX, wages (18 Jun), the 24 Jun switch.",
    '06-18': "The zloty slid after the FOMC (EUR/PLN 4.55); risks: wages (18 Jun), industry/PPI (21 Jun), the 24 Jun switch.",
    '06-21': "Wages in line; risks: industry/PPI (21 Jun), retail (22 Jun), the MNB (22 Jun) and CNB (23 Jun) hikes, the 24 Jun switch.",
    '06-22': "PPI 6.5% beat forecasts; risks: retail and construction (22 Jun), MNB and CNB hikes, Powell's testimony (22 Jun), the 24 Jun switch.",
    '06-23': "Strong May data and a 30bp MNB hike; risks: the CNB (23 Jun), the 24 Jun switch, the BoE (24 Jun).",
    '06-24': "CEE hikes (MNB, CNB) vs a dovish NBP; risks: today's switch, the BoE (24 Jun), US PCE (25 Jun).",
    '06-25': "The 24 Jun switch was covered 1.36x, net supply +0.18bn; risks: US PCE (25 Jun), June flash CPI (30 Jun), MoF Q3 plan (30 Jun).",
    '06-28': "The 10Y drifted back to ~1.82%; risks: June flash CPI (30 Jun, median 4.6%), MoF Q3/July plans (30 Jun), the 8 Jul MPC with the projection.",
    '06-29': "Index month-end extension (30 Jun); risks: June flash CPI and MoF Q3/July plans (30 Jun), the BGK FPC auction (30 Jun), the 8 Jul MPC.",
    '06-30': "Quarter-end; risks: June flash CPI (today, median 4.6%), MoF Q3/July plans (today), US payrolls (2 Jul), the 8 Jul MPC with the projection.",
}
CPI_PL = {'05-31': (4.3, "Apr (GUS final, 14 May; +0.8% m/m); core 3.9%"), '06-02': (4.8, "May (GUS flash, 1 Jun); core 3.9% (Apr)"),
          '06-16': (4.7, "May (GUS final, 15 Jun; +0.3% m/m); core 3.9% (Apr)"), '06-17': (4.7, "May (GUS final, 15 Jun); core 4.0%")}
PROJ = {'05-31': "NBP March projection (8 Mar): CPI 3.1% (2021), 2.8% (2022), 3.2% (2023); GDP 2021 +4.1%. Q1 GDP flash -1.2% y/y (+0.9% q/q sa). EC spring forecast (12 May): GG deficit 4.3% of GDP in 2021. Next projection July (8 Jul MPC).",
        '06-01': "NBP March projection: CPI 3.1% (2021), 2.8% (2022); GDP 2021 +4.1%. Q1 GDP revised to -0.9% y/y (flash -1.2%), investment +1.3% vs -8.6% expected: forecast upgrades (mBank 5.7%; Millennium wants a 2021 hike). Next projection July.",
        '06-09': "NBP March projection: CPI 3.1% (2021), 2.8% (2022); 2022 budget assumptions (8 Jun): GDP 4.3%, CPI 2.8%. Q1 GDP -0.9% y/y; forecasts upgraded to 5.5-5.7% for 2021. Next projection July.",
        '06-16': "NBP March projection: CPI 3.1% (2021); economists see May (4.7%) as the CPI peak but >4% for the rest of 2021; MoF (Patkowski): average 3.1% possible. Q1 GDP -0.9% y/y; 2021 forecasts 5.5-5.7%. Next projection July.",
        '06-24': "NBP March projection: CPI 3.1% (2021); Glapinski: 2022 GDP ~5%; Koscinski: ~5%+ growth in 2021. May CPI 4.7%, core 4.0%, PPI 6.5%. Next projection July (8 Jul).",
        '06-29': "NBP March projection: CPI 3.1% (2021); S&P: GDP 4.5%/5.4% (2021-22), first NBP hikes mid-2022. May CPI 4.7%, core 4.0%, PPI 6.5%. Next projection July (8 Jul).",
        '06-30': "NBP March projection: CPI 3.1% (2021). Upgrades: PKO GDP 5.4% (CPI 4.1%/3.5%), Millennium 5.3%, EBRD 5.0%; EC consumer inflation expectations 54.4. June flash CPI due 30 Jun."}
FISC = {'05-31': "2021 budget deficit cap PLN 82.3bn; central budget in surplus (PLN 9.2m after April, MoF 19 May). Polski Lad presented 15 May (PIT free amount PLN 30k, 9% non-deductible health contribution; bills in autumn, in force 2022). EU own-resources ratification signed by the President on 28 May; KPO with the EC.",
        '06-04': "2021 deficit cap PLN 82.3bn; Morawiecki: budget surplus above PLN 9bn after May; Polski Lad: 10 projects for 100 days (PIT free amount 30k from 2022). KPO awaiting EC approval.",
        '06-07': "2021 deficit cap PLN 82.3bn; Morawiecki: budget surplus above PLN 9bn after May; Polski Lad (PIT free amount 30k from 2022) cost ~PLN 22.5bn a year (Patkowski). KPO awaiting EC approval.",
        '06-17': "2021 deficit cap PLN 82.3bn; central budget surplus PLN 9.35bn after May (MoF, 16 Jun; VAT +26.6% YTD); the SRW escape clause extended into 2022; 2022 minimum wage proposal PLN 3,000. Polski Lad core cost ~PLN 34bn (Patkowski). KPO awaiting EC approval.",
        '06-21': "2021 deficit cap PLN 82.3bn; central budget surplus PLN 9.35bn after May (MoF, 16 Jun); the SRW escape clause extended into 2022. Polski Lad core cost ~PLN 34bn (Patkowski). KPO: Buda expects EC approval within a month (18 Jun), first money end-July or September.",
        '06-22': "2021 deficit cap PLN 82.3bn; surplus PLN 9.35bn after May; State Treasury debt ~PLN 1,125.5bn end-May (FX 24.1%). Polski Lad bills in autumn; KPO: EC approval expected within a month.",
        '06-28': "2021 deficit cap PLN 82.3bn; surplus PLN 9.35bn after May; Polski Lad tax dispute in the coalition (Gowin); KPO: EC approval pending."}
FRISK = {'05-31': "MoF: ~65% of 2021 gross borrowing needs (PLN 283.6bn) financed at end-April, budget accounts ~PLN 120bn. Ratings: S&P A- stable (A local currency), Fitch A- stable, Moody's A2 stable; next scheduled reviews Fitch 27 Aug, S&P 1 Oct, Moody's 29 Oct. Non-residents held PLN 134.7bn (16.8%) at end-March.",
         '06-01': "MoF: ~71% of 2021 needs financed, reserve ~PLN 126bn (31 May). Ratings: S&P A- stable, Fitch A- stable, Moody's A2 stable; no review before Fitch on 27 Aug. Non-residents -3.5bn to PLN 131.3bn in April.",
         '06-14': "MoF: ~71% of 2021 needs financed, end-May reserve PLN 125.8bn, no cash flows to the market in June. " + SW11 + " Ratings: S&P A-, Fitch A-, Moody's A2, all stable.",
         '06-21': "MoF: ~71% financed; reserve PLN 125.8bn (end-May). " + SW11 + " MoF issued PLN 2.235bn of non-market OP0423 to CPK (18 Jun, fungible with OK0423 from 6 Jul). Ratings: S&P A-, Fitch A-, Moody's A2, all stable.",
         '06-25': SW24 + " " + SW11 + " Ratings: S&P A-, Fitch A-, Moody's A2, all stable; S&P rated PFR at the sovereign level (23 Jun)."}
PLAN = {'05-31': "June supply plan not yet published (due 31 May); annual calendar slots 11 and 24 Jun ('sale or switch'). Q2 plan (31 Mar): 3-5 sale auctions (PLN 20-35bn) plus 1-3 switches in May-June; Q2 sales so far 8 Apr, 23 Apr and 21 May (21 May: PLN 4.0bn on 7.9bn demand, cover 1.97, plus 0.57bn additional; DS1030 1.841%, PS1026 1.268%). 6 May switch: 4.43bn sold vs 4.24bn bought back. NBP: the 26 May outright buy took 2.03bn of BGK bonds and no POLGBs.",
        '06-01': "MoF June plan (31 May): no sale auctions; switches on 11 Jun (settle 15 Jun) and 24 Jun (settle 28 Jun) selling OK0423, PS1026, WZ1126, WZ1131 and the new DS0432, buying back PS0721, DS1021 and PS0422; ~71% of 2021 needs financed, reserve ~PLN 126bn. NBP: one outright buy in June (16 Jun). BGK: FPC tenders 7 and 30 Jun.",
        '06-04': "MoF June plan: no sale auctions; switches 11 and 24 Jun (selling OK0423/PS1026/WZ1126/WZ1131/new DS0432, buying back PS0721/DS1021/PS0422). NBP: one outright buy (16 Jun). BGK offers FPC0328 and FPC0631 (minimum PLN 1bn) on 7 Jun; next FPC tender 30 Jun.",
        '06-08': "MoF June plan: no sale auctions; switches 11 and 24 Jun. NBP: one outright buy (16 Jun). BGK sold PLN 1.95bn of FPC0328 (2.151%) and FPC0631 on 7 Jun (demand 2.36bn) plus 0.33bn additional; next FPC tender 30 Jun.",
        '06-10': "MoF June plan: no sale auctions. 11 Jun switch offer: sells OK0423, PS1026, WZ1126, WZ1131 and new DS0432; buys back PS0721, DS1021, PS0422. 24 Jun: second switch. NBP: one outright buy (16 Jun). BGK: 1.95bn + 0.33bn FPC sold on 7 Jun.",
        '06-14': "MoF June plan: no sale auctions. " + SW11 + " Next: 24 Jun switch. NBP outright buy on 16 Jun. BGK: 1.95bn + 0.33bn FPC sold on 7 Jun; next tender 30 Jun.",
        '06-17': "MoF June plan: no sale auctions. " + SW11 + " Next: 24 Jun switch. NBP 16 Jun outright buy: only PLN 2.03bn of 5.64bn offered (limit 10bn; ~1.7bn POLGBs, 0.35bn FPC). BGK next tender 30 Jun.",
        '06-21': "MoF June plan: no sale auctions. " + SW11 + " 18 Jun: PLN 2.235bn non-market OP0423 for CPK (not an auction). Next: 24 Jun switch. NBP 16 Jun buy 2.03bn of 5.64bn offered.",
        '06-23': "MoF 24 Jun switch offer (22 Jun): sells OK0423, PS1026, WZ1126, WZ1131 and DS0432; buys back PS0721, DS1021 and PS0422. " + SW11 + " NBP 16 Jun buy 2.03bn. BGK next tender 30 Jun.",
        '06-25': SW24 + " " + SW11 + " June supply done (no sale auctions); MoF Q3 and July plans due 30 Jun. NBP 16 Jun buy 2.03bn. BGK FPC tender 30 Jun.",
        '06-29': SW24 + " June supply done; MoF Q3 and July plans due 30 Jun. BGK offers FPC0328 and FPC0631 (minimum PLN 1bn) on 30 Jun. GPW Benchmark 30 Jun TBSP change: no entries or exits (PS1026 +4.82m units, OK0423 +0.82m, PS0422 -3.31m)."}
TIMING = {'05-31': "The Aug 2020-May 2021 auction-cycle statistics come from a QE regime with heavy NBP buying; the 26 May buy that skipped POLGBs is a regime warning. June net supply depends on the plan due today.",
          '06-01': "June brings no sale auction: two switches (11 and 24 Jun) mostly roll 2021-22 maturities into OK0423/PS1026/WZ/DS0432, so net supply is small; the single NBP outright buy (16 Jun) is the main flow event. Next MPC 9 Jun (hold expected).",
          '06-10': "No sale auction in June: the 11 Jun switch rolls 2021-22 paper; the 16 Jun NBP buy is the next flow event. The MPC held on 9 Jun with a dovish statement; next decision 8 Jul (projection).",
          '06-14': "Switch 11 Jun: net +0.31bn (cover 1.34 on the sale side); next switch 24 Jun, NBP buy 16 Jun. Next MPC 8 Jul with the July projection.",
          '06-17': "The 16 Jun NBP buy was small (2.03bn of 5.64bn offered): less QE support for POLGBs. Next switch 24 Jun; MPC 8 Jul (projection).",
          '06-25': "June supply done: two switches added only ~PLN 0.5bn net; the Q3 and July plans (30 Jun) set the next supply path. Next MPC 8 Jul (projection)."}


def events(R):
    E = [ev('2021-05-31', 'Data', 'GUS Q1 GDP structure', '', 'GUS calendar'),
         ev('2021-05-31', 'Supply', 'MoF June supply plan', 'Slots 11 and 24 Jun (sale or switch).', 'MoF annual calendar'),
         ev('2021-06-01', 'Data', 'GUS May flash CPI; manufacturing PMI', 'CPI consensus ~4.8%.', 'GUS/IHS calendars'),
         ev('2021-06-04', 'Data', 'US May payrolls', '', 'BLS calendar'),
         ev('2021-06-09', 'MPC', 'MPC decision (one-day meeting)', 'Hold expected.', 'NBP 2021 schedule'),
         ev('2021-06-10', 'CB', 'ECB decision', 'PEPP pace in focus.', 'ECB calendar'),
         ev('2021-06-10', 'Data', 'US May CPI', '', 'BLS calendar'),
         ev('2021-06-15', 'Data', 'GUS final May CPI', '', 'GUS calendar'),
         ev('2021-06-16', 'Data', 'NBP core inflation (May)', '', 'NBP calendar'),
         ev('2021-06-16', 'CB', 'FOMC decision (15-16 Jun, with projections)', '', 'Fed calendar'),
         ev('2021-06-18', 'Data', 'GUS May wages and employment', '', 'GUS calendar'),
         ev('2021-06-21', 'Data', 'GUS May industry and PPI', '', 'GUS calendar'),
         ev('2021-06-22', 'Data', 'GUS May retail sales and construction', '', 'GUS calendar'),
         ev('2021-06-22', 'CB', 'MNB decision', 'A hike signalled.', 'MNB calendar'),
         ev('2021-06-23', 'CB', 'CNB decision', 'A hike debated.', 'CNB calendar'),
         ev('2021-06-24', 'CB', 'BoE decision', '', 'BoE calendar'),
         ev('2021-06-30', 'Data', 'GUS June flash CPI', '', 'GUS calendar'),
         ev('2021-06-30', 'Index', 'TBSP.Index periodic portfolio change', 'Month-end extension.', 'GPW Benchmark rules'),
         ev('2021-07-08', 'MPC', 'MPC decision with the July NBP projection', '', 'NBP 2021 schedule'),
         ev('2021-07-22', 'CB', 'ECB decision', '', 'ECB calendar'),
         ev('2021-07-25', 'Cash flow', 'PS0721 redemption; WZ Jan/Jul coupon reset', 'MoF rate notice due ~20 Jul.', 'bond terms'),
         ev('2021-07-28', 'CB', 'FOMC decision (27-28 Jul)', '', 'Fed calendar'),
         ev('2021-08-27', 'Rating', 'Fitch review of Poland (A-, stable)', '', 'MoF 2021 rating calendar (press)')]
    if ge(R, '06-01'):
        E += [ev('2021-06-07', 'Auction', 'BGK FPC tender', 'June BGK calendar: 7 and 30 Jun.', 'BGK/PAP, 31 May'),
              ev('2021-06-11', 'Auction', 'MoF switch auction', 'Sells OK0423/PS1026/WZ1126/WZ1131/DS0432; buys back PS0721/DS1021/PS0422.', 'MoF June plan, 31 May'),
              ev('2021-06-16', 'NBP', 'NBP outright purchase (structural OMO)', 'The only June operation.', 'NBP schedule via PAP, 31 May'),
              ev('2021-06-24', 'Auction', 'MoF switch auction', 'Second June switch.', 'MoF June plan, 31 May'),
              ev('2021-06-30', 'Auction', 'BGK FPC tender', '', 'BGK/PAP, 31 May'),
              ev('2021-06-30', 'Supply', 'MoF Q3 and July supply plans', '', 'MoF practice')]
    if ge(R, '06-04'):
        E = [e for e in E if not (e['date'] == '2021-06-07' and e['type'] == 'Auction')]
        E.append(ev('2021-06-07', 'Auction', 'BGK FPC tender: FPC0328, FPC0631', 'Minimum PLN 1bn.', 'BGK via ISBnews, 2 Jun'))
    if ge(R, '06-07'):
        E.append(ev('2021-06-11', 'MPC', 'Glapinski press conference', '15:00.', 'NBP/PAP'))
    if ge(R, '06-29'):
        E = [e for e in E if not (e['date'] == '2021-06-30' and e['type'] == 'Auction')]
        E.append(ev('2021-06-30', 'Auction', 'BGK FPC tender: FPC0328, FPC0631', 'Minimum PLN 1bn.', 'BGK via ISBnews, 28 Jun'))
    for e in E:  # drop the MoF plan slot once the plan is out
        pass
    if ge(R, '06-01'):
        E = [e for e in E if not (e['date'] == '2021-05-31' and e['type'] == 'Supply')]
    return sorted(E, key=lambda e: e['date'])


# ---------------------------------------------------------------- core markets (ECB, Fed, BoE, CNB, MNB)
def core_policy(R, fra_txt):
    cp = {"Poland": dict(bank="NBP", rate=0.1, rate_disp="0.10", last="held 9 Jun 2021 (0.10%)" if ge(R, '06-10') else "held 5 May 2021 (0.10%)",
                         next="8 Jul 2021 (projection)" if ge(R, '06-10') else "9 Jun 2021", stance="On hold; QE continues, hikes only after QE ends" if ge(R, '06-14') else "On hold; QE continues; hike debate in the MPC",
                         tone="wait", pricing=fra_txt),
          "Euro area": dict(bank="ECB depo", rate=-0.5, rate_disp="-0.50", last="held 10 Jun (PEPP pace kept 'significantly higher')" if ge(R, '06-11') else "held 22 Apr 2021",
                            next="22 Jul 2021" if ge(R, '06-11') else "10 Jun 2021", stance="Easing: PEPP EUR 1.85trn to March 2022", tone="go",
                            pricing="no hike priced"),
          "United States": dict(bank="Fed", rate=0.125, rate_disp="0-0.25", last="held 16 Jun (dots: two hikes by end-2023; taper talk begun)" if ge(R, '06-17') else "held 28 Apr 2021",
                                next="27-28 Jul 2021" if ge(R, '06-17') else "15-16 Jun 2021", stance="QE $120bn/month; taper debate" if ge(R, '06-17') else "QE $120bn/month; inflation seen transitory",
                                tone="avoid" if ge(R, '06-17') else "wait", pricing="dots: 7 of 18 see a 2022 hike" if ge(R, '06-17') else "no hike priced in 2021"),
          "United Kingdom": dict(bank="BoE", rate=0.1, rate_disp="0.10", last="held 24 Jun (9-0; APF kept 8-1)" if ge(R, '06-25') else "held 6 May 2021 (9-0)",
                                 next="5 Aug 2021" if ge(R, '06-25') else "24 Jun 2021", stance="On hold; CPI seen above 3% temporarily" if ge(R, '06-25') else "On hold; gilt buying slowed",
                                 tone="wait", pricing="~30bp of hikes by Dec 2022 (21 Jun)" if ge(R, '06-22') else "first hike seen well into 2022"),
          "Czechia": dict(bank="CNB", rate=0.5 if ge(R, '06-24') else 0.25, rate_disp="0.50" if ge(R, '06-24') else "0.25",
                          last="hiked 23 Jun (+25bp, 4-3)" if ge(R, '06-24') else "held 6 May 2021", next="5 Aug 2021" if ge(R, '06-24') else "23 Jun 2021",
                          stance="Hiking; gradual rises signalled" if ge(R, '06-24') else "Hike expected 'this year'", tone="avoid", pricing="more hikes in H2 expected" if ge(R, '06-24') else "a June hike debated"),
          "Hungary": dict(bank="MNB", rate=0.9 if ge(R, '06-23') else 0.6, rate_disp="0.90" if ge(R, '06-23') else "0.60",
                          last="hiked 22 Jun (+30bp)" if ge(R, '06-23') else "held 25 May 2021", next="Jul 2021" if ge(R, '06-23') else "22 Jun 2021",
                          stance="Hiking cycle launched" if ge(R, '06-23') else "Proactive tightening from June signalled", tone="avoid", pricing="further hikes signalled" if ge(R, '06-23') else "June hike signalled")}
    return cp


def core_cpi(R):
    I = INFO[R] + ' 23:59'
    out = {}
    v, m = latest(CPI_PL, R)
    out['Poland'] = dict(v=v, m=m.split(' (')[0] + (' (core 4.0)' if ge(R, '06-17') else ' (core 3.9)'))
    names = {'Euro area': 'Euro area', 'United States': 'United States', 'United Kingdom': 'United Kingdom', 'Czechia': 'Czechia', 'Hungary': 'Hungary'}
    for k in names:
        rows = [c for c in G['cpi'] if c['country'] == k and c['published'] <= I]
        if not rows:
            continue
        c = max(rows, key=lambda c: c['published'])
        out[k] = dict(v=c['value'], m=c['period'].replace(' 2021', '') + (f" (core {c['core']})" if c.get('core') is not None else ''))
    return out


def fra_text(R):
    C = CUT[R]
    f = CV[R]['fra']
    w3 = FX[C]['wibor']['3m']
    hk = round((f['9x12'] - w3) * 100 / 5) * 5
    return f, w3, hk


# ---------------------------------------------------------------- per day
OUT = {}
for R in RS:
    C, I, W = CUT[R], INFO[R], WIN[R]
    f, w3, hk = fra_text(R)
    fra_short = f"FRA 9x12 {f['9x12']:.2f}% vs WIBOR 3M {w3:.2f}% (~{hk}bp of hikes within 12M, {dmy(C)[:-5]} close)"
    pricing = (f"FRAs at the {dmy(C)[:-5]} close (1x4 {f['1x4']:.2f}, 3x6 {f['3x6']:.2f}, 6x9 {f['6x9']:.2f}, 9x12 {f['9x12']:.2f} vs WIBOR 3M {w3:.2f}) price roughly {hk}bp "
               f"of NBP hikes within 12 months. " + latest(MPC_STATE, R))
    v, m = latest(CPI_PL, R)
    glob = G['glob'].get(R, '')
    backdrop = strip_prefix(DIG[R]) + (" Abroad:" + glob if glob else '')
    policy = dict(nbp_reference=0.1, next_mpc_label="MPC next: 8 Jul (projection)" if ge(R, '06-10') else "MPC next: 9 Jun", pricing_text=pricing, risk_text=latest(RISK, R))
    macro = dict(cpi=dict(v=v, m=m), projection_text=latest(PROJ, R), fiscal_text=latest(FISC, R), fiscal_risk_text=latest(FRISK, R), backdrop_text=backdrop)
    calendar = dict(plan_text=latest(PLAN, R), timing_text=latest(TIMING, R), events=events(R))
    cp = core_policy(R, f"FRAs ~{hk}bp of hikes within 12M ({dmy(C)[:-5]} close)")
    cc = core_cpi(R)
    cds, spr = CV[R].get('cds5y'), CV[R].get('pl_bund_10y')
    risk_line = (f" Poland's 5Y CDS was {cds}bp and the 10Y spread to Bunds {spr}bp (Santander daily, {dmy(C)[:-5]} close)." if cds is not None and spr is not None else '')
    core_text = ("Regime: " + strip_prefix(G['digest'][R]) + f" The NBP holds at 0.10% with QE ({fra_short})." + risk_line)
    note = ("Real rate = policy rate - latest CPI. Fed rate = midpoint of the range. Sources: ECB, Fed, BoE, CNB, MNB and NBP decision releases; CPI releases "
            "(Eurostat, BLS, ONS, CZSO, KSH, GUS) published by the info cut-off; pricing quotes carry their own dates (no FedWatch/OIS level was found in dated June 2021 sources).")
    tk = ["<b>FPC/PFR fixed lines trade ~{lo}-{hi}bp over the POLGB curve</b> (average {avg}bp); widest ASW {widest} at {widest_asw}bp. Same State Treasury guarantee as POLGBs.",
          "<b>Best pickup: {best}</b> ({best_sp}bp vs POLGB). The NBP buys FPC lines in its structural operations, which supports them; liquidity is the cost.",
          latest({'05-31': "<b>Supply:</b> BGK sold FPC0631 (new WIBOR 6M floater) on 10 and 24 May; the 2021 FPC cap is PLN 33.2bn; the 26 May NBP buy took 2.03bn of FPC0328/FPC0630 only.",
                  '06-01': "<b>Supply:</b> BGK June tenders on 7 and 30 Jun; the 2021 FPC cap is PLN 33.2bn. No PFR issue since February.",
                  '06-02': "<b>Supply:</b> BGK June tenders on 7 and 30 Jun; ~PLN 20bn of the 33.2bn 2021 FPC cap issued (Santander, 1 Jun). No PFR issue since February.",
                  '06-04': "<b>Supply:</b> BGK offers FPC0328 and FPC0631 (minimum PLN 1bn) on 7 Jun; next tender 30 Jun.",
                  '06-08': "<b>Supply:</b> BGK sold PLN 1.95bn of FPC0328 (2.151%) and FPC0631 on 7 Jun (demand 2.36bn) plus 0.33bn additional; next tender 30 Jun.",
                  '06-17': "<b>Supply:</b> BGK sold 2.27bn on 7 Jun; the 16 Jun NBP buy included ~PLN 0.35bn of FPC. Next BGK tender 30 Jun.",
                  '06-29': "<b>Supply:</b> BGK offers FPC0328 and FPC0631 (minimum PLN 1bn) on 30 Jun, after 2.27bn sold on 7 Jun."}, R),
          "<b>Use auctions, not Catalyst:</b> trades are small retail lots; several PFR lines have never traded on Catalyst and are listed unpriced."]
    mof_asof = latest({'05-31': "21 May 2021 sale", '06-14': "11 Jun 2021 switch", '06-25': "24 Jun 2021 switch"}, R)
    au = {"MoF auctions & switch results": dict(as_of=mof_asof, published="auction days (ISBnews/PAP same-day reports)", source="MoF wholesale-bond database (rows whose same-day release ISBnews/PAP confirms); MoF/PAP communiques",
                                                note=("June plan (31 May): two switches, no sale auction. " if ge(R, '06-01') else "June plan due 31 May. ")
                                                + "MoF offers are used only from their first dated mention" + ("; the 18 Jun OP0423 issue for CPK (database row 'OB') is a non-market transfer, not an auction." if ge(R, '06-21') else ".")),
          "NBP rates, MPC comments, 2021 MPC schedule": dict(as_of=("9 Jun 2021 decision (hold)" if ge(R, '06-10') else "5 May 2021 decision (hold)") + "; comments to " + W,
                                                             published="<= " + W.split('-')[-1], source="NBP/MPC via PAP and ISBnews; press and Bloomberg interviews (first dated mention); nbp.pl not reachable from the build container", note=""),
          "NBP asset purchases (structural OMOs)": dict(as_of=("16 Jun 2021 operation" if ge(R, '06-17') else "26 May 2021 operation"), published="operation days (PAP)",
                                                        source="NBP via PAP/ISBnews", note="June schedule (31 May): a single operation on 16 Jun." if ge(R, '06-01') else "June schedule not yet published."),
          "Bank views": dict(as_of=f"to {W}", published=f"<= {W.split('-')[-1]}", source="PKO, Pekao, ING, Santander, mBank, Millennium, Credit Agricole, BNP, Goldman, Citi; PAP/ISBnews", note="Only commentary published by the info cut-off."),
          "CPI, core CPI, GDP, NBP projection": dict(as_of=m + "; Q1 GDP " + ("-0.9% (31 May)" if ge(R, '06-01') else "flash -1.2%") + "; NBP March projection",
                                                     published="GUS/NBP release days", source="GUS, NBP (via PAP/ISBnews)", note=""),
          "Ratings & 2021 review calendar": dict(as_of=f"to {W}", published="agency releases", source="S&P, Fitch, Moody's (press summaries: bankier.pl, money.pl, ISBnews)",
                                                 note="S&P A- (A local) stable, Fitch A- stable, Moody's A2 stable; next scheduled reviews Fitch 27 Aug, S&P 1 Oct, Moody's 29 Oct (calendar from press summaries)."),
          "Central banks (ECB, Fed, BoE, CNB, MNB), peer CPI": dict(as_of=f"decisions and prints published by {W.split('-')[-1]}", published="release dates",
                                                                    source="ECB, Fed, BoE, CNB, MNB, CBR; Eurostat, BLS, ONS, CZSO, KSH; Trading Economics news items, PAP",
                                                                    note="No dated FedWatch/OIS levels found; pricing is quoted qualitatively with its date.")}
    au["WZ coupons"] = dict(as_of=f"coupons in force at {dmy(C)} (no WZ reset in June 2021)")
    if ge(R, '06-01'):
        au["Index portfolios"] = dict(as_of="31 May 2021 change (holdings 26 May)", published="27 May 2021 (PDF 17:44)", source="GPW Benchmark 'TBSP.Index (Komunikat)' communique",
                                      note="TBSP.Index only (no 1-3Y/1-4Y sub-index in 2021: the buckets are rule-based replicas). No entries or exits; unit changes PS0422, DS1030, OK0423, PS1026."
                                      + (" The 30 Jun communique (28 Jun 18:32: no entries/exits; PS1026 +4.82m units, OK0423 +0.82m, PS0422 -3.31m) is quoted in text only." if ge(R, '06-29') else ""))
    nfa = dict(input=f"New facts {W} 2021", as_of=W, published=W,
               source="PAP Biznes feed (strefainwestorow.pl), ISBnews (inwestycje.pl), MoF, NBP, GUS, BGK, GPW Benchmark, Santander daily, Eurostat, BLS, Trading Economics, ECB/Fed/BoE/CNB/MNB, bank research",
               note="Facts placed in the window they were first published; ISBnews/PAP summary times are upper bounds.")
    od = dict(policy={'nbp_reference': 0.1, 'nbp_deposit': 0.0, 'nbp_lombard': 0.5,
                      'last_change': "28 May 2020 (-40bp to 0.10%, eff. 29 May 2020); held since, last on " + ("9 Jun 2021" if ge(R, '06-10') else "5 May 2021"),
                      'next_mpc': "2021-07-08" if ge(R, '06-10') else "2021-06-09"},
              facts=dict(policy=policy, macro=macro, calendar=calendar, core_policy={'_replace': True, '_value': cp}, core_cpi={'_replace': True, '_value': cc},
                         core_policy_note=note, core_text=core_text),
              quasi_takeaways=tk, audit_updates=au, new_facts_audit=nfa)
    a = ops_add(R)
    if a:
        od['mof_ops_add'] = a
    OUT[R] = od
(SP / 'jun').mkdir(exist_ok=True)
json.dump(OUT, open(SP / 'jun/facts_days.json', 'w'), indent=1, ensure_ascii=False)
print('ok', len(OUT))
