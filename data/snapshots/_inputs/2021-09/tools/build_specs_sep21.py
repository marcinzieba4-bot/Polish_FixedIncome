"""Assemble the September 2021 day specs (and the market part of the 31 Aug 2021 entry seed) from the research files:
research/fixings.json (agent fix), research/curves_pap_1.json + curves_pap_2.json (agents curves1/2); facts merged from
facts_days.json (write_facts_sep21.py). Same rules as the 2026 builders; 2021 specifics:
- no POLSTR ("polstr": null); WIBOR O/N, T/N, S/W, 2W, 1M-1Y (no 9M fixing in 2021);
- PLN IRS/FRA = Refinitiv end-of-day interbank BID tables headed C in the Santander Bank Polska daily (Codziennik) of R, archived at erste.pl;
- the Santander CDS 5Y line reads 46bp with a zero change in every September issue (stale quote): cds5y = null;
- cross-country yields = PAP/Bloomberg table on strefainwestorow.pl of R (2021 editions carry no row stamps; current column = C close,
  checked against the next edition's 1D column); live US/JP rows dropped, US from the US Treasury curve of C;
- 1 Sep report: the TBSP periodic change effective 31 Aug (C of that report) is loaded from the master.
Usage: python build_specs_sep21.py RAW_DIR   (RAW_DIR holds core_<C>.json for the UST row)"""
import datetime as dt
import json
import pathlib
import sys

M = pathlib.Path(__file__).resolve().parents[1]
REPO = M.parents[3]
RAW = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None
FX = json.load(open(M / 'research/fixings.json'))['by_date']
CV = {}
for n in ('curves_pap_1.json', 'curves_pap_2.json'):
    if (M / 'research' / n).exists():
        CV.update(json.load(open(M / 'research' / n)))
FD = json.load(open(M / 'facts_days.json')) if (M / 'facts_days.json').exists() else {}
PLN = dict(PL='Polska', HU='Węgry', CZ='Czechy', TR='Turcja', IE='Irlandia', IT='Włochy', PT='Portugalia', ES='Hiszpania', DE='Niemcy', FR='Francja', UK='Wielka Brytania')
CAL = [x for x in json.load(open(REPO / 'data/snapshots/_inputs/2021-master/calendar_2021.json'))['reports'] if '2021-08-31' <= x['R'] <= '2021-09-30']
REPRINT = {'2021-09-22'}  # Santander CDS/spread block of 22 Sep reprints the 20 Sep block: spread not used
DAYS = [(x['R'], x['C'], x['I'][:10], x['T2_from_R']) for x in CAL]


def dmy(d):
    d = dt.date.fromisoformat(d)
    return f"{d.day} {d:%b %Y}"


def market(R, C, I, T2):
    v = CV[R]
    f = FX[C]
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
            stamps[f"{name} {ten[:-1]}-letnie"] = row.get('stamp') or 'not stamped'
        if not data[name]:
            data.pop(name)
    K = json.load(open(RAW / f"core_{C.replace('-', '')}.json"))
    ud = max(d for d in K['ust'] if d <= C)
    u = K['ust'][ud]
    data['USA'] = {t: [u[k], None, None, None, None, None] for t, k in (('2Y', '2 Yr'), ('5Y', '5 Yr'), ('10Y', '10 Yr'))}
    flags = v.get('flags') or []
    pap = dict(date=f"{dmy(C)} closes (PAP/Bloomberg table published {pt['published']}; US = US Treasury {dmy(ud)} curve"
                    f"{'' if ud == C else ' (no Treasury session on ' + dmy(C) + ')'}; live US/Japan quotes excluded)",
               source="PAP/Bloomberg 'Rentowności obligacji wybranych państw' table on strefainwestorow.pl (2021 edition, no row stamps: current column = C close, checked against the next edition's 1D column); US from the US Treasury curve",
               audit_note="Only closes dated " + dmy(C) + "; live US/Japan rows excluded." + (" UK row = 27 Aug close (UK bank holiday on 30 Aug)." if C == '2021-08-30' else "")
               + (" CZ row = 27 Sep close (Czech holiday on 28 Sep)." if C == '2021-09-28' else ""),
               cols=["close", "1D", "5D", "1M", "3M", "12M"], url=pt['url'], data=data, row_stamps=stamps, published=pt['published'])
    hdr = dt.date.fromisoformat(C).strftime('%d.%m.%Y')
    src = v['irs_src']
    note = "Only the cut-off-day levels are used; bid side (~1-2bp below mid); 7Y not published."
    extra = [x for x in flags if 'IRS' in x or 'irs' in x]
    irs = dict(pillars=v['irs'], header=hdr,
               src_label=f"Refinitiv end-of-day interbank bid rates in the Santander Bank Polska daily (Codziennik) of {dmy(R)}, archived at erste.pl",
               published=f"read from the Santander Bank Polska Codziennik of {dmy(R)} (table headed {src.get('header_date', hdr)})",
               short='Refinitiv bid via the Santander daily', missing_note='7Y not published.', audit_note=note)
    w = dict(f['wibor'])
    w['source_label'] = "GPW Benchmark WIBOR/WIBID 2021 reference-rate file (cross-checked with the Santander daily)"
    w['audit_note'] = "WIBOR O/N, T/N, S/W, 2W and 1M-1Y fixings of the cut-off day (no 9M fixing in 2021)."
    fpc = {t: dict(close=x['close'], vol=x['vol'], traded=x['traded'], last_trade_date=x.get('last_trade_date')) for t, x in f['fpc'].items()}
    spec = dict(report_date=R, market_cutoff=C, info_cutoff=I,
                settlement_note="normal T+2" if (dt.date.fromisoformat(T2) - dt.date.fromisoformat(R)).days == 2 else f"T+2 = {dmy(T2)}",
                wibor=w, polstr=None, irs=irs, fra=v['fra'], cds5y=None, pl_bund_10y=None if R in REPRINT else v.get('pl_bund_10y'),
                euribor=f['euribor'], pribor=f['pribor'], bubor=f['bubor'], fx=f['nbp_fx'], fpc=fpc, pap=pap, pap_close=v['pap_close'])
    return spec


if __name__ == '__main__':
    (M / 'specs').mkdir(exist_ok=True)
    for R, C, I, T2 in DAYS:
        if R not in CV:
            print('no curves for', R)
            continue
        spec = market(R, C, I, T2)
        if R == '2021-08-31':
            json.dump(spec, open(M / 'seed/market_2021-08-31.json', 'w'), indent=1, ensure_ascii=False)
            continue
        if R == '2021-09-01':
            spec['index_portfolios'] = 'data/snapshots/_inputs/2021-master/index_portfolios_2021-08-31.json'
        spec.update(FD.get('_all', {}))
        spec.update(FD.get(R, {}))
        json.dump(spec, open(M / f"specs/{R}.json", 'w'), indent=1, ensure_ascii=False)
        print(R, C, 'irs', spec['irs']['pillars'], 'fra 9x12', spec['fra'].get('9x12'), 'pap rows', len(spec['pap']['data']))
