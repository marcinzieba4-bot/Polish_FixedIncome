"""Entry seed spec for July 2021: the 30 Jun 2021 report (C 29 Jun, I 29 Jun 23:59) = day spec (market part from build_specs_jul.py
-> jul/seed_market.json, which already carries the 30 Jun facts of write_facts_jul.py) + a "base" block (what a chained snapshot would
inherit): facts (from the 30 Jun day facts; baseline research in research/facts_poland_1.json "baseline" and facts_global_1.json "baseline"),
a full audit skeleton, quasi lede/sources, floater CPI scenarios, hedge note. Output: _inputs/2021-07/seed/seed_spec_2021-06-30.json."""
import json
import pathlib

SP = pathlib.Path('/tmp/claude-0/s/796656449330/scratchpad')
OUT = pathlib.Path('/home/user/Polish_FixedIncome/data/snapshots/_inputs/2021-07/seed')
S = json.load(open(SP / 'jul/seed_market.json'))
F = S['facts']
row = lambda i, src='', note='': dict(input=i, as_of='', published='', source=src, note=note)
AUDIT = [row("POLGB prices & yields", "Treasury BondSpot Poland closing fixing + session summary"),
         row("Index portfolios", "GPW Benchmark 'TBSP.Index' communique"),
         row("PLN IRS curve"), row("WIBOR", "GPW Benchmark (WIBOR/WIBID fixings)"), row("FRA strip"),
         row("MoF auctions & switch results", "MoF wholesale-bond database; MoF/PAP communiques", "MoF offers are used only from their first dated mention."),
         row("Fixing history (auction study, charts)", "Treasury BondSpot Poland fixing archive (from 24 Aug 2020)"),
         dict(input="Q3 2021 plan, July supply, financing, cash", as_of="Q3 and July plans (30 Jun 2021); financing ~75% (24 Jun)", published="30 Jun 2021 (gov.pl page date)",
              source="MoF quarterly/monthly supply plans; MoF financing statements via PAP", note="Before 1 Jul only the June plan and the 24 Jun statement are known."),
         row("NBP rates, MPC comments, 2021 MPC schedule"), row("CPI, core CPI, GDP, NBP projection"), row("Ratings & 2021 review calendar"), row("Bank views"),
         row("WZ coupons", "MoF rate notices"), row("Bund curve, UST curve, €STR, SOFR"), row("EURIBOR, PRIBOR, BUBOR"), row("Cross-country yields"),
         row("Central banks (ECB, Fed, BoE, CNB, MNB, BNR), peer CPI"), row("BGK FPC prices & plans", "Catalyst (GPW) daily session statistics"),
         dict(input="NOT used (unavailable point-in-time)", as_of="—", published="—",
              source="EUR/CZK/HUF swap curves, EUR/PLN forward points & basis, Poland Eurobond yields, POLSTR/WIRON (not in existence in 2021), 7Y PLN IRS (not printed)",
              note="Peer comparison uses a rolling 1Y IBOR hedge instead of matched swaps; flagged where used.")]
cp = F['core_policy']['_value']; cc = F['core_cpi']['_value']
base = dict(
    facts=dict(policy=F['policy'], macro=F['macro'], calendar=F['calendar'], core_policy=cp, core_cpi=cc,
               core_policy_note=F['core_policy_note'], core_text=F['core_text'], audit=AUDIT),
    market_inputs={"curve": {"front_anchor": {"tau": 0.25, "rate": None, "weight": 0.5}}},
    core_inputs={"pap_cols": {"d6": 0, "m1": 3, "m12": 5}, "swap_note": "", "fx": {}, "policy": {}, "hedge_note": S['hedge_note']},
    quasi_inputs=dict(lede=("BGK bonds for the COVID-19 Response Fund (FPC) and PFR bonds carry an explicit State Treasury guarantee, i.e. the same credit as POLGBs; "
                            "the NBP also buys them in its QE operations. Prices are thin Catalyst retail closes (29 Jun 2021), so levels are indicative. "
                            "Spread vs POLGB = yield minus the fitted POLGB curve for the same cash flows; ASW = yield minus PLN IRS."),
                      takeaways_html=S['quasi_takeaways'],
                      sources=("Catalyst closes of 29 Jun 2021 (GPW Catalyst daily statistics); BGK FPC terms and 2021 issues and PFR lines from the 2021 master (quasi_master.json); "
                               "BGK/PAP communiques. Yields recomputed with annual ACT/ACT coupons.")),
    floaters={"cpi_scenarios": {"2.5% (NBP target)": 2.5, "3.5%": 3.5, "4.5%": 4.5},
              "_sources": "IZ0823 indexation scenarios around the NBP target and the July projection range; WZ coupons from the 2021 master (MoF rate notices)."})
seed = dict(_note="Entry seed of the July 2021 series (report 30 Jun 2021). Market part: build_specs_jul.py; facts: write_facts_jul.py; base: make_seed_jul.py. Schema: _inputs/2021-engine/ENGINE_2021.md.",
            **{k: v for k, v in S.items()}, info_cutoff_time="2021-06-29 23:59", master="data/snapshots/_inputs/2021-master",
            raw="data/snapshots/_inputs/2021-07/seed/raw", base=base)
OUT.mkdir(parents=True, exist_ok=True)
json.dump(seed, open(OUT / 'seed_spec_2021-06-30.json', 'w'), indent=1, ensure_ascii=False)
print('seed spec written', len(json.dumps(seed)))
