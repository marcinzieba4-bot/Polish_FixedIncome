"""Assemble the July 2021 day specs (market part) + the entry seed's market part from the agents' outputs:
agent_jul_fix/fixings.json (WIBOR/WIBID incl. O/N, T/N, S/W; EURIBOR, PRIBOR, BUBOR, NBP FX, Catalyst FPC/PFR closes),
agent_jul_curves/curves.json (PLN IRS/FRA/CDS/PL-Bund 10Y from the Santander Bank Polska Codziennik of R, archived at erste.pl),
agent_jul_pap/pap.json (PAP/Bloomberg cross-country table of R morning; PAP FX/FI close of C). US row = US Treasury curve of C.
Facts (policy, facts, audit, mof_ops_add, floaters_update ...) are merged from jul/facts_days.json (write_facts_jul.py).
2021 specifics: "polstr": null (no POLSTR/WIRON; overnight row = WIBOR O/N); index change effective 30 Jun loaded by the 1 Jul spec."""
import datetime as dt
import json
import pathlib
import sys

SP = pathlib.Path('/tmp/claude-0/s/796656449330/scratchpad')
REPO = pathlib.Path('/home/user/Polish_FixedIncome')
OUT = REPO / 'data/snapshots/_inputs/2021-07'
FX = json.load(open(SP / 'agent_jul_fix/fixings.json'))['by_date']
CV = json.load(open(SP / 'agent_jul_curves/curves.json'))
PP = json.load(open(SP / 'agent_jul_pap/pap.json'))
FD = json.load(open(SP / 'jul/facts_days.json')) if (SP / 'jul/facts_days.json').exists() else {}
CAL = [r for r in json.load(open(REPO / 'data/snapshots/_inputs/2021-master/calendar_2021.json'))['reports'] if '2021-06-30' <= r['R'] <= '2021-07-30']
STALE_DAYS = 60  # Catalyst closes older than this are not used (PFR0324: Aug 2020, PFR0627: Feb 2021): the line is listed unpriced
PLN = dict(PL='Polska', HU='Węgry', CZ='Czechy', TR='Turcja', IE='Irlandia', IT='Włochy', PT='Portugalia', ES='Hiszpania', DE='Niemcy', FR='Francja', UK='Wielka Brytania', JP='Japonia')


def dmy(d):
    d = dt.date.fromisoformat(d)
    return f"{d.day} {d:%b %Y}"


def market(R, C, I):
    v, f, p = CV[R], FX[C], PP[R]
    pt = p['pap_table']
    data, stamps, dropped = {}, {}, []
    for code, row in pt['rows'].items():
        if code not in PLN:
            continue
        if row.get('live'):
            dropped.append(code)
            continue
        name = PLN[code]
        tens = [t for t in ('2Y', '3Y', '5Y', '10Y') if isinstance(row.get(t), list)]
        cc = row.get('c_close') or []
        data[name] = {}
        for i, ten in enumerate(tens):
            arr = list(row[ten])
            close = cc[i] if i < len(cc) else None
            if close is None:
                continue
            if row.get('after_C'):  # current column is a live R quote: C close from the 1D column, C-1 change unknown
                arr = [close, None] + arr[2:]
            else:  # current column = C close, or (intraday_on_C, 28 Jul: no own edition) C close from a later edition; 1D col = C-1 close
                arr = [close] + arr[1:]
            data[name][ten] = arr
        if not data[name]:
            data.pop(name)
        else:
            stamps[name] = row.get('stamp') or f"no per-row stamp (2021 edition): current column = {dmy(C)} close"
    K = json.load(open(SP / f"jul/raw/core_{C.replace('-', '')}.json"))
    ud = max(d for d in K['ust'] if d <= C)
    u = K['ust'][ud]
    data['USA'] = {t: [u[k], None, None, None, None, None] for t, k in (('2Y', '2 Yr'), ('5Y', '5 Yr'), ('10Y', '10 Yr'))}
    pap = dict(date=f"{dmy(C)} closes (PAP/Bloomberg table published {pt['published']}; US = US Treasury {dmy(ud)} curve"
                    + ('' if ud == C else f" (no Treasury session on {dmy(C)})") + (f"; rows {', '.join(dropped)} excluded (live/after cut-off)" if dropped else '') + ")",
               source="PAP Biznes/Bloomberg 'Rentowności obligacji wybranych państw' table on strefainwestorow.pl (R morning edition; current column = C close); US from the US Treasury curve",
               audit_note="Only closes dated C; the 2021 edition carries no per-row date stamp, so each current column was checked against later editions' 1D/5D columns.",
               cols=["close", "1D", "5D", "1M", "3M", "12M"], url=pt['url'], data=data, row_stamps=stamps, published=pt['published'])
    hdr = dt.date.fromisoformat(C).strftime('%d.%m.%Y')
    lbl = f"LSEG/Refinitiv end-of-day interbank bid rates in the Santander Bank Polska daily (Codziennik) of {dmy(R)}, archived at erste.pl"
    irs = dict(pillars=v['irs'], header=hdr, src_label=lbl, published=f"read from the Santander Codziennik of {dmy(R)} (table headed {hdr})",
               short='Refinitiv bid via the Santander daily', missing_note='7Y not printed.',
               audit_note='Only the cut-off-day levels are used; bid side (~1-2bp below mid); 7Y not printed.')
    w = dict(f['wibor'])
    w['source_label'] = 'GPW Benchmark WIBOR/WIBID 2021 annual table (cross-checked with the Santander daily WIBOR block)'
    w['audit_note'] = 'WIBOR O/N, T/N, S/W, 1M, 3M, 6M, 1Y fixings of the cut-off day (no POLSTR in 2021).'
    spec = dict(report_date=R, market_cutoff=C, info_cutoff=I, settlement_note='normal T+2',
                wibor=w, polstr=None, irs=irs, fra=v['fra'], cds5y=v['cds5y'], pl_bund_10y=v['pl_bund_10y'],
                euribor=f['euribor'], pribor=f['pribor'], bubor=f['bubor'], fx=f['nbp_fx'],
                fpc={t: dict(close=x['close'], vol=x['vol'], traded=x['traded'], last_trade_date=x.get('last_trade_date')) for t, x in f['fpc'].items()
                     if (dt.date.fromisoformat(C) - dt.date.fromisoformat(x.get('last_trade_date') or C)).days <= STALE_DAYS},
                pap=pap, pap_close=p['pap_close'])
    return spec


if __name__ == '__main__':
    (OUT / 'specs').mkdir(parents=True, exist_ok=True)
    for r in CAL:
        R, C, I = r['R'], r['C'], r['I'][:10]
        spec = market(R, C, I)
        if R == '2021-07-01':
            spec['index_portfolios'] = 'data/snapshots/_inputs/2021-master/index_portfolios_2021-06-30.json'
        spec.update(FD.get('_all', {}))
        spec.update(FD.get(R, {}))
        if R == '2021-06-30':
            json.dump(spec, open(SP / 'jul/seed_market.json', 'w'), indent=1, ensure_ascii=False)
        else:
            json.dump(spec, open(OUT / f'specs/{R}.json', 'w'), indent=1, ensure_ascii=False)
        print(R, C, 'irs', spec['irs']['pillars'], 'fra', spec['fra']['1x4'], spec['fra']['9x12'], 'pap rows', len(spec['pap']['data']), 'fpc', len(spec['fpc']))
