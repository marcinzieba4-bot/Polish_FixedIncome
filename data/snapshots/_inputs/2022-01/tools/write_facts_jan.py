"""Per-day point-in-time narrative for the 3-31 Jan 2022 reports -> SP/jan/facts_days.json (merged into the day specs by build_specs_jan.py).
No seed: the chain starts from data/snapshots/2021-12-30 (its facts.json is the state going in).
Every statement sits in the window in which it was first published (research/facts_*.json, baseline_poland.json, notes_*.md).
Key placements (Warsaw time, CET):
- MoF January plan, Q1 plan and 2022 auction calendar: PAP 31 Dec 12:03 -> R 3 Jan (PDFs created 29 Dec were drafts, not published).
- Non-market OK0724 taps (OT0724 3.0bn and OU0724 0.26bn on 30 Dec, OW0724 0.06bn on 31 Dec 12:23) -> R 3 Jan (not auctions).
- MPC +50bp to 2.25% (4 Jan, PAP 16:05) -> R 5 Jan; Glapinski conference (5 Jan 15:00) -> R 7 Jan; next MPC 8 Feb first dated PAP 11 Jan 12:10 -> R 12 Jan.
- December flash CPI 8.6% (7 Jan 10:00) -> R 10 Jan; final 8.6% (14 Jan) -> R 17 Jan; core 5.3% (17 Jan 14:00) -> R 18 Jan.
- 13 Jan switch: offer 11 Jan 11:29 -> R 12 Jan; results 13 Jan 13:19 -> R 14 Jan. 27 Jan sale: offer PAP 25 Jan 15:02 -> R 26 Jan; results PAP 27 Jan
  11:39 (+ additional sale) -> R 28 Jan. February plan (31 Jan 15:03) is after the last info cut-off.
- WZ0124/WZ0126 coupon 3.21% from 25 Jan: MoF notice 20 Jan -> R 21 Jan (the engine takes the coupon from the 2022 master floaters file).
- TBSP 30 Dec change (published 28 Dec 17:41) in force from R 3 Jan (spec loads the portfolio); the 31 Jan change (PDF 27 Jan, Last-Modified 17:18) is quoted
  in text from R 28 Jan and takes effect after the 31 Jan session (February reports).
- Scope outlook to negative (18 Jan) -> R 19 Jan; Glapinski to Bloomberg (PAP digest 21 Jan 18:38, upper bound) -> R 24 Jan; MNB +50bp (25 Jan 14:00) -> R 26 Jan;
  FOMC (26 Jan 20:00) -> R 27 Jan.
usage: python write_facts_jan.py [SP]"""
import json, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[5]
IN = REPO / 'data/snapshots/_inputs/2022-01'
RS = IN / 'research'
SP = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/582353896974/scratchpad')
sys.path.insert(0, str(IN / 'tools'))
from build_specs_jan import CAL, DAYS  # noqa: E402
FX = json.load(open(RS / 'fixings.json'))['by_date']
CV = {**json.load(open(RS / 'curves_pap_1.json')), **json.load(open(RS / 'curves_pap_2.json'))}
DER = json.load(open(RS / 'derived_1230.json'))['2022-01-03']
PL = {**json.load(open(RS / 'facts_poland_1.json'))['digest'], **json.load(open(RS / 'facts_poland_2.json'))['digest']}
G1, G2 = json.load(open(RS / 'facts_global_1.json')), json.load(open(RS / 'facts_global_2.json'))
AB = {**G1['digest'], **G2['digest']}
GLOB = {**G1['glob'], **G2['glob']}
MASTER = json.load(open(REPO / 'data/snapshots/_inputs/2022-master/mof_operations_master.json'))
WIN = {'2022-01-03': '30 Dec-2 Jan', '2022-01-07': '5-6 Jan', '2022-01-10': '7-9 Jan', '2022-01-17': '14-16 Jan', '2022-01-24': '21-23 Jan', '2022-01-31': '28-30 Jan'}


def k(R):
    return R[5:7] + R[8:]


ge = lambda R, md: k(R) >= md
win = lambda R: WIN.get(R) or f"{int(CAL[R][1][8:])} Jan"
lab = lambda d: f"{int(d[8:])} {'Dec' if d[5:7] == '12' else 'Jan'}"


def latest(d, R):
    ks = [x for x in d if ge(R, x)]
    return d[max(ks)] if ks else None


A = lambda d, ty, ti, no='', sd='': dict(date=d, type=ty, title=ti, note=no, source_date=sd)
strip = lambda s: s.split(': ', 1)[1] if ': ' in s[:22] else s


# ---------------------------------------------------------------- MoF operations (2022 master rows, first dated mention)
def mrows(date, ops):
    return [dict(date=r['date'], settle=r['settle'], type=r['type'], op=r['op'],
                 lines=[dict(series=l['series'], sold=l['sold'], demand=l.get('demand'), avg_yld=l.get('avg_yld'), price=l.get('price')) for l in r['lines']])
            for r in MASTER if r['date'] == date and r['op'] in ops]


SW = [r for r in MASTER if r['date'] == '2022-01-13']
sw_s, sw_o = {}, {}
for r in SW:
    for l in r['lines']:
        if r['type'] == 'S':
            sw_s[l['series']] = sw_s.get(l['series'], 0) + l['sold']
        else:
            sw_o[l['series']] = sw_o.get(l['series'], 0) - l['sold']
SWS, SWB = sum(sw_s.values()), sum(sw_o.values())
SW_TXT = (f" 13 Jan switch: PLN {SWS/1000:.2f}bn sold (WZ1126 {sw_s['WZ1126']/1000:.2f}bn, PS0527 {sw_s['PS0527']/1000:.2f}bn at 3.945% (new 5Y line), DS0432 {sw_s['DS0432']/1000:.2f}bn"
          f" at 3.988%, OK0724 {sw_s['OK0724']/1000:.2f}bn at 3.444%, WZ1131 {sw_s['WZ1131']/1000:.2f}bn) vs {SWB/1000:.2f}bn bought back (PS0422 {sw_o['PS0422']/1000:.2f}bn,"
          f" WZ1122 {sw_o['WZ1122']/1000:.2f}bn, WS0922 {sw_o['WS0922']/1000:.2f}bn, OK0722 {sw_o['OK0722']/1000:.2f}bn), net +{(SWS-SWB)/1000:.2f}bn.")
AU = [r for r in MASTER if r['date'] == '2022-01-27']
au = {l['series']: l['sold'] for r in AU if r['op'] == 'AS' for l in r['lines']}
ad = sum(l['sold'] for r in AU if r['op'] == 'SD' for l in r['lines'])
AU_TXT = (f" 27 Jan sale auction (first since July 2021): PLN {sum(au.values())/1000:.2f}bn sold on 7.32bn demand (WZ1126 {au['WZ1126']/1000:.2f}bn, DS0432 {au['DS0432']/1000:.2f}bn at 4.007%,"
          f" PS0527 {au['PS0527']/1000:.2f}bn at 3.998%, OK0724 {au['OK0724']/1000:.2f}bn at 3.425%, WZ1131 {au['WZ1131']/1000:.2f}bn) plus {ad/1000:.3f}bn in the additional sale;"
          " ~51% of 2022 needs financed.")


def ops_add(R):
    out = []
    if R == '2022-01-03':
        out += mrows('2021-12-30', ('OB',)) + mrows('2021-12-31', ('OB',))  # non-market OK0724 taps (not auctions)
    if R == '2022-01-14':
        out += mrows('2022-01-13', ('AZ', 'ZG'))
    if R == '2022-01-28':
        out += mrows('2022-01-27', ('AS', 'SD'))
    return out


# ---------------------------------------------------------------- policy
def nbp(R):
    if ge(R, '0105'):
        return dict(nbp_reference=2.25, nbp_deposit=1.75, nbp_lombard=2.75,
                    last_change="4 Jan 2022 (+50bp to 2.25%, eff. 5 Jan); earlier +50bp on 8 Dec, +75bp on 3 Nov and +40bp on 6 Oct 2021",
                    next_mpc="2022-02-08" if ge(R, '0112') else "2022-02 (February meeting)")
    return dict(nbp_reference=1.75, nbp_deposit=1.25, nbp_lombard=2.25,
                last_change="8 Dec 2021 (+50bp to 1.75%, eff. 9 Dec); earlier +75bp on 3 Nov and +40bp on 6 Oct 2021", next_mpc="2022-01-04")


MPCV = {'0103': "Glapiński (Business Insider, 30 Dec): NBP sees 2022 CPI at 7.6% on average (November projection 5.8%), peaking at 8.3% in June; read as hawkish groundwork for 4 Jan (+50bp consensus, 75bp debated).",
        '0104': "+50bp expected on 4 Jan (Santander, PKO: the market prices more); Kotecki (Senate MPC candidate): CPI may exceed 10%, rates should keep rising; Glapiński's conference is on 5 Jan at 15:00.",
        '0105': "Senate MPC candidates: Litwiniuk prefers slight hikes and FX tools, Kotecki would not be surprised by more; Glapiński speaks on 5 Jan at 15:00.",
        '0107': "Glapiński (5 Jan): will push for another 50bp in February and keep the 50bp rhythm; 3% (even 4%) is harmless; CPI dips in Q1 on the shield and peaks above 8% around June; EUR/PLN ~4.57 acceptable.",
        '0110': "December flash CPI 8.6% (8.3% expected) seals a February hike in bank views; minutes of 8 Dec: above-target inflation risk persists.",
        '0111': "Citi: 75bp in February possible, 4.25% in 2022; Pekao: 4% by July; Kotecki: 50bp in February likely but may not suffice; Łon: consider ending hikes.",
        '0112': "Kightley (NBP): the shields cut 2022 CPI by ~2.1pp, small 'signal' hikes are ineffective; next decision meeting 8 Feb.",
        '0113': "Banks see the shields prolonging high inflation (Citi: rates above 4%; ING: CPI ~10% in July-August); the Senate appointed Kotecki and Litwiniuk to the MPC (from 26 Jan); next decision 8 Feb.",
        '0117': "Economists see January CPI above 9%, near 10%, as the first shield fades; shield 2.0 VAT cuts (Feb-Jul) trim 2022 CPI by ~1.6-2pp; next decision 8 Feb.",
        '0118': "NBP survey of forecasters: 2022 CPI 7.4%, reference rate 3.0% at end-2022; Crédit Agricole: +50bp in February, +25bp in March, market pricing above 4% excessive; Łon floats a February hold.",
        '0119': "Hardt and Gatnar call for an ECB-style strategy review of the NBP; next decision 8 Feb.",
        '0120': "Sejm MPC candidates: Janczyk calls current rates 'adequate', Ostrowska stresses uncertainty; PKO sees the short end overvalued versus priced hikes.",
        '0121': "Fitch Solutions: reference rate 3% at end-2022 with upside risk; next decision 8 Feb.",
        '0124': "Glapiński (Bloomberg, 21 Jan): rates should rise more than markets expect and he will argue for a longer cycle; Goldman lifts its NBP peak to 4%.",
        '0125': "Glapiński's remarks repriced the short end (PKO: 3.25-3.50% after two meetings); Łon prefers no February hike.",
        '0126': "New MPC member Kotecki: overheating and a late reaction, demand must be tamed first; Gatnar: rates slightly above 3%, CPI ~9.5% in January-February; Hardt: MPC marginalised on bond purchases.",
        '0127': "Kotecki (DGP): January CPI may be double-digit, high inflation to 2024, hikes 'until it works'; Kotecki and Litwiniuk replace Gatnar and Kropiwnicki; Janczyk's Sejm vote postponed to 8-9 Feb.",
        '0128': "Ancyparowicz: +50bp in February likely; Kotecki: hikes 'until it works'; next decision 8 Feb.",
        '0131': "Pekao sees the reference rate at 4% by mid-year and CPI at target only in 2024; President Duda nominated Glapiński for a second term (29 Jan); next decision 8 Feb."}

SHIELD = {'0103': "The anti-inflation shield (VAT on energy cut to 8%, excise cuts, protective allowance) runs in Jan-Mar; 0% VAT on food from 1 Feb was announced on 23 Dec.",
          '0110': "PM: shield 2.0 next week, VAT on fuel 23%->8% from 1 Feb.",
          '0112': "Shield 2.0 (11 Jan): from 1 Feb to end-July VAT 0% on food and gas and 8% on fuels, cost PLN 15-20bn; PM: 2022 CPI 6-7% or more; NBP: shields -2.1pp on 2022 CPI.",
          '0114': "Shield 2.0 (VAT 0% on food and gas, 8% on fuels from 1 Feb to end-July; cost PLN 15-20bn) passed by the Sejm on 13 Jan.",
          '0124': "Shield 2.0 VAT cuts (Feb-Jul) amended by the Senate; seen trimming 2022 CPI by ~1.6-2pp.",
          '0127': "The Sejm rejected the Senate's amendments to the shield 2.0 VAT law (26 Jan).",
          '0128': "President signed the shield 2.0 VAT cuts (27 Jan): VAT 0% on food and gas, 8% on fuels from 1 Feb.",
          '0131': "Shield 2.0 VAT cuts in force from 1 Feb (signed 27 Jan); fuel prices seen ~70gr/l lower."}


def cpi_txt(R):
    if ge(R, '0117'):
        s = "December CPI 8.6% (final, 14 Jan; flash 8.6%, +0.9% m/m), the highest since 2000"
    elif ge(R, '0110'):
        s = "December flash CPI 8.6% (7 Jan; 8.3% expected; +0.9% m/m, food +2.1% m/m), the highest since 2000"
    else:
        s = "November CPI 7.8% (final, 15 Dec); December flash due 7 Jan" + (" (8.3% expected)" if ge(R, '0107') else "")
    return s + ("; core 5.3% in December (17 Jan; 5.2% expected)." if ge(R, '0118') else "; core 4.7% in November.")


RISK = {'0103': "The curve ended 2021 at multi-year highs; risks: the 4 Jan MPC (+50bp consensus, 75bp debated), Glapiński's 5 Jan conference, the 13 Jan switch and the 27 Jan sale (first since July).",
        '0104': "First 2022 session: yields +~10bp; risks: the 4 Jan MPC (+50bp consensus, FRAs price more), Glapiński (5 Jan 15:00), FOMC minutes (5 Jan), December flash CPI (7 Jan).",
        '0105': "The MPC hiked 50bp as expected and the long end sold off; risks: Glapiński's conference (5 Jan 15:00), FOMC minutes (5 Jan), December flash CPI and US payrolls (7 Jan).",
        '0107': "Glapiński keeps the 50bp rhythm; risks: December flash CPI (7 Jan, 8.3% expected), US payrolls (7 Jan), global yields after hawkish FOMC minutes, the 13 Jan switch.",
        '0110': "Flash CPI 8.6% beat; risks: global yields (UST10 near 1.8%), US CPI (12 Jan), the 13 Jan switch, shield 2.0 details, US-Russia talks (10-13 Jan).",
        '0111': "The 10Y moved above 4% for the first time in eight years; risks: US CPI (12 Jan), the 13 Jan switch, shield 2.0, US-Russia/NATO talks.",
        '0112': "Shield 2.0 announced and the short end rallied; risks: the 13 Jan switch (new PS0527), US CPI (12 Jan), NATO-Russia talks, final CPI (14 Jan).",
        '0113': "Short-end rally extends on shield 2.0; risks: the 13 Jan switch, final December CPI (14 Jan), core CPI (17 Jan), Fed speakers.",
        '0114': "The switch raised net PLN 0.21bn and yields fell again; risks: final December CPI (14 Jan), core CPI (17 Jan), global yields, Russia-Ukraine tension.",
        '0117': "CPI 8.6% confirmed; risks: core CPI (17 Jan), December wages and industry (21 Jan), global yields (Fed hawks), Russia-Ukraine tension, gas prices.",
        '0118': "Core 5.3% above consensus; risks: global yields (UST2 near 1%), December wages/industry/PPI (21 Jan), WZ Jan/Jul coupon notice, Russia-Ukraine.",
        '0119': "Global yield uptrend (UST2 >1%, Brent 7-year high); Scope cut its outlook; risks: UK/EZ CPI, December data (21 Jan), the 27 Jan auction.",
        '0120': "Curve rallied ~10bp despite global moves; risks: December data (21 Jan), Russia-Ukraine CDS widening, the FOMC (26 Jan), the 27 Jan auction.",
        '0121': "WZ Jan/Jul coupon set at 3.21%; EUR/PLN capped at 4.50; risks: December wages/industry/PPI (21 Jan), retail (24 Jan), the FOMC (26 Jan), Russia-Ukraine.",
        '0124': "Hot December data and Glapiński's 'more than markets expect' threaten the short-end rally; risks: retail sales (24 Jan), the FOMC (26 Jan), the 27 Jan auction, Ukraine.",
        '0125': "Short end repriced ~25-30bp on Glapiński and Ukraine risk weighed on the zloty; risks: the FOMC (26 Jan), the 27 Jan sale auction (offer due 25 Jan), MNB (25 Jan).",
        '0126': "MoF offers PLN 3-6bn on 27 Jan; risks: the FOMC (26 Jan 20:00), the auction, Russia-Ukraine, the zloty near 4.59.",
        '0127': "FOMC signals a March lift-off and an early-March end to QE; risks: the 27 Jan auction (3-6bn), Ukraine, the 8 Feb MPC.",
        '0128': "MoF sold the full PLN 6.0bn on 7.3bn demand and ~51% of 2022 needs are financed; risks: post-Fed repricing (five hikes priced), Ukraine, the 31 Jan TBSP change, the February plan.",
        '0131': "Short end +~6bp on Friday; risks: the February MoF plan (due 31 Jan), ECB/BoE/CNB (3 Feb), the 8 Feb MPC (+50bp expected), Ukraine, January flash CPI only in February."}

PROJ = ("NBP November projection (3 Nov; unchanged rates at 0.50%): CPI 4.9% / 5.8% / 3.6% (2021-23), GDP 5.3% / 4.9% / 4.9%; NBP preliminary estimate (Glapiński, 30 Dec):"
        " 2022 CPI 7.6% on average, peak 8.3% in June, 6.2% in December; Q3 GDP 5.3% y/y")

RAT0 = "S&P A- stable; Fitch A- stable; Moody's A2 stable; 2022 review dates: Fitch 18 Feb, S&P 1 Apr, Moody's 29 Apr"
RAT = {'0103': RAT0 + ".", '0119': RAT0 + "; Scope affirmed A+ but cut the outlook to negative (18 Jan: governance, EU relations, public finances).",
       '0128': RAT0 + "; Scope A+ negative (18 Jan); Moody's (27 Jan): withholding of EU funds is credit negative; Fitch (26 Jan): EU relations key for the rating."}


def fiscal_txt(R):
    s = "Central budget surplus PLN 50.4bn after November (31 Dec)"
    s += latest({'0103': "; Kościński (31 Dec): 2021 deficit at most PLN 30bn", '0111': "; Kościński (10 Jan): 2021 deficit ~PLN 35bn",
                 '0113': "; Skuza (12 Jan): 2021 deficit PLN 25-26bn"}, R)
    s += latest({'0103': "; 2022 budget act passed by the Sejm on 17 Dec (deficit PLN 29.9bn, CPI 3.3%) awaits the Senate",
                 '0114': "; the Senate amended the 2022 budget (12 Jan: CPI 7.6%, +20bn for health); PM: a budget amendment highly probable in H2 2022",
                 '0128': "; the Sejm passed the 2022 budget without the Senate amendments (27 Jan); PM: a budget amendment highly probable in H2 2022"}, R)
    s += "; State Treasury debt ~PLN 1,138bn at end-2021 (MoF estimate, 20 Jan)" if ge(R, '0121') else ""
    return s + "."


def frisk_txt(R):
    s = latest({'0103': "MoF (31 Dec): at least 40% of 2022 borrowing needs prefinanced, budget accounts above PLN 80bn",
                '0111': "MoF (10 Jan): budget accounts PLN 92.4bn at end-2021, ~46% of 2022 needs prefinanced",
                '0114': "MoF: ~48% of 2022 needs financed after the 13 Jan switch; accounts PLN 92.4bn at end-2021",
                '0128': "MoF: ~51% of 2022 needs financed after the 27 Jan auction"}, R)
    s += "; FX on budget accounts EUR 6.1bn at end-2021; 2021 retail bond sales a record PLN 43.3bn" if ge(R, '0118') else ""
    s += "; NBP asset purchases suspended (Glapiński, 9 Dec; can restart)"
    s += "; non-residents held PLN 125.7bn (15.5%) of domestic SPW at end-November"
    s += (SW_TXT.replace(" 13 Jan switch", "; 13 Jan switch").rstrip('.') if ge(R, '0114') else "")
    s += (AU_TXT.replace(" 27 Jan sale", "; 27 Jan sale").rstrip('.') if ge(R, '0128') else "")
    return s + ". " + latest(RAT, R)


def base_txt(R):
    pol = ("The NBP hiked 50bp to 2.25% on 4 Jan (after +40bp in October, +75bp in November and +50bp in December)" if ge(R, '0105')
           else "The NBP reference rate is 1.75% after hikes of 40bp (6 Oct), 75bp (3 Nov) and 50bp (8 Dec); the next decision is on 4 Jan")
    c = "; CPI " + ("8.6% in December" + ("" if ge(R, '0117') else " (flash)") if ge(R, '0110') else "7.8% in November") + "; Q3 GDP 5.3% y/y"
    return pol + c + ". Ratings: S&P A- stable, Fitch A- stable, Moody's A2 stable. "


# ---------------------------------------------------------------- calendar
PLAN_JAN = ("MoF January plan and Q1 plan (31 Dec): a switch on 13 Jan selling OK0724, WZ1126, the new 5Y PS0527, WZ1131 and DS0432 and buying back PS0422, OK0722, WS0922"
            " and WZ1122, then the first sale auction since July 2021 on 27 Jan (PLN 3-6bn); Q1: 3-4 sale auctions for PLN 16-26bn and 2-3 switches; no T-bills;"
            " 2022 calendar: two auctions a month.")


def plan_txt(R):
    s = PLAN_JAN + " Non-market OK0724 taps at end-2021 (OT0724 PLN 3.0bn to the Reprivatisation Fund and OU0724 0.26bn on 30 Dec, OW0724 0.06bn on 31 Dec): not auctions."
    if R in ('2022-01-12', '2022-01-13'):
        s += " Switch offer (11 Jan): lines as planned, including the new PS0527."
    if ge(R, '0114'):
        s += SW_TXT
    if R in ('2022-01-26', '2022-01-27'):
        s += " Sale offer (25 Jan): OK0724, WZ1126, PS0527, WZ1131 and DS0432 for PLN 3-6bn on 27 Jan; February retail bond rates +50bp."
    if ge(R, '0128'):
        s += AU_TXT
    s += " BGK: no FPC calendar or tender news in the January windows."
    s += " TBSP.Index: the 30 Dec change is in force (OK0722 out, 15 bonds)."
    if ge(R, '0128'):
        s += " The 31 Jan change (27 Jan): no entries or exits (15 bonds), WS0922 -487k units; effective after the 31 Jan session."
    if ge(R, '0131'):
        s += " No February plan by the info cut-off."
    return s


def timing_txt(R):
    s = "MoF resumes sale auctions in 2022 (first on 27 Jan, PLN 3-6bn) after switch-only operations since August 2021; two auctions a month in the 2022 calendar. "
    if ge(R, '0128'):
        s += "January supply is done (13 Jan switch net +0.21bn, 27 Jan sale 6.0bn + 0.28bn additional); the February plan is due at the end of January. "
    elif ge(R, '0114'):
        s += "The 13 Jan switch is done (net +0.21bn); next: the 27 Jan sale auction (PLN 3-6bn). "
    else:
        s += "Next operations: the 13 Jan switch and the 27 Jan sale auction (PLN 3-6bn). "
    s += ("Next MPC: 4 Jan (+50bp consensus, 75bp debated)." if not ge(R, '0105') else
          ("Next MPC: 8 Feb (+50bp expected)." if ge(R, '0112') else "Next MPC: February 2022 (+50bp expected)."))
    return s


def events(R):
    ev = [A('2022-01-04', 'MPC', 'MPC decision (one-day meeting)', '+50bp consensus; 75bp debated.', 'NBP, 23 Dec'),
          A('2022-01-05', 'MPC', 'Glapiński press conference', '15:00.', 'NBP, 3 Jan') if ge(R, '0104') else None,
          A('2022-01-05', 'CB', 'FOMC minutes (14-15 Dec)', '', 'Fed calendar'),
          A('2022-01-07', 'Data', 'GUS December flash CPI', '8.3% expected.' if ge(R, '0107') else '', 'GUS calendar'),
          A('2022-01-07', 'Data', 'US payrolls (December); euro-area flash HICP', '', 'BLS, Eurostat'),
          A('2022-01-12', 'Data', 'US CPI (December)', '7.0% expected.', 'BLS'),
          A('2022-01-13', 'Auction', 'MoF switch auction', 'Sells OK0724, WZ1126, PS0527 (new), WZ1131, DS0432; buys back PS0422, OK0722, WS0922, WZ1122.',
            'MoF offer, 11 Jan' if ge(R, '0112') else 'MoF January plan, 31 Dec'),
          A('2022-01-13', 'Data', 'NBP current account (November)', '', 'NBP calendar'),
          A('2022-01-14', 'Data', 'GUS final December CPI', '', 'GUS calendar'),
          A('2022-01-17', 'Data', 'NBP core inflation (December)', '5.2% expected.' if ge(R, '0114') else '', 'NBP calendar'),
          A('2022-01-19', 'Data', 'UK CPI (December)', '', 'ONS'),
          A('2022-01-20', 'Data', 'Euro-area final HICP; ECB account', '', 'Eurostat, ECB'),
          A('2022-01-21', 'Data', 'GUS December wages, employment, industry, PPI, construction', 'Industry 13.8%, wages 9.1% expected.' if ge(R, '0118') else '', 'GUS calendar'),
          A('2022-01-24', 'Data', 'GUS December retail sales', '', 'GUS calendar'),
          A('2022-01-25', 'Cash flow', 'WZ Jan/Jul coupon reset (WZ0124, WZ0126)', 'New coupon 3.21% (MoF, 20 Jan).' if ge(R, '0121') else 'WIBOR 6M-based; notice due ~20 Jan.',
            'MoF notice, 20 Jan' if ge(R, '0121') else 'bond terms'),
          A('2022-01-25', 'CB', 'MNB decision', '', 'MNB calendar'),
          A('2022-01-26', 'CB', 'FOMC decision (25-26 Jan)', 'March lift-off signal expected.', 'Fed calendar'),
          A('2022-01-26', 'Data', 'NBP M3 (December); GUS unemployment', '', 'NBP/GUS calendars'),
          A('2022-01-27', 'Auction', 'MoF sale auction', 'OK0724, WZ1126, PS0527, WZ1131, DS0432; PLN 3-6bn.' if ge(R, '0126') else 'PLN 3-6bn (January plan).',
            'MoF offer, 25 Jan' if ge(R, '0126') else 'MoF January plan, 31 Dec'),
          A('2022-01-31', 'Index', 'TBSP.Index periodic change (effective after the session)', 'No entries or exits; WS0922 -487k units.' if ge(R, '0128') else 'Maturity-window changes.',
            'GPW Benchmark' + (', 27 Jan' if ge(R, '0128') else ' rules')),
          A('2022-02-03', 'CB', 'ECB, BoE and CNB decisions', '', 'ECB/BoE/CNB calendars'),
          A('2022-02-08', 'MPC', 'MPC decision', '+50bp expected.', 'NBP (PAP, 11 Jan)') if ge(R, '0112') else None]
    return sorted([e for e in ev if e and e['date'] >= CAL[R][0]], key=lambda e: (e['date'], e['type']))


# ---------------------------------------------------------------- core (central banks, CPI)
def core_policy(R, x, L):
    hk = f"FRAs ~{abs(x)}bp of {'cuts' if x > 0 else 'hikes'} within 12M ({L} close)" if abs(x) >= 5 else f"FRAs: no net move within 12M ({L} close)"
    P = dict(bank="NBP", rate=2.25 if ge(R, '0105') else 1.75, rate_disp="2.25" if ge(R, '0105') else "1.75",
             last="hiked 4 Jan 2022 (+50bp to 2.25%)" if ge(R, '0105') else "hiked 8 Dec 2021 (+50bp to 1.75%)",
             next=("8 Feb 2022" if ge(R, '0112') else "Feb 2022") if ge(R, '0105') else "4 Jan 2022",
             stance=latest({'0103': "Hiking; +50bp expected on 4 Jan", '0105': "Hiking; further, data-dependent tightening",
                            '0107': "Hiking; 50bp rhythm, one more 50bp backed (Glapiński)", '0124': "Hiking; 'more than markets expect' (Glapiński)"}, R), tone="avoid", pricing=hk)
    E = dict(bank="ECB depo", rate=-0.5, rate_disp="-0.50", last="16 Dec 2021: held; PEPP ends March 2022, APP EUR40/30/20bn", next="3 Feb 2022",
             stance="On hold; a 2022 hike 'very unlikely' (Lagarde)", tone="wait",
             pricing=latest({'0103': "no quantified pricing; Holzmann, Knot hawkish (30 Dec)", '0111': "first hike priced for October 2022 (OIS, 10 Jan)",
                             '0125': "markets start to price a 2022 hike (24 Jan)", '0126': "DB sees hikes from December 2022 (25 Jan)"}, R))
    U = dict(bank="Fed", rate=0.125, rate_disp="0-0.25",
             last="26 Jan 2022: held; hike 'soon', QE ends early March" if ge(R, '0127') else "15 Dec 2021: held; taper doubled to $30bn/month, dots: three 2022 hikes",
             next="15-16 Mar 2022" if ge(R, '0127') else "25-26 Jan 2022",
             stance="On hold; March lift-off signalled, runoff after" if ge(R, '0127') else ("On hold; minutes: hikes sooner or faster, runoff soon" if ge(R, '0107') else "On hold; purchases end in March, hikes from 2022"),
             tone="wait",
             pricing=latest({'0103': "first hike in March (Goldman, 31 Dec)", '0105': "three 2022 hikes, March not fully priced (4 Jan)", '0107': "75% for March (6 Jan)",
                             '0111': ">70% for March, Goldman sees four (10 Jan)", '0112': "March nearly fully priced, 84-86bp by end-2022 (11 Jan)",
                             '0117': "three to four 2022 hikes (14 Jan)", '0118': "four 2022 hikes priced (17 Jan)", '0125': "March fully priced, four 2022 hikes (24 Jan)",
                             '0128': "five 2022 hikes priced after Powell (27 Jan)", '0131': "five hikes; 50bp in March debated (28 Jan)"}, R))
    K = dict(bank="BoE", rate=0.25, rate_disp="0.25", last="hiked 16 Dec 2021 (+15bp to 0.25%, 8-1)", next="3 Feb 2022",
             stance="Hiking; 'modest tightening' likely needed", tone="avoid",
             pricing=latest({'0103': "~85% for February, May fully priced (30 Dec)", '0110': "~100bp over 12 months (7 Jan)", '0113': "~75% for February (12 Jan)",
                             '0120': "~90% for February after UK CPI (19 Jan)", '0126': "four 2022 hikes (26 Jan)", '0128': "3 Feb hike plus ~three more (27 Jan)"}, R))
    Z = dict(bank="CNB", rate=3.75, rate_disp="3.75", last="hiked 22 Dec 2021 (+100bp to 3.75%)", next="3 Feb 2022", stance="Hiking", tone="avoid", pricing="no pricing found")
    H = dict(bank="MNB", rate=2.9 if ge(R, '0126') else 2.4, rate_disp="2.90" if ge(R, '0126') else "2.40",
             last="hiked 25 Jan 2022 (+50bp to 2.90%)" if ge(R, '0126') else "hiked 14 Dec 2021 (+30bp; 1W deposit rate set weekly above it)",
             next="Feb 2022" if ge(R, '0126') else "25 Jan 2022", stance="Hiking monthly; 1W deposit rate set weekly", tone="avoid",
             pricing=latest({'0103': "1W deposit 4.00% (30 Dec)", '0107': "1W deposit held at 4.00% (6 Jan)", '0128': "1W deposit 4.30% (27 Jan)"}, R))
    O = dict(bank="BNR", rate=2.0 if ge(R, '0111') else 1.75, rate_disp="2.00" if ge(R, '0111') else "1.75",
             last="hiked 10 Jan 2022 (+25bp to 2.00%)" if ge(R, '0111') else "hiked 9 Nov 2021 (+25bp to 1.75%)", next="Feb 2022" if ge(R, '0111') else "10 Jan 2022",
             stance="Hiking", tone="avoid", pricing="not found")
    return {"Poland": P, "Euro area": E, "United States": U, "United Kingdom": K, "Czechia": Z, "Hungary": H, "Romania": O}


def core_cpi(R):
    return {"Poland": dict(v=8.6, m="Dec") if ge(R, '0117') else (dict(v=8.6, m="Dec flash") if ge(R, '0110') else dict(v=7.8, m="Nov")),
            "Euro area": dict(v=5.0, m="Dec" + ("" if ge(R, '0121') else " flash") + " (core 2.6)") if ge(R, '0110') else dict(v=4.9, m="Nov (core 2.6)"),
            "United States": dict(v=7.0, m="Dec (core 5.5)") if ge(R, '0113') else dict(v=6.8, m="Nov (core 4.9)"),
            "United Kingdom": dict(v=5.4, m="Dec (core 4.2)") if ge(R, '0120') else dict(v=5.1, m="Nov (core 4.0)"),
            "Czechia": dict(v=6.6, m="Dec") if ge(R, '0113') else dict(v=6.0, m="Nov"),
            "Hungary": dict(v=7.4, m="Dec (core 6.4)") if ge(R, '0117') else dict(v=7.4, m="Nov (core 5.3)"),
            "Romania": dict(v=8.19, m="Dec") if ge(R, '0117') else dict(v=7.8, m="Nov")}


def cp_note(R):
    return ("Real rate = policy rate − latest CPI. Fed rate = midpoint of the range. Sources: NBP/MPC, ECB, Fed, BoE, CNB, MNB, NBR press releases; CPI releases of GUS, Eurostat, BLS, ONS, CZSO, KSH, INS"
            " published by the info cut-off (latest decisions: NBP " + ("4 Jan" if ge(R, '0105') else "8 Dec") + ", ECB 16 Dec, Fed " + ("26 Jan" if ge(R, '0127') else "15 Dec")
            + ", BoE 16 Dec, CNB 22 Dec, MNB " + ("25 Jan" if ge(R, '0126') else "14 Dec") + ", NBR " + ("10 Jan" if ge(R, '0111') else "9 Nov")
            + "). Market pricing is quoted with its own date; numeric Fed/ECB/BoE probabilities come from dated strategist and press quotes (no CME FedWatch quotes found).")


# ---------------------------------------------------------------- quasi
TK0 = ["<b>FPC fixed lines trade ~{lo}-{hi}bp over the POLGB curve</b> (average {avg}bp); widest ASW {widest} at {widest_asw}bp. Same State Treasury guarantee as POLGBs.",
       "<b>Best pickup: {best}</b> ({best_sp}bp vs POLGB). For buy-and-hold books the guarantee makes the pickup attractive; liquidity is the cost.",
       "<b>Supply:</b> no BGK FPC tender or calendar was announced in January; NBP bond purchases are suspended (9 Dec), so a key buyer of FPC/PFR paper is gone.",
       "<b>Use primary offers, not Catalyst:</b> trades are small retail lots and some lines go weeks without a print; PFR lines did not trade in January."]

# ---------------------------------------------------------------- audit


def audit_updates(R):
    W = win(R); last = W.split('-')[-1]
    mof_asof = "27 Jan 2022 sale auction" if ge(R, '0128') else ("13 Jan 2022 switch" if ge(R, '0114') else "9 Dec 2021 switch")
    mof_pub = "27 Jan (PAP 11:39)" if ge(R, '0128') else ("13 Jan (13:19)" if ge(R, '0114') else "9 Dec 2021 (ISBnews 13:17)")
    return {"MoF auctions & switch results": dict(as_of=mof_asof, published=mof_pub, source="MoF wholesale-bond database (2022 master); MoF/PAP/ISBnews communiques",
                                                  note="Non-market OK0724 taps (30-31 Dec) stay in the file but are not auctions. MoF offers are used only from their first dated mention."),
            "Index portfolios": dict(as_of="30 Dec 2021 change", published="28 Dec 2021 (17:41)", source="GPW Benchmark 'TBSP.Index (Komunikat)'",
                                     note="TBSP.Index only (no GPWB 1-3Y/1-4Y sub-indices in 2022): the 1-3Y/1-4Y buckets are rule-based replicas. 30 Dec change: OK0722 out, 15 bonds."
                                     + (" The 31 Jan change (27 Jan: no entries or exits) is quoted in text only." if ge(R, '0128') else "")),
            "WZ coupons": dict(as_of=("Jan/Jul lines (WZ0124, WZ0126) 3.21% from 25 Jan 2022; " if ge(R, '0121') else "Jan/Jul lines (WZ0124, WZ0126) 0.25% from 25 Jul 2021; ")
                               + "May/Nov lines 2.02% from 25 Nov 2021", published="20 Jan 2022 (gov.pl notice)" if ge(R, '0121') else "22 Nov 2021 (gov.pl page date)",
                               source="MoF rate notices" + (" (WIBOR 6M 3.19/3.21/3.22)" if ge(R, '0121') else " (WIBOR 6M 2.01/2.02/2.04)"),
                               note="Next reset of the May/Nov lines 25 May 2022." if ge(R, '0121') else "Jan/Jul lines reset on 25 Jan 2022 (notice due ~20 Jan)."),
            "NBP rates, MPC comments": dict(as_of=("4 Jan 2022 decision (+50bp)" if ge(R, '0105') else "8 Dec 2021 decision (+50bp)") + f"; comments to {W}", published=f"<= {last}",
                                            source="NBP/MPC; PAP Biznes, ISBnews, press interviews (first dated mention)", note=""),
            "NBP asset purchases": dict(as_of="9 Dec 2021 (suspended)", published="9 Dec 2021 (Glapiński)", source="NBP; PAP Biznes",
                                        note="Last purchase 17 Nov 2021; no purchases in January."),
            "CPI, core CPI, GDP, NBP projection": dict(as_of=("Dec CPI final" if ge(R, '0117') else ("Dec CPI flash" if ge(R, '0110') else "Nov CPI final"))
                                                       + ("; core Dec" if ge(R, '0118') else "; core Nov") + "; Q3 GDP; NBP November projection and 30 Dec preliminary estimate",
                                                       published="3 Nov (projection), 30 Nov (GDP), 30 Dec (NBP estimate)" + (", 7 Jan (flash CPI)" if ge(R, '0110') else "")
                                                       + (", 14 Jan (final CPI)" if ge(R, '0117') else "") + (", 17 Jan (core)" if ge(R, '0118') else ""), source="GUS, NBP", note=""),
            "MoF supply plan & financing": dict(as_of="January 2022 plan, Q1 plan", published="31 Dec 2021 (PAP 12:03)", source="MoF; PAP Biznes; ISBnews",
                                                note="Financing status from MoF statements (31 Dec, 10 Jan" + (", 13 Jan" if ge(R, '0114') else "") + (", 27 Jan" if ge(R, '0128') else "") + ")."),
            "Ratings": dict(as_of=f"to {W}", published="agency releases", source="S&P, Fitch, Moody's, Scope; MoF; PAP", note=latest(RAT, R)),
            "Bank views": dict(as_of=f"to {W}", published=f"<= {last}", source="Santander, PKO, ING, Pekao, mBank, Millennium, Citi, Crédit Agricole, Goldman; via PAP Biznes and ISBnews",
                               note="Only commentary published by the info cut-off."),
            "Central banks (ECB, Fed, BoE, CNB, MNB, NBR), peer CPI": dict(as_of=f"decisions and prints published by {last}", published="release dates",
                                                                           source="ECB, Fed, BoE, CNB, MNB, NBR; Eurostat, BLS, ONS, CZSO, KSH, INS; pricing via Pound Sterling Live, PAP Biznes, bank research",
                                                                           note="Market pricing quoted with its own date; no CME FedWatch quotes were found for this period.")}


def nfa(R):
    W = win(R)
    return dict(input=f"New facts {W} 2022" if R != '2022-01-03' else "New facts 30 Dec 2021-2 Jan 2022", as_of=W, published=W,
                source="PAP Biznes (strefainwestorow.pl), ISBnews (inwestycje.pl), MoF, NBP, GUS, BGK, GPW Benchmark, Eurostat, BLS, ONS, CZSO, KSH, Pound Sterling Live, central banks, rating agencies, bank research",
                note="Facts placed in the window they were first published; ISBnews/PAP item times are upper bounds.")


OUT = {}
for R in DAYS:
    C = CAL[R][0]; w = FX[C]['wibor']; v = CV[R]; L = lab(C)
    if R == '2022-01-03':
        fra, fra_lab = DER['fra'], "30 Dec close (derived from the 31 Dec table)"
    elif R == '2022-01-07':
        fra, fra_lab = CV['2022-01-05']['fra'], f"4 Jan close (carried: no table for {L})"
    else:
        fra, fra_lab = v['fra'], f"{L} close"
    x = round((w['3m'] - fra['9x12']) * 100 / 5) * 5
    pr = f"roughly {abs(x)}bp of NBP {'cuts' if x > 0 else 'hikes'}" if abs(x) >= 5 else "no net NBP move"
    fra_s = (f"FRAs at the {fra_lab} (1x4 {fra['1x4']:.2f}, 3x6 {fra['3x6']:.2f}, 6x9 {fra['6x9']:.2f}, 9x12 {fra['9x12']:.2f} vs WIBOR 3M {w['3m']:.2f}) price {pr} within 12 months.")
    pol = nbp(R)
    V = ["The MPC hiked 50bp to 2.25% on 4 Jan (lombard 2.75%, deposit 1.75%; fourth hike since October); guidance unchanged: further, data-dependent tightening to bring CPI to target in the medium term."
         if ge(R, '0105') else "The MPC hiked 50bp to 1.75% on 8 Dec (lombard 2.25%, deposit 1.25%); the next decision is on 4 Jan (moved from 12 Jan)."]
    V.append(latest(MPCV, R)); V.append(cpi_txt(R)); V.append(latest(SHIELD, R))
    policy = dict(nbp_reference=pol['nbp_reference'], next_mpc_label=("MPC next: 8 Feb" if ge(R, '0112') else "MPC next: February") if ge(R, '0105') else "MPC next: 4 Jan",
                  pricing_text=fra_s + " " + " ".join(V), risk_text=latest(RISK, R))
    cpi = (dict(v=8.6, m="Dec (GUS final, 14 Jan; flash 8.6%)") if ge(R, '0117') else
           (dict(v=8.6, m="Dec flash (GUS, 7 Jan; 8.3% expected)") if ge(R, '0110') else dict(v=7.8, m="Nov (GUS final, 15 Dec)")))
    cpi['m'] += "; core 5.3%" if ge(R, '0118') else "; core 4.7% (Nov)"
    macro = dict(cpi=cpi, projection_text=PROJ + ".", fiscal_text=fiscal_txt(R), fiscal_risk_text=frisk_txt(R),
                 backdrop_text=base_txt(R) + PL[R] + " Abroad: " + strip(AB[R]))
    calendar = dict(plan_text=plan_txt(R), timing_text=timing_txt(R), events=events(R))
    cp = core_policy(R, x, L); cc = core_cpi(R)
    cds, spr = (DER['cds_31_12'][0], DER['spread_31_12'][0]) if R == '2022-01-03' else (v.get('cds5y'), v.get('pl_bund_10y'))
    sp_s = (f" Poland's 5Y CDS was {cds}bp and the 10Y spread to Bunds {spr}bp (Santander daily, {L} close{', derived' if R == '2022-01-03' else ''})." if cds and spr else "")
    regime = (f"Regime: global yields rising on a hawkish Fed while the NBP {'hiked to 2.25% on 4 Jan' if ge(R, '0105') else 'is at 1.75% (decision 4 Jan)'} and FRAs price {pr}; "
              f"the ECB is at -0.50% (PEPP ends in March), the Fed at 0-0.25% ({'March lift-off signalled on 26 Jan' if ge(R, '0127') else 'March lift-off priced'}), "
              f"the BoE at 0.25%, the CNB at 3.75%, the MNB at {'2.90%' if ge(R, '0126') else '2.40%'} and the NBR at {'2.00%' if ge(R, '0111') else '1.75%'}.")
    core_text = regime + sp_s + " " + GLOB[R].strip()
    od = dict(policy=pol,
              facts=dict(policy=policy, macro=macro, calendar=calendar, core_policy={'_replace': True, '_value': cp}, core_cpi={'_replace': True, '_value': cc},
                         core_policy_note=cp_note(R), core_text=core_text),
              quasi_takeaways=list(TK0), audit_updates=audit_updates(R), new_facts_audit=nfa(R))
    adds = ops_add(R)
    if adds:
        od['mof_ops_add'] = adds
    OUT[R] = od
(SP / 'jan').mkdir(parents=True, exist_ok=True)
json.dump(OUT, open(SP / 'jan/facts_days.json', 'w'), indent=1, ensure_ascii=False)
print('ok', len(OUT), 'days; switch', round(SWS, 1), round(SWB, 1), 'auction', round(sum(au.values()), 1), round(ad, 1))
