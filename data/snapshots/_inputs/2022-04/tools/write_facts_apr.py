"""Per-day point-in-time narrative for the 31 Mar 2022 (entry seed) and 1-29 Apr 2022 reports -> SP/apr/facts_days.json (merged into
the day specs by build_specs_apr.py) and the seed `base` block -> SP/apr/seed_base.json (make_seed_apr.py).
Every statement sits in the window in which it was first published (research/facts_*.json, baseline_*.json, notes_*.md).
Key placements (Warsaw time, CEST):
- MoF April plan + Q2 plan: PAP 31 Mar 15:02 -> R 1 Apr. 12 Apr offer (PAP 8 Apr 15:02) -> R 11 Apr; results (12 Apr 11:39) -> R 13 Apr.
  21 Apr offer (PAP 19 Apr 15:02) -> R 20 Apr; results (PAP 21 Apr 11:32) -> R 22 Apr. Universities issue (6 Apr, non-market) -> R 7 Apr text, row R 8 Apr.
- March CPI flash 10.9% (1 Apr 10:00) -> R 4 Apr; final 11.0% (15 Apr) -> R 19 Apr; core 6.9% (19 Apr 14:00) -> R 20 Apr.
- MPC +100bp to 4.50% (6 Apr 14:52) -> R 7 Apr; Glapinski conference (7 Apr 15:00) -> R 8 Apr; March minutes (8 Apr 14:02) -> R 11 Apr.
- S&P affirmed A- stable (Fri 1 Apr evening; gov.pl page 1 Apr) -> R 4 Apr. Moody's review scheduled Fri 29 Apr (after the close).
- TBSP 31 Mar change (29 Mar) loaded by the R 1 Apr spec; 29 Apr change (27 Apr 17:22) quoted in text from R 28 Apr only (effective after the
  29 Apr session, i.e. for no April report). PS0422 matures 25 Apr (master refresh). No WZ reset in April (May/Nov lines 2.02%, Jan/Jul 3.21%).
- Gazprom halt of Yamal gas to Poland: PGNiG 26 Apr 19:19 -> R 27 Apr; physical halt 27 Apr 08:00 -> R 28 Apr.
usage: python write_facts_apr.py [SP]"""
import json, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[5]
IN = REPO / 'data/snapshots/_inputs/2022-04'
RS = IN / 'research'
SP = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/080821675867/scratchpad')
FX = json.load(open(RS / 'fixings.json'))['by_date']
CV = {**json.load(open(RS / 'curves_pap_1.json')), **json.load(open(RS / 'curves_pap_2.json'))}
PL = {**json.load(open(RS / 'facts_poland_1.json'))['digest'], **json.load(open(RS / 'facts_poland_2.json'))['digest']}
G1, G2 = json.load(open(RS / 'facts_global_1.json')), json.load(open(RS / 'facts_global_2.json'))
AB = {**G1['digest'], **G2['digest']}
GLOB = {**G1['glob'], **G2['glob']}
MASTER = json.load(open(REPO / 'data/snapshots/_inputs/2022-master/mof_operations_master.json'))
MASTER = MASTER if isinstance(MASTER, list) else MASTER['rows']
CAL = {r['R']: r for r in json.load(open(REPO / 'data/snapshots/_inputs/2022-master/calendar_2022H1.json'))['reports']}
DAYS = ['2022-03-31', '2022-04-01', '2022-04-04', '2022-04-05', '2022-04-06', '2022-04-07', '2022-04-08', '2022-04-11', '2022-04-12', '2022-04-13', '2022-04-14',
        '2022-04-19', '2022-04-20', '2022-04-21', '2022-04-22', '2022-04-25', '2022-04-26', '2022-04-27', '2022-04-28', '2022-04-29']
MON = {'03': 'Mar', '04': 'Apr'}


def k(R):  # comparable key: '0331', '0401', ...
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


def auc(date):
    s = next(r for r in MASTER if r['date'] == date and r['op'] == 'AS')
    d = next((r for r in MASTER if r['date'] == date and r['op'] == 'SD'), None)
    return {l['series']: l for l in s['lines']}, sum(l['sold'] for l in s['lines']), (sum(l['sold'] for l in d['lines']) if d else 0.0)


A12, S12, D12 = auc('2022-04-12')
A21, S21, D21 = auc('2022-04-21')
AUC12 = (f" 12 Apr sale: PLN {S12/1000:.2f}bn sold (offer 1-4bn, demand 5.77bn; PS0527 {A12['PS0527']['sold']/1000:.2f}bn at {A12['PS0527']['avg_yld']:.3f}%,"
         f" DS0432 {A12['DS0432']['sold']/1000:.2f}bn at {A12['DS0432']['avg_yld']:.3f}%, PS1024 {A12['PS1024']['sold']/1000:.2f}bn at {A12['PS1024']['avg_yld']:.3f}%,"
         f" OK0724 {A12['OK0724']['sold']:.0f}m, WZ1131 {A12['WZ1131']['sold']:.0f}m, WZ1127 unsold) + {D12:.0f}m additional sale.")
AUC21 = (f" 21 Apr sale: PLN {S21/1000:.2f}bn sold (offer 3-7bn, demand 7.63bn; PS0527 {A21['PS0527']['sold']/1000:.2f}bn at {A21['PS0527']['avg_yld']:.3f}%,"
         f" DS0432 {A21['DS0432']['sold']/1000:.2f}bn at {A21['DS0432']['avg_yld']:.3f}%, WZ1127 {A21['WZ1127']['sold']/1000:.2f}bn, PS1024 {A21['PS1024']['sold']:.0f}m at {A21['PS1024']['avg_yld']:.3f}%,"
         f" WZ1131 {A21['WZ1131']['sold']:.0f}m, OK0724 {A21['OK0724']['sold']:.0f}m) + {D21:.1f}m additional sale; settles 25 Apr against the PS0422 redemption.")


def ops_add(R):
    out = []
    if ge(R, '0408'):
        out += mrows('2022-04-06', ('OB',))   # PLN 0.5bn to research universities (non-market; not an auction)
    if ge(R, '0413'):
        out += mrows('2022-04-12', ('AS', 'SD'))
    if ge(R, '0422'):
        out += mrows('2022-04-21', ('AS', 'SD'))
    return out


# ---------------------------------------------------------------- policy
def nbp(R):
    if ge(R, '0407'):
        return dict(nbp_reference=4.5, nbp_deposit=4.0, nbp_lombard=5.0,
                    last_change="6 Apr 2022 (+100bp to 4.50%, eff. 7 Apr); earlier +75bp on 8 Mar, +50bp on 8 Feb and 4 Jan 2022", next_mpc="2022-05-05")
    return dict(nbp_reference=3.5, nbp_deposit=3.0, nbp_lombard=4.0,
                last_change="8 Mar 2022 (+75bp to 3.50%, eff. 9 Mar); earlier +50bp on 8 Feb and 4 Jan 2022", next_mpc="2022-04-06")


MPCV = {'0331': "Glapiński (9 Mar): 'all indications are that at the next meetings we will continue raising rates'; Kotecki (21 Mar): a hike will 'certainly' be discussed in April, inflation 'well above 9%' in 2022; PKO sees a 4.75% peak, ING 5-10%.",
        '0401': "NBP survey of economists (31 Mar): reference rate 4.42% on average in 2022; PAP consensus for the 6 Apr decision +50bp, 75bp possible.",
        '0404': "After the 10.9% flash, economists see 75bp on Wednesday as possible (Goldman 75bp, terminal >=5.5%); January voting record (1 Apr): a reserve-ratio motion failed 3-7.",
        '0405': "Consensus for 6 Apr +50bp to 4.00%, but Santander, Goldman and BOS see 75bp and FRAs price ~75bp; ING sees 6.5% by year-end, Crédit Agricole 5.50% by July.",
        '0407': "MPC (6 Apr): +100bp to 4.50% against a 50bp consensus (7th hike, +440bp since October); the statement keeps 'all necessary actions' and FX-intervention language; analysts move terminal calls to 5.5-6.5%.",
        '0408': "Glapiński (7 Apr): the 100bp move was data-driven, not pre-emptive, and says nothing about an earlier end; CPI peak ~June; 4.5% is still a negative real rate; NBP may reinvest its >7bn of PS0422 maturing 25 Apr.",
        '0411': "March minutes (8 Apr): high uncertainty, a hike was needed; Glapiński (7 Apr): no signal of an earlier end to the cycle; PiS backs his second term.",
        '0412': "Citi lifts its NBP terminal call to 6.25%; Glapiński (7 Apr): the cycle length is unknown, CPI peak ~June.",
        '0413': "Sura (12 Apr): hikes not over, looser fiscal policy demands a firmer response; Kotecki: inflation underestimated, the 100bp hike is not the last.",
        '0414': "Glapiński (Sejm committee, 13 Apr): 4.5% still relatively low, CPI peak in June, at target by end-2023, then cuts could be considered; Kotecki and Sura: more hikes coming.",
        '0419': "Kochalski (14 Apr): room for further hikes including in May, 2022 average CPI double-digit and above the March projection, peak in Q3; next decision 5 May.",
        '0420': "Wnorowski (19 Apr): no grounds for another 100bp in May, hopes to stop at 6.5% but markets must allow for up to 7.5%; Glapiński: the war added 2.4pp to March CPI.",
        '0422': "Litwiniuk (via Santander, 21 Apr): hopes the cycle is nearer its end, CPI peak Jul-Sep, maybe 17%; Wnorowski: no grounds for another 100bp in May.",
        '0425': "BNP Paribas lifts its terminal call to 8%; Santander warns of another large hike; MPC next decides 5 May.",
        '0426': "Kotecki (25 Apr): the government's borrower package weakens transmission - further hikes necessary; NBP adviser Chojna-Duch: >3/4 of inflation is external.",
        '0428': "Kochalski (27 Apr): another 100bp hike neither announced nor excluded, no terminal level; hikes until CPI is seen returning to target.",
        '0429': "Santander now sees a higher chance of +100bp on 5 May (strong data, weaker zloty); Kochalski (27 Apr): 100bp neither announced nor excluded."}

SHIELD = {'0331': "Anti-inflation shield 2.0 (VAT cuts on food, fuel and gas, in force to end-July) depresses CPI; NBP: 2022 average 9.1% if extended to year-end.",
          '0404': "Fuel prices +28% m/m drove the March flash despite the shield 2.0 VAT cuts (in force to end-July).",
          '0420': "The shield 2.0 VAT cuts run to end-July; its extension is not decided.",
          '0428': "MoF (27 Apr): the Convergence Programme CPI path assumes the shields are extended to end-2022 (not yet decided)."}


def cpi_txt(R):
    if ge(R, '0419'):
        s = "March CPI 11.0% (final, 15 Apr; flash 10.9%, +3.3% m/m), the highest since 2000"
    elif ge(R, '0404'):
        s = "March flash CPI 10.9% (1 Apr; 10.1% expected; +3.2% m/m, fuels +28% m/m)"
    else:
        s = "February CPI 8.5% (final, 15 Mar); March flash due 1 Apr (~9.8-10.1% expected)"
    return s + ("; core 6.9% in March (19 Apr)." if ge(R, '0420') else "; core 6.7% in February.")


RISK = {'0331': "The curve is inverted after a de-escalation rally from the 21-28 Mar sell-off; risks: March CPI flash (1 Apr, ~10% expected), the April MoF plan, the S&P review (1 Apr), the 6 Apr MPC (+50-75bp), war headlines.",
        '0401': "The April plan brings two sale auctions (12 and 21 Apr); risks: March CPI flash (1 Apr, 10.1% expected), the S&P review (1 Apr evening), US payrolls (1 Apr), the 6 Apr MPC.",
        '0404': "CPI 10.9% beat expectations and bonds sold off; risks: the 6 Apr MPC (50bp consensus, 75bp debated), Glapiński (7 Apr), sanctions after Bucha, the zloty.",
        '0405': "FRAs price ~75bp for Wednesday against a 50bp consensus; risks: the MPC decision (6 Apr), Glapiński (7 Apr), FOMC minutes (6 Apr), new EU sanctions.",
        '0406': "Positioning before the MPC; risks: the 6 Apr decision (50-75bp), Glapiński (7 Apr 15:00), FOMC minutes (6 Apr), the zloty.",
        '0407': "The MPC surprised with +100bp and the curve bear-flattened; risks: Glapiński's conference (7 Apr 15:00), the 12 Apr auction, US CPI (12 Apr), global yields.",
        '0408': "2Y yields broke above 6% after Glapiński kept options open; risks: the 12 Apr auction (offer due 8 Apr), US CPI (12 Apr), ECB (14 Apr), final CPI (15 Apr).",
        '0411': "The sell-off extended (~100bp since 1 Apr); risks: the 12 Apr sale (1-4bn), US CPI (12 Apr), ECB (14 Apr), final March CPI (15 Apr).",
        '0412': "New yield highs with Bunds; risks: today's auction (1-4bn), US CPI (12 Apr), February current account (13 Apr), ECB (14 Apr).",
        '0413': "The auction sold the top of the range and bonds rallied; risks: US CPI follow-through, the current account (13 Apr), ECB (14 Apr), final CPI over Easter (15 Apr).",
        '0414': "The correction extended (~28bp); risks: ECB (14 Apr), final CPI and Easter news flow (15-18 Apr), core CPI (19 Apr), the 21 Apr auction.",
        '0419': "Final CPI 11.0% and a hawkish Kochalski over Easter; risks: core CPI (19 Apr), the 21 Apr offer, March activity data (21-22 Apr), global bond sell-off.",
        '0420': "Global bonds sold off after Easter and Polish yields jumped 20-30bp; risks: the 21 Apr sale (3-7bn), wages/industry/PPI (21 Apr), retail/construction (22 Apr).",
        '0421': "A partial retracement; risks: today's 3-7bn auction, wages, industry and PPI (21 Apr), Powell (21 Apr), retail/construction (22 Apr).",
        '0422': "Data far above forecasts and a 6.8bn auction; risks: retail and construction (22 Apr), the French run-off (24 Apr), the PS0422 redemption (25 Apr), the 5 May MPC.",
        '0425': "New yield records after strong data; risks: unemployment and the MNB (26 Apr), the April CPI flash (29 Apr), Moody's (29 Apr), the 5 May MPC and FOMC (4 May).",
        '0426': "The borrower package hit banks and fuelled transmission debate; risks: the MNB (26 Apr), the Convergence Programme, CPI flash (29 Apr), Moody's (29 Apr).",
        '0427': "Gazprom halts gas to Poland and the zloty slid late on Tuesday; risks: supply news, EUR/PLN above 4.70, CPI flash (29 Apr), Moody's (29 Apr), the 5 May MPC.",
        '0428': "Gas cut confirmed, the zloty is weakest in weeks; risks: April CPI flash (29 Apr, 11.3-11.5% expected), Moody's (29 Apr), the May plan, MPC 5 May, FOMC 4 May.",
        '0429': "Hike bets rise into the CPI flash; risks: April CPI flash (today 10:00), Moody's (this evening), the May plan, MPC 5 May (+75-100bp debated), FOMC 4 May."}

PROJ = ("NBP March projection (7-8 Mar; unchanged rates at 2.75%): CPI 10.8% / 9.0% / 4.2% (2022-24; 50% bands 2022 9.3-12.2%, 2023 7.0-11.0%), GDP 4.4% / 3.0% / 2.7%;"
        " CPI peak 12.1% in Q3 2022")

RAT = {'0331': "S&P A- stable (review Fri 1 Apr); Fitch A- stable (affirmed 18 Feb); Moody's A2 stable (review 29 Apr).",
       '0404': "S&P A- stable (affirmed 1 Apr); Fitch A- stable (18 Feb); Moody's A2 stable (review Fri 29 Apr, after the close).",
       '0419': "S&P A- stable (1 Apr); Fitch A- stable (18 Feb); Moody's A2 stable - its review is due Fri 29 Apr; Moody's sees a limited credit impact from the coal embargo."}


def fiscal_txt(R):
    s = "2022 budget act: deficit cap PLN 30bn (CPI assumption 3.3%); central budget surplus PLN 11.2bn after February"
    s = latest({'0331': s, '0426': "2022 budget act: deficit cap PLN 30bn; central budget deficit ~PLN 0.3bn after March (VAT -15.7% y/y on the shield)"}, R)
    s += latest({'0331': "; PIT cut to 12% from 1 Jul proposed; defence spending to 3% of GDP from 2023 via an off-budget BGK fund",
                 '0408': "; PIT cut to 12% from 1 Jul proposed; PM seeks to exempt defence borrowing from the debt limit; BGK Crisis Guarantee Fund (~6.9bn) drafted",
                 '0425': "; government adopted the PIT cut to 12% from 1 Jul; defence borrowing via BGK"}, R)
    s += latest({'0404': "; 2021 GG deficit 1.8% of GDP (preliminary), debt 53.8%", '0425': "; 2021 GG deficit 1.9% of GDP, debt 53.8% (EDP, 22 Apr); notification shows a 2022 GG deficit of ~PLN 128bn",
                 '0427': "; Convergence Programme (26 Apr): GG deficit 4.3% / 3.7% of GDP, CPI 9.1% / 7.8%, GDP 3.8% / 3.2% (2022/23)"}, R) or ""
    return s + "."


def frisk_txt(R):
    s = latest({'0331': "~61% of 2022 needs financed by end-March; budget accounts ~PLN 109bn end-February",
                '0401': "~61% of 2022 needs financed (Skuza, 31 Mar), ~89bn on budget accounts",
                '0411': "budget accounts PLN 95.3bn end-March (MoF, 8 Apr); domestic marketable debt 778.5bn; 108.6bn of 2022 redemptions left",
                '0414': "~63% of 2022 needs financed after the 12 Apr auction; budget accounts PLN 95.3bn end-March",
                '0422': "budget accounts PLN 95.3bn end-March; the 21 Apr sale settles against >22bn of PS0422 maturing 25 Apr"}, R)
    s += "; NBP structural bond purchases suspended since 9 Dec 2021" + ("; NBP may reinvest its >7bn of PS0422 (Glapiński, 7 Apr)" if ge(R, '0408') else "")
    s += "; non-residents hold PLN 127.1bn of SPW (15.3%) end-February" if ge(R, '0401') else "; non-residents held PLN 127.3bn (15.4%) end-January"
    s += (AUC12.replace(" 12 Apr", "; 12 Apr").rstrip('.') if ge(R, '0413') else "") + (AUC21.replace(" 21 Apr", "; 21 Apr").rstrip('.') if ge(R, '0422') else "")
    return s + ". " + latest(RAT, R)


def base_txt(R):
    pol = ("The NBP hiked 100bp to 4.50% on 6 Apr (after +50bp in January and February and +75bp in March)" if ge(R, '0407')
           else "The NBP reference rate is 3.50% after hikes of 50bp (4 Jan, 8 Feb) and 75bp (8 Mar); the next decision is on 6 Apr")
    c = "; CPI " + ("11.0% in March" if ge(R, '0419') else ("10.9% in March (flash)" if ge(R, '0404') else "8.5% in February")) + "; Q4 2021 GDP 7.3% y/y"
    return pol + c + ". Ratings: S&P A- stable, Fitch A- stable, Moody's A2 stable. "


# ---------------------------------------------------------------- calendar
PLAN_Q1 = "MoF Q1 plan (31 Dec): 3-4 sale auctions (16-26bn) and 2-3 switches; Q1 delivered sales on 27 Jan, 11 Feb, 24 Feb and 24 Mar and switches on 13 Jan and 11 Mar. The April and Q2 plans are due 31 Mar."
PLAN_APR = ("MoF April plan (31 Mar): two sale auctions, 12 Apr (PLN 2-4bn) and 21 Apr (3-8bn), of OK0724, PS0527, WZ1127, WZ1131 and DS0432 (possibly other lines); no switch, no T-bills;"
            " Q2 plan: 4-5 sale auctions, PLN 20-35bn, 1-2 switches.")


def plan_txt(R):
    s = PLAN_APR if ge(R, '0401') else PLAN_Q1
    if R in ('2022-04-11', '2022-04-12'):
        s += " 12 Apr offer (8 Apr): PLN 1-4bn of OK0724, PS1024, PS0527, WZ1127, WZ1131 and DS0432."
    if ge(R, '0407'):
        s += " PLN 0.5bn issued to research universities outside auctions (6 Apr; OK0724, PS0527, WZ1127, WZ1131, DS0432)."
    if ge(R, '0413'):
        s += AUC12
    if R in ('2022-04-20', '2022-04-21'):
        s += " 21 Apr offer (19 Apr): PLN 3-7bn (top cut from 8bn) of OK0724, PS1024, PS0527, WZ1127, WZ1131 and DS0432; settlement 25 Apr."
    if ge(R, '0422'):
        s += AUC21
    s += latest({'0401': " BGK April calendar (31 Mar): an optional FPC tender on 27 Apr.",
                 '0421': " BGK: 2022 FPC issuance capped at PLN 22.2bn; first FPC sale auction planned for 27 Apr.",
                 '0426': " BGK cancelled the 27 Apr FPC auction (25 Apr); 2022 FPC issuance capped at PLN 22.2bn."}, R) or ""
    if ge(R, '0428'):
        s += " GPWB TBSP change effective after the 29 Apr session (27 Apr): no entries or exits (16 bonds); DS0432 +4.62m units, PS0527 +5.02m, PS1024 +1.13m."
    if ge(R, '0429'):
        s += " No May plan by the info cut-off."
    return s


def timing_txt(R):
    s = "In 2022 MoF is back to regular sale auctions (plus occasional switches); April brings sales on 12 and 21 Apr, with the 21 Apr settlement on the PS0422 redemption day (25 Apr). "
    if ge(R, '0422'):
        s = f"April supply is done: {(S12 + D12 + S21 + D21)/1000:.1f}bn sold in two sale auctions incl. additional sales; PS0422 (>22bn) matured 25 Apr; the May plan is due ~29 Apr. "
        if not ge(R, '0426'):
            s = s.replace("matured 25 Apr", "matures 25 Apr")
    elif ge(R, '0413'):
        s += "Remaining April operation: the 21 Apr sale (3-8bn). "
    s += ("Next MPC: 5-6 Apr (decision 6 Apr; +50bp consensus, 75bp priced)." if not ge(R, '0407') else "Next MPC: 5 May (further hikes expected; 75-100bp debated).")
    return s


def events(R):
    ev = [A('2022-03-31', 'Index', 'TBSP.Index periodic change (effective after the session)', 'PS0527 enters; 16 bonds.', 'GPW Benchmark, 29 Mar'),
          A('2022-03-31', 'Plan', 'MoF April and Q2 supply plans', '', 'MoF practice') if not ge(R, '0401') else None,
          A('2022-04-01', 'Data', 'GUS March CPI flash; manufacturing PMI', '10.1% expected (PAP).' if ge(R, '0401') else '~9.8-10% expected.', 'GUS calendar'),
          A('2022-04-01', 'Rating', 'S&P review of Poland (A- stable)', 'After the close.', 'S&P calendar'),
          A('2022-04-01', 'Data', 'US payrolls (March)', '', 'BLS'),
          A('2022-04-06', 'MPC', 'MPC decision (5-6 Apr meeting)', '+50bp consensus; FRAs ~75bp.' if ge(R, '0405') else '+50-75bp expected.', 'NBP 2022 schedule'),
          A('2022-04-06', 'CB', 'FOMC minutes (March meeting)', 'QT details expected.', 'Fed calendar'),
          A('2022-04-07', 'MPC', 'Glapiński press conference', '15:00.', 'NBP, 4 Apr') if ge(R, '0405') else None,
          A('2022-04-12', 'Auction', 'MoF sale auction', ('PLN 1-4bn: OK0724, PS1024, PS0527, WZ1127, WZ1131, DS0432.' if ge(R, '0411') else 'PLN 2-4bn (plan).'),
            'MoF offer, 8 Apr' if ge(R, '0411') else 'MoF April plan, 31 Mar') if ge(R, '0401') else None,
          A('2022-04-12', 'Data', 'US CPI (March)', '', 'BLS'),
          A('2022-04-13', 'Data', 'NBP current account (February)', '', 'NBP calendar'),
          A('2022-04-14', 'CB', 'ECB decision', 'APP end date in focus.', 'ECB calendar'),
          A('2022-04-15', 'Data', 'GUS final March CPI (no Polish session)', '', 'GUS calendar'),
          A('2022-04-19', 'Data', 'NBP core inflation (March)', '6.9% expected.' if ge(R, '0419') else '', 'NBP calendar'),
          A('2022-04-21', 'Auction', 'MoF sale auction', ('PLN 3-7bn: OK0724, PS1024, PS0527, WZ1127, WZ1131, DS0432; settles 25 Apr.' if ge(R, '0420') else 'PLN 3-8bn (plan).'),
            'MoF offer, 19 Apr' if ge(R, '0420') else 'MoF April plan, 31 Mar') if ge(R, '0401') else None,
          A('2022-04-21', 'Data', 'GUS March wages, employment, industry, PPI', '', 'GUS calendar'),
          A('2022-04-22', 'Data', 'GUS March retail sales and construction', '', 'GUS calendar'),
          A('2022-04-25', 'Cash flow', 'PS0422 redemption', '>PLN 22bn (Santander); NBP holds >7bn.' if ge(R, '0422') else 'NBP holds >7bn.', 'bond terms'),
          A('2022-04-26', 'CB', 'MNB decision', '', 'MNB calendar'),
          A('2022-04-27', 'Auction', 'BGK optional FPC tender', 'Optional.', 'BGK, 31 Mar') if ge(R, '0401') and not ge(R, '0426') else None,
          A('2022-04-29', 'Data', 'GUS April CPI flash', '11.3-11.5% expected.' if ge(R, '0428') else '', 'GUS calendar'),
          A('2022-04-29', 'Rating', "Moody's review of Poland (A2 stable)", 'After the close.', "Moody's calendar"),
          A('2022-04-29', 'Index', 'TBSP.Index periodic change (effective after the session)', 'No entries or exits; 16 bonds.' if ge(R, '0428') else 'Maturity-window changes.',
            'GPW Benchmark' + (', 27 Apr' if ge(R, '0428') else ' rules')),
          A('2022-05-04', 'CB', 'FOMC decision (3-4 May)', '50bp expected.' if ge(R, '0422') else '', 'Fed calendar'),
          A('2022-05-05', 'MPC', 'MPC decision', 'Further hike expected.', 'NBP 2022 schedule') if ge(R, '0407') else None,
          A('2022-05-25', 'Cash flow', 'WZ May/Nov coupon reset', 'WIBOR 6M-based (notice ~20 May); currently 2.02%.', 'bond terms')]
    return sorted([e for e in ev if e], key=lambda e: (e['date'], e['type']))


# ---------------------------------------------------------------- core (central banks, CPI)
def core_policy(R, x, L):
    hk = f"FRAs ~{abs(x)}bp of {'cuts' if x > 0 else 'hikes'} within 12M ({L} close)" if abs(x) >= 5 else f"FRAs: no net move within 12M ({L} close)"
    P = dict(bank="NBP", rate=4.5 if ge(R, '0407') else 3.5, rate_disp="4.50" if ge(R, '0407') else "3.50",
             last="hiked 6 Apr 2022 (+100bp to 4.50%)" if ge(R, '0407') else "hiked 8 Mar 2022 (+75bp to 3.50%)",
             next="5 May 2022" if ge(R, '0407') else "6 Apr 2022",
             stance=latest({'0331': "Hiking; more hikes signalled (Glapiński, 9 Mar)", '0407': "Hiking; +100bp surprise", '0408': "Hiking; no signal of an end (Glapiński)",
                            '0419': "Hiking; May hike signalled by members"}, R), tone="avoid", pricing=hk)
    E = dict(bank="ECB depo", rate=-0.5, rate_disp="-0.50",
             last="14 Apr 2022: held; APP net purchases to end in Q3" if ge(R, '0419') else "10 Mar 2022: held; APP taper accelerated",
             next="9 Jun 2022" if ge(R, '0419') else "14 Apr 2022",
             stance="On hold; hikes 'some time after' the APP ends" if ge(R, '0419') else "On hold; optionality and gradualism (Lagarde)", tone="wait",
             pricing=latest({'0331': "June/July hike not fully priced (BMO, 30 Mar)", '0401': "more than two 2022 hikes priced (ING, 31 Mar)", '0413': "eight hikes by end-2023 (ING, 12 Apr)",
                             '0419': ">=68bp of 2022 hikes, July priced (14 Apr)", '0422': "75% for July, three 2022 hikes (21 Apr)", '0428': "~75bp for 2022 (27 Apr)"}, R))
    U = dict(bank="Fed", rate=0.375, rate_disp="0.25-0.50", last="16 Mar 2022: +25bp (8-1); dots: seven 2022 hikes", next="3-4 May 2022",
             stance="Hiking; 50bp moves on the table" if ge(R, '0407') else "Hiking; ready to move by more than 25bp (Powell)", tone="avoid",
             pricing=latest({'0331': "May 50bp highly probable (28 Mar)", '0405': "~3% by late 2023 (4 Apr)", '0408': "May 50bp fully priced (7 Apr)",
                             '0413': "~220bp of 2022 hikes (12 Apr)", '0420': "~215bp more by year-end (19 Apr)", '0425': "three-four 50bp hikes (22 Apr)",
                             '0426': "~1.9% by July, 2.83% end-year (UBS, 25 Apr)", '0428': ">200bp in 2022 (27 Apr)"}, R))
    K = dict(bank="BoE", rate=0.75, rate_disp="0.75", last="hiked 17 Mar 2022 (+25bp to 0.75%, 8-1)", next="5 May 2022",
             stance="Hiking; softer guidance", tone="avoid",
             pricing=latest({'0331': "May hike all but certain, ~2% by year-end (29 Mar)", '0414': "140bp of 2022 hikes (13 Apr)", '0422': "147bp of hikes (21 Apr)",
                             '0426': "~160bp of 2022 hikes (25 Apr)"}, R))
    Z = dict(bank="CNB", rate=5.0 if ge(R, '0401') else 4.5, rate_disp="5.00" if ge(R, '0401') else "4.50",
             last="hiked 31 Mar 2022 (+50bp to 5.00%, 5-2)" if ge(R, '0401') else "hiked 3 Feb 2022 (+75bp to 4.50%)", next="5 May 2022" if ge(R, '0401') else "31 Mar 2022",
             stance="Hiking", tone="avoid", pricing="no pricing found")
    H = dict(bank="MNB", rate=5.4 if ge(R, '0427') else 4.4, rate_disp="5.40" if ge(R, '0427') else "4.40",
             last="hiked 26 Apr 2022 (+100bp; 1W deposit rate set weekly)" if ge(R, '0427') else "hiked 22 Mar 2022 (+100bp; 1W deposit rate set weekly)",
             next="May 2022" if ge(R, '0427') else "26 Apr 2022", stance="Hiking; 1W deposit rate held at 6.15% in April", tone="avoid",
             pricing=latest({'0331': "1W deposit 6.15% (24 Mar)", '0401': "1W deposit held at 6.15% (31 Mar)", '0408': "1W deposit held at 6.15% (7 Apr)"}, R))
    O = dict(bank="BNR", rate=3.0 if ge(R, '0406') else 2.5, rate_disp="3.00" if ge(R, '0406') else "2.50",
             last="hiked 5 Apr 2022 (+50bp to 3.00%)" if ge(R, '0406') else "hiked 9 Feb 2022 (+50bp to 2.50%)", next="May 2022" if ge(R, '0406') else "5 Apr 2022",
             stance="Hiking", tone="avoid", pricing="not found")
    return {"Poland": P, "Euro area": E, "United States": U, "United Kingdom": K, "Czechia": Z, "Hungary": H, "Romania": O}


def core_cpi(R):
    return {"Poland": dict(v=11.0, m="Mar") if ge(R, '0419') else (dict(v=10.9, m="Mar flash") if ge(R, '0404') else dict(v=8.5, m="Feb")),
            "Euro area": dict(v=7.4, m="Mar (core 2.9)") if ge(R, '0422') else (dict(v=7.5, m="Mar flash (core 3.0)") if ge(R, '0404') else dict(v=5.9, m="Feb (core 2.7)")),
            "United States": dict(v=8.5, m="Mar (core 6.5)") if ge(R, '0413') else dict(v=7.9, m="Feb (core 6.4)"),
            "United Kingdom": dict(v=7.0, m="Mar (core 5.7)") if ge(R, '0414') else dict(v=6.2, m="Feb (core 5.2)"),
            "Czechia": dict(v=12.7, m="Mar") if ge(R, '0412') else dict(v=11.1, m="Feb"),
            "Hungary": dict(v=8.5, m="Mar (core 9.1)") if ge(R, '0411') else dict(v=8.3, m="Feb (core 8.1)"),
            "Romania": dict(v=10.15, m="Mar") if ge(R, '0413') else dict(v=8.53, m="Feb")}


def cp_note(R):
    return ("Real rate = policy rate − latest CPI. Fed rate = midpoint of the range. Sources: NBP/MPC, ECB, Fed, BoE, CNB, MNB, NBR press releases; CPI releases of GUS, Eurostat, BLS, ONS, CZSO, KSH, INS"
            " published by the info cut-off (latest decisions: NBP " + ("6 Apr" if ge(R, '0407') else "8 Mar") + ", ECB " + ("14 Apr" if ge(R, '0419') else "10 Mar")
            + ", Fed 16 Mar, BoE 17 Mar, CNB " + ("31 Mar" if ge(R, '0401') else "3 Feb") + ", MNB " + ("26 Apr" if ge(R, '0427') else "22 Mar")
            + ", NBR " + ("5 Apr" if ge(R, '0406') else "9 Feb") + "). Market pricing is quoted with its own date; no CME FedWatch quotes were found for this period.")


# ---------------------------------------------------------------- quasi
QL = ("BGK bonds for the COVID-19 Response Fund (FPC) and PFR bonds carry an explicit State Treasury guarantee; the NBP bought PLN 42.1bn of BGK and 19.8bn of PFR bonds under its"
      " 2020-21 asset-purchase programme (suspended since December 2021). Prices are thin Catalyst closes, many lines go weeks without a trade and PFR lines almost never trade, so levels are indicative.")
TK0 = ["<b>FPC fixed lines trade ~{lo}-{hi}bp over the POLGB curve</b> (average {avg}bp); widest ASW {widest} at {widest_asw}bp. Same State Treasury guarantee as POLGBs.",
       "<b>Best pickup: {best}</b> ({best_sp}bp vs POLGB). For buy-and-hold books the guarantee makes the pickup attractive; liquidity is the cost.",
       None,
       "<b>Use primary offers, not Catalyst:</b> trades are small retail lots and some lines go weeks without a print."]
SUP = {'0331': "<b>Supply:</b> no FPC tender in Q1 2022; BGK's April calendar is due 31 Mar. New BGK-run funds (refugee Aid Fund, Armed Forces Support Fund) may issue BGK bonds; none announced yet.",
       '0401': "<b>Supply:</b> BGK's April calendar has only an optional FPC tender on 27 Apr; new BGK-run funds (refugee aid, defence) may issue later; NBP purchases stay suspended.",
       '0421': "<b>Supply:</b> 2022 FPC issuance capped at PLN 22.2bn; BGK plans its first 2022 FPC auction on 27 Apr; defence and refugee funds at BGK are further potential issuers.",
       '0426': "<b>Supply:</b> BGK cancelled the 27 Apr FPC auction: no FPC supply yet in 2022 (cap PLN 22.2bn); defence and refugee funds at BGK are potential issuers."}

# ---------------------------------------------------------------- audit (full list for the seed; updated by day)
AUDIT_EXTRA = ["NBP rates, MPC comments", "NBP asset purchases", "CPI, core CPI, GDP, NBP projection", "MoF supply plan & financing", "Ratings", "Bank views",
               "Central banks (ECB, Fed, BoE, CNB, MNB, NBR), peer CPI"]


def audit_updates(R):
    W = win(R); last = W.split('-')[-1]
    au = {"MoF auctions & switch results": dict(as_of=latest({'0331': "24 Mar 2022 sale", '0413': "12 Apr 2022 sale", '0422': "21 Apr 2022 sale"}, R),
                                                published=latest({'0331': "auction days", '0413': "12 Apr 11:39 (PAP/ISBnews)", '0422': "21 Apr 11:32 (PAP)"}, R),
                                                source="MoF wholesale-bond database (2022 master); MoF/PAP/ISBnews communiques",
                                                note="Sale auctions plus occasional switches in 2022; non-market issues (Reprivatisation Fund 29 Mar"
                                                     + (", universities 6 Apr" if ge(R, '0408') else "") + ") stay in the file but are not auctions. MoF offers are used only from their first dated mention."),
          "Index portfolios": dict(as_of="31 Mar 2022 change (holdings 28 Mar)" if ge(R, '0401') else "28 Feb 2022 change",
                                   published="29 Mar 2022 (PDF 17:32)" if ge(R, '0401') else "Feb 2022", source="GPW Benchmark 'TBSP.Index (Komunikat)'",
                                   note=("TBSP.Index only (no GPWB 1-3Y/1-4Y sub-indices in 2022): the 1-3Y/1-4Y buckets are rule-based replicas. 31 Mar change: PS0527 enters, 16 bonds."
                                         + (" The 29 Apr change (27 Apr 17:22: unit changes only) is quoted in text only." if ge(R, '0428') else ""))),
          "WZ coupons": dict(as_of="May/Nov lines 2.02% from 25 Nov 2021; Jan/Jul lines (WZ0124, WZ0126) 3.21% from 25 Jan 2022", published="20 Jan 2022 (gov.pl page date)",
                             source="MoF rate notices", note="No reset in April; next reset of the May/Nov lines 25 May 2022 (WIBOR 6M far above 2.02%)."),
          "NBP rates, MPC comments": dict(as_of=("6 Apr 2022 decision (+100bp)" if ge(R, '0407') else "8 Mar 2022 decision (+75bp)") + f"; comments to {W}", published=f"<= {last}",
                                          source="NBP/MPC; PAP Biznes, ISBnews, press interviews (first dated mention)", note=""),
          "NBP asset purchases": dict(as_of="9 Dec 2021 (suspended)", published="9 Dec 2021 (Glapiński)", source="NBP; PAP Biznes",
                                      note="Last purchase 17 Nov 2021; PLN 144bn bought since March 2020." + (" Possible PS0422 reinvestment raised by Glapiński (7 Apr)." if ge(R, '0408') else "")),
          "CPI, core CPI, GDP, NBP projection": dict(as_of=("Mar CPI final" if ge(R, '0419') else ("Mar CPI flash" if ge(R, '0404') else "Feb CPI final"))
                                                     + ("; core Mar" if ge(R, '0420') else "; core Feb") + "; Q4 2021 GDP; NBP March projection",
                                                     published="8 Mar (projection), 1 Mar (GDP)" + (", 1 Apr (flash CPI)" if ge(R, '0404') else ", 15-16 Mar (CPI, core)")
                                                     + (", 15 Apr (final CPI)" if ge(R, '0419') else "") + (", 19 Apr (core)" if ge(R, '0420') else ""), source="GUS, NBP", note=""),
          "MoF supply plan & financing": dict(as_of="April 2022 plan" if ge(R, '0401') else "Q1 2022 plan", published="31 Mar 2022 (PAP 15:02)" if ge(R, '0401') else "31 Dec 2021",
                                              source="MoF; PAP Biznes; ISBnews", note="Financing status from MoF statements (" + ("31 Mar, 8 Apr, 13 Apr" if ge(R, '0414') else ("31 Mar, 8 Apr" if ge(R, '0411') else "Skuza, 31 Mar")) + ")."),
          "Ratings": dict(as_of=f"to {W}", published="agency releases", source="S&P, Fitch, Moody's; MoF; PAP", note=latest(RAT, R)),
          "Bank views": dict(as_of=f"to {W}", published=f"<= {last}", source="Santander, PKO, ING, Pekao, mBank, Millennium, Citi, BNP Paribas, Goldman, Crédit Agricole; via PAP Biznes and ISBnews",
                             note="Only commentary published by the info cut-off."),
          "Central banks (ECB, Fed, BoE, CNB, MNB, NBR), peer CPI": dict(as_of=f"decisions and prints published by {last}", published="release dates",
                                                                         source="ECB, Fed, BoE, CNB, MNB, NBR; Eurostat, BLS, ONS, CZSO, KSH, INS; pricing via Pound Sterling Live, ING, Reuters, PAP, bank research",
                                                                         note="Market pricing quoted with its own date; no CME FedWatch quotes were found for this period.")}
    return au


def nfa(R):
    W = win(R)
    return dict(input=f"New facts {W} 2022", as_of=W, published=W,
                source="PAP Biznes (strefainwestorow.pl), ISBnews (inwestycje.pl), MoF, NBP, GUS, BGK, GPW Benchmark, Eurostat, BLS, ONS, CZSO, KSH, Pound Sterling Live, ING, central banks, rating agencies, bank research",
                note="Facts placed in the window they were first published; ISBnews/PAP item times are upper bounds.")


OUT, BASE = {}, None
for R in DAYS:
    C = CAL[R]['C']; w = FX[C]['wibor']; v = CV[R]; fra = v['fra']; L = lab(C)
    x = round((w['3m'] - fra['9x12']) * 100 / 5) * 5
    pr = f"roughly {abs(x)}bp of NBP {'cuts' if x > 0 else 'hikes'}" if abs(x) >= 5 else "no net NBP move"
    fra_s = (f"FRAs at the {L} close (1x4 {fra['1x4']:.2f}, 3x6 {fra['3x6']:.2f}, 6x9 {fra['6x9']:.2f}, 9x12 {fra['9x12']:.2f} vs WIBOR 3M {w['3m']:.2f}) price {pr} within 12 months.")
    pol = nbp(R)
    V = ["The MPC hiked 100bp to 4.50% on 6 Apr (lombard 5.00%, deposit 4.00%) against a 50bp consensus; the statement keeps 'all necessary actions' and the option of FX intervention."
         if ge(R, '0407') else "The MPC hiked 75bp to 3.50% on 8 Mar (lombard 4.00%, deposit 3.00%), citing the war's price shock; it may intervene in the FX market; the next decision is on 6 Apr."]
    V.append(latest(MPCV, R)); V.append(cpi_txt(R)); V.append(latest(SHIELD, R))
    policy = dict(nbp_reference=pol['nbp_reference'], next_mpc_label="MPC next: 5 May" if ge(R, '0407') else "MPC next: 6 Apr",
                  pricing_text=fra_s + " " + " ".join(V), risk_text=RISK.get(k(R)) or latest(RISK, R))
    cpi = dict(v=11.0, m="Mar (GUS final, 15 Apr; flash 10.9%)") if ge(R, '0419') else (dict(v=10.9, m="Mar flash (GUS, 1 Apr; 10.1% expected)") if ge(R, '0404') else dict(v=8.5, m="Feb (GUS final, 15 Mar)"))
    cpi['m'] += "; core 6.9%" if ge(R, '0420') else "; core 6.7% (Feb)"
    proj = PROJ + "; Q4 2021 GDP 7.3% y/y (second estimate, 1 Mar)" + ("; IMF (19 Apr): 2022 GDP 3.7%, CPI 8.9%" if ge(R, '0420') else "") + "."
    macro = dict(cpi=cpi, projection_text=proj, fiscal_text=fiscal_txt(R), fiscal_risk_text=frisk_txt(R),
                 backdrop_text=base_txt(R) + PL[R] + " Abroad: " + strip(AB[R]))
    calendar = dict(plan_text=plan_txt(R), timing_text=timing_txt(R), events=events(R))
    cp = core_policy(R, x, L); cc = core_cpi(R)
    good = v.get('cds5y') and v.get('pl_bund_10y')
    spr = (f" Poland's 5Y CDS was {v['cds5y']}bp and the 10Y spread to Bunds {v['pl_bund_10y']}bp (Santander daily, {L} close)." if good else "")
    regime = (f"Regime: war-driven commodity shock and global tightening; the NBP {'hiked 100bp to 4.50% on 6 Apr' if ge(R, '0407') else 'is at 3.50% (decision 6 Apr)'} while FRAs price {pr}; "
              f"the ECB is at -0.50% ({'APP ends in Q3' if ge(R, '0419') else 'APP taper accelerated'}), the Fed at 0.25-0.50% (50bp moves priced), "
              f"the BoE at 0.75%, the CNB at {'5.00%' if ge(R, '0401') else '4.50%'} and the MNB at {'5.40%' if ge(R, '0427') else '4.40%'} (1W deposit 6.15%).")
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
(SP / 'apr').mkdir(parents=True, exist_ok=True)
json.dump(OUT, open(SP / 'apr/facts_days.json', 'w'), indent=1, ensure_ascii=False)
json.dump(dict(facts=BASE, quasi=dict(lede=QL, takeaways_html=[TK0[0], TK0[1], SUP['0331'], TK0[3]],
                                      sources="Catalyst daily statistics (GPW); BGK and PFR issue terms (2022 master quasi_master.json)"),
               audit_extra=AUDIT_EXTRA), open(SP / 'apr/seed_base.json', 'w'), indent=1, ensure_ascii=False)
print('ok', len(OUT), 'days; 12 Apr', round(S12 + D12, 1), '21 Apr', round(S21 + D21, 1))
