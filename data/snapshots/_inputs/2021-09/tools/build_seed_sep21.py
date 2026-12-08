"""Seed spec of the 31 Aug 2021 report (entry snapshot of the September 2021 chain; C 30 Aug, I 30 Aug 23:59):
market part = seed/market_2021-08-31.json (build_specs_sep21.py), base facts = research/baseline_poland.json (Polish state of knowledge at I)
+ seed/base_core_2021-08-31.json (core central banks / CPI at I, from research/baseline_global.json via wk_sep21_global.py).
Writes seed/seed_spec_2021-08-31.json (schema: data/snapshots/_inputs/2021-engine/ENGINE_2021.md)."""
import json
import pathlib

M = pathlib.Path(__file__).resolve().parents[1]
mk = json.load(open(M / 'seed/market_2021-08-31.json'))
BP = json.load(open(M / 'research/baseline_poland.json'))
BC = json.load(open(M / 'seed/base_core_2021-08-31.json'))
spec = dict(mk)
spec.update(info_cutoff_time="2021-08-30 23:59", master="data/snapshots/_inputs/2021-master",
            policy={'nbp_reference': 0.10, 'nbp_deposit': 0.00, 'nbp_lombard': 0.50, 'last_change': "28 May 2020 (-40bp to 0.10%, eff. 29 May 2020); held since",
                    'next_mpc': "2021-09-08"},
            audit_updates={"Index portfolios": dict(as_of="30 Jul 2021 change (holdings 27 Jul)", published="28 Jul 2021 (PDF 17:22)", source="GPW Benchmark 'TBSP.Index (Komunikat)'",
                                                    note="No entries or exits; the 31 Aug change (communique 27 Aug: unit changes only) takes effect after the 31 Aug session. TBSP 1-3Y / 1-4Y buckets are replicas.")},
            new_facts_audit=dict(input="New facts 30 Aug 2021", as_of="30 Aug", published="30 Aug",
                                 source="PAP Biznes (strefainwestorow.pl), ISBnews, MoF, NBP, GUS, BGK, GPW Benchmark, Santander daily, Fitch",
                                 note="Entry snapshot (seed): state of knowledge at 30 Aug 2021 23:59; facts placed in the window they were first published."))
facts = dict(policy=BP['policy'], macro=BP['macro'], calendar=BP['calendar'], **BC['facts'])
spec['base'] = dict(
    facts=dict(facts, audit=None),
    market_inputs={"curve": {"front_anchor": {"tau": 0.25, "rate": None, "weight": 0.5}}},
    core_inputs={"pap_cols": {"d6": 0, "m1": 3, "m12": 5}, "swap_note": "", "fx": {}, "policy": {},
                 "hedge_note": "The FX-implied PLN rate may differ from WIBOR 1Y (bank credit premium, FX-swap basis), so treat these pickups as indicative"},
    quasi_inputs={"lede": "BGK bonds for the COVID-19 Response Fund (FPC) and PFR bonds carry an explicit State Treasury guarantee, i.e. the same credit as POLGBs, and the NBP buys both under its asset-purchase programme. "
                          "Prices are thin Catalyst closes (30 Aug 2021), so levels are indicative. Spread vs POLGB = yield minus the fitted POLGB curve for the same cash flows; ASW = yield minus PLN IRS.",
                  "takeaways_html": ["<b>FPC fixed lines trade ~{lo}-{hi}bp over the POLGB curve</b> (average {avg}bp); widest ASW {widest} at {widest_asw}bp. Same State Treasury guarantee as POLGBs.",
                                     "<b>Best pickup: {best}</b> ({best_sp}bp vs POLGB). The NBP buys FPC and PFR bonds under its asset-purchase programme, which caps the spread; Catalyst liquidity is the cost.",
                                     "<b>Supply:</b> BGK sold PLN 0.60bn of FPC on 11 Aug (FPC0328, FPC0631) plus 0.11bn additional; September tenders are announced on 31 Aug.",
                                     "<b>Use auctions, not Catalyst:</b> trades are small retail lots and some lines (most PFR) go weeks or months without a print."],
                  "sources": "Catalyst closes of 30 Aug 2021 (GPW Catalyst daily statistics files); BGK/PFR issue communiques via ISBnews/PAP; quasi_master.json (session D). Yields recomputed with annual ACT/ACT coupons."},
    floaters={"cpi_scenarios": {"2.5% (NBP target)": 2.5, "4.0% (between the July NBP path and current CPI)": 4.0, "5.5% (near current CPI)": 5.5},
              "_sources": "IZ0823 indexation scenarios: NBP target 2.5%; NBP July projection CPI 4.2% (2021) / 3.3% (2022); July CPI 5.0% (GUS 13 Aug)."})
json.dump(spec, open(M / 'seed/seed_spec_2021-08-31.json', 'w'), indent=1, ensure_ascii=False)
print('seed spec ok')
