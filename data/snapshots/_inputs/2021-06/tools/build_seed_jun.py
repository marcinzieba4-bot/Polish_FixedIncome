"""Entry seed spec for M06: report 2021-05-31 (C 2021-05-28, I 2021-05-30 23:59) = market part (build_specs_jun.py -> SP/jun/entry_market.json)
+ base block (facts as of the entry from write_facts_jun.py, quasi texts, floater CPI scenarios). Masters: data/snapshots/_inputs/2021-master."""
import copy, json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common_jun import SP, MON, dmy, load  # noqa: E402
sys.path.insert(0, str(MON.parents[3] / 'src'))
from seed_snapshot import DEFAULT_AUDIT  # noqa: E402

R, C = '2021-05-31', '2021-05-28'
S = load(SP / 'jun/entry_market.json')
F = S['facts']
audit = copy.deepcopy(DEFAULT_AUDIT)
extra = [dict(input=k, **v) for k, v in S['audit_updates'].items() if k not in {a['input'] for a in audit}]
audit[-1:-1] = extra
audit[-1].update(source="", note="FedWatch/OIS levels (no dated June 2021 quote found); nbp.pl pages (blocked: NBP items via PAP/ISBnews); TBSP.Index level (BondSpot page shows the current value); "
                 "Catalyst closes of PFR lines that never traded (reference prices only: listed unpriced).")
base_facts = dict(policy=F['policy'], macro=F['macro'], calendar=F['calendar'], core_policy=F['core_policy']['_value'], core_cpi=F['core_cpi']['_value'],
                  core_policy_note=F['core_policy_note'], core_text=F['core_text'], audit=audit)
S.update(info_cutoff_time='2021-05-30 23:59', master='data/snapshots/_inputs/2021-master', raw=None)
S['base'] = dict(
    facts=base_facts,
    market_inputs={'curve': {'front_anchor': {'tau': 0.25, 'rate': None, 'weight': 0.5}}},
    core_inputs={'pap_cols': {'d6': 0, 'm1': 3, 'm12': 5}, 'swap_note': '', 'fx': {}, 'policy': {},
                 'hedge_note': "The FX-implied PLN rate may differ from WIBOR 1Y (bank credit premium, FX-swap basis), so treat these pickups as indicative"},
    quasi_inputs=dict(lede=f"BGK bonds for the COVID-19 Response Fund (FPC) and PFR Financial Shield bonds carry an explicit State Treasury guarantee, i.e. the same credit as POLGBs, "
                           f"and are eligible for NBP structural purchases. Prices are thin Catalyst retail closes ({dmy(C)}), so levels are indicative. Spread vs POLGB = yield minus the fitted "
                           f"POLGB curve for the same cash flows; ASW = yield minus PLN IRS.",
                      takeaways_html=S['quasi_takeaways'],
                      sources=f"Catalyst closes of {dmy(C)} (GPW Catalyst daily statistics, cross-checked with biznesradar); BGK/PFR issue data from ISBnews/PAP (2021 master quasi_master.json); "
                              "BGK 2021 FPC cap PLN 33.2bn (FPC0328 issue letter, 5 Mar 2021). PFR lines that never traded on Catalyst are listed unpriced."),
    floaters={'cpi_scenarios': {'2.5% (NBP target)': 2.5, '4.0%': 4.0, '5.0%': 5.0},
              '_sources': 'CPI scenarios around the April print (4.3%) and the 2.5% NBP target; WZ coupons and IZ0823 terms from the 2021 master (MoF notices).'})
for k in ('facts',):
    pass
(MON / 'seed').mkdir(exist_ok=True)
json.dump(S, open(MON / f'seed/seed_spec_{R}.json', 'w'), indent=1, ensure_ascii=False)
print('seed spec written', len(json.dumps(S)))
