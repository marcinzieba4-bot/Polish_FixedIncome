"""Assemble the March 2021 day specs (+ the market part of the entry seed spec) from the research outputs:
research/fixings.json (agent fix), research/curves_pap_1.json (curves1: Santander daily IRS/FRA), research/curves_pap_2.json (curves2:
cross-country table + PAP close), raw core files (US Treasury curve), and facts_days.json (write_facts_mar.py). Writes specs/R.json and
returns the seed market block for build_seed_mar.py."""
import datetime as dt, json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
IN = HERE.parent
REPO = HERE.parents[4]
RAW = pathlib.Path('/tmp/claude-0/s/669514552024/scratchpad/m03/raw')
RS = IN / 'research'
FX = json.load(open(RS / 'fixings.json'))['by_date']
C1 = json.load(open(RS / 'curves_pap_1.json'))
C2 = json.load(open(RS / 'curves_pap_2.json'))
FD = json.load(open(IN / 'facts_days.json')) if (IN / 'facts_days.json').exists() else {}
CAL = [r for r in json.load(open(REPO / 'data/snapshots/_inputs/2021-master/calendar_2021.json'))['reports'] if '2021-02-26' <= r['R'] <= '2021-03-31']
PLN = dict(PL='Polska', HU='Węgry', CZ='Czechy', TR='Turcja', IE='Irlandia', IT='Włochy', PT='Portugalia', ES='Hiszpania', DE='Niemcy', FR='Francja',
           UK='Wielka Brytania', JP='Japonia')


def dmy(d):
    d = dt.date.fromisoformat(d); return f"{d.day} {d:%b %Y}"


def market(R, C, I):
    f, v, p = FX[C], C1[R], C2[R]
    assert v['C'] == C, (R, v['C'], C)
    pt = p['pap_table']
    data = {}
    for code, row in pt['rows'].items():
        if code not in PLN or row.get('live') or row.get('after_C'):
            continue
        d = {ten: list(row[ten]) for ten in ('2Y', '3Y', '5Y', '10Y') if isinstance(row.get(ten), list) and row[ten][0] is not None}
        if d:
            data[PLN[code]] = d
    K = json.load(open(RAW / f"core_{C.replace('-', '')}.json"))
    ud = max(d for d in K['ust'] if d <= C); u = K['ust'][ud]
    data['USA'] = {t: [u[k], None, None, None, None, None] for t, k in (('2Y', '2 Yr'), ('5Y', '5 Yr'), ('10Y', '10 Yr'))}
    built = str(pt.get('published', '')).startswith('built')
    lab = (f"no PAP/Bloomberg table was published on {dmy(R)}: rows built from {dmy(C)} closes printed in other editions of the table" if built
           else f"PAP/Bloomberg table on strefainwestorow.pl published {pt.get('published')}")
    pap = dict(date=f"{dmy(C)} closes ({lab}; US = US Treasury {dmy(ud)} curve; live quotes excluded)",
               source="PAP/Bloomberg 'rentowności obligacji wybranych państw' table (strefainwestorow.pl); US from the US Treasury curve",
               audit_note=("Built table: only values dated " + dmy(C) + " or earlier were read from later editions." if built
                           else "Rows are the previous-session closes; live rows are excluded."),
               cols=["close", "1D", "5D", "1M", "3M", "12M"], url='' if built else pt.get('url', ''), data=data, published='' if built else pt.get('published', ''))
    s = v['irs_src']; hdr = dt.date.fromisoformat(C).strftime('%d.%m.%Y')
    irs = dict(pillars=v['irs'], header=hdr, src_label=f"LSEG/Refinitiv end-of-day interbank bid rates in the Santander Bank Polska daily (Codziennik) of {dmy(R)}, archived at erste.pl",
               published=f"read from the Santander Bank Polska Codziennik of {dmy(R)} (table headed {s['header_date']})", short='Refinitiv bid via the Santander daily',
               missing_note='7Y not available.', audit_note='Only the cut-off-day levels are used; bid side (~1-2bp below mid); 7Y not available.')
    w = dict(f['wibor']); w.pop('2w', None); w.pop('9m', None)
    return dict(report_date=R, market_cutoff=C, info_cutoff=I, settlement_note="normal T+2", wibor=w, polstr=None, irs=irs, fra=v['fra'],
                cds5y=v.get('cds5y'), pl_bund_10y=v.get('pl_bund_10y'), euribor=f['euribor'], pribor=f['pribor'], bubor=f['bubor'], fx=f['nbp_fx'],
                fpc={t: dict(close=x['close'], vol=x['vol'], traded=x['traded'], last_trade_date=x.get('last_trade_date') or C) for t, x in f['fpc'].items()
                     if x.get('close') is not None and t.startswith('FPC')},
                pap=pap, pap_close=p.get('pap_close'))


if __name__ == '__main__':
    (IN / 'specs').mkdir(exist_ok=True)
    for r in CAL:
        R, C, I = r['R'], r['C'], r['I'][:10]
        if R == '2021-02-26':
            continue
        spec = market(R, C, I)
        if R == '2021-03-01':  # GPWB periodic change effective 26 Feb (communique 24 Feb): first report on the new portfolio
            spec['index_portfolios'] = 'data/snapshots/_inputs/2021-master/index_portfolios_2021-02-26.json'
        spec.update(FD.get('_all', {})); spec.update(FD.get(R, {}))
        json.dump(spec, open(IN / f"specs/{R}.json", 'w'), indent=1, ensure_ascii=False)
        print(R, C, 'irs', spec['irs']['pillars'].get('5'), 'fra9x12', spec['fra']['9x12'], 'pap rows', len(spec['pap']['data']), 'fpc', len(spec['fpc']))
