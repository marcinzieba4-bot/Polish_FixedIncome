"""Per-day point-in-time narrative for the 30 Sep (entry seed) and 1-29 Oct 2021 reports -> research/facts_days.json
(merged into the day specs by build_specs_oct21.py; '_seed' = the seed spec's base block).

Every statement sits in the window in which it was first published (research/facts_poland_1/2.json, facts_global_1/2.json,
baseline_2021-09-29.json and their notes). Key placements:
  Q4 plan / October supply plan: 30 Sep (R 1 Oct). September flash CPI 5.8%: 1 Oct 10:00 (R 4 Oct).
  7 Oct switch offer: 5 Oct 15:05 (R 6 Oct); cancellation first dated 7 Oct 08:08 (R 8 Oct).
  MPC hike to 0.50%: 6 Oct 15:26 (R 7 Oct); Glapinski conference 7 Oct 15:00 (R 8 Oct); TK ruling 7 Oct 17:15 (R 8 Oct).
  NBP outright purchase 13 Oct 15:35 (R 14 Oct). Final CPI 5.9% 15 Oct (R 18 Oct); core 4.2% 18 Oct (R 19 Oct).
  21 Oct switch offer 19 Oct 15:01 (R 20 Oct), results 21 Oct (R 22 Oct). TBSP 29 Oct change communique 27 Oct 17:27 (R 28 Oct).
  ECB 28 Oct (R 29 Oct). October flash CPI (29 Oct), Moody's (29 Oct), November plan (29 Oct): outside the month.
"""
import copy
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
M = HERE.parent
REPO = M.parents[3]
RS = M / 'research'
sys.path.insert(0, str(REPO / 'src'))
from seed_snapshot import DEFAULT_AUDIT  # noqa: E402

J = lambda f: json.load(open(RS / f))
P1, P2, G1, G2 = J('facts_poland_1.json'), J('facts_poland_2.json'), J('facts_global_1.json'), J('facts_global_2.json')
BASE = J('facts_draft_2021-09-30.json')
DT = J('santander_daily_tables.json')
MASTER = REPO / 'data/snapshots/_inputs/2021-master'
CAL = [r for r in json.load(open(MASTER / 'calendar_2021.json'))['reports'] if '2021-09-30' <= r['R'] <= '2021-10-29']
DAYS = [r['R'] for r in CAL]
CUT = {r['R']: r['C'] for r in CAL}
MON = {'09': 'Sep', '10': 'Oct'}
lab = lambda d: f"{int(d[8:])} {MON[d[5:7]]}"
WIN = {r['R']: (lab(r['window_from']) if r['window_from'] == r['window_to'] else
                f"{int(r['window_from'][8:])}-{lab(r['window_to'])}" if r['window_from'][5:7] == r['window_to'][5:7]
                else f"{lab(r['window_from'])}-{lab(r['window_to'])}") for r in CAL}
ge = lambda R, d: R >= d


def latest(dct, R):
    k = max([kk for kk in dct if R >= kk], default=None)
    return dct[k] if k else None


DIG = {k: v.replace('Erste/Goldman', 'Erste Group/Goldman') for k, v in {**P1['digest'], **P2['digest']}.items()}
AB = {**G1['digest'], **G2['digest']}
GLOB = {**G1['glob'], **G2['glob']}
strip = lambda s: s.split(': ', 1)[1] if ': ' in s[:20] else s
A = lambda dt_, ty, ti, no='', sd='': dict(date=dt_, type=ty, title=ti, note=no, source_date=sd)

# ------------------------------------------------------------------ MoF operations after the seed (master rows; same-day release, PAP-dated)
OPS = json.load(open(MASTER / 'mof_operations_master.json'))
OPS = OPS if isinstance(OPS, list) else OPS.get('operations', OPS.get('rows'))
KEYS = ('date', 'settle', 'type', 'op', 'lines')
NEWOPS = [{k: o[k] for k in KEYS if k in o} for o in OPS if '2021-09-29' < o['date'] <= '2021-10-28']
for o in NEWOPS:
    o['lines'] = [{k: l.get(k) for k in ('series', 'sold', 'demand', 'avg_yld', 'price')} for l in o['lines']]
# first dated mention: 1 Oct OB (PAP 1 Oct, R 4 Oct), 21 Oct switch (ISBnews 21 Oct 12:13, R 22 Oct), 26 Oct OB (PAP 26 Oct, R 27 Oct)


def ops_add(R):
    return [o for o in NEWOPS if o['date'] <= CUT[R]]


# ------------------------------------------------------------------ texts
MPC_STATE = {
    '2021-09-30': "The MPC held at 0.10% on 8 Sep (statement unchanged; FX intervention not excluded). Glapiński (9-10 Sep): no reason to hike now, a November start 'cannot be excluded' with the new projection. Hardt, Gatnar and Kropiwnicki back a 15bp signal hike; Zubelewicz, Łon, Żyżyński, Ancyparowicz: wait.",
    '2021-10-01': "The MPC held at 0.10% on 8 Sep. The September minutes (30 Sep) show rejected motions for a 2.00% reference rate and for +15bp; the majority would adjust policy once pandemic uncertainty eases and forecasts show CPI above target - the November projection is the marker.",
    '2021-10-04': "The MPC held at 0.10% on 8 Sep; the minutes (30 Sep) show rejected +15bp and 2.00% motions. Hardt (1 Oct): time for a signalling 15bp hike is running out. PKO: the market prices a ~0.5% reference rate at year-end.",
    '2021-10-05': "The MPC decides on 6 Oct (Glapiński's conference 7 Oct 15:00); Santander and PAP expect a hold with an unchanged tone, Pekao sees a 40bp start in November or even October; Ancyparowicz (4 Oct): a slow return to normality.",
    '2021-10-06': "The MPC decides on 6 Oct. Glapiński (5 Oct): 'the need to raise rates is approaching'; decisive withdrawal of accommodation if a wage-price spiral looms in 2-5 quarters; asset purchases near zero are an equivalent of tightening. Most economists still expect a hold tomorrow.",
    '2021-10-07': "The MPC surprised on 6 Oct: reference rate +40bp to 0.50% (lombard 1.00%, deposit 0.00%, rediscount 0.51%, from 7 Oct) and the reserve ratio raised to 2.0% from 0.5%; the statement gives no guidance on further steps. No economist expected a move; banks are split between a cycle (mBank, Credit Agricole) and a one-off (Pekao).",
    '2021-10-08': "The MPC hiked 40bp to 0.50% on 6 Oct (reserve ratio 2.0%). Glapiński (7 Oct): the surprise was intended; deliberately no signal whether one-off or a cycle; the MPC will watch the effects for longer; CPI ~6% to year-end; FX intervention possible; asset purchases dormant, the 13 Oct outright likely to go ahead.",
    '2021-10-11': "The MPC hiked 40bp to 0.50% on 6 Oct; Glapiński (7 Oct) gave no signal on a cycle. Gatnar (8 Oct): CPI 6% in October, not back in the band within four quarters, the hike starts normalisation. Goldman: 1.50% by mid-2022.",
    '2021-10-12': "The MPC hiked 40bp to 0.50% on 6 Oct. Kropiwnicki (11 Oct): the decision was unanimous, 40bp chosen to damp expectations of more, hopes for stable rates to January; Łon: possibly one-off; Hardt: the reference rate should return to 1.5%; Gatnar: a November hike if the projection shows CPI above 3.5%. The 2.0% reserve ratio applies from 30 Nov.",
    '2021-10-13': "The MPC hiked 40bp to 0.50% on 6 Oct; the NBP called an extra non-decision MPC meeting for 19 Oct (minutes of 6 Oct on 21 Oct), read as raising November odds. Kropiwnicki: stability to January; Hardt: 1.5% target; Gatnar: November if the projection shows CPI >3.5%.",
    '2021-10-14': "The MPC hiked 40bp to 0.50% on 6 Oct. Glapiński (12 Oct): the hike is meant to prevent second-round effects. The NBP bought PLN 578m in its 13 Oct outright operation (DS1023, PS1026, DS1030, FPC0328; up to 1bn offered).",
    '2021-10-15': "The MPC hiked 40bp to 0.50% on 6 Oct. Ancyparowicz (14 Oct): not automatically a cycle, hopes for no move before February; Kropiwnicki: stability to January; Hardt and Gatnar lean to more. NBP outright 13 Oct: PLN 578m.",
    '2021-10-18': "The MPC hiked 40bp to 0.50% on 6 Oct; the market prices a November hike (PAP/ING, 15 Oct) while banks are split (Santander: November; Bank Pocztowy: January). Members: Hardt, Gatnar lean to more; Kropiwnicki, Ancyparowicz to a pause.",
    '2021-10-19': "The MPC hiked 40bp to 0.50% on 6 Oct. Zubelewicz (18 Oct): a 2.0% reference rate would not be too high, the reserve ratio should exceed 2%; Ancyparowicz and Kropiwnicki lean to a pause; the market prices a November hike.",
    '2021-10-20': "The MPC hiked 40bp to 0.50% on 6 Oct; non-decision meeting on 19 Oct, the NBP ended its bill-discount credit. Ancyparowicz (19 Oct): a very cautious return to pre-pandemic rates is inevitable; Zubelewicz: 2.0% would not be too high.",
    '2021-10-22': "The MPC hiked 40bp to 0.50% on 6 Oct. The 6 Oct minutes (21 Oct) read dovish: wage growth productivity-led, decisions data-dependent; September votes: Zubelewicz alone for +190bp, Gatnar/Hardt/Zubelewicz for +15bp. Żyżyński: the next hike in December or January if the projection worries, 1.50% optimal.",
    '2021-10-25': "The MPC hiked 40bp to 0.50% on 6 Oct. Sura (22 Oct): rates should return gradually to pre-pandemic levels, November undecided; Żyżyński: December/January; the 6 Oct minutes were data-dependent.",
    '2021-10-26': "The MPC hiked 40bp to 0.50% on 6 Oct. Łon (25 Oct): his November vote depends on the projection; weaker consumer sentiment argues against a hike; Sura: gradual normalisation, November undecided.",
    '2021-10-27': "The MPC hiked 40bp to 0.50% on 6 Oct. ING (26 Oct): a 50bp November hike is a significant possibility; Łon ties his vote to the projection; 79% of bankers see more hikes needed (Pengab).",
    '2021-10-28': "The MPC hiked 40bp to 0.50% on 6 Oct. Kightley (NBP, 27 Oct): radical disinflation too costly, no wage-price spiral; Kościński (MoF): the MPC has limited means against external inflation, hopes rates keep rising; the NBP shortened its blackout to 5 days.",
    '2021-10-29': "The MPC hiked 40bp to 0.50% on 6 Oct. Hardt (28 Oct): a motion for a further hike will most probably be tabled on 3 Nov, the NBP must keep tightening; Glapiński's conference 3 Nov 16:00; banks expect a November hike, ING sees 50bp as a significant possibility.",
}
CPI_LINE = {
    '2021-09-30': "August CPI 5.5% (final, 15 Sep); core 3.9%; September flash CPI (1 Oct) seen ~5.5-5.6%.",
    '2021-10-04': "September flash CPI 5.8% y/y (+0.6% m/m) vs 5.6% expected, the highest since 2001; core 3.9% in August.",
    '2021-10-18': "September CPI revised up to 5.9% (final, 15 Oct; +0.7% m/m), the highest since 2001; economists see >6% in October.",
    '2021-10-19': "September CPI 5.9% (final); core 4.2% (18 Oct; 4.1% expected).",
    '2021-10-26': "September CPI 5.9%, core 4.2%; October flash CPI (29 Oct) seen at 6.4% (PAP survey).",
}
RISK = {
    '2021-09-30': "Yields are ~60bp above late August, led by core markets after the Fed; risks: the TK ruling on EU-law primacy (30 Sep), September flash CPI (1 Oct), S&P (1 Oct), the 6 Oct MPC, energy prices.",
    '2021-10-01': "The minutes and the CNB's 75bp hike pushed the front end up; risks: September flash CPI and PMI (1 Oct), S&P (1 Oct), the 6 Oct MPC, the 7 Oct switch.",
    '2021-10-04': "CPI 5.8% surprised up and FRAs add hikes; risks: the 6 Oct MPC (hold expected, 40bp November talk), Glapiński (7 Oct), the 7 Oct TK ruling, energy prices.",
    '2021-10-06': "Glapiński said hikes are approaching; risks: the 6 Oct decision (consensus hold), his 7 Oct conference, the 7 Oct switch, the 7 Oct TK ruling, US payrolls (8 Oct).",
    '2021-10-07': "The surprise 40bp hike repriced the curve (2Y +21bp, FRAs +36-47bp); risks: Glapiński's conference (7 Oct 15:00), the 7 Oct switch, the TK ruling, US payrolls (8 Oct).",
    '2021-10-08': "No guidance on a cycle and the 7 Oct switch cancelled; risks: the TK ruling against EU-law primacy and KPO delays, US payrolls (8 Oct), the 13 Oct NBP outright, US CPI (13 Oct).",
    '2021-10-11': "The zloty weakened on the TK verdict; risks: EU response and the KPO, MPC comments, the 13 Oct NBP outright, US CPI (13 Oct), final CPI (15 Oct).",
    '2021-10-13': "The extra MPC meeting (19 Oct) lifted hike pricing (FRAs ~75bp by year-end); risks: the 13 Oct NBP outright, US CPI and FOMC minutes (13 Oct), final CPI (15 Oct), thin liquidity.",
    '2021-10-15': "Bonds corrected ~10bp after a 1-month sell-off; risks: final CPI (15 Oct), core CPI (18 Oct), the 19 Oct MPC meeting, the 21 Oct switch, the EU dispute.",
    '2021-10-18': "CPI was revised up to 5.9%; risks: core CPI (18 Oct), wages/industry/PPI (19-20 Oct), the 21 Oct switch and the 6 Oct minutes (21 Oct), EU-funds delays.",
    '2021-10-19': "The sell-off resumed (10Y >2.70%, a 2-year high); risks: wages (19 Oct), industry/PPI (20 Oct), the 21 Oct switch and minutes, a hawkish BoE and Fed taper.",
    '2021-10-22': "The switch was routine (net +0.3bn) and the minutes dovish; risks: liquidity 'catastrophically low', the EU summit, Powell (22 Oct), October flash CPI (29 Oct), the 3 Nov MPC.",
    '2021-10-25': "The curve steepened and FRAs add hikes; risks: October CPI (29 Oct, ~6.4%), Moody's (29 Oct), the ECB (28 Oct), the 3 Nov MPC with the projection, the EU dispute.",
    '2021-10-27': "10Y above 2.90% and 2Y at a 4-year high; risks: the ECB (28 Oct), October flash CPI and Moody's (29 Oct), the 3 Nov MPC and projection (a 50bp move debated), the November plan.",
    '2021-10-29': "Front end up again before the CPI; risks: October flash CPI (29 Oct, ~6.4%), Moody's (29 Oct), the 3 Nov MPC (Hardt: a hike motion likely) and FOMC, the November supply plan.",
}


def policy_block(R):
    C = CUT[R]
    d = DT[R]
    w = d['wibor']
    f = d['fra']
    x = round((w['3M'] - f['9x12']) * 100 / 5) * 5
    pr = f"roughly {abs(x)}bp of NBP {'cuts' if x > 0 else 'hikes'}" if abs(x) >= 5 else "no net NBP move"
    fra_s = (f"FRAs at the {lab(C)} close (1x4 {f['1x4']:.2f}, 3x6 {f['3x6']:.2f}, 6x9 {f['6x9']:.2f}, 9x12 {f['9x12']:.2f} vs WIBOR 3M {w['3M']:.2f}) "
             f"price {pr} within 12 months.")
    hiked = ge(R, '2021-10-07')
    return x, pr, dict(nbp_reference=0.5 if hiked else 0.1, next_mpc_label="MPC next: 3 Nov" if hiked else "MPC next: 6 Oct",
                       pricing_text=fra_s + " " + latest(MPC_STATE, R) + " " + latest(CPI_LINE, R), risk_text=latest(RISK, R))


def rates(R):
    if ge(R, '2021-10-07'):
        return dict(nbp_reference=0.5, nbp_deposit=0.0, nbp_lombard=1.0,
                    last_change="6 Oct 2021 (+40bp to 0.50%, eff. 7 Oct; reserve ratio 0.5% -> 2.0%)", next_mpc="2021-11-03")
    return dict(nbp_reference=0.1, nbp_deposit=0.0, nbp_lombard=0.5, last_change="28 May 2020 (-40bp to 0.10%, eff. 29 May 2020); held since, last on 8 Sep 2021",
                next_mpc="2021-10-06")


def macro(R):
    cpi = latest({'2021-09-30': dict(v=5.5, m="Aug (GUS final, 15 Sep); core 3.9%"),
                  '2021-10-04': dict(v=5.8, m="Sep flash (GUS, 1 Oct; 5.6% expected, +0.6% m/m); core 3.9% (Aug)"),
                  '2021-10-18': dict(v=5.9, m="Sep (GUS final, 15 Oct; +0.7% m/m); core 3.9% (Aug)"),
                  '2021-10-19': dict(v=5.9, m="Sep (GUS final, 15 Oct); core 4.2%")}, R)
    proj = ("NBP July projection (report 12 Jul): central CPI 4.2% / 3.3% / 3.4% (2021-23), GDP 5.0% / 5.4% / 5.3%; the November projection comes with the 3 Nov MPC"
            + ("; NBP SPF (11 Oct): GDP 5.1% / 4.7% (2021-22), CPI 4.5% in 2022" if ge(R, '2021-10-12') else "")
            + ("; IMF (12 Oct): GDP 5.1% in 2021 and 2022, CPI 4.4% / 3.3%" if ge(R, '2021-10-13') else "")
            + ("; Q2 GDP revised to 11.2% y/y (21 Oct)" if ge(R, '2021-10-22') else "; Q2 GDP 11.1% y/y (31 Aug)")
            + ("; MoF's Czernicki (20 Oct): 2022 CPI above the 3.3% budget assumption" if ge(R, '2021-10-21') else "") + ".")
    fiscal = ("2021 budget amendment: deficit cut to PLN 40.5bn from 82.3bn"
              + (" (Senate amendments 8 Oct: 40.4bn)" if ge(R, '2021-10-11') else "") + (", signed by the President (19 Oct)" if ge(R, '2021-10-20') else " (in parliament)")
              + ("; central budget surplus PLN 47.6bn after September (27 Oct)" if ge(R, '2021-10-28') else "; budget surplus PLN 43.4bn after August")
              + "; 2022 draft budget: deficit PLN 30.9bn, GG deficit 2.8% of GDP" + (", in Sejm committee (14 Oct)" if ge(R, '2021-10-15') else "")
              + ("; 2020 GG deficit revised to 7.1% of GDP, debt 57.4% (21 Oct)" if ge(R, '2021-10-22') else "")
              + ("; Polski Ład tax package passed by the Sejm (1 Oct)" if ge(R, '2021-10-04') else "; Polski Ład tax package in the Sejm")
              + ("; the government created the Armed Forces Support Fund at BGK (26 Oct, bonds outside the expenditure rule)" if ge(R, '2021-10-27') else "")
              + "; KPO (EU recovery plan) still not approved.")
    rat = latest({'2021-09-30': "Ratings: S&P A- stable (review 1 Oct), Fitch A- stable (27 Aug), Moody's A2 stable (review 29 Oct).",
                  '2021-10-04': "Ratings: S&P published no report on 1 Oct (A- stable unchanged); Fitch A- stable; Moody's A2 stable (review 29 Oct).",
                  '2021-10-11': "Ratings: Moody's (8 Oct): the TK ruling is credit negative via KPO delays; Fitch: Poland likely to avoid threatening EU funds; S&P A-, Fitch A-, Moody's A2 (all stable; Moody's review 29 Oct).",
                  '2021-10-18': "Ratings: Fitch (15 Oct): the TK ruling is a risk to growth and governance, negative action only on concrete EU-exit steps; Moody's (8 Oct): credit negative; Moody's review 29 Oct.",
                  '2021-10-21': "Ratings: S&P's Vartapetov (20 Oct): action only on a large delay or suspension of EU transfers; Fitch (15 Oct): negative action only on concrete EU-exit steps; Moody's A2 stable reviews on 29 Oct (no change expected).",
                  '2021-10-28': "Ratings stable (S&P A-, Fitch A-, Moody's A2); Moody's reviews on 29 Oct (no change expected); CJEU fined Poland EUR 1m/day over the Disciplinary Chamber (27 Oct)."}, R)
    eu = latest({'2021-10-08': " EU: the Constitutional Tribunal (7 Oct) ruled parts of the EU Treaty unconstitutional; the EC 'will not hesitate' to act, Reynders links it to the KPO.",
                 '2021-10-20': " EU: von der Leyen (19 Oct) lists infringement, conditionality and Art. 7 against the TK ruling; Morawiecki defends constitutional primacy.",
                 '2021-10-25': " EU: the 21-22 Oct summit brought no breakthrough; conditionality not before the CJEU ruling (von der Leyen).",
                 '2021-10-28': " EU: CJEU fine EUR 1m/day (27 Oct); EC demands proof of the Turów halt."}, R) or ""
    fin = latest({'2021-09-30': "2021 borrowing needs ~80% financed at end-August and falling with the amendment; since August every MoF operation has been a switch; the Q4 plan is due 30 Sep.",
                  '2021-10-01': "MoF Q4 plan (30 Sep): no sale auctions, up to five switches; budget accounts ~PLN 177bn; 2022 prefinancing ~6% (Skuza).",
                  '2021-10-07': "MoF Q4 plan: no sale auctions, up to five switches; accounts PLN 178.1bn at end-September; October cash to the market PLN 12.6bn (redemptions, coupons).",
                  '2021-10-14': "MoF Q4 plan: no sale auctions; accounts PLN 178.1bn; CNY 3bn 3Y panda bond priced at 3.20% (13 Oct).",
                  '2021-10-22': "MoF Q4 plan: no sale auctions; the 21 Oct switch took 2022 prefinancing to ~8%; accounts PLN 178bn at end-September; FX accounts EUR 8.2bn.",
                  '2021-10-27': "MoF: no sale auctions in Q4; 2022 needs ~8% prefinanced after the 21 Oct switch; MoF issued PLN 346m of OK0724-fungible bonds to recapitalise PEJ (26 Oct, non-market)."}, R)
    base_line = (("The NBP hiked to 0.50% on 6 Oct" if ge(R, '2021-10-07') else "The NBP is at 0.10% (decision 6 Oct)") + "; CPI "
                 + f"{cpi['v']}% y/y ({cpi['m'].split(' (')[0]}); Q2 GDP 11.1% y/y. ")
    wk = strip(DIG[R]) if R in DIG else ""
    ab = strip(AB[R]) if R in AB else ""
    back = base_line + wk + (" Abroad: " + ab if ab else "")
    return cpi, dict(cpi=cpi, projection_text=proj, fiscal_text=fiscal + eu, fiscal_risk_text=fin + " " + rat, backdrop_text=back), rat


SW_OFFER = "OK0724, PS1026, WZ1126, WZ1131 and DS0432 sold; PS0422, OK0722 and WS0922 bought back"


def calendar(R):
    if R == '2021-09-30':
        plan = BASE['calendar']['plan_text']
    else:
        plan = ("MoF Q4 plan (30 Sep): no sale auctions and no T-bills, up to five switch auctions buying back 2022 lines; October switches on 7 Oct and 21 Oct "
                f"({SW_OFFER}); the NBP plans one outright purchase on 13 Oct.")
    if R in ('2021-10-06', '2021-10-07'):
        plan += f" 7 Oct switch offer (5 Oct): {SW_OFFER}."
    if ge(R, '2021-10-08'):
        plan += " The 7 Oct switch was cancelled (MoF, 7 Oct morning)."
    if ge(R, '2021-10-14'):
        plan += " NBP outright (13 Oct): PLN 578m bought (DS1023 125m, PS1026 160m, DS1030 15m, FPC0328 278m) of 1,742m offered."
    if R in ('2021-10-20', '2021-10-21'):
        plan += f" 21 Oct switch offer (19 Oct): {SW_OFFER}."
    if ge(R, '2021-10-22'):
        plan += (" 21 Oct switch: PLN 4.24bn sold (OK0724 0.33bn at 1.85%, PS1026 1.37bn at 2.211%, WZ1126 0.81bn, WZ1131 1.35bn, DS0432 0.38bn at 2.664%; demand 5.45bn) "
                 "vs 3.95bn bought back (PS0422 2.71bn, WS0922 1.10bn, OK0722 0.14bn); 2022 needs ~8% prefinanced.")
    plan += latest({'2021-09-30': "",
                    '2021-10-07': " BGK priced a EUR 500m 7Y FPC bond (MS+45bp, 6 Oct).",
                    '2021-10-08': " BGK: FPC tender on 11 Oct (four lines, minimum PLN 0.5bn; 2021 FPC cap PLN 39.7bn).",
                    '2021-10-12': " BGK FPC tender (11 Oct): PLN 588m (FPC0725, FPC0328, FPC0631, FPC0733) plus 11.6m additional.",
                    '2021-10-22': " BGK: FPC tender on 25 Oct (FPC0328, FPC0631, FPC1140; minimum PLN 0.5bn); USD 400m 4Y private placement priced.",
                    '2021-10-26': " BGK FPC tender (25 Oct): PLN 516.7m sold at 530.2m demand plus 41m additional (per-series amounts sum to 498.7m; FPC0328 at 2.95%, FPC1140 at 3.38%).",
                    '2021-10-28': " BGK FPC tender (25 Oct): PLN 516.7m plus 41m additional. GPW Benchmark (27 Oct): TBSP change of 29 Oct - 16 bonds, no entries or exits; units of PS1026 and OK0423 up, WS0922 and OK0722 down."}, R) or ""
    if ge(R, '2021-10-01'):
        left = [s for s, d in (('7 Oct (switch)', '2021-10-07'), ('21 Oct (switch)', '2021-10-21')) if not ge(R, d) or R == d]
        if not ge(R, '2021-10-08'):
            pass
        else:
            left = [x for x in left if not x.startswith('7 Oct')]
        timing = ("In 2021 the MoF front-loaded its needs: since August every operation has been a switch, so net supply is about zero while redemptions and coupons return cash. "
                  + (f"Remaining October operations: {', '.join(left)}. " if left else "October supply is done (one switch, net +PLN 0.30bn); the November plan is due ~29 Oct. ")
                  + ("Next MPC 3 Nov with the November projection: a further hike is widely expected." if ge(R, '2021-10-07') else "MPC 6 Oct: a hold is the consensus; the debate centres on November."))
    else:
        timing = BASE['calendar']['timing_text']
    ev = [A('2021-10-01', 'Data', 'GUS September flash CPI; manufacturing PMI', '~5.6% expected (PAP).', 'GUS calendar'),
          A('2021-10-01', 'Rating', 'S&P review of Poland (A-, stable)', 'After the close.', 'MoF rating calendar'),
          A('2021-10-05', 'CB', 'NBR decision', '', 'NBR calendar'),
          A('2021-10-06', 'MPC', 'MPC decision', 'Hold expected; Glapiński conference 7 Oct 15:00.' if ge(R, '2021-10-05') else 'Hold expected.', 'NBP calendar'),
          A('2021-10-07', 'Auction', 'MoF switch auction', 'Offer (5 Oct): ' + SW_OFFER + '.' if ge(R, '2021-10-06') else 'October plan: buys back PS0422, OK0722, WS0922.', 'MoF, 5 Oct' if ge(R, '2021-10-06') else 'MoF October plan, 30 Sep'),
          A('2021-10-07', 'Politics', 'Constitutional Tribunal ruling on EU-law primacy (K 3/21)', '', 'TK'),
          A('2021-10-08', 'Data', 'US September payrolls', '', 'BLS calendar'),
          A('2021-10-13', 'NBP', 'NBP outright bond purchase', 'Up to PLN 1bn.' if ge(R, '2021-10-12') else '', 'NBP'),
          A('2021-10-13', 'Data', 'US September CPI; FOMC minutes', '', 'BLS/Fed'),
          A('2021-10-15', 'Data', 'GUS final September CPI', 'Flash 5.8%.', 'GUS calendar'),
          A('2021-10-18', 'Data', 'NBP core inflation (September)', '', 'NBP calendar'),
          A('2021-10-19', 'Data', 'GUS September wages and employment', '', 'GUS calendar'),
          A('2021-10-19', 'CB', 'MNB decision', '', 'MNB calendar'),
          A('2021-10-20', 'Data', 'GUS September industry and PPI', '', 'GUS calendar'),
          A('2021-10-21', 'Auction', 'MoF switch auction', 'Offer (19 Oct): ' + SW_OFFER + '.' if ge(R, '2021-10-20') else 'October plan: OK0724/PS1026/WZ1126/WZ1131/DS0432 vs PS0422/OK0722/WS0922.', 'MoF, 19 Oct' if ge(R, '2021-10-20') else 'MoF October plan, 30 Sep'),
          A('2021-10-21', 'Data', 'GUS September retail sales and construction; MPC minutes', '', 'GUS/NBP calendars'),
          A('2021-10-28', 'CB', 'ECB decision', 'No change expected; PEPP decision in December.', 'ECB calendar'),
          A('2021-10-29', 'Index', 'TBSP periodic portfolio change', 'Communique (27 Oct): no entries or exits.' if ge(R, '2021-10-28') else 'Maturity-window changes (see Index section).', 'GPW Benchmark' + (', 27 Oct' if ge(R, '2021-10-28') else ' rules')),
          A('2021-10-29', 'Data', 'GUS October flash CPI', '6.4% expected (PAP).' if ge(R, '2021-10-26') else '', 'GUS calendar'),
          A('2021-10-29', 'Rating', "Moody's review of Poland (A2, stable)", 'After the close; no change expected.', 'MoF rating calendar'),
          A('2021-11-03', 'MPC', 'MPC decision with the November projection', 'A hike widely expected; Hardt: a motion likely.' if ge(R, '2021-10-29') else ('A further hike priced.' if ge(R, '2021-10-07') else ''), 'NBP calendar'),
          A('2021-11-03', 'CB', 'FOMC decision', 'Taper announcement expected.', 'Fed calendar'),
          A('2021-11-04', 'CB', 'BoE and CNB decisions', 'BoE 15bp priced.' if ge(R, '2021-10-28') else '', 'BoE/CNB calendars'),
          A('2021-11-04', 'Auction', 'MoF switch slot', 'Q4 plan.', 'MoF Q4 plan, 30 Sep')]
    if R in ('2021-10-08', '2021-10-11'):
        ev.append(A('2021-10-11', 'Auction', 'BGK FPC tender', 'Four FPC lines, minimum PLN 0.5bn.', 'BGK, 7 Oct'))
    if R == '2021-10-25' or R == '2021-10-22':
        ev.append(A('2021-10-25', 'Auction', 'BGK FPC tender', 'FPC0328, FPC0631, FPC1140; minimum PLN 0.5bn.', 'BGK, 21 Oct'))
    if R == '2021-10-30':
        pass
    if R == '2021-09-30':
        ev = BASE['calendar']['events']
    else:
        ev = [e for e in ev if not (e['date'] == '2021-10-07' and e['type'] == 'Auction' and ge(R, '2021-10-08'))]
    ev = sorted(ev, key=lambda e: (e['date'], e['type']))
    return dict(plan_text=plan, timing_text=timing, events=ev)


EZP = {'2021-09-30': "no move priced for 2021", '2021-10-04': "front end most aggressive since 2019 (ING, 1 Oct)", '2021-10-08': "first hike in 2023 per OIS (ING, 7 Oct)",
       '2021-10-12': "10bp by end-2022 fully priced (11 Oct)", '2021-10-20': "Villeroy: no hike through 2022 (19 Oct)", '2021-10-25': "10bp by Sep 2022 priced (22 Oct)",
       '2021-10-28': "10bp by end-2022 priced (27 Oct)", '2021-10-29': "20bp by Dec 2022 priced after Lagarde (28 Oct)"}
USP = {'2021-09-30': "November taper expected (29 Sep)", '2021-10-04': "one 2022 hike priced (ING, 1 Oct)", '2021-10-11': "hike fully priced by Dec 2022 (8 Oct)",
       '2021-10-14': "Sep 2022 hike fully priced (13 Oct)", '2021-10-20': "July 2022 64% (19 Oct)", '2021-10-21': "June 2022 42%, July 58% (20 Oct)",
       '2021-10-26': ">60% for June 2022, two hikes by end-2022 (25 Oct)", '2021-10-28': "70% for June 2022 (27 Oct)"}
UKP = {'2021-09-30': "first 15bp hike priced for early 2022", '2021-10-11': "Feb fully, Dec half priced (Saunders, 9 Oct)", '2021-10-12': "a hike by end-2021 almost fully priced (11 Oct)",
       '2021-10-19': "40bp by December, 1.25% by end-2022 (18 Oct)", '2021-10-22': "Bank Rate ~1% by summer 2022 (ING, 21 Oct)", '2021-10-28': "15bp on 4 Nov fully priced, +25bp Dec (27 Oct)"}


def core(R, x):
    cp = copy.deepcopy(BASE['core_policy'])
    for v in cp.values():
        if v.get('tone') == 'tighten':
            v['tone'] = 'avoid'
    C = CUT[R]
    cp['Poland']['pricing'] = f"FRAs ~{abs(x)}bp of {'cuts' if x > 0 else 'hikes'} within 12M ({lab(C)} close)" if abs(x) >= 5 else f"FRAs: no net move within 12M ({lab(C)} close)"
    if ge(R, '2021-10-07'):
        cp['Poland'].update(rate=0.5, rate_disp="0.50", last="hiked 6 Oct 2021 (+40bp to 0.50%)", next="3 Nov 2021", tone="avoid",
                            stance=latest({'2021-10-07': "Surprise hike; no guidance", '2021-10-08': "Hiked; one-off or cycle open", '2021-10-13': "Hiked; November odds rising",
                                           '2021-10-22': "Hiked; minutes data-dependent", '2021-10-29': "Hiked; a November motion likely"}, R))
    else:
        cp['Poland'].update(stance="On hold; QE winding down; hike debate" if ge(R, '2021-10-01') else cp['Poland']['stance'])
    cp['Euro area']['pricing'] = latest(EZP, R)
    if ge(R, '2021-10-29'):
        cp['Euro area'].update(last="held 28 Oct (-0.50%; PEPP decision in December)", next="16 Dec 2021", stance="On hold; Lagarde: lift-off conditions not met")
    cp['United States']['pricing'] = latest(USP, R)
    cp['United Kingdom']['pricing'] = latest(UKP, R)
    if ge(R, '2021-10-19'):
        cp['United Kingdom'].update(stance="Bailey: 'will have to act'; Nov hike priced", tone="avoid")
    if ge(R, '2021-10-01'):
        cp['Czechia'].update(rate=1.5, rate_disp="1.50", last="hiked 30 Sep (+75bp to 1.50%)", next="4 Nov 2021", stance="Hiking in large steps", tone="avoid", pricing="further hikes expected")
    if ge(R, '2021-10-20'):
        cp['Hungary'].update(rate=1.8, rate_disp="1.80", last="hiked 19 Oct (+15bp to 1.80%)", next="16 Nov 2021", stance="Hiking in 15bp steps", pricing="more 15bp steps signalled")
    if ge(R, '2021-10-06'):
        cp['Romania'].update(rate=1.5, rate_disp="1.50", last="hiked 5 Oct (+25bp to 1.50%)", next="9 Nov 2021", stance="Started hiking", tone="avoid", pricing="not found")
    cc = copy.deepcopy(BASE['core_cpi'])
    cc['Poland'] = latest({'2021-09-30': dict(v=5.5, m="Aug"), '2021-10-04': dict(v=5.8, m="Sep flash"), '2021-10-18': dict(v=5.9, m="Sep")}, R)
    if ge(R, '2021-10-04'):
        cc['Euro area'] = dict(v=3.4, m="Sep (core 1.9)" if ge(R, '2021-10-21') else "Sep flash (core 1.9)")
    if ge(R, '2021-10-14'):
        cc['United States'] = dict(v=5.4, m="Sep (core 4.0)")
    if ge(R, '2021-10-21'):
        cc['United Kingdom'] = dict(v=3.1, m="Sep (core 2.9)")
    if ge(R, '2021-10-12'):
        cc['Czechia'] = dict(v=4.9, m="Sep")
    if ge(R, '2021-10-11'):
        cc['Hungary'] = dict(v=5.5, m="Sep (core 4.0)")
    if ge(R, '2021-10-13'):
        cc['Romania'] = dict(v=6.3, m="Sep")
    note = ("Real rate = policy rate − latest CPI. Fed rate = midpoint of the range. Decisions: NBP " + ("6 Oct" if ge(R, '2021-10-07') else "8 Sep")
            + ", ECB " + ("28 Oct" if ge(R, '2021-10-29') else "9 Sep") + ", Fed 22 Sep, BoE 23 Sep, CNB " + ("30 Sep" if ge(R, '2021-10-01') else "5 Aug")
            + ", MNB " + ("19 Oct" if ge(R, '2021-10-20') else "21 Sep") + ", NBR " + ("5 Oct" if ge(R, '2021-10-06') else "6 Aug")
            + ". CPI: latest GUS, Eurostat, BLS, ONS, CZSO, KSH, INS releases published by the info cut-off. Market pricing quoted with its own date.")
    return cp, cc, note


def core_text(R, x, pr):
    d = DT[R]
    reg = (("The NBP hiked 40bp to 0.50% on 6 Oct" if ge(R, '2021-10-07') else "The NBP is at 0.10%") + f" while FRAs price {pr} within 12 months; "
           + "the ECB is at -0.50% (" + ("held 28 Oct; Lagarde pushed back on lift-off pricing" if ge(R, '2021-10-29') else "meets 28 Oct") + "), the Fed at 0.00-0.25% with a November taper expected, the BoE at 0.10% with "
           + ("a 4 Nov hike priced" if ge(R, '2021-10-12') else "an early-2022 hike priced") + "; in the region the CNB " + ("hiked 75bp to 1.50% on 30 Sep" if ge(R, '2021-10-01') else "decides on 30 Sep")
           + ", the MNB " + ("hiked to 1.80% on 19 Oct" if ge(R, '2021-10-20') else "is at 1.65%") + (" and the NBR to 1.50% on 5 Oct." if ge(R, '2021-10-06') else "."))
    spr = f" Poland's 5Y CDS was {d['cds5y']}bp and the 10Y spread to Bunds {d['pl_bund_10y']}bp (Santander daily, {lab(CUT[R])} close)."
    g = GLOB.get(R, '').strip()
    return "Regime: " + reg + spr + (" " + g if g else "")


TK0 = "<b>Guaranteed FPC lines trade ~{lo}-{hi}bp over the POLGB curve</b> (average {avg}bp); widest ASW {widest} at {widest_asw}bp. Same State Treasury guarantee as POLGBs."
TK1 = "<b>Best pickup: {best}</b> ({best_sp}bp vs POLGB). For buy-and-hold books the guarantee makes the pickup attractive; liquidity is the cost (thin Catalyst retail lots)."
TK3 = "<b>Use BGK tenders, not Catalyst:</b> most lines trade in small lots and PFR lines rarely print; the NBP also buys FPC lines in its outright operations."


def quasi_tk(R):
    sup = latest({'2021-09-30': "<b>Supply:</b> BGK sold PLN 33.1bn of FPC in 2021 so far (cap 39.7bn); NBP outright on 15 Sep bought BGK bonds for PLN 1.40bn.",
                  '2021-10-07': "<b>Supply:</b> BGK priced EUR 500m of 7Y FPC bonds (6 Oct, MS+45bp); domestic FPC tenders continue within the PLN 39.7bn 2021 cap.",
                  '2021-10-12': "<b>Supply:</b> BGK sold PLN 588m of FPC on 11 Oct (plus 11.6m additional) after the EUR 500m 7Y bond (6 Oct).",
                  '2021-10-14': "<b>Supply/demand:</b> the NBP bought PLN 278m of FPC0328 in its 13 Oct outright; BGK sold PLN 588m on 11 Oct.",
                  '2021-10-26': "<b>Supply:</b> BGK's 25 Oct tender was weak (PLN 516.7m sold at 530.2m demand, FPC1140 at 3.38%), after 588m on 11 Oct; the NBP bought FPC0328 on 13 Oct."}, R)
    return [TK0, TK1, sup, TK3]


def audit_rows(R, rat):
    hiked = ge(R, '2021-10-07')
    w = WIN[R]
    last = w.split('-')[-1]
    return {
        "NBP rates, MPC comments, 2021 MPC schedule": dict(as_of=("6 Oct 2021 decision (+40bp)" if hiked else "8 Sep 2021 decision (hold)") + f"; comments to {w}", published=f"<= {last}",
                                                          source="NBP/MPC via PAP (strefainwestorow.pl), ISBnews, press interviews; first dated mention", note="2021 MPC: one-day meetings (decisions 6 Oct, 3 Nov)."),
        "Bank views": dict(as_of=f"to {w}", published=f"<= {last}", source="Santander, PKO, ING, Pekao, mBank, Credit Agricole, Goldman; PAP surveys", note="Only commentary published by the info cut-off."),
        "CPI, core CPI, GDP, NBP projection": dict(as_of=latest({'2021-09-30': "Aug CPI final; core Aug", '2021-10-04': "Sep CPI flash; core Aug", '2021-10-18': "Sep CPI final; core Aug",
                                                                 '2021-10-19': "Sep CPI final; core Sep"}, R) + "; Q2 GDP; NBP July projection",
                                                   published=latest({'2021-09-30': "15 Sep (CPI), 16 Sep (core)", '2021-10-04': "1 Oct (flash)", '2021-10-18': "1 Oct (flash), 15 Oct (final)",
                                                                     '2021-10-19': "15 Oct (CPI), 18 Oct (core)"}, R), source="GUS, NBP", note="July projection ranges not retrieved (nbp.pl blocked)."),
        "Ratings & 2021 review calendar": dict(as_of=f"to {w}", published="agency releases / press", source="S&P, Fitch, Moody's; MoF calendar; PAP", note=rat),
        "Central banks (ECB, Fed, BoE, CNB, MNB, NBR), peer CPI": dict(as_of=f"decisions and prints published by {last}", published="release dates",
                                                                       source="ECB, Fed, BoE, CNB, MNB, NBR; Eurostat, BLS, ONS, CZSO, KSH, INS; pricing via Reuters, Bloomberg, ING Think",
                                                                       note="Market pricing quoted with its own date."),
        "Index portfolios": (dict(as_of="31 Aug 2021 change (holdings 26 Aug)", published="27 Aug 2021 (17:52)", source="GPW Benchmark 'TBSP.Index (Komunikat)'",
                                  note="TBSP.Index only (no sub-indices in 2021; 1-3Y/1-4Y are replicas). The 30 Sep change (28 Sep communique) takes effect from the 30 Sep close.")
                             if R == '2021-09-30' else
                             dict(as_of="30 Sep 2021 change (holdings 27 Sep)", published="28 Sep 2021 (PDF 13:52, page 17:31)", source="GPW Benchmark 'TBSP.Index (Komunikat)'",
                                  note="PS0422 leaves TBSP (16 bonds); no statistics in the communique; 1-3Y/1-4Y are replicas."
                                  + (" The 29 Oct communique (27 Oct 17:27: no entries or exits) is quoted in text only." if ge(R, '2021-10-28') else ""))),
        "MoF auctions & switch results": dict(as_of="21 Oct 2021 switch" if ge(R, '2021-10-22') else "16 Sep 2021 switch (7 Oct switch cancelled)" if ge(R, '2021-10-08') else "16 Sep 2021 switch",
                                              published="auction days", source="MoF wholesale-bond database (2021 master) with first dated PAP/ISBnews mentions",
                                              note="Q4 plan (30 Sep): switches only, no sales, no T-bills. Non-market OB issues (1 Oct OK0423, 26 Oct OK0724) are not auctions."),
        "Q4 2021 plan, October supply, cash": dict(as_of="30 Sep 2021" if R != '2021-09-30' else "annual calendar (31 Dec 2020)", published="30 Sep 2021" if R != '2021-09-30' else "31 Dec 2020",
                                                   source="MoF (gov.pl communiques; PDF CreationDate 29 Sep, page date 30 Sep), PAP",
                                                   note="No sale auctions in Q4; switches only." if R != '2021-09-30' else "Q4/October plans published 30 Sep: not used."),
    }


def nfa(R):
    return dict(input=f"New facts {WIN[R]} 2021", as_of=WIN[R], published=WIN[R],
                source="PAP feed (strefainwestorow.pl), ISBnews, Santander daily, MoF, NBP, GUS, BGK, GPW Benchmark, Eurostat, BLS, ECB/Fed/BoE/CNB/MNB/NBR, Reuters, ING Think, rating agencies",
                note="Facts placed in the window they were first published; ISBnews/PAP digest times are upper bounds.")


OUT = {}
for R in DAYS:
    x, pr, pol = policy_block(R)
    cpi, mac, rat = macro(R)
    cp, cc, note = core(R, x)
    facts = dict(policy=pol, macro=mac, calendar=calendar(R), core_policy={'_replace': True, '_value': cp}, core_cpi={'_replace': True, '_value': cc},
                 core_policy_note=note, core_text=core_text(R, x, pr))
    od = dict(policy=rates(R), facts=facts, quasi_takeaways=quasi_tk(R), audit_updates=audit_rows(R, rat), new_facts_audit=nfa(R),
              hedge_note=("With NBP hikes priced, the FX-implied PLN rate is likely above WIBOR 1Y, so these pickups are probably a lower bound"))
    adds = ops_add(R)
    if adds:
        od['mof_ops_add'] = adds
    if R == '2021-10-01':
        od['index_portfolios'] = str(MASTER / 'index_portfolios_2021-09-30.json')
    OUT[R] = od

# ------------------------------------------------------------------ seed base (30 Sep 2021 report)
R0 = '2021-09-30'
s = OUT[R0]
audit = copy.deepcopy(DEFAULT_AUDIT)
names = {a['input'] for a in audit}
for a in audit:
    a.update(s['audit_updates'].get(a['input'], {}))
extra = [dict(input=k, **v) for k, v in s['audit_updates'].items() if k not in names]
audit = audit[:-1] + extra + audit[-1:]
bf = copy.deepcopy(s['facts'])
bf['core_policy'] = bf['core_policy']['_value']
bf['core_cpi'] = bf['core_cpi']['_value']
bf['audit'] = audit
OUT['_seed'] = dict(
    facts=bf,
    market_inputs={},
    core_inputs=dict(pap_cols={"d6": 0, "m1": 3, "m12": 5}, swap_note="", fx={}, policy={}, hedge_note=s['hedge_note']),
    quasi_inputs=dict(
        floaters=[],
        lede=("Issuers: BGK = Bank Gospodarstwa Krajowego (COVID-19 Response Fund, FPC series), PFR = Polish Development Fund (shield bonds). Both carry an explicit State Treasury guarantee, "
              "the same credit as POLGBs, and the NBP buys both in its outright operations. Prices are thin Catalyst retail closes, so levels are indicative; several PFR lines rarely trade. "
              "Spread vs POLGB = yield minus the fitted POLGB curve for the same cash flows; ASW = yield minus PLN IRS. The FPC0631 floater pays WIBOR 6M + 0.50% (BGK terms); it is listed with its Catalyst price only."),
        takeaways_html=quasi_tk(R0),
        sources="Catalyst daily statistics files (gpwcatalyst.pl, official .xls); BGK and PFR issue data via the 2021 master (quasi_master.json); BGK tender results via ISBnews/PAP; NBP outright results via PAP. Yields recomputed with annual ACT/ACT coupons."),
    floaters=dict(cpi_scenarios={"2.5% (NBP target)": 2.5, "4.0%": 4.0, "6.0%": 6.0},
                  _sources="Linker scenarios bracket the NBP target, the July projection path and the September 2021 CPI print."),
)
json.dump(OUT, open(RS / 'facts_days.json', 'w'), indent=1, ensure_ascii=False)
print('ok', len(DAYS), 'days;', sum('mof_ops_add' in OUT[R] for R in DAYS), 'with mof_ops_add')
