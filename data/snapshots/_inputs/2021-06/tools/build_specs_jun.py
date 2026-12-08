"""Assemble the June 2021 day specs (market part) + the entry seed's market part from research/fixings.json, curves_irs.json,
curves_pap.json and the raw core files; merge the per-day facts from SP/jun/facts_days.json (write_facts_jun.py).
Rules as in 2026 (build_specs_nov.py), 2021 specifics:
- WIBOR O/N, T/N, S/W fixed (polstr null); IRS/FRA from the Santander Bank Polska Codziennik (archived at erste.pl), bid side;
- Catalyst FPC/PFR closes: lines that never traded since listing (close = reference price) are left out (listed unpriced);
- PAP/Bloomberg table on strefainwestorow.pl (2021 URL without '-tabela'); US row from the US Treasury curve dated <= C;
- index portfolio change effective 31 May 2021 loaded by the 1 Jun report (C = 31 May)."""
import datetime as dt
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common_jun import REPO, SP, MASTER, MON, RES, ALL, ENTRY, dmy, load  # noqa: E402

FX = load(RES / 'fixings.json')['by_date']
CV = load(RES / 'curves_irs.json')
PP = load(RES / 'curves_pap.json')
FD = load(SP / 'jun/facts_days.json') if (SP / 'jun/facts_days.json').exists() else {}
PLN = dict(PL='Polska', HU='Węgry', CZ='Czechy', TR='Turcja', IE='Irlandia', IT='Włochy', PT='Portugalia', ES='Hiszpania', DE='Niemcy', FR='Francja', UK='Wielka Brytania')
SANT = "Santander Bank Polska daily (Codziennik) of {d}, archived at erste.pl"
# special reads (research/notes_curves1.md)
SPECIAL = {
    '2021-06-04': dict(header="03.06.2021 (2 Jun levels)", how=" (tables headed 03.06.2021, Corpus Christi: the PL IRS and FRA change columns are zero, so the levels are the 2 Jun closes; CDS and the 10Y spread are not used)"),
}


def market(R, C, I):
    f = FX[C]
    v = CV[R]
    pv = PP[R]
    pt = pv['pap_table']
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
                d1 = (row.get('d1') or {}).get('y' + ten[:-1]) if isinstance(row.get('d1'), dict) else None
                arr = [d1, None] + arr[2:]
            data[name][ten] = arr
        stamps[name] = row.get('stamp') or 'not stamped (2021 tables carry no stamp column)'
        if not data[name]:
            data.pop(name)
    K = load(SP / f"jun/raw/core_{C.replace('-', '')}.json")
    ud = max(d for d in K['ust'] if d <= C)
    u = K['ust'][ud]
    data['USA'] = {t: [u[k], None, None, None, None, None] for t, k in (('2Y', '2 Yr'), ('5Y', '5 Yr'), ('10Y', '10 Yr'))}
    pap = dict(date=f"{dmy(C)} closes (PAP/Bloomberg table published {pt['published']}; US = US Treasury {dmy(ud)} curve"
                    f"{'' if ud == C else ' (no Treasury session on ' + dmy(C) + ')'}; live US/Japan quotes excluded)",
               source="PAP/Bloomberg 'Rentowności obligacji wybranych państw' table on strefainwestorow.pl; US from the US Treasury curve",
               audit_note="Rows carrying live quotes from the report morning are excluded; the 2021 tables carry no per-row stamp.",
               cols=["close", "1D", "5D", "1M", "3M", "12M"], url=pt['url'], data=data, row_stamps=stamps, published=pt['published'])
    hdr = SPECIAL.get(R, {}).get('header') or v['irs_src']['header_date']
    how = SPECIAL.get(R, {}).get('how', '')
    lab = SANT.format(d=dmy(R))
    irs = dict(pillars=v['irs'], header=hdr, src_label="LSEG/Refinitiv end-of-day interbank bid rates in the " + lab + how,
               published=f"read from the Santander Codziennik of {dmy(R)} (table headed {hdr})", short='Refinitiv bid via the Santander daily',
               missing_note='7Y not available.', side_note='Bid side (footnote: end-of-day interbank bid rates), so roughly 1-2bp below mid.',
               audit_note='Only the cut-off-day levels are used; bid side (~1-2bp below mid); 7Y not available.' + how)
    w = dict(f['wibor'])
    w['source_label'] = 'GPW Benchmark WIBOR/WIBID annual table 2021 (cross-checked with the Santander daily WIBOR table)'
    w['audit_note'] = 'WIBOR O/N, T/N, S/W and 1M-1Y fixings of the cut-off day (no POLSTR in 2021).'
    fpc = {}
    for t, x in f['fpc'].items():
        if not x.get('last_trade_date'):
            continue  # never traded since listing: the Catalyst close is only the reference price
        if (dt.date.fromisoformat(C) - dt.date.fromisoformat(x['last_trade_date'])).days > 60:
            continue  # last trade more than two months old: not a usable price (listed unpriced)
        fpc[t] = dict(close=x['close'], vol=x['vol'], traded=x['traded'], last_trade_date=x['last_trade_date'])
    pc = dict(pv['pap_close'])
    return dict(report_date=R, market_cutoff=C, info_cutoff=I, settlement_note="normal T+2", wibor=w, polstr=None, irs=irs, fra=v['fra'],
                cds5y=None if how else v['cds5y'], pl_bund_10y=None if how else v['pl_bund_10y'],
                euribor=f['euribor'], pribor=f['pribor'], bubor=f['bubor'], fx=f['nbp_fx'], fpc=fpc, pap=pap, pap_close=pc)


if __name__ == '__main__':
    (MON / 'specs').mkdir(parents=True, exist_ok=True)
    for R, C, I, W in ALL:
        spec = market(R, C, I)
        if R == '2021-06-01':
            spec['index_portfolios'] = 'data/snapshots/_inputs/2021-master/index_portfolios_2021-05-31.json'
        spec.update(FD.get('_all', {}))
        spec.update(FD.get(R, {}))
        if R == ENTRY[0]:
            json.dump(spec, open(SP / 'jun/entry_market.json', 'w'), indent=1, ensure_ascii=False)
            continue
        json.dump(spec, open(MON / f"specs/{R}.json", 'w'), indent=1, ensure_ascii=False)
        print(R, C, 'irs', spec['irs']['pillars'], 'fra', spec['fra'].get('1x4'), spec['fra'].get('9x12'), 'pap rows', len(spec['pap']['data']), 'fpc', len(spec['fpc']))
