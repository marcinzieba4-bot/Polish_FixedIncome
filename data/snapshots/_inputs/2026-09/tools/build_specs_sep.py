"""Assemble September 2026 day specs (market part) from the agents' fixings.json + curves.json; merge facts from facts_days.json.
Same rules as build_specs_aug.py; September specifics: 31 Aug index portfolios (no entries or exits) from the 1 Sep spec; PS1031 added to the
fixed-rate universe after its first BondSpot fixing (ADD); UK holiday on the 1 Sep cut-off (ERSTE); WZ0330/WZ0930 coupon reset on 25 Sep."""
import json, datetime as dt, pathlib
SP = pathlib.Path('/tmp/claude-0/-home-user-Polish-FixedIncome/f82df0b1-d4bb-529b-9fb4-ff4ddefccef7/scratchpad')
REPO = pathlib.Path('/home/user/Polish_FixedIncome')
FX = json.load(open(SP / 'agent_sep_fix/fixings.json'))
CV = {**json.load(open(SP / 'agent_sep_curves1/curves.json')), **json.load(open(SP / 'agent_sep_curves2/curves.json'))}
FD = json.load(open(SP / 'sep/facts_days.json')) if (SP / 'sep/facts_days.json').exists() else {}
J = SP / 'sep'
PLN = dict(PL='Polska', HU='Węgry', CZ='Czechy', TR='Turcja', IE='Irlandia', IT='Włochy', PT='Portugalia', ES='Hiszpania', DE='Niemcy', FR='Francja', UK='Wielka Brytania')
def dmy(d):
    d = dt.date.fromisoformat(d); return f"{d.day} {d:%b %Y}"
DAYS = [('2026-09-01', '2026-08-31', '2026-08-31'), ('2026-09-02', '2026-09-01', '2026-09-01'), ('2026-09-03', '2026-09-02', '2026-09-02'),
        ('2026-09-04', '2026-09-03', '2026-09-03'), ('2026-09-07', '2026-09-04', '2026-09-06'), ('2026-09-08', '2026-09-07', '2026-09-07'),
        ('2026-09-09', '2026-09-08', '2026-09-08'), ('2026-09-10', '2026-09-09', '2026-09-09'), ('2026-09-11', '2026-09-10', '2026-09-10'),
        ('2026-09-14', '2026-09-11', '2026-09-13'), ('2026-09-15', '2026-09-14', '2026-09-14'), ('2026-09-16', '2026-09-15', '2026-09-15'),
        ('2026-09-17', '2026-09-16', '2026-09-16'), ('2026-09-18', '2026-09-17', '2026-09-17'), ('2026-09-21', '2026-09-18', '2026-09-20'),
        ('2026-09-22', '2026-09-21', '2026-09-21'), ('2026-09-23', '2026-09-22', '2026-09-22'), ('2026-09-24', '2026-09-23', '2026-09-23'),
        ('2026-09-25', '2026-09-24', '2026-09-24'), ('2026-09-28', '2026-09-25', '2026-09-27'), ('2026-09-29', '2026-09-28', '2026-09-28'),
        ('2026-09-30', '2026-09-29', '2026-09-29')]
# Erste dailies that are not a plain "R-dated daily, table headed C" read (see research/notes_curves*.md)
_d = lambda daily, how: dict(src_label=f"LSEG end-of-day interbank bid rates in the Erste Bank Polska Codziennik of {daily}" + how,
                             published=f"read from the Erste Codziennik of {daily}" + how, audit_note="Only cut-off-day levels are used; bid side (~1-2bp below mid); 7Y not available." + how)
AUG31 = json.load(open(REPO / 'data/snapshots/_inputs/2026-08/research/curves_pap_2.json'))['2026-08-31']['irs']
ERSTE = {
 '2026-09-01': dict(pillars=AUG31, header="28.08.2026 (carried)",
                    **_d('1 Sep 2026', " (its PL IRS table repeats the 28 Aug levels: 31 Aug was a UK bank holiday and the LSEG PL IRS feed was not updated, while bonds rose 8-10bp; no clean 31 Aug levels exist, so the 28 Aug close is carried and ASW are measured against it; FRA, CDS and spread are 31 Aug reads)")),
 '2026-09-11': _d('14 Sep 2026', " (the 11 Sep issue reprinted the 9 Sep rate tables under a 10.09 header: 10 Sep levels = the 14 Sep issue's 11.09 levels minus its change column, +-1bp; CDS and the 10Y spread not quoted)"),
 '2026-09-25': _d('28 Sep 2026', " (the 25 Sep issue, uploaded the evening before, reprinted the 23.09 tables and no issue carries a table headed 24.09: 24 Sep levels = the 28 Sep issue's 25.09 levels minus its change column, +-1bp; CDS and the 10Y spread not quoted)"),
}
DERIVED_SPREAD = set()
ADD = {'2026-09-29': dict(bonds=[dict(ticker='PS1031', isin='PL0000119426', coupon=4.75, maturity='2031-10-25')],
                         note="PS1031 (4.75%, 25 Oct 2031; first sold 26 Aug 2026, listed 31 Aug) added from the 28 Sep 2026 close, its first BondSpot fixing.")}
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
                st = row.get('stamp'); stamps[f"{name} {ten[:-1]}-letnie"] = st if isinstance(st, str) else (st[0] if st else 'not stamped')
            if not data[name]:
                data.pop(name)
        K = json.load(open(J / f"raw/core_{C.replace('-', '')}.json"))
        u = K['ust'][max(d for d in K['ust'] if d <= C)]
        data['USA'] = {'2Y': [u['2 Yr'], None, None, None, None, None], '5Y': [u['5 Yr'], None, None, None, None, None], '10Y': [u['10 Yr'], None, None, None, None, None]}
        extra = v.get('pap_extra', '')
        pap = dict(date=f"{dmy(C)} closes (PAP/Bloomberg table published {pt['published']}{extra}; US = US Treasury {dmy(C)} curve; live US/Japan quotes excluded)",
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
        pols = sorted((d, x) for d, x in FX['polstr'].items() if x['published_by_convention'] < R)
        pd_, px = pols[-1]
        if len(pols) > 1 and pd_[5:7] != (dt.date.fromisoformat(pd_) + dt.timedelta(days=3)).isoformat()[5:7] and px['polstr'] < pols[-2][1]['polstr'] - 0.25:
            pd_, px = pols[-2]  # month-end liquidity dip: use the prior index date (as at year-end)
        spec = dict(report_date=R, market_cutoff=C, info_cutoff=I, settlement_note="normal T+2",
                    wibor=f['wibor'], polstr=dict(date=pd_, value=px['polstr']), irs=irs, fra=fra, cds5y=cds, pl_bund_10y=spr,
                    euribor=f['euribor'], pribor=f['pribor'], bubor=f['bubor'], fx=f['nbp_fx'],
                    fpc={t: dict(close=x['close'], vol=x['vol'], traded=x['traded'], last_trade_date=x.get('last_trade_date')) for t, x in f['fpc'].items()},
                    pap=pap, pap_close=v['pap_close'])
        if R == '2026-09-01':
            spec['index_portfolios'] = str(REPO / 'data/snapshots/_inputs/2026-08/index_portfolios_2026-08-31.json')
        if R in ADD:
            spec['bonds_static_add'] = ADD[R]
        spec.update(FD.get('_all', {}))
        spec.update(FD.get(R, {}))
        json.dump(spec, open(J / f"specs/{R}.json", 'w'), indent=1, ensure_ascii=False)
        print(R, C, 'polstr', pd_, px['polstr'], 'irs', irs['pillars'], 'fra', fra.get('1x4'), fra.get('9x12'), 'pap rows', len(data))
