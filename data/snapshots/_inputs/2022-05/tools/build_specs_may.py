"""Assemble the May 2022 day specs (market part) from research/fixings.json + curves_pap_1/2.json; merge the per-day narrative
from SP/may/facts_days.json (write_facts_may.py). Same rules as build_specs_dec.py (Dec 2021), with the May 2022 points:
- no POLSTR: "polstr": null (overnight row = WIBOR O/N); WIBOR T/N carried in the wibor block;
- IRS/FRA/CDS/PL-Bund = Santander Bank Polska daily (Codziennik) archived at erste.pl (bid, LSEG/Refinitiv end of day), tables headed C;
- R 2022-05-02 loads the TBSP portfolio of the end-April change (effective 29 Apr = its C); the end-May change takes effect after the
  31 May session, i.e. in no May report;
- WZ May/Nov lines reset on 25 May 2022: `floaters_update` from R 2022-05-26 (C = period start), coupons from the MoF rate notice;
- settlement: T+2 from C skips Tue 3 May (R 2 and 4 May).
usage: python build_specs_may.py [SP]"""
import json, datetime as dt, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[5]
IN = REPO / 'data/snapshots/_inputs/2022-05'
RS = IN / 'research'
SP = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/376987760527/scratchpad')
J = SP / 'may'
sys.path.insert(0, str(REPO / 'src')); sys.path.insert(0, str(IN / 'tools'))
from analytics import add_bdays  # noqa: E402
from cal_may import CAL, DAYS  # noqa: E402
FX = json.load(open(RS / 'fixings.json'))
CV = {**json.load(open(RS / 'curves_pap_1.json')), **json.load(open(RS / 'curves_pap_2.json'))}
FD = json.load(open(J / 'facts_days.json')) if (J / 'facts_days.json').exists() else {}
CFG = json.load(open(J / 'spec_cfg.json')) if (J / 'spec_cfg.json').exists() else {}
PLN = dict(PL='Polska', HU='Węgry', CZ='Czechy', TR='Turcja', IE='Irlandia', IT='Włochy', PT='Portugalia', ES='Hiszpania', DE='Niemcy', FR='Francja', UK='Wielka Brytania')
SRC = "LSEG/Refinitiv end-of-day interbank bid rates in the Santander Bank Polska daily (Codziennik) of {d}, archived at erste.pl"


def dmy(d):
    d = dt.date.fromisoformat(d); return f"{d.day} {d:%b %Y}"


def bday2(d):
    d = dt.date.fromisoformat(d); n = 0
    while n < 2:
        d += dt.timedelta(days=1); n += d.weekday() < 5
    return d.isoformat()


# R 4 May: the daily's tables are headed 03.05 (Polish holiday; London/NY open); the C = 2 May levels are implied by level minus change
IMPLIED_0504 = dict(irs={'1': 7.44, '2': 7.21, '3': 6.92, '4': 6.69, '5': 6.49, '7': None, '8': 6.11, '10': 5.96},
                    fra={'1x4': 7.0, '3x6': 7.64, '6x9': 7.66, '9x12': 7.64, '3x9': 7.86, '6x12': 7.85}, cds5y=92, pl_bund_10y=547)


def irs_block(R, C):
    v = CV[R]
    if all(x is None for x in v['irs'].values()):  # R 2 May: no Santander daily dated 2 May (long weekend): carry the 28 Apr tables
        c = CV['2022-04-29']; hdr = dt.date.fromisoformat(c['C']).strftime('%d.%m.%Y')
        why = (f" (no Santander daily was published on 2 May 2022 (long May weekend) and no other bank daily with {dmy(C)} IRS/FRA tables was found;"
               f" the tables headed {hdr} are carried, so these are {dmy(c['C'])} levels, not {dmy(C)} levels; CDS and the 10Y spread are not used)")
        irs = dict(pillars=c['irs'], header=f"{hdr} (carried)", src_label=SRC.format(d=dmy('2022-04-29')) + why,
                   published=f"read from the Santander Codziennik of 29 Apr 2022 (table headed {hdr}; carried)", short='LSEG bid via the Santander daily, carried',
                   missing_note='7Y not available.', audit_note=f"Carried {dmy(c['C'])} levels: no {dmy(C)} table exists; bid side; 7Y not available.")
        return irs, c['fra'], None, None
    hdr = dt.date.fromisoformat(C).strftime('%d.%m.%Y')
    if R == '2022-05-04':
        o = IMPLIED_0504
        irs = dict(pillars=o['irs'], header=f"{hdr} (implied)",
                   src_label=SRC.format(d=dmy(R)) + " (its tables are headed 03.05.2022, the Polish holiday; the 2 May levels are the published levels minus the published one-day changes, +/-1bp rounding)",
                   published=f"read from the Santander Codziennik of {dmy(R)} (table headed 03.05.2022; {hdr} levels = level minus change)",
                   short='LSEG bid via the Santander daily (2 May implied)', missing_note='7Y not available.',
                   audit_note='C-dated levels implied from the 03.05 table (level minus change); bid side; 7Y not published by the daily.')
        return irs, o['fra'], o['cds5y'], o['pl_bund_10y']
    miss = [k for k, x in v['irs'].items() if x is None]
    mn = (', '.join(f'{k}Y' for k in miss) + ' not available.') if miss else ''
    irs = dict(pillars=v['irs'], header=hdr, src_label=SRC.format(d=dmy(R)), published=f"read from the Santander Codziennik of {dmy(R)} (table headed {hdr})",
               short='LSEG bid via the Santander daily', missing_note=mn,
               audit_note='Only the cut-off-day levels are used; bid side (~1-2bp below mid)' + (f'; {mn[:-1]} by the daily.' if mn else '.'))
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
        sn = "normal T+2" if t2 == bday2(C) else f"T+2 = {dmy(t2)} (no session on {dmy('2022-05-03')})"
        spec = dict(report_date=R, market_cutoff=C, info_cutoff=I, settlement_note=sn,
                    wibor=f['wibor'], polstr=None, irs=irs, fra=fra, cds5y=cds, pl_bund_10y=spr,
                    euribor=f['euribor'], pribor=f['pribor'], bubor=f['bubor'], fx=f['nbp_fx'],
                    fpc={t: dict(close=x['close'], vol=x['vol'], traded=x['traded'], last_trade_date=x.get('last_trade_date')) for t, x in f['fpc'].items() if x.get('last_trade_date')},
                    pap=pap, pap_close=v['pap_close'])
        for key, val in CFG.get(R, {}).items():   # index_portfolios / floaters_update / bonds_static_add (from D's master, set in spec_cfg.json)
            spec[key] = val
        spec.update(FD.get('_all', {}))
        spec.update(FD.get(R, {}))
        json.dump(spec, open(J / f"specs/{R}.json", 'w'), indent=1, ensure_ascii=False)
        print(R, C, sn, 'irs', irs['header'], list(irs['pillars'].values())[:3], 'fra', fra.get('1x4'), fra.get('9x12'), 'pap rows', len(data))
