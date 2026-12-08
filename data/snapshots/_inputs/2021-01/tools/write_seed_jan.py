"""Write the January entry seed spec: seed/seed_spec_2020-12-30.json (R 30 Dec 2020, C 29 Dec, I 29 Dec 23:59).
= the day spec of 30 Dec (build_specs_jan.build) + the base block (facts of 30 Dec from write_facts_jan.facts_for, audit rows,
market/core/quasi/floater bases). Schema: data/snapshots/_inputs/2021-engine/ENGINE_2021.md.
Run from the repo root after write_facts_jan.py: python data/snapshots/_inputs/2021-01/tools/write_seed_jan.py"""
import copy
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_specs_jan as B  # noqa: E402
import write_facts_jan as W  # noqa: E402

R = '2020-12-30'
spec = B.build(R)
ex = W.day_extras(R)
ex.pop('mof_ops_add', None)
f = W.facts_for(R)
plain = {k: (v['_value'] if isinstance(v, dict) and v.get('_replace') else v) for k, v in f.items()}
AUD = [
    dict(input="POLGB prices & yields", as_of="", published="", source="Treasury BondSpot Poland closing fixing + session summary", note=""),
    dict(input="Index portfolios", as_of="", published="", source="GPW Benchmark 'TBSP.Index (Komunikat)' portfolio communique", note=""),
    dict(input="PLN IRS curve", as_of="", published="", source="", note=""),
    dict(input="WIBOR", as_of="", published="", source="GPW Benchmark (WIBOR/WIBID fixings)", note=""),
    dict(input="FRA strip", as_of="", published="", source="", note=""),
    dict(input="MoF auctions & switch results", as_of="", published="auction days", source="MoF wholesale-bond database; MoF/PAP communiques", note=""),
    dict(input="NBP asset purchases", as_of="", published="", source="", note=""),
    dict(input="Fixing history (auction study, charts)", as_of="", published="daily", source="Treasury BondSpot Poland fixing archive (session D master, from 24 Aug 2020)", note=""),
    dict(input="WZ coupons", as_of="", published="", source="MoF rate notices", note=""),
    dict(input="NBP rates, MPC comments, 2021 MPC schedule", as_of="", published="", source="", note=""),
    dict(input="Bank views", as_of="", published="", source="", note=""),
    dict(input="CPI, core CPI, GDP, NBP projection", as_of="", published="", source="", note=""),
    dict(input="Ratings & 2021 review calendar", as_of="", published="", source="", note=""),
    dict(input="Bund curve, UST curve, €STR, SOFR", as_of="", published="", source="", note=""),
    dict(input="EURIBOR, PRIBOR, BUBOR", as_of="", published="", source="", note=""),
    dict(input="Cross-country yields", as_of="", published="", source="", note=""),
    dict(input="Central banks (ECB, Fed, BoE, CNB, MNB, BNR), peer CPI", as_of="", published="", source="", note=""),
    dict(input="BGK FPC prices & plans", as_of="", published="", source="Catalyst (GPW daily statistics)", note=""),
    dict(input="NOT used (unavailable point-in-time)", as_of="", published="", source="", note=""),
]
for a in AUD:
    a.update(ex['audit_updates'].get(a['input'], {}))
plain['audit'] = AUD
HEDGE = "The FX-implied PLN rate may differ from WIBOR 1Y (bank credit premium, FX-swap basis), so treat these pickups as indicative"
spec.update(ex)
spec.update(info_cutoff_time="2020-12-29 23:59", master="data/snapshots/_inputs/2021-master", raw=None,
            settlement_note="T+2 = 5 Jan 2021 (no session on 31 Dec 2020 and 1 Jan 2021)", hedge_note=HEDGE)
spec.pop('raw')
spec['base'] = dict(
    facts=plain,
    market_inputs={"curve": {"front_anchor": {"tau": 0.25, "rate": None, "weight": 0.5}}},
    core_inputs={"pap_cols": {"d6": 0, "m1": 3, "m12": 5}, "swap_note": "", "fx": {}, "policy": {}, "hedge_note": HEDGE},
    quasi_inputs=dict(
        lede=("BGK bonds for the COVID-19 Response Fund (FPC) and PFR (Polish Development Fund) bonds carry an explicit State Treasury guarantee, i.e. the same credit as POLGBs, "
              "and the NBP buys them in its structural operations. Prices are thin Catalyst closes (29 Dec 2020; several PFR lines have not traded for months), so levels are indicative. "
              "Spread vs POLGB = yield minus the fitted POLGB curve for the same cash flows; ASW = yield minus PLN IRS."),
        takeaways_html=W.takeaways(R),
        sources=("Catalyst closes of 29 Dec 2020 (GPW Catalyst daily statistics, cross-checked with biznesradar); BGK/PFR issue data and NBP purchases from ISBnews/PAP "
                 "(session D quasi_master.json). Yields recomputed with annual ACT/ACT coupons on each bond's anniversary dates.")),
    floaters={"cpi_scenarios": {"1.5%": 1.5, "2.6% (NBP 2021 proj.)": 2.6, "3.5%": 3.5},
              "_sources": "WZ coupons and IZ0823 terms from session D floaters_master.json (MoF rate notices); CPI scenarios around the NBP November 2020 projection (2.6% in 2021)."},
)
spec['facts'] = f
out = W.J / 'seed' / f'seed_spec_{R}.json'
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(spec, indent=1, ensure_ascii=False))
print('wrote', out, 'keys', list(spec))
