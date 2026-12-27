"""Assemble December 2026 day specs (market part) from the agents' fixings_dec.json + curves.json; merge facts from facts_days.json.
Same rules as build_specs_nov.py; December specifics: 30 Nov index portfolios from the 1 Dec spec (no TBSP entries or exits); no new
fixed-rate line; no Polish holiday on a cut-off (24-26 and 31 Dec fall after the last report, 23 Dec); no WZ reset; Erste special cases in ERSTE."""
import json, datetime as dt, pathlib
SP = pathlib.Path('/tmp/claude-0/s/811493317670/scratchpad')
REPO = pathlib.Path('/home/user/Polish_FixedIncome')
FX = json.load(open(SP / 'agent_dec_fix/fixings_dec.json'))
CV = {**json.load(open(SP / 'agent_dec_curves1/curves.json')), **json.load(open(SP / 'agent_dec_curves2/curves.json'))}
POLSTR = {**json.load(open(REPO / 'data/snapshots/_inputs/2026-11/research/fixings.json'))['polstr'], **FX['polstr']}  # November file: index dates before 27 Nov
FD = json.load(open(SP / 'dec/facts_days.json')) if (SP / 'dec/facts_days.json').exists() else {}
J = SP / 'dec'
PLN = dict(PL='Polska', HU='Węgry', CZ='Czechy', TR='Turcja', IE='Irlandia', IT='Włochy', PT='Portugalia', ES='Hiszpania', DE='Niemcy', FR='Francja', UK='Wielka Brytania')
def dmy(d):
    d = dt.date.fromisoformat(d); return f"{d.day} {d:%b %Y}"
DAYS = [('2026-12-01', '2026-11-30', '2026-11-30'), ('2026-12-02', '2026-12-01', '2026-12-01'), ('2026-12-03', '2026-12-02', '2026-12-02'), ('2026-12-04', '2026-12-03', '2026-12-03'), ('2026-12-07', '2026-12-04', '2026-12-06'), ('2026-12-08', '2026-12-07', '2026-12-07'), ('2026-12-09', '2026-12-08', '2026-12-08'), ('2026-12-10', '2026-12-09', '2026-12-09'), ('2026-12-11', '2026-12-10', '2026-12-10'), ('2026-12-14', '2026-12-11', '2026-12-13'), ('2026-12-15', '2026-12-14', '2026-12-14'), ('2026-12-16', '2026-12-15', '2026-12-15'), ('2026-12-17', '2026-12-16', '2026-12-16'), ('2026-12-18', '2026-12-17', '2026-12-17'), ('2026-12-21', '2026-12-18', '2026-12-20'), ('2026-12-22', '2026-12-21', '2026-12-21'), ('2026-12-23', '2026-12-22', '2026-12-22')]
# Erste dailies that are not a plain "R-dated daily, table headed C" read (see research/notes_curves*.md)
_d = lambda daily, how: dict(src_label=f"LSEG end-of-day interbank bid rates in the Erste Bank Polska Codziennik of {daily}" + how,
                             published=f"read from the Erste Codziennik of {daily}" + how, audit_note="Only cut-off-day levels are used; bid side (~1-2bp below mid); 7Y not available." + how)
ERSTE = {
 '2026-12-11': dict(header="derived 10.12.2026 (11.12.2026 levels minus change column)",
                    **_d('14 Dec 2026', " (no daily was published on 11 Dec: LSEG bid levels of 10 Dec derived from the 14 Dec issue's 11.12.2026 levels minus its change column, +-1bp; CDS and the 10Y spread not quoted)")),
}
DERIVED_SPREAD = set()
ADD = {}  # no new fixed-rate line in the BondSpot fixing to 22 Dec 2026
if __name__ == '__main__':
    (J / 'specs').mkdir(parents=True, exist_ok=True)
    for R, C, I in DAYS:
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
                if isinstance(st, list) and len(st) in (3, 4):  # per-tenor stamps (2Y, [3Y,] 5Y, 10Y)
                    st = dict(zip(('2Y', '5Y', '10Y') if len(st) == 3 else ('2Y', '3Y', '5Y', '10Y'), st)).get(ten, st[0])
                stamps[f"{name} {ten[:-1]}-letnie"] = st if isinstance(st, str) else (st[0] if st else 'not stamped')
            if not data[name]:
                data.pop(name)
        K = json.load(open(J / f"raw/core_{C.replace('-', '')}.json"))
        ud = max(d for d in K['ust'] if d <= C); u = K['ust'][ud]
        data['USA'] = {'2Y': [u['2 Yr'], None, None, None, None, None], '5Y': [u['5 Yr'], None, None, None, None, None], '10Y': [u['10 Yr'], None, None, None, None, None]}
        extra = v.get('pap_extra', '')
        pap = dict(date=f"{dmy(C)} closes (PAP/Bloomberg table published {pt['published']}{extra}; US = US Treasury {dmy(ud)} curve{'' if ud == C else ' (no Treasury session on ' + dmy(C) + ')'}; live US/Japan quotes excluded)",
                   cols=["close", "1D", "5D", "1M", "3M", "12M"], url=pt['url'], data=data, row_stamps=stamps, published=pt['published'])
        s = v['irs_src']
        hdr = dt.date.fromisoformat(C).strftime('%d.%m.%Y')
        irs = dict(pillars=v['irs'], header=hdr, src_label=f"LSEG end-of-day interbank bid rates in the Erste Bank Polska Codziennik of {dmy(R)}",
                   published=f"read from the Erste Codziennik of {dmy(R)} (table headed {hdr})", short='LSEG bid via Erste', missing_note='7Y not available.',
                   audit_note='Only the cut-off-day levels are used; bid side (~1-2bp below mid); 7Y not available.')
        irs.update(ERSTE.get(R, {}))
        fra = v['fra']; cds = v['cds5y']; spr = v['pl_bund_10y']
        if R in DERIVED_SPREAD:  # spread rebuilt from a later daily's change column: not quoted
            spr = None
        pols = sorted((d, x) for d, x in POLSTR.items() if x['published_by_convention'] < R)
        j = len(pols) - 1  # month-end liquidity dip (incl. the two-day quarter-end dip of 29-30 Sep): step back to the last index date before it
        while j > 0 and pols[j][0][5:7] != (dt.date.fromisoformat(pols[j][0]) + dt.timedelta(days=3)).isoformat()[5:7] and pols[j][1]['polstr'] < pols[j - 1][1]['polstr'] - 0.2:
            j -= 1
        pd_, px = pols[j]
        spec = dict(report_date=R, market_cutoff=C, info_cutoff=I, settlement_note="normal T+2",
                    wibor=f['wibor'], polstr=dict(date=pd_, value=px['polstr']), irs=irs, fra=fra, cds5y=cds, pl_bund_10y=spr,
                    euribor=f['euribor'], pribor=f['pribor'], bubor=f['bubor'], fx=f['nbp_fx'],
                    fpc={t: dict(close=x['close'], vol=x['vol'], traded=x['traded'], last_trade_date=x.get('last_trade_date')) for t, x in f['fpc'].items()},
                    pap=pap, pap_close=v['pap_close'])
        if f['wibor'].get('1y') is None:  # WIBOR 1Y is no longer fixed from 22 Dec 2026: last fixing stands in for the PLN 1Y rate
            last = max(c for c in FX['by_date'] if c < C and FX['by_date'][c]['wibor'].get('1y') is not None)
            spec['wibor_1y_fallback'] = dict(value=FX['by_date'][last]['wibor']['1y'], date=last,
                                             note=f"WIBOR 1Y is no longer fixed from 22 Dec 2026 (GPW Benchmark); its last fixing ({dmy(last)}, {FX['by_date'][last]['wibor']['1y']:.2f}%) stands in as the PLN 1Y rate.")
        if f['pribor'].get('1y') is None:  # CNB year file ended on 16 Dec when the series was rebuilt (27 Dec 2026)
            last = max(c for c in FX['by_date'] if c < C and FX['by_date'][c]['pribor'].get('1y') is not None)
            spec['pribor_fallback'] = dict({k: FX['by_date'][last]['pribor'][k] for k in ('3m', '6m', '1y')}, date=last,
                                           note=f"PRIBOR of {dmy(C)} was not yet in the CNB file when this report was rebuilt (27 Dec 2026); the {dmy(last)} fixing is used.")
        if R == '2026-12-01':
            spec['index_portfolios'] = str(REPO / 'data/snapshots/_inputs/2026-11/index_portfolios_2026-11-30.json')
        if R in ADD:
            spec['bonds_static_add'] = ADD[R]
        spec.update(FD.get('_all', {}))
        spec.update(FD.get(R, {}))
        json.dump(spec, open(J / f"specs/{R}.json", 'w'), indent=1, ensure_ascii=False)
        print(R, C, 'polstr', pd_, px['polstr'], 'irs', irs['pillars'], 'fra', fra.get('1x4'), fra.get('9x12'), 'pap rows', len(data))
