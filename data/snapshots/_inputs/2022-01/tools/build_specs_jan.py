"""Assemble the January 2022 day specs (market part) from research/fixings.json + curves_pap_1/2.json; merge the per-day narrative
from SP/jan/facts_days.json (write_facts_jan.py). Same rules as build_specs_dec.py (2021-12), with the January differences:
- no POLSTR: "polstr": null (overnight row = WIBOR O/N); WIBOR T/N carried in the wibor block;
- IRS/FRA/CDS/PL-Bund = Santander Bank Polska daily (Codziennik) archived at erste.pl (bid, LSEG/Refinitiv end of day);
- R 3 Jan (C 30 Dec 2021): no table headed 30.12.2021 exists (Christmas break; the 3 Jan daily heads its tables 31/12/2021). The 30 Dec levels
  are DERIVED as the 31/12 level minus that daily's change column (+-1bp; 2026-09 precedent), labelled "derived"; the carried 22.12 table
  would be 6 sessions stale;
- R 7 Jan (C 5 Jan): no daily on 6 or 7 Jan (Epiphany) and the 10 Jan daily's change columns run from 6 Jan, so the 4 Jan tables
  (daily of 5 Jan) are carried, labelled "(carried)"; CDS and the 10Y spread null;
- R 3 Jan loads the 30 Dec 2021 TBSP portfolio (effective after the 30 Dec session = its C; published 28 Dec 17:41).
usage: python build_specs_jan.py [SP]"""
import json, datetime as dt, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[5]
IN = REPO / 'data/snapshots/_inputs/2022-01'
RS = IN / 'research'
SP = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/582353896974/scratchpad')
J = SP / 'jan'
sys.path.insert(0, str(REPO / 'src'))
from analytics import add_bdays  # noqa: E402
FX = json.load(open(RS / 'fixings.json'))
CV = {**json.load(open(RS / 'curves_pap_1.json')), **json.load(open(RS / 'curves_pap_2.json'))}
DER = json.load(open(RS / 'derived_1230.json'))['2022-01-03']
FD = json.load(open(J / 'facts_days.json')) if (J / 'facts_days.json').exists() else {}
PLN = dict(PL='Polska', HU='Węgry', CZ='Czechy', TR='Turcja', IE='Irlandia', IT='Włochy', PT='Portugalia', ES='Hiszpania', DE='Niemcy', FR='Francja', UK='Wielka Brytania')
# R: (C, I) from the H1 2022 brief calendar (BondSpot archive)
CAL = {'2022-01-03': ('2021-12-30', '2022-01-02'), '2022-01-04': ('2022-01-03', '2022-01-03'), '2022-01-05': ('2022-01-04', '2022-01-04'),
       '2022-01-07': ('2022-01-05', '2022-01-06'), '2022-01-10': ('2022-01-07', '2022-01-09'), '2022-01-11': ('2022-01-10', '2022-01-10'),
       '2022-01-12': ('2022-01-11', '2022-01-11'), '2022-01-13': ('2022-01-12', '2022-01-12'), '2022-01-14': ('2022-01-13', '2022-01-13'),
       '2022-01-17': ('2022-01-14', '2022-01-16'), '2022-01-18': ('2022-01-17', '2022-01-17'), '2022-01-19': ('2022-01-18', '2022-01-18'),
       '2022-01-20': ('2022-01-19', '2022-01-19'), '2022-01-21': ('2022-01-20', '2022-01-20'), '2022-01-24': ('2022-01-21', '2022-01-23'),
       '2022-01-25': ('2022-01-24', '2022-01-24'), '2022-01-26': ('2022-01-25', '2022-01-25'), '2022-01-27': ('2022-01-26', '2022-01-26'),
       '2022-01-28': ('2022-01-27', '2022-01-27'), '2022-01-31': ('2022-01-28', '2022-01-30')}
DAYS = sorted(CAL)
CARRY = {'2022-01-07': '2022-01-05'}  # R -> R whose Santander tables are carried
NOSESS = ('2021-12-31', '2022-01-06')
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
    if R == '2022-01-03':  # derived 30 Dec levels
        pil = {k: DER['irs'].get(k) for k in ('1', '2', '3', '4', '5', '7', '8', '10')}
        why = (" (no table headed 30.12.2021 exists: the daily paused 23 Dec 2021 - 3 Jan 2022 and the 3 Jan daily heads its tables 31/12/2021;"
               " 30 Dec levels are derived as the 31/12 level minus that daily's change column, accurate to about 1bp)")
        irs = dict(pillars=pil, header="30.12.2021 (derived)", src_label=SRC.format(d=dmy(R)) + why,
                   published=f"read from the Santander Codziennik of {dmy(R)} (table headed 31/12/2021 less its change column)",
                   short='LSEG bid via the Santander daily, derived for 30 Dec', missing_note='7Y not available.',
                   audit_note="Derived 30 Dec 2021 levels (31 Dec table minus its 1-day change, +-1bp); bid side; 7Y not published by the daily.")
        return irs, DER['fra'], DER['cds_31_12'][0], DER['spread_31_12'][0]
    if R in CARRY:
        c = CV[CARRY[R]]; hdr = dt.date.fromisoformat(c['C']).strftime('%d.%m.%Y')
        why = (f" (no Santander daily was published on 6 (Epiphany) or 7 Jan 2022 and the 10 Jan daily measures its changes from 6 Jan, so no {dmy(C)} table exists;"
               f" the tables headed {hdr} are carried, so these are {dmy(c['C'])} levels, not {dmy(C)} levels; CDS and the 10Y spread are not used)")
        irs = dict(pillars=c['irs'], header=f"{hdr} (carried)", src_label=SRC.format(d=dmy(CARRY[R])) + why,
                   published=f"read from the Santander Codziennik of {dmy(CARRY[R])} (table headed {hdr}; carried)", short='LSEG bid via the Santander daily, carried',
                   missing_note='7Y not available.', audit_note=f"Carried {dmy(c['C'])} levels: no {dmy(C)} table exists (Epiphany break of the daily); bid side; 7Y not available.")
        return irs, c['fra'], None, None
    hdr = dt.date.fromisoformat(C).strftime('%d.%m.%Y')
    irs = dict(pillars=v['irs'], header=hdr, src_label=SRC.format(d=dmy(R)), published=f"read from the Santander Codziennik of {dmy(R)} (table headed {hdr})",
               short='LSEG bid via the Santander daily', missing_note='7Y not available.',
               audit_note='Only the cut-off-day levels are used; bid side (~1-2bp below mid); 7Y not published by the daily.')
    return irs, v['fra'], v['cds5y'], v['pl_bund_10y']


if __name__ == '__main__':
    (IN / 'specs').mkdir(parents=True, exist_ok=True)
    for R in DAYS:
        C, I = CAL[R]
        v = CV[R]; f = FX['by_date'][C]
        assert v['C'] == C, (R, v['C'], C)
        pt = v['pap_table']
        alts = [k for k in v if k.startswith('pap_table_') and isinstance(v[k], dict) and v[k].get('rows')]
        if alts and sum(bool(r.get('after_C')) for r in pt['rows'].values()) > 3:
            pt = v[alts[0]]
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
        pap = dict(date=f"{dmy(C)} closes (PAP/Bloomberg table published {pt['published']}{extra}; US = US Treasury {dmy(ud)} curve{'' if ud == C else ' (no Treasury session on ' + dmy(C) + ')'}; live US/Japan quotes excluded)",
                   source="PAP Biznes/Bloomberg 'Rentowności obligacji wybranych państw' (strefainwestorow.pl) of the report morning; US from the US Treasury par curve",
                   audit_note=f"Only rows stamped {dmy(C)} (or the previous close where a market was shut) are used; live quotes dropped.",
                   cols=["close", "1D", "5D", "1M", "3M", "12M"], url=pt['url'], data=data, row_stamps=stamps, published=pt['published'])
        irs, fra, cds, spr = irs_block(R, C)
        t2 = add_bdays(dt.date.fromisoformat(C), 2).isoformat()  # settlement of a trade at the C close (engine convention)
        sn = "normal T+2" if t2 == bday2(C) else f"T+2 = {dmy(t2)} (no session on {', '.join(dmy(x) for x in NOSESS if C < x < t2)})"
        spec = dict(report_date=R, market_cutoff=C, info_cutoff=I, settlement_note=sn,
                    wibor=f['wibor'], polstr=None, irs=irs, fra=fra, cds5y=cds, pl_bund_10y=spr,
                    euribor=f['euribor'], pribor=f['pribor'], bubor=f['bubor'], fx=f['nbp_fx'],
                    fpc={t: dict(close=x['close'], vol=x['vol'], traded=x['traded'], last_trade_date=x.get('last_trade_date')) for t, x in f['fpc'].items() if x.get('last_trade_date')},
                    pap=pap, pap_close=v['pap_close'])
        if R == '2022-01-03':
            spec['index_portfolios'] = 'data/snapshots/_inputs/2021-master/index_portfolios_2021-12-30.json'
        spec.update(FD.get('_all', {}))
        spec.update(FD.get(R, {}))
        json.dump(spec, open(IN / f"specs/{R}.json", 'w'), indent=1, ensure_ascii=False)
        print(R, C, sn, 'irs', irs['header'], list(irs['pillars'].values())[:3], 'fra', fra.get('1x4'), fra.get('9x12'), 'pap rows', len(data), pt['published'])
