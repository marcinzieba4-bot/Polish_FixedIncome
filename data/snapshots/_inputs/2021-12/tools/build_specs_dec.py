"""Assemble the December 2021 day specs (market part) from research/fixings.json + curves_pap_1/2.json; merge the per-day narrative
from SP/dec/facts_days.json (write_facts_dec.py). Same rules as build_specs_nov.py (2026), with the 2021 differences:
- no POLSTR: "polstr": null (overnight row = WIBOR O/N); WIBOR T/N carried in the wibor block;
- IRS/FRA/CDS/PL-Bund = Santander Bank Polska daily (Codziennik) archived at erste.pl (bid, LSEG/Refinitiv end of day);
- no Santander daily between 23 Dec 2021 and 3 Jan 2022: R 27-30 Dec carry the last tables (headed 22.12.2021), labelled "(carried)"
  (2026 precedents R 5 May / 1 Sep 2026), CDS and the 10Y spread null;
- R 2021-12-01 loads the 30 Nov 2021 TBSP portfolio (effective 30 Nov = its C).
usage: python build_specs_dec.py [SP]"""
import json, datetime as dt, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[5]
IN = REPO / 'data/snapshots/_inputs/2021-12'
RS = IN / 'research'
SP = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/739078779676/scratchpad')
J = SP / 'dec'
sys.path.insert(0, str(REPO / 'src'))
from analytics import add_bdays  # noqa: E402
FX = json.load(open(RS / 'fixings.json'))
CV = {**json.load(open(RS / 'curves_pap_1.json')), **json.load(open(RS / 'curves_pap_2.json'))}
CAL = {r['R']: r for r in json.load(open(REPO / 'data/snapshots/_inputs/2021-master/calendar_2021.json'))['reports']}
FD = json.load(open(J / 'facts_days.json')) if (J / 'facts_days.json').exists() else {}
PLN = dict(PL='Polska', HU='Węgry', CZ='Czechy', TR='Turcja', IE='Irlandia', IT='Włochy', PT='Portugalia', ES='Hiszpania', DE='Niemcy', FR='Francja', UK='Wielka Brytania')
DAYS = ['2021-11-30', '2021-12-01', '2021-12-02', '2021-12-03', '2021-12-06', '2021-12-07', '2021-12-08', '2021-12-09', '2021-12-10', '2021-12-13', '2021-12-14',
        '2021-12-15', '2021-12-16', '2021-12-17', '2021-12-20', '2021-12-21', '2021-12-22', '2021-12-23', '2021-12-27', '2021-12-28', '2021-12-29', '2021-12-30']
CARRY_FROM = '2021-12-23'  # last Santander daily before the Christmas break (tables headed 22.12.2021)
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
    if all(x is None for x in v['irs'].values()):  # no daily: carry the last tables
        c = CV[CARRY_FROM]; hdr = dt.date.fromisoformat(c['C']).strftime('%d.%m.%Y')
        why = (f" (no Santander daily has been published since 23 Dec 2021 (Christmas break) and no other bank daily with {dmy(C)} IRS/FRA tables was found;"
               f" the tables headed {hdr} are carried, so these are {dmy(c['C'])} levels, not {dmy(C)} levels; CDS and the 10Y spread are not used)")
        irs = dict(pillars=c['irs'], header=f"{hdr} (carried)", src_label=SRC.format(d=dmy(CARRY_FROM)) + why,
                   published=f"read from the Santander Codziennik of {dmy(CARRY_FROM)} (table headed {hdr}; carried)", short='LSEG bid via the Santander daily, carried',
                   missing_note='7Y not available.', audit_note=f"Carried {dmy(c['C'])} levels: no {dmy(C)} table exists (Christmas break of the daily); bid side; 7Y not available.")
        return irs, c['fra'], None, None
    hdr = dt.date.fromisoformat(C).strftime('%d.%m.%Y')
    irs = dict(pillars=v['irs'], header=hdr, src_label=SRC.format(d=dmy(R)), published=f"read from the Santander Codziennik of {dmy(R)} (table headed {hdr})",
               short='LSEG bid via the Santander daily', missing_note='7Y not available.',
               audit_note='Only the cut-off-day levels are used; bid side (~1-2bp below mid); 7Y not published by the daily.')
    return irs, v['fra'], v['cds5y'], v['pl_bund_10y']


if __name__ == '__main__':
    (J / 'specs').mkdir(parents=True, exist_ok=True)
    for R in DAYS:
        cal = CAL[R]; C = cal['C']; I = cal['I'][:10]
        v = CV[R]; f = FX['by_date'][C]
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
        sn = "normal T+2" if t2 == bday2(C) else f"T+2 = {dmy(t2)} (no session on {', '.join(dmy(x) for x in ('2021-12-24', '2021-12-31') if C < x < t2)})"
        spec = dict(report_date=R, market_cutoff=C, info_cutoff=I, settlement_note=sn,
                    wibor=f['wibor'], polstr=None, irs=irs, fra=fra, cds5y=cds, pl_bund_10y=spr,
                    euribor=f['euribor'], pribor=f['pribor'], bubor=f['bubor'], fx=f['nbp_fx'],
                    fpc={t: dict(close=x['close'], vol=x['vol'], traded=x['traded'], last_trade_date=x.get('last_trade_date')) for t, x in f['fpc'].items() if x.get('last_trade_date')},  # PFR lines never traded on Catalyst: listed unpriced by quasi.py
                    pap=pap, pap_close=v['pap_close'])
        if R == '2021-12-01':
            spec['index_portfolios'] = 'data/snapshots/_inputs/2021-master/index_portfolios_2021-11-30.json'
        spec.update(FD.get('_all', {}))
        spec.update(FD.get(R, {}))
        json.dump(spec, open(J / f"specs/{R}.json", 'w'), indent=1, ensure_ascii=False)
        print(R, C, sn, 'irs', irs['header'], list(irs['pillars'].values())[:3], 'fra', fra.get('1x4'), fra.get('9x12'), 'pap rows', len(data))
