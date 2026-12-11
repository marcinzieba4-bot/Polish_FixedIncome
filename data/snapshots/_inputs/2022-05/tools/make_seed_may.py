"""Entry seed spec for the May 2022 chain: report R 2022-04-29 (C 28 Apr, I 28 Apr 23:59) = the 29 Apr day spec (build_specs_may.py)
+ a `base` block (write_facts_may.py -> SP/may/seed_base.json; baseline research in research/baseline_poland.json, baseline_global.json).
Writes _inputs/2022-05/seed/seed_spec_2022-04-29.json. usage: python make_seed_may.py [SP]"""
import copy, json, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[5]
SP = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/376987760527/scratchpad')
sys.path.insert(0, str(REPO / 'src'))
from seed_snapshot import DEFAULT_AUDIT  # noqa: E402
S = json.load(open(SP / 'may/specs/2022-04-29.json'))
B = json.load(open(SP / 'may/seed_base.json'))
audit = copy.deepcopy(DEFAULT_AUDIT)
extra = [dict(input=n, as_of="", published="", source="", note="") for n in B['audit_extra']]
audit = audit[:-1] + extra + [dict(input="NOT used (unavailable point-in-time)", as_of="", published="", source="",
                                   note="Live Bloomberg/LSEG screens; CME FedWatch probabilities (unless quoted with a date in the window); any page or revision published after the info cut-off.")]
F = copy.deepcopy(B['facts']); F['audit'] = audit
S.update(info_cutoff_time="2022-04-28 23:59", master="data/snapshots/_inputs/2022-master")
S['base'] = dict(
    facts=F,
    market_inputs={"curve": {"front_anchor": {"tau": 0.25, "rate": None, "weight": 0.5}}},
    core_inputs={"pap_cols": {"d6": 0, "m1": 3, "m12": 5}, "swap_note": "", "fx": {}, "policy": {},
                 "hedge_note": "The FX-implied PLN rate may differ from WIBOR 1Y (bank credit premium, FX-swap basis), so treat these pickups as indicative"},
    quasi_inputs=B['quasi'],
    floaters=B['floaters'],
    index_portfolios='data/snapshots/_inputs/2022-05/index_portfolios_2022-03-31_pit.json')  # master copy minus two post-2022 remarks (rulebook end date, 28 Nov 2022 sub-indices)
out = REPO / 'data/snapshots/_inputs/2022-05/seed/seed_spec_2022-04-29.json'
json.dump(S, open(out, 'w'), indent=1, ensure_ascii=False)
print('wrote', out)
