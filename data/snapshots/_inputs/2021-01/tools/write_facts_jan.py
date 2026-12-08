"""Per-day point-in-time narrative for the 30 Dec 2020 entry report and the 4-29 Jan 2021 reports -> 2021-01/facts_days.json
(merged into the day specs by build_specs_jan.py) and the facts part of the seed spec (write_seed_jan.py uses facts_for('2020-12-30')).
Every statement sits in the window in which it was first published (research/facts_poland_1/2.json, facts_global_1/2.json, notes_*.md).
Placements decided here (strict rule, "if unsure, leave it out of the earlier window"):
 - Glapinski's "further cut possible in Q1" interview preview (NBP site, evening of 29 Dec, time unknown; first timed PAP item 30 Dec 08:44)
   -> R 4 Jan, not the 30 Dec entry report.
 - MoF January plan / Q1 plan / 2021 calendar (31 Dec 12:22) -> R 4 Jan; 7 Jan offer (ISBnews 4 Jan 15:14) -> R 5 Jan; results -> R 8 Jan;
   22 Jan offer (ISBnews 20 Jan 15:12) -> R 21 Jan; results (22 Jan 13:51) -> R 25 Jan.
 - NBP purchase of 20 Jan (date known from the 31 Dec schedule; results 20 Jan) -> R 21 Jan.
 - WZ Jan/Jul lines: coupon 0.25% for 25 Jan-25 Jul 2021 (MoF notice 20 Jan 13:01) quoted from R 21 Jan, applied in the floater engine from
   R 26 Jan (C 25 Jan = first day of the period); WZ0121 redeemed 25 Jan.
 - MPC: one-day meeting 13 Jan (hold; statement adds FX interventions) -> R 14 Jan; Glapinski conference 15 Jan 16:00 -> R 18 Jan.
Run from the repo root: python data/snapshots/_inputs/2021-01/tools/write_facts_jan.py"""
import copy
import json
import pathlib

REPO = pathlib.Path(__file__).resolve().parents[5]
J = REPO / 'data/snapshots/_inputs/2021-01'
RS = J / 'research'
FX = json.load(open(RS / 'fixings.json'))['by_date']
CV = {**json.load(open(RS / 'curves_pap_1.json')), **json.load(open(RS / 'curves_pap_2.json'))}
P1, P2 = json.load(open(RS / 'facts_poland_1.json')), json.load(open(RS / 'facts_poland_2.json'))
G1, G2 = json.load(open(RS / 'facts_global_1.json')), json.load(open(RS / 'facts_global_2.json'))
MOF = json.load(open(REPO / 'data/snapshots/_inputs/2021-master/mof_operations_master.json'))
CAL = {r['R']: r for r in json.load(open(REPO / 'data/snapshots/_inputs/2021-master/calendar_2021.json'))['reports']}

DAYS = sorted(CV)  # '2020-12-30' + 19 January reports
WIN = {'2020-12-30': '29 Dec', '2021-01-04': '30 Dec-3 Jan', '2021-01-05': '4 Jan', '2021-01-07': '5-6 Jan', '2021-01-08': '7 Jan', '2021-01-11': '8-10 Jan',
       '2021-01-12': '11 Jan', '2021-01-13': '12 Jan', '2021-01-14': '13 Jan', '2021-01-15': '14 Jan', '2021-01-18': '15-17 Jan', '2021-01-19': '18 Jan',
       '2021-01-20': '19 Jan', '2021-01-21': '20 Jan', '2021-01-22': '21 Jan', '2021-01-25': '22-24 Jan', '2021-01-26': '25 Jan', '2021-01-27': '26 Jan',
       '2021-01-28': '27 Jan', '2021-01-29': '28 Jan'}
ge = lambda R, d: R >= d


def latest(dct, R):
    k = max([kk for kk in dct if R >= kk], default=None)
    return dct[k] if k else None


def lab(C):
    import datetime as dt
    d = dt.date.fromisoformat(C)
    return f"{d.day} {d:%b}"


A = lambda d, ty, ti, no='', sd='': dict(date=d, type=ty, title=ti, note=no, source_date=sd)

# ------------------------------------------------------------------ Polish digest (window text); 30 Dec preview moved to 4 Jan
PL = {**P1['digest'], **P2['digest']}
_prev = ("In the evening NBP posted a preview of a Glapinski interview: rates appropriate but a further cut 'possible in Q1 2021' - a surprise vs "
         "the consensus of stable rates to mid-2022. ")
assert _prev in PL['2020-12-30']
PL['2020-12-30'] = PL['2020-12-30'].replace(_prev, '')
PL['2021-01-04'] = PL['2021-01-04'].replace("30 Dec-3 Jan: dovish shock - ",
                                            "29 Dec (evening)-3 Jan: dovish shock - an NBP preview of a Glapinski interview said a further cut is 'possible in Q1 2021' (consensus: stable rates to mid-2022); ")
GD = {**G1['digest'], **G2['digest']}
GLOB = {**G1['glob'], **G2['glob']}
FED = {**G1['fed_pricing_by_R'], **G2['fed_pricing_by_R']}
ECB = {**G1['ecb_pricing'], **G2['ecb_pricing']}
BOE = {**G1['boe_pricing'], **G2['boe_pricing']}
for R in DAYS:
    assert R in PL and R in GD and R in GLOB, R

# ------------------------------------------------------------------ MoF operations (master rows, same-day results confirmed by ISBnews/PAP)
JAN_OPS = [o for o in MOF if '2021-01-01' <= o['date'] <= '2021-01-28']


def op_tot(d):
    a = [o for o in JAN_OPS if o['date'] == d and o['op'] == 'AS'][0]
    s = [o for o in JAN_OPS if o['date'] == d and o['op'] == 'SD'][0]
    return a, sum(l['sold'] for l in a['lines']), sum(l['demand'] or 0 for l in a['lines']), sum(l['sold'] for l in s['lines'])


def sale_txt(d):
    a, sold, dem, sd = op_tot(d)
    ls = {l['series']: l for l in a['lines'] if l['sold']}
    ys = ", ".join(f"{s} {ls[s]['sold']/1000:.2f}bn at {ls[s]['avg_yld']:.3f}%" for s in ('OK0423', 'PS0425', 'DS1030') if s in ls)
    fl = " and ".join(f"{s} {ls[s]['sold']/1000:.2f}bn" for s in ('WZ1126', 'WZ1131') if s in ls)
    return (f" {int(d[8:])} Jan sale: PLN {sold/1000:.2f}bn vs {dem/1000:.2f}bn demand (cover {dem/sold:.2f}) plus {sd/1000:.2f}bn additional; {ys}"
            + (f"; floaters {fl}" if fl else "") + ".")


# ------------------------------------------------------------------ texts that change with the window
POLICY_LINES = {
    '2020-12-30': "The MPC has kept the reference rate at 0.10% since 29 May 2020 and in December again judged rates appropriate (Glapinski, 10 Dec: 'for a very long time'); the NBP intervened to weaken the zloty on 18 Dec. Lon (28 Dec): rates should stay at the current level in 2021; Hardt and Gatnar talk of a cautious normalisation later.",
    '2021-01-04': "Glapinski (NBP preview, 29 Dec evening): a further cut is 'possible in Q1 2021'; zloty appreciation creates room for 'decisive interventions'. Sura and Zyzynski (cut to zero 'advisable') lean dovish, Ancyparowicz ties cuts to the zloty, Gatnar opposes. Next decision 13 Jan (one-day meeting).",
    '2021-01-05': "Glapinski (29 Dec preview): a Q1 cut possible; Lon (4 Jan): a cut possible this year, prepare for more FX interventions. mBank and Credit Agricole see a cut to 0% (January/Q1); Pekao: cuts would not help.",
    '2021-01-07': "Full Glapinski interview (5 Jan): base case stable rates; a Q1 cut only on a third wave or inflation falling below target; the March projection is key; the NBP has been buying FX since mid-December. Ancyparowicz: the MPC reviews analyses on 13 Jan.",
    '2021-01-08': "Glapinski (5 Jan): base case stable rates, a Q1 cut only on a third wave; December flash CPI 2.3% (2.6% expected) adds to the dovish case; PKO sees no MPC change in 2021.",
    '2021-01-12': "Santander (11 Jan): FRAs price ~50% of a 10bp cut on 13 Jan and almost a full cut by end-Q1; Morgan Stanley's base case is a cut to zero in Q1; the MPC decides on 13 Jan (one-day meeting, no press conference).",
    '2021-01-14': "The MPC held on 13 Jan (reference 0.10%, as all 20 surveyed economists expected); the statement newly says the NBP 'may also use FX interventions' to strengthen easing and keeps buying bonds; no cut signal. Credit Agricole still sees a 10bp cut in March; PKO: rates flat to 2022.",
    '2021-01-18': "The MPC held on 13 Jan; Glapinski (15 Jan conference): cuts, even below zero, only in a radical deterioration; base case no change and CPI at target; the NBP is ready to resume large bond buying and further FX intervention. December minutes: weak-zloty wording kept.",
    '2021-01-19': "The MPC held on 13 Jan; Glapinski (15 Jan): cuts only in a radical deterioration. Lon: rates flat to 2022, a Q1 cut if GDP is worryingly weak; Hardt: normalise later via the reserve requirement; ING puts 40% on a 10bp Q1 cut.",
    '2021-01-22': "The MPC held on 13 Jan; Glapinski (15 Jan): cuts only in a radical deterioration. Hardt (21 Jan): no room to cut; Sura: no hikes during QE; Kochalski: stable rates until recovery is sustainable; Gatnar: CPI back to ~3%.",
    '2021-01-27': "The MPC held on 13 Jan; Glapinski (15 Jan): cuts only in a radical deterioration. Lon (25 Jan): no cut needed to 2022; Zubelewicz (26 Jan): hike odds zero, a governor-proposed cut would pass; Ancyparowicz: no reason to cut now.",
}
RISK = {
    '2020-12-30': "Risks: renewed NBP FX intervention (EUR/PLN 4.57, 29 Dec), the MoF January plan and 2021 calendar (due by year-end), the Georgia runoffs (5 Jan), the 13 Jan MPC and the national quarantine to 17 Jan.",
    '2021-01-04': "Cut talk and FX interventions dominate; risks: the 7 Jan sale (4-6bn) and December flash CPI (7 Jan), the Georgia runoffs (5 Jan), the 13 Jan MPC and core yields (UST10 near 1%).",
    '2021-01-07': "UST10 broke above 1% on the Georgia result; risks: the 7 Jan sale (PLN 4-6bn), December flash CPI (7 Jan, 2.6% expected), US payrolls (8 Jan) and the 13 Jan MPC (cut debate).",
    '2021-01-08': "The 7 Jan sale went well (cover 1.93) and flash CPI surprised lower (2.3%); risks: EUR/PLN below 4.50 (more intervention?), US reflation (UST10 >1.05%), the 13 Jan MPC.",
    '2021-01-12': "FRAs price a January cut at ~50%; risks: the 13 Jan MPC (hold or 10bp cut), US CPI (13 Jan), the PFR 5bn issue (15 Jan), core yields (UST10 ~1.13%).",
    '2021-01-14': "The MPC held without a cut signal; risks: Glapinski's 15 Jan conference, final CPI and December minutes (15 Jan), the 20 Jan NBP purchase and the 22 Jan sale (5-9bn).",
    '2021-01-18': "Glapinski kept cuts as a tail option; risks: core CPI (18 Jan), the 20 Jan NBP purchase, the 22 Jan sale (5-9bn), December wages and industry (21-25 Jan), US inauguration (20 Jan), the ECB (21 Jan).",
    '2021-01-21': "The NBP bought 1.49bn (PFR0827 0.93bn) and the MoF offers 6-8bn on 22 Jan; risks: the sale, December wages and industry, the ECB (21 Jan), core yields.",
    '2021-01-22': "December wages surprised up (+6.6%); asset swaps near zero (Santander); risks: the 22 Jan sale (6-8bn), industry (25 Jan), the FOMC (27 Jan), vaccine supply cuts.",
    '2021-01-25': "The 22 Jan sale was strong (cover 1.95, DS1030 a record-low 1.20%); risks: industry (25 Jan), the FOMC (27 Jan), the zloty near 4.54-4.56, the 2020 GDP flash (29 Jan).",
    '2021-01-26': "Industry surprised up (+11.2%); risks: the FOMC (27 Jan), EUR/PLN drifting to 4.56, the 2020 GDP flash (29 Jan), the February plan (end-January), restrictions after 31 Jan.",
    '2021-01-28': "The FOMC held, no taper talk; a risk-off equity day (S&P -2.6%); risks: the zloty (EUR/PLN 4.55-4.56), the 2020 GDP flash (29 Jan), the February plan and the 3 Feb MPC.",
    '2021-01-29': "Bonds firm, zloty weak; risks: the 2020 GDP flash (29 Jan, ~-2.7% expected), the MoF February plan and BGK calendar (29 Jan), the TBSP change (29 Jan), the 3 Feb MPC.",
}
BACK0 = {
    '2020-12-30': "The NBP has held the reference rate at 0.10% since 29 May 2020 and buys POLGBs and State-Treasury-guaranteed BGK/PFR bonds (PLN 107.1bn since March 2020); November CPI 3.0% (core 4.3%); Q3 GDP -1.5% y/y. Ratings: Moody's A2, S&P A-, Fitch A-, all stable.",
    '2021-01-08': "The NBP is at 0.10% (decision 13 Jan) with asset purchases (107.1bn) and FX interventions; December flash CPI 2.3%; Q3 GDP -1.5% y/y. Ratings: Moody's A2, S&P A-, Fitch A-, all stable.",
    '2021-01-14': "The NBP held at 0.10% on 13 Jan and may use FX interventions; December flash CPI 2.3%; Q3 GDP -1.5% y/y. Ratings: Moody's A2, S&P A-, Fitch A-, all stable.",
    '2021-01-18': "The NBP held at 0.10% on 13 Jan; December CPI 2.4% (final); Q3 GDP -1.5% y/y; 2020 GDP flash due 29 Jan. Ratings: Moody's A2, S&P A-, Fitch A-, all stable.",
    '2021-01-21': "The NBP held at 0.10% on 13 Jan and bought 1.49bn of bonds on 20 Jan (108.6bn since March 2020); December CPI 2.4%, core 3.7%. Ratings: Moody's A2, S&P A-, Fitch A-, all stable.",
}
FISCAL = {
    '2020-12-30': "2021 budget law (Sejm, 17 Dec): state budget deficit PLN 82.3bn (Senate stage in January); 2020 amended deficit cap 109.3bn, deficit after November ~13bn; Skuza (22 Dec): the 2020 deficit probably below 100bn. Off-budget: the BGK COVID-19 Fund (FPC debt ~82bn at end-September) and PFR shields (Shield 2.0 ~20bn of bonds by April).",
    '2021-01-12': "2021 budget law: deficit PLN 82.3bn (Senate amendments pending); Skuza (11 Jan): the 2020 budget deficit closer to 90bn (cap 109.3bn). Off-budget: BGK COVID-19 Fund and PFR Shield 2.0 (~20bn of bonds by April).",
    '2021-01-15': "2021 budget law: deficit PLN 82.3bn (Senate adopted >100 amendments on 12 Jan); Koscinski (14 Jan): 2020 budget deficit maybe below 90bn, GG deficit below 10% of GDP. Off-budget: BGK COVID-19 Fund and PFR Shield 2.0 (PFR 5bn issue on 15 Jan).",
    '2021-01-20': "2021 budget: deficit PLN 82.3bn (Sejm vote on Senate amendments pending); Jan-Nov 2020 budget deficit 13.2bn (final); 2020 deficit seen near 90bn vs a 109.3bn cap. Off-budget: PFR issued 5.25bn PFR0827 on 15 Jan.",
    '2021-01-22': "2021 budget: deficit PLN 82.3bn (the Sejm rejected most Senate amendments on 21 Jan); Jan-Nov 2020 deficit 13.2bn; State Treasury debt ~1,097.5bn at end-2020; Eurostat Q3 GG debt 56.7% of GDP.",
    '2021-01-27': "2021 budget: deficit PLN 82.3bn (awaiting the President); Fitch's Ramakrishnan (26 Jan): GG deficit 4.9% of GDP in 2021, 3.1% in 2022, consolidation after the pandemic; State Treasury debt ~1,097.5bn at end-2020.",
    '2021-01-29': "The President signed the 2021 budget (28 Jan; deficit PLN 82.3bn); Fitch (26 Jan): GG deficit 4.9% of GDP in 2021; State Treasury debt ~1,097.5bn at end-2020.",
}
FRISK = {
    '2020-12-30': "2021 pre-financing ~14% after the December switch (MoF, 11 Dec); budget accounts 113.2bn at end-November; non-residents hold 131.3bn (16.9%, October). Moody's A2, S&P A-, Fitch A- (all stable); 2021 reviews: Fitch 19 Mar, S&P 2 Apr, Moody's 30 Apr.",
    '2021-01-04': "MoF (31 Dec): more than 30% of 2021 borrowing needs pre-financed, accounts >60bn; Q1 4-5 sales for 25-35bn, switches only in February-March, no T-bills; non-residents 132.3bn (17.0%, November). Moody's A2, S&P A-, Fitch A- (stable); reviews: Fitch 19 Mar, S&P 2 Apr, Moody's 30 Apr.",
    '2021-01-08': "2021 needs ~38% financed after the 7 Jan sale; accounts 70.4bn at end-2020, 132.4bn maturing in 2021. Moody's A2, S&P A-, Fitch A- (stable); reviews: Fitch 19 Mar, S&P 2 Apr, Moody's 30 Apr.",
    '2021-01-25': "2021 needs ~42% financed after the 22 Jan sale (MoF); FX on budget accounts EUR 8.82bn at end-December. Moody's A2, S&P A-, Fitch A- (stable); reviews: Fitch 19 Mar, S&P 2 Apr, Moody's 30 Apr.",
}
PROJ = {
    '2020-12-30': "NBP November 2020 projection (central): CPI 3.4% / 2.6% / 2.7% (2020-22), core 3.9 / 2.8 / 3.0, GDP -3.5% / +3.1% / +5.7%; risks tilted down; the next projection comes in March.",
    '2021-01-20': "NBP November 2020 projection (central): CPI 2.6% / 2.7% (2021-22), GDP -3.5% / +3.1% / +5.7% (2020-22); NBP forecaster survey (19 Jan): CPI 2.5% in 2021, GDP -3.0% (2020), +3.8% (2021); 2020 GDP flash due 29 Jan.",
    '2021-01-26': "NBP November 2020 projection (central): CPI 2.6% / 2.7% (2021-22), GDP +3.1% in 2021; NBP forecaster survey (19 Jan): GDP -3.0% (2020), +3.8% (2021); 2020 GDP now seen -2.6/-2.8% after December industry (flash 29 Jan).",
}
PLAN = {
    '2020-12-30': "MoF: the January supply plan, Q1 plan and 2021 auction calendar are due by year-end; Q4 2020 was covered by switches (11 Dec: 4.45bn sold, 4.41bn of 2021 maturities bought back). BGK: FPC tenders 9 and 17 Dec; PFR: PFR0927 2bn (14 Dec), PF10927 0.9bn (23 Dec).",
    '2021-01-04': "MoF January plan (31 Dec): sale auctions on 7 Jan (PLN 4-6bn) and 22 Jan (PLN 5-9bn) in OK0423, PS0425, DS1030, WZ1126 and WZ1131; Q1: 4-5 sales for 25-35bn, switches only in February-March, no T-bills. NBP: one purchase operation on 20 Jan. BGK: no FPC auctions in January.",
}
TIMING = "The 2021 auction study has only the Aug-Dec 2020 history (switch-only Q4); treat auction-day patterns as indicative. "


def plan_text(R):
    t = latest(PLAN, R)
    if R in ('2021-01-05', '2021-01-07'):
        t += " 7 Jan offer (4 Jan): PLN 4-6bn in OK0423, PS0425, DS1030, WZ1126 and WZ1131."
    if ge(R, '2021-01-08'):
        t += sale_txt('2021-01-07')
    if R in ('2021-01-12', '2021-01-13', '2021-01-14', '2021-01-15'):
        t += " PFR: 5bn 7-year issue on 15 Jan (Borys, 11 Jan)."
    if ge(R, '2021-01-18'):
        t += " PFR issued 5.25bn of PFR0827 (7Y, 1.375%) on 15 Jan."
    if R in ('2021-01-21', '2021-01-22'):
        t += " 22 Jan offer (20 Jan): PLN 6-8bn in OK0423, PS0425, DS1030, WZ1126 and WZ1131."
    if ge(R, '2021-01-21'):
        t += " NBP purchase (20 Jan): 1.49bn bought of 2.95bn offered by banks (PFR0827 0.93bn, PS0425 0.31bn, DS1030 0.25bn); programme 108.6bn."
    if ge(R, '2021-01-25'):
        t += sale_txt('2021-01-22') + " 2021 needs ~42% financed."
    if ge(R, '2021-01-28'):
        t += " The February plan and BGK calendar are due ~29 Jan."
    return t


def timing_text(R):
    left = [s for s, d in (('7 Jan', '2021-01-07'), ('22 Jan', '2021-01-22')) if R <= d]
    t = TIMING
    if not ge(R, '2021-01-04'):
        t += "January sales: dates come with the MoF plan (due by year-end)."
    elif left:
        t += f"Remaining January sales: {', '.join(left)}."
    else:
        t += "January supply is done (7 and 22 Jan: PLN 14.0bn plus 1.62bn additional); the February plan is due ~29 Jan."
    t += (" MPC 13 Jan (one-day meeting): a hold is the consensus, a 10bp cut partly priced." if not ge(R, '2021-01-14')
          else " Next MPC 3 Feb: a hold is the consensus.")
    return t


def events(R):
    ev = []
    if not ge(R, '2021-01-14'):
        ev.append(A('2021-01-13', 'MPC', 'MPC decision (one-day meeting)', 'Hold expected; a 10bp cut partly priced.' if ge(R, '2021-01-04') else 'Hold expected.', 'NBP 2021 schedule (10 Dec)'))
    if ge(R, '2021-01-04'):
        ev += [A('2021-01-07', 'Auction', 'MoF sale auction PLN 4-6bn', 'OK0423, PS0425, DS1030, WZ1126, WZ1131.', 'MoF offer, 4 Jan' if ge(R, '2021-01-05') else 'MoF January plan, 31 Dec'),
               A('2021-01-22', 'Auction', 'MoF sale auction PLN ' + ('6-8bn' if ge(R, '2021-01-21') else '5-9bn'), 'OK0423, PS0425, DS1030, WZ1126, WZ1131.', 'MoF offer, 20 Jan' if ge(R, '2021-01-21') else 'MoF January plan, 31 Dec'),
               A('2021-01-20', 'NBP', 'NBP structural bond purchase', 'Lines and size on the day.', 'NBP January schedule, 31 Dec')]
    else:
        ev.append(A('2020-12-31', 'Auction', 'MoF January plan, Q1 plan and 2021 calendar', 'Due by year-end.', 'MoF practice'))
    ev += [A('2021-01-04', 'Data', 'Manufacturing PMI (December)', '51.6 expected.', 'IHS Markit calendar'),
           A('2021-01-05', 'Event', 'US Georgia Senate runoffs', 'Control of the Senate.', 'US calendar'),
           A('2021-01-07', 'Data', 'GUS December flash CPI', '2.6% expected.' if ge(R, '2021-01-04') else '', 'GUS calendar'),
           A('2021-01-08', 'Data', 'US December payrolls', '', 'BLS calendar'),
           A('2021-01-13', 'Data', 'NBP November current account; US December CPI', '', 'NBP/BLS calendars'),
           A('2021-01-15', 'Data', 'GUS final December CPI; MPC December minutes', '', 'GUS/NBP calendars'),
           A('2021-01-18', 'Data', 'NBP core inflation (December)', '', 'NBP calendar'),
           A('2021-01-20', 'Event', 'US presidential inauguration', '', 'US calendar'),
           A('2021-01-21', 'CB', 'ECB decision', 'No change expected.', 'ECB calendar'),
           A('2021-01-21', 'Data', 'GUS December wages and employment', '', 'GUS calendar'),
           A('2021-01-22', 'Data', 'GUS December retail sales, construction, PPI', '', 'GUS calendar'),
           A('2021-01-25', 'Data', 'GUS December industrial output', '', 'GUS calendar'),
           A('2021-01-25', 'Cash flow', 'WZ0121 redemption; WZ Jan/Jul coupon reset', 'New coupon 0.25% (MoF, 20 Jan).' if ge(R, '2021-01-21') else 'WIBOR 6M average of 18-20 Jan.',
             'MoF notice, 20 Jan' if ge(R, '2021-01-21') else 'bond terms'),
           A('2021-01-26', 'CB', 'MNB decision', '', 'MNB calendar'),
           A('2021-01-27', 'CB', 'FOMC decision (26-27 Jan)', 'No change expected.', 'Fed calendar'),
           A('2021-01-29', 'Data', 'GUS 2020 GDP flash', '~-2.7% expected.' if ge(R, '2021-01-29') else '', 'GUS calendar'),
           A('2021-01-29', 'Index', 'TBSP.Index periodic portfolio change', 'Communique (27 Jan): PS0425 and DS1030 units up; no entries or exits.' if ge(R, '2021-01-28') else 'After the 29 Jan session.',
             'GPW Benchmark' + (', 27 Jan' if ge(R, '2021-01-28') else ' rules')),
           A('2021-02-03', 'MPC', 'MPC decision', 'Hold expected.' if ge(R, '2021-01-14') else '', 'NBP 2021 schedule'),
           A('2021-02-04', 'CB', 'BoE and CNB decisions', '', 'BoE/CNB calendars')]
    if R in ('2021-01-12', '2021-01-13', '2021-01-14', '2021-01-15'):
        ev.append(A('2021-01-15', 'Auction', 'PFR 7-year bond issue (~PLN 5bn)', 'State Treasury guaranteed.', 'Borys, 11 Jan'))
    if ge(R, '2021-01-12') and not ge(R, '2021-01-18'):
        ev.append(A('2021-01-15', 'MPC', 'Glapinski online press conference', '16:00.', 'NBP, 11 Jan'))
    ev.append(A('2021-03-19', 'Rating', 'Fitch review of Poland (A-, stable)', 'First 2021 sovereign review (S&P 2 Apr, Moody\'s 30 Apr).', 'Fitch 2021 calendar'))
    return sorted(ev, key=lambda e: (e['date'], e['type']))


# ------------------------------------------------------------------ core central banks
def core_policy(R, pricing_pl):
    cp = {
        "Poland": dict(bank="NBP", rate=0.10, rate_disp="0.10", last="held 13 Jan 2021 (0.10%)" if ge(R, '2021-01-14') else "cut 28 May 2020 (-40bp to 0.10%); held since",
                       next="3 Feb 2021" if ge(R, '2021-01-14') else "13 Jan 2021",
                       stance=latest({'2020-12-30': "On hold; QE and FX intervention", '2021-01-04': "On hold; a Q1 cut debated", '2021-01-14': "On hold; FX interventions added to the toolkit",
                                      '2021-01-18': "On hold; cuts only in a radical deterioration"}, R), tone="wait", pricing=pricing_pl),
        "Euro area": dict(bank="ECB depo", rate=-0.50, rate_disp="-0.50", last="held 21 Jan 2021 (PEPP EUR 1.85tn unchanged)" if ge(R, '2021-01-22') else "10 Dec 2020 (PEPP +EUR 500bn to 1.85tn, to March 2022)",
                          next="11 Mar 2021" if ge(R, '2021-01-22') else "21 Jan 2021", stance="Easing via PEPP; rates on hold", tone="go", pricing=latest(ECB, R)),
        "United States": dict(bank="Fed", rate=0.125, rate_disp="0-0.25", last="held 27 Jan 2021 (11-0; QE $120bn/month)" if ge(R, '2021-01-28') else "held 16 Dec 2020 (QE $120bn/month)",
                              next="16-17 Mar 2021" if ge(R, '2021-01-28') else "26-27 Jan 2021", stance="On hold; QE until 'substantial further progress'", tone="wait", pricing=latest(FED, R)),
        "United Kingdom": dict(bank="BoE", rate=0.10, rate_disp="0.10", last="held 17 Dec 2020 (9-0)", next="4 Feb 2021", stance="On hold; negative rates debated", tone="wait", pricing=latest(BOE, R)),
        "Czechia": dict(bank="CNB", rate=0.25, rate_disp="0.25", last="held 16-17 Dec 2020", next="4 Feb 2021", stance="On hold", tone="wait", pricing="no pricing found"),
        "Hungary": dict(bank="MNB", rate=0.60, rate_disp="0.60", last="held 26 Jan 2021" if ge(R, '2021-01-27') else "held 15 Dec 2020", next="23 Feb 2021" if ge(R, '2021-01-27') else "26 Jan 2021",
                        stance="On hold", tone="wait", pricing="BUBOR above the base rate"),
        "Romania": dict(bank="BNR", rate=1.25 if ge(R, '2021-01-18') else 1.50, rate_disp="1.25" if ge(R, '2021-01-18') else "1.50",
                        last="cut 15 Jan 2021 (-25bp, unscheduled)" if ge(R, '2021-01-18') else "held 12 Nov 2020 (after three 2020 cuts)", next="calendar suspended (ad hoc)",
                        stance="Easing" if ge(R, '2021-01-18') else "On hold", tone="go" if ge(R, '2021-01-18') else "wait", pricing="not found"),
    }
    return cp


def core_cpi(R):
    return {
        "Poland": dict(v=2.4, m="Dec" + (" (core 3.7)" if ge(R, '2021-01-19') else "")) if ge(R, '2021-01-18') else (dict(v=2.3, m="Dec flash") if ge(R, '2021-01-08') else dict(v=3.0, m="Nov (core 4.3)")),
        "Euro area": dict(v=-0.3, m="Dec (core 0.2)") if ge(R, '2021-01-08') else dict(v=-0.3, m="Nov (core 0.2)"),
        "United States": dict(v=1.4, m="Dec (core 1.6)") if ge(R, '2021-01-14') else dict(v=1.2, m="Nov (core 1.6)"),
        "United Kingdom": dict(v=0.6, m="Dec") if ge(R, '2021-01-21') else dict(v=0.3, m="Nov"),
        "Czechia": dict(v=2.3, m="Dec") if ge(R, '2021-01-14') else dict(v=2.7, m="Nov"),
        "Hungary": dict(v=2.7, m="Dec") if ge(R, '2021-01-15') else dict(v=2.7, m="Nov"),
        "Romania": dict(v=2.1, m="Dec") if ge(R, '2021-01-15') else dict(v=2.1, m="Nov"),
    }


REGIME = {
    '2020-12-30': "Regime: global QE and vaccine roll-outs; UST10 ~0.94% (up ~30bp in three months), Bund ~-0.57%, gilt ~0.26%; the Brexit deal is done; ",
    '2021-01-07': "Regime: the Georgia 'blue wave' lifted UST10 above 1% for the first time since March and steepened curves; Bund ~-0.53%; Brent >$54 after the Saudi cut; ",
    '2021-01-12': "Regime: US reflation trade (UST10 ~1.13-1.19%, taper chatter) while the ECB and BoE stay easy; ",
    '2021-01-15': "Regime: Powell pushed back on tapering; UST10 ~1.1%; Biden's $1.9tn plan unveiled; ",
    '2021-01-22': "Regime: the ECB held with PEPP unchanged and Biden took office; UST10 ~1.1%, Bund ~-0.55%; ",
    '2021-01-28': "Regime: the FOMC held with no taper talk and equities sold off (S&P -2.6%, VIX 37); UST10 ~1.04%, Bund ~-0.57%; ",
}

# ------------------------------------------------------------------ quasi takeaways
SUPPLY = {
    '2020-12-30': "<b>Supply:</b> BGK sold FPC on 9 Dec (2.16bn + 0.32bn additional) and 17 Dec (1.75bn + 0.24bn); PFR placed PFR0927 (2bn, 1.516%) and PF10927 (0.9bn) in December; the NBP buys both (FPC0630 1.14bn on 16 Dec).",
    '2021-01-04': "<b>Supply:</b> BGK plans no FPC auctions in January; PFR Shield 2.0 needs ~20bn of bonds by April (Borys); the NBP buys guaranteed bonds in its structural operations (next 20 Jan).",
    '2021-01-12': "<b>Supply:</b> PFR plans a 5bn 7-year issue on 15 Jan; BGK has no FPC auctions in January; the NBP buys guaranteed bonds (next operation 20 Jan).",
    '2021-01-18': "<b>Supply:</b> PFR issued 5.25bn of PFR0827 (7Y, 1.375%, ~68bp over POLGBs) on 15 Jan; no BGK FPC auctions in January; NBP purchase on 20 Jan.",
    '2021-01-21': "<b>Supply:</b> the NBP bought 0.93bn of the new PFR0827 on 20 Jan (1.39%), days after PFR's 5.25bn issue; no BGK FPC auctions in January (February calendar due 29 Jan).",
}


def takeaways(R):
    return ["<b>FPC/PFR fixed lines trade ~{lo}-{hi}bp over the POLGB curve</b> (average {avg}bp); widest ASW {widest} at {widest_asw}bp. Same State Treasury guarantee as POLGBs.",
            "<b>Best pickup: {best}</b> ({best_sp}bp vs POLGB). For buy-and-hold books the guarantee makes the pickup attractive; liquidity (thin Catalyst lots) is the cost, and NBP purchases support the guaranteed lines.",
            latest(SUPPLY, R),
            "<b>Use primary issues and NBP operations, not Catalyst:</b> trades are small lots and several lines (PFR0324, PFR0325, PFR0925) have not traded for months, so their prices are stale."]


# ------------------------------------------------------------------ audit
def audit_updates(R):
    mof_asof = latest({'2020-12-30': "11 Dec 2020 switch", '2021-01-08': "7 Jan 2021 sale", '2021-01-25': "22 Jan 2021 sale"}, R)
    rat = latest(FRISK, R).split('. ', 1)[1] if '. ' in latest(FRISK, R) else ''
    au = {"MoF auctions & switch results": dict(as_of=mof_asof, published="auction days",
                                                source="MoF wholesale-bond database (rows whose same-day release ISBnews/PAP confirm); MoF/PAP communiques",
                                                note=("January plan (31 Dec): sales on 7 and 22 Jan, no T-bills. " if ge(R, '2021-01-04') else "January plan due by year-end. ")
                                                + "MoF offers are used only from their first dated mention; SD = additional sale (shown in the file, not as an auction)."),
          "NBP rates, MPC comments, 2021 MPC schedule": dict(as_of=("13 Jan 2021 decision (hold)" if ge(R, '2021-01-14') else "28 May 2020 cut; held since") + "; comments to " + WIN[R],
                                                             published="<= " + WIN[R].split('-')[-1], source="NBP/MPC; PAP Biznes, ISBnews, press interviews (first dated mention)",
                                                             note="Glapinski's 29 Dec evening interview preview (time unknown) is placed in the 4 Jan report." if R == '2020-12-30' else ""),
          "NBP asset purchases": dict(as_of="16 Dec 2020 operation (107.1bn since March 2020)" if not ge(R, '2021-01-21') else "20 Jan 2021 operation (1.49bn; 108.6bn)",
                                      published="operation days (~14:00)", source="NBP via PAP Biznes / ISBnews (nbp.pl not reachable)", note="Operation dates from the NBP monthly schedule (31 Dec)."),
          "Bank views": dict(as_of=f"to {WIN[R]}", published=f"<= {WIN[R].split('-')[-1]}", source="Santander, PKO, Pekao, ING, mBank, Credit Agricole, BNP, Morgan Stanley, Citi; PAP/ISBnews",
                             note="Only commentary published by the info cut-off."),
          "CPI, core CPI, GDP, NBP projection": dict(as_of=("Dec 2020 CPI final 2.4%" if ge(R, '2021-01-18') else ("Dec 2020 CPI flash 2.3%" if ge(R, '2021-01-08') else "Nov 2020 CPI 3.0%"))
                                                     + ("; core Dec 3.7%" if ge(R, '2021-01-19') else "; core Nov 4.3%") + "; Q3 GDP -1.5%; NBP November 2020 projection",
                                                     published=("15 Jan (final CPI)" if ge(R, '2021-01-18') else ("7 Jan (flash)" if ge(R, '2021-01-08') else "15 Dec (CPI)")), source="GUS, NBP", note=""),
          "Ratings & 2021 review calendar": dict(as_of=f"to {WIN[R]}", published="agency releases", source="S&P, Fitch, Moody's; MoF; PAP", note=rat),
          "Central banks (ECB, Fed, BoE, CNB, MNB, BNR), peer CPI": dict(as_of=f"decisions and prints published by {WIN[R].split('-')[-1]}", published="release dates",
                                                                         source="ECB, Fed, BoE, CNB, MNB, BNR; Eurostat, BLS, ONS, CZSO, KSH, INS; Trading Economics, XTB, ISBnews, PAP",
                                                                         note="Market pricing quoted with its own date; no fed-funds-futures levels in the dated sources."),
          "NOT used (unavailable point-in-time)": dict(as_of="-", published="-", source="-",
                                                       note="POLSTR/WIRON (did not exist in 2021); live Bloomberg/LSEG screens; nbp.pl pages (blocked: NBP items via PAP/ISBnews); later revisions, outcomes and commentary.")}
    if ge(R, '2021-01-21'):
        au["WZ coupons"] = dict(as_of="period from 25 Jan 2021 (WZ0124, WZ0126: 0.25%); May/Nov lines 0.25% from 25 Nov 2020", published="20 Jan 2021 (13:01, HTTP Last-Modified)",
                                source="MoF rate notice (WIBOR 6M 18-20 Jan: 0.25/0.25/0.25)",
                                note="Applied in the floater engine from the 25 Jan close; WZ0121 redeemed on 25 Jan." if ge(R, '2021-01-26') else "Applied from the 25 Jan close; WZ0121 is redeemed on 25 Jan.")
    if ge(R, '2021-01-28'):
        au["Index portfolios"] = dict(note="TBSP.Index only (no 1-3Y/1-4Y sub-index existed in 2021: the buckets are rule-based replicas). The 29 Jan change (communique 27 Jan 18:47: PS0425 and DS1030 units up, no entries or exits) takes effect after the 29 Jan session.")
    return au


def nfa(R):
    return dict(input=f"New facts {WIN[R]} {'2020' if R == '2020-12-30' else '2021'}", as_of=WIN[R], published=WIN[R],
                source="PAP Biznes (strefainwestorow.pl), ISBnews (money.pl/inwestycje.pl), MoF, NBP, GUS, BGK, PFR, GPW Benchmark, Santander daily, Eurostat, BLS, ONS, Trading Economics, XTB, ECB/Fed/BoE/CNB/MNB/BNR, rating agencies",
                note="Facts placed in the window they were first published; digest and ISBnews times are upper bounds.")


def facts_for(R):
    C = CAL[R]['C']
    w = FX[C]['wibor']
    v = CV[R]
    fra = v['fra'] if v['fra'].get('9x12') is not None else dict(**{"1x4": 0.19, "3x6": 0.17, "6x9": 0.18, "9x12": 0.20})
    L = lab(C) if R != '2020-12-30' else '21 Dec (latest published)'
    x = round((w['3m'] - fra['9x12']) * 100 / 5) * 5
    pr = f"roughly {abs(x)}bp of NBP {'cuts' if x > 0 else 'hikes'}" if abs(x) >= 5 else "no net NBP move"
    fra_s = (f"FRAs at the {L} close (1x4 {fra['1x4']:.2f}, 3x6 {fra['3x6']:.2f}, 6x9 {fra['6x9']:.2f}, 9x12 {fra['9x12']:.2f} vs WIBOR 3M {w['3m']:.2f}) price {pr} within 12 months"
             + (" (bid side; a 10bp cut is the smallest step discussed)." if abs(x) >= 5 else "."))
    cpi_line = (("December CPI 2.4% (final, 15 Jan)" + ("; core 3.7% (18 Jan)" if ge(R, '2021-01-19') else "; core 4.3% in November")) if ge(R, '2021-01-18')
                else ("December flash CPI 2.3% (7 Jan; 2.6% expected); core 4.3% in November" if ge(R, '2021-01-08') else "November CPI 3.0% (core 4.3%); December flash due 7 Jan"))
    pricing = fra_s + " " + latest(POLICY_LINES, R) + " " + cpi_line + "."
    nxt = "MPC next: 3 Feb" if ge(R, '2021-01-14') else "MPC next: 13 Jan"
    policy = dict(nbp_reference=0.10, next_mpc_label=nxt, pricing_text=pricing, risk_text=latest(RISK, R))
    cpi = (dict(v=2.4, m="Dec (GUS final, 15 Jan)" + ("; core 3.7%" if ge(R, '2021-01-19') else "; core 4.3% (Nov)")) if ge(R, '2021-01-18')
           else dict(v=2.3, m="Dec flash (GUS, 7 Jan; 2.6% expected); core 4.3% (Nov)") if ge(R, '2021-01-08')
           else dict(v=3.0, m="Nov (GUS final, 15 Dec); core 4.3%"))
    proj = latest(PROJ, R) + (" Q3 2020 GDP -1.5% y/y.")
    base = latest(BACK0, R)
    macro = dict(cpi=cpi, projection_text=proj, fiscal_text=latest(FISCAL, R), fiscal_risk_text=latest(FRISK, R),
                 backdrop_text=base + " " + PL[R] + " Abroad: " + GD[R])
    calendar = dict(plan_text=plan_text(R), timing_text=timing_text(R), events=events(R))
    ppl = f"FRAs ~{abs(x)}bp of {'cuts' if x > 0 else 'hikes'} within 12M ({L} close)" if abs(x) >= 5 else f"FRAs: no net move within 12M ({L} close)"
    cp = core_policy(R, ppl)
    note = ("Real rate = policy rate - latest CPI. Fed rate = midpoint of the range. Sources: NBP/MPC; ECB press release 10 Dec 2020"
            + (" and 21 Jan 2021" if ge(R, '2021-01-22') else "") + "; Fed statement 16 Dec 2020" + (" and 27 Jan 2021" if ge(R, '2021-01-28') else "")
            + "; BoE 17 Dec 2020; CNB 16-17 Dec 2020; MNB 15 Dec 2020" + (" and 26 Jan 2021" if ge(R, '2021-01-27') else "")
            + ("; BNR 15 Jan 2021" if ge(R, '2021-01-18') else "; BNR 12 Nov 2020") + "; CPI releases of GUS, Eurostat, BLS, ONS, CZSO, KSH, INS published by the info cut-off.")
    good = v.get('cds5y') and v.get('pl_bund_10y')
    spr = (f" Poland's 5Y CDS was {v['cds5y']}bp (a static print all month) and the 10Y spread to Bunds {v['pl_bund_10y']}bp (Santander, {L} close)." if good else "")
    regime = latest(REGIME, R) + (f"the NBP {'held at 0.10% on 13 Jan' if ge(R, '2021-01-14') else 'is at 0.10% (decision 13 Jan)'} while FRAs price {pr}; the ECB keeps PEPP at EUR 1.85tn, "
                                  f"the Fed buys $120bn a month, the BoE (0.10%) debates negative rates, the CNB is at 0.25% and the MNB at 0.60%"
                                  + ("; the BNR cut to 1.25% on 15 Jan." if ge(R, '2021-01-18') else "."))
    core_text = regime + spr + " " + GLOB[R].strip()
    return dict(policy=policy, macro=macro, calendar=calendar, core_policy={'_replace': True, '_value': cp}, core_policy_note=note,
                core_cpi={'_replace': True, '_value': core_cpi(R)}, core_text=core_text)


def day_extras(R):
    C = CAL[R]['C']
    od = dict(policy={'nbp_reference': 0.10, 'nbp_deposit': 0.00, 'nbp_lombard': 0.50,
                      'last_change': "28 May 2020 (-40bp to 0.10%, eff. 29 May)" + ("; held 13 Jan 2021" if ge(R, '2021-01-14') else ""),
                      'next_mpc': "2021-02-03" if ge(R, '2021-01-14') else "2021-01-13"},
              facts=facts_for(R), quasi_takeaways=takeaways(R), audit_updates=audit_updates(R), new_facts_audit=nfa(R))
    adds = [o for o in JAN_OPS if o['date'] <= C]
    if adds:
        od['mof_ops_add'] = adds
    if R == '2021-01-26':  # WZ Jan/Jul lines: new period from 25 Jan (C) - MoF notice 20 Jan 13:01
        od['floaters_update'] = {t: dict(coupon=0.25, period_start="2021-01-25") for t in ('WZ0124', 'WZ0126')}
    return od


if __name__ == '__main__':
    OUT = {R: day_extras(R) for R in DAYS if R != '2020-12-30'}
    (J / 'facts_days.json').write_text(json.dumps(OUT, indent=1, ensure_ascii=False))
    for R in DAYS:
        f = facts_for(R)
        print(R, len(f['macro']['backdrop_text']), f['policy']['pricing_text'][:110])
