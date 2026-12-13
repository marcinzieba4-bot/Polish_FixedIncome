"""Per-day point-in-time narrative for the 29 Oct (seed) and 2-30 Nov 2021 reports -> SP/nov21/facts_days.json (merged into the day specs
by build_specs_nov21.py and into the seed spec by write_seed_nov21.py). Every statement sits in the window in which it was first published
(research/facts_poland_1/2.json, facts_global_1/2.json, baseline.json and their notes).
Key placements: flash CPI 6.8% 29 Oct 10:05 (R 2 Nov); MoF 4 Nov switch offer 2 Nov 15:02 (R 3 Nov), results 4 Nov 13:43 (R 5 Nov);
MPC +75bp 3 Nov 15:56, conference 3 Nov 16:00 (R 4 Nov); Inflation Report central path 8 Nov 10:02 (R 9 Nov); Q3 GDP flash 12 Nov 10:00
(R 15 Nov); NBP outright buy 17 Nov 15:49 (R 18 Nov); WZ May/Nov coupon 2.02% notice 22 Nov 11:45 (R 23 Nov), applied from the 25 Nov close
(R 26 Nov); 25 Nov switch offer 23 Nov 15:09 (R 24 Nov), results 25 Nov 12:27 (R 26 Nov); government anti-inflation shield 25 Nov (R 26 Nov);
new variant first datable 26 Nov 03:20 (R 29 Nov); GPWB 30 Nov change communique 26 Nov (R 29 Nov, text only: no report of November has C = 30 Nov);
NBP 29 Nov communique on purchases (R 30 Nov)."""
import copy, json, pathlib, re
SP = pathlib.Path('/tmp/claude-0/s/432608683248/scratchpad')
REPO = pathlib.Path('/home/user/Polish_FixedIncome')
FX = json.load(open(SP / 'agent_fix/fixings.json'))['by_date']
CV = {**json.load(open(SP / 'agent_curves1/curves.json')), **json.load(open(SP / 'agent_curves2/curves.json'))}
P = {}
for part in ('plfacts1', 'plfacts2'):
    P.update(json.load(open(SP / f'agent_{part}/facts.json'))['digest'])
G, GL, FED, ECB, BOE = {}, {}, {}, {}, {}
for part in ('global1', 'global2'):
    g = json.load(open(SP / f'agent_{part}/facts.json'))
    G.update(g['digest']); GL.update(g['glob']); FED.update(g['fed_pricing_by_R']); ECB.update(g['ecb_pricing']); BOE.update(g['boe_pricing'])
BL = json.load(open(SP / 'agent_baseline/baseline.json'))['base_facts_draft']
MASTER = json.load(open(REPO / 'data/snapshots/_inputs/2021-master/mof_operations_master.json'))
MASTER = MASTER if isinstance(MASTER, list) else next(v for v in MASTER.values() if isinstance(v, list))

RS = ['10-29', '11-02', '11-03', '11-04', '11-05', '11-08', '11-09', '11-10', '11-12', '11-15', '11-16', '11-17', '11-18', '11-19', '11-22',
      '11-23', '11-24', '11-25', '11-26', '11-29', '11-30']
DAYS = [f'2021-{d}' for d in RS]
CUTS = ['2021-10-28', '2021-10-29', '2021-11-02', '2021-11-03', '2021-11-04', '2021-11-05', '2021-11-08', '2021-11-09', '2021-11-10', '2021-11-12',
        '2021-11-15', '2021-11-16', '2021-11-17', '2021-11-18', '2021-11-19', '2021-11-22', '2021-11-23', '2021-11-24', '2021-11-25', '2021-11-26', '2021-11-29']
WINS = ['28 Oct', '29 Oct-1 Nov', '2 Nov', '3 Nov', '4 Nov', '5-7 Nov', '8 Nov', '9 Nov', '10-11 Nov', '12-14 Nov', '15 Nov', '16 Nov', '17 Nov', '18 Nov',
        '19-21 Nov', '22 Nov', '23 Nov', '24 Nov', '25 Nov', '26-28 Nov', '29 Nov']
CUT, WIN = dict(zip(DAYS, CUTS)), dict(zip(DAYS, WINS))
ge = lambda R, d: R >= ('2021-' + d if '-' in d else '2021-11-' + d)
lab = lambda C: f"{int(C[8:])} {'Oct' if C[5:7] == '10' else 'Nov'}"
A = lambda dt_, ty, ti, no='', sd='': dict(date=dt_, type=ty, title=ti, note=no, source_date=sd)
WZ = ('WZ1122', 'WZ0524', 'WZ0525', 'WZ1126', 'WZ0528', 'WZ1129', 'WZ1131')
SETTLE = {'2021-10-29': "T+2 = 2 Nov 2021 (1 Nov All Saints' Day: no session)", '2021-11-10': "T+2 = 12 Nov 2021 (11 Nov Independence Day: no session)",
          '2021-11-12': "T+2 = 15 Nov 2021 (11 Nov Independence Day: no session)"}


def latest(dct, R):
    k = max([kk for kk in dct if ge(R, kk)], default=None)
    return dct[k] if k else None


def strip(s):  # drop the window prefix of a digest ("26-28 Nov: ...")
    return re.sub(r'^\d{1,2}(?: [A-Z][a-z]{2})?(?:-\d{1,2})? [A-Z][a-z]{2}(?: \([^)]*\))?: ', '', s).strip()


def short(s, n=95):
    parts = [p.strip() for p in (s or '').split('; ') if p.strip() and not p.strip().lower().startswith(('no ', 'us holiday'))]
    s = (parts[0] if parts else (s or '').split('; ')[-1]).strip().rstrip('.')
    s = s.replace('latest: ', '').replace('Latest: ', '').replace('last: ', '')
    s = s[:1].upper() + s[1:]
    return s if len(s) <= n else s[:n - 1].rsplit(' ', 1)[0] + '...'


# ---------------------------------------------------------------- MoF switches (master rows, placed at their first dated mention)
def ops(date):
    return [o for o in MASTER if o['date'] == date and o['op'] in ('AZ', 'ZG')]


def strip_op(o):
    keep = ('date', 'settle', 'type', 'op', 'lines')
    o = {k: copy.deepcopy(o[k]) for k in keep}
    o['lines'] = [{k: l.get(k) for k in ('series', 'sold', 'demand', 'avg_yld', 'price')} for l in o['lines']]
    return o


def sw_txt(date):
    S = [o for o in ops(date) if o['type'] == 'S' and o['op'] == 'AZ'][0]; O = [o for o in ops(date) if o['type'] == 'O'][0]
    Z = sum(l['sold'] for o in ops(date) if o['op'] == 'ZG' for l in o['lines'])
    sold = sum(l['sold'] for l in S['lines']); dem = sum((l['demand'] or 0) for l in S['lines'])
    bb = -sum(l['sold'] for l in O['lines'])
    ls = ", ".join(f"{l['series']} {l['sold']:,.0f}m" + (f" at {l['avg_yld']:.3f}%" if l.get('avg_yld') else (f" at {l['price']:.2f}" if l.get('price') else ''))
                   for l in sorted(S['lines'], key=lambda l: -l['sold']) if l['sold'])
    bs = ", ".join(f"{l['series']} {-l['sold']:,.0f}m" for l in sorted(O['lines'], key=lambda l: l['sold']) if l['sold'])
    d = int(date[8:])
    return (f" {d} Nov switch: PLN {sold/1000:.2f}bn sold (demand {dem/1000:.2f}bn; {ls}) vs {bb/1000:.2f}bn bought back ({bs}), net {(sold-bb)/1000:+.2f}bn.", sold, bb)


SW4, SOLD4, BB4 = sw_txt('2021-11-04')
SW25, SOLD25, BB25 = sw_txt('2021-11-25')

WK_PL = {R[8:] if R[5:7] == '11' else R[5:]: strip(v) for R, v in P.items()}
AB = {R[8:] if R[5:7] == '11' else R[5:]: strip(v) for R, v in G.items()}
key = lambda R: R[8:] if R[5:7] == '11' else R[5:]

OUT = {}
for R in DAYS:
    d = key(R); C = CUT[R]; w = FX[C]['wibor']; L = lab(C)
    cv = CV['2021-11-10'] if R == '2021-11-12' else CV[R]; fra = cv['fra']
    x = round((w['3m'] - fra['9x12']) * 100 / 5) * 5
    pr = f"roughly {abs(x)}bp of NBP {'cuts' if x > 0 else 'hikes'}" if abs(x) >= 5 else "no net NBP move"
    stale = " (Santander table of 9 Nov: no 12 Nov issue)" if R == '2021-11-12' else ""
    fra_s = (f"FRAs at the {L if R != '2021-11-12' else '9 Nov'} close{stale} (1x4 {fra['1x4']:.2f}, 3x6 {fra['3x6']:.2f}, 6x9 {fra['6x9']:.2f}, 9x12 {fra['9x12']:.2f} "
             f"vs WIBOR 3M {w['3m']:.2f}) price {pr} within 12 months.")
    hiked = ge(R, '04')
    rate = 1.25 if hiked else 0.50
    # ---------------------------------------------------------------- policy
    if hiked:
        V = ["The MPC hiked 75bp on 3 Nov (reference 1.25%, lombard 1.75%, deposit 0.75%, rediscount 1.30%; eff. 4 Nov) against a 50bp consensus; "
             "the 50% projection bands put 2022 CPI at 5.1-6.5% and 2023 at 2.7-4.6%"
             + ("; Inflation Report (8 Nov): central CPI 4.9% / 5.8% / 3.6% (2021-23), peak ~7% in Q1 2022" if ge(R, '09') else "")
             + "; Glapiński (3 Nov): 'whatever is necessary' to bring CPI back to target within two years, a December hike more likely than not, asset purchases practically stopped."]
    else:
        V = ["The MPC surprised with +40bp to 0.50% on 6 Oct; the one-day 3 Nov meeting brings the November projection (decision ~16:00, Glapiński conference 16:00 the same day)."]
    V.append(latest({'10-29': "Hardt (28 Oct): a further hike motion likely in November, normalisation must continue; ING (26 Oct): money-market rates imply at least 2.5% within two years.",
                     '11-02': "After the 6.8% flash CPI Citi sees +50bp (75bp possible), GS +25bp (risk 50bp).",
                     '11-03': "Consensus moved to +50bp (Santander, Pekao, Citi); MoF's Patkowski: CPI 8% possible this year.",
                     '11-04': "PAP survey (3 Nov): 20/20 for a hike, median +50bp - the MPC delivered 75bp.",
                     '11-05': "PKO: 2Y toward 2.5%, 10Y durably above 3%; Santander: the terminal rate may reach 3%.",
                     '11-08': "Glapiński (TVN24, 5 Nov): 'further hikes will not be needed' after the CPI peak - later read as after January; Gatnar and Ancyparowicz push the other way; Pekao: +50bp in December, 2.5% in 2022.",
                     '11-09': "FRAs price ~75bp for December (Ogonek, 8 Nov); the MPC budget opinion sees 2022 CPI well above 3.3%.",
                     '11-10': "Żyżyński (8 Nov): another 75bp if CPI beats the projection, 100bp was considered; Sura: 1.50% may not suffice; Hardt: a December hike very likely.",
                     '11-12': "Kochalski (10 Nov): open to more hikes; FRAs price ~75bp for December; the MPC changed its rules (the President controls members' appearances).",
                     '11-15': "XTB: the market awaits a 50-75bp December hike; Q3 GDP 5.1% y/y (4.8% expected).",
                     '11-16': "Glapiński (PAP, 15 Nov): further hikes more likely than a hold, conditional; Łon: a December hike may not be needed; economists see 50-75bp in December (GS +50bp).",
                     '11-17': "Gatnar (16 Nov): two more ~50bp hikes by January; Zubelewicz: 3% would cut expectations; Kropiwnicki undecided; Santander now expects +50bp in December.",
                     '11-19': "Hardt (18 Nov): December hike probability 'fairly high'; Glapiński: no 'hiking cycle' language, no commitments.",
                     '11-22': "Glapiński (19 Nov): zloty weakness mainly the dollar, Covid and Belarus outflows; further weakening inconsistent with NBP policy, intervention right reserved.",
                     '11-24': "Hardt (23 Nov): hikes must continue; BOS: 25-50bp in December.",
                     '11-25': "Glapiński (24 Nov): further zloty weakening inconsistent with fundamentals and NBP policy; the market prices a December hike and ~3.5% terminal (PFR TFI).",
                     '11-26': "Glapiński (25 Nov): will act further if needed; the government shield (Santander: -0.9 to -1.4pp on Q1 CPI) - Santander still +75bp in December, Citi +50bp.",
                     '11-29': "The Omicron sell-off made the market fear a smaller December hike; Santander +75bp base case.",
                     '11-30': "Łon (29 Nov): consider a December hold; consensus for the 30 Nov flash CPI 7.3%; Santander +75bp, BOS +25bp."}, R))
    V.append(("October CPI 6.8% (final, 15 Nov; +1.1% m/m)" if ge(R, '16') else ("October flash CPI 6.8% (29 Oct; 6.4% expected), the highest since 2001" if ge(R, '02') else "September CPI 5.9%"))
             + ("; core 4.5% (16 Nov), a 20-year high" if ge(R, '17') else "; core 4.2% in September") + ".")
    pricing = fra_s + " " + " ".join(V)
    risk = latest({'10-29': "Risks: October flash CPI (29 Oct 10:00; consensus 6.4%), the 3 Nov MPC with the projection (Hardt: another hike needed), the Fed taper (3 Nov), the BoE (4 Nov); the zloty weak at ~4.62 per euro and the KPO dispute.",
                   '11-02': "Flash CPI 6.8% lifted the short end 13bp; risks: the 3 Nov MPC (+50bp consensus), the Fed (3 Nov), the 4 Nov switch, the BoE (4 Nov).",
                   '11-04': "The 75bp hike and Glapiński's 'whatever is necessary' sent 10Y above 3%; risks: the 4 Nov switch, the BoE, US payrolls (5 Nov), a flattening curve.",
                   '11-05': "The curve flattened hard (2Y >2.7% intraday); risks: US payrolls (5 Nov), the Inflation Report (8 Nov), Glapiński's interviews, the Belarus border.",
                   '11-08': "Mixed MPC messages (Glapiński on TVN24 vs Gatnar, Ancyparowicz); risks: the Inflation Report (8 Nov), US CPI (10 Nov), Belarus border escalation.",
                   '11-10': "Hawkish MPC voices (Żyżyński, Sura, Hardt) keep a December hike priced; risks: US CPI (10 Nov), Q3 GDP (12 Nov), Belarus, the KPO deadline.",
                   '11-12': "US CPI 6.2% lifted the dollar and the short end; risks: Q3 GDP (12 Nov), final CPI (15 Nov), the Belarus border and gas-transit threats, an inverted curve.",
                   '11-15': "Q3 GDP beat (5.1%) and EUR/PLN near 4.64; risks: final CPI (15 Nov), core CPI (16 Nov), the 17 Nov NBP purchase, the anti-inflation shield, Belarus.",
                   '11-17': "Core CPI 4.5% (20-year high) while the short end rallied; risks: EUR/PLN near its March high (4.67), the 17 Nov NBP purchase, October data (19-23 Nov).",
                   '11-18': "The NBP bought only 0.37bn on 17 Nov and 5Y/10Y hit multi-year highs; risks: the zloty, October wages (19 Nov), industry and PPI (22 Nov).",
                   '11-19': "EUR/PLN broke 4.6765 (12-year high) and the curve bear-steepened; risks: wages (19 Nov), PPI and industry (22 Nov), the 25 Nov switch, Belarus.",
                   '11-22': "Covid lockdowns in Austria and the zloty near 4.69 dominate; risks: industry and PPI (22 Nov), retail sales (23 Nov), the WZ coupon notice, the 25 Nov switch.",
                   '11-23': "PPI 11.8% (highest since 1997) and EUR/PLN 4.72 before PM Morawiecki's zloty pledge; risks: retail sales (23 Nov), the 25 Nov switch, the shield details, the 8 Dec MPC.",
                   '11-25': "Glapiński's FX warning pulled EUR/PLN to ~4.67 (intervention suspected); risks: the 25 Nov switch, the anti-inflation shield (25 Nov), US data before Thanksgiving.",
                   '11-26': "The switch went smoothly (cover 1.58) and the shield is out; risks: new-variant headlines, the 30 Nov flash CPI, the 8 Dec MPC, the zloty.",
                   '11-29': "Omicron risk-off: the POLGB curve ~-25bp on 26 Nov while EUR/PLN held ~4.71; risks: the 30 Nov flash CPI (~7.3% expected), the 8 Dec MPC size after the shield, the December plan.",
                   '11-30': "Markets calmer; risks: the 30 Nov flash CPI (consensus 7.3%), the 8 Dec MPC (Łon floats a hold, Santander +75bp), Powell's testimony, the December supply plan, thin POLGB liquidity (ING)."}, R)
    nxt = "MPC next: 8 Dec" if hiked else "MPC next: 3 Nov"
    policy = dict(nbp_reference=rate, next_mpc_label=nxt, pricing_text=pricing, risk_text=risk)
    # ---------------------------------------------------------------- macro
    if ge(R, '16'):
        cpi = dict(v=6.8, m="Oct (GUS final, 15 Nov; +1.1% m/m)" + ("; core 4.5%" if ge(R, '17') else "; core 4.2% (Sep)"))
    elif ge(R, '02'):
        cpi = dict(v=6.8, m="Oct flash (GUS, 29 Oct; 6.4% expected); core 4.2% (Sep)")
    else:
        cpi = dict(v=5.9, m="Sep (GUS final, 15 Oct; +0.7% m/m); core 4.2%")
    if ge(R, '09'):
        proj = "NBP November Inflation Report (8 Nov): central CPI 4.9% / 5.8% / 3.6% (2021-23), GDP 5.3% / 4.9% / 4.9%, CPI peak ~7.0% in Q1 2022, back in the band in Q2 2023"
    elif hiked:
        proj = "NBP November projection (3 Nov, 50% bands): CPI 2022 5.1-6.5%, 2023 2.7-4.6%; GDP 2022 3.8-5.9% (central path with the Inflation Report on 8 Nov)"
    else:
        proj = "NBP July projection: central CPI 4.2% / 3.3% / 3.4% (2021-23), GDP 5.0% / 5.4% / 5.3%; the November projection comes with the 3 Nov decision"
    proj += ("; Q3 GDP flash 5.1% y/y (+2.1% q/q; 4.8% expected, 12 Nov)" if ge(R, '15') else "; Q2 GDP 11.1% y/y")
    proj += ("; EC autumn forecast (11 Nov): GDP 4.9% / 5.2% / 4.4%, HICP 5.0% / 5.2% / 2.6%" if ge(R, '12') else "")
    proj += ("; October: wages 8.4% y/y, industry 7.8%, PPI 11.8% (highest since 1997), retail sales 6.9%" if ge(R, '24') else
             ("; October wages 8.4% y/y, industry 7.8%, PPI 11.8% (highest since 1997)" if ge(R, '23') else
              ("; October wages 8.4% y/y (8.7% expected)" if ge(R, '22') else ""))) + "."
    fiscal = ("Amended 2021 budget deficit cap PLN 40.5bn; " + ("state budget surplus PLN 51.9bn after October (26 Nov)" if ge(R, '29') else "state budget surplus PLN 47.6bn after September (27 Oct)")
              + "; 2022 draft deficit cap PLN 30.9bn; 2020 GG deficit 7.1% of GDP, debt 57.4% (EDP, 21 Oct)"
              + ("; Q2 GG deficit 0.2% of GDP (3 Nov)" if ge(R, '04') else "")
              + ("; MPC budget opinion (8 Nov): GG deficit below 3% of GDP in 2022" if ge(R, '09') else "")
              + (latest({'11-16': "; the government announced an anti-inflation shield 'within days'", '11-26': "; anti-inflation shield (25 Nov, ~PLN 10bn): fuel excise cut to the EU minimum from 20 Dec, VAT on power 5% and gas 8% in Jan-Mar, a household allowance"}, R) or "") + ".")
    acc = latest({'10-29': "budget accounts PLN 178.1bn at end-September; 2021 needs covered, 2022 ~6% prefinanced", '11-02': "accounts ~PLN 157bn, 2022 ~8% prefinanced (Skuza, 29 Oct)",
                  '11-08': "accounts PLN 158.0bn at end-October, domestic marketable debt PLN 753.6bn (MoF, 5 Nov)", '11-26': "accounts ~PLN 158bn; ~9% of 2022 needs prefinanced after the 25 Nov switch (MoF)"}, R)
    rat = latest({'10-29': "S&P A- stable (1 Oct), Fitch A- stable (27 Aug), Moody's A2 stable - review due 29 Oct after the close.",
                  '11-02': "Moody's published no update on 29 Oct (A2 stable); S&P A- stable, Fitch A- stable; no further 2021 review dates found.",
                  '11-05': "Moody's A2 stable (no update 29 Oct; 2 Nov report: institutional erosion and EU tensions challenge the rating); S&P A- stable, Fitch A- stable."}, R)
    frisk = acc + "; Q4: switches only, no sale auctions or T-bills" + (SW4.replace(" 4 Nov", "; 4 Nov").rstrip('.') if ge(R, '05') else "") \
        + (SW25.replace(" 25 Nov", "; 25 Nov").rstrip('.') if ge(R, '26') else "") + "; CJEU fine EUR 1m/day (27 Oct), KPO not approved. " + rat
    base = (("The NBP hiked 75bp to 1.25% on 3 Nov" if hiked else "The NBP hiked 40bp to 0.50% on 6 Oct (next decision 3 Nov)")
            + ("; October CPI 6.8% y/y" + ("" if ge(R, '16') else " (flash)") if ge(R, '02') else "; September CPI 5.9%")
            + ("; Q3 GDP 5.1% y/y (flash)" if ge(R, '15') else "; Q2 GDP 11.1% y/y") + ". Ratings: S&P A- stable, Fitch A- stable, Moody's A2 stable.")
    macro = dict(cpi=cpi, projection_text=proj, fiscal_text=fiscal, fiscal_risk_text=frisk, backdrop_text=base + " " + WK_PL[d] + " Abroad: " + AB[d])
    # ---------------------------------------------------------------- calendar
    if ge(R, '02'):
        plan = ("MoF November plan (29 Oct): no sale auctions and no T-bills; switch auctions on 4 Nov (sells OK0724, PS1026, WZ1126, WZ1131, DS0432; buys back PS0422, OK0722, WS0922) "
                "and 25 Nov (same sales, also buys back WZ1122). Q4 plan (30 Sep): five switches, no sales.")
    else:
        plan = ("MoF Q4 2021 plan (30 Sep): no sale auctions, five switch auctions buying back 2022 maturities (7 Oct - cancelled, 21 Oct, 4 Nov, 25 Nov, 9 Dec); "
                "21 Oct switch: PLN 4.24bn sold. The November plan is due ~29 Oct.")
    if R in ('2021-11-03', '2021-11-04'):
        plan += " 4 Nov switch offer (2 Nov 15:02): sells OK0724, PS1026, WZ1126, WZ1131, DS0432; buys back PS0422, OK0722, WS0922."
    if ge(R, '05'):
        plan += SW4
    if R in ('2021-11-24', '2021-11-25'):
        plan += " 25 Nov switch offer (23 Nov 15:09): sells OK0724, PS1026, WZ1126, WZ1131, DS0432; buys back PS0422, OK0722, WS0922, WZ1122; settlement 29 Nov."
    if ge(R, '26'):
        plan += SW25
    plan += latest({'11-02': " BGK: FPC tenders planned for 8 and 29 Nov (29 Oct).", '11-05': " BGK offers FPC0631 and FPC1140 on 8 Nov (minimum PLN 250m).",
                    '11-09': " BGK sold PLN 304.5m of FPC on 8 Nov (FPC1140 at 3.601%) plus 8m additional.",
                    '11-18': " NBP outright buy (17 Nov): only PLN 366.5m (PS1026 250m, FPC0328 116.5m) of 2.0bn offered. BGK sold PLN 304.5m of FPC on 8 Nov.",
                    '11-26': " BGK cancelled the 29 Nov FPC tender; NBP bought PLN 366.5m on 17 Nov.",
                    '11-29': " BGK placed PLN 450m of FPC0733 after cancelling the 29 Nov tender. GPW Benchmark (26 Nov): the TBSP portfolio from 30 Nov has no entries or exits (units adjusted for the 4 Nov switch). The December plan is due ~30 Nov.",
                    '11-30': " NBP (29 Nov): from December bond purchases only when market conditions require. GPWB 30 Nov TBSP change: no entries or exits. The December plan is due 30 Nov."}, R) or ""
    left = [s for s, need in (('4 Nov', '04'), ('25 Nov', '25')) if not ge(R, need) or R == f'2021-11-{need}']
    timing = ("The 2020-21 rally pattern (auction-day close the cheapest point) does not apply in Q4 2021: there are no sale auctions, only switches that buy back 2022 lines, so net supply is small. "
              + (f"Remaining November switches: {', '.join(left)}. " if left else f"November's switches are done (net {(SOLD4-BB4+SOLD25-BB25)/1000:+.2f}bn); the December plan is due ~30 Nov. ")
              + ("Next MPC 8 Dec: a further hike is the consensus, its size debated." if hiked else "MPC 3 Nov with the November projection: a hike is expected."))
    ev = [A('2021-10-29', 'GUS', 'October flash CPI', '10:00; consensus 6.4%', 'GUS calendar'),
          A('2021-10-29', 'Rating', "Moody's review of Poland (A2 stable)", 'After the close.', '2021 rating calendar'),
          A('2021-11-02', 'Data', 'Manufacturing PMI (October)', '', 'IHS Markit calendar'),
          A('2021-11-03', 'MPC', 'MPC decision with the November projection; Glapiński conference 16:00', ('+50bp consensus (PAP survey).' if ge(R, '03') else 'A hike is expected.'), 'NBP calendar; NBP 28 Oct'),
          A('2021-11-03', 'CB', 'FOMC decision (19:00 Warsaw)', 'Taper expected.', 'Fed calendar'),
          A('2021-11-04', 'Auction', 'MoF switch auction', 'Sells OK0724, PS1026, WZ1126, WZ1131, DS0432; buys back PS0422, OK0722, WS0922.' if ge(R, '02') else 'Per the Q4 plan.',
            'MoF November plan, 29 Oct' if ge(R, '02') else 'MoF Q4 plan, 30 Sep'),
          A('2021-11-04', 'CB', 'BoE and CNB decisions', 'BoE hike priced.', 'BoE/CNB calendars'),
          A('2021-11-05', 'Data', 'US payrolls (October)', '', 'BLS calendar'),
          A('2021-11-08', 'NBP', 'NBP Inflation Report (projection central path)', '', 'NBP'),
          A('2021-11-09', 'CB', 'NBR decision', '', 'NBR calendar'),
          A('2021-11-10', 'Data', 'US CPI (October)', '', 'BLS calendar'),
          A('2021-11-12', 'Data', 'GUS Q3 GDP flash', '', 'GUS calendar'),
          A('2021-11-15', 'Data', 'GUS final October CPI; NBP September current account', '', 'GUS/NBP calendars'),
          A('2021-11-16', 'Data', 'NBP core inflation (October)', '', 'NBP calendar'),
          A('2021-11-16', 'CB', 'MNB decision', '', 'MNB calendar'),
          A('2021-11-17', 'NBP', 'NBP structural purchase operation (POLGB / guaranteed bonds)', 'The only one in November; seen small.', 'NBP schedule, 29 Oct'),
          A('2021-11-17', 'Data', 'UK CPI, euro-area final HICP (October)', '', 'ONS/Eurostat calendars'),
          A('2021-11-19', 'Data', 'GUS October wages and employment', '', 'GUS calendar'),
          A('2021-11-22', 'Data', 'GUS October industry and PPI', '', 'GUS calendar'),
          A('2021-11-23', 'Data', 'GUS October retail sales and construction', '', 'GUS calendar'),
          A('2021-11-24', 'CB', 'FOMC minutes; US PCE', '', 'Fed/BEA calendars'),
          A('2021-11-25', 'Auction', 'MoF switch auction', ('Sells OK0724, PS1026, WZ1126, WZ1131, DS0432; buys back PS0422, OK0722, WS0922, WZ1122.' if ge(R, '02') else 'Per the Q4 plan.'),
            'MoF offer, 23 Nov' if ge(R, '24') else ('MoF November plan, 29 Oct' if ge(R, '02') else 'MoF Q4 plan, 30 Sep')),
          A('2021-11-25', 'Floater', 'WZ May/Nov lines: new coupon period starts', ('2.02% (MoF notice 22 Nov).' if ge(R, '23') else 'MoF rate notice due a few days before.'), 'MoF' if ge(R, '23') else 'bond terms'),
          A('2021-11-30', 'GUS', 'November flash CPI', ('Consensus 7.3% (PAP, 29 Nov).' if ge(R, '30') else ''), 'GUS calendar'),
          A('2021-11-30', 'Index', 'GPW Benchmark TBSP periodic change effective', ('No entries or exits (26 Nov).' if ge(R, '29') else ''), 'GPWB rules'),
          A('2021-12-08', 'MPC', 'MPC decision', '', 'NBP calendar'),
          A('2021-12-15', 'CB', 'FOMC decision', '', 'Fed calendar'),
          A('2021-12-16', 'CB', 'ECB and BoE decisions', '', 'ECB/BoE calendars')]
    calendar = dict(plan_text=plan, timing_text=timing, events=[e for e in ev if e['date'] >= R])
    # ---------------------------------------------------------------- core policy / CPI
    cp = copy.deepcopy(BL['core_policy'])
    cp['Poland'].update(rate=rate, rate_disp=f"{rate:.2f}", pricing=f"FRAs ~{abs(x)}bp of {'cuts' if x > 0 else 'hikes'} within 12M ({L} close)")
    if hiked:
        cp['Poland'].update(last="hiked 3 Nov 2021 (+75bp to 1.25%)", next="8 Dec 2021", tone="go",
                            stance=latest({'11-04': "Tightening; December hike 'more likely than not'", '11-08': "Tightening; mixed signals on how far", '11-16': "Tightening; further hikes 'more likely than a hold'",
                                           '11-22': "Tightening; FX weakness 'inconsistent' with policy", '11-30': "Tightening; December size debated (Łon: hold)"}, R))
    US = short(FED.get(R)); EZ = short(ECB.get(R)); UK = short(BOE.get(R))
    cp['Euro area'].update(pricing=EZ, last="held 28 Oct 2021 (PEPP at a moderately lower pace)", next="16 Dec 2021")
    if ge(R, '04'):
        cp['United States'].update(last="held 3 Nov 2021; taper of $15bn a month started", stance="Tapering; hikes priced for mid-2022", pricing=US, next="14-15 Dec 2021")
    else:
        cp['United States'].update(pricing=US)
    if ge(R, '05'):
        cp['United Kingdom'].update(last="held 4 Nov 2021 (7-2; a hike was priced)", next="16 Dec 2021", stance="On hold; December in play", tone="wait", pricing=UK)
        cp['Czechia'].update(rate=2.75, rate_disp="2.75", last="hiked 4 Nov 2021 (+125bp, 5-2)", next="22 Dec 2021", stance="Tightening fast", tone="go", pricing="not collected")
    else:
        cp['United Kingdom'].update(pricing=UK)
    if ge(R, '17'):
        cp['Hungary'].update(rate=2.10, rate_disp="2.10", last="hiked 16 Nov 2021 (+30bp)" + ("; 1W deposit 2.90% (25 Nov)" if ge(R, '26') else ("; 1W deposit 2.50% (18 Nov)" if ge(R, '19') else "")), next="14 Dec 2021")
    if ge(R, '10'):
        cp['Romania'].update(rate=1.75, rate_disp="1.75", last="hiked 9 Nov 2021 (+25bp; 50bp expected)", next="Jan 2022")
    cc = copy.deepcopy(BL['core_cpi'])
    if ge(R, '02'):
        cc['Poland'] = dict(v=6.8, m="Oct" + ("" if ge(R, '16') else " flash"))
        cc['Euro area'] = dict(v=4.1, m="Oct" + (" (core 2.0)" if ge(R, '18') else " flash (core 2.1)"))
    if ge(R, '10'):
        cc['Hungary'] = dict(v=6.5, m="Oct (core 4.7)")
    if ge(R, '12'):
        cc['United States'] = dict(v=6.2, m="Oct (core 4.6)"); cc['Czechia'] = dict(v=5.8, m="Oct"); cc['Romania'] = dict(v=7.9, m="Oct")
    if ge(R, '18'):
        cc['United Kingdom'] = dict(v=4.2, m="Oct (core 3.4)")
    note = ("Real rate = policy rate - latest CPI. Fed rate = midpoint of the range. Sources: NBP 6 Oct" + (" and 3 Nov" if hiked else "") + "; ECB 28 Oct; Fed "
            + ("3 Nov" if ge(R, '04') else "22 Sep") + "; BoE " + ("4 Nov" if ge(R, '05') else "23 Sep") + "; CNB " + ("4 Nov" if ge(R, '05') else "30 Sep") + "; MNB "
            + ("16 Nov" if ge(R, '17') else "19 Oct") + "; BNR " + ("9 Nov" if ge(R, '10') else "5 Oct") + ". CPI: GUS, Eurostat, BLS, ONS, CZSO, KSH, INS releases published by the info cut-off.")
    good = cv.get('cds5y') and cv.get('pl_bund_10y') and R not in ('2021-11-02', '2021-11-12', '2021-11-25')
    spr = (f" Poland's 5Y CDS was {cv['cds5y']}bp and the 10Y spread to Bunds {cv['pl_bund_10y']}bp (Santander daily, {L} close)." if good else "")
    core_text = (f"Regime: {GL[R].strip()} The NBP {'hiked to 1.25% on 3 Nov' if hiked else 'is at 0.50% (decision 3 Nov)'} while FRAs price {pr}; the ECB held at -0.50% on 28 Oct, "
                 + ("the Fed started tapering on 3 Nov" if ge(R, '04') else "the Fed decides on tapering on 3 Nov")
                 + (", the BoE held at 0.10% on 4 Nov and the CNB hiked to 2.75%" if ge(R, '05') else ", the BoE (0.10%) and the CNB (1.50%) decide on 4 Nov")
                 + (", the MNB is at 2.10%." if ge(R, '17') else ", the MNB is at 1.80%.") + spr + f" Fed pricing: {US}.")
    # ---------------------------------------------------------------- quasi, audit
    tk = ["<b>FPC fixed lines trade ~{lo}-{hi}bp over the POLGB curve</b> (average {avg}bp); widest ASW {widest} at {widest_asw}bp. Same State Treasury guarantee as POLGBs.",
          "<b>Best pickup: {best}</b> ({best_sp}bp vs POLGB). For buy-and-hold books the guarantee makes the pickup attractive; liquidity is the cost.",
          latest({'10-29': "<b>Supply:</b> no BGK FPC or PFR primary issue announced for November by 28 Oct; NBP purchases of guaranteed bonds have faded (last operation 13 Oct).",
                  '11-02': "<b>Supply:</b> BGK plans FPC tenders on 8 and 29 Nov; the NBP schedules a single purchase operation (17 Nov).",
                  '11-05': "<b>Supply:</b> BGK offers FPC0631 (floater) and FPC1140 on 8 Nov (minimum PLN 250m).",
                  '11-09': "<b>Supply:</b> BGK sold PLN 304.5m of FPC on 8 Nov (FPC1140 at 3.601%) plus 8m additional.",
                  '11-18': "<b>NBP:</b> the 17 Nov outright buy took only FPC0328 116.5m and PS1026 250m of PLN 2.0bn offered; BGK sold 304.5m on 8 Nov.",
                  '11-26': "<b>Supply:</b> BGK cancelled the 29 Nov FPC tender; the NBP bought FPC0328 116.5m on 17 Nov.",
                  '11-29': "<b>Supply:</b> BGK placed PLN 450m of FPC0733 after cancelling the 29 Nov tender.",
                  '11-30': "<b>NBP:</b> from December purchases (POLGB and guaranteed) only when market conditions require (29 Nov); BGK placed 450m of FPC0733."}, R),
          "<b>Use the primary market, not Catalyst:</b> trades are small retail lots and most PFR lines go weeks without a print."]
    mof_asof = latest({'10-29': "21 Oct 2021 switch", '11-05': "4 Nov 2021 switch", '11-26': "25 Nov 2021 switch"}, R)
    au = {"MoF auctions & switch results": dict(as_of=mof_asof, published="auction days", source="MoF wholesale-bond database (rows whose same-day release ISBnews/PAP confirms: 4 Nov 13:43, 25 Nov 12:27); MoF/PAP communiques",
                                                note=("November plan (29 Oct): switches on 4 and 25 Nov, no sales, no T-bills. " if ge(R, '02') else "Q4 plan (30 Sep): switches only. ") + "MoF offers are used only from their first dated mention."),
          "NBP rates, MPC comments, 2021 MPC schedule": dict(as_of=("3 Nov 2021 decision (+75bp)" if hiked else "6 Oct 2021 decision (+40bp)") + "; comments to " + WIN[R], published="<= " + WIN[R].split('-')[-1],
                                                             source="NBP/MPC; PAP/ISBnews/Bloomberg/press interviews (first dated mention)", note=""),
          "NBP asset purchases": dict(as_of=latest({'10-29': "to 28 Oct (last operation 13 Oct)", '11-02': "November schedule (29 Oct: one operation, 17 Nov)", '11-18': "17 Nov operation (PLN 366.5m)",
                                                    '11-30': "29 Nov communique (from December only when market conditions require)"}, R), published="<= " + WIN[R].split('-')[-1],
                                      source="NBP communiques via PAP/ISBnews", note="nbp.pl not reachable; times from PAP/ISBnews (upper bounds)."),
          "Bank views": dict(as_of=f"to {WIN[R]}", published=f"<= {WIN[R].split('-')[-1]}", source="PKO, Pekao, ING, mBank, Santander, Millennium, BOS, Credit Agricole, Citi, GS; PAP/ISBnews", note="Only commentary published by the info cut-off."),
          "CPI, core CPI, GDP, NBP projection": dict(as_of=("Oct 2021 CPI " + ("final" if ge(R, '16') else "flash") if ge(R, '02') else "Sep 2021 CPI") + ("; core Oct" if ge(R, '17') else "; core Sep")
                                                     + ("; Q3 GDP flash" if ge(R, '15') else "; Q2 GDP") + ("; NBP November projection" if hiked else "; NBP July projection"),
                                                     published=("29 Oct (flash)" if ge(R, '02') else "15 Oct") + (", 3/8 Nov (projection)" if hiked else "") + (", 12 Nov (GDP)" if ge(R, '15') else "")
                                                     + (", 15 Nov (final CPI)" if ge(R, '16') else "") + (", 16 Nov (core)" if ge(R, '17') else ""), source="GUS, NBP", note=""),
          "Ratings & 2021 review calendar": dict(as_of=f"to {WIN[R]}", published="agency releases", source="S&P, Fitch, Moody's; MoF; PAP", note=rat),
          "Central banks (ECB, Fed, BoE, CNB, MNB, BNR), peer CPI": dict(as_of=f"decisions and prints published by {WIN[R].split('-')[-1]}", published="release dates",
                                                                         source="ECB, Fed, BoE, CNB, MNB, NBR; Eurostat, BLS, ONS, CZSO, KSH, INS; pricing via CME FedWatch, Reuters, Trading Economics",
                                                                         note="Market pricing quoted with its own date.")}
    if ge(R, '02'):
        au["Index portfolios (TBSP.Index; 1-3Y / 1-4Y replica buckets)"] = dict(
            as_of="29 Oct 2021 change (holdings 26 Oct)", published="27 Oct 2021 (17:27)", source="GPW Benchmark TBSP.Index 'Portfel' communique",
            note="Units-only change (16 bonds); no statistics in the 2021 communique; 1-3Y / 1-4Y buckets are rule-based replicas, not published indices."
            + (" The 30 Nov change (communique 26 Nov: no entries or exits) is quoted in text only." if ge(R, '29') else ""))
    if ge(R, '23'):
        au["WZ coupons"] = dict(as_of="period from 25 Nov 2021 (WZ1122, WZ0524, WZ0525, WZ1126, WZ0528, WZ1129, WZ1131: 2.02%); WZ0124, WZ0126 0.25% from 25 Jul", published="22 Nov 2021 (PDF 11:45)",
                                source="MoF rate notice (WIBOR 6M 18/19/22 Nov: 2.01/2.02/2.04)",
                                note="Applied in the floater engine from the 25 Nov close." if ge(R, '26') else "Applied from the 25 Nov close (first close of the new period).")
    nfa = dict(input=f"New facts {WIN[R]} 2021", as_of=WIN[R], published=WIN[R],
               source="PAP feed (strefainwestorow.pl), ISBnews (inwestycje.pl), MoF, NBP, GUS, BGK, GPW Benchmark, Eurostat, BLS, ONS, Trading Economics, Reuters, ECB/Fed/BoE/CNB/MNB/NBR, rating agencies, bank research",
               note="Facts placed in the window they were first published; PAP/ISBnews times are upper bounds.")
    od = dict(policy={'nbp_reference': rate, 'nbp_deposit': 0.75 if hiked else 0.00, 'nbp_lombard': 1.75 if hiked else 1.00,
                      'last_change': "3 Nov 2021 (+75bp to 1.25%, eff. 4 Nov); 6 Oct +40bp" if hiked else "6 Oct 2021 (+40bp to 0.50%, eff. 7 Oct; first move since May 2020)",
                      'next_mpc': "2021-12-08" if hiked else "2021-11-03"},
              quasi_takeaways=tk, audit_updates=au, new_facts_audit=nfa, settlement_note=SETTLE.get(R, "normal T+2"))
    facts = dict(policy=policy, macro=macro, calendar=calendar, core_policy={'_replace': True, '_value': cp}, core_cpi={'_replace': True, '_value': cc}, core_policy_note=note, core_text=core_text)
    if R == '2021-10-29':
        od['base_facts'] = dict(policy=policy, macro=macro, calendar=calendar, core_policy=cp, core_cpi=cc, core_policy_note=note, core_text=core_text)
    else:
        od['facts'] = facts
    adds = []
    if ge(R, '05'):
        adds += [strip_op(o) for o in ops('2021-11-04')]
    if ge(R, '26'):
        adds += [strip_op(o) for o in ops('2021-11-25')]
    if adds:
        od['mof_ops_add'] = adds
    if ge(R, '26'):
        od['floaters_update'] = {t: {'coupon': 2.02, 'period_start': '2021-11-25'} for t in WZ}
    OUT[R] = od
(SP / 'nov21').mkdir(exist_ok=True)
json.dump(OUT, open(SP / 'nov21/facts_days.json', 'w'), indent=1, ensure_ascii=False)
print('ok', len(OUT), '| 4 Nov:', SW4, '| 25 Nov:', SW25)
