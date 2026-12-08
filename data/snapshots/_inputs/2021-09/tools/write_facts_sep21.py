"""Per-day point-in-time narrative for the 1-30 Sep 2021 reports -> ../facts_days.json (merged into the day specs by build_specs_sep21.py),
plus the base block of the 31 Aug 2021 entry seed (seed/base_2021-08-31.json).
Every statement sits in the window in which it was first published (research/facts_poland_*.json, facts_global_*.json, baseline_*.json, notes_*.md).
Placement used here (first dated mentions, Warsaw time):
  Aug flash CPI 5.4% + Q2 GDP 11.1% (31 Aug 10:02 -> R 1 Sep); September supply plan (PAP 31 Aug 15:03 -> R 1 Sep); PMI 56.0 (1 Sep -> R 2 Sep);
  2 Sep switch results (2 Sep 12:22 -> R 3 Sep); Glapinski PAP interview (6 Sep -> R 7 Sep); MPC hold (8 Sep 18:08 -> R 9 Sep);
  BGK 8 Sep tender (-> R 9 Sep); Glapinski conference (9 Sep -> R 10 Sep); 16 Sep switch offer (14 Sep 15:07 -> R 15 Sep);
  final CPI 5.5% + NBP outright purchase 1.83bn (15 Sep -> R 16 Sep); core CPI 3.9% + 16 Sep switch results (16 Sep -> R 17 Sep);
  wages (17 Sep -> R 20 Sep); industry/PPI (20 Sep -> R 21 Sep); BGK 22 Sep offer (20 Sep 15:06 -> R 21 Sep); construction/retail and the
  2021 budget amendment (21 Sep -> R 22 Sep); BGK 22 Sep result (-> R 23 Sep); budget surplus after August and PP0931 (23 Sep -> R 24 Sep);
  2022 budget bill, debt strategy, GPWB 30 Sep change (28 Sep -> R 29 Sep).
MoF results: same-day releases confirmed (PAP/ISBnews), so master rows enter mof_operations from the report whose C is the operation day;
PP0931 (non-marketable, BFG only) from R 24 Sep (MoF communique via PAP 23 Sep 16:16)."""
import copy
import datetime as dt
import json
import pathlib

M = pathlib.Path(__file__).resolve().parents[1]
REPO = M.parents[3]
RS = M / 'research'
FX = json.load(open(RS / 'fixings.json'))['by_date']
CV = {**json.load(open(RS / 'curves_pap_1.json')), **json.load(open(RS / 'curves_pap_2.json'))}
P1, P2 = json.load(open(RS / 'facts_poland_1.json')), json.load(open(RS / 'facts_poland_2.json'))
PD = {**P1['digest'], **P2['digest']}
G1, G2 = json.load(open(RS / 'facts_global_1.json')), json.load(open(RS / 'facts_global_2.json'))
GD = {**G1.get('digest', {}), **G2.get('digest', {})}
GL = {**G1.get('glob', {}), **G2.get('glob', {})}
BP = json.load(open(RS / 'baseline_poland.json'))
BG = json.load(open(RS / 'baseline_global.json'))
MOF = json.load(open(REPO / 'data/snapshots/_inputs/2021-master/mof_operations_master.json'))
CAL = [x for x in json.load(open(REPO / 'data/snapshots/_inputs/2021-master/calendar_2021.json'))['reports'] if '2021-08-31' <= x['R'] <= '2021-09-30']
CUT = {x['R']: x['C'] for x in CAL}
WIN = {x['R']: (f"{int(x['window_from'][8:])}-{int(x['window_to'][8:])} {dt.date.fromisoformat(x['window_to']):%b}" if x['window_from'] != x['window_to']
                else f"{int(x['window_to'][8:])} {dt.date.fromisoformat(x['window_to']):%b}") for x in CAL}
DAYS = [x['R'] for x in CAL if x['R'] >= '2021-09-01']
ge = lambda R, d: R >= d
A = lambda d, ty, ti, no='', sd='': dict(date=d, type=ty, title=ti, note=no, source_date=sd)


def lab(C):
    d = dt.date.fromisoformat(C)
    return f"{d.day} {d:%b}"


def latest(dct, R):
    k = max([kk for kk in dct if R >= kk], default=None)
    return dct[k] if k else None


def ops(date):
    return {(o['type'], o['op']): o for o in MOF if o['date'] == date}


def sw_txt(date):
    o = ops(date)
    s, b = o[('S', 'AZ')], o[('O', 'AZ')]
    sold = sum(l['sold'] for l in s['lines'])
    dem = sum(l['demand'] or 0 for l in s['lines'])
    bb = -sum(l['sold'] for l in b['lines'])
    ys = ", ".join(f"{l['series']} {l['sold']/1000:.2f}bn" + (f" at {l['avg_yld']:.3f}%" if l.get('avg_yld') and l['series'][:2] != 'WZ' else (f" at {l['price']:.2f}" if l.get('price') else ""))
                   for l in s['lines'] if l['sold'])
    bbs = ", ".join(f"{l['series']} {-l['sold']/1000:.2f}bn" for l in b['lines'] if l['sold'])
    return (f"{int(date[8:])} Sep switch: PLN {sold/1000:.2f}bn sold (demand {dem/1000:.2f}bn; {ys}) vs {bb/1000:.2f}bn bought back ({bbs}), net {(sold-bb)/1000:+.2f}bn.")


def mof_add(R):
    C = CUT[R]
    out = [o for o in MOF if '2021-08-20' <= o['date'] <= C and o['op'] != 'PP']
    if ge(R, '2021-09-24'):
        out += [o for o in MOF if o['op'] == 'PP' and o['date'] <= C]
    keep = ('date', 'settle', 'type', 'op', 'lines')
    return [{k: (copy.deepcopy(o[k]) if k != 'lines' else [{kk: l.get(kk) for kk in ('series', 'sold', 'demand', 'avg_yld', 'price')} for l in o['lines']]) for k in keep} for o in out]


# ------------------------------------------------------------------ Polish texts (dated)
CPI = {'2021-08-31': (5.0, "Jul (GUS final, 13 Aug; +0.4% m/m); core 3.7%"),
       '2021-09-01': (5.4, "Aug flash (GUS, 31 Aug; 5.2% expected, +0.2% m/m); core 3.7% (Jul)"),
       '2021-09-16': (5.5, "Aug (GUS final, 15 Sep; +0.3% m/m), the highest since 2001; core 3.7% (Jul)"),
       '2021-09-17': (5.5, "Aug (GUS final, 15 Sep; +0.3% m/m), the highest since 2001; core 3.9% (16 Sep)")}
MPCV = {'2021-09-01': "MPC voices: Gatnar (31 Aug) wants a gentle start of hikes now; Żyżyński and Ancyparowicz: wait for the November projection.",
        '2021-09-07': "Glapiński (PAP, 6 Sep): withdrawing accommodation now 'very risky', QE de facto tapered and to end when hikes start, a stronger zloty unwelcome; Łon: no hike in September or October, rates may be unchanged at year-end.",
        '2021-09-09': "The MPC held on 8 Sep (reference 0.10%); statement: inflation transitory and to fall next year as part of the temporary factors fade; QE and FX-intervention language kept.",
        '2021-09-10': "The MPC held on 8 Sep; Glapiński (9 Sep): no MPC consensus for a hike, a 15bp move pointless, he would like hike conditions to be met in Q1 2022, the November projection is key, CPI back near the upper band from mid-2022.",
        '2021-09-14': "The MPC held on 8 Sep; Glapiński (9 Sep): no consensus for a hike, the November projection is key; Hardt (13 Sep): a signalling 15bp hike optimal now without ending QE; Żyżyński: no hike this year.",
        '2021-09-17': "The MPC held on 8 Sep; Glapiński (9 Sep): no consensus for a hike, the November projection is key; Kropiwnicki (16 Sep): a small hike possible after the November projection; Łon: rates unchanged possibly into 2022.",
        '2021-09-21': "The MPC held on 8 Sep; Glapiński (9 Sep): no consensus for a hike; Gatnar (20 Sep): start with a signalling 15bp; Kropiwnicki: a small hike possible after the November projection; Łon: rates unchanged possibly into 2022.",
        '2021-09-22': "The MPC held on 8 Sep; Glapiński (9 Sep): no consensus for a hike; Zubelewicz (20-21 Sep): a decisive hike is needed but unlikely soon, certainly not on 6 Oct; Gatnar: a signalling 15bp; Łon: hold possibly into 2022.",
        '2021-09-27': "The MPC held on 8 Sep; Hardt (24 Sep): the November projection likely shows a higher CPI path, still for +15bp; Kochalski (23 Sep): the moment for tightening has not come; a non-decision meeting is called for 28 Sep, minutes on 30 Sep.",
        '2021-09-29': "The MPC held on 8 Sep and met (non-decision) on 28 Sep; Hardt: November projection likely higher, still for +15bp; Kochalski: the moment has not come; next decision 6 Oct, minutes of the 8 Sep meeting on 30 Sep."}
BANKS = {'2021-09-01': "PKO (30 Aug): 2Y toward 0.50% and 10Y toward 1.90% by quarter-end; CA sees the first hike only in 2023.",
         '2021-09-02': "PKO (1 Sep): the market prices one of the steepest hike paths in the region; Santander: a November start more likely.",
         '2021-09-03': "Morgan Stanley (2 Sep): a QE-end signal possible, first hike mid-2022; PKO: a November hike priced.",
         '2021-09-08': "PKO (7 Sep): the priced November hike is now in question after Glapiński; 10Y touched 2% intraday.",
         '2021-09-09': "PAP survey: 12 of 20 forecasters see the first hike in Q1 2022.",
         '2021-09-13': "Millennium (10 Sep): the market now discounts the first full 25bp hike in March 2022, not November; BNP: curve steepening, 10Y testing 2.0%.",
         '2021-09-17': "Fitch (16 Sep) sees +15bp by end-2021; FRA 9x12 up ~7bp on core CPI.",
         '2021-09-22': "Goldman (21 Sep): first NBP hike in 1Q22; Citi: CPI 6.4% in early 2022.",
         '2021-09-29': "S&P (28 Sep) sees NBP hikes in early 2022; BNP: 10Y range 2.0-2.3%; Pekao: 1.95-2.10%.",
         '2021-09-30': "A bank note (29 Sep): the market prices ~0.5% around the turn of the year and 1.50% by end-2022, seen as excessive; S&P review on 1 Oct."}
RISK = {'2021-09-01': "Flash CPI 5.4% beat (5.2%) and the long end sold off (10Y 1.81%); risks: PMI (1 Sep), the 2 Sep switch, US payrolls (3 Sep) and the 8 Sep MPC; supply is benign (switches only).",
        '2021-09-02': "PMI eased to 56.0 but the SPW sell-off went on (10Y 1.87%, the highest since June); risks: the 2 Sep switch, US payrolls, a hawkish MPC tone.",
        '2021-09-03': "The 2 Sep switch went smoothly (net +0.2bn) while 10Y hit a three-month high (1.91%); risks: US payrolls (3 Sep) and the 8 Sep MPC.",
        '2021-09-06': "Weak US payrolls did not stop the SPW sell-off (10Y 1.95%); risks: the 8 Sep MPC rhetoric, the ECB (9 Sep), KPO/rule-of-law.",
        '2021-09-07': "Glapiński's dovish interview cut hike bets and SPW rallied 2-6bp; risks: the 8 Sep MPC statement, the 9 Sep conference and the ECB.",
        '2021-09-08': "PKO: the priced November hike is now in question and 10Y touched 2% intraday; risks: the 8 Sep MPC statement, Glapiński's 9 Sep conference, the ECB (9 Sep).",
        '2021-09-09': "The MPC held as expected; risks: Glapiński's conference (9 Sep 15:00), the ECB (9 Sep), 10Y near 2%.",
        '2021-09-10': "Glapiński's dovish conference pushed hike bets to 2022 and the curve fell >=5bp; risks: US CPI (14 Sep), final CPI (15 Sep), the 16 Sep switch.",
        '2021-09-13': "The market moved the first full hike to March 2022 while 10Y tests 2%; risks: US CPI (14 Sep), final CPI and the NBP purchase (15 Sep), the 16 Sep switch.",
        '2021-09-14': "10Y back above 2% (highest since early 2020) despite the dovish NBP; risks: final CPI (15 Sep), the NBP purchase (15 Sep), the 16 Sep switch, core CPI.",
        '2021-09-15': "The 16 Sep switch offer is standard (DS1021/PS0422/OK0722 buybacks); risks: final CPI and the NBP outright purchase (15 Sep), core CPI (16 Sep), US CPI.",
        '2021-09-16': "CPI confirmed at 5.5% while the NBP bought only 1.83bn of up to 10bn; risks: core CPI and the switch (16 Sep), wages (17 Sep), the FOMC (22 Sep).",
        '2021-09-17': "Core CPI rose to 3.9% and FRAs repriced up; the switch raised a net 0.2bn; risks: wages (17 Sep), August activity data, the FOMC (22 Sep).",
        '2021-09-20': "Wages +9.5% beat; 10Y 2.04% (high since early 2020), 5Y +25bp on the week; risks: industry/PPI (20 Sep), the FOMC, Evergrande, the TK ruling on EU-law primacy.",
        '2021-09-21': "PPI 9.5% (a 10-year high) vs softer output; Evergrande pulled yields 3-4bp lower; risks: the FOMC (22 Sep), the BGK sale (22 Sep), EUR/PLN above 4.60.",
        '2021-09-22': "The 2021 deficit is cut to 40.4bn (amendment) and the curve fell 5-6bp; risks: the FOMC (22 Sep evening), the BGK sale, the weak zloty (EUR/PLN >4.60).",
        '2021-09-23': "BGK sold only 0.66bn (offer >=1bn); the FOMC signalled tapering after the close; risks: core-market reaction, the TK ruling (30 Sep), the 6 Oct MPC.",
        '2021-09-24': "The curve rose 5-6bp after the Fed (10Y 2.02%); the budget surplus reached 43.4bn; risks: Bund/UST sell-off, the Q4 plan (30 Sep), flash CPI (1 Oct).",
        '2021-09-27': "10Y 2.04%; risks: the 28 Sep non-decision MPC, the Q4/October supply plan, the TK ruling, flash CPI and S&P (1 Oct).",
        '2021-09-28': "10Y 2.08% (+4bp), the highest since early 2020; risks: the 2022 budget (28 Sep), the Q4 plan, flash CPI and S&P (1 Oct).",
        '2021-09-29': "10Y 2.13% after the global sell-off; the 2022 budget bill keeps the deficit at 30.9bn; risks: the Q4/October plan and MPC minutes (30 Sep), flash CPI and S&P (1 Oct), the 6 Oct MPC.",
        '2021-09-30': "SPW rebounded (10Y 2.12%); risks: the Q4/October supply plan and MPC minutes (30 Sep), flash CPI and S&P (1 Oct), the 6 Oct MPC."}
PROJ = "NBP July projection (8-9 Jul): central CPI 4.2% / 3.3% / 3.4% (2021-23), GDP 50% bands 4.1-5.8% (2021) and 4.2-6.5% (2022); the next projection comes with the 3 Nov MPC"
GDP = {'2021-08-31': "; Q2 GDP flash 10.9% y/y", '2021-09-01': "; Q2 GDP 11.1% y/y (second estimate, 31 Aug; investment only +5.0%)"}
ACT = {'2021-09-02': " PMI 56.0 (August; 56.5 expected).",
       '2021-09-20': " PMI 56.0 (Aug); wages +9.5% y/y (8.8% expected), employment +0.9%.",
       '2021-09-21': " PMI 56.0 (Aug); wages +9.5%; industry +13.2% y/y (13.8% expected), PPI 9.5% (a 10-year high).",
       '2021-09-22': " Wages +9.5%; industry +13.2%, PPI 9.5%; construction +10.2% (7.9% expected), retail sales +5.4% real.",
       '2021-09-24': " Wages +9.5%; industry +13.2%, PPI 9.5%; construction +10.2%, retail +5.4%; unemployment 5.8%; GUS consumer inflation expectations up."}
FISC = {'2021-08-31': "2021 budget law deficit PLN 82.3bn, MoF expects ~13bn (Skuza, 24 Aug); 2022 draft (24 Aug): central deficit 30bn, GG deficit 2.8% of GDP, gross needs 212.2bn; Polski Ład tax bill pending.",
        '2021-09-09': "2021 budget law deficit PLN 82.3bn, MoF expects ~13bn; 2022 draft: deficit 30bn, gross needs 212.2bn; Polski Ład tax bill adopted by the Sejm (8 Sep); Kościński: CPI ~4.3% at year-end, Q4 plan on 30 Sep.",
        '2021-09-13': "2021 budget law deficit PLN 82.3bn, MoF expects ~13bn; 2022 draft: deficit 30bn; Polski Ład tax bill adopted (8 Sep); PDP PLN 1,152bn and EDP 1,402bn at end-Q2 (10 Sep).",
        '2021-09-22': "2021 budget amendment (cabinet, 21 Sep): deficit PLN 40.4bn instead of 82.3bn, revenue +78bn; 2022 draft: deficit 30bn; PDP 1,152bn at end-Q2.",
        '2021-09-24': "2021 budget amendment (21 Sep): deficit 40.4bn instead of 82.3bn; central budget surplus PLN 43.4bn after August (23 Sep); 2022 draft: deficit 30bn.",
        '2021-09-29': "2021 budget amendment: deficit 40.4bn (from 82.3bn), surplus 43.4bn after August; 2022 budget bill (28 Sep): deficit max PLN 30.9bn, GG 2.8% of GDP, GG debt 56.6%; debt strategy 2022-25: PDP 43.8% of GDP in 2022.",
        '2021-09-30': "2021 budget amendment: deficit 40.4bn, surplus 43.4bn after August, tax revenue up to 55.7bn above plan (Skuza, 29 Sep); 2022 budget bill (28 Sep): deficit max PLN 30.9bn, GG 2.8% of GDP; debt strategy 2022-25: PDP 43.8% of GDP in 2022."}
RATING = "Ratings: Fitch A- stable (affirmed 27 Aug), S&P A- stable (review 1 Oct), Moody's A2 stable (review 29 Oct)."
QE = {'2021-08-31': "NBP QE: PLN 141.25bn bought since 2020 (POLGB 81.13bn, BGK 40.31bn, PFR 19.8bn); last outright 18 Aug only 1.05bn.",
      '2021-09-01': "NBP schedule (31 Aug): one outright purchase in September (15 Sep); QE PLN ~141bn since 2020, the 18 Aug operation only 1.05bn.",
      '2021-09-16': "NBP outright purchase (15 Sep): PLN 1.83bn bought (POLGB 0.43bn, BGK 1.40bn) of up to 10bn offered; Glapiński: QE de facto tapered."}

PLAN0 = ("MoF September plan (31 Aug): no sale auctions and no T-bills; two switch auctions, 2 Sep (settles 6 Sep) and 16 Sep (settles 20 Sep), selling OK0724 (new 3Y zero), PS1026, WZ1126, "
         "WZ1131 and DS0432 and buying back DS1021, PS0422 and OK0722; 2021 needs fully financed (Skuza).")
BGK = {'2021-09-01': " BGK: FPC tenders on 8 and 22 Sep (31 Aug).",
       '2021-09-08': " BGK FPC tender on 8 Sep (FPC0725, FPC0328, FPC0631, FPC1140; minimum PLN 1bn).",
       '2021-09-09': " BGK FPC tender (8 Sep): PLN 2.12bn sold (demand 2.30bn) plus 61m additional.",
       '2021-09-21': " BGK FPC tender (8 Sep): 2.12bn plus 61m; next tender 22 Sep: FPC0725, FPC0328, FPC0631, minimum PLN 1bn (20 Sep).",
       '2021-09-23': " BGK FPC tender (22 Sep): only PLN 0.66bn sold (offer >= 1bn, demand 0.75bn), after 2.12bn on 8 Sep.",
       '2021-09-28': " BGK FPC: 0.66bn on 22 Sep plus FPC0733 0.7bn sold off-auction (27 Sep), after 2.12bn on 8 Sep."}


def quasi_tk(R):
    return ["<b>FPC fixed lines trade ~{lo}-{hi}bp over the POLGB curve</b> (average {avg}bp); widest ASW {widest} at {widest_asw}bp. Same State Treasury guarantee as POLGBs.",
            "<b>Best pickup: {best}</b> ({best_sp}bp vs POLGB). The NBP buys FPC and PFR bonds under its asset-purchase programme"
            + (" (15 Sep: BGK 1.40bn of the 1.83bn bought)" if ge(R, '2021-09-16') else "") + ", which caps the spread; Catalyst liquidity is the cost.",
            "<b>Supply:</b>" + (latest(BGK, R) or " BGK sold PLN 0.60bn of FPC on 11 Aug (FPC0328, FPC0631) plus 0.11bn additional; September tenders are announced on 31 Aug."),
            "<b>Use auctions, not Catalyst:</b> trades are small retail lots and some lines (most PFR) go weeks or months without a print."]


def policy_block(R):
    C = CUT[R]
    w = FX[C]['wibor']
    fra = CV[R]['fra']
    x = round((fra['9x12'] - w['3m']) * 100 / 5) * 5
    pr = f"roughly {abs(x)}bp of NBP {'hikes' if x > 0 else 'cuts'}" if abs(x) >= 5 else "no net NBP move"
    fra_s = (f"FRAs at the {lab(C)} close (bid; 1x4 {fra['1x4']:.2f}, 3x6 {fra['3x6']:.2f}, 6x9 {fra['6x9']:.2f}, 9x12 {fra['9x12']:.2f} vs WIBOR 3M {w['3m']:.2f}, "
             f"reference 0.10%) price {pr} within 12 months.")
    v, m = latest(CPI, R)
    cpi_s = f"Latest CPI {v}% y/y: {m}."
    txt = " ".join(t for t in (fra_s, latest(MPCV, R) or "The MPC held at 0.10% on 8 Jul; the next decision is due on 8 Sep.", cpi_s, latest(BANKS, R)) if t)
    nxt = "MPC next: 6 Oct" if ge(R, '2021-09-09') else "MPC next: 8 Sep"
    return dict(nbp_reference=0.10, next_mpc_label=nxt, pricing_text=txt, risk_text=RISK[R]), x, pr


def plan_block(R):
    plan = PLAN0
    if ge(R, '2021-09-03'):
        plan += " " + sw_txt('2021-09-02')
    if ge(R, '2021-09-15') and not ge(R, '2021-09-17'):
        plan += " 16 Sep switch offer (14 Sep): sells OK0724, PS1026, WZ1126, WZ1131, DS0432; buys back DS1021, PS0422, OK0722."
    if ge(R, '2021-09-17'):
        plan += " " + sw_txt('2021-09-16') + " 2022 needs ~6% prefinanced (MoF, 16 Sep)."
    if ge(R, '2021-09-24'):
        plan += " PP0931: PLN 3bn non-marketable floater sold at par to the Bank Guarantee Fund (22 Sep; not a market auction)."
    plan += latest(BGK, R) or ""
    plan += " The Q4/October plan is due on 30 Sep." if ge(R, '2021-09-17') else ""
    if ge(R, '2021-09-29'):
        plan += " GPWB communique (28 Sep): PS0422 leaves TBSP.Index from the 30 Sep change; unit changes in PS1026 and OK0722 follow the switches."
    left = [s for s, d in (('2 Sep', '2021-09-02'), ('16 Sep', '2021-09-16')) if R <= d]
    timing = ("Since August every MoF auction is a switch (no new cash supply; buybacks of 2021-22 maturities), so net supply is close to zero. "
              + (f"Remaining September switch slots: {', '.join(left)}. " if left else "September supply is done (two switches, net +0.4bn); the Q4/October plan is due on 30 Sep. ")
              + ("Next MPC 6 Oct (decision); hike bets moved to Q1 2022 after Glapiński's 9 Sep conference." if ge(R, '2021-09-10')
                 else ("Next MPC 6 Oct; the 8 Sep decision was a hold." if ge(R, '2021-09-09') else "Next MPC 8 Sep (decision; Governor's conference 9 Sep 15:00).")))
    ev = [A('2021-09-01', 'Data', 'Manufacturing PMI (August)', 'Consensus 56.5-57.4.', 'PAP weekly, 30 Aug'),
          A('2021-09-02', 'Auction', 'MoF switch auction', 'Sells OK0724, PS1026, WZ1126, WZ1131, DS0432; buys back DS1021, PS0422, OK0722.' if ge(R, '2021-09-01') else 'Q3 calendar slot.',
            'MoF September plan, 31 Aug' if ge(R, '2021-09-01') else 'MoF Q3 plan, 30 Jun'),
          A('2021-09-03', 'Data', 'US payrolls (August)', '', 'BLS calendar'),
          A('2021-09-08', 'MPC', 'MPC decision', 'Hold expected.', 'NBP 2021 MPC schedule'),
          A('2021-09-08', 'Auction', 'BGK FPC tender', 'Minimum PLN 1bn.', 'BGK/PAP, 31 Aug'),
          A('2021-09-09', 'MPC', 'Glapiński press conference', '15:00.', 'NBP, 6 Sep'),
          A('2021-09-09', 'CB', 'ECB decision', 'PEPP pace in focus.', 'ECB calendar'),
          A('2021-09-14', 'Data', 'US CPI (August)', '', 'BLS calendar'),
          A('2021-09-15', 'Data', 'GUS final August CPI', 'Flash 5.4%.', 'GUS calendar'),
          A('2021-09-15', 'NBP', 'NBP outright purchase (POLGB/BGK/PFR)', '', 'NBP schedule, 31 Aug'),
          A('2021-09-16', 'Data', 'NBP core inflation (August)', '', 'NBP calendar'),
          A('2021-09-16', 'Auction', 'MoF switch auction', 'Sells OK0724, PS1026, WZ1126, WZ1131, DS0432; buys back DS1021, PS0422, OK0722.' if ge(R, '2021-09-15') else 'Second September switch (plan).',
            'MoF offer, 14 Sep' if ge(R, '2021-09-15') else 'MoF September plan, 31 Aug'),
          A('2021-09-17', 'Data', 'GUS August wages and employment', '', 'GUS calendar'),
          A('2021-09-20', 'Data', 'GUS August industry and PPI', '', 'GUS calendar'),
          A('2021-09-21', 'Data', 'GUS August construction and retail sales', '', 'GUS calendar'),
          A('2021-09-21', 'CB', 'MNB decision', '', 'MNB calendar'),
          A('2021-09-22', 'CB', 'FOMC decision (21-22 Sep)', 'Taper signal in focus.', 'Fed calendar'),
          A('2021-09-22', 'Auction', 'BGK FPC tender', 'FPC0725, FPC0328, FPC0631, minimum PLN 1bn.' if ge(R, '2021-09-21') else '', 'BGK, 20 Sep' if ge(R, '2021-09-21') else 'BGK/PAP, 31 Aug'),
          A('2021-09-23', 'CB', 'BoE decision', '', 'BoE calendar'),
          A('2021-09-26', 'Politics', 'German federal election', '', 'Bundestag'),
          A('2021-09-30', 'Index', 'TBSP.Index periodic portfolio change',
            'Communique (28 Sep): PS0422 leaves.' if ge(R, '2021-09-29') else 'Communique ~28 Sep.', 'GPW Benchmark' + (', 28 Sep' if ge(R, '2021-09-29') else ' rules')),
          A('2021-09-30', 'Auction', 'MoF Q4 / October supply plan', '', 'MoF (Kościński, 8 Sep)'),
          A('2021-09-30', 'MPC', 'Minutes of the 8 Sep MPC meeting', '', 'NBP'),
          A('2021-09-30', 'CB', 'CNB decision', '', 'CNB calendar'),
          A('2021-10-01', 'Data', 'GUS September flash CPI', '', 'GUS calendar'),
          A('2021-10-01', 'Rating', "S&P review of Poland (A-, stable)", 'After the close.', 'MoF rating calendar'),
          A('2021-10-06', 'MPC', 'MPC decision', '', 'NBP 2021 MPC schedule'),
          A('2021-10-29', 'Rating', "Moody's review of Poland (A2, stable)", '', 'MoF rating calendar')]
    if ge(R, '2021-09-27'):
        ev.append(A('2021-09-28', 'MPC', 'Non-decision MPC meeting', '', 'NBP, 24 Sep'))
    if ge(R, '2021-09-29'):
        ev.append(A('2021-09-30', 'Court', 'Constitutional Tribunal ruling on EU-law primacy (adjourned to 30 Sep)', '', 'PAP, 22 Sep'))
    ev = sorted([e for e in ev if e['date'] >= R], key=lambda e: (e['date'], e['type']))
    return dict(plan_text=plan, timing_text=timing, events=ev)


def macro_block(R):
    C = CUT[R]
    v, m = latest(CPI, R)
    proj = PROJ + latest(GDP, R) + "."
    frisk = ("2021 needs fully financed after the switches; 2022 pre-financing "
             + latest({'2021-08-31': "8.5bn (19 Aug)", '2021-09-03': "~5% (2 Sep)", '2021-09-09': "~10% (Kościński, 8 Sep)", '2021-09-17': "~6% after the 16 Sep switch (MoF)"}, R)
             + ". " + latest(QE, R) + " " + RATING)
    base = (("The NBP held at 0.10% on 8 Sep (next decision 6 Oct)" if ge(R, '2021-09-09') else "The NBP held at 0.10% on 8 Jul (next decision 8 Sep)")
            + f"; CPI {v}% y/y ({m.split(' (')[0]}). " + PD[R] + (latest(ACT, R) or ""))
    return dict(cpi=dict(v=v, m=m), projection_text=proj, fiscal_text=latest(FISC, R), fiscal_risk_text=frisk, backdrop_text=base)


if __name__ == '__main__':
    from wk_sep21_global import core_blocks, base_core
    OUT = {}
    for R in DAYS:
        C = CUT[R]
        pol, x, pr = policy_block(R)
        cp, cc, note, ctext = core_blocks(R, C, x, pr, CV[R])
        au = {"MoF auctions & switch results": dict(as_of=latest({'2021-09-01': "19 Aug 2021 switch", '2021-09-03': "2 Sep 2021 switch", '2021-09-17': "16 Sep 2021 switch"}, R),
                                                    published="auction days (same-day MoF/PAP/ISBnews releases)", source="MoF wholesale-bond database; MoF/PAP/ISBnews communiques",
                                                    note="September plan (31 Aug): two switches (2 and 16 Sep), no sales, no T-bills. MoF offers used only from their first dated mention."
                                                    + (" PP0931 (22 Sep, BFG only) is not a market operation." if ge(R, '2021-09-24') else "")),
              "NBP rates, MPC comments, 2021 MPC schedule": dict(as_of=("8 Sep 2021 decision (hold)" if ge(R, '2021-09-09') else "8 Jul 2021 decision (hold)") + "; comments to " + WIN[R],
                                                                 published="<= " + WIN[R].split('-')[-1], source="NBP/MPC; PAP Biznes, ISBnews, press interviews (first dated mention)", note=""),
              "CPI, core CPI, GDP, NBP projection": dict(as_of=latest({'2021-09-01': "Aug 2021 CPI flash; Q2 GDP (31 Aug)", '2021-09-16': "Aug 2021 CPI final; core Jul",
                                                                       '2021-09-17': "Aug 2021 CPI final; core Aug"}, R) + "; NBP July projection",
                                                         published=latest({'2021-09-01': "31 Aug", '2021-09-16': "31 Aug, 15 Sep", '2021-09-17': "31 Aug, 15-16 Sep"}, R), source="GUS, NBP", note="")}
        au["Index portfolios"] = dict(as_of="31 Aug 2021 change (holdings 26 Aug)", published="27 Aug 2021 (PDF 17:52)", source="GPW Benchmark 'TBSP.Index (Komunikat)'",
                                      note="No entries or exits; unit changes in OK0423, OK0722, PS0422, PS1026. TBSP 1-3Y / 1-4Y buckets are replicas (GPW Benchmark published no sub-index in 2021)."
                                      + (" The 30 Sep communique (28 Sep: PS0422 leaves) is quoted in text only." if ge(R, '2021-09-29') else ""))
        au["WZ coupons"] = dict(as_of="periods in force: 0.25% on all WZ lines (25 May-25 Nov and 25 Jul 2021-25 Jan 2022)", published="MoF rate notices 20 May and 22 Jul 2021",
                                source="MoF; floaters_master.json (session D)", note="No WZ reset in September; next notices ~18-22 Nov (25 Nov period).")
        nfa = dict(input=f"New facts {WIN[R]} 2021", as_of=WIN[R], published=WIN[R],
                   source="PAP Biznes (strefainwestorow.pl), ISBnews (inwestycje.pl), MoF, NBP, GUS, BGK, GPW Benchmark, Santander daily, Eurostat, BLS, ECB/Fed/BoE/CNB/MNB, rating agencies, bank research",
                   note="Facts placed in the window they were first published; PAP/ISBnews times are upper bounds.")
        od = dict(policy={'nbp_reference': 0.10, 'nbp_deposit': 0.00, 'nbp_lombard': 0.50,
                          'last_change': "28 May 2020 (-40bp to 0.10%, eff. 29 May 2020); held since" + (", incl. 8 Sep 2021" if ge(R, '2021-09-09') else ""),
                          'next_mpc': "2021-10-06" if ge(R, '2021-09-09') else "2021-09-08"},
                  facts=dict(policy=pol, macro=macro_block(R), calendar=plan_block(R), core_policy={'_replace': True, '_value': cp}, core_cpi={'_replace': True, '_value': cc},
                             core_policy_note=note, core_text=ctext),
                  quasi_takeaways=quasi_tk(R), audit_updates=au, new_facts_audit=nfa, mof_ops_add=mof_add(R))
        OUT[R] = od
    json.dump(OUT, open(M / 'facts_days.json', 'w'), indent=1, ensure_ascii=False)
    json.dump(base_core(), open(M / 'seed/base_core_2021-08-31.json', 'w'), indent=1, ensure_ascii=False)
    print('ok', len(OUT))
