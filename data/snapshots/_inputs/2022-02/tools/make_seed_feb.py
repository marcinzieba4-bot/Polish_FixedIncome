"""Entry seed spec for the February 2022 chain: report R 2022-01-31 (C 28 Jan, I 30 Jan 23:59) = the 31 Jan day spec (build_specs_feb.py)
+ a `base` block (write_facts_feb.py -> SP/feb/seed_base.json; baseline research in research/baseline_poland.json, baseline_global.json).
Writes _inputs/2022-02/seed/seed_spec_2022-01-31.json. usage: python make_seed_feb.py [SP]"""
import copy, json, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[5]
SP = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/792411463440/scratchpad')
sys.path.insert(0, str(REPO / 'src'))
from seed_snapshot import DEFAULT_AUDIT  # noqa: E402
S = json.load(open(SP / 'feb/specs/2022-01-31.json'))
B = json.load(open(SP / 'feb/seed_base.json'))
audit = copy.deepcopy(DEFAULT_AUDIT)
extra = [dict(input=n, as_of="", published="", source="", note="") for n in B['audit_extra']]
audit = audit[:-1] + extra + [dict(input="NOT used (unavailable point-in-time)", as_of="", published="", source="",
                                   note="Live Bloomberg/LSEG screens; CME FedWatch probabilities (none used); any page or revision published after the info cut-off.")]
F = copy.deepcopy(B['facts']); F['audit'] = audit
S.update(info_cutoff_time="2022-01-30 23:59", master="data/snapshots/_inputs/2022-master")  # raw folder (bondspot_<C>.json, core_<C>.json) is given on the command line
S['base'] = dict(
    facts=F,
    market_inputs={"curve": {"front_anchor": {"tau": 0.25, "rate": None, "weight": 0.5}}},
    core_inputs={"pap_cols": {"d6": 0, "m1": 3, "m12": 5}, "swap_note": "", "fx": {}, "policy": {},
                 "hedge_note": "The FX-implied PLN rate may differ from WIBOR 1Y (bank credit premium, FX-swap basis), so treat these pickups as indicative"},
    quasi_inputs=B['quasi'],
    floaters=B['floaters'])
out = REPO / 'data/snapshots/_inputs/2022-02/seed/seed_spec_2022-01-31.json'
json.dump(S, open(out, 'w'), indent=1, ensure_ascii=False)
print('wrote', out)
