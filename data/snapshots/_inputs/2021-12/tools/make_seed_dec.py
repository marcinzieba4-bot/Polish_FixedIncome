"""Entry seed spec for the December 2021 chain: report R 2021-11-30 (C 29 Nov, I 29 Nov 23:59) = the 30 Nov day spec (build_specs_dec.py)
+ a `base` block (write_facts_dec.py -> SP/dec/seed_base.json; baseline research in research/baseline_poland.json, baseline_global.json).
Writes _inputs/2021-12/seed/seed_spec_2021-11-30.json. usage: python make_seed_dec.py [SP]"""
import copy, json, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[5]
SP = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/739078779676/scratchpad')
sys.path.insert(0, str(REPO / 'src'))
from seed_snapshot import DEFAULT_AUDIT  # noqa: E402
S = json.load(open(SP / 'dec/specs/2021-11-30.json'))
B = json.load(open(SP / 'dec/seed_base.json'))
audit = copy.deepcopy(DEFAULT_AUDIT)
extra = [dict(input=n, as_of="", published="", source="", note="") for n in B['audit_extra']]
audit = audit[:-1] + extra + [dict(input="NOT used (unavailable point-in-time)", as_of="", published="", source="",
                                   note="Live Bloomberg/LSEG screens; CME FedWatch probabilities (none found dated in the window); any page or revision published after the info cut-off.")]
F = copy.deepcopy(B['facts']); F['audit'] = audit
S.update(info_cutoff_time="2021-11-29 23:59", master="data/snapshots/_inputs/2021-master")  # raw folder (bondspot_<C>.json, core_<C>.json) is given on the command line
S['base'] = dict(
    facts=F,
    market_inputs={"curve": {"front_anchor": {"tau": 0.25, "rate": None, "weight": 0.5}}},
    core_inputs={"pap_cols": {"d6": 0, "m1": 3, "m12": 5}, "swap_note": "", "fx": {}, "policy": {},
                 "hedge_note": "The FX-implied PLN rate may differ from WIBOR 1Y (bank credit premium, FX-swap basis), so treat these pickups as indicative"},
    quasi_inputs=B['quasi'],
    floaters={"cpi_scenarios": {"3.5%": 3.5, "5.8% (NBP Nov projection, 2022)": 5.8, "8.0%": 8.0},
              "_sources": "IZ0823 indexation: GUS CPI (2021 master floaters_master.json); scenario centre = NBP November 2021 projection for 2022 (3 Nov)"})
out = REPO / 'data/snapshots/_inputs/2021-12/seed/seed_spec_2021-11-30.json'
json.dump(S, open(out, 'w'), indent=1, ensure_ascii=False)
print('wrote', out)
