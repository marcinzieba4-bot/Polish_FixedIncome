"""Assemble the February 2022 day specs (market part) from research/fixings.json + curves_pap_1/2.json; merge the per-day narrative
from SP/feb/facts_days.json (write_facts_feb.py). Same rules as build_specs_dec.py (Dec 2021):
- no POLSTR: "polstr": null (overnight row = WIBOR O/N); WIBOR T/N carried in the wibor block;
- IRS/FRA/CDS/PL-Bund = Santander Bank Polska daily (Codziennik) archived at erste.pl (bid, LSEG/Refinitiv end of day);
- a day with no daily carries the last tables, labelled "(carried)";
- R 2022-02-01 loads the 31 Jan 2022 TBSP portfolio (effective after the 31 Jan session = its C).
usage: python build_specs_feb.py [SP]"""
import json, datetime as dt, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[5]
IN = REPO / 'data/snapshots/_inputs/2022-02'
sys.path.insert(0, str(IN / 'tools'))
from cal_feb import CAL, DAYS  # noqa: E402
RS = IN / 'research'
SP = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/792411463440/scratchpad')
J = SP / 'feb'
sys.path.insert(0, str(REPO / 'src'))
from analytics import add_bdays  # noqa: E402
FX = json.load(open(RS / 'fixings.json'))
CV = {**json.load(open(RS / 'curves_pap_1.json')), **json.load(open(RS / 'curves_pap_2.json'))}
FD = json.load(open(J / 'facts_days.json')) if (J / 'facts_days.json').exists() else {}
PLN = dict(PL='Polska', HU='Węgry', CZ='Czechy', TR='Turcja', IE='Irlandia', IT='Włochy', PT='Portugalia', ES='Hiszpania', DE='Niemcy', FR='Francja', UK='Wielka Brytania')
CARRY_FROM = None  # set to the last R with a daily if a day has no Santander table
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
        why = (f" (no Santander daily has been published for this cut-off and no other bank daily with {dmy(C)} IRS/FRA tables was found;"
               f" the tables headed {hdr} are carried, so these are {dmy(c['C'])} levels, not {dmy(C)} levels; CDS and the 10Y spread are not used)")
        irs = dict(pillars=c['irs'], header=f"{hdr} (carried)", src_label=SRC.format(d=dmy(CARRY_FROM)) + why,
                   published=f"read from the Santander Codziennik of {dmy(CARRY_FROM)} (table headed {hdr}; carried)", short='LSEG bid via the Santander daily, carried',
                   missing_note='7Y not available.', audit_note=f"Carried {dmy(c['C'])} levels: no {dmy(C)} table exists (no daily); bid side; 7Y not available.")
        return irs, c['fra'], None, None
    hdr = dt.date.fromisoformat(C).strftime('%d.%m.%Y')
    if 'RECONSTRUCTED' in (v.get('irs_gap_note') or ''):  # R-dated daily was a stale copy: C levels = next daily's level minus its change column
        nxt = dmy((dt.date.fromisoformat(C) + dt.timedelta(days=2)).isoformat())
        irs = dict(pillars=v['irs'], header=f"{hdr} (reconstructed)",
                   src_label=(f"LSEG/Refinitiv end-of-day interbank bid rates: {dmy(C)} levels reconstructed as the level minus the day's change column of the Santander Bank Polska"
                              f" daily (Codziennik) of {nxt}, archived at erste.pl (the {dmy(R)} daily repeated the previous day's tables; a later document read only for values dated {dmy(C)})"),
                   published=f"reconstructed from the Santander Codziennik of {nxt} (table headed {dt.date.fromisoformat(R).strftime('%d.%m.%Y')} minus change)", short='LSEG bid via the Santander daily, reconstructed',
                   missing_note='7Y not available.', audit_note=f"{dmy(C)} levels reconstructed (level minus change column of the next daily); bid side; CDS not used; 7Y not published.")
        return irs, v['fra'], None, v['pl_bund_10y']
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
        sn = "normal T+2" if t2 == bday2(C) else f"T+2 = {dmy(t2)} (no session on {', '.join(dmy(x) for x in () if C < x < t2)})"
        spec = dict(report_date=R, market_cutoff=C, info_cutoff=I, settlement_note=sn,
                    wibor=f['wibor'], polstr=None, irs=irs, fra=fra, cds5y=cds, pl_bund_10y=spr,
                    euribor=f['euribor'], pribor=f['pribor'], bubor=f['bubor'], fx=f['nbp_fx'],
                    fpc={t: dict(close=x['close'], vol=x['vol'], traded=x['traded'], last_trade_date=x.get('last_trade_date')) for t, x in f['fpc'].items() if x.get('last_trade_date')},  # PFR lines never traded on Catalyst: listed unpriced by quasi.py
                    pap=pap, pap_close=v['pap_close'])
        if R == '2022-02-01':
            spec['index_portfolios'] = 'data/snapshots/_inputs/2022-master/index_portfolios_2022-01-31.json'
        spec.update(FD.get('_all', {}))
        spec.update(FD.get(R, {}))
        json.dump(spec, open(J / f"specs/{R}.json", 'w'), indent=1, ensure_ascii=False)
        print(R, C, sn, 'irs', irs['header'], list(irs['pillars'].values())[:3], 'fra', fra.get('1x4'), fra.get('9x12'), 'pap rows', len(data))
