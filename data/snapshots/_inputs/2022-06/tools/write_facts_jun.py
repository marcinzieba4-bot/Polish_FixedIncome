"""Per-day point-in-time narrative for the 31 May 2022 (entry seed) and 1-30 Jun 2022 reports -> SP/jun/facts_days.json (merged into
the day specs by build_specs_jun.py) and the seed `base` block -> SP/jun/seed_base.json (make_seed_jun.py).
Every statement sits in the window in which it was first published (research/facts_*.json, baseline_*.json, notes_*.md).
Key placements (Warsaw time, CEST):
- June MoF plan: PAP 31 May 15:03 -> R 1 Jun (NOT the seed, although the PDF was created 30 May). 10 Jun switch offer: 8 Jun -> R 9 Jun;
  result ISBnews 10 Jun 12:08 -> R 13 Jun. 23 Jun sale: offer PAP 21 Jun 15:07 -> R 22 Jun; result PAP 23 Jun 11:35 (+ additional sale) -> R 24 Jun.
- Non-market transfers (OB, not auctions): 1,006.7m to PGG/Tauron (1 Jun) -> R 2 Jun; 5.0bn to BGK (29 Jun) -> R 30 Jun.
- MPC +75bp to 6.00% (one-day meeting 8 Jun, PAP 15:35) -> R 9 Jun; Glapinski conference 9 Jun ('approaching the end of the cycle') -> R 10 Jun.
- May CPI flash 13.9% (31 May) -> R 1 Jun; final 13.9% (15 Jun) -> R 17 Jun; core 8.5% (17 Jun) -> R 20 Jun.
- TBSP: the 31 May change (OK0724 in) is loaded by the R 1 Jun spec; the 30 Jun change (communique 28 Jun; PS0123 out) is quoted in text
  from R 29 Jun only (effective after the 30 Jun session: no June report uses it).
- No WZ reset in June (May/Nov lines 6.68% from 25 May; Jan/Jul lines 3.21% to 25 Jul). July/Q3 plans: 30 Jun (after every June cut-off).
usage: python write_facts_jun.py [SP]"""
import json, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[5]
IN = REPO / 'data/snapshots/_inputs/2022-06'
RS = IN / 'research'
SP = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/360802642513/scratchpad')
FX = json.load(open(RS / 'fixings.json'))['by_date']
CV = {**json.load(open(RS / 'curves_pap_1.json')), **json.load(open(RS / 'curves_pap_2.json'))}
PL = {**json.load(open(RS / 'facts_poland_1.json'))['digest'], **json.load(open(RS / 'facts_poland_2.json'))['digest']}
GF = [json.load(open(RS / f)) for f in ('facts_global_1.json', 'facts_global_2.json') if (RS / f).exists()]
AB = {k: v for g in GF for k, v in g['digest'].items()}
GLOB = {k: v for g in GF for k, v in g['glob'].items()}
MASTER = json.load(open(REPO / 'data/snapshots/_inputs/2022-master/mof_operations_master.json'))
CAL = {r['R']: r for r in json.load(open(REPO / 'data/snapshots/_inputs/2022-master/calendar_2022H1.json'))['reports']}
DAYS = ['2022-05-31', '2022-06-01', '2022-06-02', '2022-06-03', '2022-06-06', '2022-06-07', '2022-06-08', '2022-06-09', '2022-06-10', '2022-06-13', '2022-06-14',
        '2022-06-15', '2022-06-17', '2022-06-20', '2022-06-21', '2022-06-22', '2022-06-23', '2022-06-24', '2022-06-27', '2022-06-28', '2022-06-29', '2022-06-30']
MON = {'05': 'May', '06': 'Jun'}


def k(R):  # comparable key: '0531', '0601', ...
    return R[5:7] + R[8:]


ge = lambda R, md: k(R) >= md
lab = lambda d: f"{int(d[8:])} {MON[d[5:7]]}"


def win(R):
    c = CAL[R]; a, b = c['window_from'], c['window_to']
    return lab(a) if a == b else (f"{int(a[8:])}-{lab(b)}" if a[5:7] == b[5:7] else f"{lab(a)}-{lab(b)}")


def latest(d, R):
    ks = [x for x in d if ge(R, x)]
    return d[max(ks)] if ks else None


A = lambda d, ty, ti, no='', sd='': dict(date=d, type=ty, title=ti, note=no, source_date=sd)
strip = lambda s: s.split(': ', 1)[1] if ': ' in s[:22] else s


# ---------------------------------------------------------------- MoF operations of the month (master rows, first dated mention)
def mrows(date, ops):
    out = []
    for r in MASTER:
        if r['date'] == date and r['op'] in ops:
            out.append(dict(date=r['date'], settle=r['settle'], type=r['type'], op=r['op'],
                            lines=[dict(series=l['series'], sold=l['sold'], demand=l.get('demand'), avg_yld=l.get('avg_yld'), price=l.get('price')) for l in r['lines']]))
    return out


def tot(date, typ, op):
    return sum(l['sold'] for r in MASTER if r['date'] == date and r['type'] == typ and r['op'] == op for l in r['lines'])


def lines(date, typ, op):
    return {l['series']: l for r in MASTER if r['date'] == date and r['type'] == typ and r['op'] == op for l in r['lines']}


SW_S = tot('2022-06-10', 'S', 'AZ'); SW_O = -tot('2022-06-10', 'O', 'AZ'); SWL = lines('2022-06-10', 'S', 'AZ'); SWB = lines('2022-06-10', 'O', 'AZ')
SW_TXT = (f" 10 Jun switch: PLN {SW_S/1000:.2f}bn sold on 6.28bn demand (PS0527 {SWL['PS0527']['sold']/1000:.2f}bn at {SWL['PS0527']['avg_yld']:.3f}%,"
          f" DS0432 {SWL['DS0432']['sold']/1000:.2f}bn at {SWL['DS0432']['avg_yld']:.3f}%, DS1030 {SWL['DS1030']['sold']/1000:.2f}bn at {SWL['DS1030']['avg_yld']:.3f}%,"
          f" OK0724 {SWL['OK0724']['sold']/1000:.2f}bn at {SWL['OK0724']['avg_yld']:.3f}%, WZ1127 {SWL['WZ1127']['sold']/1000:.2f}bn, WZ1131 {SWL['WZ1131']['sold']/1000:.2f}bn)"
          f" vs {SW_O/1000:.2f}bn bought back (WZ1122 {-SWB['WZ1122']['sold']/1000:.2f}bn, OK0722 {-SWB['OK0722']['sold']/1000:.2f}bn, WS0922 {-SWB['WS0922']['sold']/1000:.2f}bn),"
          f" net +{(SW_S-SW_O)/1000:.2f}bn.")
AU_S = tot('2022-06-23', 'S', 'AS'); AU_D = tot('2022-06-23', 'S', 'SD'); AUL = lines('2022-06-23', 'S', 'AS')
AU_TXT = (f" 23 Jun sale: PLN {AU_S/1000:.2f}bn sold on 6.89bn demand (PS0527 {AUL['PS0527']['sold']/1000:.2f}bn at {AUL['PS0527']['avg_yld']:.3f}%,"
          f" DS0432 {AUL['DS0432']['sold']/1000:.2f}bn at {AUL['DS0432']['avg_yld']:.3f}%, PS1024 {AUL['PS1024']['sold']/1000:.2f}bn at {AUL['PS1024']['avg_yld']:.3f}%,"
          f" OK0724 {AUL['OK0724']['sold']/1000:.2f}bn at {AUL['OK0724']['avg_yld']:.3f}%, WZ1127 {AUL['WZ1127']['sold']/1000:.2f}bn, WZ1131 {AUL['WZ1131']['sold']/1000:.2f}bn)"
          f" plus {AU_D/1000:.2f}bn in the additional sale; settles 27 Jun.")


def ops_add(R):
    out = []
    if ge(R, '0602'):
        out += mrows('2022-06-01', ('OB',))   # 1,006.7m to PGG/Tauron (non-market; not an auction)
    if ge(R, '0613'):
        out += mrows('2022-06-10', ('AZ', 'ZG'))
    if ge(R, '0624'):
        out += mrows('2022-06-23', ('AS', 'SD'))
    if ge(R, '0630'):
        out += mrows('2022-06-29', ('OB',))   # 5.0bn to BGK (non-market)
    return out


# ---------------------------------------------------------------- policy
def nbp(R):
    if ge(R, '0609'):
        return dict(nbp_reference=6.0, nbp_deposit=5.5, nbp_lombard=6.5,
                    last_change="8 Jun 2022 (+75bp to 6.00%, eff. 9 Jun); earlier +75bp on 5 May, +100bp on 6 Apr and +75bp on 8 Mar 2022", next_mpc="2022-07-07")
    return dict(nbp_reference=5.25, nbp_deposit=4.75, nbp_lombard=5.75,
                last_change="5 May 2022 (+75bp to 5.25%, eff. 6 May); earlier +100bp on 6 Apr and +75bp on 8 Mar 2022", next_mpc="2022-06-08")


MPCV = {'0531': "Glapiński (6 May): hikes continue 'until we are certain inflation is falling durably'; 75bp 'is not a harbinger of the end'; a 6% rate not excluded; banks see +75bp on 8 Jun (Santander), terminal forecasts 6.5-8.5%.",
        '0601': "May CPI 13.9% keeps +75bp on 8 Jun the base case (Goldman: +75bp to 6%, terminal 7%); economists see the CPI peak in summer or later.",
        '0602': "Wnorowski (1 Jun): very expansionary fiscal policy leaves the NBP no choice but to raise rates; Morgan Stanley sees a slowdown to +50bp in June after the weak PMI.",
        '0606': "ING expects +100bp on 8 Jun (consensus +75bp) and a higher terminal rate than priced; Glapiński (6 May): 75bp 'is not a harbinger of the end'.",
        '0607': "+75bp on 8 Jun priced (PKO); Santander: the market sees a terminal rate ~7.5% within ~6 months; Glapiński's conference set for 9 Jun 15:00.",
        '0608': "All 17 PAP-surveyed centres expect +75bp on 8 Jun; Santander expects a hawkish message; vote records: all members backed the March +75bp.",
        '0609': "MPC (8 Jun): +75bp to 6.00% as expected (ninth hike, +590bp since October 2021); the statement sees inflation declining 'only gradually' and growth slowing further.",
        '0610': "Glapiński (9 Jun): 'gradually approaching the end of the hiking cycle', closer to the end than the start; cuts possible in Q4 2023 if inflation is under control; a longer cycle if the CPI peak moves to autumn - read as dovish.",
        '0613': "Kochalski (10 Jun): room for 50-75bp in July and probably September; Glapiński: CPI ~6% at end-2023, below 5% in 2024; Szpunar: no active QT; May minutes: price growth increasingly broad-based.",
        '0614': "Kotecki (13 Jun): the chance the cycle is near its end is very small, CPI 14-16% in H2 2022; Kochalski: 50-75bp in July and probably September.",
        '0615': "Sura (via Santander, 14 Jun): July could be +50bp if activity weakens; Kotecki: no early end; Millennium: the short end prices a terminal rate ~8%.",
        '0617': "NIK (15 Jun) criticises the MPC for downplaying inflation until September 2021 and for the late-2021 bond purchases; Glapiński (9 Jun): the cycle is closer to its end than its start.",
        '0620': "Record core CPI 8.5% keeps July hikes in play: BofA sees Polish rates at 9-10%; Kochalski: 50-75bp in July and probably September; Glapiński: near the end of the cycle.",
        '0621': "Glapiński (20 Jun): GDP to slow to 2.5-3% in 2023, no lower; the economy must not be frozen; stagflation risk exaggerated - read as another sign the cycle is nearing its end.",
        '0622': "Wnorowski (21 Jun): would like the cycle to end at ~7%, no case for 100bp, room for at least two more 50-75bp hikes, first cuts in Q4 2023.",
        '0623': "Kotecki (22 Jun): no quick end to hikes, double-digit inflation this year and possibly next; Kightley (NBP): only gradual disinflation; Glapiński sworn in for a second term.",
        '0627': "Wnorowski: two more 50-75bp hikes to ~7%; Kotecki: no quick end; Glapiński: near the end of the cycle - the July step (7 Jul) is debated between 50 and 75bp.",
        '0628': "Credit Agricole lifts its terminal-rate call to 7.75% (+75bp in July); Wnorowski: ~7% terminal; Kotecki: no quick end to hikes.",
        '0629': "Kotecki (28 Jun): the July hike should be at least 100bp, 6% rates cannot fight 14-16% inflation; PKO: +50bp in July and September to 7%; Wnorowski: ~7% terminal.",
        '0630': "Kotecki (28 Jun): at least +100bp in July; PIE: the cycle ends with +50bp in July; PKO: 7% after July and September; next decision 7 Jul."}

SHIELD = {'0531': "Anti-inflation shield (VAT cuts on food, energy and fuel; fuel excise cut extended to 31 Jul); credit-holiday bill (8 months of suspended mortgage instalments, cost ~PLN 20bn for banks per NBP) in the Sejm.",
          '0602': "The EC approved Poland's recovery plan (KPO) on 1 Jun; credit-holiday/WIBOR bill: KNF puts the cost for banks at ~PLN 20bn; shields to be extended beyond July.",
          '0610': "The Sejm passed the credit holidays and the shield extension to 31 Oct (9 Jun); the EC-approved KPO money is expected around end-2022 (Morawiecki).",
          '0620': "EU member states approved Poland's KPO (17 Jun); credit holidays and the shield to 31 Oct await the Senate.",
          '0623': "FWSZ defence fund plan PLN 20bn in 2022 (off-budget, financed via BGK); credit holidays and the shield extension to 31 Oct in the Senate.",
          '0629': "KNF: credit holidays (~PLN 20bn) push some banks into losses; MoF sees no big CPI effect; the shield runs to 31 Oct once the law is signed."}


def cpi_txt(R):
    if ge(R, '0617'):
        s = "May CPI 13.9% (final, 15 Jun; +1.7% m/m)"
    elif ge(R, '0601'):
        s = "May flash CPI 13.9% (31 May; 13.8% expected; +1.7% m/m)"
    else:
        s = "April CPI 12.4% (final, 13 May); May flash due 31 May (13.8-14.0% expected)"
    return s + ("; core a record 8.5% in May (17 Jun)." if ge(R, '0620') else "; core 7.7% in April.")


RISK = {'0531': "The curve rose ~40bp last week before the May CPI; risks: the May flash CPI (31 May, 13.8-14.0% expected), the June MoF plan, the 8 Jun MPC (+75bp base case), EUR/PLN below 4.60 on KPO hopes.",
        '0601': "CPI 13.9% beat expectations and lifted the short end; risks: the PMI (1 Jun), the EC's KPO decision, US payrolls (3 Jun), the 8 Jun MPC (+75bp), the 10 Jun switch.",
        '0602': "The PMI collapsed to 48.5 and the curve inverted further; risks: the KPO milestones, US payrolls (3 Jun), the 8 Jun MPC, core markets.",
        '0603': "Yields rose across the curve on core-market moves; risks: US payrolls (3 Jun), the 8 Jun MPC (+75bp; ING +100bp), the ECB (9 Jun), the 10 Jun switch.",
        '0606': "Bonds weaker into the MPC; risks: the 8 Jun decision (+75bp consensus, ING +100bp), Glapiński (9 Jun), the ECB (9 Jun), the 10 Jun switch, US CPI (10 Jun).",
        '0607': "+75bp priced; risks: the 8 Jun MPC, Glapiński's 9 Jun conference, the ECB (9 Jun), the 10 Jun switch, US CPI (10 Jun).",
        '0608': "The long end held up despite UST 10Y above 3%; risks: the 8 Jun MPC (+75bp unanimous consensus), Glapiński (9 Jun), the ECB, the 10 Jun switch.",
        '0609': "The MPC hiked 75bp as expected and the long end sold off ~16-20bp; risks: Glapiński (9 Jun 15:00), the ECB (9 Jun), the 10 Jun switch, US CPI (10 Jun).",
        '0610': "Glapiński's 'end of the cycle' message weakened the zloty (EUR/PLN ~4.60) and lifted yields; risks: the 10 Jun switch, US CPI (10 Jun), the FOMC (15 Jun).",
        '0613': "US CPI 8.6% and the dovish NBP read pushed yields up; the switch raised net PLN 1.0bn; risks: the April current account (13 Jun), the FOMC (15 Jun), May CPI final (15 Jun).",
        '0614': "A heavy sell-off (+25-31bp) with EUR/PLN at 4.65 and a record C/A deficit; risks: the FOMC (15 Jun, 75bp in play), CPI final (15 Jun), core CPI, thin pre-holiday trading.",
        '0615': "Calmer before the Fed with the short end pricing a ~8% terminal rate; risks: the FOMC (15 Jun evening), CPI final (15 Jun), the 16 Jun holiday, core CPI.",
        '0617': "The Fed hiked 75bp and the SNB surprised on the 16 Jun holiday (EUR/PLN ~4.74 in thin trade); risks: core CPI (17 Jun), the May data run (21-23 Jun), the 23 Jun sale.",
        '0620': "Core CPI hit a record 8.5%; EUR/PLN near 4.69; risks: wages/industry/PPI (21 Jun), retail/construction (22 Jun), the CNB (22 Jun), the 23 Jun auction.",
        '0621': "The sell-off continued with the 10Y above 8%; risks: May wages/industry/PPI (21 Jun), retail/construction (22 Jun), the 23 Jun auction, MPC comments.",
        '0622': "Weaker industry and wages sparked a ~30bp rally; risks: retail/construction (22 Jun), the CNB (22 Jun), the 23 Jun sale (3-4bn), global recession fears.",
        '0623': "Bonds rallied again on recession fears while the zloty weakened; risks: the 23 Jun sale (3-4bn), M3 (23 Jun), euro-area PMIs, MPC comments.",
        '0624': "The 23 Jun sale was well covered and the 10Y fell ~120bp from its >8% peak; risks: the budget data, the ECB Sintra forum, the June flash CPI (1 Jul).",
        '0627': "Yields rebounded 5-11bp after the auction rally; risks: the ECB Sintra forum, MPC comments before 7 Jul, the June flash CPI (1 Jul, ~15.5% expected).",
        '0628': "Yields up 23-24bp again; risks: MPC comments, the 30 Jun TBSP change and the July/Q3 plans, the June flash CPI (1 Jul).",
        '0629': "Kotecki calls for at least +100bp in July; risks: the July/Q3 supply plans (due ~30 Jun), the June flash CPI (1 Jul, ~15.5%), the 7 Jul MPC.",
        '0630': "The curve is ~70-110bp below mid-June highs; risks: the July/Q3 supply plans (due 30 Jun), the June flash CPI (1 Jul), the 7 Jul MPC (+50 to +100bp debated), the credit-holiday law in the Senate."}

PROJ = ("NBP March projection (unchanged reference rate 2.75%, data to 7 Mar): CPI 10.8% / 9.0% / 4.2% (2022-24; 50% bands 2022 9.3-12.2%, 2023 7.0-11.0%);"
        " CPI peak ~12.1% in Q3 2022; next projection in July")

RAT = {'0531': "S&P A- stable (affirmed 1 Apr); Fitch A- stable (18 Feb); Moody's A2 stable (29 Apr; 27 May: abolishing the SN Disciplinary Chamber credit positive); no review scheduled in June.",
       '0615': "S&P A- stable; Fitch A- stable (14 Jun forecasts: GDP 5.2%, CPI 11.0%, NBP rate 7.0% at end-2022, no rating action); Moody's A2 stable; no review scheduled in June.",
       '0630': "S&P A- stable; Fitch A- stable (29 Jun: rating unlikely to suffer from a Russian gas cut-off; next review 22 Jul); Moody's A2 stable."}


def fiscal_txt(R):
    s = "2022 budget act: deficit PLN 29.9bn (amendment work from ~end-June); 2021 deficit 26.4bn; central budget " + (
        "surplus ~PLN 12.1bn after May (24 Jun)" if ge(R, '0627') else "surplus PLN 9.2bn after April")
    s += "; government 2023 assumptions (14 Jun): GDP 3.2%, CPI 7.8%, expenditure-rule change planned" if ge(R, '0615') else ""
    s += "; State Treasury debt ~PLN 1,168.4bn at end-May (MoF estimate)" if ge(R, '0621') else ""
    s += "; Sejm kept the spending-rule escape clause for 2023 (23 Jun)" if ge(R, '0624') else ""
    s += "; FWSZ defence fund plan PLN 20bn in 2022 (off-budget, via BGK)" if ge(R, '0623') else ""
    return s + "."


def frisk_txt(R):
    s = latest({'0531': "2022 gross borrowing needs ~66% financed after April; budget accounts PLN 87.5bn at end-April",
                '0601': "2022 gross borrowing needs ~75% financed, budget accounts ~PLN 108bn at end-May (Skuza, 31 May)",
                '0608': "~76% of 2022 needs financed; budget accounts PLN 109.2bn at end-May; domestic marketable debt PLN 775.5bn (MoF, 7 Jun)",
                '0617': "~76% of 2022 needs financed; accounts PLN 109.2bn at end-May; FX accounts EUR 6.66bn; NBP paid a PLN 10.4bn profit to the budget"}, R)
    s += "; NBP structural purchases suspended since December 2021 (no QT; Szpunar 10 Jun: bonds held to maturity)" if ge(R, '0613') else "; NBP structural purchases suspended since December 2021"
    s += ("; non-residents +PLN 4.7bn in April to 134.8bn (16.2%)" if ge(R, '0601') else "; non-residents PLN 130.1bn at end-March")
    s += "; retail bonds PLN 2.35bn in May (new ROR/DOR floaters from June)" if ge(R, '0614') else ""
    s += (SW_TXT.replace(" 10 Jun switch", "; 10 Jun switch").rstrip('.') if ge(R, '0613') else "")
    s += (AU_TXT.replace(" 23 Jun sale", "; 23 Jun sale").rstrip('.') if ge(R, '0624') else "")
    return s + ". " + latest(RAT, R)


def base_txt(R):
    pol = ("The NBP hiked 75bp to 6.00% on 8 Jun (ninth hike since October 2021)" if ge(R, '0609')
           else "The NBP reference rate is 5.25% after +75bp on 5 May (eight hikes since October 2021); the next decision is on 8 Jun")
    c = "; CPI " + ("13.9% in May" if ge(R, '0617') else ("13.9% in May (flash)" if ge(R, '0601') else "12.4% in April")) + "; Q1 GDP 8.5% y/y"
    return pol + c + ". Ratings: S&P A- stable, Fitch A- stable, Moody's A2 stable. "


# ---------------------------------------------------------------- calendar
PLAN_MAY = ("MoF Q2 plan (31 Mar): 4-5 sale auctions with PLN 20-35bn supply and 1-2 switches. May: 12 May switch PLN 5.21bn sold vs 4.26bn bought back;"
            " 26 May sale 5.53bn on 7.03bn demand + 0.25bn additional sale. The June plan is due ~31 May.")
PLAN_JUN = ("MoF June plan (31 May): a switch on 10 Jun (selling OK0724, PS0527, WZ1127, WZ1131, DS0432; buying back OK0722, WS0922, WZ1122, PS0123, OK0423)"
            " and one sale on 23 Jun with PLN 3-7bn; no T-bills.")


def plan_txt(R):
    s = PLAN_JUN if ge(R, '0601') else PLAN_MAY
    if ge(R, '0602'):
        s += " MoF transferred PLN 1.01bn of auction-line bonds to PGG/Tauron outside auctions (1 Jun)."
    if R in ('2022-06-09', '2022-06-10'):
        s += " Switch offer (8 Jun): DS1030 added to the lines sold."
    if ge(R, '0613'):
        s += SW_TXT
    if R in ('2022-06-22', '2022-06-23'):
        s += " Sale offer (21 Jun): PLN 3-4bn of OK0724, PS1024, PS0527, WZ1127, WZ1131 and DS0432."
    if ge(R, '0624'):
        s += AU_TXT
    if ge(R, '0630'):
        s += " MoF transferred PLN 5.0bn of OK0724/PS0527/WZ1127/WZ1131/DS0432 to BGK outside auctions (29 Jun)."
    s += latest({'0531': " BGK: 18 May FPC tender PLN 1.26bn + 0.06bn additional sale.",
                 '0601': " BGK June calendar: an optional FPC tender on 15 Jun.",
                 '0614': " BGK cancelled the optional 15 Jun FPC tender (13 Jun).",
                 '0627': " BGK cancelled the 15 Jun FPC tender; CEB EUR 450m loan for BGK's Aid Fund (24 Jun)."}, R)
    if ge(R, '0629'):
        s += " GPWB TBSP change effective after the 30 Jun session (28 Jun): PS0123 leaves (16 bonds); units up in PS0527, DS0432, OK0724, DS1030, PS1024, WS0428."
    if ge(R, '0630'):
        s += " No July or Q3 plan by the info cut-off."
    return s


def timing_txt(R):
    s = "In 2022 MoF holds a sale and a switch auction most months; "
    if not ge(R, '0613'):
        s += "June operations: the 10 Jun switch and the 23 Jun sale (PLN 3-7bn). " if ge(R, '0601') else "the June plan (due ~31 May) sets this month's supply. "
    elif not ge(R, '0624'):
        s += f"the 10 Jun switch raised net PLN {(SW_S-SW_O)/1000:.2f}bn; the 23 Jun sale (PLN 3-7bn{'; offer 3-4bn' if ge(R, '0622') else ''}) remains. "
    else:
        s += f"June supply is done (10 Jun switch net +{(SW_S-SW_O)/1000:.2f}bn, 23 Jun sale {(AU_S+AU_D)/1000:.2f}bn incl. the additional sale); the July and Q3 plans are due ~30 Jun. "
    s += ("Next MPC: 8 Jun (one-day meeting; +75bp consensus)." if not ge(R, '0609') else "Next MPC: 7 Jul (50-75bp expected; some members argue for more).")
    return s


def events(R):
    ev = [A('2022-05-31', 'Data', 'GUS May flash CPI; Q1 GDP structure', '13.8-14.0% expected.', 'GUS calendar'),
          A('2022-05-31', 'Index', 'TBSP.Index periodic change (effective after the session)', 'OK0724 enters; 17 bonds.', 'GPW Benchmark, 27 May'),
          A('2022-06-01', 'Data', 'Manufacturing PMI (May)', '52.0 expected.', 'S&P Global'),
          A('2022-06-03', 'Data', 'US payrolls (May)', '', 'BLS'),
          A('2022-06-08', 'MPC', 'MPC decision (one-day meeting)', '+75bp consensus (PAP: 17 of 17).' if ge(R, '0608') else '+75bp the base case.', 'NBP 2022 schedule'),
          A('2022-06-09', 'MPC', 'Glapiński press conference', '15:00.', 'NBP, 6 Jun') if ge(R, '0607') else None,
          A('2022-06-09', 'CB', 'ECB decision', 'APP end and July lift-off guidance.', 'ECB calendar'),
          A('2022-06-10', 'Auction', 'MoF switch auction', 'Sells OK0724, PS0527, WZ1127, ' + ('DS1030, ' if ge(R, '0609') else '') + 'WZ1131, DS0432; buys back OK0722, WS0922, WZ1122, PS0123, OK0423.',
            'MoF offer, 8 Jun' if ge(R, '0609') else 'MoF June plan, 31 May') if ge(R, '0601') else None,
          A('2022-06-10', 'Data', 'US CPI (May)', '', 'BLS'),
          A('2022-06-13', 'Data', 'NBP current account (April)', '', 'NBP calendar'),
          A('2022-06-15', 'Auction', 'BGK optional FPC tender', 'Optional.', 'BGK, 31 May') if ge(R, '0601') and not ge(R, '0614') else None,
          A('2022-06-15', 'Data', 'GUS final May CPI', '', 'GUS calendar'),
          A('2022-06-15', 'CB', 'FOMC decision (14-15 Jun)', '75bp in play.' if ge(R, '0614') else '', 'Fed calendar'),
          A('2022-06-16', 'CB', 'BoE and SNB decisions', 'No Polish session (Corpus Christi).', 'BoE/SNB calendars'),
          A('2022-06-17', 'Data', 'NBP core inflation (May)', '', 'NBP calendar'),
          A('2022-06-21', 'Data', 'GUS May wages, employment, industry and PPI', 'Industry 16.7%, wages 14.7% expected.' if ge(R, '0621') else '', 'GUS calendar'),
          A('2022-06-22', 'Data', 'GUS May retail sales and construction', '', 'GUS calendar'),
          A('2022-06-22', 'CB', 'CNB decision', '', 'CNB calendar'),
          A('2022-06-23', 'Auction', 'MoF sale auction', 'PLN 3-4bn: OK0724, PS1024, PS0527, WZ1127, WZ1131, DS0432.' if ge(R, '0622') else 'PLN 3-7bn.',
            'MoF offer, 21 Jun' if ge(R, '0622') else 'MoF June plan, 31 May') if ge(R, '0601') else None,
          A('2022-06-23', 'Data', 'NBP M3 (May)', '', 'NBP calendar'),
          A('2022-06-30', 'Index', 'TBSP.Index periodic change (effective after the session)', 'PS0123 leaves; 16 bonds.' if ge(R, '0629') else 'Maturity-window changes.',
            'GPW Benchmark' + (', 28 Jun' if ge(R, '0629') else ' rules')),
          A('2022-07-01', 'Data', 'GUS June flash CPI', '~15.5% expected (Santander).' if ge(R, '0627') else '', 'GUS calendar') if ge(R, '0613') else None,
          A('2022-07-07', 'MPC', 'MPC decision', '50-100bp debated.' if ge(R, '0629') else '50-75bp expected.', 'NBP 2022 schedule') if ge(R, '0609') else None,
          A('2022-07-25', 'Cash flow', 'WZ Jan/Jul coupon reset (WZ0124, WZ0126)', 'WIBOR 6M-based; notice ~20 Jul.', 'bond terms')]
    return sorted([e for e in ev if e], key=lambda e: (e['date'], e['type']))


# ---------------------------------------------------------------- core (central banks, CPI)
def core_policy(R, x, L):
    hk = f"FRAs ~{abs(x)}bp of {'cuts' if x > 0 else 'hikes'} within 12M ({L} close)" if abs(x) >= 5 else f"FRAs: no net move within 12M ({L} close)"
    P = dict(bank="NBP", rate=6.0 if ge(R, '0609') else 5.25, rate_disp="6.00" if ge(R, '0609') else "5.25",
             last="hiked 8 Jun 2022 (+75bp to 6.00%)" if ge(R, '0609') else "hiked 5 May 2022 (+75bp to 5.25%)",
             next="7 Jul 2022" if ge(R, '0609') else "8 Jun 2022",
             stance=latest({'0531': "Hiking; +75bp expected on 8 Jun", '0609': "Hiking; inflation to fall only gradually",
                            '0610': "Hiking; 'approaching the end of the cycle' (Glapiński)", '0614': "Hiking; members split on how far to go",
                            '0629': "Hiking; July step debated (50-100bp)"}, R), tone="avoid", pricing=hk)
    E = dict(bank="ECB depo", rate=-0.5, rate_disp="-0.50",
             last="9 Jun 2022: held; APP ends 1 Jul, +25bp signalled for July" if ge(R, '0610') else "held 14 Apr 2022 (APP to end in Q3)",
             next="21 Jul 2022" if ge(R, '0610') else "9 Jun 2022",
             stance=latest({'0531': "On hold; July lift-off signalled (Lane: 25bp July and September)", '0610': "Lift-off in July; larger September step possible",
                            '0617': "Lift-off in July; anti-fragmentation tool in preparation (15 Jun ad hoc meeting)"}, R), tone="avoid",
             pricing=latest({'0531': "July lift-off priced, 50bp debated (30 May)", '0603': "~120bp priced for 2022 (2 Jun)", '0609': "135bp priced for the rest of 2022 (8 Jun)",
                             '0610': "~140bp by year-end (9 Jun)", '0613': "~75bp over July-September (10 Jun)"}, R))
    U = dict(bank="Fed", rate=1.625 if ge(R, '0616') else 0.875, rate_disp="1.50-1.75" if ge(R, '0616') else "0.75-1.00",
             last="15 Jun 2022: +75bp to 1.50-1.75%" if ge(R, '0616') else "hiked 4 May 2022 (+50bp; QT from 1 Jun)",
             next="26-27 Jul 2022" if ge(R, '0616') else "14-15 Jun 2022",
             stance="Hiking fast; 50 or 75bp in July (Powell)" if ge(R, '0616') else "Hiking 50bp per meeting; QT from 1 Jun", tone="avoid",
             pricing=latest({'0531': "50bp in June and July flagged (30 May)", '0601': "FF peak 2.90% by mid-2023 (27 May)", '0606': "up to 2.75% by year-end (3 Jun)",
                             '0610': "year-end FF ~2.80-2.85% (9 Jun)", '0614': "75bp odds ~69% for June (13 Jun)", '0615': "FedWatch 89% for 75bp (14 Jun)"}, R))
    K = dict(bank="BoE", rate=1.25 if ge(R, '0617') else 1.0, rate_disp="1.25" if ge(R, '0617') else "1.00",
             last="hiked 16 Jun 2022 (+25bp to 1.25%)" if ge(R, '0617') else "hiked 5 May 2022 (+25bp to 1.00%, 6-3)", next="4 Aug 2022" if ge(R, '0617') else "16 Jun 2022",
             stance="Hiking; ready to act 'forcefully' if needed" if ge(R, '0617') else "Hiking gradually", tone="avoid",
             pricing=latest({'0531': "2.00% by end-2022 (30 May)", '0609': "25bp on 16 Jun the base case (8 Jun)", '0614': "33bp priced for 16 Jun, 73bp by August (13 Jun)"}, R))
    Z = dict(bank="CNB", rate=7.0 if ge(R, '0623') else 5.75, rate_disp="7.00" if ge(R, '0623') else "5.75",
             last="hiked 22 Jun 2022 (+125bp to 7.00%)" if ge(R, '0623') else "hiked 5 May 2022 (+75bp to 5.75%)", next="3 Aug 2022" if ge(R, '0623') else "22 Jun 2022",
             stance="Hiking", tone="avoid", pricing="no pricing found")
    H = dict(bank="MNB", rate=MNB(R)[0], rate_disp=f"{MNB(R)[0]:.2f}", last=MNB(R)[1], next=MNB(R)[2],
             stance="Hiking; 1W deposit rate raised weekly", tone="avoid",
             pricing=latest({'0531': "1W deposit 6.45% (26 May)", '0603': "1W deposit 6.75% (2 Jun)", '0617': "1W deposit 7.25% (16 Jun)"}, R) or "not found")
    O = dict(bank="BNR", rate=3.75, rate_disp="3.75", last="hiked 10 May 2022 (+75bp to 3.75%)", next="6 Jul 2022", stance="Hiking", tone="avoid", pricing="not found")
    return {"Poland": P, "Euro area": E, "United States": U, "United Kingdom": K, "Czechia": Z, "Hungary": H, "Romania": O}


def MNB(R):
    if ge(R, MNB_JUN[0]):
        return (7.75, f"hiked {MNB_JUN[1]} 2022 (+185bp to 7.75%)", "Jul 2022")
    if ge(R, '0601'):
        return (5.9, "hiked 31 May 2022 (+50bp to 5.90%)", "Jun 2022")
    return (5.4, "hiked 26 Apr 2022 (+100bp to 5.40%)", "31 May 2022")


MNB_JUN = ('0622', '21 Jun')  # (first R, decision date): set from facts_global_2 cb_decisions below


def core_cpi(R):
    return {"Poland": dict(v=13.9, m="May") if ge(R, '0617') else (dict(v=13.9, m="May flash") if ge(R, '0601') else dict(v=12.4, m="Apr")),
            "Euro area": dict(v=8.1, m="May" + ("" if ge(R, '0620') else " flash") + " (core 3.8)") if ge(R, '0601') else dict(v=7.4, m="Apr (core 3.5)"),
            "United States": dict(v=8.6, m="May (core 6.0)") if ge(R, '0613') else dict(v=8.3, m="Apr (core 6.2)"),
            "United Kingdom": dict(v=9.1, m="May (core 5.9)") if ge(R, '0623') else dict(v=9.0, m="Apr (core 6.2)"),
            "Czechia": dict(v=16.0, m="May") if ge(R, '0613') else dict(v=14.2, m="Apr"),
            "Hungary": dict(v=10.7, m="May (core 12.2)") if ge(R, '0609') else dict(v=9.5, m="Apr (core 10.3)"),
            "Romania": dict(v=14.49, m="May") if ge(R, '0613') else dict(v=13.76, m="Apr")}


def cp_note(R):
    return ("Real rate = policy rate − latest CPI. Fed rate = midpoint of the range. Sources: NBP/MPC, ECB, Fed, BoE, CNB, MNB, NBR press releases; CPI releases of GUS, Eurostat, BLS, ONS, CZSO, KSH, INS"
            " published by the info cut-off (latest decisions: NBP " + ("8 Jun" if ge(R, '0609') else "5 May") + ", ECB " + ("9 Jun" if ge(R, '0610') else "14 Apr")
            + ", Fed " + ("15 Jun" if ge(R, '0616') else "4 May") + ", BoE " + ("16 Jun" if ge(R, '0617') else "5 May") + ", CNB " + ("22 Jun" if ge(R, '0623') else "5 May")
            + ", MNB " + (MNB_JUN[1] if ge(R, MNB_JUN[0]) else ("31 May" if ge(R, '0601') else "26 Apr")) + ", NBR 10 May). Market pricing is quoted with its own date.")


# ---------------------------------------------------------------- quasi
QL = ("BGK bonds for the COVID-19 Response Fund (FPC) and PFR bonds carry an explicit State Treasury guarantee; the NBP bought PLN 42.1bn of BGK and 19.8bn of PFR bonds under its"
      " 2020-21 asset-purchase programme (suspended since December 2021). Prices are thin Catalyst closes and PFR lines almost never trade, so levels are indicative.")
TK0 = ["<b>FPC fixed lines trade ~{lo}-{hi}bp over the POLGB curve</b> (average {avg}bp); widest ASW {widest} at {widest_asw}bp. Same State Treasury guarantee as POLGBs.",
       "<b>Best pickup: {best}</b> ({best_sp}bp vs POLGB). For buy-and-hold books the guarantee makes the pickup attractive; liquidity is the cost.",
       None,
       "<b>Use primary offers, not Catalyst:</b> trades are small retail lots and some lines go weeks without a print."]
SUP = {'0531': "<b>Supply:</b> BGK sold PLN 1.26bn of FPC lines (+0.06bn additional sale) on 18 May; no NBP purchases since November 2021.",
       '0601': "<b>Supply:</b> BGK's June calendar has only an optional FPC tender on 15 Jun; NBP structural purchases stay suspended.",
       '0614': "<b>Supply:</b> BGK cancelled the optional 15 Jun FPC tender (13 Jun): no FPC supply in June; NBP purchases suspended.",
       '0623': "<b>Supply:</b> no FPC supply in June; a PLN 20bn FWSZ defence fund via BGK is planned for 2022 (no bond issue announced) - a possible new guaranteed-bond source.",
       '0630': "<b>Supply:</b> no FPC supply in June; MoF transferred PLN 5bn of POLGBs to BGK (29 Jun); FWSZ funding via BGK planned (no bond issue announced)."}

# ---------------------------------------------------------------- audit (full list for the seed; updated by day)
AUDIT_EXTRA = ["NBP rates, MPC comments", "NBP asset purchases", "CPI, core CPI, GDP, NBP projection", "MoF supply plan & financing", "Ratings", "Bank views",
               "Central banks (ECB, Fed, BoE, CNB, MNB, NBR), peer CPI"]


def audit_updates(R):
    W = win(R); last = W.split('-')[-1]
    au = {"MoF auctions & switch results": dict(as_of=latest({'0531': "26 May 2022 sale", '0613': "10 Jun 2022 switch", '0624': "23 Jun 2022 sale"}, R),
                                                published=latest({'0531': "auction days", '0613': "auction days (10 Jun: ISBnews 12:08)", '0624': "auction days (23 Jun: PAP 11:35)"}, R),
                                                source="MoF wholesale-bond database (2022 master); MoF/PAP/ISBnews communiques",
                                                note=(latest({'0602': "Non-market transfers (1 Jun PGG/Tauron) stay in the file but are not auctions. ",
                                                              '0630': "Non-market transfers (1 Jun PGG/Tauron, 29 Jun BGK) stay in the file but are not auctions. "}, R) or "")
                                                     + "MoF offers are used only from their first dated mention."),
          "Index portfolios": dict(as_of="31 May 2022 change (holdings 26 May)" if ge(R, '0601') else "29 Apr 2022 change",
                                   published="27 May 2022" if ge(R, '0601') else "27 Apr 2022", source="GPW Benchmark 'TBSP.Index (Komunikat)'",
                                   note=("TBSP.Index only (no GPWB 1-3Y/1-4Y sub-indices in 2022): the 1-3Y/1-4Y buckets are rule-based replicas."
                                         + (" 31 May change: OK0724 enters, 17 bonds." if ge(R, '0601') else "")
                                         + (" The 30 Jun change (28 Jun: PS0123 leaves) is quoted in text only." if ge(R, '0629') else ""))),
          "WZ coupons": dict(as_of="May/Nov lines 6.68% from 25 May 2022; Jan/Jul lines (WZ0124, WZ0126) 3.21% from 25 Jan 2022", published="20 May 2022 (MoF notice)",
                             source="MoF rate notices (WIBOR 6M 6.67/6.68/6.69)", note="No reset in June; next reset of the Jan/Jul lines 25 Jul 2022."),
          "NBP rates, MPC comments": dict(as_of=("8 Jun 2022 decision (+75bp)" if ge(R, '0609') else "5 May 2022 decision (+75bp)") + f"; comments to {W}", published=f"<= {last}",
                                          source="NBP/MPC; PAP Biznes, ISBnews, press interviews (first dated mention)", note=""),
          "NBP asset purchases": dict(as_of="suspended since December 2021", published="9 Dec 2021 (Glapiński)", source="NBP; PAP Biznes",
                                      note="No structural operation in 2022; PLN 144bn bought March 2020-November 2021." + (" Szpunar (10 Jun): no active QT." if ge(R, '0613') else "")),
          "CPI, core CPI, GDP, NBP projection": dict(as_of=("May CPI final" if ge(R, '0617') else ("May CPI flash" if ge(R, '0601') else "Apr CPI final"))
                                                     + ("; core May" if ge(R, '0620') else "; core Apr") + "; Q1 GDP" + ("" if ge(R, '0601') else " flash") + "; NBP March projection",
                                                     published="March (projection)" + (", 31 May (flash CPI, GDP)" if ge(R, '0601') else ", 17 May (GDP flash), 13-16 May (CPI, core)")
                                                     + (", 15 Jun (final CPI)" if ge(R, '0617') else "") + (", 17 Jun (core)" if ge(R, '0620') else ""), source="GUS, NBP", note=""),
          "MoF supply plan & financing": dict(as_of="June 2022 plan" if ge(R, '0601') else "Q2 2022 plan", published="31 May 2022 (PAP 15:03)" if ge(R, '0601') else "31 Mar 2022",
                                              source="MoF; PAP Biznes; ISBnews", note="Budget accounts and financing status from the MoF monthly 'Informacja' (" + ("9 May, 7 Jun" if ge(R, '0608') else "9 May") + ")."),
          "Ratings": dict(as_of=f"to {W}", published="agency releases", source="S&P, Fitch, Moody's; MoF; PAP", note=latest(RAT, R)),
          "Bank views": dict(as_of=f"to {W}", published=f"<= {last}", source="Santander, PKO, ING, Pekao, mBank, Millennium, Credit Agricole, BofA, Goldman, Morgan Stanley; via PAP Biznes and ISBnews",
                             note="Only commentary published by the info cut-off."),
          "Central banks (ECB, Fed, BoE, CNB, MNB, NBR), peer CPI": dict(as_of=f"decisions and prints published by {last}", published="release dates",
                                                                         source="ECB, Fed, BoE, CNB, MNB, NBR; Eurostat, BLS, ONS, CZSO, KSH, INS; pricing via Pound Sterling Live, Reuters, bank research",
                                                                         note="Market pricing quoted with its own date.")}
    return au


def nfa(R):
    W = win(R)
    return dict(input=f"New facts {W} 2022", as_of=W, published=W,
                source="PAP Biznes (strefainwestorow.pl), ISBnews (inwestycje.pl), MoF, NBP, GUS, BGK, GPW Benchmark, Eurostat, BLS, ONS, CZSO, KSH, Pound Sterling Live, central banks, rating agencies, bank research",
                note="Facts placed in the window they were first published; ISBnews/PAP item times are upper bounds.")


# MNB June decision date from the global research (if present)
for g in GF:
    for d in g['cb_decisions']:
        if d['bank'] == 'MNB' and d['date'].startswith('2022-06') and '7.75' in d['rate']:
            dd = d['date']; MNB_JUN = (f"{dd[5:7]}{int(dd[8:]) + 1:02d}" if dd != '2022-06-24' else '0627', f"{int(dd[8:])} Jun")
            for r in DAYS:  # first report whose window contains the decision
                c = CAL[r]
                if c['window_from'] <= dd <= c['window_to']:
                    MNB_JUN = (k(r), f"{int(dd[8:])} Jun"); break

OUT, BASE = {}, None
for R in DAYS:
    C = CAL[R]['C']; w = FX[C]['wibor']; v = CV[R]; fra = v['fra']; L = lab(C)
    x = round((w['3m'] - fra['9x12']) * 100 / 5) * 5
    pr = f"roughly {abs(x)}bp of NBP {'cuts' if x > 0 else 'hikes'}" if abs(x) >= 5 else "no net NBP move"
    fra_lab = L + " close" + (" (15 Jun levels derived from the 16 Jun holiday table)" if R == '2022-06-17' else "")
    fra_s = (f"FRAs at the {fra_lab} (1x4 {fra['1x4']:.2f}, 3x6 {fra['3x6']:.2f}, 6x9 {fra['6x9']:.2f}, 9x12 {fra['9x12']:.2f} vs WIBOR 3M {w['3m']:.2f}) price {pr} within 12 months.")
    pol = nbp(R)
    V = ["The MPC hiked 75bp to 6.00% on 8 Jun (lombard 6.50%, deposit 5.50%); the statement sees inflation declining only gradually."
         if ge(R, '0609') else "The MPC hiked 75bp to 5.25% on 5 May (after +100bp on 6 Apr); Glapiński: hikes continue until inflation is durably falling."]
    V.append(latest(MPCV, R)); V.append(cpi_txt(R)); V.append(latest(SHIELD, R))
    policy = dict(nbp_reference=pol['nbp_reference'], next_mpc_label="MPC next: 7 Jul" if ge(R, '0609') else "MPC next: 8 Jun",
                  pricing_text=fra_s + " " + " ".join(V), risk_text=RISK.get(k(R)) or latest(RISK, R))
    cpi = dict(v=13.9, m="May (GUS final, 15 Jun; flash 13.9%)") if ge(R, '0617') else (dict(v=13.9, m="May flash (GUS, 31 May; 13.8% expected)") if ge(R, '0601') else dict(v=12.4, m="Apr (GUS final, 13 May)"))
    cpi['m'] += "; core 8.5%" if ge(R, '0620') else "; core 7.7% (Apr)"
    proj = PROJ + ("; Q1 GDP 8.5% y/y (second estimate, 31 May; consumption 6.6%, investment 4.3%)" if ge(R, '0601') else "; Q1 GDP flash 8.5% y/y (17 May)") + "."
    macro = dict(cpi=cpi, projection_text=proj, fiscal_text=fiscal_txt(R), fiscal_risk_text=frisk_txt(R),
                 backdrop_text=base_txt(R) + PL[R] + (" Abroad: " + strip(AB[R]) if R in AB else ""))
    calendar = dict(plan_text=plan_txt(R), timing_text=timing_txt(R), events=events(R))
    cp = core_policy(R, x, L); cc = core_cpi(R)
    good = v.get('cds5y') and v.get('pl_bund_10y')
    spr = (f" Poland's 5Y CDS was {v['cds5y']}bp and the 10Y spread to Bunds {v['pl_bund_10y']}bp (Santander daily, {L} close)." if good else
           (f" Poland's 5Y CDS was {v['cds5y']}bp (Santander daily, {L} close)." if v.get('cds5y') else ""))
    regime = (f"Regime: global inflation and fast tightening; the NBP {'hiked to 6.00% on 8 Jun' if ge(R, '0609') else 'is at 5.25% (decision 8 Jun)'} while FRAs price {pr}; "
              f"the ECB is at -0.50% ({'lift-off signalled for July' if ge(R, '0610') else 'July lift-off flagged'}), the Fed at {'1.50-1.75% after +75bp on 15 Jun' if ge(R, '0616') else '0.75-1.00%'}, "
              f"the BoE at {'1.25%' if ge(R, '0617') else '1.00%'}, the CNB at {'7.00%' if ge(R, '0623') else '5.75%'} and the MNB at {MNB(R)[0]:.2f}%.")
    core_text = regime + spr + (" " + GLOB[R].strip() if R in GLOB else "")
    tk = list(TK0); tk[2] = latest(SUP, R)
    od = dict(policy=pol,
              facts=dict(policy=policy, macro=macro, calendar=calendar, core_policy={'_replace': True, '_value': cp}, core_cpi={'_replace': True, '_value': cc},
                         core_policy_note=cp_note(R), core_text=core_text),
              quasi_takeaways=tk, audit_updates=audit_updates(R), new_facts_audit=nfa(R))
    if R == DAYS[0]:
        od['quasi_lede'] = QL
    adds = ops_add(R)
    if adds:
        od['mof_ops_add'] = adds
    OUT[R] = od
    if R == DAYS[0]:
        BASE = dict(policy=policy, macro=macro, calendar=calendar, core_policy=cp, core_cpi=cc, core_policy_note=cp_note(R), core_text=core_text)
(SP / 'jun').mkdir(parents=True, exist_ok=True)
json.dump(OUT, open(SP / 'jun/facts_days.json', 'w'), indent=1, ensure_ascii=False)
json.dump(dict(facts=BASE, quasi=dict(lede=QL, takeaways_html=[t for t in [TK0[0], TK0[1], SUP['0531'], TK0[3]]],
                                      sources="Catalyst daily statistics (GPW); BGK and PFR issue terms (2022 master quasi_master.json)"),
               audit_extra=AUDIT_EXTRA), open(SP / 'jun/seed_base.json', 'w'), indent=1, ensure_ascii=False)
print('ok', len(OUT), 'days; switch', round(SW_S, 1), round(SW_O, 1), 'sale', AU_S, AU_D, 'MNB', MNB_JUN, 'global digests', len(AB))
