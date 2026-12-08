"""Core central banks, peer CPI and the regime sentence for the September 2021 reports (research/baseline_global.json,
facts_global_1/2.json: digest, glob, fed/ecb/boe pricing by R, cb_decisions and cpi rows with publication times, Warsaw).
A decision or print is used from the first report whose info cut-off (evening before R) is after its publication."""
import copy
import json
import pathlib

RS = pathlib.Path(__file__).resolve().parents[1] / 'research'
BG = json.load(open(RS / 'baseline_global.json'))
G1, G2 = json.load(open(RS / 'facts_global_1.json')), json.load(open(RS / 'facts_global_2.json'))
GD = {**G1['digest'], **G2['digest']}
GL = {**G1['glob'], **G2['glob']}
FEDP = {**G1['fed_pricing_by_R'], **G2['fed_pricing_by_R']}
ECBP = {**G1['ecb_pricing'], **G2['ecb_pricing']}
BOEP = {**G1['boe_pricing'], **G2['boe_pricing']}
ge = lambda R, d: R >= d


def cpi_rows(R):
    """latest CPI per country published before R (publication date < R)."""
    out = {}
    for x in G1['cpi'] + G2['cpi']:
        if x['published'][:10] < R:
            out.setdefault(x['country'], []).append(x)
    return {k: sorted(v, key=lambda x: x['published'])[-1] for k, v in out.items()}


def short(s, n=150):
    s = s.split('; ')[0] if len(s) > n else s
    return s if len(s) <= n else s[:n - 1].rsplit(' ', 1)[0] + '…'


def core_blocks(R, C, x, pr, cv):
    cp = copy.deepcopy(BG['core_policy'])
    held = ge(R, '2021-09-09')
    cp['Poland'].update(last="held 8 Sep 2021 (0.10%)" if held else "held 8 Jul 2021 (0.10%)", next="6 Oct 2021" if held else "8 Sep 2021",
                        stance=("On hold; Glapiński: no consensus for a hike, November projection key" if ge(R, '2021-09-10') else
                                ("On hold; QE tapered de facto" if ge(R, '2021-09-07') else "On hold; QE (POLGB/BGK/PFR purchases) running")),
                        tone="wait", pricing=(f"FRAs ~{abs(x)}bp of {'hikes' if x > 0 else 'cuts'} within 12M ({int(C[8:])} {'Aug' if C[5:7] == '08' else 'Sep'} close)" if abs(x) >= 5 else "FRAs: no net move within 12M"))
    cp['Euro area'].update(pricing=short(ECBP[R]))
    if ge(R, '2021-09-10'):
        cp['Euro area'].update(last="held 9 Sep (-0.50%; PEPP at a 'moderately lower' pace)", next="28 Oct 2021", stance="On hold; PEPP slowed, review in December", tone="wait")
    cp['United States'].update(pricing=short(FEDP[R]))
    if ge(R, '2021-09-23'):
        cp['United States'].update(last="held 22 Sep (QE moderation 'may soon be warranted'; 9 of 18 dots for a 2022 hike)", next="2-3 Nov 2021",
                                   stance="On hold; taper likely announced in November", tone="avoid")
    cp['United Kingdom'].update(pricing=short(BOEP[R]))
    if ge(R, '2021-09-24'):
        cp['United Kingdom'].update(last="held 23 Sep (0.10%; APF 7-2; case for modest tightening strengthened)", next="4 Nov 2021",
                                    stance="On hold; hikes from early 2022 debated", tone="avoid")
    if ge(R, '2021-09-22'):
        cp['Hungary'].update(rate=1.65, rate_disp="1.65", last="hiked 21 Sep (+15bp to 1.65%; smaller step)", next="19 Oct 2021", stance="Tightening in smaller steps", tone="go")
    cp['Poland'].pop('_note', None)
    cc = copy.deepcopy(BG['core_cpi'])
    rows = cpi_rows(R)
    for k, nm in (('Euro area', 'Euro area'), ('United States', 'United States'), ('United Kingdom', 'United Kingdom'), ('Czechia', 'Czechia'), ('Hungary', 'Hungary'), ('Romania', 'Romania')):
        r = rows.get(nm)
        if r:
            per = r['period'].replace(' 2021', '')
            cc[k] = dict(v=r['value'], m=per + (f" (core {r['core']})" if r.get('core') is not None else ""))
    from write_facts_sep21 import CPI, latest
    v, m = latest(CPI, R)
    cc['Poland'] = dict(v=v, m=m.split(' (')[0])
    note = (BG['core_policy_note'].split(' CPI:')[0] + " Later decisions and CPI prints used where published by the info cut-off (ECB 9 Sep, MNB 21 Sep, FOMC 22 Sep, BoE 23 Sep; "
            "Eurostat, BLS, ONS, CZSO, KSH, INS).")
    spr = cv.get('pl_bund_10y')
    ctext = (f"Regime ({int(C[8:])} {'Aug' if C[5:7] == '08' else 'Sep'} close): the NBP {'held at 0.10% on 8 Sep' if held else 'is at 0.10% (decision 8 Sep)'} with QE running while FRAs price {pr}; "
             + ("the ECB slowed PEPP on 9 Sep, " if ge(R, '2021-09-10') else "the ECB (-0.50%) meets 9 Sep on the PEPP pace, ")
             + ("the Fed signalled a November taper on 22 Sep, the BoE (23 Sep) saw a strengthened case for tightening, " if ge(R, '2021-09-24') else
                ("the Fed signalled tapering 'soon' on 22 Sep, " if ge(R, '2021-09-23') else "the FOMC meets 21-22 Sep on tapering, "))
             + ("the CNB (0.75%) and MNB (1.65% after +15bp on 21 Sep) keep hiking." if ge(R, '2021-09-22') else "the CNB (0.75%) and MNB (1.50%) are hiking.")
             + (f" Poland's 10Y spread to Bunds was {spr:.0f}bp (Santander, benchmark bonds)." if spr else "")
             + " " + GD[R].split(': ', 1)[-1])
    return cp, cc, note, ctext


def base_core():
    cp = copy.deepcopy(BG['core_policy'])
    cp['Poland']['last'] = "held 8 Jul 2021 (0.10%)"  # the 24 Aug non-decision meeting is not confirmed by a dated source (plfacts1)
    return {'facts': dict(core_policy=cp, core_cpi=BG['core_cpi'], core_policy_note=BG['core_policy_note'], core_text=BG['core_text'])}
