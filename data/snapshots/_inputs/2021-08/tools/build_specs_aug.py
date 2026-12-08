"""Assemble the August 2021 day specs (+ the 30 Jul 2021 entry seed spec) from research/fixings.json (Santander daily tables, EURIBOR, PRIBOR,
BUBOR, NBP FX), research/curves.json (PAP/Bloomberg cross-country tables, PAP-style close, Catalyst closes) and SP/aug/facts_days.json
(write_facts_aug.py). 2021 specifics: "polstr": null (WIBOR O/N row), IRS/FRA/CDS/10Y spread from the Santander Bank Polska daily archived at
erste.pl (bid, 7Y not quoted), WIBID null (not printed in the daily; GPW Benchmark blocked), PL/US/DE rows of the cross-country table
rebuilt from dated closes (cm_rows.py) where the PAP table lacks them. 30 Jul 2021 index change loaded in the 2 Aug report (first C on the new
portfolio); no new fixed-rate line and no WZ reset in August.
usage: build_specs_aug.py  -> specs/R.json, seed/seed_spec_2021-07-30.json"""
import copy, datetime as dt, json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cm_rows  # noqa: E402
SP = pathlib.Path('/tmp/claude-0/s/601113116367/scratchpad')
M = HERE.parent
REPO = HERE.parents[4]
FX = json.load(open(M / 'research/fixings.json'))
CV = json.load(open(M / 'research/curves.json')) if (M / 'research/curves.json').exists() else {}
FD = json.load(open(SP / 'aug/facts_days.json'))
BL = json.load(open(M / 'research/baseline.json'))
RAW = SP / 'aug/raw'
PLN = dict(PL='Polska', DE='Niemcy', US='USA', UK='Wielka Brytania', FR='Francja', IT='Włochy', ES='Hiszpania', CZ='Czechy', HU='Węgry', JP='Japonia', PT='Portugalia', IE='Irlandia', TR='Turcja')


def dmy(d):
    d = dt.date.fromisoformat(d); return f"{d.day} {d:%b %Y}"


def pap_block(R, C):
    K = json.load(open(RAW / f"core_{C.replace('-', '')}.json"))
    v = CV.get(C, {})
    data, notes = {}, []
    for name, row in (v.get('pap_rows') or {}).items():
        name = PLN.get(name, name)
        if name in ('Polska', 'USA'):
            continue
        r = {t: a for t, a in row.items() if t in ('2Y', '3Y', '5Y', '10Y') and isinstance(a, list) and a and a[0] is not None}
        if r:
            data[name] = r
    pl, lb = cm_rows.pl_row(C)
    data['Polska'] = pl
    us, _ = cm_rows.us_row(K, C)
    data['USA'] = us
    if 'Niemcy' not in data:
        data['Niemcy'] = cm_rows.de_row(K, C)[0]
        notes.append("Germany = Bundesbank daily yield-curve estimates")
    src = (v.get('pap_source') or "dated closes")
    date = (f"{dmy(C)} closes ({src}; Polska = constant-maturity BondSpot fixing yields of fixed-rate POLGBs (10Y = longest line, DS1030, ~9Y); "
            f"US = US Treasury {dmy(C)} curve; columns 1D/5D/1M/3M/12M = closes {', '.join(dmy(d) if d else 'n/a' for d in lb[1:])})")
    return dict(date=date, source=src + "; Polska from the BondSpot fixing; USA from the Treasury curve" + ("; " + "; ".join(notes) if notes else ""),
                audit_note="Only closes dated on or before the cut-off; live morning quotes excluded.",
                cols=["close", "1D", "5D", "1M", "3M", "12M"], url=v.get('pap_url', ''), data=data)


def spec_for(R, C, I):
    f = FX[C]; s = f['sant']
    hdr = s['header'].replace('/', '.')
    daily = dmy(R)
    irs = dict(pillars={**s['irs'], '7': None}, header=hdr,
               src_label=f"Refinitiv end-of-day interbank bid rates in the Santander Bank Polska daily (Codziennik) of {daily}, archived at erste.pl",
               published=f"read from the Santander Bank Polska Codziennik of {daily} (table headed {hdr})", short="Refinitiv bid via the Santander daily",
               missing_note="7Y not quoted.", audit_note="Only the cut-off-day levels are used; bid side (~1-2bp below mid); 7Y not quoted.")
    irs['pillars'] = {k: irs['pillars'][k] for k in ('1', '2', '3', '4', '5', '7', '8', '10')}
    wib = {k: v for k, v in f['wibor'].items() if k != 'note'}
    v = CV.get(C, {})
    fpc = {t: dict(close=x['close'], vol=x.get('vol'), traded=x.get('traded', True), last_trade_date=x.get('last_trade_date'))
           for t, x in (v.get('fpc') or {}).items() if x and x.get('close') is not None}
    spec = dict(report_date=R, market_cutoff=C, info_cutoff=I, settlement_note="normal T+2", wibor=wib, polstr=None, irs=irs, fra=s['fra'],
                cds5y=s['cds5y'], pl_bund_10y=s['pl_bund_10y'], euribor=f['euribor'], pribor=f['pribor'], bubor=f['bubor'], fx=f['nbp_fx'], fpc=fpc,
                pap=pap_block(R, C))
    if v.get('pap_close'):
        spec['pap_close'] = v['pap_close']
    spec.update(copy.deepcopy(FD[R]))
    return spec


DAYS = [('2021-08-02', '2021-07-30', '2021-08-01'), ('2021-08-03', '2021-08-02', '2021-08-02'), ('2021-08-04', '2021-08-03', '2021-08-03'), ('2021-08-05', '2021-08-04', '2021-08-04'),
        ('2021-08-06', '2021-08-05', '2021-08-05'), ('2021-08-09', '2021-08-06', '2021-08-08'), ('2021-08-10', '2021-08-09', '2021-08-09'), ('2021-08-11', '2021-08-10', '2021-08-10'),
        ('2021-08-12', '2021-08-11', '2021-08-11'), ('2021-08-13', '2021-08-12', '2021-08-12'), ('2021-08-16', '2021-08-13', '2021-08-15'), ('2021-08-17', '2021-08-16', '2021-08-16'),
        ('2021-08-18', '2021-08-17', '2021-08-17'), ('2021-08-19', '2021-08-18', '2021-08-18'), ('2021-08-20', '2021-08-19', '2021-08-19'), ('2021-08-23', '2021-08-20', '2021-08-22'),
        ('2021-08-24', '2021-08-23', '2021-08-23'), ('2021-08-25', '2021-08-24', '2021-08-24'), ('2021-08-26', '2021-08-25', '2021-08-25'), ('2021-08-27', '2021-08-26', '2021-08-26'),
        ('2021-08-30', '2021-08-27', '2021-08-29'), ('2021-08-31', '2021-08-30', '2021-08-30')]

if __name__ == '__main__':
    (M / 'specs').mkdir(exist_ok=True); (M / 'seed').mkdir(exist_ok=True)
    for R, C, I in DAYS:
        sp = spec_for(R, C, I)
        if R == '2021-08-02':
            sp['index_portfolios'] = 'data/snapshots/_inputs/2021-master/index_portfolios_2021-07-30.json'
        json.dump(sp, open(M / f'specs/{R}.json', 'w'), indent=1, ensure_ascii=False)
        print(R, C, 'irs5', sp['irs']['pillars']['5'], 'fra9x12', sp['fra']['9x12'], 'pap rows', sorted(sp['pap']['data']), 'fpc', len(sp['fpc']))
    # entry seed: the 30 Jul 2021 report (C 29 Jul, I 29 Jul 23:59)
    sd = spec_for('2021-07-30', '2021-07-29', '2021-07-29')
    sd = {'_note': "Entry seed spec of the August 2021 month session (M08): the 30 Jul 2021 report. Base = state of knowledge at 29 Jul 2021 23:59 Warsaw "
                   "(research/baseline.json, research/notes_baseline.md); market data = 29 Jul 2021 closes.", **sd}
    sd.update(info_cutoff_time='2021-07-29 23:59', master='data/snapshots/_inputs/2021-master')
    sys.path.insert(0, str(REPO / 'src'))
    from seed_snapshot import DEFAULT_AUDIT  # noqa: E402
    EXTRA = ["NBP rates, MPC comments, 2021 MPC schedule", "CPI, core CPI, GDP, NBP projection", "Ratings & 2021 review calendar",
             "Central banks (ECB, Fed, BoE, CNB, MNB), peer CPI", "Bank views"]
    audit = [dict(a) for a in DEFAULT_AUDIT[:-1]] + [dict(input=n, as_of="", published="", source="", note="") for n in EXTRA] + [dict(DEFAULT_AUDIT[-1])]
    sd['base'] = dict(facts=dict(BL['base_facts'], audit=audit),
                      market_inputs={"curve": {"front_anchor": {"tau": 0.25, "rate": None, "weight": 0.5}}},
                      core_inputs={"pap_cols": {"d6": 0, "m1": 3, "m12": 5}, "swap_note": "", "fx": {}, "policy": {}},
                      quasi_inputs=dict(lede="BGK bonds for the COVID-19 Response Fund (FPC) and PFR (Financial Shield) bonds carry an explicit State Treasury guarantee, i.e. the same credit as POLGBs, "
                                             "and are eligible for NBP purchases. Prices are thin Catalyst closes (29 Jul 2021), so levels are indicative. Spread vs POLGB = yield minus the fitted POLGB curve "
                                             "for the same cash flows; ASW = yield minus PLN IRS.",
                                        takeaways_html=FD['2021-07-30']['quasi_takeaways'],
                                        sources="Catalyst closes of 29 Jul 2021 (see research/curves.json); BGK/PFR terms and issues from the 2021 master (quasi_master.json)."),
                      floaters={"cpi_scenarios": {"2.5% (NBP target)": 2.5, "4.0%": 4.0, "5.5%": 5.5},
                                "_sources": "CPI scenarios around the July 2021 NBP projection (CPI 3.8-4.4% in 2021, 2.5-4.1% in 2022) and June CPI 4.4%."})
    json.dump(sd, open(M / 'seed/seed_spec_2021-07-30.json', 'w'), indent=1, ensure_ascii=False)
    print('seed spec written; pap rows', sorted(sd['pap']['data']))
