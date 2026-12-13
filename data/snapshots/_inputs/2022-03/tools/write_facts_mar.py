"""Per-day point-in-time narrative for the 28 Feb 2022 (entry seed) and 1-31 Mar 2022 reports -> SP/mar/facts_days.json (merged into
the day specs by build_specs_mar.py) and the seed `base` block -> SP/mar/seed_base.json (make_seed_mar.py).
Every statement sits in the window in which it was first published (research/facts_*.json, baseline_*.json, notes_*.md).
Key placements (Warsaw time; CET to 27 Mar, CEST after):
- March MoF plan: PAP 28 Feb 15:02 -> R 1 Mar. 11 Mar switch offer -> R 10 Mar; result (11 Mar) -> R 14 Mar. 24 Mar sale offer PAP 22 Mar 15:02
  -> R 23 Mar; result 24 Mar 11:32 -> R 25 Mar.
- Non-market issues (master OB rows; not auctions): PKP PLK 1.2bn (1 Mar) -> R 2 Mar; public media 1,995m (first reported 22 Mar) -> R 23 Mar;
  Reprivatisation Fund 4,916m (29 Mar) -> R 30 Mar.
- NBP statement on the zloty 1 Mar 16:22 and first FX intervention -> R 2 Mar; interventions 2 and 4 Mar -> R 3 / R 7 Mar.
- MPC +75bp to 3.50% (8 Mar 16:18) + projection ranges -> R 9 Mar; Glapinski conference 9 Mar 15:00 -> R 10 Mar; Inflation Report central path -> R 14 Mar.
- February CPI 8.5% (first print, no flash; January revised to 9.4%) 15 Mar 10:00 -> R 16 Mar; core 6.7% (16 Mar 14:00) -> R 17 Mar.
- TBSP 28 Feb change (WS0922 out, DS0432 in; communique 24 Feb) loaded by the R 1 Mar spec; 31 Mar change (PS0527 in; 29 Mar 17:32) -> R 30 Mar,
  text only (effective after the 31 Mar session, i.e. for no March report).
- No WZ reset in March (Jan/Jul lines 3.21% from 25 Jan; May/Nov lines 2.02% to 25 May).
usage: python write_facts_mar.py [SP]"""
import json, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[5]
IN = REPO / 'data/snapshots/_inputs/2022-03'
RS = IN / 'research'
SP = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/237197007510/scratchpad')
FX = json.load(open(RS / 'fixings.json'))['by_date']
CV = {**json.load(open(RS / 'curves_pap_1.json')), **json.load(open(RS / 'curves_pap_2.json'))}
PL = {**json.load(open(RS / 'facts_poland_1.json'))['digest'], **json.load(open(RS / 'facts_poland_2.json'))['digest']}
PL = {r: t.replace('FWSZ bonds', 'Armed Forces Support Fund bonds') for r, t in PL.items()}
G1 = json.load(open(RS / 'facts_global_1.json'))
G2 = json.load(open(RS / 'facts_global_2.json')) if (RS / 'facts_global_2.json').exists() else {k: {} for k in G1}
AB = {**G1['digest'], **G2.get('digest', {})}
GLOB = {**G1['glob'], **G2.get('glob', {})}
FEDP = {**G1['fed_pricing_by_R'], **G2.get('fed_pricing_by_R', {})}
ECBP = {**G1['ecb_pricing'], **G2.get('ecb_pricing', {})}
BOEP = {**G1['boe_pricing'], **G2.get('boe_pricing', {})}
MASTER = json.load(open(REPO / 'data/snapshots/_inputs/2022-master/mof_operations_master.json'))
CAL = {r['R']: r for r in json.load(open(REPO / 'data/snapshots/_inputs/2022-master/calendar_2022H1.json'))['reports']}
DAYS = sorted(r for r in CAL if r == '2022-02-28' or r.startswith('2022-03-'))
MON = {'02': 'Feb', '03': 'Mar', '04': 'Apr'}


def k(R):  # comparable key: '0228', '0301', ...
    return R[5:7] + R[8:]


ge = lambda R, md: k(R) >= md
lab = lambda d: f"{int(d[8:])} {MON[d[5:7]]}"


def win(R):
    c = CAL[R]; a, b = c['window_from'], c['window_to']
    return lab(a) if a == b else (f"{int(a[8:])}-{lab(b)}" if a[5:7] == b[5:7] else f"{lab(a)}-{lab(b)}")


def latest(d, R):
    ks = [x for x in d if ge(R, x)]
    return d[max(ks)] if ks else None


def latest_R(d, R):  # dict keyed by R dates (research pricing dicts)
    ks = [x for x in d if x <= R]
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


def tot(date, typ, ops):
    return sum(l['sold'] for r in MASTER if r['date'] == date and r['type'] == typ and r['op'] in ops for l in r['lines'])


SW_S = {l['series']: l for r in MASTER if r['date'] == '2022-03-11' and r['type'] == 'S' and r['op'] == 'AZ' for l in r['lines']}
SW_SOLD = tot('2022-03-11', 'S', ('AZ', 'ZG')); SW_BB = -tot('2022-03-11', 'O', ('AZ',))
SW_TXT = (f" 11 Mar switch: PLN {SW_SOLD/1000:.2f}bn sold (WZ1127 {SW_S['WZ1127']['sold']/1000:.2f}bn, PS0527 {SW_S['PS0527']['sold']/1000:.2f}bn at {SW_S['PS0527']['avg_yld']:.3f}%,"
          f" DS0432 {SW_S['DS0432']['sold']/1000:.2f}bn at {SW_S['DS0432']['avg_yld']:.3f}%) vs {SW_BB/1000:.2f}bn bought back (PS0422, OK0722, WS0922, WZ1122, PS0123).")
AU = {l['series']: l for r in MASTER if r['date'] == '2022-03-24' and r['type'] == 'S' and r['op'] == 'AS' for l in r['lines']}
AU_SOLD = tot('2022-03-24', 'S', ('AS',)); AU_SD = tot('2022-03-24', 'S', ('SD',))
AU_TXT = (f" 24 Mar sale: PLN {AU_SOLD/1000:.2f}bn sold (offer 3-5bn; demand 4.00bn; PS0527 {AU['PS0527']['sold']/1000:.2f}bn at {AU['PS0527']['avg_yld']:.3f}%,"
          f" DS0432 {AU['DS0432']['sold']/1000:.2f}bn at {AU['DS0432']['avg_yld']:.3f}%, WZ1127 {AU['WZ1127']['sold']/1000:.2f}bn, WZ1131 {AU['WZ1131']['sold']/1000:.2f}bn,"
          f" OK0724 {AU['OK0724']['sold']/1000:.3f}bn at {AU['OK0724']['avg_yld']:.3f}%) + {AU_SD:.1f}m additional sale.")


def ops_add(R):
    out = []
    if ge(R, '0302'):
        out += mrows('2022-03-01', ('OB',))   # 1.2bn to PKP PLK (non-market; not an auction)
    if ge(R, '0314'):
        out += mrows('2022-03-11', ('AZ', 'ZG'))
    if ge(R, '0323'):
        out += mrows('2022-03-21', ('OB',))   # 1,995m to public media (first reported 22 Mar)
    if ge(R, '0325'):
        out += mrows('2022-03-24', ('AS', 'SD'))
    if ge(R, '0330'):
        out += mrows('2022-03-29', ('OB',))   # 4,916m to the Reprivatisation Fund
    return out


# ---------------------------------------------------------------- policy
def nbp(R):
    if ge(R, '0309'):
        return dict(nbp_reference=3.5, nbp_deposit=3.0, nbp_lombard=4.0,
                    last_change="8 Mar 2022 (+75bp to 3.50%, eff. 9 Mar); earlier +50bp on 4 Jan and 8 Feb 2022", next_mpc="2022-04-06")
    return dict(nbp_reference=2.75, nbp_deposit=2.25, nbp_lombard=3.25,
                last_change="8 Feb 2022 (+50bp to 2.75%, eff. 9 Feb); earlier +50bp on 4 Jan 2022", next_mpc="2022-03-08")


MPCV = {'0228': "Glapiński (9 Feb): will '100%' urge another hike in March, 'asphalt road to 4%'; FX intervention not excluded if the zloty is hit suddenly; pre-war consensus for 8 Mar: +50bp.",
        '0301': "Pre-meeting views split: Goldman sees a terminal rate above 5%, Credit Agricole and BOS a slower cycle (BOS max 3.5%); consensus for 8 Mar: +50bp.",
        '0302': "NBP (1 Mar 16:22): zloty depreciation inconsistent with fundamentals, ready to act at any moment, then its first FX intervention; Żyżyński will not back a March hike; Kotecki: don't accelerate but continue; Sura: the NBP will support PLN appreciation.",
        '0303': "The NBP intervened again (2 Mar) with EUR/PLN near 4.83; Goldman sees a 5.5% terminal rate; consensus for 8 Mar still +50bp.",
        '0307': "A third NBP intervention (4 Mar) failed to stop the zloty's slide; consensus for 8 Mar: +50bp with upside risk.",
        '0308': "Zloty at a record low (EUR/PLN ~5.00 intraday on 7 Mar): Pekao and PKO call +100bp, PAP consensus +50bp; FRAs price up to 125bp for 8 Mar.",
        '0309': "MPC (8 Mar): +75bp to 3.50% (consensus +50bp, FRAs 75-125bp); all necessary actions against entrenched inflation, FX interventions possible against moves inconsistent with policy; March projection CPI 9.3-12.2% in 2022, 7.0-11.0% in 2023.",
        '0310': "Glapiński (9 Mar): 'hawk at the head of hawks'; hikes at the next meetings, the terminal rate may exceed 4.0-4.5%, meetings twice a month if needed; no recession (GDP >4% in 2022); interventions worked too little and can be scaled up.",
        '0311': "Glapiński: market-priced hikes do not raise credit risk materially; February minutes: strong wage and core pressure; ING sees a terminal rate above 4.5%.",
        '0314': "Inflation Report (11 Mar): CPI 10.8% in 2022 (peak ~12% in Q3), 9.0% in 2023, 4.2% in 2024; Szpunar: the zloty is beyond fundamentals; Glapiński (9 Mar): hikes at the next meetings.",
        '0315': "Kotecki (14 Mar): more hikes, the end-point is unknown; the interventions were a failed test; Glapiński (9 Mar): terminal above 4.0-4.5% possible.",
        '0316': "Sura (15 Mar): don't over-cool the economy, hikes adequate to incoming data, CPI average below 10% if the shield is extended; economists now see a reference rate near 5%.",
        '0317': "Kotecki (16 Mar): hike 'until it works', the end-point may exceed market pricing, no need for NBP bond buying; Santander expects two +75bp moves to 5% by May.",
        '0318': "Kotecki: hike until it works; Sura: data-dependent; next-MPC pricing below 75bp after the two-day rally (Santander, 17 Mar).",
        '0321': "Janczyk (Bloomberg, 18 Mar): room for less decisive tightening (the most dovish voice); Kotecki: hike until it works.",
        '0322': "Kotecki (21 Mar): an April hike is certain, only the size is open, the projection underestimates inflation; Credit Agricole lifts its terminal forecast to 5.0%.",
        '0323': "Kotecki: an April hike certain; Janczyk dovish; Fitch (22 Mar) sees the reference rate at 5.0% at end-2022.",
        '0324': "Kochalski (23 Mar): room for gradual further hikes without stifling growth; Kotecki: an April hike certain.",
        '0325': "Derivatives price a 6% reference rate after the weak auction (24 Mar); ING sees 6% in 2022 and 7.5% in 2023.",
        '0328': "FRA 12x15 above 6% (Santander, 25 Mar); ING sees rates at 6% in 2022; next MPC 6 Apr.",
        '0329': "Week ahead: March flash CPI on 1 Apr (~9.8-10.0% expected), then the 6 Apr MPC; Kochalski: room for more hikes.",
        '0330': "Kochalski: room for more hikes; hike pricing fell ~25bp on the Istanbul de-escalation hopes (29 Mar).",
        '0331': "PKO sees the reference rate peaking at 4.75% (upside risk), ING 7.5% in 2023; next MPC 6 Apr, March flash CPI 1 Apr."}

WAR = {'0228': "Russia invaded Ukraine on 24 Feb; on 26 Feb the West pledged to cut selected Russian banks from SWIFT and freeze Bank of Russia reserves; the anti-inflation shield 2.0 (VAT 0% on food, 8% on fuel from 1 Feb) is in force.",
       '0302': "The war, sanctions on Russia's central bank and a flight from CEE assets drive the zloty; the government is drafting a refugee special act (281k+ refugees by 28 Feb); the Homeland Defence Act lifts defence to 2.5% of GDP by 2024.",
       '0304': "Kaczyński (3 Mar): defence 3% of GDP from 2023, arms largely debt-financed, an EDP exclusion sought; fuel prices may force a shield extension.",
       '0308': "The government adopted the refugee special act (Aid Fund ~PLN 8bn for two months); refugee inflow above 1m.",
       '0311': "The Sejm passed the refugee act; the KPO (EU recovery funds) approval is hoped for this month; PFR puts war costs at 1.0-1.5pp of GDP.",
       '0314': "The PM announced the anti-inflation shield will be extended (weekend 12-13 Mar); the refugee act is in force with a BGK Aid Fund.",
       '0318': "The Senate passed the Homeland Defence Act (defence >=3% of GDP in 2023; a BGK Armed Forces Support Fund financed i.a. by bonds); the PM warns of double-digit inflation.",
       '0321': "The President signed the Homeland Defence Act; anti-Putin shield part 1 (fertiliser aid ~PLN 3.9bn, gas tariffs extended).",
       '0322': "The government wants defence spending outside the constitutional debt limit; Pekao puts refugee costs at ~PLN 24bn.",
       '0325': "PIT reform from July (12% rate; cost PLN 6.8bn in 2022, 23.8bn in 2023) adds ~0.5pp to the deficit.",
       '0328': "Pekao lifts its 2022 GG deficit forecast to 3.7% of GDP (ING ~4.5%); the PM plans to exit Russian oil, coal and gas (gas by Q3).",
       '0331': "The PM: Russian coal out by April/May, oil and gas by end-2022; Istanbul talks (29 Mar) lifted de-escalation hopes."}


def cpi_txt(R):
    if ge(R, '0316'):
        s = "February CPI 8.5% (15 Mar; first print on the 2022 basket, no flash; 8.1% expected), January revised to 9.4% from 9.2%; the shield cut VAT on food and fuel"
    else:
        s = "January flash CPI 9.2% (15 Feb, 2021 weights); final January and February CPI due 15 Mar (no February flash: basket change)"
    return s + ("; core 6.7% in February (16 Mar, record)." if ge(R, '0317') else "; core 5.3% in December (January and February core due 16 Mar).")


RISK = {'0228': "The invasion shock lifted the 2Y 27bp on 24 Feb before Friday's calmer close; risks: weekend SWIFT/CBR sanctions, the March MoF plan (28 Feb), PMI (1 Mar), the 8 Mar MPC (+50bp consensus), the zloty near 4.65-4.70.",
        '0301': "SWIFT/CBR sanctions revive risk-off (EUR/PLN near 4.70); risks: the NBP's reaction to the zloty, the 8 Mar MPC, the 11 Mar switch, energy prices.",
        '0302': "The NBP intervened for the first time after EUR/PLN spiked above 4.80; bonds rallied with core markets; risks: more FX volatility, the 8 Mar MPC, euro-area flash HICP (2 Mar).",
        '0303': "A second intervention and a weaker curve; Goldman sees 5.5%; risks: the zloty, US payrolls (4 Mar), the 8 Mar MPC.",
        '0304': "EUR/PLN near 4.79 and IRS sharply higher (2s10s ~-90bp); risks: the zloty, US payrolls (4 Mar), the 8 Mar MPC (+50bp consensus, upside risk).",
        '0307': "A failed third intervention and a 23-25bp sell-off; risks: the 8 Mar MPC and projection, the zloty, energy prices.",
        '0308': "Record-weak zloty and a ~50bp front-end crash; FRAs price up to 125bp; risks: the 8 Mar decision (consensus +50bp, banks up to +100bp), Glapiński (9 Mar), the 11 Mar switch.",
        '0309': "+75bp undershot FRA pricing; risks: Glapiński's conference (9 Mar 15:00), ECB (10 Mar), US CPI (10 Mar), the 11 Mar switch.",
        '0310': "Glapiński's hawkish conference and peace-talk hopes lifted the zloty and the front end; risks: ECB and US CPI (10 Mar), the 11 Mar switch, war headlines.",
        '0311': "The 10Y moved above 5%, FRA 6x9/9x12 above 5.8%; risks: the 11 Mar switch, the Inflation Report, February CPI (15 Mar), the FOMC (16 Mar).",
        '0314': "The switch netted only PLN 0.13bn; risks: February CPI (15 Mar; new basket), core (16 Mar), the FOMC (16 Mar), BoE (17 Mar).",
        '0315': "The whole curve sits above 5% despite a firmer zloty; risks: February CPI (15 Mar, ~8.1% expected), core and the FOMC (16 Mar), February wages and output (18 Mar).",
        '0316': "CPI 8.5% beat expectations, yet bonds rallied as markets priced an end to the war; risks: core CPI and the FOMC (16 Mar), BoE (17 Mar), wages/industry (18 Mar).",
        '0317': "The biggest rally since the war began; the Fed hiked 25bp with seven 2022 hikes in the dots; risks: BoE (17 Mar), wages/industry/PPI (18 Mar), MPC comments.",
        '0318': "A second day of strong demand (~-20bp, 10Y-Bund -40bp in two days); risks: February wages and output (18 Mar), retail sales (21 Mar), the 24 Mar auction.",
        '0321': "Strong February data (output +17.6%, wages +11.7%, PPI 15.9%); risks: retail/construction (21 Mar), the MNB (22 Mar), the 24 Mar auction offer (22 Mar).",
        '0322': "Bonds sold off >20bp at the short end/belly despite a firmer zloty; risks: the 24 Mar offer (22 Mar), the MNB (22 Mar), fiscal loosening (defence outside the debt rule).",
        '0323': "Offer cut to 3-5bn; the curve is inverted and ASW wider; risks: the 24 Mar auction, consumer confidence (23 Mar), April supply.",
        '0324': "Consumer confidence at a record low and inflation expectations up; risks: the 24 Mar auction (3-5bn), the zloty near 4.70, US PCE/payrolls.",
        '0325': "Weak auction demand and a >20bp sell-off; derivatives price a 6% reference rate; risks: the April/Q2 plans (31 Mar), March flash CPI (1 Apr), the S&P review (1 Apr), the 6 Apr MPC.",
        '0328': "The zloty gave back two weeks of gains and FRA 12x15 is above 6%; risks: fiscal loosening (PIT reform, defence), the April/Q2 plans (31 Mar), CPI flash and S&P (1 Apr).",
        '0329': "The sell-off continued (+~8bp); risks: the April/Q2 plans (31 Mar), March flash CPI (~10%) and the S&P review (1 Apr), the 6 Apr MPC.",
        '0330': "The Istanbul talks drove a 25-30bp rally and a firmer zloty; risks: whether de-escalation holds, the April/Q2 plans (31 Mar), CPI flash and S&P (1 Apr), the 6 Apr MPC.",
        '0331': "The zloty is at its strongest since the war began; risks: the April/Q2 plans (31 Mar), March flash CPI (~10%) and the S&P review (1 Apr), the 6 Apr MPC (hike expected)."}

PROJ0 = ("NBP November 2021 projection (rates at 0.50%): CPI 5.8% / 3.6% (2022-23), GDP 4.9% / 4.9%; overtaken by January CPI 9.2%; the March projection comes with the 8 Mar decision")
PROJ1 = "NBP March 2022 projection (8 Mar; 50% bands): CPI 9.3-12.2% (2022), 7.0-11.0% (2023), 2.8-5.7% (2024); GDP 3.4-5.3% (2022)"
PROJ2 = ("NBP March 2022 Inflation Report (11 Mar): CPI 10.8% / 9.0% / 4.2% (2022-24; peak ~12% in Q3; 9.1% in 2022 if the shield runs to end-year),"
         " GDP 4.4% / 3.0% / 2.7%")

RAT = {'0228': "S&P A- stable (1 Oct 2021); Fitch A- stable (affirmed 18 Feb 2022); Moody's A2 stable; no Polish rating action after the invasion.",
       '0302': "S&P A- stable (review 1 Apr; S&P warns of pressure if EU transfers are curtailed); Fitch A- stable (18 Feb); Moody's A2 stable.",
       '0315': "S&P A- stable (review 1 Apr); Fitch A- stable (18 Feb); Moody's A2 stable; JCR affirmed A stable (14 Mar).",
       '0330': "S&P A- stable (review 1 Apr; growth forecast cut to 3.6%); Fitch A- stable; Moody's A2 stable; JCR A stable."}


def fiscal_txt(R):
    s = "2022 budget act: deficit cap PLN 29.9bn; January central budget surplus PLN 22.3bn (25 Feb)"
    s += latest({'0311': "; Skuza: 2021 GG deficit ~3% of GDP; war costs 1.0-1.5pp of GDP (PFR)",
                 '0323': "; budget surplus PLN 11.2bn after February (Skuza, 22 Mar); State Treasury debt ~PLN 1,144.8bn end-February",
                 '0325': "; budget surplus PLN 11.2bn after February; PIT reform from July (12% rate) adds ~0.5pp to the deficit",
                 '0328': "; PIT reform and defence/refugee spending: Pekao sees a 2022 GG deficit of 3.7% of GDP (ING ~4.5%)"}, R) or ""
    s += "; defence to 3% of GDP from 2023, largely debt-financed (Homeland Defence Act)" if ge(R, '0318') else ("; defence to rise to 2.5-3% of GDP (Homeland Defence Act in the Sejm)" if ge(R, '0301') else "")
    return s + "."


def frisk_txt(R):
    s = latest({'0228': "~51% of 2022 gross borrowing needs financed at end-January; budget accounts PLN 118.8bn",
                '0301': "~55% of 2022 needs financed, accounts ~PLN 110bn at end-February (Skuza, 28 Feb); non-residents +PLN 2.8bn in January",
                '0308': "~55% of 2022 needs financed; accounts PLN 109.2bn at end-February, 112.6bn to transfer to the market, redemptions left PLN 125.4bn (MoF, 7 Mar)",
                '0325': "~57% of 2022 needs financed after the 24 Mar auction; accounts PLN 109.2bn at end-February; MoF FX conversions do not target a PLN level"}, R)
    s += "; NBP asset purchases suspended since December 2021 (none restarted)"
    s += "; MoF converts EU funds mainly on the market (2 Mar)" if ge(R, '0303') else ""
    s += (SW_TXT.replace(" 11 Mar switch", "; 11 Mar switch").rstrip('.') if ge(R, '0314') else "")
    s += (AU_TXT.replace(" 24 Mar sale", "; 24 Mar sale").rstrip('.') if ge(R, '0325') else "")
    return s + ". " + latest(RAT, R)


def base_txt(R):
    pol = ("The NBP hiked 75bp to 3.50% on 8 Mar (sixth hike, +340bp since October 2021)" if ge(R, '0309')
           else "The NBP reference rate is 2.75% after +50bp on 4 Jan and 8 Feb; the next decision is on 8 Mar")
    c = "; CPI " + ("8.5% in February (January 9.4%)" if ge(R, '0316') else "9.2% in January (flash)") + "; Q4 GDP 7.3% y/y"
    return pol + c + ". Ratings: S&P A- stable, Fitch A- stable, Moody's A2 stable. "


# ---------------------------------------------------------------- calendar
PLAN_MAR = ("MoF March plan (28 Feb): one switch on 11 Mar selling OK0724, PS0527, WZ1127 (new 5Y WIBOR 6M floater), WZ1131 and DS0432 and buying back PS0422, OK0722,"
            " WS0922, WZ1122 and PS0123; one sale on 24 Mar (PLN 3-7bn, same lines, possibly WS/IZ); no T-bills.")


def plan_txt(R):
    if ge(R, '0301'):
        s = PLAN_MAR
    else:
        s = ("MoF Q1 plan (31 Dec): 3-4 sale auctions with PLN 16-26bn and 2-3 switches; sold so far 27 Jan 6.0bn (+0.28bn) and 24 Feb 3.45bn (+0.03bn); switches 13 Jan and 11 Feb."
             " The March plan is due ~28 Feb.")
    if ge(R, '0302'):
        s += " PLN 1.2bn of bonds issued to PKP PLK outside auctions (1 Mar)."
    if R in ('2022-03-10', '2022-03-11'):
        s += " Switch offer (9 Mar): lines as planned."
    if ge(R, '0314'):
        s += SW_TXT
    if ge(R, '0323'):
        s += " Sale offer for 24 Mar (22 Mar): OK0724, PS0527, WZ1127, WZ1131, DS0432 for PLN 3-5bn (cut from 3-7bn). PLN 1,995m issued to public media outside auctions."
    if ge(R, '0325'):
        s += AU_TXT
    if ge(R, '0330'):
        s += " PLN 4.92bn issued to the Reprivatisation Fund outside auctions (29 Mar)."
        s += " GPWB TBSP change effective after the 31 Mar session (29 Mar): PS0527 enters, DS0432 +3.62m units, PS0123 -0.07m."
    s += latest({'0228': " BGK: no FPC tender in January-February 2022.", '0301': " BGK: no FPC tenders in March (28 Feb)."}, R)
    s += " April and Q2 plans due 31 Mar." if ge(R, '0329') else ""
    return s


def timing_txt(R):
    s = "MoF alternates sale and switch auctions in 2022 (two per month per the annual calendar); "
    if not ge(R, '0301'):
        s += "the March plan is due ~28 Feb. "
    elif not ge(R, '0314'):
        s += "March: switch 11 Mar, sale 24 Mar (PLN 3-7bn). "
    elif not ge(R, '0325'):
        s += "remaining March supply: the 24 Mar sale (PLN " + ("3-5bn offered" if ge(R, '0323') else "3-7bn planned") + "). "
    else:
        s += "March supply is done; the April and Q2 plans are due 31 Mar. "
    s += "Next MPC: 8 Mar (projection meeting)." if not ge(R, '0309') else "Next MPC: 6 Apr (hike widely expected)."
    return s


def events(R):
    ev = [A('2022-02-28', 'Data', 'GUS Q4 2021 GDP structure', 'Flash 7.3%.', 'GUS calendar'),
          A('2022-02-28', 'Index', 'TBSP.Index periodic change (effective after the session)', 'WS0922 leaves, DS0432 enters; 15 bonds.', 'GPW Benchmark, 24 Feb'),
          A('2022-03-01', 'Data', 'Manufacturing PMI (February)', '54.9 expected.', 'IHS Markit'),
          A('2022-03-02', 'Data', 'Euro-area flash HICP (February)', '', 'Eurostat'),
          A('2022-03-04', 'Data', 'US payrolls (February)', '', 'BLS'),
          A('2022-03-08', 'MPC', 'MPC decision and March projection', ('+50bp consensus, FRAs 75-125bp.' if ge(R, '0308') else '+50bp consensus.'), 'NBP 2022 schedule'),
          A('2022-03-09', 'MPC', 'Glapiński press conference', '15:00.', 'Santander, 8 Mar') if ge(R, '0309') else None,
          A('2022-03-10', 'CB', 'ECB decision', '', 'ECB calendar'),
          A('2022-03-10', 'Data', 'US CPI (February)', '', 'BLS'),
          A('2022-03-11', 'Auction', 'MoF switch auction', 'Sells OK0724, PS0527, WZ1127, WZ1131, DS0432; buys back PS0422, OK0722, WS0922, WZ1122, PS0123.' if ge(R, '0301') else 'Annual calendar slot.',
            'MoF offer, 9 Mar' if ge(R, '0310') else ('MoF March plan, 28 Feb' if ge(R, '0301') else 'MoF 2022 calendar')),
          A('2022-03-15', 'Data', 'GUS February CPI (+ January final, 2022 basket)', '~8.1% expected.' if ge(R, '0315') else 'No flash for February.', 'GUS calendar'),
          A('2022-03-16', 'Data', 'NBP core inflation; January current account', '', 'NBP calendar'),
          A('2022-03-16', 'CB', 'FOMC decision (15-16 Mar)', '+25bp expected.', 'Fed calendar'),
          A('2022-03-17', 'CB', 'BoE decision', '', 'BoE calendar'),
          A('2022-03-18', 'Data', 'GUS February wages, employment, industry, PPI', '', 'GUS calendar'),
          A('2022-03-21', 'Data', 'GUS February retail sales and construction', '', 'GUS calendar'),
          A('2022-03-22', 'CB', 'MNB decision', '', 'MNB calendar'),
          A('2022-03-24', 'Auction', 'MoF sale auction', ('PLN 3-5bn: OK0724, PS0527, WZ1127, WZ1131, DS0432.' if ge(R, '0323') else 'PLN 3-7bn: OK0724, PS0527, WZ1127, WZ1131, DS0432.') if ge(R, '0301') else 'Annual calendar slot.',
            'MoF offer, 22 Mar' if ge(R, '0323') else ('MoF March plan, 28 Feb' if ge(R, '0301') else 'MoF 2022 calendar')),
          A('2022-03-31', 'Index', 'TBSP.Index periodic change (effective after the session)', 'PS0527 enters.' if ge(R, '0330') else 'Monthly change.', 'GPW Benchmark' + (', 29 Mar' if ge(R, '0330') else ' rules')),
          A('2022-03-31', 'Supply', 'MoF April and Q2 plans; BGK April calendar', '', 'PAP, 28 Mar' if ge(R, '0329') else 'usual end-month slot'),
          A('2022-03-31', 'CB', 'CNB decision', '', 'CNB calendar'),
          A('2022-04-01', 'Data', 'GUS March flash CPI; PMI', '~9.8-10.0% expected.' if ge(R, '0329') else '', 'GUS calendar') if ge(R, '0316') else None,
          A('2022-04-01', 'Rating', 'S&P review of Poland', 'A- stable.', 'S&P calendar (S&P, 1 Mar)') if ge(R, '0302') else None,
          A('2022-04-06', 'MPC', 'MPC decision', 'Further hike expected.', 'NBP 2022 schedule') if ge(R, '0309') else None,
          A('2022-05-25', 'Cash flow', 'WZ May/Nov coupon reset', 'WIBOR 6M-based; notice ~20 May.', 'bond terms')]
    return sorted([e for e in ev if e], key=lambda e: (e['date'], e['type']))


# ---------------------------------------------------------------- core (central banks, CPI)
def core_policy(R, x, L):
    hk = f"FRAs ~{abs(x)}bp of {'cuts' if x > 0 else 'hikes'} within 12M ({L} close)" if abs(x) >= 5 else f"FRAs: no net move within 12M ({L} close)"
    P = dict(bank="NBP", rate=3.5 if ge(R, '0309') else 2.75, rate_disp="3.50" if ge(R, '0309') else "2.75",
             last="hiked 8 Mar 2022 (+75bp to 3.50%)" if ge(R, '0309') else "hiked 8 Feb 2022 (+50bp to 2.75%)",
             next="6 Apr 2022" if ge(R, '0309') else "8 Mar 2022",
             stance=latest({'0228': "Hiking; +50bp expected in March", '0302': "Hiking; FX interventions against the zloty's slide",
                            '0309': "Hiking; +75bp, FX interventions possible", '0310': "Hiking; 'hawk at the head of hawks'",
                            '0321': "Hiking; members split on the pace", '0322': "Hiking; April hike signalled (Kotecki)"}, R), tone="avoid", pricing=hk)
    E = dict(bank="ECB depo", rate=-0.5, rate_disp="-0.50",
             last="10 Mar 2022: held; faster APP taper (end in Q3 if outlook allows)" if ge(R, '0311') else "held 3 Feb 2022 (PEPP net buying ends March)",
             next="14 Apr 2022" if ge(R, '0311') else "10 Mar 2022",
             stance="On hold; APP ends in Q3, hikes 'some time after'" if ge(R, '0311') else "On hold; war adds uncertainty to normalisation", tone="wait",
             pricing=(latest_R(ECBP, R) or "")[:160])
    U = dict(bank="Fed", rate=0.375 if ge(R, '0317') else 0.125, rate_disp="0.25-0.50" if ge(R, '0317') else "0-0.25",
             last="16 Mar 2022: +25bp to 0.25-0.50%; dots: seven 2022 hikes" if ge(R, '0317') else "held 26 Jan 2022; lift-off signalled for March",
             next="4 May 2022" if ge(R, '0317') else "16 Mar 2022",
             stance="Hiking; QT soon" if ge(R, '0317') else "Lift-off in March (+25bp, Powell 2 Mar)" if ge(R, '0303') else "Lift-off expected in March", tone="avoid" if ge(R, '0317') else "wait",
             pricing=(latest_R(FEDP, R) or "")[:160])
    K = dict(bank="BoE", rate=0.75 if ge(R, '0318') else 0.5, rate_disp="0.75" if ge(R, '0318') else "0.50",
             last="hiked 17 Mar 2022 (+25bp to 0.75%)" if ge(R, '0318') else "hiked 3 Feb 2022 (+25bp to 0.50%, 5-4)", next="5 May 2022" if ge(R, '0318') else "17 Mar 2022",
             stance="Hiking; softer guidance" if ge(R, '0318') else "Hiking", tone="avoid", pricing=(latest_R(BOEP, R) or "")[:160])
    Z = dict(bank="CNB", rate=4.5, rate_disp="4.50", last="hiked 3 Feb 2022 (+75bp to 4.50%)", next="31 Mar 2022", stance="Hiking; ready to intervene for the koruna", tone="avoid", pricing="no pricing found")
    H = dict(bank="MNB", rate=4.4 if ge(R, '0323') else 3.4, rate_disp="4.40" if ge(R, '0323') else "3.40",
             last="hiked 22 Mar 2022 (+100bp to 4.40%; 1W deposit rate set weekly above it)" if ge(R, '0323') else "hiked 22 Feb 2022 (+50bp; 1W deposit rate set weekly above it)",
             next="Apr 2022" if ge(R, '0323') else "22 Mar 2022", stance="Hiking; 1W deposit rate raised weekly", tone="avoid",
             pricing=latest({'0228': "1W deposit 4.60% (24 Feb tender)", '0304': "1W deposit 5.35% (3 Mar)", '0311': "1W deposit 5.85% (10 Mar)", '0318': "1W deposit 5.85% (held 17 Mar)", '0325': "1W deposit 6.15% (24 Mar)"}, R))
    O = dict(bank="BNR", rate=2.5, rate_disp="2.50", last="hiked 9 Feb 2022 (+50bp to 2.50%)", next="Apr 2022", stance="Hiking", tone="avoid", pricing="not found")
    return {"Poland": P, "Euro area": E, "United States": U, "United Kingdom": K, "Czechia": Z, "Hungary": H, "Romania": O}


def core_cpi(R):
    return {"Poland": dict(v=8.5, m="Feb (Jan rev. 9.4)") if ge(R, '0316') else dict(v=9.2, m="Jan flash"),
            "Euro area": (dict(v=5.9, m="Feb (core 2.7)") if ge(R, '0318') else dict(v=5.8, m="Feb flash (core 2.7)")) if ge(R, '0303') else dict(v=5.1, m="Jan (core 2.3)"),
            "United States": dict(v=7.9, m="Feb (core 6.4)") if ge(R, '0311') else dict(v=7.5, m="Jan (core 6.0)"),
            "United Kingdom": dict(v=6.2, m="Feb") if ge(R, '0324') else dict(v=5.5, m="Jan"),
            "Czechia": dict(v=11.1, m="Feb") if ge(R, '0311') else dict(v=9.9, m="Jan"),
            "Hungary": dict(v=8.3, m="Feb") if ge(R, '0309') else dict(v=7.9, m="Jan"),
            "Romania": dict(v=8.53, m="Feb") if ge(R, '0314') else dict(v=8.35, m="Jan")}


def cp_note(R):
    return ("Real rate = policy rate − latest CPI. Fed rate = midpoint of the range. Sources: NBP/MPC, ECB, Fed, BoE, CNB, MNB, NBR press releases; CPI releases of GUS, Eurostat, BLS, ONS, CZSO, KSH, INS"
            " published by the info cut-off (latest decisions: NBP " + ("8 Mar" if ge(R, '0309') else "8 Feb") + ", ECB " + ("10 Mar" if ge(R, '0311') else "3 Feb")
            + ", Fed " + ("16 Mar" if ge(R, '0317') else "26 Jan") + ", BoE " + ("17 Mar" if ge(R, '0318') else "3 Feb") + ", CNB 3 Feb"
            + ", MNB " + ("22 Mar" if ge(R, '0323') else "22 Feb") + ", NBR 9 Feb). Market pricing is quoted with its own date from dated press and bank sources.")


# ---------------------------------------------------------------- quasi
QL = ("BGK bonds for the COVID-19 Response Fund (FPC) and PFR bonds carry an explicit State Treasury guarantee; the NBP bought PLN 42.1bn of BGK and 19.8bn of PFR bonds under its"
      " 2020-21 asset-purchase programme (suspended since December 2021). Prices are thin Catalyst closes, many lines go weeks without a trade and PFR lines have not traded in 2022, so levels are indicative.")
TK0 = ["<b>FPC fixed lines trade ~{lo}-{hi}bp over the POLGB curve</b> (average {avg}bp); widest ASW {widest} at {widest_asw}bp. Same State Treasury guarantee as POLGBs.",
       "<b>Best pickup: {best}</b> ({best_sp}bp vs POLGB). For buy-and-hold books the guarantee makes the pickup attractive; liquidity is the cost, and single Catalyst prints swung by several points in March.",
       None,
       "<b>Use primary offers, not Catalyst:</b> trades are small retail lots and some lines go weeks without a print."]
SUP = {'0228': "<b>Supply:</b> no BGK FPC tender since November 2021; the Homeland Defence Act (in the Sejm) creates an Armed Forces Support Fund at BGK that may issue bonds. No NBP purchases since 17 Nov 2021.",
       '0301': "<b>Supply:</b> BGK plans no FPC tenders in March (28 Feb); a new BGK Armed Forces Support Fund (Homeland Defence Act, in the Sejm) may issue bonds.",
       '0309': "<b>Supply:</b> no FPC tenders in March; the NBP wants a statutory Treasury guarantee for future Armed Forces Support Fund bonds (8 Mar); the refugee act creates a BGK Aid Fund.",
       '0321': "<b>Supply:</b> the Homeland Defence Act is signed (18 Mar): the BGK Armed Forces Support Fund may issue bonds, but no size or timetable has been announced; no FPC tenders in March."}

# ---------------------------------------------------------------- audit (full list for the seed; updated by day)
AUDIT_EXTRA = ["NBP rates, MPC comments", "NBP FX interventions and liquidity", "CPI, core CPI, GDP, NBP projection", "MoF supply plan & financing", "Ratings", "Bank views",
               "War and fiscal measures", "Central banks (ECB, Fed, BoE, CNB, MNB, NBR), peer CPI"]


def audit_updates(R):
    W = win(R); last = W.split('-')[-1]
    au = {"MoF auctions & switch results": dict(as_of=latest({'0228': "24 Feb 2022 sale", '0314': "11 Mar 2022 switch", '0325': "24 Mar 2022 sale"}, R),
                                                published=latest({'0228': "auction day (24 Feb)", '0314': "11 Mar (switch day)", '0325': "24 Mar 11:32 (PAP)"}, R),
                                                source="MoF wholesale-bond database (2022 master); MoF/PAP/ISBnews communiques",
                                                note=("Non-market issues to state entities (" + ", ".join(x for x, d in (("PKP PLK 1 Mar", '0302'), ("public media 22 Mar", '0323'), ("Reprivatisation Fund 29 Mar", '0330')) if ge(R, d))
                                                      + ") stay in the file but are not auctions. " if ge(R, '0302') else "") + "MoF offers are used only from their first dated mention."),
          "Index portfolios": dict(as_of="28 Feb 2022 change (holdings 23 Feb)" if ge(R, '0301') else "31 Jan 2022 change",
                                   published="24 Feb 2022" if ge(R, '0301') else "27 Jan 2022", source="GPW Benchmark 'TBSP.Index (Komunikat)'",
                                   note=("TBSP.Index only (no GPWB sub-indices in 2022): the 1-3Y/1-4Y buckets are rule-based replicas. 28 Feb change: WS0922 out, DS0432 in, 15 bonds."
                                         + (" The 31 Mar change (29 Mar 17:32: PS0527 enters) is quoted in text only." if ge(R, '0330') else ""))),
          "WZ coupons": dict(as_of="Jan/Jul lines (WZ0124, WZ0126) 3.21% from 25 Jan 2022; May/Nov lines 2.02% from 25 Nov 2021", published="20 Jan 2022 (MoF notice)",
                             source="MoF rate notices (WIBOR 6M)", note="No reset in March; next reset of the May/Nov lines 25 May 2022. WZ1127 (first sold 11 Mar) pays 2.02% in its first period and is not yet on the BondSpot fixing."),
          "NBP rates, MPC comments": dict(as_of=("8 Mar 2022 decision (+75bp)" if ge(R, '0309') else "8 Feb 2022 decision (+50bp)") + f"; comments to {W}", published=f"<= {last}",
                                          source="NBP/MPC; PAP Biznes, ISBnews, Santander daily, press interviews (first dated mention)", note=""),
          "NBP FX interventions and liquidity": dict(as_of=latest({'0228': "no FX statement by 27 Feb", '0302': "1 Mar statement and first intervention", '0303': "interventions 1-2 Mar",
                                                                    '0307': "interventions 1, 2 and 4 Mar"}, R), published=latest({'0228': "24-25 Feb (NBU swap, cash)", '0302': "1 Mar 16:22 (PAP)"}, R),
                                                     source="NBP; PAP Biznes", note="NBP asset purchases suspended since 9 Dec 2021; 7-day NBP bills weekly."),
          "CPI, core CPI, GDP, NBP projection": dict(as_of=("Feb CPI (first print)" if ge(R, '0316') else "Jan CPI flash") + ("; core Feb" if ge(R, '0317') else "; core Dec")
                                                     + "; Q4 GDP" + ("; NBP March projection" if ge(R, '0309') else "; NBP November projection"),
                                                     published="15 Feb (CPI flash, GDP flash), 28 Feb (GDP)" + (", 8 Mar (projection), 11 Mar (Inflation Report)" if ge(R, '0314') else (", 8 Mar (projection)" if ge(R, '0309') else ""))
                                                     + (", 15 Mar (CPI)" if ge(R, '0316') else "") + (", 16 Mar (core)" if ge(R, '0317') else ""), source="GUS, NBP", note=""),
          "MoF supply plan & financing": dict(as_of="March 2022 plan" if ge(R, '0301') else "Q1 2022 plan", published="28 Feb 2022 (PAP 15:02)" if ge(R, '0301') else "31 Dec 2021",
                                              source="MoF; PAP Biznes; ISBnews", note="Financing status from MoF statements (" + ("28 Feb, 7 Mar" if ge(R, '0308') else ("28 Feb" if ge(R, '0301') else "31 Jan, 7 Feb")) + (", 24 Mar" if ge(R, '0325') else "") + ")."),
          "Ratings": dict(as_of=f"to {W}", published="agency releases", source="S&P, Fitch, Moody's, JCR; MoF; PAP", note=latest(RAT, R)),
          "Bank views": dict(as_of=f"to {W}", published=f"<= {last}", source="Santander, PKO, ING, Pekao, mBank, BOS, Credit Agricole, BNP, Goldman Sachs; via PAP Biznes, ISBnews and the Santander daily",
                             note="Only commentary published by the info cut-off."),
          "War and fiscal measures": dict(as_of=f"to {W}", published=f"<= {last}", source="Government, Sejm/Senate, PAP Biznes, ISBnews",
                                          note="Refugee special act, Homeland Defence Act, shield extension, PIT reform: placed at their first dated report."),
          "Central banks (ECB, Fed, BoE, CNB, MNB, NBR), peer CPI": dict(as_of=f"decisions and prints published by {last}", published="release dates",
                                                                         source="ECB, Fed, BoE, CNB, MNB, NBR; Eurostat, BLS, ONS, CZSO, KSH, INS; pricing via PAP Biznes, Pound Sterling Live, Reuters, CME via press",
                                                                         note="Market pricing quoted with its own date.")}
    return au


def nfa(R):
    W = win(R)
    return dict(input=f"New facts {W} 2022", as_of=W, published=W,
                source="PAP Biznes (strefainwestorow.pl), ISBnews (inwestycje.pl), Santander daily, MoF, NBP, GUS, BGK, GPW Benchmark, Eurostat, BLS, ONS, CZSO, KSH, Pound Sterling Live, central banks, rating agencies, bank research",
                note="Facts placed in the window they were first published; ISBnews/PAP item times are upper bounds.")


OUT, BASE = {}, None
for R in DAYS:
    C = CAL[R]['C']; w = FX[C]['wibor']; v = CV[R]; fra = v['fra']; L = lab(C)
    x = round((w['3m'] - fra['9x12']) * 100 / 5) * 5
    pr = f"roughly {abs(x)}bp of NBP {'cuts' if x > 0 else 'hikes'}" if abs(x) >= 5 else "no net NBP move"
    fra_s = (f"FRAs at the {L} close (1x4 {fra['1x4']:.2f}, 3x6 {fra['3x6']:.2f}, 6x9 {fra['6x9']:.2f}, 9x12 {fra['9x12']:.2f} vs WIBOR 3M {w['3m']:.2f}) price {pr} within 12 months.")
    pol = nbp(R)
    V = ["The MPC hiked 75bp to 3.50% on 8 Mar (lombard 4.00%, deposit 3.00%), above the +50bp consensus; the statement promises all necessary actions against entrenched inflation and allows FX interventions."
         if ge(R, '0309') else "The MPC hiked 50bp to 2.75% on 8 Feb (lombard 3.25%, deposit 2.25%; reserve ratio 3.5%); Glapiński (9 Feb) will urge another hike in March."]
    V.append(latest(MPCV, R)); V.append(cpi_txt(R)); V.append(latest(WAR, R))
    policy = dict(nbp_reference=pol['nbp_reference'], next_mpc_label="MPC next: 6 Apr" if ge(R, '0309') else "MPC next: 8 Mar",
                  pricing_text=fra_s + " " + " ".join(V), risk_text=RISK.get(k(R)) or latest(RISK, R))
    cpi = dict(v=8.5, m="Feb (GUS, 15 Mar; first print, 8.1% expected; Jan rev. 9.4%)") if ge(R, '0316') else dict(v=9.2, m="Jan flash (GUS, 15 Feb; 2021 weights)")
    cpi['m'] += "; core 6.7%" if ge(R, '0317') else "; core 5.3% (Dec)"
    proj = (PROJ2 if ge(R, '0314') else PROJ1 if ge(R, '0309') else PROJ0) + "; Q4 2021 GDP 7.3% y/y" + (" (second estimate, 28 Feb)" if ge(R, '0301') else " (flash, 15 Feb)") + "."
    macro = dict(cpi=cpi, projection_text=proj, fiscal_text=fiscal_txt(R), fiscal_risk_text=frisk_txt(R),
                 backdrop_text=base_txt(R) + PL[R] + " Abroad: " + strip(AB[R]))
    calendar = dict(plan_text=plan_txt(R), timing_text=timing_txt(R), events=events(R))
    cp = core_policy(R, x, L); cc = core_cpi(R)
    spr = (f" Poland's 10Y spread to Bunds was {v['pl_bund_10y']}bp (Santander daily, {L} close)." if v.get('pl_bund_10y') else "")
    regime = (f"Regime: war in Ukraine and an energy shock; the NBP {'hiked 75bp to 3.50% on 8 Mar' if ge(R, '0309') else 'is at 2.75% (decision 8 Mar)'} while FRAs price {pr}; "
              f"the ECB is at -0.50% ({'APP taper accelerated on 10 Mar' if ge(R, '0311') else 'decision 10 Mar'}), the Fed at {'0.25-0.50% after a 16 Mar hike' if ge(R, '0317') else '0-0.25% (lift-off due 16 Mar)'}, "
              f"the BoE at {'0.75% after a 17 Mar hike' if ge(R, '0318') else '0.50%'}, the CNB at 4.50% and the MNB at {'4.40%' if ge(R, '0323') else '3.40%'} (1W deposit rate higher).")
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
(SP / 'mar').mkdir(parents=True, exist_ok=True)
json.dump(OUT, open(SP / 'mar/facts_days.json', 'w'), indent=1, ensure_ascii=False)
json.dump(dict(facts=BASE, quasi=dict(lede=QL, takeaways_html=[t for t in [TK0[0], TK0[1], SUP['0228'], TK0[3]]],
                                      sources="Catalyst daily statistics (GPW); BGK and PFR issue terms (2022 master quasi_master.json)"),
               audit_extra=AUDIT_EXTRA), open(SP / 'mar/seed_base.json', 'w'), indent=1, ensure_ascii=False)
print('ok', len(OUT), 'days; switch', round(SW_SOLD, 1), round(SW_BB, 1), 'auction', round(AU_SOLD, 1), round(AU_SD, 1))
