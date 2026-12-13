"""Per-day point-in-time narrative for the 31 Jan 2022 (entry seed) and 1-28 Feb 2022 reports -> SP/feb/facts_days.json (merged into
the day specs by build_specs_feb.py) and the seed `base` block -> SP/feb/seed_base.json (make_seed_feb.py).
Every statement sits in the window in which it was first published (research/facts_*.json, baseline_*.json, notes_*.md). CET throughout.
Key placements (Warsaw time):
- February MoF plan: PAP 31 Jan 15:03 -> R 1 Feb (one switch 11 Feb, one sale 24 Feb, no T-bills; BGK: no FPC tenders in February).
- MPC +50bp to 2.75% and reserve ratio 3.5% (8 Feb 15:55) -> R 9 Feb; Glapinski conference (9 Feb 15:00) -> R 10 Feb.
- 11 Feb switch offer (9 Feb) -> R 10 Feb; results 11 Feb -> R 14 Feb (per-line rows from the 2022 master = MoF database; buyback split flagged).
- January CPI: no flash at end-January (first dated 31 Jan -> R 1 Feb); release date 15 Feb first dated 11 Feb -> R 14 Feb; 9.2% (15 Feb) -> R 16 Feb.
- Fitch A- stable affirmed 18 Feb evening -> R 21 Feb. MPC appointments Dabrowski/Wnorowski (18 Feb) -> R 21 Feb.
- Putin's recognition of the DNR/LNR (21 Feb evening, after the Polish close) -> R 22 Feb; troops into Donbas, Nord Stream 2 halted (22 Feb) -> R 23 Feb;
  24 Feb sale offer (ISBnews 22 Feb 15:58) -> R 23 Feb; US warnings of an imminent full-scale attack (23 Feb evening) -> R 24 Feb;
  the invasion (24 Feb early morning), the 24 Feb auction result (PAP 11:35), the NBP swap line for the NBU (16:18), the TBSP 28 Feb change
  (PDF 24 Feb 15:14/18:04) -> R 25 Feb; the weekend SWIFT/central-bank-asset sanctions (26-27 Feb) -> R 28 Feb.
usage: python write_facts_feb.py [SP]"""
import copy, json, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[5]
IN = REPO / 'data/snapshots/_inputs/2022-02'
RS = IN / 'research'
sys.path.insert(0, str(IN / 'tools'))
from cal_feb import CAL, DAYS  # noqa: E402
SP = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/792411463440/scratchpad')
FX = json.load(open(RS / 'fixings.json'))['by_date']
CV = {**json.load(open(RS / 'curves_pap_1.json')), **json.load(open(RS / 'curves_pap_2.json'))}
PL = {**json.load(open(RS / 'facts_poland_1.json'))['digest'], **json.load(open(RS / 'facts_poland_2.json'))['digest']}
G1, G2 = json.load(open(RS / 'facts_global_1.json')), json.load(open(RS / 'facts_global_2.json'))
AB = {**G1['digest'], **G2['digest']}
GLOB = {**G1['glob'], **G2['glob']}
MASTER = json.load(open(REPO / 'data/snapshots/_inputs/2022-master/mof_operations_master.json'))
MON = {'01': 'Jan', '02': 'Feb'}


def k(R):  # comparable key: '0131', '0201', ...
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


def tot(date, op, typ='S'):
    return sum(l['sold'] for r in MASTER if r['date'] == date and r['op'] == op and r['type'] == typ for l in r['lines'])


SW_S = tot('2022-02-11', 'AZ'); SW_B = -tot('2022-02-11', 'AZ', 'O')
SWL = {l['series']: l for r in MASTER if r['date'] == '2022-02-11' and r['op'] == 'AZ' and r['type'] == 'S' for l in r['lines']}
SW_TXT = (f" 11 Feb switch: PLN {SW_S/1000:.2f}bn sold (DS0432 {SWL['DS0432']['sold']/1000:.2f}bn at {SWL['DS0432']['avg_yld']:.3f}%, WZ1126 {SWL['WZ1126']['sold']/1000:.2f}bn,"
          f" PS0527 {SWL['PS0527']['sold']/1000:.2f}bn at {SWL['PS0527']['avg_yld']:.3f}%) vs {SW_B/1000:.2f}bn bought back (PS0422, OK0722, WS0922, WZ1122, PS0123), net +{(SW_S-SW_B)/1000:.2f}bn.")
AU_S = tot('2022-02-24', 'AS'); AU_D = tot('2022-02-24', 'SD')
AUL = {l['series']: l for r in MASTER if r['date'] == '2022-02-24' and r['op'] == 'AS' for l in r['lines']}
AU_DEM = sum((l.get('demand') or 0) for l in AUL.values())
AU_TXT = (f" 24 Feb sale (held on the day of the Russian invasion): PLN {AU_S/1000:.2f}bn sold on {AU_DEM/1000:.2f}bn demand (PS0527 {AUL['PS0527']['sold']/1000:.2f}bn at {AUL['PS0527']['avg_yld']:.3f}%,"
          f" DS0432 {AUL['DS0432']['sold']/1000:.2f}bn at {AUL['DS0432']['avg_yld']:.3f}%, OK0724 at {AUL['OK0724']['avg_yld']:.3f}%, WZ1126 {AUL['WZ1126']['sold']/1000:.2f}bn)"
          f" + {AU_D:.0f}m in the additional sale; ~55% of 2022 borrowing needs financed (MoF).")


def ops_add(R):
    out = []
    if ge(R, '0214'):
        out += mrows('2022-02-11', ('AZ', 'ZG'))
    if ge(R, '0225'):
        out += mrows('2022-02-24', ('AS', 'SD'))
    return out


# ---------------------------------------------------------------- policy
def nbp(R):
    if ge(R, '0209'):
        return dict(nbp_reference=2.75, nbp_deposit=2.25, nbp_lombard=3.25,
                    last_change="8 Feb 2022 (+50bp to 2.75%, eff. 9 Feb; reserve ratio 2.0% -> 3.5%); earlier +50bp on 4 Jan 2022 and 8 Dec 2021",
                    next_mpc="2022-03-08")
    return dict(nbp_reference=2.25, nbp_deposit=1.75, nbp_lombard=2.75,
                last_change="4 Jan 2022 (+50bp to 2.25%, eff. 5 Jan); earlier +50bp on 8 Dec 2021 and +75bp on 3 Nov 2021", next_mpc="2022-02-08")


MPCV = {'0131': "Ancyparowicz (27-28 Jan): +50bp in February likely, 2022 'marked by hikes'; Glapiński (21 Jan): rates may rise more than the market prices; February +50bp is the base case.",
        '0201': "Glapiński (Reuters, 31 Jan): 'significant room' for further hikes, zloty appreciation consistent with policy; Lon prefers a February hold until the March projection.",
        '0202': "Glapiński (via Santander, 1 Feb): the NBP has tools to support the economy and the zloty if the situation in the East deteriorates; Sejm MPC candidate Masłowska favours small, cautious hikes.",
        '0203': "Glapiński (Bloomberg, 2 Feb): zloty appreciation would support tightening; Lon argues for a February hold; +50bp on 8 Feb remains the consensus.",
        '0204': "Morgan Stanley: 75-100bp in February possible, base case 50bp, terminal 3.75%; Pekao: 4% by July; Glapiński (2 Feb): a stronger zloty would help.",
        '0207': "December's +50bp was unanimous (minutes of votes, 4 Feb); ING sees at least +50bp on 8 Feb and 4.5% by year-end.",
        '0208': "PAP consensus for 8 Feb: +50bp to 2.75%, end-2022 expectations up to 4.0%; Borowski (KO candidate) argues for 75bp now; Glapiński's conference Wed 9 Feb 15:00.",
        '0209': "MPC (8 Feb): +50bp to 2.75% as expected, reserve ratio 2.0% -> 3.5% (drains ~PLN 25-27bn); new line: zloty appreciation would be consistent with the policy goals.",
        '0210': "Glapiński (9 Feb): will push for the same pace in March, 4% is 'an asphalt road', above 4% possible; the NBP will do everything for a stronger zloty, incl. possibly ending the conversion of MoF EU euros at the NBP; CPI near but not in the target by end-2023.",
        '0211': "Minutes of 4 Jan: majority saw rising wage-pressure risk, exchange-rate channel stressed; Janczyk (elected 9 Feb): maybe no further hikes if the shield works; Glapiński (9 Feb): same pace in March.",
        '0214': "Kropiwnicki (11 Feb): the reserve-ratio hike matters as much as the rate hike; Glapiński (9 Feb): same pace in March, 4% harmless.",
        '0215': "Kotecki (Bloomberg, 14 Feb): no pause possible, tightening must be more aggressive as fiscal policy is not tightening; Glapiński (9 Feb): same pace in March.",
        '0216': "January CPI 9.2% (15 Feb) was slightly below the 9.3% consensus, which trims the case for faster hikes; Kotecki (14 Feb): no pause; Glapiński (9 Feb): same pace in March.",
        '0217': "Santander still sees +50bp in March and 4.0% by mid-year; Kotecki (14 Feb) wants more aggressive tightening.",
        '0218': "Glapiński (Super Express, 17 Feb): inflation eases until July thanks to the shields but stays above 3.5% all year, decisions data-dependent; Goldman lifts its terminal NBP call to 5.0%.",
        '0221': "Dąbrowski and Wnorowski appointed to the MPC from 21 Feb (replacing Hardt and Zubelewicz); Glapiński (17 Feb): CPI above 3.5% all year; next decision 8 Mar with the March projection.",
        '0224': "Sura (23 Feb): +50bp in March possible, then 25bp steps, a stronger zloty desirable; Litwiniuk: gradual 50bp hikes, no jump to ~4%; Janczyk and Wnorowski expect the shields to cut inflation; the motion to reappoint Glapiński reached the Sejm.",
        '0225': "NBP (24 Feb 16:18): swap line for the National Bank of Ukraine of up to PLN 4bn; no NBP statement on zloty intervention by the cut-off; MPC voices of 23 Feb: +50bp in March, then smaller steps (Sura, Litwiniuk).",
        '0228': "ING (25 Feb): derivatives price a 5% NBP rate; FRA 6x9 at ~5% on 24 Feb (Santander); next decision 8 Mar (with the March projection); NBP: cash supplies ample amid higher withdrawals."}

SHIELD = {'0131': "Anti-inflation shield 2.0 (signed 27 Jan): from 1 Feb to 31 Jul VAT on basic food 0%, motor fuels 8%, gas 0%; estimated to cut 2022 average CPI by ~1.2-2pp (more on some bank estimates), with a reversal when it expires.",
          '0202': "Shield 2.0 in force from 1 Feb (fuel prices ~70 gr/l lower, VAT on food 0%, gas 0%) until 31 Jul; it lowers measured CPI temporarily.",
          '0216': "Shield 2.0 (from 1 Feb) should pull February-March CPI down; January CPI 9.2% used old weights (revision with the new basket in mid-March).",
          '0224': "Shields 1.0/2.0 should cut CPI in February-March (Wnorowski: February well below 9.2%; extension past July likely); the January figure (9.2%) is revised with the new basket in mid-March."}


def cpi_txt(R):
    if ge(R, '0216'):
        s = "January CPI 9.2% y/y (GUS flash, 15 Feb; 9.3% expected; old weights, +1.9% m/m), after 8.6% in December; core for January only in mid-March"
    elif ge(R, '0214'):
        s = "December CPI 8.6% (final, 14 Jan); January CPI due 15 Feb with the old weights (PAP consensus 9.3%)"
    elif ge(R, '0201'):
        s = "December CPI 8.6% (final, 14 Jan); no January flash at end-January (the January index comes with the basket reweighting; date not yet set); forecasts >9%"
    else:
        s = "December CPI 8.6% (final, 14 Jan), the highest since 2000; January seen above 9% (Pekao), release date not yet confirmed"
    return s + ("; core 5.3% in December." if True else "")


RISK = {'0131': "After the 24 Jan Ukraine-driven sell-off and the hawkish Fed the curve sits near its highs (10Y ~4.04%); risks: 2021 GDP (31 Jan), the February MoF plan, the 8 Feb MPC (+50bp expected), Russia-Ukraine.",
        '0201': "The short end sold off ~20bp on Glapiński's 'significant room'; risks: PMI (1 Feb), ECB/BoE (3 Feb), US payrolls (4 Feb), the 8 Feb MPC, Russia-Ukraine.",
        '0202': "The zloty firmed as Glapiński signalled tools to support it; risks: EZ flash HICP (2 Feb), ECB/BoE/CNB (3 Feb), US payrolls (4 Feb), the 8 Feb MPC.",
        '0203': "EUR/PLN ~4.55, best in the region, curve stable; risks: ECB and BoE (3 Feb), CNB (3 Feb), US payrolls (4 Feb), the 8 Feb MPC.",
        '0204': "Hopes of easing the EU dispute firmed the zloty while Bunds sold off after the ECB; risks: US payrolls (4 Feb), the 8 Feb MPC, the 11 Feb switch, Russia-Ukraine.",
        '0207': "POLGBs rallied ~20bp on Friday as political risk faded; risks: the 8 Feb MPC (+50bp consensus, 75bp debated), Glapiński (9 Feb), US CPI (10 Feb), Russia-Ukraine (drills 10-20 Feb).",
        '0208': "PAP consensus +50bp on 8 Feb; the finance minister resigned; risks: the MPC statement, Glapiński (9 Feb 15:00), the 11 Feb switch, US CPI (10 Feb).",
        '0209': "The MPC hiked 50bp plus a reserve-ratio rise, a slight disappointment for those hoping for more; risks: Glapiński (9 Feb), US CPI (10 Feb), the 11 Feb switch.",
        '0210': "A hawkish Glapiński pushed EUR/PLN below 4.50 while yields turned higher; risks: US CPI (10 Feb), MPC minutes (10 Feb), the 11 Feb switch, Russia-Ukraine.",
        '0211': "US CPI 7.5% lifted core yields; risks: the 11 Feb switch, the 15 Feb CPI and GDP flash, Fitch (18 Feb), Russia-Ukraine.",
        '0214': "Friday's US warnings that an invasion could come any moment hit risk assets; risks: Russia-Ukraine (weekend Biden-Putin call without a breakthrough), January CPI and Q4 GDP (15 Feb), Fitch (18 Feb).",
        '0215': "Invasion fears pushed EUR/PLN toward 4.59 intraday and POLGBs sold off; risks: January CPI and Q4 GDP (15 Feb 10:00), Russia-Ukraine, the FOMC minutes (16 Feb).",
        '0216': "CPI 9.2% below consensus and reports of some Russian troops returning to base brought a relief rally (~10bp); risks: the CJEU ruling on EU-funds conditionality (16 Feb), FOMC minutes, Russia-Ukraine.",
        '0217': "The CJEU upheld the conditionality mechanism (EU-funds risk); calm session; risks: January wages, industry and PPI (18 Feb), Fitch (18 Feb), Russia-Ukraine.",
        '0218': "Tension in eastern Ukraine returned; risks: January wages, industry and PPI (18 Feb 10:00), Fitch's review (18 Feb, after the close), Russia-Ukraine.",
        '0221': "Strong industry and PPI, weaker wages; Fitch affirmed A- stable; risks: retail and construction (21 Feb), Russia-Ukraine (Western leaders threaten unprecedented sanctions), the 24 Feb auction.",
        '0222': "After the Polish close Putin recognised the Donetsk and Luhansk 'republics'; risks: Russia-Ukraine escalation and sanctions, M3 (22 Feb), the 24 Feb auction offer, US closed on 21 Feb.",
        '0223': "Russian troops sent into Donbas and first Western sanctions; markets calmer than feared; risks: further escalation, the 24 Feb auction (PLN 3-6bn offered), MPC comments.",
        '0224': "The market again priced a ~4.75% terminal rate; in the evening the US warned of a full-scale attack within 48h and Ukraine declared a state of emergency; risks: escalation, the 24 Feb auction (PLN 3-6bn).",
        '0225': "Russia launched a full-scale invasion of Ukraine: EUR/PLN ~4.69-4.70, the 2Y +20-27bp while core yields fell, WIG20 -10.9%, Brent > $100; the MoF auction went ahead; risks: sanctions, energy prices, the zloty, NBP reaction.",
        '0228': "Partial relief on Friday (EUR/PLN 4.635) but yields stayed high and derivatives price ~5% NBP; weekend: SWIFT exclusions and a freeze of Bank of Russia assets; risks: market reaction to sanctions, the zloty, the March MoF plan, the 8 Mar MPC."}

PROJ = ("NBP November projection (3 Nov; rates at 0.50%): CPI 4.9% / 5.8% / 3.6% (2021-23), GDP 5.3% / 4.9% / 4.9%; superseded in communication by the NBP preliminary"
        " forecast (Glapiński, 30 Dec): 2022 average CPI 7.6%, peak 8.3% in June, 6.2% in December (before shield 2.0); next projection 8 Mar")

RAT = {'0131': "S&P A- stable (1 Oct 2021); Fitch A- stable (27 Aug 2021); Moody's A2 stable (27 Jan: EU-payment offsets over CJEU fines 'credit negative'); 2022 reviews: Fitch 18 Feb, S&P 1 Apr, Moody's 29 Apr.",
       '0221': "Fitch affirmed A- stable (18 Feb evening; KPO funds seen only in H2); S&P A- stable; Moody's A2 stable; next reviews: S&P 1 Apr, Moody's 29 Apr.",
       '0222': "Fitch A- stable (affirmed 18 Feb); S&P A- stable; Moody's A2 stable (21 Feb: the CJEU ruling is credit negative); next reviews: S&P 1 Apr, Moody's 29 Apr."}


def fiscal_txt(R):
    s = "2022 budget: deficit cap PLN 29.9bn (CPI 3.3%, GDP 4.6%)" + (" signed by the President (2 Feb)" if ge(R, '0203') else " passed by the Sejm (27 Jan), awaiting the President")
    s += "; 2021 central budget deficit PLN 26.3bn vs 40.5bn planned (MoF, 11 Feb)" if ge(R, '0214') else "; 2021 deficit seen ~PLN 25-26bn vs 40.5bn planned"
    s += "; January 2022 surplus PLN 22.3bn (25 Feb)" if ge(R, '0228') else ""
    s += "; shield 2.0 costs ~PLN 11.6bn in VAT"
    s += "; finance minister Kościński resigned (7 Feb), the PM is acting minister" if ge(R, '0208') else ""
    return s + "."


def frisk_txt(R):
    s = latest({'0131': "MoF: 2022 prefinancing >=40% at end-2021; budget accounts PLN 92.4bn at end-December",
                '0201': "MoF (31 Jan): ~PLN 117bn liquid funds, 51% of 2022 borrowing needs financed; non-residents cut SPW by 1.1bn in December (15.2%)",
                '0208': "MoF: PLN 118.8bn on budget accounts end-January, domestic marketable debt PLN 769.3bn, PLN 128.8bn to redeem in 2022; 51% of 2022 needs financed",
                '0225': "MoF (24 Feb): ~55% of 2022 borrowing needs financed; PLN 118.8bn on accounts end-January; FX accounts EUR 5.85bn"}, R)
    s += "; NBP structural bond purchases suspended since 9 Dec 2021 (PLN 144bn bought since March 2020)"
    s += SW_TXT.replace(" 11 Feb switch", "; 11 Feb switch").rstrip('.') if ge(R, '0214') else ""
    s += AU_TXT.replace(" 24 Feb sale", "; 24 Feb sale").rstrip('.') if ge(R, '0225') else ""
    s += "; EU recovery funds (KPO) still not approved; EC offsetting CJEU fines against EU payments" + ("; the CJEU upheld the conditionality mechanism (16 Feb)" if ge(R, '0217') else "")
    return s + ". " + latest(RAT, R)


def base_txt(R):
    pol = ("The NBP hiked 50bp to 2.75% on 8 Feb and raised the reserve ratio to 3.5% (after +50bp on 4 Jan)" if ge(R, '0209')
           else "The NBP reference rate is 2.25% after hikes of 50bp on 8 Dec and 4 Jan; the next decision is on 8 Feb")
    c = "; CPI " + ("9.2% in January (flash)" if ge(R, '0216') else "8.6% in December") + "; GDP " + ("Q4 7.3% y/y (flash, 15 Feb)" if ge(R, '0216') else ("2021 5.7% (Q4 ~7%)" if ge(R, '0201') else "Q3 5.3% y/y"))
    rt = "Fitch A- stable (affirmed 18 Feb)" if ge(R, '0221') else "Fitch A- stable"
    return pol + c + f". Ratings: S&P A- stable, {rt}, Moody's A2 stable. "


# ---------------------------------------------------------------- calendar
PLAN_Q1 = "MoF Q1 plan (31 Dec): 3-4 sale auctions for PLN 16-26bn and 2-3 switches; T-bills only for liquidity. January: 13 Jan switch (new 5Y PS0527), 27 Jan sale PLN 6.27bn incl. the additional sale."
PLAN_FEB = ("MoF February plan (31 Jan): one switch on 11 Feb (selling OK0724, WZ1126, PS0527, WZ1131, DS0432; buying back PS0422, OK0722, WS0922, WZ1122, PS0123) and one sale auction"
            " on 24 Feb for PLN 3-6bn; no T-bills. BGK: no FPC tenders in February.")


def plan_txt(R):
    s = PLAN_FEB if ge(R, '0201') else PLAN_Q1 + " The February plan is due ~31 Jan."
    if R in ('2022-02-10', '2022-02-11'):
        s += " Switch offer (9 Feb): lines as planned."
    if ge(R, '0214'):
        s += SW_TXT
    if R in ('2022-02-23', '2022-02-24'):
        s += " Sale offer (22 Feb): OK0724, WZ1126, PS0527, WZ1131, DS0432 for PLN 3-6bn on Thu 24 Feb; March retail rates unchanged."
    if ge(R, '0225'):
        s += AU_TXT
        s += " GPWB TBSP change effective after the 28 Feb session (24 Feb): DS0432 enters, WS0922 leaves (15 bonds), PS0123 -0.64m units."
    if ge(R, '0228'):
        s += " No March plan by the info cut-off."
    return s


def timing_txt(R):
    s = "After the 2021 switch-only regime the MoF is back to regular sales (Q1: 3-4 auctions, PLN 16-26bn); prefinancing is high, so auction sizes can flex with demand. "
    if not ge(R, '0214'):
        s += "February operations: the 11 Feb switch and the 24 Feb sale (PLN 3-6bn). "
    elif not ge(R, '0225'):
        s += f"11 Feb switch done (net +{(SW_S-SW_B)/1000:.2f}bn); remaining: the 24 Feb sale (PLN 3-6bn). "
    else:
        s += f"February supply is done (24 Feb sale {(AU_S+AU_D)/1000:.2f}bn incl. the additional sale); the March plan is due at the end of February. "
    s += "Next MPC: 8 Feb (one-day meeting; +50bp consensus)." if not ge(R, '0209') else "Next MPC: 8 Mar 2022 (with the March projection)."
    return s


def events(R):
    ev = [A('2022-01-31', 'Data', 'GUS flash 2021 GDP', '5.5% expected.', 'GUS'),
          A('2022-01-31', 'Index', 'TBSP.Index periodic change (effective after the session)', 'No entries or exits; WS0922 -0.49m units; 15 bonds.', 'GPW Benchmark, 27 Jan'),
          A('2022-02-01', 'Data', 'Manufacturing PMI (January)', '', 'IHS Markit'),
          A('2022-02-03', 'CB', 'ECB, BoE and CNB decisions', '', 'central-bank calendars'),
          A('2022-02-04', 'Data', 'US payrolls (January)', '', 'BLS'),
          A('2022-02-08', 'MPC', 'MPC decision (one-day meeting)', '+50bp consensus (PAP).', 'NBP 2022 schedule'),
          A('2022-02-09', 'MPC', 'Glapiński press conference', '15:00.', 'NBP, 7 Feb') if ge(R, '0208') else None,
          A('2022-02-10', 'Data', 'US CPI (January)', '7.3% expected.', 'BLS'),
          A('2022-02-10', 'MPC', 'MPC minutes (4 Jan meeting)', '', 'NBP 2022 schedule'),
          A('2022-02-11', 'Auction', 'MoF switch auction', 'Sells OK0724, WZ1126, PS0527, WZ1131, DS0432; buys back PS0422, OK0722, WS0922, WZ1122, PS0123.' if ge(R, '0201') else 'Q1 plan.',
            'MoF offer, 9 Feb' if ge(R, '0210') else ('MoF February plan, 31 Jan' if ge(R, '0201') else 'MoF Q1 plan, 31 Dec')),
          A('2022-02-14', 'Data', 'NBP current account (December)', '', 'NBP calendar'),
          A('2022-02-15', 'Data', 'GUS January CPI (old weights) and Q4 GDP flash', '9.3% / 7.1% expected (PAP).' if ge(R, '0215') else '', 'GUS, 11 Feb') if ge(R, '0214') else None,
          A('2022-02-16', 'CB', 'FOMC minutes (25-26 Jan)', '', 'Fed calendar'),
          A('2022-02-16', 'Other', 'CJEU ruling on the EU-budget conditionality mechanism', '', 'CJEU'),
          A('2022-02-18', 'Data', 'GUS January wages, employment, industry and PPI', '', 'GUS calendar'),
          A('2022-02-18', 'Rating', 'Fitch review of Poland (after the close)', 'A- stable.', 'Fitch 2022 calendar'),
          A('2022-02-21', 'Data', 'GUS January retail sales and construction', '', 'GUS calendar'),
          A('2022-02-22', 'CB', 'MNB decision', '', 'MNB calendar'),
          A('2022-02-22', 'Data', 'NBP M3 (January)', '', 'NBP calendar'),
          A('2022-02-24', 'Auction', 'MoF sale auction', 'PLN 3-6bn: OK0724, WZ1126, PS0527, WZ1131, DS0432.' if ge(R, '0223') else 'PLN 3-6bn.',
            'MoF offer, 22 Feb' if ge(R, '0223') else 'MoF February plan, 31 Jan') if ge(R, '0201') else None,
          A('2022-02-28', 'Index', 'TBSP.Index periodic change (effective after the session)', 'DS0432 enters, WS0922 leaves.' if ge(R, '0225') else 'Maturity-window changes (WS0922 leaves).',
            'GPW Benchmark' + (', 24 Feb' if ge(R, '0225') else ' rules')),
          A('2022-02-28', 'Data', 'GUS Q4 GDP (detailed)', '', 'GUS calendar'),
          A('2022-03-08', 'MPC', 'MPC decision (with the March projection)', '', 'NBP 2022 schedule'),
          A('2022-03-10', 'CB', 'ECB decision', '', 'ECB calendar'),
          A('2022-03-16', 'CB', 'FOMC decision (15-16 Mar)', 'Lift-off expected.', 'Fed calendar'),
          A('2022-05-25', 'Cash flow', 'WZ May/Nov coupon reset', 'WIBOR 6M-based; 2.02% until then.', 'bond terms')]
    ev = [e for e in ev if e and e['date'] >= CAL[R]['C']] if R != DAYS[0] else [e for e in ev if e]
    return sorted(ev, key=lambda e: (e['date'], e['type']))


# ---------------------------------------------------------------- core (central banks, CPI)
def core_policy(R, x, L):
    hk = f"FRAs ~{abs(x)}bp of {'cuts' if x > 0 else 'hikes'} within 12M ({L} close)" if abs(x) >= 5 else f"FRAs: no net move within 12M ({L} close)"
    P = dict(bank="NBP", rate=2.75 if ge(R, '0209') else 2.25, rate_disp="2.75" if ge(R, '0209') else "2.25",
             last="hiked 8 Feb 2022 (+50bp to 2.75%; reserve ratio 3.5%)" if ge(R, '0209') else "hiked 4 Jan 2022 (+50bp to 2.25%)",
             next="8 Mar 2022" if ge(R, '0209') else "8 Feb 2022",
             stance=latest({'0131': "Hiking; +50bp expected on 8 Feb", '0201': "Hiking; 'significant room' (Glapiński)", '0209': "Hiking; reserve ratio up, stronger PLN welcome",
                            '0210': "Hiking; same pace in March, 4% 'an asphalt road'", '0225': "Hiking; swap line for the NBU, PLN under war pressure"}, R), tone="avoid", pricing=hk)
    E = dict(bank="ECB depo", rate=-0.5, rate_disp="-0.50",
             last="3 Feb 2022: held; Lagarde no longer rules out a 2022 hike" if ge(R, '0204') else "16 Dec 2021: held; PEPP ends March 2022",
             next="10 Mar 2022" if ge(R, '0204') else "3 Feb 2022",
             stance="On hold; upside inflation risks, March review of the APP" if ge(R, '0204') else "On hold; PEPP ends in March", tone="wait",
             pricing=ECBP(R))
    U = dict(bank="Fed", rate=0.125, rate_disp="0-0.25", last="26 Jan 2022: held; March hike signalled", next="15-16 Mar 2022",
             stance="On hold; lift-off in March, QE ends in March", tone="wait", pricing=FEDP(R))
    K = dict(bank="BoE", rate=0.5 if ge(R, '0204') else 0.25, rate_disp="0.50" if ge(R, '0204') else "0.25",
             last="hiked 3 Feb 2022 (+25bp to 0.50%, 5-4: four for 50bp; passive QT)" if ge(R, '0204') else "hiked 16 Dec 2021 (+15bp to 0.25%, 8-1)",
             next="17 Mar 2022" if ge(R, '0204') else "3 Feb 2022", stance="Hiking", tone="avoid", pricing=BOEP(R))
    Z = dict(bank="CNB", rate=4.5 if ge(R, '0204') else 3.75, rate_disp="4.50" if ge(R, '0204') else "3.75",
             last="hiked 3 Feb 2022 (+75bp to 4.50%)" if ge(R, '0204') else "hiked 22 Dec 2021 (+100bp to 3.75%)", next="31 Mar 2022" if ge(R, '0204') else "3 Feb 2022",
             stance="Hiking", tone="avoid", pricing="no pricing found")
    mnb = MNB(R)
    H = dict(bank="MNB", rate=mnb[0], rate_disp=f"{mnb[0]:.2f}", last=mnb[1], next=mnb[2], stance="Hiking monthly; 1W deposit rate set weekly above the base rate", tone="avoid", pricing=mnb[3])
    O = dict(bank="BNR", rate=2.5 if ge(R, '0210') else 2.0, rate_disp="2.50" if ge(R, '0210') else "2.00",
             last="hiked 9 Feb 2022 (+50bp to 2.50%)" if ge(R, '0210') else "hiked 10 Jan 2022 (+25bp to 2.00%)", next="Apr 2022" if ge(R, '0210') else "9 Feb 2022",
             stance="Hiking", tone="avoid", pricing="not found")
    return {"Poland": P, "Euro area": E, "United States": U, "United Kingdom": K, "Czechia": Z, "Hungary": H, "Romania": O}


FEDB = {**G1['fed_pricing_by_R'], **G2['fed_pricing_by_R']}
ECBB = {**G1['ecb_pricing'], **G2['ecb_pricing']}
BOEB = {**G1['boe_pricing'], **G2['boe_pricing']}
FEDP = lambda R: FEDB[R]
ECBP = lambda R: ECBB[R]
BOEP = lambda R: BOEB[R]


def core_cpi(R):
    return {"Poland": dict(v=9.2, m="Jan flash") if ge(R, '0216') else dict(v=8.6, m="Dec"),
            "Euro area": dict(v=5.1, m="Jan" + ("" if ge(R, '0224') else " flash") + " (core 2.3)") if ge(R, '0203') else dict(v=5.0, m="Dec (core 2.6)"),
            "United States": dict(v=7.5, m="Jan (core 6.0)") if ge(R, '0211') else dict(v=7.0, m="Dec (core 5.5)"),
            "United Kingdom": UKCPI(R),
            "Czechia": CZCPI(R),
            "Hungary": dict(v=7.9, m="Jan (core 7.4)") if ge(R, '0214') else dict(v=7.4, m="Dec"),
            "Romania": ROCPI(R)}


def cp_note(R):
    return ("Real rate = policy rate − latest CPI. Fed rate = midpoint of the range. Sources: NBP/MPC, ECB, Fed, BoE, CNB, MNB, NBR press releases; CPI releases of GUS, Eurostat, BLS, ONS, CZSO, KSH, INS"
            " published by the info cut-off (latest decisions: NBP " + ("8 Feb" if ge(R, '0209') else "4 Jan") + ", ECB " + ("3 Feb" if ge(R, '0204') else "16 Dec")
            + ", Fed 26 Jan, BoE " + ("3 Feb" if ge(R, '0204') else "16 Dec") + ", CNB " + ("3 Feb" if ge(R, '0204') else "22 Dec")
            + ", MNB " + MNB(R)[4] + ", NBR " + ("9 Feb" if ge(R, '0210') else "10 Jan") + "). Market pricing is quoted with its own date; numeric probabilities are scarce in dated sources.")


# ---------------------------------------------------------------- quasi
QL = ("BGK bonds for the COVID-19 Response Fund (FPC) and PFR bonds carry an explicit State Treasury guarantee; the NBP bought PLN 42.1bn of BGK and 19.8bn of PFR bonds under its"
      " asset-purchase programme (suspended since December 2021). Prices are thin Catalyst closes, many lines go weeks without a trade and PFR lines almost never trade, so levels are indicative.")
TK0 = ["<b>FPC fixed lines trade ~{lo}-{hi}bp over the POLGB curve</b> (average {avg}bp); widest ASW {widest} at {widest_asw}bp. Same State Treasury guarantee as POLGBs.",
       "<b>Best pickup: {best}</b> ({best_sp}bp vs POLGB). For buy-and-hold books the guarantee makes the pickup attractive; liquidity is the cost.",
       None,
       "<b>Use primary offers, not Catalyst:</b> trades are small retail lots and some lines go weeks without a print."]
SUP = {'0131': "<b>Supply:</b> no BGK FPC tender since November 2021 and none announced for February yet; COVID Fund spending is falling (PLN ~50bn in 2021). NBP purchases of guaranteed bonds suspended (last: FPC0328, 17 Nov).",
       '0201': "<b>Supply:</b> BGK plans no FPC tenders in February (31 Jan); NBP purchases of guaranteed bonds suspended since December: spreads trade without the central-bank bid.",
       '0225': "<b>Supply:</b> no BGK FPC tender in February; the war adds new uncertainty (BGK economists: the MPC may turn more cautious); NBP purchases suspended - guaranteed spreads follow POLGB volatility."}

# ---------------------------------------------------------------- audit (full list for the seed; updated by day)
AUDIT_EXTRA = ["NBP rates, MPC comments", "NBP asset purchases", "CPI, core CPI, GDP, NBP projection", "MoF supply plan & financing", "Ratings", "Bank views",
               "Central banks (ECB, Fed, BoE, CNB, MNB, NBR), peer CPI", "Geopolitics (Russia-Ukraine)"]


def audit_updates(R):
    W = win(R); last = W.split('-')[-1]
    au = {"MoF auctions & switch results": dict(as_of=("24 Feb 2022 sale" if ge(R, '0225') else ("11 Feb 2022 switch" if ge(R, '0214') else "27 Jan 2022 sale")),
                                                published="auction days" + (" (24 Feb: PAP 11:35)" if ge(R, '0225') else ""),
                                                source="MoF wholesale-bond database (2022 master); MoF/PAP/ISBnews communiques",
                                                note="MoF offers are used only from their first dated mention." + (" 11 Feb switch: totals from ISBnews/PAP; the per-line buyback split comes from the MoF database only (same-day-release assumption)." if ge(R, '0214') else "")),
          "Index portfolios": dict(as_of="31 Jan 2022 change (holdings 26 Jan)" if ge(R, '0201') else "30 Dec 2021 change",
                                   published="27 Jan 2022 (PDF 17:17)" if ge(R, '0201') else "28 Dec 2021 (PDF 17:41)", source="GPW Benchmark 'TBSP.Index (Komunikat)'",
                                   note=("TBSP.Index only (no GPWB 1-3Y/1-4Y sub-indices in 2022): the 1-3Y/1-4Y buckets are rule-based replicas. "
                                         + ("31 Jan change: no entries or exits, WS0922 -0.49m units, 15 bonds." if ge(R, '0201') else "30 Dec change: OK0722 left, 15 bonds.")
                                         + (" New Regulamin from 20 Feb (closing time only; eligibility unchanged)." if ge(R, '0221') else "")
                                         + (" The 28 Feb change (24 Feb: DS0432 in, WS0922 out) is quoted in text only." if ge(R, '0225') else ""))),
          "WZ coupons": dict(as_of="Jan/Jul lines (WZ0124, WZ0126) 3.21% from 25 Jan 2022; May/Nov lines 2.02% from 25 Nov 2021", published="20 Jan 2022 (gov.pl page date)",
                             source="MoF rate notices", note="No reset in February; next reset of the May/Nov lines 25 May 2022."),
          "NBP rates, MPC comments": dict(as_of=("8 Feb 2022 decision (+50bp, reserve ratio 3.5%)" if ge(R, '0209') else "4 Jan 2022 decision (+50bp)") + f"; comments to {W}", published=f"<= {last}",
                                          source="NBP/MPC; PAP Biznes, ISBnews, press interviews (first dated mention)", note=""),
          "NBP asset purchases": dict(as_of="9 Dec 2021 (suspended)", published="9 Dec 2021 (Glapiński)", source="NBP; PAP Biznes",
                                      note="Last purchase 17 Nov 2021; PLN 144bn bought since March 2020." + (" NBP swap line for the NBU up to PLN 4bn (24 Feb 16:18)." if ge(R, '0225') else "")),
          "CPI, core CPI, GDP, NBP projection": dict(as_of=("Jan CPI flash" if ge(R, '0216') else "Dec CPI final") + "; core Dec" + ("; Q4 GDP flash" if ge(R, '0216') else ("; 2021 GDP flash" if ge(R, '0201') else "; Q3 GDP"))
                                                     + "; NBP November projection + preliminary forecast (30 Dec)",
                                                     published="14 Jan (CPI), 17 Jan (core)" + (", 31 Jan (2021 GDP)" if ge(R, '0201') else "") + (", 15 Feb (Jan CPI, Q4 GDP)" if ge(R, '0216') else ""), source="GUS, NBP", note=""),
          "MoF supply plan & financing": dict(as_of="February 2022 plan" if ge(R, '0201') else "Q1 2022 plan", published="31 Jan 2022 (PAP 15:03)" if ge(R, '0201') else "31 Dec 2021",
                                              source="MoF; PAP Biznes; ISBnews", note="Financing status from MoF statements (" + ("31 Jan, 7 Feb" if ge(R, '0208') else "31 Jan") + (", 24 Feb" if ge(R, '0225') else "") + ")."),
          "Ratings": dict(as_of=f"to {W}", published="agency releases", source="S&P, Fitch, Moody's; MoF; PAP", note=latest(RAT, R)),
          "Bank views": dict(as_of=f"to {W}", published=f"<= {last}", source="Santander, PKO, ING, Pekao, mBank, Millennium, Goldman, Morgan Stanley; via PAP Biznes and ISBnews",
                             note="Only commentary published by the info cut-off."),
          "Central banks (ECB, Fed, BoE, CNB, MNB, NBR), peer CPI": dict(as_of=f"decisions and prints published by {last}", published="release dates",
                                                                         source="ECB, Fed, BoE, CNB, MNB, NBR; Eurostat, BLS, ONS, CZSO, KSH, INS; pricing via Pound Sterling Live, PAP Biznes, Reuters, bank research",
                                                                         note="Market pricing quoted with its own date; one dated CME FedWatch quote (10 Feb)."),
          "Geopolitics (Russia-Ukraine)": dict(as_of=f"to {W}", published=f"<= {last}", source="PAP Biznes, ISBnews, Reuters, official statements (White House, NATO, Kremlin, Polish government)",
                                               note="Each development is placed in the window of its first publication (Warsaw time); nothing later is used.")}
    return au


def nfa(R):
    W = win(R)
    return dict(input=f"New facts {W} 2022", as_of=W, published=W,
                source="PAP Biznes (strefainwestorow.pl), ISBnews (inwestycje.pl), MoF, NBP, GUS, BGK, GPW Benchmark, Eurostat, BLS, ONS, CZSO, KSH, Pound Sterling Live, central banks, rating agencies, bank research",
                note="Facts placed in the window they were first published; ISBnews/PAP item times are upper bounds.")


# global-part-2 dependent tables (filled from facts_global_2.json; see notes_global2.md)
exec(open(IN / 'tools/glob2_tables.py').read())

OUT, BASE = {}, None
for R in DAYS:
    C = CAL[R]['C']; w = FX[C]['wibor']; v = CV[R]; fra = v['fra']; L = lab(C)
    x = round((w['3m'] - fra['9x12']) * 100 / 5) * 5
    pr = f"roughly {abs(x)}bp of NBP {'cuts' if x > 0 else 'hikes'}" if abs(x) >= 5 else "no net NBP move"
    fra_s = (f"FRAs at the {L} close (1x4 {fra['1x4']:.2f}, 3x6 {fra['3x6']:.2f}, 6x9 {fra['6x9']:.2f}, 9x12 {fra['9x12']:.2f} vs WIBOR 3M {w['3m']:.2f}) price {pr} within 12 months.")
    pol = nbp(R)
    V = ["The MPC hiked 50bp to 2.75% on 8 Feb (lombard 3.25%, deposit 2.25%) and raised the reserve ratio to 3.5%; the statement adds that zloty appreciation would be consistent with the policy goals."
         if ge(R, '0209') else "The MPC hiked 50bp to 2.25% on 4 Jan (third hike in a row); Glapiński (5 Jan): 'certainly one more' 50bp hike, 3-4% would not harm the economy."]
    V.append(latest(MPCV, R)); V.append(cpi_txt(R)); V.append(latest(SHIELD, R))
    policy = dict(nbp_reference=pol['nbp_reference'], next_mpc_label="MPC next: 8 Mar" if ge(R, '0209') else "MPC next: 8 Feb",
                  pricing_text=fra_s + " " + " ".join(V), risk_text=RISK.get(k(R)) or latest(RISK, R))
    cpi = dict(v=9.2, m="Jan flash (GUS, 15 Feb; 9.3% expected; old weights)") if ge(R, '0216') else dict(v=8.6, m="Dec (GUS final, 14 Jan)")
    cpi['m'] += "; core 5.3% (Dec)"
    proj = PROJ + ("; Q4 GDP flash 7.3% y/y (15 Feb; 1.7% q/q)" if ge(R, '0216') else ("; 2021 GDP 5.7% (flash, 31 Jan; Q4 ~7%)" if ge(R, '0201') else "; Q3 GDP 5.3% y/y")) + "."
    macro = dict(cpi=cpi, projection_text=proj, fiscal_text=fiscal_txt(R), fiscal_risk_text=frisk_txt(R),
                 backdrop_text=base_txt(R) + PL[R] + " Abroad: " + strip(AB[R]))
    calendar = dict(plan_text=plan_txt(R), timing_text=timing_txt(R), events=events(R))
    cp = core_policy(R, x, L); cc = core_cpi(R)
    good = v.get('cds5y') and v.get('pl_bund_10y')
    spr = (f" Poland's 5Y CDS was {v['cds5y']}bp and the 10Y spread to Bunds {v['pl_bund_10y']}bp (Santander daily, {L} close)." if good else "")
    regime = (f"Regime: {REGIME(R)}; the NBP {'hiked to 2.75% on 8 Feb' if ge(R, '0209') else 'is at 2.25% (decision 8 Feb)'} while FRAs price {pr}; "
              f"the ECB is at -0.50% ({'hawkish turn on 3 Feb' if ge(R, '0204') else 'decision 3 Feb'}), the Fed at 0-0.25% (March lift-off signalled), "
              f"the BoE at {'0.50% after a 3 Feb hike' if ge(R, '0204') else '0.25%'}, the CNB at {'4.50%' if ge(R, '0204') else '3.75%'} and the MNB at {MNB(R)[0]:.2f}%.")
    core_text = regime + spr + " " + GLOB[R].strip()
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
(SP / 'feb').mkdir(parents=True, exist_ok=True)
json.dump(OUT, open(SP / 'feb/facts_days.json', 'w'), indent=1, ensure_ascii=False)
json.dump(dict(facts=BASE, quasi=dict(lede=QL, takeaways_html=[t for t in [TK0[0], TK0[1], SUP['0131'], TK0[3]]],
                                      sources="Catalyst daily statistics (GPW); BGK and PFR issue terms (2022 master quasi_master.json)"),
               floaters={"cpi_scenarios": {"5.0%": 5.0, "7.6% (NBP preliminary forecast, 2022 average)": 7.6, "9.0%": 9.0},
                         "_sources": "IZ0823 indexation: GUS CPI (2022 master floaters_master.json); scenario centre = NBP preliminary forecast for 2022 (Glapiński, 30 Dec 2021)"},
               audit_extra=AUDIT_EXTRA), open(SP / 'feb/seed_base.json', 'w'), indent=1, ensure_ascii=False)
print('ok', len(OUT), 'days; switch', round(SW_S, 1), round(SW_B, 1), 'auction', round(AU_S, 1), round(AU_D, 1))
