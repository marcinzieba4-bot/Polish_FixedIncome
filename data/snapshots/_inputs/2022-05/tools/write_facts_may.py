"""Per-day point-in-time narrative for the 29 Apr 2022 (entry seed) and 2-31 May 2022 reports -> SP/may/facts_days.json (merged into
the day specs by build_specs_may.py), the seed `base` block -> SP/may/seed_base.json (make_seed_may.py) and SP/may/spec_cfg.json
(index portfolio / MoF rows per R). Every statement sits in the window in which it was first published (research/facts_*.json,
baseline_*.json, notes_*.md). Key placements (Warsaw time, CEST):
- April flash CPI 12.3% (GUS 29 Apr 10:00) -> R 2 May; final 12.4% (13 May) -> R 16 May; core 6.2%->7.7% (16 May 14:00) -> R 17 May.
- MoF May plan (PAP 29 Apr 15:03) -> R 2 May; Moody's A2 stable affirmed (29 Apr evening) -> R 2 May.
- MPC +75bp to 5.25% (5 May, PAP 16:12) -> R 6 May; Glapinski conference (6 May 15:00) -> R 9 May.
- 12 May switch: offer 10 May 15:02 -> R 11 May; result 12 May 12:20 -> R 13 May. 26 May sale: offer and result per plfacts2.
- WZ May/Nov reset 6.68% from 25 May (MoF notice 20 May) -> R 23 May text; engine master refresh switches the coupon.
- TBSP end-April change (27 Apr communique) effective after 29 Apr -> loaded by the R 2 May spec.
usage: python write_facts_may.py [SP]"""
import json, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[5]
IN = REPO / 'data/snapshots/_inputs/2022-05'
RS = IN / 'research'
SP = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/376987760527/scratchpad')
sys.path.insert(0, str(IN / 'tools'))
from cal_may import CAL, DAYS  # noqa: E402
from narr_may import *  # noqa: E402,F401,F403  (hand-written per-day texts)
import narr_may as N  # noqa: E402
FX = json.load(open(RS / 'fixings.json'))['by_date']
CV = {**json.load(open(RS / 'curves_pap_1.json')), **json.load(open(RS / 'curves_pap_2.json'))}
PL = {**json.load(open(RS / 'facts_poland_1.json'))['digest'], **(json.load(open(RS / 'facts_poland_2.json'))['digest'] if (RS / 'facts_poland_2.json').exists() else {})}
G1, G2 = json.load(open(RS / 'facts_global_1.json')), json.load(open(RS / 'facts_global_2.json'))
AB = {**G1['digest'], **G2['digest']}
GLOB = {**G1['glob'], **G2['glob']}
MASTER = json.load(open(REPO / 'data/snapshots/_inputs/2022-master/mof_operations_master.json'))
MON = {'04': 'Apr', '05': 'May'}


def k(R):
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


def mrows(date, ops):
    out = []
    for r in MASTER:
        if r['date'] == date and r['op'] in ops:
            out.append(dict(date=r['date'], settle=r['settle'], type=r['type'], op=r['op'],
                            lines=[dict(series=l['series'], sold=l['sold'], demand=l.get('demand'), avg_yld=l.get('avg_yld'), price=l.get('price')) for l in r['lines']]))
    return out


def ops_add(R):
    out = []
    for md, date, ops in N.OPS_PLACEMENT:
        if ge(R, md):
            out += mrows(date, ops)
    return out


# ---------------------------------------------------------------- policy
def nbp(R):
    if ge(R, '0506'):
        return dict(nbp_reference=5.25, nbp_deposit=4.75, nbp_lombard=5.75,
                    last_change="5 May 2022 (+75bp to 5.25%, eff. 6 May); earlier +100bp on 6 Apr and +75bp on 8 Mar 2022",
                    next_mpc="2022-06-08")
    return dict(nbp_reference=4.5, nbp_deposit=4.0, nbp_lombard=5.0,
                last_change="6 Apr 2022 (+100bp to 4.50%, eff. 7 Apr); earlier +75bp on 8 Mar and +50bp on 8 Feb 2022", next_mpc="2022-05-05")


def cpi_txt(R):
    if ge(R, '0516'):
        s = "April CPI 12.4% (final, 13 May; flash 12.3%), the highest since 1998"
    elif ge(R, '0502'):
        s = "April flash CPI 12.3% (29 Apr; 11.5% expected; food +4.2% m/m), the highest since 1998"
    else:
        s = "March CPI 11.0% (final, 15 Apr); April flash due 29 Apr (11.3-11.5% expected)"
    return s + ("; core " + N.CORE_APR + " in April (16 May)." if ge(R, '0517') else "; core 6.9% in March.")


def fiscal_txt(R):
    s = N.FISCAL_BASE
    s += latest(N.FISCAL, R) or ""
    return s + "."


def frisk_txt(R):
    s = latest(N.FRISK, R)
    s += "; NBP structural bond purchases suspended since December 2021 (no purchases in 2022)"
    s += latest(N.SUPPLY_DONE, R) or ""
    return s + ". " + latest(N.RAT, R)


def base_txt(R):
    pol = ("The NBP hiked 75bp to 5.25% on 5 May (after +100bp on 6 Apr and +75bp on 8 Mar; +2.50pp in 2022 before May)" if ge(R, '0506')
           else "The NBP reference rate is 4.50% after +100bp on 6 Apr (cycle from 0.10% in October 2021); the next decision is on 5 May")
    c = "; CPI " + ("12.4% in April" if ge(R, '0516') else ("12.3% in April (flash)" if ge(R, '0502') else "11.0% in March"))
    c += "; Q1 GDP " + (N.GDP_Q1 if ge(R, '0518') else "flash due 17 May (Q4 2021 7.3% y/y)")
    return pol + c + ". Ratings: S&P A- stable, Fitch A- stable, Moody's A2 stable. "


def plan_txt(R):
    s = N.PLAN_MAY if ge(R, '0502') else N.PLAN_Q2
    for md, t in sorted(N.PLAN_ADD.items()):
        if ge(R, md) and (md not in N.PLAN_ADD_UNTIL or not ge(R, N.PLAN_ADD_UNTIL[md])):
            s += " " + t
    return s


def timing_txt(R):
    s = latest(N.TIMING, R)
    s += (" Next MPC: 5 May (decision; +100bp consensus after the April CPI flash)." if not ge(R, '0506') else
          " Next MPC: 7-8 Jun (decision 8 Jun).")
    return s


def core_policy(R, x, L):
    hk = f"FRAs ~{abs(x)}bp of {'cuts' if x > 0 else 'hikes'} within 12M ({L} close)" if abs(x) >= 5 else f"FRAs: no net move within 12M ({L} close)"
    P = dict(bank="NBP", rate=5.25 if ge(R, '0506') else 4.5, rate_disp="5.25" if ge(R, '0506') else "4.50",
             last="hiked 5 May 2022 (+75bp to 5.25%)" if ge(R, '0506') else "hiked 6 Apr 2022 (+100bp to 4.50%)",
             next="8 Jun 2022" if ge(R, '0506') else "5 May 2022",
             stance=latest(N.NBP_STANCE, R), tone="avoid", pricing=hk)
    E = dict(bank="ECB depo", rate=-0.5, rate_disp="-0.50", last="held 14 Apr 2022 (APP to end in Q3)", next="9 Jun 2022",
             stance=latest(N.ECB_STANCE, R), tone="wait", pricing=N.ECBP[R])
    U = dict(bank="Fed", rate=0.875 if ge(R, '0505') else 0.375, rate_disp="0.75-1.00" if ge(R, '0505') else "0.25-0.50",
             last="hiked 4 May 2022 (+50bp; QT from 1 Jun)" if ge(R, '0505') else "hiked 16 Mar 2022 (+25bp)",
             next="14-15 Jun 2022" if ge(R, '0505') else "3-4 May 2022",
             stance=latest(N.FED_STANCE, R), tone="avoid", pricing=N.FEDP[R])
    K = dict(bank="BoE", rate=1.0 if ge(R, '0506') else 0.75, rate_disp="1.00" if ge(R, '0506') else "0.75",
             last="hiked 5 May 2022 (+25bp to 1.00%, 6-3)" if ge(R, '0506') else "hiked 17 Mar 2022 (+25bp to 0.75%)",
             next="16 Jun 2022" if ge(R, '0506') else "5 May 2022", stance="Hiking; CPI seen above 10% in Q4" if ge(R, '0506') else "Hiking; 25bp expected on 5 May",
             tone="avoid", pricing=N.BOEP[R])
    Z = dict(bank="CNB", rate=5.75 if ge(R, '0506') else 5.0, rate_disp="5.75" if ge(R, '0506') else "5.00",
             last="hiked 5 May 2022 (+75bp to 5.75%)" if ge(R, '0506') else "hiked 31 Mar 2022 (+50bp to 5.00%)", next="22 Jun 2022" if ge(R, '0506') else "5 May 2022",
             stance="Hiking; new board from July (Michl named governor 11 May)" if ge(R, '0512') else "Hiking", tone="avoid", pricing="no pricing found")
    H = dict(bank="MNB", rate=5.4, rate_disp="5.40", last="hiked 26 Apr 2022 (+100bp; 1W deposit rate 6.45% from 28 Apr)",
             next="31 May 2022", stance="Hiking monthly; 1W deposit rate set weekly above the base rate", tone="avoid",
             pricing="1W deposit 6.45% (held " + ("26 May)" if ge(R, '0527') else ("12 May)" if ge(R, '0513') else ("5 May)" if ge(R, '0506') else "after +30bp on 28 Apr)"))))
    O = dict(bank="BNR", rate=3.75 if ge(R, '0511') else 3.0, rate_disp="3.75" if ge(R, '0511') else "3.00",
             last="hiked 10 May 2022 (+75bp to 3.75%)" if ge(R, '0511') else "hiked 5 Apr 2022 (+50bp to 3.00%)", next="Jul 2022" if ge(R, '0511') else "10 May 2022",
             stance="Hiking", tone="avoid", pricing="not found")
    return {"Poland": P, "Euro area": E, "United States": U, "United Kingdom": K, "Czechia": Z, "Hungary": H, "Romania": O}


def core_cpi(R):
    return {"Poland": dict(v=12.4, m="Apr") if ge(R, '0516') else (dict(v=12.3, m="Apr flash") if ge(R, '0502') else dict(v=11.0, m="Mar")),
            "Euro area": (dict(v=7.4, m="Apr (core 3.5)") if ge(R, '0519') else dict(v=7.5, m="Apr flash (core 3.5)")) if ge(R, '0502') else dict(v=7.4, m="Mar (core 2.9)"),
            "United States": dict(v=8.3, m="Apr (core 6.2)") if ge(R, '0512') else dict(v=8.5, m="Mar (core 6.5)"),
            "United Kingdom": dict(v=9.0, m="Apr (core 6.2)") if ge(R, '0519') else dict(v=7.0, m="Mar (core 5.7)"),
            "Czechia": dict(v=14.2, m="Apr") if ge(R, '0511') else dict(v=12.7, m="Mar"),
            "Hungary": dict(v=9.5, m="Apr (core 10.3)") if ge(R, '0511') else dict(v=8.5, m="Mar (core 9.1)"),
            "Romania": dict(v=13.76, m="Apr") if ge(R, '0512') else dict(v=10.15, m="Mar")}


def cp_note(R):
    return ("Real rate = policy rate − latest CPI. Fed rate = midpoint of the range. Sources: NBP/MPC, ECB, Fed, BoE, CNB, MNB, NBR press releases; CPI releases of GUS, Eurostat, BLS, ONS, CZSO, KSH, INS"
            " published by the info cut-off (latest decisions: NBP " + ("5 May" if ge(R, '0506') else "6 Apr") + ", ECB 14 Apr, Fed " + ("4 May" if ge(R, '0505') else "16 Mar")
            + ", BoE " + ("5 May" if ge(R, '0506') else "17 Mar") + ", CNB " + ("5 May" if ge(R, '0506') else "31 Mar") + ", MNB 26 Apr, NBR " + ("10 May" if ge(R, '0511') else "5 Apr")
            + "). Market pricing is quoted with its own date; no dated CME FedWatch quotes were found for this period.")


AUDIT_EXTRA = ["NBP rates, MPC comments", "NBP asset purchases", "CPI, core CPI, GDP, NBP projection", "MoF supply plan & financing", "Ratings", "Bank views",
               "Central banks (ECB, Fed, BoE, CNB, MNB, NBR), peer CPI"]


def audit_updates(R):
    W = win(R); last = W.split('-')[-1]
    au = {"MoF auctions & switch results": dict(as_of=latest(N.AUCT_ASOF, R), published=latest(N.AUCT_PUB, R),
                                                source="MoF wholesale-bond database (2022 master); MoF/PAP/ISBnews communiques",
                                                note=latest(N.AUCT_NOTE, R) + " MoF offers are used only from their first dated mention."),
          "Index portfolios": dict(as_of="29 Apr 2022 change (holdings 26 Apr)" if ge(R, '0502') else "31 Mar 2022 change",
                                   published="27 Apr 2022 (PDF 17:22)" if ge(R, '0502') else "29 Mar 2022", source="GPW Benchmark 'TBSP.Index (Komunikat)'",
                                   note=("TBSP.Index only (no GPWB 1-3Y/1-4Y sub-indices in H1 2022): the 1-3Y/1-4Y buckets are rule-based replicas. 29 Apr change: no entries or exits, 16 bonds."
                                         + (" " + N.TBSP_MAY if ge(R, N.TBSP_MAY_R) else ""))),
          "WZ coupons": dict(as_of=latest(N.WZ_ASOF, R), published=latest(N.WZ_PUB, R),
                             source="MoF rate notices", note=latest(N.WZ_NOTE, R)),
          "NBP rates, MPC comments": dict(as_of=("5 May 2022 decision (+75bp)" if ge(R, '0506') else "6 Apr 2022 decision (+100bp)") + f"; comments to {W}", published=f"<= {last}",
                                          source="NBP/MPC; PAP Biznes, ISBnews, press interviews (first dated mention)", note=""),
          "NBP asset purchases": dict(as_of="suspended since December 2021", published="9 Dec 2021 (Glapiński)", source="NBP; PAP Biznes",
                                      note="No purchases in 2022; no NBP communique on reinvesting the PS0422 redemption (25 Apr) was found by the cut-off."),
          "CPI, core CPI, GDP, NBP projection": dict(as_of=("Apr CPI final" if ge(R, '0516') else ("Apr CPI flash" if ge(R, '0502') else "Mar CPI final"))
                                                     + ("; core Apr" if ge(R, '0517') else "; core Mar") + ("; Q1 GDP flash" if ge(R, '0518') else "; Q4 2021 GDP") + "; NBP March projection",
                                                     published="8-9 Mar (projection)" + (", 29 Apr (flash CPI)" if ge(R, '0502') else ", 15 Apr (CPI)")
                                                     + (", 13 May (final CPI)" if ge(R, '0516') else "") + (", 16 May (core)" if ge(R, '0517') else "") + (", 17 May (GDP flash)" if ge(R, '0518') else ""),
                                                     source="GUS, NBP", note=""),
          "MoF supply plan & financing": dict(as_of="May 2022 plan" if ge(R, '0502') else "Q2 2022 plan", published="29 Apr 2022 (PAP 15:03)" if ge(R, '0502') else "31 Mar 2022 (16:04)",
                                              source="MoF; PAP Biznes; ISBnews", note="Financing status and budget accounts from MoF statements (" + latest(N.FIN_PUB, R) + ")."),
          "Ratings": dict(as_of=f"to {W}", published="agency releases", source="S&P, Fitch, Moody's; MoF; PAP", note=latest(N.RAT, R)),
          "Bank views": dict(as_of=f"to {W}", published=f"<= {last}", source="Santander, PKO, ING, Pekao, mBank, Millennium, BOS, BNP, Goldman, Citi; via PAP Biznes and ISBnews",
                             note="Only commentary published by the info cut-off."),
          "Central banks (ECB, Fed, BoE, CNB, MNB, NBR), peer CPI": dict(as_of=f"decisions and prints published by {last}", published="release dates",
                                                                         source="ECB, Fed, BoE, CNB, MNB, NBR; Eurostat, BLS, ONS, CZSO, KSH, INS; pricing via Pound Sterling Live, PAP Biznes, bank research",
                                                                         note="Market pricing quoted with its own date; no CME FedWatch quotes were found for this period.")}
    return au


def nfa(R):
    W = win(R)
    return dict(input=f"New facts {W} 2022", as_of=W, published=W,
                source="PAP Biznes (strefainwestorow.pl), ISBnews (inwestycje.pl), MoF, NBP, GUS, BGK, GPW Benchmark, Eurostat, BLS, ONS, CZSO, KSH, Pound Sterling Live, central banks, rating agencies, bank research",
                note="Facts placed in the window they were first published; ISBnews/PAP item times are upper bounds.")


QL = ("BGK bonds for the COVID-19 Response Fund (FPC) and PFR bonds carry an explicit State Treasury guarantee; the NBP bought PLN 42.1bn of BGK and 19.8bn of PFR bonds under its"
      " 2020-21 asset-purchase programme (suspended since December 2021). Prices are thin Catalyst closes, many lines go days without a trade and PFR lines have not traded in 2022, so levels are indicative.")
TK0 = ["<b>FPC fixed lines trade ~{lo}-{hi}bp over the POLGB curve</b> (average {avg}bp); widest ASW {widest} at {widest_asw}bp. Same State Treasury guarantee as POLGBs.",
       "<b>Best pickup: {best}</b> ({best_sp}bp vs POLGB). For buy-and-hold books the guarantee makes the pickup attractive; liquidity is the cost.",
       None,
       "<b>Use primary offers, not Catalyst:</b> trades are small retail lots and some lines go days without a print."]

OUT, BASE, CFG = {}, None, {}
for R in DAYS:
    C = CAL[R]['C']; w = FX[C]['wibor']; v = CV[R]; fra = v['fra']; L = lab(C)
    fra_lab = L + " close"
    if all(x is None for x in fra.values()):   # R 2 May: carried 28 Apr table
        fra = CV['2022-04-29']['fra']; fra_lab = "28 Apr close (carried: no table for " + L + ")"
    if R == '2022-05-04':
        fra = {'1x4': 7.0, '3x6': 7.64, '6x9': 7.66, '9x12': 7.64}; fra_lab = "2 May close (implied from the 3 May table)"
    x = round((w['3m'] - fra['9x12']) * 100 / 5) * 5
    pr = f"roughly {abs(x)}bp of NBP {'cuts' if x > 0 else 'hikes'}" if abs(x) >= 5 else "no net NBP move"
    fra_s = (f"FRAs at the {fra_lab} (1x4 {fra['1x4']:.2f}, 3x6 {fra['3x6']:.2f}, 6x9 {fra['6x9']:.2f}, 9x12 {fra['9x12']:.2f} vs WIBOR 3M {w['3m']:.2f}) price {pr} within 12 months.")
    pol = nbp(R)
    V = [("The MPC hiked 75bp to 5.25% on 5 May (lombard 5.75%, deposit 4.75%) against a +100bp consensus; the statement keeps further tightening tied to bringing CPI back to target."
          if ge(R, '0506') else "The MPC hiked 100bp to 4.50% on 6 Apr (after +75bp on 8 Mar); Glapiński (13-19 Apr): decisive action continues, CPI peak in June, cuts hoped for at end-2023.")]
    V.append(latest(N.MPCV, R)); V.append(cpi_txt(R)); V.append(latest(N.SHIELD, R))
    policy = dict(nbp_reference=pol['nbp_reference'], next_mpc_label="MPC next: 8 Jun" if ge(R, '0506') else "MPC next: 5 May",
                  pricing_text=fra_s + " " + " ".join(x_ for x_ in V if x_), risk_text=N.RISK.get(k(R)) or latest(N.RISK, R))
    cpi = dict(v=12.4, m="Apr (GUS final, 13 May; flash 12.3%)") if ge(R, '0516') else (dict(v=12.3, m="Apr flash (GUS, 29 Apr; 11.5% expected)") if ge(R, '0502') else dict(v=11.0, m="Mar (GUS final, 15 Apr)"))
    cpi['m'] += ("; core " + N.CORE_APR) if ge(R, '0517') else "; core 6.9% (Mar)"
    proj = N.PROJ + ("; Q1 GDP flash " + N.GDP_Q1 + " (17 May)" if ge(R, '0518') else "; Q4 2021 GDP 7.3% y/y") + "."
    macro = dict(cpi=cpi, projection_text=proj, fiscal_text=fiscal_txt(R), fiscal_risk_text=frisk_txt(R),
                 backdrop_text=base_txt(R) + PL.get(R, '') + " Abroad: " + strip(AB[R]))
    calendar = dict(plan_text=plan_txt(R), timing_text=timing_txt(R), events=N.events(R, ge))
    cp = core_policy(R, x, L); cc = core_cpi(R)
    good = v.get('cds5y') and v.get('pl_bund_10y')
    if R == '2022-05-04':
        good = True; v = dict(v, cds5y=92, pl_bund_10y=547)
    spr = (f" Poland's 5Y CDS was {v['cds5y']}bp and the 10Y spread to Bunds {v['pl_bund_10y']}bp (Santander daily, {L} close)." if good else "")
    regime = (f"Regime: war in Ukraine, an energy shock and global tightening; the NBP {'hiked to 5.25% on 5 May' if ge(R, '0506') else 'is at 4.50% (decision 5 May)'} while FRAs price {pr}; "
              f"the ECB is at -0.50% ({'July lift-off signalled' if ge(R, '0512') else 'a July hike debated'}), the Fed at {'0.75-1.00% after +50bp on 4 May' if ge(R, '0505') else '0.25-0.50% (50bp expected on 4 May)'}, "
              f"the BoE at {'1.00%' if ge(R, '0506') else '0.75%'}, the CNB at {'5.75%' if ge(R, '0506') else '5.00%'} and the MNB at 5.40% (1W deposit 6.45%).")
    core_text = regime + spr + " " + GLOB[R].strip()
    tk = list(TK0); tk[2] = latest(N.SUP, R)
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
    if R == '2022-05-02':
        CFG[R] = dict(index_portfolios='data/snapshots/_inputs/2022-master/index_portfolios_2022-04-29.json')
    if R == DAYS[0]:
        BASE = dict(policy=policy, macro=macro, calendar=calendar, core_policy=cp, core_cpi=cc, core_policy_note=cp_note(R), core_text=core_text)
(SP / 'may').mkdir(parents=True, exist_ok=True)
json.dump(OUT, open(SP / 'may/facts_days.json', 'w'), indent=1, ensure_ascii=False)
json.dump(CFG, open(SP / 'may/spec_cfg.json', 'w'), indent=1, ensure_ascii=False)
json.dump(dict(facts=BASE, quasi=dict(lede=QL, takeaways_html=[TK0[0], TK0[1], N.SUP['0429'], TK0[3]],
                                      sources="Catalyst daily statistics (GPW); BGK and PFR issue terms (2022 master quasi_master.json)"),
               floaters={"cpi_scenarios": {"8%": 8.0, "10.8% (NBP March projection, 2022)": 10.8, "14%": 14.0},
                         "_sources": "IZ0823 indexation: GUS CPI (2022 master floaters_master.json); scenario centre = NBP March 2022 projection for 2022 (central path)"},
               audit_extra=AUDIT_EXTRA), open(SP / 'may/seed_base.json', 'w'), indent=1, ensure_ascii=False)
print('ok', len(OUT), 'days')
