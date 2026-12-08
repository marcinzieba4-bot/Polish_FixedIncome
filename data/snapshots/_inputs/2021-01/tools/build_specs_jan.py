"""Assemble the January 2021 day specs (market part) + the entry seed spec (R 30 Dec 2020) from the research files
(research/fixings.json, curves_pap_1/2.json, xc_tables.json) and merge the per-day narrative from facts_days.json (write_facts_jan.py).
Rules as build_specs_nov.py (2026): PAP table rows stamped C only, live US/JP rows dropped, after_C rows -> [d1, None] + older columns,
US row from the US Treasury curve of C (core_<C>.json). 2021 specifics: no POLSTR (polstr null, WIBOR O/N row); IRS/FRA/CDS/PL-Bund from the
Santander Bank Polska daily archived at erste.pl (bid); the entry seed has no C-dated swap table (Santander holiday break 23 Dec-3 Jan): the
seed uses the latest published table (22 Dec issue, 21 Dec close), labelled stale.
Run from the repo root: python data/snapshots/_inputs/2021-01/tools/build_specs_jan.py"""
import datetime as dt
import json
import pathlib

REPO = pathlib.Path(__file__).resolve().parents[5]
J = REPO / 'data/snapshots/_inputs/2021-01'
RS = J / 'research'
FX = json.load(open(RS / 'fixings.json'))['by_date']
CV = {**json.load(open(RS / 'curves_pap_1.json')), **json.load(open(RS / 'curves_pap_2.json'))}
CAL = {r['R']: r for r in json.load(open(REPO / 'data/snapshots/_inputs/2021-master/calendar_2021.json'))['reports']}
FD = json.load(open(J / 'facts_days.json')) if (J / 'facts_days.json').exists() else {}
RAW = pathlib.Path(json.load(open(J / 'paths.json'))['raw'])
PLN = dict(PL='Polska', HU='Węgry', CZ='Czechy', TR='Turcja', IE='Irlandia', IT='Włochy', PT='Portugalia', ES='Hiszpania', DE='Niemcy', FR='Francja', UK='Wielka Brytania')
DAYS = sorted(CV)  # 2020-12-30 (seed) + 19 January reports


def dmy(d):
    d = dt.date.fromisoformat(d)
    return f"{d.day} {d:%b %Y}"


SANT = "Santander Bank Polska daily (Codziennik) of {d}, archived at erste.pl"
# Seed: no Santander issue between 22 Dec 2020 and 4 Jan 2021 -> latest published table (22 Dec issue, table headed 21.12.2020)
SEED_IRS = dict(pillars={"1": 0.21, "2": 0.31, "3": 0.43, "4": 0.58, "5": 0.72, "7": None, "8": 1.02, "10": 1.18},
                fra={"1x4": 0.19, "3x6": 0.17, "6x9": 0.18, "9x12": 0.20, "3x9": 0.21, "6x12": 0.22}, cds5y=50, pl_bund_10y=181)
SPECIAL = {
    '2020-12-30': dict(header="21.12.2020 (STALE: latest published table)",
                       src_label="LSEG/Refinitiv end-of-day interbank bid rates in the Santander Bank Polska daily (Codziennik) of 22 Dec 2020, archived at erste.pl (21 Dec 2020 close: the daily paused 23 Dec 2020-3 Jan 2021)",
                       published="read from the Santander Codziennik of 22 Dec 2020 (table headed 21.12.2020; created 22 Dec 07:42 UTC); no C-dated (29 Dec) PLN IRS/FRA table was published",
                       short="Santander bid, 21 Dec (stale)",
                       missing_note="7Y not available. STALE: the swap pillars are the 21 Dec 2020 close (6 sessions old); bond yields are 29 Dec, so ASW levels carry the swap move of 22-29 Dec.",
                       audit_note="Latest published PLN IRS/FRA table (21 Dec 2020 close; Santander holiday break 23 Dec-3 Jan, no other dated source of 29 Dec closes found); bid side; 7Y not available."),
    '2021-01-04': dict(header="31.12.2020 (printed '12/31/2019'; 30 Dec levels derived)",
                       audit_note="Tables headed 31 Dec (no Polish bond session): PL IRS change columns are zero, so the levels are the 30 Dec closes; FRA = printed level minus change column (30 Dec); bid side; 7Y not available."),
    '2021-01-07': dict(header="06.01.2021 (holiday; 5 Jan levels derived)",
                       audit_note="Tables headed 6 Jan (Polish holiday): 5 Jan levels = printed level minus change column; CDS and the 10Y spread not used; bid side; 7Y not available."),
    '2021-01-22': dict(audit_note="Only the 21 Jan levels are used; bid side; 7Y not available. FLAG: the PL IRS block is identical to 20 Jan in every tenor (likely not updated; a Deutsche Bank daily says swaps rose 2-3bp on 21 Jan)."),
}
STALE45 = {'2021-01-19', '2021-01-20', '2021-01-21', '2021-01-22', '2021-01-25', '2021-01-26', '2021-01-27'}


def pap_block(R, C, v):
    pt = v['pap_table']
    alts = [k for k in v if k.startswith('pap_table_') and isinstance(v[k], dict) and v[k].get('rows')]
    if alts and sum(bool(r.get('after_C')) for r in pt['rows'].values()) > 3:
        pt = v[alts[0]]
    data, stamps = {}, {}
    for code, row in pt['rows'].items():
        if code not in PLN or row.get('live'):
            continue
        name = PLN[code]
        data[name] = {}
        for ten in ('2Y', '3Y', '5Y', '10Y'):
            arr = row.get(ten)
            if not isinstance(arr, list) or all(x is None for x in arr):
                continue
            arr = list(arr)
            if row.get('after_C'):
                arr = [(row.get('d1') or {}).get('y' + ten[:-1]), None] + arr[2:]
            data[name][ten] = arr
            stamps[f"{name} {ten[:-1]}-letnie"] = row.get('stamp') or 'not stamped (chain-checked)'
        if not data[name]:
            data.pop(name)
    K = json.load(open(RAW / f"core_{C.replace('-', '')}.json"))
    ud = max(d for d in K['ust'] if d <= C)
    u = K['ust'][ud]
    data['USA'] = {t: [u[k], None, None, None, None, None] for t, k in (('2Y', '2 Yr'), ('5Y', '5 Yr'), ('10Y', '10 Yr'))}
    src = ("PAP/Bloomberg table 'Rentowności obligacji wybranych państw' on strefainwestorow.pl (2021 edition, no row stamps: rows chain-checked); "
           "US from the US Treasury curve")
    return dict(date=f"{dmy(C)} closes (PAP/Bloomberg table published {pt['published']}; US = US Treasury {dmy(ud)} curve"
                     f"{'' if ud == C else ' (no Treasury session on ' + dmy(C) + ')'}; live US/Japan quotes excluded)",
                source=src, audit_note="Rows carrying quotes after the cut-off are reduced to their previous-session column; live US/Japan rows excluded.",
                cols=["close", "1D", "5D", "1M", "3M", "12M"], url=pt['url'], data=data, row_stamps=stamps, published=pt['published'])


def settlement(R):
    t2 = CAL[R]['T2_from_R']
    nb = sum(1 for i in range(1, (dt.date.fromisoformat(t2) - dt.date.fromisoformat(R)).days) if (dt.date.fromisoformat(R) + dt.timedelta(i)).weekday() < 5)
    return "normal T+2" if nb == 1 else f"T+2 = {dmy(t2)} (holiday in between)"


def build(R):
    v = CV[R]
    C = v['C']
    assert C == CAL[R]['C'], (R, C)
    f = FX[C]
    w = dict(f['wibor'])
    w.pop('9m', None)
    w['source_label'] = "GPW Benchmark WIBOR/WIBID fixings (annual reference-rate PDF), cross-checked against the Santander daily"
    w['audit_note'] = "WIBOR O/N, T/N, S/W and 1M-1Y fixings of the cut-off day (no 9M fixing since March 2020)."
    if R == '2020-12-30':
        pillars, fra, cds, spr = SEED_IRS['pillars'], SEED_IRS['fra'], SEED_IRS['cds5y'], SEED_IRS['pl_bund_10y']
    else:
        pillars, fra, cds, spr = v['irs'], v['fra'], v['cds5y'], v['pl_bund_10y']
    hdr = dt.date.fromisoformat(C).strftime('%d.%m.%Y')
    irs = dict(pillars=pillars, header=hdr, src_label="LSEG/Refinitiv end-of-day interbank bid rates in the " + SANT.format(d=dmy(R)),
               published=f"read from the Santander Codziennik of {dmy(R)} (table headed {hdr})", short='Santander bid (erste.pl archive)',
               side_note='Bid side ("stawki kupna"), so roughly 1-2bp below mid.', missing_note='7Y not available.',
               audit_note='Only the cut-off-day levels are used; bid side (~1-2bp below mid); 7Y not available.')
    irs.update(SPECIAL.get(R, {}))
    if R in STALE45:
        irs['audit_note'] += " FLAG: PL IRS 4Y/5Y printed unchanged (0.50/0.65) 18-26 Jan while other tenors moved: likely not updated."
    spec = dict(report_date=R, market_cutoff=C, info_cutoff=CAL[R]['I'][:10], settlement_note=settlement(R),
                wibor=w, polstr=None, irs=irs, fra=fra, cds5y=cds, pl_bund_10y=spr,
                euribor=f['euribor'], pribor=f['pribor'], bubor=f['bubor'], fx=f['nbp_fx'],
                fpc={t: dict(close=x['close'], vol=x['vol'], traded=x['traded'], last_trade_date=x.get('last_trade_date'))
                     for t, x in f['fpc'].items() if x.get('close') is not None},
                pap=pap_block(R, C, v), pap_close=v['pap_close'])
    if R == '2021-01-04':  # periodic TBSP change effective 30 Dec (communique 28 Dec)
        spec['index_portfolios'] = str(REPO / 'data/snapshots/_inputs/2021-master/index_portfolios_2020-12-30.json')
    spec.update(FD.get('_all', {}))
    spec.update(FD.get(R, {}))
    return spec


if __name__ == '__main__':
    (J / 'specs').mkdir(exist_ok=True)
    for R in DAYS:
        s = build(R)
        if R == '2020-12-30':
            continue  # the seed spec is written by write_seed_jan.py (it adds the base block)
        json.dump(s, open(J / f"specs/{R}.json", 'w'), indent=1, ensure_ascii=False)
        print(R, s['market_cutoff'], s['settlement_note'], 'irs', s['irs']['pillars'].get('10'), 'fra', s['fra'].get('9x12'), 'pap rows', len(s['pap']['data']), 'fpc', len(s['fpc']))
