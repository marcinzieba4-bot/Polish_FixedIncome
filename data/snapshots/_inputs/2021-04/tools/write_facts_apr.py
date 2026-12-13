"""Per-day point-in-time narrative for the April 2021 reports -> tools/facts_days.json (merged into the day specs by build_specs_apr.py),
plus the seed `base` block -> tools/seed_base.json (used by build_seed_apr.py).
Every statement sits in the window in which it was first published (research/facts_poland_1/2.json, facts_global.json, notes_*.md).
Placement used here (first dated mention, Warsaw time):
  MoF Q2/April plan 31 Mar 15:18 (R 1 Apr); 8 Apr offer 6 Apr 17:24 (R 7 Apr); 8 Apr result 12:45, additional sale 16:36 (R 9 Apr);
  OG0423 non-market issue 22 Apr (R 23 Apr); 23 Apr offer 21 Apr 19:34 (R 22 Apr); 23 Apr result <= 18:40 (R 26 Apr).
  MPC decision 7 Apr (R 8 Apr); Glapinski conference 9 Apr 15:00 (R 12 Apr). CPI flash 31 Mar (R 1 Apr), final 15 Apr (R 16 Apr), core 16 Apr (R 19 Apr).
  NBP purchases: 14 Apr results 14:34 (R 15 Apr); 29 Apr operation confirmed 23 Apr 13:01 (R 26 Apr), results 29 Apr 15:18 (R 30 Apr).
  BGK FPC sales: 31 Mar (R 1 Apr), 15 Apr (R 16 Apr), 27 Apr (R 28 Apr). GPWB 30 Apr TBSP change: communique 28 Apr 17:24 (R 29 Apr; effective after
  the 30 Apr close, i.e. in May's reports). ECB 22 Apr (R 23 Apr), MNB 27 Apr (R 28 Apr), FOMC 28 Apr 20:00 (R 29 Apr).
No WZ coupon reset in April (Jan/Jul and May/Nov lines; next reset 25 May)."""
import json
import pathlib

IN = pathlib.Path(__file__).resolve().parents[1]
REPO = IN.parents[3]
RS = json.load(open(IN / 'research/curves_pap.json'))
FX = json.load(open(IN / 'research/fixings.json'))['by_date']
PL1 = json.load(open(IN / 'research/facts_poland_1.json'))
PL2 = json.load(open(IN / 'research/facts_poland_2.json'))
GL = json.load(open(IN / 'research/facts_global.json'))
MOF = json.load(open(REPO / 'data/snapshots/_inputs/2021-master/mof_operations_master.json'))
DAYS = sorted(RS)  # '2021-03-31' (seed) + 20 April R
CUT = {R: RS[R]['C'] for R in DAYS}
PLD = {**PL1['digest'], **PL2['digest']}
GD = GL['digest']
ge = lambda R, d: R >= d
A = lambda d, ty, ti, no='', sd='': dict(date=d, type=ty, title=ti, note=no, source_date=sd)


def dm(d):
    import datetime as dt
    x = dt.date.fromisoformat(d)
    return f"{x.day} {x:%b}"


def ops(date, op):
    return [o for o in MOF if o['date'] == date and o['op'] == op]


def row(o):
    return dict(date=o['date'], settle=o['settle'], type=o['type'], op=o['op'],
                lines=[dict(series=l['series'], sold=l['sold'], demand=l.get('demand'), avg_yld=l.get('avg_yld'), price=l.get('price')) for l in o['lines'] if l['sold']])


def ops_add(R):
    out = []
    if ge(R, '2021-04-09'):
        out += [row(o) for o in ops('2021-04-08', 'AS') + ops('2021-04-08', 'SD')]
    if ge(R, '2021-04-23'):
        out += [row(o) for o in ops('2021-04-22', 'OB')]
    if ge(R, '2021-04-26'):
        out += [row(o) for o in ops('2021-04-23', 'AS') + ops('2021-04-23', 'SD')]
    return out


# ---------------------------------------------------------------- policy
def mpc_state(R):
    if ge(R, '2021-04-12'):
        return ("The MPC held the reference rate at 0.10% on 7 Apr (deposit 0.00%, lombard 0.50%) and dropped the 'insufficient zloty adjustment' line "
                "(recovery pace 'will also depend' on the zloty; FX interventions and bond purchases continue). Glapinski (9 Apr): too early to tighten, "
                "rates most likely unchanged to the end of this MPC term (mid-2022), CPI may briefly exceed 3.5% (2.5% in 2022), the zloty is in a 'comfort zone', "
                "NBP to stay more active in bond purchases.")
    if ge(R, '2021-04-08'):
        return ("The MPC held the reference rate at 0.10% on 7 Apr and dropped the 'insufficient zloty adjustment' line (recovery pace 'will also depend' "
                "on the zloty; FX interventions still possible; bond purchases continue); economists read no shift. Glapinski's conference is on Fri 9 Apr 15:00.")
    return ("The NBP reference rate is 0.10% since 29 May 2020 (deposit 0.00%, lombard 0.50%); the MPC held on 3 Mar (statement: FX interventions possible, "
            "an insufficient zloty adjustment may limit the recovery; purchases of government and guaranteed bonds continue). Glapinski (5 Mar): the probability "
            "of hikes in this MPC term (to mid-2022) is 'zero', cuts still possible in a bad pandemic scenario. Next decision meeting: Wed 7 Apr.")


MPC_VOICES = [
    ('2021-03-31', "Lon (29 Mar): a cut scenario needs high infections and a PMI below 50; Gatnar (18 Mar): low rates for long, maybe 0.5% rather than 0.1%; Hardt (17 Mar): tools for the long end."),
    ('2021-04-01', "Kropiwnicki (31 Mar): no rate motion in the coming months."),
    ('2021-04-13', "Ancyparowicz (12 Apr): CPI will not stay above 3.5%; Lon: no need for cuts now."),
    ('2021-04-14', "Zyzynski (13 Apr): too early to talk about tightening."),
    ('2021-04-16', "Kochalski (15 Apr): no hikes even in 2022; ending QE premature."),
    ('2021-04-21', "Hawkish voices (20 Apr): Gatnar wants +10-15bp in H2 and a higher reserve ratio; Hardt sees April CPI near 4% and falling QE efficiency."),
    ('2021-04-27', "Lon (26 Apr): no need for cuts, rates stable for long."),
    ('2021-04-28', "Ancyparowicz (27 Apr): no hikes this term, but drop the easing bias."),
    ('2021-04-29', "Zyzynski hints NBP bond purchases could end in the autumn (Santander, 28 Apr)."),
]


def voices(R):
    v = [t for d, t in MPC_VOICES if ge(R, d)]
    return " ".join(v[-3:])


def fra_txt(R):
    v = RS[R]; f = v['fra']; w = FX[CUT[R]]['wibor']
    bp = round((f['9x12'] - w['3m']) * 100)
    return (f"FRAs at the {dm(CUT[R])} close (1x4 {f['1x4']:.2f}, 3x6 {f['3x6']:.2f}, 6x9 {f['6x9']:.2f}, 9x12 {f['9x12']:.2f} vs WIBOR 3M {w['3m']:.2f}) "
            f"price roughly {bp}bp of NBP hikes within 12 months (9x12 over WIBOR 3M), i.e. at most a first small NBP move in 2022, not a cycle.", bp)


def policy(R):
    ft, bp = fra_txt(R)
    nxt = "MPC next: 5 May" if ge(R, '2021-04-08') else "MPC next: 7 Apr"
    risk = {
        '2021-03-31': "Risks: EUR/PLN near 12-year highs (>4.67) on the third COVID wave and the CHF-loan rulings (Supreme Court 13 Apr, CJEU 29 Apr); UST10 at 1.76% intraday (14-month high); March flash CPI on 31 Mar.",
        '2021-04-01': "Risks: CPI 3.2% in March (flash, 2.9% expected) above the 3.5% band top in the coming months per economists; the 7 Apr MPC (hold expected) and the 8 Apr auction (PLN 3-5bn).",
        '2021-04-06': "Risks: the 8 Apr sale (3-5bn), the 7 Apr MPC wording on the zloty, strong US data (payrolls +916k).",
        '2021-04-07': "Risks: the MPC tomorrow (hold expected, focus on the zloty paragraph), the 8 Apr sale (OK0423/PS1026/WZ1126/DS1030/WZ1131, 3-5bn).",
        '2021-04-08': "Risks: the 8 Apr sale today (3-5bn) and Glapinski's conference on Friday; a tone relaxed about inflation keeps the front end anchored.",
        '2021-04-09': "Risks: Glapinski's conference today 15:00 (inflation above 3.5% in Q2 vs 'zero' hike probability); 8 Apr sale covered 1.52x.",
        '2021-04-12': "Risks: the market did not read Glapinski as pushing back on 2022 hike pricing; US CPI (13 Apr), final CPI (15 Apr) and the 14 Apr NBP purchase.",
        '2021-04-13': "Risks: US CPI today; the NBP outright purchase on 14 Apr; final March CPI (15 Apr) and core (16 Apr).",
        '2021-04-14': "Risks: NBP purchase today (14 Apr); NBP survey lifts 2021 CPI expectations to 3.4%; final CPI Thursday.",
        '2021-04-15': "Risks: final March CPI today (flash 3.2%), core Friday; the 14 Apr NBP buy (5.39bn) caps the long end for now.",
        '2021-04-16': "Risks: core CPI today (ex food & energy ~3.7-4%); the CJEU CHF ruling on 29 Apr; March activity data next week.",
        '2021-04-19': "Risks: core CPI 3.9% and March industry/wages (21 Apr), retail (22 Apr); the 23 Apr sale; the ECB on 22 Apr.",
        '2021-04-20': "Risks: March industry, wages, PPI (21 Apr) and retail (22 Apr); the 23 Apr sale (offer 21 Apr).",
        '2021-04-21': "Risks: hawkish MPC voices (Gatnar, Hardt) and strong March data due today; PS0421/OK0521 redemptions (~PLN 43bn) support demand.",
        '2021-04-22': "Risks: March data beat sharply (industry 18.9%, wages 8.0%, PPI 3.9%); the 23 Apr sale (5-7bn); the ECB today.",
        '2021-04-23': "Risks: the 23 Apr sale today (5-7bn), retail sales +15.2% and a firmer Bund (-0.22/-0.28%).",
        '2021-04-26': "Risks: the 23 Apr sale was fully placed (7.0bn) and the NBP buys again on 29 Apr; FOMC 28 Apr; CJEU CHF ruling 29 Apr; April flash CPI 30 Apr.",
        '2021-04-27': "Risks: FOMC Wednesday, CJEU CHF ruling Thursday, April flash CPI and Moody's review Friday 30 Apr.",
        '2021-04-28': "Risks: FOMC tonight (hold expected), CJEU CHF ruling tomorrow, April flash CPI (consensus ~3.6%) and Moody's review on Friday.",
        '2021-04-29': "Risks: FOMC held (Powell: not time to discuss tapering); the CJEU CHF ruling and the NBP purchase today; April flash CPI Friday.",
        '2021-04-30': "Risks: 10Y yields at their highest since April 2020 after strong US/EZ data; April flash CPI today (consensus ~3.6%), Moody's review tonight.",
    }[R]
    pr = f"{ft} {mpc_state(R)} {voices(R)}".strip()
    return dict(nbp_reference=0.10, next_mpc_label=nxt, pricing_text=pr, risk_text=risk)


def spolicy(R):
    last = "28 May 2020 (-40bp to 0.10%, eff. 29 May 2020); held since, last on " + ("7 Apr 2021" if ge(R, '2021-04-08') else "3 Mar 2021")
    return dict(nbp_reference=0.10, nbp_deposit=0.00, nbp_lombard=0.50, last_change=last, next_mpc="2021-05-05" if ge(R, '2021-04-08') else "2021-04-07")


# ---------------------------------------------------------------- macro
def cpi(R):
    if ge(R, '2021-04-19'):
        return dict(v=3.2, m="Mar (GUS final 15 Apr; +1.0% m/m); core 3.9% (NBP, 16 Apr)")
    if ge(R, '2021-04-16'):
        return dict(v=3.2, m="Mar (GUS final 15 Apr; +1.0% m/m, services 7.3%); core due 16 Apr")
    if ge(R, '2021-04-01'):
        return dict(v=3.2, m="Mar (GUS flash 31 Mar; 2.9% expected)")
    return dict(v=2.4, m="Feb (GUS final 15 Mar); core 3.7%")


PROJ = ("NBP March projection (published 8 Mar): CPI 3.1% / 2.8% / 3.2% (2021-23; 50% bands 2.7-3.6, 2.0-3.6, 2.2-4.2), GDP 4.1% / 5.4% / 5.4%, "
        "risks to GDP and CPI downward.")


def projection(R):
    t = PROJ
    if ge(R, '2021-04-07'):
        t += " IMF (6 Apr): Poland GDP 3.5% in 2021, CPI 3.2%."
    if ge(R, '2021-04-14'):
        t += " NBP survey of forecasters (13 Apr): 2021 CPI 3.4% (from 2.5%)."
    if ge(R, '2021-04-22'):
        t += " March industry +18.9% y/y, wages +8.0%, PPI 3.9% (21 Apr); retail +15.2% (22 Apr); Pekao lifts 2021 CPI to 3.6%, mBank GDP to 4.7%."
    elif ge(R, '2021-04-06'):
        t += " Q4 2020 GDP -2.8% y/y; March PMI 54.3 (1 Apr)."
    return t


def fiscal(R):
    t = "2021 budget deficit limit PLN 82.3bn; gross borrowing needs ~PLN 283.6bn"
    if ge(R, '2021-04-26'):
        t += "; ~65% of 2021 needs financed after the 23 Apr sale (MoF)"
    elif ge(R, '2021-04-09'):
        t += "; ~62% financed after the 8 Apr sale (MoF)"
    elif ge(R, '2021-04-01'):
        t += "; ~60% financed at end-March, accounts ~PLN 112-116bn (Skuza, 31 Mar)"
    else:
        t += "; ~58% financed after the 25 Mar sale"
    if ge(R, '2021-04-06'):
        t += "; 2020 GG deficit 6.9% of GDP (EDP, 1 Apr; revised to 7.0% on 22 Apr), GG debt 57.5%" if ge(R, '2021-04-23') else "; 2020 GG deficit 6.9% of GDP and GG debt 57.5% (EDP notification, 1 Apr)"
    if ge(R, '2021-04-22'):
        t += "; central budget deficit ~PLN 3.4bn after March"
    t += ". Off-budget: BGK COVID Fund (FPC) cap PLN 33.2bn in 2021; Nowy Lad and the EU Recovery Fund (KPO, own-resources ratification) pending."
    if ge(R, '2021-04-28'):
        t = t[:-1] + "; the cabinet adopted the own-resources ratification bill (27 Apr) and the KPO goes to the EC on 30 Apr."
    return t


def fiscal_risk(R):
    t = "Ratings: S&P A- stable, Fitch A- stable (affirmed 19 Mar), Moody's A2 stable (review 30 Apr). "
    if ge(R, '2021-04-06'):
        t = "Ratings: S&P A- stable (no new report on its 2 Apr date; research update 5 Apr: deficit 5.5% of GDP in 2021), Fitch A- stable (19 Mar), Moody's A2 stable (review 30 Apr). "
    if ge(R, '2021-04-26'):
        t += "MoF 23 Apr sale: PLN 7.00bn (maximum of 5-7bn) vs 8.32bn demand plus 0.79bn additional; PS1026 0.915%, DS1030 1.556%, OK0423 0.045%. "
    if ge(R, '2021-04-09'):
        t += "MoF 8 Apr sale: PLN 5.00bn (top of 3-5bn) vs 7.59bn demand (cover 1.52) plus 0.41bn additional; OK0423 0.049%, PS1026 0.913%, DS1030 1.555%. "
    else:
        t += "MoF 25 Mar sale: PLN 6.00bn vs 11.84bn demand plus 0.91bn additional; PS1026 0.875%, DS1030 1.489%. "
    t += "NBP purchases: ~PLN 113bn of POLGB and guaranteed bonds since March 2020"
    if ge(R, '2021-04-30'):
        t += "; 14 Apr 5.39bn and 29 Apr 5.0bn (maximum; DS1030 3.0bn): 10.4bn in April, programme ~124bn."
    elif ge(R, '2021-04-15'):
        t += "; 14 Apr: 5.39bn (incl. 0.55bn BGK), the largest since June 2020, programme 118.8bn" + ("; a second April operation on 29 Apr confirmed (23 Apr)." if ge(R, '2021-04-26') else ".")
    else:
        t += "; next operation 14 Apr (optional 29 Apr)." if ge(R, '2021-04-01') else "."
    return t


def backdrop(R):
    return f"{PLD.get(R, '')} Abroad: {GD.get(R, '')}".strip()


# ---------------------------------------------------------------- calendar
def plan(R):
    if not ge(R, '2021-04-01'):
        return ("MoF annual calendar: auction slots 8 Apr and 23 Apr (sale or switch); the Q2 and April plans are due ~31 Mar. "
                "March: switch 4 Mar (3.56bn sold), sale 25 Mar (6.00bn + 0.91bn additional). No T-bills (last one matures 31 Mar).")
    t = ("MoF Q2 plan (31 Mar): 3-5 sale auctions for PLN 20-35bn and 1-3 switches in May-June; April: sales on 8 Apr (PLN 3-5bn) and 23 Apr (5-8bn) "
         "in OK0423, PS1026, WZ1126, DS1030, WZ1131 (plus possibly WS/IZ lines), no switch, no T-bills.")
    if ge(R, '2021-04-07'):
        t += " 8 Apr offer (6 Apr): OK0423/PS1026/WZ1126/DS1030/WZ1131, PLN 3-5bn."
    if ge(R, '2021-04-09'):
        t += " 8 Apr result: 5.00bn sold vs 7.59bn demand + 0.41bn additional."
    if ge(R, '2021-04-22'):
        t += " 23 Apr offer (21 Apr): the same five lines, PLN 5-7bn."
    if ge(R, '2021-04-26'):
        t += " 23 Apr result: 7.00bn vs 8.32bn demand + 0.79bn additional; PS0421 (~11.9bn) redeemed 25 Apr."
    if ge(R, '2021-04-23'):
        t += " OG0423: 0.50bn non-market issue (22 Apr), not an auction."
    if ge(R, '2021-04-28'):
        t += " BGK FPC sales: 31 Mar 2.69bn, 15 Apr 1.73bn, 27 Apr 3.04bn."
    elif ge(R, '2021-04-16'):
        t += " BGK FPC sales: 31 Mar 2.69bn, 15 Apr 1.73bn."
    elif ge(R, '2021-04-01'):
        t += " BGK FPC sale 31 Mar: 2.69bn (+0.09bn)."
    return t


def timing(R):
    t = ("Two sales in April and no switch: supply is light against PS0421 (25 Apr) and OK0521 (25 May) redemptions and NBP purchases (14 Apr, optional 29 Apr). "
         "The auction-cycle statistics use every auction from 24 Aug 2020 to the cut-off, a window dominated by the Q1 2021 sell-off.")
    if ge(R, '2021-04-09'):
        t += " Covers: 25 Mar 1.97, 8 Apr 1.52" + (", 23 Apr 1.19 (maximum sold)." if ge(R, '2021-04-26') else ".")
    return t


EVENTS = [  # (known_from_R, event)
    ('2021-03-31', A('2021-03-31', 'Data', 'GUS March flash CPI', '2.9% expected.', 'GUS calendar')),
    ('2021-03-31', A('2021-03-31', 'Plan', 'MoF Q2 and April supply plans', '', 'MoF practice')),
    ('2021-03-31', A('2021-04-01', 'Data', 'Manufacturing PMI (March)', '', 'IHS Markit calendar')),
    ('2021-03-31', A('2021-04-02', 'Data', 'US March payrolls', 'Polish market closed (Good Friday).', 'BLS calendar')),
    ('2021-03-31', A('2021-04-02', 'Rating', 'S&P review of Poland (A-, stable)', 'After the close.', 'MoF rating calendar (press)')),
    ('2021-03-31', A('2021-04-07', 'MPC', 'MPC decision (one-day meeting)', 'Hold expected.', 'NBP 2021 schedule')),
    ('2021-04-01', A('2021-04-08', 'Auction', 'MoF sale auction PLN 3-5bn', 'Offer 2 days before.', 'MoF April plan, 31 Mar')),
    ('2021-04-07', A('2021-04-09', 'MPC', 'Glapinski press conference', '15:00.', 'NBP, 6 Apr')),
    ('2021-03-31', A('2021-04-13', 'Data', 'US March CPI', '', 'BLS calendar')),
    ('2021-04-01', A('2021-04-14', 'NBP', 'NBP outright bond purchase', 'Settles 16 Apr.', 'NBP April schedule, 31 Mar')),
    ('2021-03-31', A('2021-04-15', 'Data', 'GUS final March CPI', '', 'GUS calendar')),
    ('2021-04-14', A('2021-04-15', 'Auction', 'BGK FPC sale', 'FPC0328/FPC0733/FPC1140, min PLN 1bn.', 'BGK, 13 Apr')),
    ('2021-03-31', A('2021-04-16', 'Data', 'NBP core inflation (March)', '', 'NBP calendar')),
    ('2021-03-31', A('2021-04-21', 'Data', 'GUS March wages, industry, PPI', '', 'GUS calendar')),
    ('2021-03-31', A('2021-04-22', 'Data', 'GUS March retail sales', '', 'GUS calendar')),
    ('2021-03-31', A('2021-04-22', 'CB', 'ECB decision', 'No change expected.', 'ECB calendar')),
    ('2021-04-01', A('2021-04-23', 'Auction', 'MoF sale auction PLN 5-8bn', 'Offer 2 days before.', 'MoF April plan, 31 Mar')),
    ('2021-04-22', A('2021-04-23', 'Auction', 'MoF sale auction PLN 5-7bn (final offer)', 'OK0423, PS1026, WZ1126, DS1030, WZ1131.', 'MoF offer, 21 Apr')),
    ('2021-03-31', A('2021-04-25', 'Cash flow', 'PS0421 redemption', '', 'bond terms')),
    ('2021-03-31', A('2021-04-27', 'CB', 'MNB decision', '', 'MNB calendar')),
    ('2021-04-26', A('2021-04-27', 'Auction', 'BGK FPC sale (moved from 23 Apr)', '', 'BGK')),
    ('2021-03-31', A('2021-04-28', 'CB', 'FOMC decision (27-28 Apr)', '20:00 Warsaw; hold expected.', 'Fed calendar')),
    ('2021-03-31', A('2021-04-29', 'Court', 'CJEU ruling on CHF loans (C-19/20)', '', 'CJEU, 26 Mar')),
    ('2021-04-26', A('2021-04-29', 'NBP', 'NBP outright bond purchase', 'Confirmed 23 Apr; settles 4 May.', 'NBP, 23 Apr')),
    ('2021-03-31', A('2021-04-29', 'Data', 'US Q1 GDP (advance)', '', 'BEA calendar')),
    ('2021-03-31', A('2021-04-30', 'Data', 'GUS April flash CPI', '', 'GUS calendar')),
    ('2021-03-31', A('2021-04-30', 'Rating', "Moody's review of Poland (A2, stable)", 'After the close.', 'MoF rating calendar (press)')),
    ('2021-03-31', A('2021-04-30', 'Index', 'TBSP.Index periodic portfolio change', 'Effective after the 30 Apr session.', 'GPW Benchmark rules')),
    ('2021-03-31', A('2021-05-05', 'MPC', 'MPC decision', '', 'NBP 2021 schedule')),
    ('2021-04-12', A('2021-05-11', 'Court', 'Supreme Court full Civil Chamber on CHF loans (moved from 13 Apr)', '', 'Supreme Court, 9 Apr')),
]


def events(R):
    ev = [e for k, e in EVENTS if ge(R, k)]
    if ge(R, '2021-04-12'):
        ev = [e for e in ev if e['title'] != 'Supreme Court full Civil Chamber on CHF loans']
    if ge(R, '2021-04-22'):
        ev = [e for e in ev if e['title'] != 'MoF sale auction PLN 5-8bn']
    if ge(R, '2021-04-26'):
        ev = [e for e in ev if not (e['date'] == '2021-04-23' and e['type'] == 'Auction')]
    return sorted(ev, key=lambda e: e['date'])


# ---------------------------------------------------------------- core markets
BCP = GL['baseline']['core_policy']


def core_policy(R):
    ft, bp = fra_txt(R)
    cp = {'Poland': dict(bank='NBP', rate=0.10, rate_disp='0.10', last=("held 7 Apr 2021 (0.10%)" if ge(R, '2021-04-08') else "held 3 Mar 2021 (0.10%; cut 28 May 2020)"),
                         next=("5 May 2021" if ge(R, '2021-04-08') else "7 Apr 2021"), stance="On hold; asset purchases continue; Governor: no hikes this term",
                         tone='wait', pricing=f"FRA 9x12 ~{bp}bp over WIBOR 3M ({dm(CUT[R])} close)")}
    for k in ('Euro area', 'United States', 'United Kingdom', 'Czechia', 'Hungary', 'Romania'):
        cp[k] = dict(BCP[k])
    cp['Euro area']['pricing'] = GL['ecb_pricing'].get(R, cp['Euro area']['pricing'])[:160]
    cp['United States']['pricing'] = GL['fed_pricing_by_R'].get(R, cp['United States']['pricing'])[:160]
    if ge(R, '2021-04-23'):
        cp['Euro area'].update(last="held 22 Apr 2021 (DFR -0.50%); PEPP pace kept 'significantly higher'", next="10 Jun 2021",
                               stance="On hold; Lagarde: tapering not discussed")
    if ge(R, '2021-04-28'):
        cp['Hungary'].update(last="held 27 Apr 2021 (0.60%); bond-buying envelope raised by HUF1tn to HUF3tn", next="25 May 2021")
    if ge(R, '2021-04-29'):
        cp['United States'].update(last="held 28 Apr 2021 (0-0.25%, unanimous; QE $120bn/month)", next="15-16 Jun 2021",
                                   stance="On hold; Powell: not yet time to discuss tapering")
    return {'_replace': True, '_value': cp}


def core_cpi(R):
    c = {'Poland': cpi(R) | dict(m=cpi(R)['m'].split(' (')[0])}
    c['Euro area'] = dict(v=1.3, m="Mar flash (core 0.9)") if ge(R, '2021-04-01') else dict(v=0.9, m="Feb (core 1.1)")
    if ge(R, '2021-04-19'):
        c['Euro area'] = dict(v=1.3, m="Mar final (core 0.9)")
    c['United States'] = dict(v=2.6, m="Mar (core 1.6)") if ge(R, '2021-04-14') else dict(v=1.7, m="Feb (core 1.3)")
    c['United Kingdom'] = dict(v=0.7, m="Mar") if ge(R, '2021-04-22') else dict(v=0.4, m="Feb (core 0.9)")
    c['Czechia'] = dict(v=2.3, m="Mar") if ge(R, '2021-04-14') else dict(v=2.1, m="Feb")
    c['Hungary'] = dict(v=3.7, m="Mar") if ge(R, '2021-04-12') else dict(v=3.1, m="Feb")
    c['Romania'] = dict(v=3.16, m="Feb")
    return {'_replace': True, '_value': c}


def core_text(R):
    v = RS[R]
    sp = f"{v['pl_bund_10y']}bp" if v['pl_bund_10y'] is not None else "n/a (table reprinted)"
    return (f"Regime: {GD.get(R, '')} The NBP holds 0.10% with bond purchases, the ECB -0.50% with PEPP, the Fed 0-0.25% with $120bn/month QE. "
            f"Poland's 5Y CDS {v['cds5y']}bp and the 10Y spread to Bunds {sp} (Santander, {dm(CUT[R])} close).")


# ---------------------------------------------------------------- audit
def audit_updates(R):
    mof_asof = ("23 Apr 2021 sale" if ge(R, '2021-04-26') else "8 Apr 2021 sale" if ge(R, '2021-04-09') else "25 Mar 2021 sale")
    return {
        "MoF auctions & switch results": dict(as_of=mof_asof, published=("auction days (8 Apr result 12:45, additional sale 16:36; 23 Apr result by 18:40)" if ge(R, '2021-04-26') else
                                                         "auction days (8 Apr result 12:45, additional sale 16:36)" if ge(R, '2021-04-09') else "auction days (results published on the auction day)"),
                                              source="MoF wholesale-bond database (Obligacje_Hurtowe); PAP/ISBnews same-day reports",
                                              note="April plan (31 Mar 15:18): two sales, no switch, no T-bills. Offers used only from their first dated mention (6 Apr, 21 Apr). OB/OG non-market issues are not auctions."),
        "NBP rates, MPC comments, 2021 MPC schedule": dict(as_of=("7 Apr 2021 decision (hold); comments to " + dm(CUT[R])) if ge(R, '2021-04-08') else "3 Mar 2021 decision (hold); comments to " + dm(CUT[R]),
                                                           published=f"<= {dm(RS[R]['C'] if R == '2021-03-31' else CUT[R])}", source="NBP/MPC communiques via PAP Biznes; press interviews (first dated mention)",
                                                           note="Minutes of the 7 Apr meeting are not out by the cut-off (NBP publishes them after the next meeting)."),
        "CPI, core CPI, activity, NBP projection": dict(as_of=("Mar 2021 CPI final + core; March activity" if ge(R, '2021-04-22') else "Mar 2021 CPI" if ge(R, '2021-04-01') else "Feb 2021 CPI"),
                                                        published="GUS/NBP release days (10:00 / 14:00)", source="GUS, NBP (via PAP Biznes)", note="NBP March 2021 projection (8 Mar)."),
        "NBP bond purchases (structural OMO)": dict(as_of=("29 Apr 2021 operation" if ge(R, '2021-04-30') else "14 Apr 2021 operation" if ge(R, '2021-04-15') else "17 Mar 2021 operation"),
                                                    published="operation days (results ~14:30-15:20)", source="NBP communiques via PAP Biznes",
                                                    note="April schedule published 31 Mar: 14 Apr, optional 29 Apr (confirmed 23 Apr 13:01)."),
        "Index portfolios": (dict(as_of="31 Mar 2021 change (holdings 26 Mar)", published="29 Mar 2021 (communique, PDF 18:06)",
                                  note="TBSP.Index only (no sub-indices in 2021): DS1021 leaves (16 bonds); DS1030 and OK0423 units up. 1-3Y/1-4Y are rule-based replicas."
                                       + (" The 30 Apr change (communique 28 Apr 17:24: PS1026 enters; DS1030, OK0423 units up) takes effect after the 30 Apr session and is quoted in text only." if ge(R, '2021-04-29') else ""))
                             if ge(R, '2021-04-01') else dict(as_of="26 Feb 2021 change", published="24 Feb 2021", note="TBSP.Index only; 1-3Y/1-4Y are rule-based replicas. The 31 Mar change (communique 29 Mar) takes effect after the 31 Mar session.")),
        "WZ coupons": dict(as_of=f"coupons in force at {dm(CUT[R])} 2021", published="MoF rate notices (20 Nov 2020, 20 Jan 2021)",
                           note="All WZ lines pay 0.25% (May/Nov lines from 25 Nov 2020, Jan/Jul lines from 25 Jan 2021); no reset in April (next 25 May for May/Nov lines)."),
        "Ratings & 2021 review calendar": dict(as_of=f"to {dm(CUT[R])}", published="agency releases", source="S&P, Fitch, Moody's, JCR; PAP",
                                               note="S&P A-/stable (no new report on 2 Apr), Fitch A-/stable (19 Mar), Moody's A2/stable (review 30 Apr after the close)."),
        "Central banks (ECB, Fed, BoE, CNB, MNB, NBR), peer CPI": dict(as_of=f"decisions and prints published by {dm(CUT[R])}", published="release dates",
                                                                     source="ECB, Fed, BoE, CNB, MNB, NBR; Eurostat, BLS, ONS, CZSO, KSH, INS; PAP Biznes; Santander daily",
                                                                     note="No market probability quotes found for 2021 (Fed/ECB/BoE pricing described qualitatively)."),
    }


def new_facts(R):
    win = {r['R']: r for r in json.load(open(REPO / 'data/snapshots/_inputs/2021-master/calendar_2021.json'))['reports']}[R]
    lab = dm(win['window_from']) if win['window_from'] == win['window_to'] else f"{dm(win['window_from'])}-{dm(win['window_to'])}"
    return dict(input=f"New facts {lab} 2021", as_of=lab, published=lab,
                source="PAP Biznes feed (strefainwestorow.pl), MoF (gov.pl), NBP, GUS, BGK (ISBnews), GPW Benchmark, Santander Bank Polska daily, ECB/Fed/MNB, Eurostat, BLS, rating agencies",
                note="Facts placed in the window they were first published (Warsaw time); PAP digest times are upper bounds.")


def quasi_tk(R):
    sup = "BGK sold PLN 2.69bn of FPC on 31 Mar (FPC0328/FPC0733/FPC1140) plus 0.09bn additional; 2021 FPC cap PLN 33.2bn."
    if ge(R, '2021-04-16'):
        sup = "BGK FPC sales: 31 Mar 2.69bn, 15 Apr 1.73bn (+0.13bn)" + (", 27 Apr 3.04bn (+0.07bn)" if ge(R, '2021-04-28') else "") + "; 2021 cap PLN 33.2bn."
    if not ge(R, '2021-04-01'):
        sup = "BGK FPC sale on 31 Mar (FPC0328/FPC0733/FPC1140, min PLN 1bn); FPC0328 launched 10 Mar (5.23bn); 2021 FPC cap PLN 33.2bn."
    nbp = " The NBP buys FPC lines in its outright operations (14 Apr: FPC0328 0.25bn, FPC0630 0.30bn)." if ge(R, '2021-04-15') else " The NBP buys FPC/PFR lines in its outright operations."
    return ["<b>FPC fixed lines trade ~{lo}-{hi}bp over the POLGB curve</b> (average {avg}bp); widest ASW {widest} at {widest_asw}bp. Same State Treasury guarantee as POLGBs.",
            "<b>Best pickup: {best}</b> ({best_sp}bp vs POLGB). For buy-and-hold books the guarantee makes the pickup attractive; Catalyst liquidity is the cost." + nbp,
            "<b>Supply:</b> " + sup,
            "<b>Use auctions, not Catalyst:</b> trades are small retail lots; PFR lines barely trade (listed without a price)."]


def day(R):
    d = dict(policy=spolicy(R),
             facts=dict(policy=policy(R),
                        macro=dict(cpi=cpi(R), projection_text=projection(R), fiscal_text=fiscal(R), fiscal_risk_text=fiscal_risk(R), backdrop_text=backdrop(R)),
                        calendar=dict(plan_text=plan(R), timing_text=timing(R), events=events(R)),
                        core_policy=core_policy(R), core_cpi=core_cpi(R), core_text=core_text(R)),
             audit_updates=audit_updates(R), new_facts_audit=new_facts(R), quasi_takeaways=quasi_tk(R))
    oa = ops_add(R)
    if oa:
        d['mof_ops_add'] = oa
    if R == '2021-04-06':
        d['settlement_note'] = "normal T+2 (no Polish session on 2 Apr, Good Friday, and 5 Apr, Easter Monday); WIBOR and NBP were also fixed on 2 Apr, but the report uses the 1 Apr cut-off levels"
    return d


if __name__ == '__main__':
    out = {R: day(R) for R in DAYS}
    json.dump(out, open(IN / 'tools/facts_days.json', 'w'), indent=1, ensure_ascii=False)
    for R in DAYS:
        print(R, len(out[R]['facts']['calendar']['events']), 'ops', len(out[R].get('mof_ops_add', [])), out[R]['facts']['policy']['pricing_text'][:90])
