"""Entry seed spec for the November 2021 chain: report R = 29 Oct 2021 (C 28 Oct, I 28 Oct 23:59).
Market part from build_specs_nov21.spec_for(); `base` = the state of knowledge at I from agent_baseline/baseline.json
(base_facts_draft, reviewed) + the window-28-Oct facts (agent_plfacts1 / agent_global1, window_report_date 2021-10-29).
Writes _inputs/2021-11/seed/seed_spec_2021-10-29.json."""
import copy, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_specs_nov21 as B  # noqa: E402
SP, REPO = B.SP, B.REPO
OUT = REPO / 'data/snapshots/_inputs/2021-11/seed/seed_spec_2021-10-29.json'
BL = json.load(open(SP / 'agent_baseline/baseline.json'))
base_facts = copy.deepcopy(BL['base_facts_draft'])
FD = json.load(open(SP / 'nov21/facts_days.json')) if (SP / 'nov21/facts_days.json').exists() else {}
SEED = FD.get('2021-10-29', {})          # write_facts_nov21.py writes the seed day's texts under this key
base_facts.update(SEED.get('base_facts', {}))

A = lambda i, s, n='', a='', p='': dict(input=i, as_of=a, published=p, source=s, note=n)
audit = [
    A("POLGB prices & yields", "Treasury BondSpot Poland closing fixing + session summary"),
    A("Index portfolios (TBSP.Index; 1-3Y / 1-4Y replica buckets)", "GPW Benchmark TBSP.Index 'Portfel' communique",
      "30 Sep 2021 portfolio (communique 27 Sep). GPW Benchmark published no 1-3Y/1-4Y sub-index in 2021: the buckets are rule-based replicas from TBSP units; the communique carries no statistics. The 29 Oct change (communique 27 Oct, 17:27) is quoted in text only until its effective date.",
      "30 Sep 2021 change", "27 Sep 2021"),
    A("PLN IRS curve", ""),
    A("WIBOR", "GPW Benchmark WIBOR/WIBID reference rates (2021 annual table), cross-checked with the Santander daily"),
    A("FRA strip", ""),
    A("MoF auctions & switch results", "MoF wholesale-bond database; MoF communiques via PAP/ISBnews",
      "Q4 2021 plan (30 Sep): no sale auctions, switches only; the 7 Oct switch was cancelled (ISBnews 7 Oct 09:36); 21 Oct switch PLN 4.24bn sold. MoF offers are used only from their first dated mention.",
      "21 Oct 2021 switch", "auction days"),
    A("Fixing history (auction study, charts)", "Treasury BondSpot Poland fixing archive (session D master file)", "", "", "daily"),
    A("NBP rates, MPC comments, 2021 MPC schedule", "NBP/MPC; PAP/ISBnews/press interviews (first dated mention)", "", "6 Oct 2021 decision (+40bp); comments to 28 Oct", "<= 28 Oct"),
    A("NBP asset purchases", "NBP purchase-operation announcements via PAP/ISBnews", "Last operation 13 Oct (PLN 0.58bn); Glapiński (7 Oct): the programme has faded out but stays available.", "to 28 Oct", "<= 28 Oct"),
    A("CPI, core CPI, GDP, NBP projection", "GUS, NBP", "", "Sep 2021 CPI (final) and core; Q2 GDP; NBP July projection", "15-18 Oct (CPI, core)"),
    A("Ratings & 2021 review calendar", "S&P, Fitch, Moody's; MoF calendar; PAP", "S&P A- stable (1 Oct), Fitch A- stable (27 Aug), Moody's A2 stable - review 29 Oct after the close.", "to 28 Oct", "agency releases"),
    A("Bank views", "PKO, Pekao, ING, mBank, Santander, Millennium, Credit Agricole; PAP", "Only commentary published by the info cut-off.", "to 28 Oct", "<= 28 Oct"),
    A("WZ coupons", "MoF rate notices", ""),
    A("Bund curve, UST curve, €STR, SOFR", ""),
    A("EURIBOR, PRIBOR, BUBOR", ""),
    A("Cross-country yields", ""),
    A("Central banks (ECB, Fed, BoE, CNB, MNB, BNR), peer CPI", "ECB, Fed, BoE, CNB, MNB, NBR; Eurostat, BLS, ONS, CZSO, KSH, INS", "Market pricing quoted with its own date.", "decisions and prints published by 28 Oct", "release dates"),
    A("BGK FPC prices & plans", "Catalyst daily statistics (GPW); BGK; PFR"),
    A("NOT used (unavailable point-in-time)", "EUR/CZK/HUF swap curves, EUR/PLN forward points & basis, Polish IRS 7Y (not in the Santander table), WIBOR futures",
      "Peer comparison uses a rolling 1Y IBOR hedge instead of matched swaps; 1-3Y/1-4Y index statistics are computed from replica buckets."),
]
base_facts['audit'] = audit

spec = B.spec_for('2021-10-29', '2021-10-28', '2021-10-28')
spec.update(info_cutoff_time="2021-10-28 23:59", master="data/snapshots/_inputs/2021-master", raw=None)
spec.pop('raw')
spec['policy'] = dict(nbp_reference=0.50, nbp_deposit=0.00, nbp_lombard=1.00, last_change="6 Oct 2021 (+40bp to 0.50%, eff. 7 Oct; first move since May 2020)", next_mpc="2021-11-02/03")
spec['hedge_note'] = ("With NBP hikes priced, the FX-implied PLN rate is likely above WIBOR 1Y and the PLN 1Y rate is moving fast, so treat these pickups as indicative")
spec['new_facts_audit'] = dict(input="New facts 28 Oct 2021", as_of="28 Oct", published="28 Oct",
                               source="PAP feed (strefainwestorow.pl), ISBnews, MoF, NBP, GUS, GPW Benchmark, ECB, Eurostat, BLS, rating agencies, bank research",
                               note="Facts placed in the window they were first published; PAP summary times are upper bounds.")
spec.update({k: v for k, v in SEED.items() if k not in ('base_facts',)})
spec['base'] = dict(
    facts=base_facts,
    market_inputs={"curve": {"front_anchor": {"tau": 0.25, "rate": None, "weight": 0.5}}},
    core_inputs={"pap_cols": {"d6": 0, "m1": 3, "m12": 5}, "swap_note": "", "fx": {}, "policy": {}, "hedge_note": spec['hedge_note']},
    quasi_inputs=dict(
        lede="BGK bonds for the COVID-19 Response Fund (FPC) and PFR bonds carry an explicit State Treasury guarantee and are NBP-purchase eligible. Prices are thin Catalyst closes (28 Oct 2021), so levels are indicative.",
        takeaways_html=["<b>FPC fixed lines trade ~{lo}-{hi}bp over the POLGB curve</b> (average {avg}bp); widest ASW {widest} at {widest_asw}bp. Same State Treasury guarantee as POLGBs.",
                        "<b>Best pickup: {best}</b> ({best_sp}bp vs POLGB). For buy-and-hold books the guarantee makes the pickup attractive; liquidity is the cost.",
                        "<b>Supply:</b> no BGK FPC or PFR primary issue was announced for November by 28 Oct; NBP purchases of guaranteed bonds have faded (last NBP operation 13 Oct).",
                        "<b>Use the primary market, not Catalyst:</b> trades are small retail lots and most PFR lines go weeks without a print."],
        sources="Catalyst daily statistics (GPW) for 28 Oct 2021; terms from BGK/PFR issue documents (session D quasi_master)."),
    floaters={"cpi_scenarios": {"4.0%": 4.0, "6.0% (near Sep CPI 5.9%)": 6.0, "8.0%": 8.0},
              "_sources": "IZ0823 indexation: GUS CPI (session D floaters_master); scenarios bracket September CPI 5.9% (GUS, 15 Oct)."},
)
OUT.parent.mkdir(parents=True, exist_ok=True)
json.dump(spec, open(OUT, 'w'), indent=1, ensure_ascii=False)
print('seed spec ->', OUT)
