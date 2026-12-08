"""Per-day point-in-time narrative for the 30 Nov 2021 (entry seed) and 1-30 Dec 2021 reports -> SP/dec/facts_days.json (merged into
the day specs by build_specs_dec.py) and the seed `base` block -> SP/dec/seed_base.json (make_seed_dec.py).
Every statement sits in the window in which it was first published (research/facts_*.json, baseline_*.json, notes_*.md).
Key placements (Warsaw time):
- December MoF plan: PAP 30 Nov 15:03 -> R 1 Dec. 9 Dec switch offer: 7 Dec 15:03 -> R 8 Dec; results 9 Dec (ISBnews 13:17) -> R 10 Dec.
- MPC +50bp to 1.75% (one-day meeting 8 Dec) -> R 9 Dec; Glapinski conference 9 Dec (purchases suspended) -> R 10 Dec.
- OT0724 3.0bn to the Reprivatisation Fund (8 Dec) -> R 9 Dec; OJ0724 2.1bn to ARP (PAP 22 Dec 12:23) -> R 23 Dec (non-market: not auctions).
- November CPI flash 7.7% (30 Nov) -> R 1 Dec; final 7.8% (15 Dec) -> R 16 Dec; core 4.7% (16 Dec) -> R 17 Dec.
- URE 2022 tariffs (17 Dec) -> R 20 Dec. Next MPC moved to 4 Jan (PAP 23 Dec 16:44) -> R 27 Dec. TBSP 30 Dec change (28 Dec 17:41) -> R 29 Dec (text only:
  effective after the 30 Dec session, i.e. for no December report). No WZ reset in December (May/Nov lines 2.02% from 25 Nov; Jan/Jul 0.25%).
- No Santander daily between 23 Dec and 3 Jan: R 27-30 Dec use carried 22 Dec IRS/FRA (labelled in the specs).
usage: python write_facts_dec.py [SP]"""
import copy, json, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[5]
IN = REPO / 'data/snapshots/_inputs/2021-12'
RS = IN / 'research'
SP = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/739078779676/scratchpad')
FX = json.load(open(RS / 'fixings.json'))['by_date']
CV = {**json.load(open(RS / 'curves_pap_1.json')), **json.load(open(RS / 'curves_pap_2.json'))}
PL = {**json.load(open(RS / 'facts_poland_1.json'))['digest'], **json.load(open(RS / 'facts_poland_2.json'))['digest']}
PL['2021-12-30'] = PL['2021-12-30'].replace(' (gov.pl dates it 31 Dec)', '')  # the page date is after the info cut-off
G1, G2 = json.load(open(RS / 'facts_global_1.json')), json.load(open(RS / 'facts_global_2.json'))
AB = {**G1['digest'], **G2['digest']}
GLOB = {**G1['glob'], **G2['glob']}
FEDP = {**G1['fed_pricing_by_R'], **G2['fed_pricing_by_R']}
MASTER = json.load(open(REPO / 'data/snapshots/_inputs/2021-master/mof_operations_master.json'))
CAL = {r['R']: r for r in json.load(open(REPO / 'data/snapshots/_inputs/2021-master/calendar_2021.json'))['reports']}
DAYS = ['2021-11-30', '2021-12-01', '2021-12-02', '2021-12-03', '2021-12-06', '2021-12-07', '2021-12-08', '2021-12-09', '2021-12-10', '2021-12-13', '2021-12-14',
        '2021-12-15', '2021-12-16', '2021-12-17', '2021-12-20', '2021-12-21', '2021-12-22', '2021-12-23', '2021-12-27', '2021-12-28', '2021-12-29', '2021-12-30']
MON = {'11': 'Nov', '12': 'Dec'}


def k(R):  # comparable key: '1130', '1201', ...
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


SW = [r for r in MASTER if r['date'] == '2021-12-09']
SW_S = next(r for r in SW if r['type'] == 'S' and r['op'] == 'AZ'); SW_O = next(r for r in SW if r['type'] == 'O')
sold = sum(l['sold'] for l in SW_S['lines']); bb = -sum(l['sold'] for l in SW_O['lines']); dem = sum(l['demand'] or 0 for l in SW_S['lines'])
ls = {l['series']: l for l in SW_S['lines']}; lo = {l['series']: -l['sold'] for l in SW_O['lines']}
SW_TXT = (f" 9 Dec switch: PLN {sold/1000:.2f}bn sold (demand {dem/1000:.2f}bn; PS1026 {ls['PS1026']['sold']/1000:.2f}bn at {ls['PS1026']['avg_yld']:.3f}%,"
          f" OK0724 {ls['OK0724']['sold']/1000:.2f}bn at {ls['OK0724']['avg_yld']:.3f}%, DS0432 {ls['DS0432']['sold']/1000:.2f}bn at {ls['DS0432']['avg_yld']:.3f}%,"
          f" WZ1126 {ls['WZ1126']['sold']/1000:.2f}bn, WZ1131 {ls['WZ1131']['sold']/1000:.2f}bn) vs {bb/1000:.2f}bn bought back (WZ1122 {lo['WZ1122']/1000:.2f}bn,"
          f" PS0422 {lo['PS0422']/1000:.2f}bn, WS0922 {lo['WS0922']/1000:.2f}bn, OK0722 {lo['OK0722']/1000:.2f}bn), net +{(sold-bb)/1000:.2f}bn.")


def ops_add(R):
    out = []
    if ge(R, '1209'):
        out += mrows('2021-12-08', ('OB',))   # OT0724 3.0bn to the Reprivatisation Fund (non-market; not an auction)
    if ge(R, '1210'):
        out += mrows('2021-12-09', ('AZ', 'ZG'))
    if ge(R, '1223'):
        out += mrows('2021-12-22', ('OB',))   # OJ0724 2.1bn to ARP (non-market)
    return out


# ---------------------------------------------------------------- policy
def nbp(R):
    if ge(R, '1209'):
        return dict(nbp_reference=1.75, nbp_deposit=1.25, nbp_lombard=2.25,
                    last_change="8 Dec 2021 (+50bp to 1.75%, eff. 9 Dec); earlier +75bp on 3 Nov and +40bp on 6 Oct 2021",
                    next_mpc="2022-01-04" if ge(R, '1227') else "2022-01 (January meeting)")
    return dict(nbp_reference=1.25, nbp_deposit=0.75, nbp_lombard=1.75,
                last_change="3 Nov 2021 (+75bp to 1.25%, eff. 4 Nov); earlier +40bp on 6 Oct 2021", next_mpc="2021-12-08")


MPCV = {'1130': "Lon (29 Nov): consider a December hold; Gatnar: +50bp in December and January; Hardt (23 Nov): hikes must continue; Glapiński (26 Nov): 'we will act further if needed'.",
        '1201': "Sura and Gatnar (30 Nov): a December hike is needed (Gatnar: 50bp in December and January); Lon prefers a hold; banks expect 50-75bp on 8 Dec.",
        '1202': "Glapiński (1 Dec): 'room for rate rises', limited; CPI peak in December; inflation 'not transitory but burdensome'.",
        '1206': "Hardt (3 Dec): at least +50bp; Glapiński (1 Dec): room for further, limited hikes.",
        '1207': "PAP consensus for 8 Dec: +50bp; FRAs price 50-125bp, analysts a 3.5% terminal rate at most; Glapiński's conference set for 9 Dec 15:00.",
        '1209': "MPC (8 Dec): +50bp to 1.75% as expected; decisions in coming months aim to bring CPI to target in the medium term, the scale of tightening data-dependent.",
        '1210': "Glapiński (9 Dec): the current pace is maintained if conditions are unchanged, CPI back in the band by Q4 2023, 2022 CPI ~5%; NBP bond purchases suspended (can restart); ING sees one or two more 50bp moves early in 2022.",
        '1213': "Glapiński (9 Dec): the tightening pace is maintained if conditions are unchanged; NBP purchases suspended; minutes of 3 Nov: hikes to curb entrenched inflation and expectations.",
        '1214': "Hardt (13 Dec): +50bp in January; Lon: the cycle should end early in 2022 if any hike is needed; Glapiński (9 Dec): the pace is maintained if conditions are unchanged.",
        '1216': "Ancyparowicz (15 Dec): no too-fast hikes, but +50bp possible if consumer credit keeps rising; Hardt: +50bp in January.",
        '1220': "Kochalski (17 Dec): further hike(s) likely, ~50bp, less frequent; Lon: better no more hikes; Citi now sees the reference rate at 4.25% at end-2022 after the URE tariffs.",
        '1221': "Hardt (20 Dec): +50bp in January very probable and not the last; Zubelewicz: +50bp is not large, finish by February; Millennium, Pekao and mBank lift terminal-rate forecasts to ~4.0-4.5%.",
        '1222': "PKO (21 Dec): FRAs price +50bp in January and February (2.75%) and ~3.50% by mid-2022, 75bp in January not excluded; Hardt: +50bp in January very probable.",
        '1227': "Glapiński (DGP, 23 Dec): further hikes may be needed to prevent entrenched inflation; the next decision meeting moved to 4 Jan (from 12 Jan); Kochalski would back a January hike.",
        '1228': "Kropiwnicki (27 Dec): higher credit costs risk stagflation; PZU: +50bp in January, the cycle may end at 3.5%; the next decision meeting is on 4 Jan.",
        '1229': "Lon (28 Dec): no 100bp+ hike, could back a slight one; Glapiński (23 Dec): further hikes may be needed; next decision 4 Jan.",
        '1230': "Gatnar (29 Dec): +50bp in January, 75bp possible if the NBP projection shows Q1 CPI above 10%; next decision 4 Jan."}

SHIELD = {'1130': "The government's anti-inflation shield (~PLN 10bn: fuel/energy excise and VAT cuts, a protective allowance; adopted 30 Nov) should cut CPI by 1-1.5pp temporarily in Q1 2022.",
          '1201': "The anti-inflation shield (adopted 30 Nov: VAT on heat 8%, excise cuts, a protective allowance) should cut CPI by 1-1.5pp temporarily in Q1 2022.",
          '1214': "The shield may be extended (Kościński, 10 Dec); it should cut CPI by 1-1.5pp temporarily in Q1 2022.",
          '1220': "URE approved 2022 tariffs far above expectations (17 Dec: household electricity bills +24%, gas +54%); Santander sees 2022 CPI ~8% (January 8.4%); the shield (VAT on energy 8% in Jan-Mar) offsets part.",
          '1227': "URE 2022 tariffs (electricity +24%, gas +54%) lift 2022 CPI forecasts to 8-10% at the peak (PKO 9-10%); 0% VAT on food from 1 Feb announced (PM, 23 Dec)."}


def cpi_txt(R):
    if ge(R, '1216'):
        s = "November CPI 7.8% (final, 15 Dec; flash 7.7%, +1.0% m/m), the highest since 2000"
    elif ge(R, '1201'):
        s = "November flash CPI 7.7% (30 Nov; 7.4% expected; +1.0% m/m), the highest since 2000"
    else:
        s = "October CPI 6.8% (final, 15 Nov); November flash due 30 Nov (7.3-7.4% expected)"
    return s + ("; core 4.7% in November (16 Dec)." if ge(R, '1217') else "; core 4.5% in October.")


RISK = {'1130': "After the 26 Nov Omicron rally the curve sits ~30bp below its mid-November highs; risks: November flash CPI (30 Nov, 7.3-7.4% expected), the December MoF plan, the 8 Dec MPC (50-75bp expected), the zloty near 4.69-4.72.",
        '1201': "CPI 7.7% beat expectations yet bonds rallied on global Omicron moves; risks: the 8 Dec MPC (50-75bp), Glapiński's rhetoric, US payrolls (3 Dec), the 9 Dec switch, thin liquidity.",
        '1202': "Glapiński's 'room for hikes' firmed the zloty while bonds sold off 10-20bp in poor liquidity; risks: the 8 Dec MPC, US payrolls (3 Dec), the 9 Dec switch.",
        '1203': "The curve is back above 3% and EUR/PLN below 4.60; risks: US payrolls (3 Dec), the 8 Dec MPC (+50bp consensus), the 9 Dec switch.",
        '1206': "Hardt wants at least +50bp; risks: the 8 Dec MPC, Glapiński's 9 Dec conference, the 9 Dec switch, Omicron.",
        '1207': "PAP consensus +50bp on 8 Dec with FRAs pricing 50-125bp; risks: the MPC statement, Glapiński (9 Dec 15:00), the 9 Dec switch, US CPI (10 Dec).",
        '1208': "Bonds rallied before the MPC as hike bets were trimmed; risks: the 8 Dec decision (+50bp consensus), Glapiński (9 Dec), the 9 Dec switch.",
        '1209': "The MPC hiked 50bp as expected and bonds rallied; risks: Glapiński's conference (9 Dec 15:00), the 9 Dec switch, US CPI (10 Dec), the FOMC (15 Dec).",
        '1210': "Glapiński keeps the pace and suspends NBP purchases; the switch raised net PLN 0.38bn; risks: US CPI (10 Dec), the FOMC (15 Dec), ECB/BoE (16 Dec), CPI final and core (15-16 Dec).",
        '1213': "Banks see higher yields with no NBP purchases and delayed EU funds; risks: the FOMC (15 Dec), ECB/BoE (16 Dec), CPI final and core (15-16 Dec), November wages (17 Dec).",
        '1214': "Hardt sees +50bp in January; risks: the October current account (14 Dec), the FOMC (15 Dec), ECB/BoE (16 Dec), CPI final (15 Dec) and core (16 Dec).",
        '1215': "The current-account deficit widened more than expected; risks: the FOMC (15 Dec evening), ECB/BoE (16 Dec), CPI final (15 Dec), core (16 Dec).",
        '1216': "CPI was revised up to 7.8% and the Fed doubled its taper; risks: ECB and BoE (16 Dec), core CPI (16 Dec), wages (17 Dec), URE tariff decisions.",
        '1217': "Core 4.7% as expected; ECB ends PEPP in March and the BoE hiked; risks: November wages (17 Dec), URE 2022 tariffs, the December data run (20-22 Dec).",
        '1220': "URE tariffs far above expectations and wages +9.8% lift hike forecasts (Citi: 4.25% by end-2022); risks: industry/PPI (20 Dec), retail and construction (21 Dec), year-end liquidity.",
        '1221': "Yields jumped 20-30bp on the URE tariffs and strong industry; terminal forecasts move to ~4.0-4.5%; risks: retail/construction (21 Dec), M3 and confidence (22 Dec), the CNB (22 Dec).",
        '1222': "The curve is at multi-year highs (2Y/5Y ~8-year); risks: the CNB (22 Dec), year-end liquidity, MPC comments before January.",
        '1223': "The CNB hiked 100bp; risks: thin year-end trading, MPC comments, January supply (plan due ~31 Dec).",
        '1227': "The belly made new highs (5Y above 3.8%); the next MPC moves to 4 Jan; risks: illiquid year-end trading, the January MoF plan, the 4 Jan MPC.",
        '1228': "Bonds hold at multi-year highs in post-holiday calm; risks: year-end liquidity, the January plan, the 4 Jan MPC (+50bp expected).",
        '1229': "The TBSP change (OK0722 out) takes effect after the 30 Dec session; risks: year-end liquidity, the January plan, the 4 Jan MPC.",
        '1230': "New multi-year highs across the curve (2Y >3.2%, 5Y >3.9%); risks: the 4 Jan MPC (+50bp, 75bp debated), the January plan and Q1 supply, the zloty below 4.60."}

PROJ = ("NBP November projection (3 Nov; unchanged rates at 0.50%): CPI 4.9% / 5.8% / 3.6% (2021-23; 50% bands 2022 5.1-6.5%, 2023 2.7-4.6%), GDP 5.3% / 4.9% / 4.9%;"
        " CPI peak ~7% in Q1 2022, back in the band in Q2 2023")

RAT = {'1130': "S&P A- stable (affirmed 1 Oct); Fitch A- stable (27 Aug); Moody's A2 stable (no update at its 29 Oct date); no review left in 2021.",
       '1221': "S&P A- stable; Fitch A- stable; Moody's A2 stable; 2022 review dates: Fitch 18 Feb, S&P 1 Apr.",
       '1223': "S&P A- stable; Fitch A- stable; Moody's A2 stable; 2022 review dates: Fitch 18 Feb, S&P 1 Apr, Moody's 29 Apr / 28 Oct."}


def fiscal_txt(R):
    s = "2021 budget amended (deficit cap PLN 40.5bn); central budget surplus PLN 51.9bn after October (26 Nov)"
    s += latest({'1210': "; Czernicki (9 Dec): 2021 GG deficit below 4% of GDP", '1215': "; Kościński (14 Dec): 2021 budget deficit ~PLN 20bn; Czernicki: GG deficit <4% of GDP",
                 '1229': "; Skuza (28 Dec): 2021 deficit ~PLN 20-odd bn vs 40.5bn planned"}, R) or ""
    s += "; 2022 budget bill: deficit PLN 30.9bn" if not ge(R, '1220') else "; Sejm passed the 2022 budget (17 Dec: deficit PLN 29.9bn, CPI 3.3%)"
    s += latest({'1213': "; public debt PLN 1,160.7bn (PDP) / 1,418.8bn (EDP) at end-Q3", '1214': "; Skuza: GG debt ~56% of GDP"}, R) or ""
    return s + "."


def frisk_txt(R):
    s = "2021 borrowing needs fully financed (MoF, 5 Nov); prefinancing of 2022 under way; "
    s += latest({'1130': "budget accounts PLN 158.0bn at end-October", '1201': "budget accounts ~PLN 150bn, 2022 prefinancing ~9% (MoF, 30 Nov)",
                 '1207': "budget accounts PLN 154.4bn at end-November (MoF, 6 Dec); domestic marketable debt PLN 753.9bn",
                 '1216': "budget accounts PLN 154.4bn at end-November; FX accounts EUR 5.59bn"}, R)
    s += "; NBP asset purchases " + ("suspended (Glapiński, 9 Dec; can restart)" if ge(R, '1210') else "only 'when market conditions require' from December (NBP, 29 Nov; PLN 144bn bought since March 2020)")
    s += "; non-residents cut SPW by PLN 3.6bn in October to 125.6bn (15.5%)" if ge(R, '1203') else ""
    s += (SW_TXT.replace(" 9 Dec switch", "; 9 Dec switch").rstrip('.') if ge(R, '1210') else "") + ". " + latest(RAT, R)
    return s


def base_txt(R):
    pol = ("The NBP hiked 50bp to 1.75% on 8 Dec (after +40bp in October and +75bp in November)" if ge(R, '1209')
           else "The NBP reference rate is 1.25% after hikes of 40bp (6 Oct) and 75bp (3 Nov); the next decision is on 8 Dec")
    c = "; CPI " + ("7.8% in November" if ge(R, '1216') else ("7.7% in November (flash)" if ge(R, '1201') else "6.8% in October")) + "; Q3 GDP " + ("5.3% y/y" if ge(R, '1201') else "5.1% y/y (flash)")
    return pol + c + ". Ratings: S&P A- stable, Fitch A- stable, Moody's A2 stable. "


# ---------------------------------------------------------------- calendar
PLAN_Q4 = "MoF Q4 plan (30 Sep): no sale auctions in Q4 - switch auctions only (4 Nov, 25 Nov, 9 Dec; 7 Oct cancelled); no T-bills."
PLAN_DEC = ("MoF December plan (30 Nov): no sale auctions and no T-bills; one switch on 9 Dec selling OK0724, PS1026, WZ1126, WZ1131 and DS0432 and buying back"
            " PS0422, OK0722, WS0922 and WZ1122.")


def plan_txt(R):
    s = PLAN_DEC if ge(R, '1201') else PLAN_Q4 + " November switches: 4 Nov PLN 2.05bn sold vs 1.95bn bought back; 25 Nov 2.08bn vs 1.90bn. The December plan is due ~30 Nov."
    if R in ('2021-12-08', '2021-12-09'):
        s += " Switch offer (7 Dec): lines as planned."
    if ge(R, '1209'):
        s += " OT0724 (PLN 3.0bn) issued to the Reprivatisation Fund outside auctions (8 Dec; fungible with OK0724)."
    if ge(R, '1210'):
        s += SW_TXT
    if ge(R, '1223'):
        s += " OJ0724 (PLN 2.1bn) issued to ARP outside auctions (22 Dec; into OK0724 on 30 Dec)."
    s += latest({'1130': " BGK: 29 Nov FPC tender cancelled; FPC0733 PLN 450m sold outside auctions (26 Nov); NBP last bought FPC0328 on 17 Nov.",
                 '1201': " BGK December calendar (30 Nov): an optional FPC tender on 15 Dec.",
                 '1214': " BGK cancelled the optional 15 Dec FPC tender (13 Dec); FPC Fund debt ~PLN 133bn."}, R)
    if ge(R, '1229'):
        s += " GPWB TBSP change effective after the 30 Dec session (28 Dec): OK0722 leaves (15 bonds), PS1026 +2.38m units, WS0922 -1.07m."
    if ge(R, '1230'):
        s += " No January plan by the info cut-off."
    return s


def timing_txt(R):
    s = ("From August 2021 MoF has held only switch auctions (no sales), so supply pressure comes from the switch net amounts and 2022 prefinancing, not from weekly sales. ")
    if not ge(R, '1210'):
        s += "Remaining December operation: the 9 Dec switch. "
    else:
        s += f"December supply is done (9 Dec switch net +{(sold-bb)/1000:.2f}bn); the January plan and Q1 2022 plan are due at the end of December. "
    s += ("Next MPC: 8 Dec (one-day meeting; +50bp consensus)." if not ge(R, '1209') else
          ("Next MPC: 4 Jan 2022 (moved from 12 Jan; +50bp expected)." if ge(R, '1227') else "Next MPC: January 2022 (+50bp widely expected)."))
    return s


def events(R):
    ev = [A('2021-11-30', 'Data', 'GUS November flash CPI; Q3 GDP structure', '7.3-7.4% expected.', 'GUS calendar'),
          A('2021-11-30', 'Index', 'TBSP.Index periodic change (effective after the session)', 'No entries or exits; 16 bonds.', 'GPW Benchmark, 26 Nov'),
          A('2021-12-01', 'Data', 'Manufacturing PMI (November)', '', 'IHS Markit'),
          A('2021-12-03', 'Data', 'US payrolls (November)', '', 'BLS'),
          A('2021-12-08', 'MPC', 'MPC decision (one-day meeting)', '+50bp consensus (PAP).' if ge(R, '1207') else '50-75bp expected.', 'NBP 2021 schedule'),
          A('2021-12-09', 'MPC', 'Glapiński press conference', '15:00.', 'NBP, 6 Dec') if ge(R, '1207') else None,
          A('2021-12-09', 'Auction', 'MoF switch auction', 'Sells OK0724, PS1026, WZ1126, WZ1131, DS0432; buys back PS0422, OK0722, WS0922, WZ1122.' if ge(R, '1201') else 'Lines in the December plan.',
            'MoF offer, 7 Dec' if ge(R, '1208') else ('MoF December plan, 30 Nov' if ge(R, '1201') else 'MoF Q4 plan, 30 Sep')),
          A('2021-12-10', 'Data', 'US CPI (November)', '6.8% expected.', 'BLS'),
          A('2021-12-14', 'Data', 'NBP current account (October)', '', 'NBP calendar'),
          A('2021-12-14', 'CB', 'MNB decision', '', 'MNB calendar'),
          A('2021-12-15', 'Data', 'GUS final November CPI', '', 'GUS calendar'),
          A('2021-12-15', 'Auction', 'BGK optional FPC tender', 'Optional.', 'BGK, 30 Nov') if ge(R, '1201') and not ge(R, '1214') else None,
          A('2021-12-15', 'CB', 'FOMC decision (14-15 Dec)', 'A faster taper expected.', 'Fed calendar'),
          A('2021-12-16', 'Data', 'NBP core inflation (November)', '4.7% expected.' if ge(R, '1214') else '', 'NBP calendar'),
          A('2021-12-16', 'CB', 'ECB and BoE decisions', 'ECB: PEPP end and APP path.', 'ECB/BoE calendars'),
          A('2021-12-17', 'Data', 'GUS November wages and employment', '8.9-9.0% expected.' if ge(R, '1214') else '', 'GUS calendar'),
          A('2021-12-20', 'Data', 'GUS November industry and PPI', '', 'GUS calendar'),
          A('2021-12-21', 'Data', 'GUS November retail sales and construction', '', 'GUS calendar'),
          A('2021-12-22', 'CB', 'CNB decision', '', 'CNB calendar'),
          A('2021-12-30', 'Index', 'TBSP.Index periodic change (effective after the session)', 'OK0722 leaves; 15 bonds.' if ge(R, '1229') else 'Maturity-window changes.',
            'GPW Benchmark' + (', 28 Dec' if ge(R, '1229') else ' rules')),
          A('2022-01-04', 'MPC', 'MPC decision', 'Moved from 12 Jan; +50bp expected.', 'NBP, 23 Dec') if ge(R, '1227') else None,
          A('2022-01-25', 'Cash flow', 'WZ Jan/Jul coupon reset (WZ0124, WZ0126)', 'WIBOR 6M-based; notice ~20 Jan.', 'bond terms')]
    return sorted([e for e in ev if e], key=lambda e: (e['date'], e['type']))


# ---------------------------------------------------------------- core (central banks, CPI)
def core_policy(R, x, L):
    hk = f"FRAs ~{abs(x)}bp of {'cuts' if x > 0 else 'hikes'} within 12M ({L} close)" if abs(x) >= 5 else f"FRAs: no net move within 12M ({L} close)"
    P = dict(bank="NBP", rate=1.75 if ge(R, '1209') else 1.25, rate_disp="1.75" if ge(R, '1209') else "1.25",
             last="hiked 8 Dec 2021 (+50bp to 1.75%)" if ge(R, '1209') else "hiked 3 Nov 2021 (+75bp to 1.25%)",
             next=("4 Jan 2022" if ge(R, '1227') else "Jan 2022") if ge(R, '1209') else "8 Dec 2021",
             stance=latest({'1130': "Hiking; December move debated (Lon: hold)", '1202': "Hiking; 'room for rate rises' (Glapiński)",
                            '1209': "Hiking; further, data-dependent tightening", '1210': "Hiking; pace kept, purchases suspended",
                            '1220': "Hiking; terminal forecasts up after the URE tariffs"}, R), tone="avoid", pricing=hk)
    E = dict(bank="ECB depo", rate=-0.5, rate_disp="-0.50",
             last="16 Dec 2021: held; PEPP ends March 2022, APP EUR40/30/20bn" if ge(R, '1217') else "held 28 Oct 2021 (PEPP to at least March 2022)",
             next="3 Feb 2022" if ge(R, '1217') else "16 Dec 2021",
             stance="On hold; a 2022 hike 'very unlikely' (Lagarde)" if ge(R, '1206') else "On hold; PEPP decision on 16 Dec", tone="wait",
             pricing=latest({'1130': "no 2022 hike priced after Omicron (29 Nov)", '1207': "at most one 2022 hike priced (Pantheon, 6 Dec)",
                             '1217': "no quantified pricing found; APP through 2022"}, R))
    U = dict(bank="Fed", rate=0.125, rate_disp="0-0.25",
             last="15 Dec 2021: held; taper doubled to $30bn/month, dots: three 2022 hikes" if ge(R, '1216') else "held 3 Nov 2021; taper started",
             next="25-26 Jan 2022" if ge(R, '1216') else "14-15 Dec 2021",
             stance="On hold; purchases end in March, hikes from 2022" if ge(R, '1216') else "On hold; a faster taper expected", tone="wait",
             pricing=latest({'1130': "under two 2022 hikes (CIBC, 29 Nov)", '1202': "just over two 2022 hikes (USD OIS, 1 Dec)", '1214': "2.6 hikes in 2022 (Goldman, 13 Dec)",
                             '1216': "May fully priced, ~50% for March (15 Dec)", '1230': "March lift-off possible (29 Dec)"}, R))
    K = dict(bank="BoE", rate=0.25 if ge(R, '1217') else 0.1, rate_disp="0.25" if ge(R, '1217') else "0.10",
             last="hiked 16 Dec 2021 (+15bp to 0.25%, 8-1)" if ge(R, '1217') else "held 4 Nov 2021 (7-2)", next="3 Feb 2022" if ge(R, '1217') else "16 Dec 2021",
             stance="Hiking; 'modest tightening' likely needed" if ge(R, '1217') else "On hold; Omicron delays a hike", tone="avoid" if ge(R, '1217') else "wait",
             pricing=latest({'1130': "February fully priced, December doubtful (29 Nov)", '1203': "33% for December, 90% for February (2 Dec)",
                             '1210': "0% for December after Plan B (9 Dec)", '1213': "~10% for December (11 Dec)", '1217': "no quantified pricing found",
                             '1230': "up to four 2022 hikes (TE, 29 Dec)"}, R))
    Z = dict(bank="CNB", rate=3.75 if ge(R, '1223') else 2.75, rate_disp="3.75" if ge(R, '1223') else "2.75",
             last="hiked 22 Dec 2021 (+100bp to 3.75%)" if ge(R, '1223') else "hiked 3 Nov 2021 (+125bp to 2.75%)", next="Feb 2022" if ge(R, '1223') else "22 Dec 2021",
             stance="Hiking", tone="avoid", pricing="no pricing found")
    H = dict(bank="MNB", rate=2.4 if ge(R, '1215') else 2.1, rate_disp="2.40" if ge(R, '1215') else "2.10",
             last="hiked 14 Dec 2021 (+30bp; 1W deposit rate set weekly above it)" if ge(R, '1215') else "hiked 16 Nov 2021 (+30bp; 1W deposit rate set weekly above it)",
             next="Jan 2022" if ge(R, '1215') else "14 Dec 2021", stance="Hiking monthly; 1W deposit rate raised weekly", tone="avoid",
             pricing=latest({'1130': "1W deposit 2.90% (25 Nov tender)", '1203': "1W deposit 3.10% (2 Dec)", '1210': "1W deposit 3.30% (9 Dec)",
                             '1217': "1W deposit 3.60% (16 Dec)", '1227': "1W deposit 3.80% (23 Dec)"}, R))
    O = dict(bank="BNR", rate=1.75, rate_disp="1.75", last="hiked 9 Nov 2021 (+25bp to 1.75%)", next="Jan 2022", stance="Hiking", tone="avoid", pricing="not found")
    return {"Poland": P, "Euro area": E, "United States": U, "United Kingdom": K, "Czechia": Z, "Hungary": H, "Romania": O}


def core_cpi(R):
    return {"Poland": dict(v=7.8, m="Nov") if ge(R, '1216') else (dict(v=7.7, m="Nov flash") if ge(R, '1201') else dict(v=6.8, m="Oct")),
            "Euro area": dict(v=4.9, m="Nov" + ("" if ge(R, '1220') else " flash") + " (core 2.6)") if ge(R, '1201') else dict(v=4.1, m="Oct (core 2.0)"),
            "United States": dict(v=6.8, m="Nov (core 4.9)") if ge(R, '1213') else dict(v=6.2, m="Oct (core 4.6)"),
            "United Kingdom": dict(v=5.1, m="Nov") if ge(R, '1216') else dict(v=4.2, m="Oct (core 3.4)"),
            "Czechia": dict(v=6.0, m="Nov") if ge(R, '1213') else dict(v=5.8, m="Oct"),
            "Hungary": dict(v=7.4, m="Nov (core 5.3)") if ge(R, '1209') else dict(v=6.5, m="Oct (core 4.7)"),
            "Romania": dict(v=7.8, m="Nov") if ge(R, '1214') else dict(v=7.04, m="Oct (first print)")}


def cp_note(R):
    return ("Real rate = policy rate − latest CPI. Fed rate = midpoint of the range. Sources: NBP/MPC, ECB, Fed, BoE, CNB, MNB, NBR press releases; CPI releases of GUS, Eurostat, BLS, ONS, CZSO, KSH, INS"
            " published by the info cut-off (latest decisions: NBP " + ("8 Dec" if ge(R, '1209') else "3 Nov") + ", ECB " + ("16 Dec" if ge(R, '1217') else "28 Oct")
            + ", Fed " + ("15 Dec" if ge(R, '1216') else "3 Nov") + ", BoE " + ("16 Dec" if ge(R, '1217') else "4 Nov") + ", CNB " + ("22 Dec" if ge(R, '1223') else "3 Nov")
            + ", MNB " + ("14 Dec" if ge(R, '1215') else "16 Nov") + ", NBR 9 Nov). Market pricing is quoted with its own date; numeric Fed/ECB/BoE probabilities were scarce in dated 2021 sources.")


# ---------------------------------------------------------------- quasi
QL = ("BGK bonds for the COVID-19 Response Fund (FPC) and PFR bonds carry an explicit State Treasury guarantee; the NBP bought PLN 42.1bn of BGK and 19.8bn of PFR bonds under its"
      " asset-purchase programme. Prices are thin Catalyst closes, many lines go weeks without a trade and PFR lines almost never trade, so levels are indicative.")
TK0 = ["<b>FPC fixed lines trade ~{lo}-{hi}bp over the POLGB curve</b> (average {avg}bp); widest ASW {widest} at {widest_asw}bp. Same State Treasury guarantee as POLGBs.",
       "<b>Best pickup: {best}</b> ({best_sp}bp vs POLGB). For buy-and-hold books the guarantee makes the pickup attractive; liquidity is the cost.",
       None,
       "<b>Use primary offers, not Catalyst:</b> trades are small retail lots and some lines go weeks without a print."]
SUP = {'1130': "<b>Supply:</b> BGK cancelled its 29 Nov FPC tender and sold PLN 450m of FPC0733 outside auctions (26 Nov); 2021 FPC sales ~PLN 33.5bn. NBP purchases of guaranteed bonds have stopped (last: FPC0328, 17 Nov).",
       '1201': "<b>Supply:</b> BGK's December calendar has only an optional FPC tender on 15 Dec; NBP buys guaranteed bonds only if market conditions require (29 Nov).",
       '1210': "<b>Supply:</b> an optional BGK FPC tender on 15 Dec; NBP bond purchases suspended (Glapiński, 9 Dec): a key buyer of FPC/PFR paper is gone.",
       '1214': "<b>Supply:</b> BGK cancelled the optional 15 Dec FPC tender (13 Dec): no FPC supply until 2022; NBP purchases suspended (9 Dec)."}

# ---------------------------------------------------------------- audit (full list for the seed; updated by day)
AUDIT_EXTRA = ["NBP rates, MPC comments", "NBP asset purchases", "CPI, core CPI, GDP, NBP projection", "MoF supply plan & financing", "Ratings", "Bank views",
               "Central banks (ECB, Fed, BoE, CNB, MNB, NBR), peer CPI"]


def audit_updates(R):
    W = win(R); last = W.split('-')[-1]
    au = {"MoF auctions & switch results": dict(as_of=("9 Dec 2021 switch" if ge(R, '1210') else "25 Nov 2021 switch"), published="auction days (9 Dec: ISBnews 13:17)" if ge(R, '1210') else "auction days",
                                                source="MoF wholesale-bond database (2021 master); MoF/PAP/ISBnews communiques",
                                                note="Only switch auctions since August 2021 (no sales)." + latest({'1209': " The non-market issue to the Reprivatisation Fund (OT0724, 8 Dec) stays in the file but is not an auction.",
                                                                                         '1223': " Non-market issues to state funds (OT0724 8 Dec, OJ0724 22 Dec) stay in the file but are not auctions."}, R).__str__().replace('None', '')
                                                     + " MoF offers are used only from their first dated mention."),
          "Index portfolios": dict(as_of="30 Nov 2021 change (holdings 25 Nov)" if ge(R, '1201') else "29 Oct 2021 change",
                                   published="26 Nov 2021 (PDF 17:39)" if ge(R, '1201') else "27 Oct 2021", source="GPW Benchmark 'TBSP.Index (Komunikat)'",
                                   note=("TBSP.Index only (no GPWB 1-3Y/1-4Y sub-indices in 2021): the 1-3Y/1-4Y buckets are rule-based replicas. 30 Nov change: no entries or exits, 16 bonds."
                                         + (" The 30 Dec change (28 Dec: OK0722 leaves) is quoted in text only." if ge(R, '1229') else ""))),
          "WZ coupons": dict(as_of="May/Nov lines 2.02% from 25 Nov 2021; Jan/Jul lines (WZ0124, WZ0126) 0.25% from 25 Jul 2021", published="22 Nov 2021 (gov.pl page date)",
                             source="MoF rate notices (WIBOR 6M 2.01/2.02/2.04)", note="No reset in December; next reset of the Jan/Jul lines 25 Jan 2022."),
          "NBP rates, MPC comments": dict(as_of=("8 Dec 2021 decision (+50bp)" if ge(R, '1209') else "3 Nov 2021 decision (+75bp)") + f"; comments to {W}", published=f"<= {last}",
                                          source="NBP/MPC; PAP Biznes, ISBnews, press interviews (first dated mention)", note=""),
          "NBP asset purchases": dict(as_of="9 Dec 2021 (suspended)" if ge(R, '1210') else "29 Nov 2021 communique", published="9 Dec 2021 (Glapiński)" if ge(R, '1210') else "29 Nov 2021 15:38 (PAP)",
                                      source="NBP; PAP Biznes", note="Last purchase 17 Nov 2021 (PLN 366.5m: PS1026, FPC0328); PLN 144bn bought since March 2020."),
          "CPI, core CPI, GDP, NBP projection": dict(as_of=("Nov CPI final" if ge(R, '1216') else ("Nov CPI flash" if ge(R, '1201') else "Oct CPI final"))
                                                     + ("; core Nov" if ge(R, '1217') else "; core Oct") + ("; Q3 GDP (2nd estimate)" if ge(R, '1201') else "; Q3 GDP flash") + "; NBP November projection",
                                                     published="3 Nov (projection)" + (", 30 Nov (flash CPI, GDP)" if ge(R, '1201') else ", 12 Nov (GDP flash), 15-16 Nov (CPI, core)")
                                                     + (", 15 Dec (final CPI)" if ge(R, '1216') else "") + (", 16 Dec (core)" if ge(R, '1217') else ""), source="GUS, NBP", note=""),
          "MoF supply plan & financing": dict(as_of="December 2021 plan" if ge(R, '1201') else "Q4 2021 plan", published="30 Nov 2021 (PAP 15:03)" if ge(R, '1201') else "30 Sep 2021",
                                              source="MoF; PAP Biznes; ISBnews", note="Budget accounts and financing status from the MoF monthly 'Informacja' (" + ("5 Nov, 6 Dec" if ge(R, '1207') else "5 Nov") + ")."),
          "Ratings": dict(as_of=f"to {W}", published="agency releases", source="S&P, Fitch, Moody's; MoF; PAP", note=latest(RAT, R)),
          "Bank views": dict(as_of=f"to {W}", published=f"<= {last}", source="Santander, PKO, ING, Pekao, mBank, Millennium, Citi, BOS, PZU; via PAP Biznes and ISBnews",
                             note="Only commentary published by the info cut-off."),
          "Central banks (ECB, Fed, BoE, CNB, MNB, NBR), peer CPI": dict(as_of=f"decisions and prints published by {last}", published="release dates",
                                                                         source="ECB, Fed, BoE, CNB, MNB, NBR; Eurostat, BLS, ONS, CZSO, KSH, INS; pricing via Trading Economics, Pound Sterling Live, Reuters, bank research",
                                                                         note="Market pricing quoted with its own date; no CME FedWatch quotes were found for this period.")}
    return au


def nfa(R):
    W = win(R)
    return dict(input=f"New facts {W} {'2021'}", as_of=W, published=W,
                source="PAP Biznes (strefainwestorow.pl), ISBnews (inwestycje.pl), MoF, NBP, GUS, BGK, GPW Benchmark, Eurostat, BLS, ONS, CZSO, KSH, Trading Economics, Pound Sterling Live, central banks, rating agencies, bank research",
                note="Facts placed in the window they were first published; ISBnews/PAP item times are upper bounds.")


OUT, BASE = {}, None
for R in DAYS:
    C = CAL[R]['C']; w = FX[C]['wibor']; v = CV[R]; fra = v['fra']; L = lab(C)
    carried = all(x is None for x in v['irs'].values())
    if carried:
        fra = CV['2021-12-23']['fra']
    x = round((w['3m'] - fra['9x12']) * 100 / 5) * 5
    pr = f"roughly {abs(x)}bp of NBP {'cuts' if x > 0 else 'hikes'}" if abs(x) >= 5 else "no net NBP move"
    fra_lab = "22 Dec close (carried: no table for " + L + ")" if carried else L + " close"
    fra_s = (f"FRAs at the {fra_lab} (1x4 {fra['1x4']:.2f}, 3x6 {fra['3x6']:.2f}, 6x9 {fra['6x9']:.2f}, 9x12 {fra['9x12']:.2f} vs WIBOR 3M {w['3m']:.2f}) price {pr} within 12 months.")
    pol = nbp(R)
    V = ["The MPC hiked 50bp to 1.75% on 8 Dec (lombard 2.25%, deposit 1.25%); the statement ties further, data-dependent moves to bringing CPI to target in the medium term."
         if ge(R, '1209') else "The MPC hiked 75bp to 1.25% on 3 Nov (after +40bp on 6 Oct); Glapiński (3 Nov): 'everything necessary' to bring CPI to target within two years, CPI peak ~7% or more in January."]
    V.append(latest(MPCV, R)); V.append(cpi_txt(R)); V.append(latest(SHIELD, R))
    policy = dict(nbp_reference=pol['nbp_reference'], next_mpc_label=("MPC next: 4 Jan" if ge(R, '1227') else "MPC next: January") if ge(R, '1209') else "MPC next: 8 Dec",
                  pricing_text=fra_s + " " + " ".join(V), risk_text=RISK.get(R[5:7] + R[8:]) or latest(RISK, R))
    cpi = dict(v=7.8, m="Nov (GUS final, 15 Dec; flash 7.7%)") if ge(R, '1216') else (dict(v=7.7, m="Nov flash (GUS, 30 Nov; 7.4% expected)") if ge(R, '1201') else dict(v=6.8, m="Oct (GUS final, 15 Nov)"))
    cpi['m'] += "; core 4.7%" if ge(R, '1217') else "; core 4.5% (Oct)"
    proj = PROJ + ("; Q3 GDP 5.3% y/y (second estimate, 30 Nov; investment 9.3%)" if ge(R, '1201') else "; Q3 GDP flash 5.1% y/y (12 Nov)") + "."
    d = k(R)[2:] if False else None
    macro = dict(cpi=cpi, projection_text=proj, fiscal_text=fiscal_txt(R), fiscal_risk_text=frisk_txt(R),
                 backdrop_text=base_txt(R) + PL[R] + " Abroad: " + strip(AB[R]))
    calendar = dict(plan_text=plan_txt(R), timing_text=timing_txt(R), events=events(R))
    cp = core_policy(R, x, L); cc = core_cpi(R)
    good = v.get('cds5y') and v.get('pl_bund_10y')
    spr = (f" Poland's 5Y CDS was {v['cds5y']}bp and the 10Y spread to Bunds {v['pl_bund_10y']}bp (Santander daily, {L} close)." if good else "")
    regime = (f"Regime: Omicron and a hawkish turn abroad; the NBP {'hiked to 1.75% on 8 Dec' if ge(R, '1209') else 'is at 1.25% (decision 8 Dec)'} while FRAs price {pr}; "
              f"the ECB is at -0.50% ({'PEPP ends in March' if ge(R, '1217') else 'PEPP decision 16 Dec'}), the Fed at 0-0.25% ({'taper doubled on 15 Dec' if ge(R, '1216') else 'faster taper debated'}), "
              f"the BoE at {'0.25% after a 16 Dec hike' if ge(R, '1217') else '0.10%'}, the CNB at {'3.75%' if ge(R, '1223') else '2.75%'} and the MNB at {'2.40%' if ge(R, '1215') else '2.10%'}.")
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
(SP / 'dec').mkdir(parents=True, exist_ok=True)
json.dump(OUT, open(SP / 'dec/facts_days.json', 'w'), indent=1, ensure_ascii=False)
json.dump(dict(facts=BASE, quasi=dict(lede=QL, takeaways_html=[t for t in [TK0[0], TK0[1], SUP['1130'], TK0[3]]],
                                      sources="Catalyst daily statistics (GPW); BGK and PFR issue terms (2021 master quasi_master.json)"),
               audit_extra=AUDIT_EXTRA), open(SP / 'dec/seed_base.json', 'w'), indent=1, ensure_ascii=False)
print('ok', len(OUT), 'days; switch', round(sold, 1), round(bb, 1))
