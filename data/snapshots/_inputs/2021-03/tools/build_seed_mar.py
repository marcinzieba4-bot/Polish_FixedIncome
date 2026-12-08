"""Write the entry seed spec seed/seed_spec_2021-02-26.json (report R 26 Feb 2021, C 25 Feb, window 25 Feb): the market part from
build_specs_mar.market(), the day block and the base (state of knowledge at 25 Feb 23:59) from facts_days.json['2021-02-26']."""
import copy, json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_specs_mar import market, IN  # noqa: E402
R, C, I = '2021-02-26', '2021-02-25', '2021-02-25'
FD = json.load(open(IN / 'facts_days.json'))[R]
spec = market(R, C, I)
spec.update(info_cutoff_time='2021-02-25 23:59', master='data/snapshots/_inputs/2021-master', settlement_note='normal T+2 (settles 2 Mar)')
spec.update({k: v for k, v in FD.items() if k not in ('facts',)})
f = FD['facts']
spec['facts'] = {'policy': f['policy']}
bf = {k: (v['_value'] if isinstance(v, dict) and v.get('_replace') else v) for k, v in f.items()}
bf['audit'] = None
spec['base'] = dict(
    facts=bf,
    market_inputs={'curve': {'front_anchor': {'tau': 0.25, 'rate': None, 'weight': 0.5}}},
    core_inputs={'pap_cols': {'d6': 0, 'm1': 3, 'm12': 5}, 'swap_note': '', 'fx': {}, 'policy': {},
                 'hedge_note': 'The FX-implied PLN rate may differ from WIBOR 1Y (bank credit premium, FX-swap basis), so treat these pickups as indicative'},
    quasi_inputs={'lede': ("BGK bonds for the COVID-19 Response Fund (FPC) and PFR bonds carry an explicit State Treasury guarantee, i.e. the same credit as POLGBs, "
                           "and the NBP buys them in its purchase operations. Prices are thin Catalyst closes (25 Feb 2021), so levels are indicative. "
                           "Spread vs POLGB = yield minus the fitted POLGB curve for the same cash flows; ASW = yield minus PLN IRS."),
                  'takeaways_html': FD['quasi_takeaways'],
                  'sources': ("Catalyst closes of 25 Feb 2021 (GPW Catalyst daily statistics); BGK and PFR issue releases (ISBnews/PAP); NBP outright-purchase results. "
                              "Yields recomputed with annual ACT/ACT coupons.")},
    floaters={'cpi_scenarios': {'2.0%': 2.0, '3.0% (near the NBP path)': 3.0, '4.0%': 4.0},
              '_sources': 'CPI scenarios for the IZ0823 indexation: 2-4% around the NBP November 2020 path (2021 CPI ~2.6%) and the January print (2.7%).'})
(IN / 'seed').mkdir(exist_ok=True)
json.dump(spec, open(IN / 'seed' / f'seed_spec_{R}.json', 'w'), indent=1, ensure_ascii=False)
print('seed spec ok', sorted(spec))
