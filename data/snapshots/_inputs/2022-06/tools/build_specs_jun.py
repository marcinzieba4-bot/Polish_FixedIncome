"""Assemble the June 2022 day specs (market part) from research/fixings.json + curves_pap_1/2.json; merge the per-day narrative
from SP/jun/facts_days.json (write_facts_jun.py). Same rules as build_specs_dec.py (2021-12), with the June 2022 points:
- no POLSTR: "polstr": null (overnight row = WIBOR O/N); WIBOR T/N carried in the wibor block;
- IRS/FRA/CDS/PL-Bund = Santander Bank Polska daily (Codziennik) archived at erste.pl (bid, LSEG/Refinitiv end of day);
- R 17 Jun (C 15 Jun): the daily of 17 Jun has tables headed 16.06.2022 (Corpus Christi, no Polish session): Polish IRS unchanged
  (= 15 Jun levels); FRA/CDS/10Y spread derived to 15 Jun by the curves agent (printed value minus printed change);
- R 2022-06-01 loads the 31 May 2022 TBSP portfolio (effective after the 31 May session = its C).
usage: python build_specs_jun.py [SP]"""
import json, datetime as dt, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[5]
IN = REPO / 'data/snapshots/_inputs/2022-06'
RS = IN / 'research'
SP = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/360802642513/scratchpad')
J = SP / 'jun'
sys.path.insert(0, str(REPO / 'src'))
from analytics import add_bdays  # noqa: E402
FX = json.load(open(RS / 'fixings.json'))
CV = {**json.load(open(RS / 'curves_pap_1.json')), **json.load(open(RS / 'curves_pap_2.json'))}
CAL = {r['R']: r for r in json.load(open(REPO / 'data/snapshots/_inputs/2022-master/calendar_2022H1.json'))['reports']}
FD = json.load(open(J / 'facts_days.json')) if (J / 'facts_days.json').exists() else {}
PLN = dict(PL='Polska', HU='Węgry', CZ='Czechy', TR='Turcja', IE='Irlandia', IT='Włochy', PT='Portugalia', ES='Hiszpania', DE='Niemcy', FR='Francja', UK='Wielka Brytania')
DAYS = ['2022-05-31', '2022-06-01', '2022-06-02', '2022-06-03', '2022-06-06', '2022-06-07', '2022-06-08', '2022-06-09', '2022-06-10', '2022-06-13', '2022-06-14',
        '2022-06-15', '2022-06-17', '2022-06-20', '2022-06-21', '2022-06-22', '2022-06-23', '2022-06-24', '2022-06-27', '2022-06-28', '2022-06-29', '2022-06-30']
SRC = "LSEG/Refinitiv end-of-day interbank bid rates in the Santander Bank Polska daily (Codziennik) of {d}, archived at erste.pl"


def dmy(d):
    d = dt.date.fromisoformat(d); return f"{d.day} {d:%b %Y}"


def bday2(d):
    d = dt.date.fromisoformat(d); n = 0
    while n < 2:
        d += dt.timedelta(days=1); n += d.weekday() < 5
    return d.isoformat()


def irs_block(R, C):
    v = CV[R]
    hdr = dt.date.fromisoformat(C).strftime('%d.%m.%Y')
    irs = dict(pillars=v['irs'], header=hdr, src_label=SRC.format(d=dmy(R)), published=f"read from the Santander Codziennik of {dmy(R)} (table headed {hdr})",
               short='LSEG bid via the Santander daily', missing_note='7Y not available.',
               audit_note='Only the cut-off-day levels are used; bid side (~1-2bp below mid); 7Y not published by the daily.')
    if R == '2022-06-17':
        irs.update(header="15.06.2022 (table headed 16.06.2022: Polish holiday, Polish IRS unchanged)",
                   src_label=SRC.format(d=dmy(R)) + " (tables headed 16.06.2022, a Polish holiday with no session: the Polish IRS columns show zero change, i.e. the 15 Jun levels; FRA, CDS and the 10Y spread are the printed 16 Jun values minus their printed change, i.e. 15 Jun levels)",
                   published=f"read from the Santander Codziennik of {dmy(R)} (uploaded 11:57; tables headed 16.06.2022)",
                   audit_note="15 Jun levels: the 16 Jun table repeats the Polish IRS (holiday); FRA/CDS/spread taken as printed value minus printed change; bid side; 7Y not published.")
    return irs, v['fra'], v['cds5y'], v['pl_bund_10y']


if __name__ == '__main__':
    (J / 'specs').mkdir(parents=True, exist_ok=True)
    for R in DAYS:
        cal = CAL[R]; C = cal['C']; I = cal['I'][:10]
        v = CV[R]; f = FX['by_date'][C]
        assert v['C'] == C, (R, v['C'], C)
        pt = v['pap_table']
        data, stamps = {}, {}
        for code, row in pt['rows'].items():
            if code not in PLN or row.get('live'):
                continue
            name = PLN[code]; data[name] = {}
            for ten in ('2Y', '3Y', '5Y', '10Y'):
                arr = row.get(ten)
                if not isinstance(arr, list):
                    continue
                arr = list(arr)
                if row.get('after_C'):
                    d1 = (row.get('d1') or {}).get('y' + ten[:-1])
                    arr = [d1, None] + arr[2:]
                data[name][ten] = arr
                st = row.get('stamp')
                stamps[f"{name} {ten[:-1]}-letnie"] = st if isinstance(st, str) else (st[0] if isinstance(st, list) and st else 'not stamped')
            if not data[name]:
                data.pop(name)
        K = json.load(open(J / f"raw/core_{C.replace('-', '')}.json"))
        ud = max(d for d in K['ust'] if d <= C); u = K['ust'][ud]
        data['USA'] = {'2Y': [u['2 Yr'], None, None, None, None, None], '5Y': [u['5 Yr'], None, None, None, None, None], '10Y': [u['10 Yr'], None, None, None, None, None]}
        extra = v.get('pap_extra', '')
        after = sum(bool(r.get('after_C')) for r in pt['rows'].values())
        if after:
            extra += f"; {after} rows already showed the next session, so their previous-close column is used"
        pap = dict(date=f"{dmy(C)} closes (PAP/Bloomberg table published {pt['published']}{extra}; US = US Treasury {dmy(ud)} curve{'' if ud == C else ' (no Treasury session on ' + dmy(C) + ')'}; live US/Japan quotes excluded)",
                   source="PAP Biznes/Bloomberg 'Rentowności obligacji wybranych państw' (strefainwestorow.pl) of the report morning; US from the US Treasury par curve",
                   audit_note=f"Only rows stamped {dmy(C)} (or the previous close where a market was shut) are used; live quotes dropped.",
                   cols=["close", "1D", "5D", "1M", "3M", "12M"], url=pt['url'], data=data, row_stamps=stamps, published=pt['published'])
        irs, fra, cds, spr = irs_block(R, C)
        t2 = add_bdays(dt.date.fromisoformat(C), 2).isoformat()
        sn = "normal T+2" if t2 == bday2(C) else f"T+2 = {dmy(t2)} (no session on 16 Jun 2022, Corpus Christi)"
        spec = dict(report_date=R, market_cutoff=C, info_cutoff=I, settlement_note=sn,
                    wibor=f['wibor'], polstr=None, irs=irs, fra=fra, cds5y=cds, pl_bund_10y=spr,
                    euribor=f['euribor'], pribor=f['pribor'], bubor=f['bubor'], fx=f['nbp_fx'],
                    fpc={t: dict(close=x['close'], vol=x['vol'], traded=x['traded'], last_trade_date=x.get('last_trade_date')) for t, x in f['fpc'].items() if x.get('last_trade_date')},
                    pap=pap, pap_close=v['pap_close'])
        if R == '2022-06-01':
            spec['index_portfolios'] = 'data/snapshots/_inputs/2022-master/index_portfolios_2022-05-31.json'
        spec.update(FD.get('_all', {}))
        spec.update(FD.get(R, {}))
        json.dump(spec, open(J / f"specs/{R}.json", 'w'), indent=1, ensure_ascii=False)
        print(R, C, sn, 'irs', irs['header'][:12], list(irs['pillars'].values())[:3], 'fra', fra.get('1x4'), fra.get('9x12'), 'pap rows', len(data))
