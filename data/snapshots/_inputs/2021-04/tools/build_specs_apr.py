"""Assemble the April 2021 day specs (market part) from research/fixings.json + research/curves_pap.json; merge the per-day facts
from tools/facts_days.json (write_facts_apr.py). Same rules as the 2026 build_specs_*.py, adapted to 2021:
- no POLSTR (polstr null; WIBOR O/N, T/N, S/W fixed in 2021), IRS/FRA/CDS/spread from the Santander Bank Polska Codziennik (archived at erste.pl);
- PAP/Bloomberg cross-country table (it existed in 2021, URL without '-tabela'); US row = US Treasury curve of C (live US/JP rows excluded);
- R 1 Apr loads the 31 Mar 2021 TBSP portfolio; R 7 Apr adds PS1026 (first BondSpot fixing 6 Apr 2021);
- Catalyst closes: FPC lines and PFR lines that traded since 1 Mar 2021 (older PFR prints and GPW reference prices are not used: listed unpriced).
Usage: python build_specs_apr.py   (writes ../specs/R.json and ../seed/market_2021-03-31.json)"""
import datetime as dt
import json
import pathlib

IN = pathlib.Path(__file__).resolve().parents[1]
REPO = IN.parents[3]
FX = json.load(open(IN / 'research/fixings.json'))['by_date']
CV = json.load(open(IN / 'research/curves_pap.json'))
FD = json.load(open(IN / 'tools/facts_days.json')) if (IN / 'tools/facts_days.json').exists() else {}
CAL = json.load(open(REPO / 'data/snapshots/_inputs/2021-master/calendar_2021.json'))
BM = {b['ticker']: b for b in json.load(open(REPO / 'data/snapshots/_inputs/2021-master/bonds_master.json'))['bonds']}
PLN = dict(PL='Polska', HU='Węgry', CZ='Czechy', TR='Turcja', IE='Irlandia', IT='Włochy', PT='Portugalia', ES='Hiszpania', DE='Niemcy', FR='Francja', UK='Wielka Brytania')
ROWS = {r['R']: r for r in CAL['reports']}
DAYS = [(R, ROWS[R]['C'], ROWS[R]['I'][:10]) for R in sorted(CV)]
PFR_MIN_TRADE = '2021-03-01'


def dmy(d):
    d = dt.date.fromisoformat(d)
    return f"{d.day} {d:%b %Y}"


def market(R, C, I):
    v, f = CV[R], FX[C]
    pt = v['pap_table']
    data, stamps = {}, {}
    for code, row in pt['rows'].items():
        if code not in PLN or row.get('live'):
            continue
        name = PLN[code]
        data[name] = {}
        for ten in ('2Y', '3Y', '5Y', '10Y'):
            arr = row.get(ten)
            if not isinstance(arr, list):
                continue
            arr = list(arr)
            if row.get('after_C'):
                d1 = (row.get('d1') or {}).get('y' + ten[:-1])
                arr = [d1, None] + arr[2:]
            data[name][ten] = arr
            stamps[f"{name} {ten[:-1]}-letnie"] = row.get('stamp') or 'not stamped (2021 edition has no stamp column)'
        if not data[name]:
            data.pop(name)
    K = json.load(open(IN / f"seed/raw/core_{C.replace('-', '')}.json"))
    ud = max(d for d in K['ust'] if d <= C)
    u = K['ust'][ud]
    data['USA'] = {t: [u[k], None, None, None, None, None] for t, k in (('2Y', '2 Yr'), ('5Y', '5 Yr'), ('10Y', '10 Yr'))}
    pap = dict(date=f"{dmy(C)} closes (PAP/Bloomberg table published {pt['published']}; US = US Treasury {dmy(ud)} curve; live US/Japan quotes excluded)",
               source="PAP Biznes / Bloomberg 'Rentowności obligacji wybranych państw' (strefainwestorow.pl)",
               audit_note=f"Only closes dated {dmy(C)} are used (rows printed after the cut-off are replaced by the previous-session column).",
               cols=["close", "1D", "5D", "1M", "3M", "12M"], url=pt['url'], data=data, row_stamps=stamps, published=pt['published'])
    s = v['irs_src']
    hdr = dt.date.fromisoformat(C).strftime('%d.%m.%Y')
    daily = dmy(R)
    lab = f"LSEG/Refinitiv end-of-day interbank bid rates in the Santander Bank Polska daily (Codziennik) of {daily}, archived at erste.pl"
    irs = dict(pillars=v['irs'], header=hdr, src_label=lab, published=f"read from the Santander Codziennik of {daily} (table headed {hdr})",
               short='LSEG bid via the Santander daily', missing_note='7Y not available.',
               audit_note='Only the cut-off-day levels are used; bid side (~1-2bp below mid); 7Y not available.')
    if R == '2021-04-06':
        irs.update(header='01.04.2021 (derived)',
                   src_label="Santander Bank Polska Codziennik: 2/5/10Y from the text of the 6 Apr 2021 daily (1 Apr levels); other tenors and FRA = level minus change in the 7 Apr 2021 daily (tables headed 06.04.2021, read only for 1 Apr levels), archived at erste.pl",
                   published="6 Apr 2021 daily text (1 Apr levels); remaining tenors derived from the 7 Apr 2021 daily (holiday issue of 6 Apr has no tables)",
                   audit_note="Only 1 Apr 2021 levels are used. The 6 Apr holiday issue has no tables: 2/5/10Y from its text, the rest derived (level minus change) from the next issue; bid side; 7Y not available.")
    w = {k: f['wibor'][k] for k in ('on', 'tn', 'sw', '1m', '3m', '6m', '1y')}
    w['wibid'] = {k: f['wibor']['wibid'][k] for k in ('on', 'tn', 'sw', '1m', '3m', '6m')}
    w.update(src=f['wibor']['src'], src_row_date=f['wibor']['src_row_date'], src_fetched=f['wibor']['src_fetched'])
    fpc = {}
    for t, x in f['fpc'].items():
        lt = x.get('last_trade_date')
        if not lt or (t.startswith('PF') and lt < PFR_MIN_TRADE):
            continue
        fpc[t] = dict(close=x['close'], vol=x['vol'], traded=x['traded'], last_trade_date=lt)
    spec = dict(report_date=R, market_cutoff=C, info_cutoff=I, settlement_note=f"T+2 = {dmy(ROWS[R]['T2_from_R']) if False else ''}".strip(),
                wibor=w, polstr=None, irs=irs, fra=v['fra'], cds5y=v['cds5y'], pl_bund_10y=v['pl_bund_10y'],
                euribor=f['euribor'], pribor=f['pribor'], bubor=f['bubor'], fx=f['nbp_fx'], fpc=fpc, pap=pap, pap_close=v['pap_close'])
    spec['settlement_note'] = 'normal T+2'
    if R == '2021-04-01':
        spec['index_portfolios'] = str(REPO / 'data/snapshots/_inputs/2021-master/index_portfolios_2021-03-31.json')
    if R == '2021-04-07':
        b = BM['PS1026']
        spec['bonds_static_add'] = dict(bonds=[dict(ticker=b['ticker'], isin=b['isin'], coupon=b['coupon'], maturity=b['maturity'])],
                                        note="PS1026 (0.25% Oct 2026; first sold 18 Feb 2021) added: first Treasury BondSpot Poland fixing on 6 Apr 2021.")
    return spec


if __name__ == '__main__':
    (IN / 'specs').mkdir(exist_ok=True)
    for R, C, I in DAYS:
        spec = market(R, C, I)
        spec.update(FD.get('_all', {}))
        spec.update(FD.get(R, {}))
        out = IN / ('seed/market_2021-03-31.json' if R == '2021-03-31' else f'specs/{R}.json')
        json.dump(spec, open(out, 'w'), indent=1, ensure_ascii=False)
        print(R, C, 'irs', spec['irs']['pillars'].get('5'), 'fra', spec['fra'].get('1x4'), 'pap rows', len(spec['pap']['data']), 'fpc', len(spec['fpc']))
