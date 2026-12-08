"""Entry seed spec for April 2021 = the 31 Mar 2021 report (C 30 Mar, I 30 Mar 23:59), then build the seed snapshot.
seed spec = market part (seed/market_2021-03-31.json, from build_specs_apr.py) + day facts of 31 Mar (facts_days.json) + `base`
(everything a chained snapshot would inherit: facts as of 30 Mar, standard + hand-written audit rows, core/quasi/floater inputs).
Usage: python build_seed_apr.py [--build]   (writes seed/seed_spec_2021-03-31.json; --build runs seed_snapshot + the analytics chain
into seed/2021-03-31/, which is NOT published)."""
import copy
import json
import pathlib
import subprocess
import sys

IN = pathlib.Path(__file__).resolve().parents[1]
REPO = IN.parents[3]
sys.path.insert(0, str(REPO / 'src'))
from seed_snapshot import DEFAULT_AUDIT  # noqa: E402

R, C = '2021-03-31', '2021-03-30'
M = json.load(open(IN / 'seed/market_2021-03-31.json'))
D = json.load(open(IN / 'tools/facts_days.json'))[R]
GL = json.load(open(IN / 'research/facts_global.json'))

EXTRA = [dict(input=k, as_of="", published="", source="", note="") for k in (
    "NBP rates, MPC comments, 2021 MPC schedule", "NBP bond purchases (structural OMO)", "CPI, core CPI, activity, NBP projection",
    "Ratings & 2021 review calendar", "Central banks (ECB, Fed, BoE, CNB, MNB, NBR), peer CPI")]
audit = copy.deepcopy(DEFAULT_AUDIT)
audit = audit[:-1] + EXTRA + audit[-1:]
for a in audit:
    a.update(D['audit_updates'].get(a['input'], {}))
    if a['input'] == 'NOT used (unavailable point-in-time)':
        a.update(as_of="-", published="-", source="-",
                 note="POLSTR/WIRON (did not exist in 2021); official TBSP statistics (2021 communiques print none); market-implied Fed/ECB/BoE probabilities "
                      "(no dated 2021 quotes found); the MPC minutes of the 7 Apr meeting (NBP publishes minutes after the next meeting); PFR Catalyst prints older than 1 Mar 2021 "
                      "and GPW reference prices of untraded PFR lines.")

F = copy.deepcopy(D['facts'])
base_facts = dict(policy=F['policy'], macro=F['macro'], calendar=F['calendar'],
                  core_policy=F['core_policy']['_value'], core_cpi=F['core_cpi']['_value'],
                  core_policy_note=("Real rate = policy rate − latest CPI. Fed rate = midpoint of the range. Sources: NBP/MPC 3 Mar 2021; ECB 11 Mar; Fed 17 Mar "
                                    "and SEP; BoE 18 Mar; CNB 24 Mar; MNB 23 Mar; NBR 15 Mar; CPI releases (GUS, Eurostat, BLS, ONS, CZSO, KSH, INS). Later "
                                    "decisions and prints used where published by the info cut-off (PAP Biznes, central-bank releases)."),
                  core_text=F['core_text'], audit=audit)

seed = dict(M)
seed.update({k: v for k, v in D.items() if k not in ('facts',)})
seed['facts'] = {}  # the day facts of 31 Mar are the base itself
seed.update(info_cutoff_time='2021-03-30 23:59', master='data/snapshots/_inputs/2021-master', raw='data/snapshots/_inputs/2021-04/seed/raw',
            hedge_note="The FX-implied PLN rate may differ from WIBOR 1Y (bank credit premium, FX-swap basis), so treat these pickups as indicative")
seed['base'] = dict(
    facts=base_facts,
    market_inputs=dict(curve=dict(front_anchor=dict(tau=0.25, rate=None, weight=0.5))),
    core_inputs=dict(pap_cols=dict(d6=0, m1=3, m12=5), swap_note="", fx={}, policy={},
                     hedge_note="The FX-implied PLN rate may differ from WIBOR 1Y (bank credit premium, FX-swap basis), so treat these pickups as indicative"),
    quasi_inputs=dict(
        lede=("BGK bonds for the COVID-19 Response Fund (FPC) and PFR (Financial Shield) bonds carry an explicit State Treasury guarantee, i.e. the same "
              "credit as POLGBs, and the NBP buys them in its outright operations. Prices are thin Catalyst retail closes (30 Mar 2021), so levels are "
              "indicative; PFR lines without a recent trade are listed unpriced. Spread vs POLGB = yield minus the fitted POLGB curve for the same cash "
              "flows; ASW = yield minus PLN IRS."),
        takeaways_html=D['quasi_takeaways'],
        sources="Catalyst closes of 30 Mar 2021 (GPW daily statistics); BGK/PFR issue data (ISBnews, PAP); 2021-master quasi_master.json."),
    floaters=dict(cpi_scenarios={"2.0%": 2.0, "3.0% (near the March projection)": 3.0, "4.0%": 4.0},
                  _sources="IZ0823 inflation scenarios around the NBP March 2021 projection (CPI 3.1% in 2021, 2.8% in 2022)."),
)
json.dump(seed, open(IN / f'seed/seed_spec_{R}.json', 'w'), indent=1, ensure_ascii=False)
print('seed spec written', len(json.dumps(seed)))

if '--build' in sys.argv:
    S = IN / f'seed/{R}'
    if S.exists():
        import shutil
        shutil.rmtree(S)
    log = open(IN / 'logs/seed.txt', 'w')
    for cmd in (['src/seed_snapshot.py', str(IN / f'seed/seed_spec_{R}.json'), str(S)], ['src/analytics.py', C, '--snap', str(S)],
                ['src/auction_study.py', '--snap', str(S)], ['src/floaters_linkers.py', C, '--snap', str(S)], ['src/quasi.py', C, '--snap', str(S)],
                ['src/core_compare.py', C, '--snap', str(S)], ['src/build_report.py', str(S)]):
        r = subprocess.run([sys.executable] + cmd, cwd=REPO, stdout=log, stderr=subprocess.STDOUT)
        if r.returncode:
            sys.exit(f'seed: {cmd[0]} failed, see logs/seed.txt')
    print('seed built', S)
