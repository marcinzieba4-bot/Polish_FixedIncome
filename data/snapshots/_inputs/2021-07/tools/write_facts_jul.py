"""Per-day point-in-time narrative for the 30 Jun (entry seed) and 1-30 Jul 2021 reports -> jul/facts_days.json
(merged into the day specs by build_specs_jul.py; the 30 Jun entry is the seed's day part and, via facts_base(), its base.facts).
Every statement sits in the window in which it was first published (research/facts_*.json, notes_*.md):
  MoF: July plan 30 Jun (R 1 Jul); 9 Jul switch offer PAP 7 Jul 15:05 (R 8 Jul), results PAP 9 Jul (R 12 Jul);
       23 Jul sale offer ISBnews 21 Jul 15:27 (R 22 Jul), results PAP 23 Jul 11:40 (R 26 Jul).
  MPC 8 Jul: statement 18:15 (R 9 Jul); Glapinski conference and June minutes 9 Jul (R 12 Jul); Inflation Report 12 Jul (R 13 Jul).
  NBP outright purchase 16 Jul (R 19 Jul). WZ0124/WZ0126 coupon 0.25% (MoF 22 Jul, R 23 Jul), applied from the 26 Jul close (R 27 Jul).
  GPW Benchmark communique for the 30 Jul change: 28 Jul (R 29 Jul), text only (the change takes effect in August's first report).
MoF rows (mof_ops_add) come from the 2021 master database (same-day release confirmed by PAP for 9 and 23 Jul; the 1 Jul OB row is a
non-market transfer, not an auction)."""
import copy
import json
import pathlib

SP = pathlib.Path('/tmp/claude-0/s/796656449330/scratchpad')
REPO = pathlib.Path('/home/user/Polish_FixedIncome')
FX = json.load(open(SP / 'agent_jul_fix/fixings.json'))['by_date']
CV = json.load(open(SP / 'agent_jul_curves/curves.json'))
P1 = json.load(open(SP / 'agent_jul_plfacts1/facts.json'))
P2 = json.load(open(SP / 'agent_jul_plfacts2/facts.json'))
G1 = json.load(open(SP / 'agent_jul_global1/facts.json'))
G2 = json.load(open(SP / 'agent_jul_global2/facts.json'))
MOF = json.load(open(REPO / 'data/snapshots/_inputs/2021-master/mof_operations_master.json'))
CAL = [r for r in json.load(open(REPO / 'data/snapshots/_inputs/2021-master/calendar_2021.json'))['reports'] if '2021-06-30' <= r['R'] <= '2021-07-30']
DAYS = [r['R'] for r in CAL]
CUT = {r['R']: r['C'] for r in CAL}
WIN = {}
for r in CAL:
    a, b = r['window_from'], r['window_to']
    f = lambda d: f"{int(d[8:])} {'Jun' if d[5:7] == '06' else 'Jul'}"
    WIN[r['R']] = f(a) if a == b else (f"{int(a[8:])}-{f(b)}" if a[5:7] == b[5:7] else f"{f(a)}-{f(b)}")
WK_PL = {**P1['digest'], **P2['digest']}
AB = {**G1['digest'], **G2['digest']}
GLOB = {**G1['glob'], **G2['glob']}
FEDP = {**G1['fed_pricing_by_R'], **G2['fed_pricing_by_R']}
ECBP = {**G1['ecb_pricing'], **G2['ecb_pricing']}
BOEP = {**G1['boe_pricing'], **G2['boe_pricing']}


def ge(R, d):
    """R on/after the report date d ('MM-DD' within 2021)."""
    return R >= '2021-' + d


def latest(dct, R):
    k = max([kk for kk in dct if ge(R, kk)], default=None)
    return dct[k] if k else None


def lab(C):
    return f"{int(C[8:])} {'Jun' if C[5:7] == '06' else 'Jul'}"


A = lambda d, ty, ti, no='', sd='': dict(date=d, type=ty, title=ti, note=no, source_date=sd)

# ------------------------------------------------------------------ MoF texts
SW_TXT = (" 9 Jul switch: PLN 5.47bn sold (OK0423 0.48bn at 0.394%, PS1026 1.61bn at 1.375%, WZ1126 1.45bn, WZ1131 1.87bn, DS0432 0.06bn) vs 5.25bn bought back"
          " (PS0721 3.66bn, DS1021 0.78bn, PS0422 0.81bn); ~76% of 2021 borrowing needs financed.")
SALE_TXT = (" 23 Jul sale: the maximum PLN 6.50bn sold at 8.83bn demand (cover 1.36; PS1026 4.59bn at 1.126%, OK0423 0.33bn at 0.322%, DS0432 at 1.687%,"
            " WZ1126 0.80bn, WZ1131 0.43bn) plus 0.29bn in the additional sale; ~79% of 2021 needs financed.")

REGIME = {
 '06-30': "Regime: Delta worries vs record US equities; UST10 ~1.48%, Bund ~-0.18%; Brent ~$75 before OPEC+; the Fed's June dots brought hikes forward to 2023 while the CNB (0.50%) and MNB (0.90%) have started hiking; ",
 '07-01': "Regime: EZ flash HICP 1.9% (core 0.9%) and a Delta-driven bond rally (UST10 ~1.45%, Bund ~-0.20%); ",
 '07-05': "Regime: US payrolls +850k with 5.9% unemployment did not move the Fed path; UST10 1.44%, Bund ~-0.23%; OPEC+ deadlock; ",
 '07-07': "Regime: a growth scare (ISM services, ZEW) pulled UST10 to 1.37% and Bund to ~-0.27%; OPEC+ talks collapsed; ",
 '07-08': "Regime: FOMC minutes - taper conditions may be met 'somewhat earlier'; UST10 ~1.32%, the lowest since February; ",
 '07-09': "Regime: the ECB adopted a symmetric 2% target (8 Jul) amid a risk-off day (UST10 below 1.25% intraday, Bund ~-0.31%); ",
 '07-12': "Regime: the PBoC cut the RRR by 50bp and markets rebounded (UST10 ~1.36%, Bund ~-0.29%); Lagarde flags new guidance on 22 Jul; ",
 '07-14': "Regime: US June CPI 5.4% (core 4.5%) lifted UST10 to 1.41% and the dollar; ~90% priced for a Fed hike by December 2022; ",
 '07-15': "Regime: Powell - 'substantial further progress' still a ways off; UST10 1.36%; UK CPI 2.5%; ",
 '07-16': "Regime: Powell's testimony and Delta pulled UST10 to 1.30%; a May 2022 BoE hike priced after Saunders; ",
 '07-19': "Regime: OPEC+ agreed +0.4m b/d a month from August; UST10 ~1.30%; OIS price no ECB hike for three years; ",
 '07-20': "Regime: a Delta sell-off - Stoxx 600 -2.4%, UST10 1.19% (lowest since February), Brent -6.8%; ",
 '07-21': "Regime: risk rebound after Monday's rout; UST10 ~1.22%, Bund ~-0.43%; December 2022 Fed lift-off priced (68%); ",
 '07-22': "Regime: risk-on continued, UST10 back to 1.29%; the ECB decides on 22 Jul with new forward guidance; ",
 '07-23': "Regime: the ECB's new guidance (no hike until inflation reaches 2% well ahead of the horizon and durably) - no hike priced before 2024; EUR/USD at a 3-month low; ",
 '07-26': "Regime: EZ flash PMIs at 20-year highs; US indices at records; UST10 1.29%; CBR +100bp; ",
 '07-27': "Regime: a China/Hong Kong rout on regulation (HS Tech -6.5%); UST10 1.28%; FOMC on Wednesday; ",
 '07-28': "Regime: the MNB hiked 30bp to 1.20% (monthly steps to follow); bonds bid (UST10 1.24%, Bund -0.44%); ",
 '07-29': "Regime: the Fed held (28 Jul), noting 'progress' toward its goals while Powell sees hikes 'clearly a ways away'; UST10 1.26%; ",
 '07-30': "Regime: US Q2 GDP +6.5% saar (8.5% expected) and a weaker dollar after the FOMC; German July HICP 3.1%; UST10 ~1.26%; ",
}

BANK = {
 '06-30': "Millennium (29 Jun) sees a first hike in Q4 2021 (0.25% end-2021, 0.75% end-2022); PKO and S&P see mid-2022 under the new MPC, QE ending first.",
 '07-01': "June flash CPI below consensus cooled hike pricing; Gatnar repeats his 15bp call, Zubelewicz: a 1.5% rate would be understandable.",
 '07-05': "Glapiński (Salon24/FT, 2-4 Jul): inflation transitory, no reaction before autumn, perhaps mid-2022.",
 '07-07': "PFR TFI (6 Jul): hike pricing back to pre-flash levels; the 10Y spread to Bunds ~195bp.",
 '07-08': "EC (7 Jul) lifts Poland's 2021 HICP forecast to 4.2%; the MPC decides on 8 Jul with the July projection (hold expected).",
 '07-09': "Pekao (8 Jul): FRAs price ~10bp of hikes by end-2021 and ~75bp in 2022.",
 '07-12': "Glapiński (9 Jul): three conditions for tightening, QE ends first, no hurry; CPI above 3.5% only in 2021; June minutes: a 15bp hike motion was rejected.",
 '07-13': "NBP survey of experts (12 Jul): reference rate 0.42% at end-2022; Szpunar: QE running after hikes would be inconsistent.",
 '07-14': "BofA (13 Jul): first NBP hike in March 2022; ING: hike expectations are fading and no net SPW supply supports spread compression.",
 '07-15': "Kightley (14 Jul): hiking now would be a big mistake; Ancyparowicz: a hike before January 2022 is uncertain, the November projection is key.",
 '07-16': "Kochalski (15 Jul): inflation 'under control'; banks see a July CPI rebound with upside risks.",
 '07-20': "Łon (19 Jul): no change before the November projection.",
 '07-21': "Glapiński (DGP, 20 Jul): unwise to hike amid pandemic uncertainty.",
 '07-22': "Zubelewicz (Bloomberg, 21 Jul): a hike is needed; Glapiński (20 Jul): unwise to hike now.",
 '07-23': "Glapiński (Sejm, 22 Jul): inflation transitory, driven by external factors; June voting record: Gatnar, Hardt and Zubelewicz for +15bp (3-7).",
 '07-27': "Łon (26 Jul): rates may stay low for longer; PAP weekly: hike pricing has cooled, July flash CPI consensus 4.7%.",
 '07-28': "PKO (27 Jul): 2Y toward 0.30% and 10Y toward 1.50% short term; Santander: PLN weaker above 4.60 likely.",
 '07-30': "Gatnar (29 Jul): start normalisation with +15bp and aim at 2.5% CPI; the market is reviving hike hopes before Friday's July flash CPI (consensus 4.7%).",
}

RISK = {
 '06-30': "Risks: June flash CPI (30 Jun, consensus 4.6%), the MoF Q3/July plans (30 Jun), the 8 Jul MPC and July projection; 5Y near 1.50% after a hawkish-leaning June.",
 '07-01': "June flash CPI surprised lower (4.4%) and the 10Y rallied 16bp; risks: the 8 Jul MPC and projection, the 9 Jul switch, US payrolls (2 Jul).",
 '07-05': "Glapiński's FT interview pushes hikes to autumn at the earliest; risks: US data, OPEC+, the 8 Jul MPC and the 9 Jul switch.",
 '07-06': "Yields rose 5-6bp on the FT interview; risks: the 8 Jul MPC and projection, the 9 Jul switch, EUR/PLN near 4.50-4.52.",
 '07-08': "Risks: the MPC decision and July projection (8 Jul, statement late), Glapiński's conference and the 9 Jul switch.",
 '07-09': "The MPC held and the projection lifted 2021 CPI to 3.8-4.4%; risks: Glapiński (9 Jul 15:00), the June minutes and the 9 Jul switch.",
 '07-12': "Glapiński set three conditions and ruled out a quick move; risks: the Inflation Report (12 Jul), US CPI (13 Jul), Powell (14-15 Jul), the zloty above 4.55.",
 '07-14': "US CPI 5.4% lifted the dollar and EUR/PLN to 4.57; risks: Powell (14-15 Jul), final CPI (15 Jul), core CPI (16 Jul), the 16 Jul NBP purchase.",
 '07-16': "Final June CPI 4.4% confirmed; risks: core CPI (16 Jul), the zloty near 4.58 amid the CJEU dispute, June data from 19 Jul, the 23 Jul sale.",
 '07-19': "Core CPI fell to 3.5% and the NBP bought PLN 4.36bn; risks: June data (19-21 Jul), EUR/PLN near 4.60, the 22 Jul ECB and the 23 Jul sale.",
 '07-20': "A global Delta sell-off pulled the 10Y to 1.50%; risks: industry and PPI (20 Jul), retail (21 Jul), EUR/PLN above 4.59, the ECB (22 Jul), the 23 Jul sale.",
 '07-22': "The 23 Jul offer was trimmed to PLN 4.0-6.5bn; risks: the ECB (22 Jul), EUR/PLN near 4.60, the EC rule-of-law dispute.",
 '07-23': "Risks: the 23 Jul sale (PLN 4.0-6.5bn), the WZ Jan/Jul reset (0.25%), the zloty after the ECB's dovish guidance.",
 '07-26': "The sale went well (the maximum 6.5bn at cover 1.36); risks: the FOMC (28 Jul), the MNB (27 Jul), the Polish Deal tax package, July flash CPI (30 Jul).",
 '07-27': "Risks: the Polish Deal tax package (~PLN 8bn net cost), the MNB (27 Jul) and FOMC (28 Jul), the China sell-off, EUR/PLN near 4.60.",
 '07-29': "PAP moved its benchmarks (2Y DS1023, 10Y DS0432); the long end rose at month-end; risks: July flash CPI (30 Jul, consensus 4.7%), the MoF August plan (30 Jul).",
 '07-30': "SPW yields rose more than core markets as hike hopes revived; risks: July flash CPI (30 Jul, consensus 4.7%), the August plan, the 30 Jul index change.",
}

QE = {'06-30': "NBP QE PLN ~135.8bn nominal after the 16 Jun purchase (Treasuries 2.03bn incl. BGK 0.35bn); the July operation schedule is due end-June.",
      '07-01': "NBP July plan: one outright purchase on 16 Jul; QE PLN 135.8bn so far.",
      '07-13': "NBP July plan: one outright purchase on 16 Jul; QE PLN 135.8bn nominal (142.2bn cost, Inflation Report 12 Jul).",
      '07-19': "NBP bought PLN 4.36bn on 16 Jul (POLGBs 3.66bn: PS1024 2.33bn, DS0725 0.80bn; BGK 0.71bn) of up to 10bn offered; QE ~PLN 140.2bn."}

BGK = {'06-30': "BGK FPC tender on 30 Jun (FPC0328 and FPC0631, minimum PLN 1bn).",
       '07-01': "BGK sold PLN 1.43bn of FPC on 30 Jun plus 0.15bn additional.",
       '07-02': "BGK priced a EUR 500m 10Y FPC bond at 0.607% (1 Jul) after PLN 1.43bn of FPC on 30 Jun.",
       '07-05': "BGK raised the 2021 FPC cap to PLN 39.7bn (2 Jul) after a EUR 500m 10Y bond (1 Jul) and PLN 1.43bn on 30 Jun.",
       '07-13': "BGK offers FPC0328 and FPC0631 on 14 Jul (minimum PLN 1bn); PLN 27.0bn of FPC issued in 2021 so far.",
       '07-15': "BGK sold PLN 1.22bn of FPC on 14 Jul plus 0.16bn additional.",
       '07-27': "BGK offers at least PLN 1bn of FPC0328 and FPC0631 on 28 Jul.",
       '07-29': "BGK sold PLN 1.08bn of FPC on 28 Jul (demand 2.21bn) plus 0.08bn additional."}


def fra_text(R):
    C = CUT[R]; w = FX[C]['wibor']; fra = CV[R]['fra']
    x = round((fra['9x12'] - w['3m']) * 100 / 5) * 5
    pr = f"roughly {abs(x)}bp of NBP {'hikes' if x > 0 else 'cuts'}" if abs(x) >= 5 else "no net NBP move"
    return x, pr, (f"FRAs at the {lab(C)} close (1x4 {fra['1x4']:.2f}, 3x6 {fra['3x6']:.2f}, 6x9 {fra['6x9']:.2f}, 9x12 {fra['9x12']:.2f} vs WIBOR 3M {w['3m']:.2f}) "
                   f"price {pr} within 12 months.")


def mof_rows(R):
    C = CUT[R]
    return [o for o in MOF if '2021-06-30' <= o['date'] <= C]


def day(R):
    d = R[5:]
    C = CUT[R]
    x, pr, fra_s = fra_text(R)
    held = ge(R, '07-09')
    # ------------------------------------------------ policy
    if held:
        V = ["The MPC held the reference rate at 0.10% on 8 Jul (statement 18:15: the overshoot is temporary and supply-driven; QE continues);"
             " the July projection puts CPI at 3.8-4.4% in 2021, 2.5-4.1% in 2022 and 2.4-4.3% in 2023 (March central path 3.1% / 2.8% / 3.2%)."]
    else:
        V = ["The MPC held at 0.10% on 9 Jun (QE continues; the overshoot is seen as temporary); Glapiński (11 Jun): a hike only as a cycle if demand-driven inflation persists;"
             " the 8 Jul meeting brings the July projection."]
    V.append(latest(BANK, R))
    V.append(("June CPI 4.4% (final, 15 Jul; flash 4.4%)" if ge(R, '07-16') else ("June flash CPI 4.4% (30 Jun; 4.6% expected)" if ge(R, '07-01') else "May CPI 4.7% (June flash due 30 Jun, consensus 4.6%)"))
             + ("; core 3.5% (16 Jul), the lowest in a year" if ge(R, '07-19') else "; core 4.0% (May)") + ".")
    V.append(latest(QE, R))
    pricing = fra_s + " " + " ".join(v for v in V if v)
    nxt = "MPC next: 8 Sep" if held else "MPC next: 8 Jul"
    policy = dict(nbp_reference=0.10, next_mpc_label=nxt, pricing_text=pricing, risk_text=latest(RISK, R))
    # ------------------------------------------------ macro
    cpi = dict(v=4.4 if ge(R, '07-01') else 4.7,
               m=("Jun (GUS final, 15 Jul; +0.1% m/m)" if ge(R, '07-16') else ("Jun flash (GUS, 30 Jun; 4.6% expected)" if ge(R, '07-01') else "May (GUS final, 15 Jun; +0.3% m/m)"))
               + ("; core 3.5%" if ge(R, '07-19') else "; core 4.0% (May)"))
    if ge(R, '07-13'):
        proj = "NBP July projection (Inflation Report, 12 Jul): central CPI 4.2% / 3.3% / 3.4% (2021-23), GDP 5.0% / 5.4% / 5.3%; March: CPI 3.1% / 2.8% / 3.2%"
    elif held:
        proj = "NBP July projection (8 Jul, 50% bands): CPI 3.8-4.4% / 2.5-4.1% / 2.4-4.3% (2021-23), GDP ~5.0% / 5.4% / 5.3% (midpoints); March: CPI 3.1% / 2.8% / 3.2%"
    else:
        proj = "NBP March projection: central CPI 3.1% / 2.8% / 3.2% (2021-23), GDP 4.1% / 5.4% (2021-22); the July projection comes with the 8 Jul MPC"
    proj += "; Q1 GDP -0.9% y/y (+1.1% q/q)"
    proj += "; EC summer forecast (7 Jul): GDP 4.8% / 5.2%, HICP 4.2% / 3.1% (2021-22)" if ge(R, '07-08') else "; banks see 2021 GDP at 5.0-5.7%"
    proj += "; June wages +9.8% y/y, industry +18.4%, PPI 7.0%, retail +8.6%" if ge(R, '07-22') else ("; June wages +9.8% y/y, employment +2.8%" if ge(R, '07-20') else "")
    proj += "; IMF (27 Jul): GDP 4.6% / 5.2%" if ge(R, '07-28') else ""
    proj += "."
    fiscal = ("2021 budget: deficit cap PLN 82.3bn, gross borrowing needs PLN 283.6bn"
              + ("; central budget surplus PLN 28bn after June (29 Jul)" if ge(R, '07-30') else ("; PM (19 Jul): surplus above PLN 25bn after June" if ge(R, '07-20') else "; surplus PLN 9.4bn after May"))
              + ("; Polish Deal tax package (26 Jul): reliefs ~PLN 20bn, net budget cost ~PLN 8bn" if ge(R, '07-27') else "; Polish Deal tax changes under coalition debate")
              + ("; State Treasury debt PLN 1,133.6bn at end-June" if ge(R, '07-21') else "")
              + ".")
    fin = latest({'06-30': "~75% of 2021 borrowing needs financed after the 24 Jun switch; budget accounts ~PLN 126bn (end-May)",
                  '07-01': "~75% financed; ~PLN 148bn of cash (MoF, 30 Jun)",
                  '07-09': "~75% financed; budget accounts PLN 146.8bn and marketable domestic debt PLN 761.6bn at end-June (MoF, 8 Jul)",
                  '07-12': "budget accounts PLN 146.8bn at end-June (MoF, 8 Jul)"}, R)
    rat = "Moody's A2 stable, S&P A- stable, Fitch A- stable (all affirmed in the spring round); next scheduled reviews: Fitch 27 Aug, S&P 1 Oct, Moody's 29 Oct."
    frisk = f"{fin}; non-residents held PLN 120.2bn of domestic SPW in May (14.9%). {rat}"
    if ge(R, '07-12'):
        frisk = frisk.replace(" " + rat, SW_TXT.rstrip('.') + ". " + rat)
    if ge(R, '07-26'):
        frisk = frisk.replace(SW_TXT.rstrip('.') + ". ", SALE_TXT.rstrip('.') + ". ")
    base = (("The NBP held at 0.10% on 8 Jul (July projection: CPI 3.8-4.4% in 2021)" if held else "The NBP held at 0.10% on 9 Jun (decision 8 Jul)")
            + "; June CPI 4.4% y/y" + ("" if ge(R, '07-16') else " (flash)") if ge(R, '07-01') else "The NBP held at 0.10% on 9 Jun (next decision 8 Jul); May CPI 4.7% y/y")
    base += "; Q1 GDP -0.9% y/y. Ratings: Moody's A2, S&P A-, Fitch A- (all stable)."
    macro = dict(cpi=cpi, projection_text=proj, fiscal_text=fiscal, fiscal_risk_text=frisk,
                 backdrop_text=base + " " + WK_PL[R] + " Abroad: " + AB[R])
    # ------------------------------------------------ calendar
    plan = ("MoF Q3 plan (30 Jun): 1-2 sale auctions for PLN 4-13bn and 3-4 switches buying back 2021-22 maturities. July plan (30 Jun): a switch on 9 Jul (sells OK0423, PS1026,"
            " WZ1126, WZ1131 and DS0432; buys back PS0721, DS1021 and PS0422) and a sale on 23 Jul (PLN 4-8bn in the same lines, possibly other WS or IZ); no T-bills."
            if ge(R, '07-01') else
            "MoF June plan: two switches only (11 and 24 Jun, buying back PS0721, DS1021 and PS0422; no sales, no T-bills); the Q3 and July plans are due 30 Jun."
            " 24 Jun switch: PLN 4.11bn sold vs 3.93bn bought back; ~75% of 2021 needs financed.")
    if R in ('2021-07-08', '2021-07-09'):
        plan += " 9 Jul switch offer (7 Jul): sells OK0423, PS1026, WZ1126, WZ1131 and DS0432; buys back PS0721, DS1021 and PS0422."
    if ge(R, '07-12'):
        plan += SW_TXT
    if R in ('2021-07-22', '2021-07-23'):
        plan += " 23 Jul offer (21 Jul): PLN 4.0-6.5bn of OK0423, PS1026, WZ1126, WZ1131 and DS0432 (top of the plan range cut by 1.5bn)."
    if ge(R, '07-26'):
        plan += SALE_TXT + " PS0721 was redeemed on 26 Jul."
    plan += " " + latest(BGK, R)
    if ge(R, '07-29'):
        plan += " GPW Benchmark communique (28 Jul) for the 30 Jul TBSP change: no entries or exits (PS1026, OK0423 and PS0422 units updated). The August plan is due 30 Jul."
    left = [s for s, need in (('9 Jul (switch)', '07-09'), ('23 Jul (sale)', '07-23')) if not ge(R, need) or R == f'2021-{need}']
    timing = ((f"Remaining July operations: {', '.join(left)}. " if left else "July supply is done (the 9 Jul switch, net +0.22bn, and the 23 Jul sale, PLN 6.79bn incl. the additional sale); the August plan is due 30 Jul. ")
              + ("Next MPC 8 Sep (non-decision meeting 24 Aug): the MPC majority waits for the November projection." if held else "MPC 8 Jul with the July projection: a hold is expected."))
    ev = []
    if not ge(R, '07-01'):
        ev += [A('2021-06-30', 'Data', 'GUS June flash CPI', 'Consensus 4.6%.', 'GUS calendar; PAP weekly 28 Jun'),
               A('2021-06-30', 'Index', 'TBSP.Index periodic portfolio change', 'Effective after the session.', 'GPW Benchmark'),
               A('2021-06-30', 'Auction', 'BGK FPC tender', 'FPC0328, FPC0631, minimum PLN 1bn.', 'BGK, 28 Jun')]
    ev += [A('2021-07-01', 'Data', 'Manufacturing PMI (June)', 'Consensus 57.5.', 'IHS Markit calendar')]
    if not held:
        ev.append(A('2021-07-08', 'MPC', 'MPC decision with the July projection', 'Hold expected.', 'NBP 2021 schedule'))
    ev += [A('2021-07-09', 'Auction', 'MoF switch auction', 'Sells OK0423, PS1026, WZ1126, WZ1131, DS0432; buys back PS0721, DS1021, PS0422.' if ge(R, '07-01') else 'Annual calendar slot.',
             'MoF offer, 7 Jul' if ge(R, '07-08') else ('MoF July plan, 30 Jun' if ge(R, '07-01') else 'MoF 2021 calendar')),
           A('2021-07-09', 'MPC', 'Glapiński press conference; June MPC minutes', '', 'NBP'),
           A('2021-07-12', 'MPC', 'NBP Inflation Report (July)', '', 'NBP'),
           A('2021-07-13', 'Data', 'US June CPI', '', 'BLS calendar'),
           A('2021-07-14', 'Data', 'NBP May current account', '', 'NBP calendar'),
           A('2021-07-15', 'Data', 'GUS final June CPI', '', 'GUS calendar'),
           A('2021-07-16', 'Data', 'NBP core inflation (June)', '', 'NBP calendar'),
           A('2021-07-16', 'QE', 'NBP outright purchase of bonds', 'Treasuries and guaranteed bonds.', 'NBP July plan, 30 Jun' if ge(R, '07-01') else 'NBP'),
           A('2021-07-19', 'Data', 'GUS June wages and employment', '', 'GUS calendar'),
           A('2021-07-20', 'Data', 'GUS June industry and PPI', '', 'GUS calendar'),
           A('2021-07-21', 'Data', 'GUS June retail sales and construction', '', 'GUS calendar'),
           A('2021-07-22', 'CB', 'ECB decision (new forward guidance)', 'First meeting under the new strategy.' if ge(R, '07-09') else '', 'ECB calendar'),
           A('2021-07-23', 'Auction', 'MoF sale auction PLN ' + ('4.0-6.5bn' if ge(R, '07-22') else '4-8bn'), 'OK0423, PS1026, WZ1126, WZ1131, DS0432.' if ge(R, '07-01') else 'Annual calendar slot.',
             'MoF offer, 21 Jul' if ge(R, '07-22') else ('MoF July plan, 30 Jun' if ge(R, '07-01') else 'MoF 2021 calendar')),
           A('2021-07-25', 'Cash flow', 'PS0721 redemption; WZ0124/WZ0126 coupon reset', 'New coupon 0.25% (MoF, 22 Jul).' if ge(R, '07-23') else 'WIBOR 6M fixings of 19-21 Jul.', 'MoF notice, 22 Jul' if ge(R, '07-23') else 'bond terms'),
           A('2021-07-27', 'CB', 'MNB decision', 'Further hikes signalled in June.', 'MNB calendar'),
           A('2021-07-28', 'CB', 'FOMC decision (27-28 Jul)', 'Taper debate.', 'Fed calendar'),
           A('2021-07-30', 'Data', 'GUS July flash CPI', 'Consensus 4.7%.' if ge(R, '07-27') else '', 'GUS calendar'),
           A('2021-07-30', 'Index', 'TBSP.Index periodic portfolio change', 'Communique (28 Jul): no entries or exits.' if ge(R, '07-29') else 'Maturity-window rule.', 'GPW Benchmark' + (', 28 Jul' if ge(R, '07-29') else ' rules')),
           A('2021-07-30', 'Plan', 'MoF August supply plan', '', 'MoF practice'),
           A('2021-08-05', 'CB', 'BoE and CNB decisions', '', 'BoE/CNB calendars'),
           A('2021-08-27', 'Rating', 'Fitch review of Poland (A-, stable)', 'After the close.', 'Fitch 2021 sovereign calendar'),
           A('2021-09-08', 'MPC', 'MPC decision', '', 'NBP 2021 schedule')]
    if ge(R, '07-13') and not ge(R, '07-15'):
        ev.append(A('2021-07-14', 'Auction', 'BGK FPC tender', 'FPC0328, FPC0631, minimum PLN 1bn.', 'BGK, 12 Jul'))
    if ge(R, '07-27') and not ge(R, '07-29'):
        ev.append(A('2021-07-28', 'Auction', 'BGK FPC tender', 'FPC0328, FPC0631, at least PLN 1bn.', 'BGK, 26 Jul'))
    ev = sorted(ev, key=lambda e: (e['date'], e['type']))
    calendar = dict(plan_text=plan, timing_text=timing, events=ev)
    # ------------------------------------------------ core central banks / CPI
    tone = "wait"
    cp = {
        "Poland": dict(bank="NBP", rate=0.10, rate_disp="0.10", last="held 8 Jul 2021 (0.10%)" if held else "held 9 Jun 2021 (0.10%)", next="8 Sep 2021" if held else "8 Jul 2021",
                       stance="On hold; QE continues; a hike only after QE ends" if ge(R, '07-12') else "On hold with QE; overshoot seen as temporary", tone=tone,
                       pricing=f"FRAs ~{abs(x)}bp of {'hikes' if x > 0 else 'cuts'} within 12M ({lab(C)} close)" if abs(x) >= 5 else f"FRAs: no net move within 12M ({lab(C)} close)"),
        "Euro area": dict(bank="ECB depo", rate=-0.5, rate_disp="-0.50",
                          last="held 22 Jul (new forward guidance)" if ge(R, '07-23') else "held 10 Jun (PEPP pace kept high)",
                          next="9 Sep 2021" if ge(R, '07-23') else "22 Jul 2021",
                          stance=("On hold; no hike until 2% is reached well ahead of the horizon" if ge(R, '07-23') else ("On hold; symmetric 2% target from 8 Jul" if ge(R, '07-09') else "On hold; PEPP to March 2022")),
                          tone="go", pricing=latest({k[5:]: v for k, v in ECBP.items()}, R) or ""),
        "United States": dict(bank="Fed", rate=0.125, rate_disp="0-0.25", last="held 28 Jul (QE $120bn/month; 'progress' noted)" if ge(R, '07-29') else "held 16 Jun (dots: two hikes in 2023)",
                              next="21-22 Sep 2021" if ge(R, '07-29') else "27-28 Jul 2021", stance="On hold; taper debate under way", tone="wait",
                              pricing=latest({k[5:]: v for k, v in FEDP.items()}, R) or ""),
        "United Kingdom": dict(bank="BoE", rate=0.10, rate_disp="0.10", last="held 24 Jun (9-0; gilt target 8-1)", next="5 Aug 2021", stance="On hold; CPI above 3% seen as temporary",
                               tone="wait", pricing=latest({k[5:]: v for k, v in BOEP.items()}, R) or ""),
        "Czechia": dict(bank="CNB", rate=0.5, rate_disp="0.50", last="hiked 23 Jun (+25bp to 0.50%)", next="5 Aug 2021", stance="Hiking; more steps signalled", tone="avoid",
                        pricing=("Benda (23 Jul): open to more than 25bp on 5 Aug" if ge(R, '07-26') else "further hikes expected in 2021")),
        "Hungary": (dict(bank="MNB", rate=1.2, rate_disp="1.20", last="hiked 27 Jul (+30bp to 1.20%)", next="24 Aug 2021", stance="Hiking; monthly steps signalled", tone="avoid", pricing="BUBOR stepped up after the hike")
                    if ge(R, '07-28') else
                    dict(bank="MNB", rate=0.9, rate_disp="0.90", last="hiked 22 Jun (+30bp to 0.90%)", next="27 Jul 2021", stance="Hiking; a tightening cycle started", tone="avoid", pricing="another hike expected on 27 Jul")),
        "Romania": dict(bank="BNR", rate=1.25, rate_disp="1.25", last="held 7 Jul (1.25%)" if ge(R, '07-08') else "held 12 May (1.25%)", next="5 Aug 2021" if ge(R, '07-08') else "7 Jul 2021",
                        stance="On hold", tone="wait", pricing="not found"),
    }
    cc = {
        "Poland": dict(v=4.4 if ge(R, '07-01') else 4.7, m=("Jun" if ge(R, '07-16') else "Jun flash") if ge(R, '07-01') else "May"),
        "Euro area": (dict(v=1.9, m="Jun (core 0.9)") if ge(R, '07-19') else (dict(v=1.9, m="Jun flash (core 0.9)") if ge(R, '07-01') else dict(v=2.0, m="May (core 1.0)"))),
        "United States": dict(v=5.4, m="Jun (core 4.5)") if ge(R, '07-14') else dict(v=5.0, m="May (core 3.8)"),
        "United Kingdom": dict(v=2.5, m="Jun (core 2.3)") if ge(R, '07-15') else dict(v=2.1, m="May"),
        "Czechia": dict(v=2.8, m="Jun") if ge(R, '07-14') else dict(v=2.9, m="May"),
        "Hungary": dict(v=5.3, m="Jun (core 3.8)") if ge(R, '07-09') else dict(v=5.1, m="May (core 3.4)"),
        "Romania": dict(v=3.94, m="Jun") if ge(R, '07-14') else dict(v=3.75, m="May"),
    }
    note = ("Real rate = policy rate − latest CPI. Fed rate = midpoint of the range. Sources: NBP/MPC; ECB, Fed, BoE, CNB, MNB, BNR press releases; GUS, Eurostat, BLS, ONS, CZSO, KSH, INS."
            " Releases used only where published by the info cut-off; market pricing quoted with its own date.")
    v = CV[R]
    good = v.get('cds5y') and v.get('pl_bund_10y')
    spr = (f" Poland's 5Y CDS was {v['cds5y']}bp and the 10Y spread to Bunds {v['pl_bund_10y']}bp (Santander daily, {lab(C)} close"
           + ("; the 10Y benchmark moved to DS0432 on 28 Jul, so compare only from that day)" if ge(R, '07-29') else ")") + "." if good else
           (f" Poland's 5Y CDS was {v['cds5y']}bp (Santander daily, {lab(C)} close; the 10Y spread was a reprint and is not used)." if v.get('cds5y') else ""))
    regime = latest(REGIME, R)
    regime += (f"the NBP {'held at 0.10% on 8 Jul' if held else 'is at 0.10% (decision 8 Jul)'} while FRAs price {pr}; the ECB is at -0.50%"
               + (" with new guidance (22 Jul)" if ge(R, '07-23') else "") + ", the Fed at 0-0.25%" + (" (held 28 Jul)" if ge(R, '07-29') else "")
               + ", the CNB at 0.50% and the MNB at " + ("1.20% after a 30bp hike on 27 Jul." if ge(R, '07-28') else "0.90%."))
    core_text = regime + spr + (GLOB.get(R) or "")
    tk = ["<b>FPC fixed lines trade ~{lo}-{hi}bp over the POLGB curve</b> (average {avg}bp); widest ASW {widest} at {widest_asw}bp. Same State Treasury guarantee as POLGBs.",
          "<b>Best pickup: {best}</b> ({best_sp}bp vs POLGB). For buy-and-hold books the guarantee makes the pickup attractive; the NBP also buys FPC lines in its QE operations, which supports them.",
          "<b>Supply:</b> " + latest(BGK, R),
          "<b>Use auctions, not Catalyst:</b> trades are small retail lots and several lines (PFR in particular) go weeks or months without a print."]
    mof_asof = latest({'06-30': "24 Jun 2021 switch", '07-12': "9 Jul 2021 switch", '07-26': "23 Jul 2021 sale"}, R)
    au = {"MoF auctions & switch results": dict(as_of=mof_asof, published="auction days", source="MoF wholesale-bond database (rows whose same-day release PAP confirms); MoF/PAP communiques",
                                                note="July plan (30 Jun): one switch and one sale, no T-bills. MoF offers are used only from their first dated mention; the 1 Jul OK0423 transfer to public media is non-market."),
          "Index portfolios": dict(as_of=("30 Jun 2021 change" if ge(R, '07-01') else "31 May 2021 change"), published=("25-28 Jun 2021" if ge(R, '07-01') else "May 2021"),
                                   source="GPW Benchmark 'TBSP.Index' communique (no 1-3Y/1-4Y sub-indices existed in 2021: buckets are replicas)",
                                   note="TBSP.Index only; 1-3Y and 1-4Y buckets are rule-based replicas." + (" The 30 Jul communique (28 Jul: no entries or exits) is quoted in text only." if ge(R, '07-29') else "")),
          "NBP rates, MPC comments, 2021 MPC schedule": dict(as_of=("8 Jul 2021 decision (hold)" if held else "9 Jun 2021 decision (hold)") + "; comments to " + WIN[R],
                                                             published="<= " + WIN[R].split('-')[-1], source="NBP/MPC via PAP (nbp.pl not reachable); press interviews (first dated mention)", note=""),
          "Bank views": dict(as_of=f"to {WIN[R]}", published=f"<= {WIN[R].split('-')[-1]}", source="PKO, Pekao, Santander, Millennium, ING, mBank, BofA; PAP", note="Only commentary published by the info cut-off."),
          "CPI, core CPI, GDP, NBP projection": dict(as_of=("Jun 2021 CPI " + ("final" if ge(R, '07-16') else "flash") if ge(R, '07-01') else "May 2021 CPI") + ("; core Jun" if ge(R, '07-19') else "; core May")
                                                     + "; Q1 GDP" + ("; NBP July projection" if held else "; NBP March projection"),
                                                     published=("30 Jun (flash)" if ge(R, '07-01') else "15 Jun") + (", 8/12 Jul (projection)" if held else "") + (", 15 Jul (final CPI)" if ge(R, '07-16') else "") + (", 16 Jul (core)" if ge(R, '07-19') else ""),
                                                     source="GUS, NBP (via PAP)", note=""),
          "Ratings & 2021 review calendar": dict(as_of=f"to {WIN[R]}", published="agency releases", source="S&P, Fitch, Moody's; MoF; PAP", note=rat),
          "Central banks (ECB, Fed, BoE, CNB, MNB, BNR), peer CPI": dict(as_of=f"decisions and prints published by {WIN[R].split('-')[-1]}", published="release dates",
                                                                         source="ECB, Fed, BoE, CNB, MNB, BNR; Eurostat, BLS, ONS, CZSO, KSH, INS; pricing via PAP, Reuters, DailyFX, bank research",
                                                                         note="Market pricing quoted with its own date.")}
    if ge(R, '07-23'):
        au["WZ coupons"] = dict(as_of="period from 25 Jul 2021 (WZ0124, WZ0126: 0.25%)", published="22 Jul 2021 (PDF 10:33)", source="MoF rate notice (WIBOR 6M 19-21 Jul: 0.25/0.25/0.25)",
                                note="Applied in the floater engine from the 26 Jul close." if ge(R, '07-27') else "Applied from the first close of the new period (26 Jul).")
    nfa = dict(input=f"New facts {WIN[R]} 2021", as_of=WIN[R], published=WIN[R],
               source="PAP Biznes feed (strefainwestorow.pl), ISBnews, MoF, NBP (via PAP), GUS, BGK, GPW Benchmark, Eurostat, BLS, ONS, ECB/Fed/BoE/CNB/MNB/BNR, rating agencies, bank research",
               note="Facts placed in the window they were first published; PAP digest times are upper bounds.")
    od = dict(policy={'nbp_reference': 0.10, 'nbp_deposit': 0.0, 'nbp_lombard': 0.50,
                      'last_change': "28 May 2020 (-40bp to 0.10%, eff. 29 May 2020); held since, last on " + ("8 Jul 2021" if held else "9 Jun 2021"),
                      'next_mpc': "2021-09-08" if held else "2021-07-08"},
              facts=dict(policy=policy, macro=macro, calendar=calendar, core_policy={'_replace': True, '_value': cp}, core_cpi={'_replace': True, '_value': cc},
                         core_policy_note=note, core_text=core_text),
              quasi_takeaways=tk, audit_updates=au, new_facts_audit=nfa,
              hedge_note="The FX-implied PLN rate may differ from WIBOR 1Y (bank credit premium, FX-swap basis), so treat these pickups as indicative")
    adds = mof_rows(R)
    if adds:
        od['mof_ops_add'] = adds
    if ge(R, '07-27'):
        od['floaters_update'] = {t: {'coupon': 0.25, 'period_start': '2021-07-25'} for t in ('WZ0124', 'WZ0126')}
    return od


if __name__ == '__main__':
    OUT = {R: day(R) for R in DAYS}
    (SP / 'jul').mkdir(exist_ok=True)
    json.dump(OUT, open(SP / 'jul/facts_days.json', 'w'), indent=1, ensure_ascii=False)
    print('ok', len(OUT))
