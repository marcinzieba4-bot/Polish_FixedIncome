"""Assemble the November 2021 day specs (market part) + the entry seed spec (R 29 Oct 2021) from the agents' outputs:
agent_fix/fixings.json (WIBOR/WIBID, EURIBOR, PRIBOR, BUBOR, NBP, Catalyst), agent_curves1/2/curves.json (Santander Codziennik IRS/FRA/CDS,
PAP/Bloomberg cross-country table, PAP FX/FI close); facts from nov21/facts_days.json (write_facts_nov21.py) merged on top.
2021 specifics: "polstr": null (WIBOR O/N row, no NZ block); Santander Bank Polska daily archived at erste.pl (bid side, no 7Y);
special cases: R 2 Nov (tables headed 01/11: 29 Oct levels derived by the agent from the change columns), R 12 Nov (no Santander issue:
9 Nov close levels from the 10 Nov daily carried, labelled stale), R 25 Nov (24/11 tables reprint 23 Nov: 24 Nov levels derived from the
26 Nov daily's change columns, CDS/spread null). Index change effective 29 Oct (seed: master selection) and 30 Nov (no report in November
has C = 30 Nov, so it is only quoted in text)."""
import json, datetime as dt, pathlib, sys
SP = pathlib.Path('/tmp/claude-0/s/432608683248/scratchpad')
REPO = pathlib.Path('/home/user/Polish_FixedIncome')
J = SP / 'nov21'
FX = json.load(open(SP / 'agent_fix/fixings.json'))['by_date']
CV = {**json.load(open(SP / 'agent_curves1/curves.json')), **json.load(open(SP / 'agent_curves2/curves.json'))}
FD = json.load(open(J / 'facts_days.json')) if (J / 'facts_days.json').exists() else {}
PLN = dict(PL='Polska', HU='Węgry', CZ='Czechy', TR='Turcja', IE='Irlandia', IT='Włochy', PT='Portugalia', ES='Hiszpania', DE='Niemcy', FR='Francja', UK='Wielka Brytania')
def dmy(d):
    d = dt.date.fromisoformat(d); return f"{d.day} {d:%b %Y}"
DAYS = [('2021-10-29', '2021-10-28', '2021-10-28'),
        ('2021-11-02', '2021-10-29', '2021-11-01'), ('2021-11-03', '2021-11-02', '2021-11-02'), ('2021-11-04', '2021-11-03', '2021-11-03'),
        ('2021-11-05', '2021-11-04', '2021-11-04'), ('2021-11-08', '2021-11-05', '2021-11-07'), ('2021-11-09', '2021-11-08', '2021-11-08'),
        ('2021-11-10', '2021-11-09', '2021-11-09'), ('2021-11-12', '2021-11-10', '2021-11-11'), ('2021-11-15', '2021-11-12', '2021-11-14'),
        ('2021-11-16', '2021-11-15', '2021-11-15'), ('2021-11-17', '2021-11-16', '2021-11-16'), ('2021-11-18', '2021-11-17', '2021-11-17'),
        ('2021-11-19', '2021-11-18', '2021-11-18'), ('2021-11-22', '2021-11-19', '2021-11-21'), ('2021-11-23', '2021-11-22', '2021-11-22'),
        ('2021-11-24', '2021-11-23', '2021-11-23'), ('2021-11-25', '2021-11-24', '2021-11-24'), ('2021-11-26', '2021-11-25', '2021-11-25'),
        ('2021-11-29', '2021-11-26', '2021-11-28'), ('2021-11-30', '2021-11-29', '2021-11-29')]
SANT = "LSEG/Refinitiv end-of-day interbank bid rates in the Santander Bank Polska daily (Codziennik) of {d}, archived at erste.pl"
SIDE = "Bid side (Santander footnote: interbank buy rates at the end of the day), so roughly 1-2bp below mid."
_s = lambda daily, how, src_daily=None: dict(src_label=SANT.format(d=src_daily or daily) + how, published=f"read from the Santander Codziennik of {src_daily or daily}" + how,
                                             audit_note="Bid side (~1-2bp below mid); 7Y not published." + how)
SPECIAL = {
 '2021-11-02': dict(header="01.11.2021 (29 Oct levels)", **_s('2 Nov 2021', " (tables headed 01.11.2021, All Saints' Day: the levels are 1 Nov offshore quotes, so the 29 Oct closes are rebuilt as level minus change column, +-1bp; CDS, the 10Y Bund spread and the EUR/PLN close are not used)")),
 '2021-11-12': dict(header="09.11.2021 (STALE: 9 Nov levels)", **_s('12 Nov 2021', " (no Santander issue on 12 Nov, the morning after the 11 Nov holiday: the 9 Nov closes from the 10 Nov daily, the last table published before the report, are carried; 10 Nov levels are not available point-in-time; CDS, spread and EUR/PLN close not used)", src_daily='10 Nov 2021')),
 '2021-11-25': dict(header="24.11.2021 (24 Nov levels derived)", **_s('25 Nov 2021', " (the 25 Nov issue reprints the 23 Nov rate tables under a 24/11 header: 24 Nov levels rebuilt from the 26 Nov daily's change columns, +-1bp, a later page read only for C-dated values; CDS and the 10Y Bund spread not used)")),
}
CURVE_FROM = {'2021-11-12': '2021-11-10'}  # carry the 9 Nov close levels (Santander daily of 10 Nov)

def spec_for(R, C, I):
    v = CV[R]; f = FX[C]
    cv = CV[CURVE_FROM.get(R, R)]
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
                d1 = (row.get('d1') or {}).get('y' + ten[:-1]) if isinstance(row.get('d1'), dict) else None
                arr = [d1, None] + arr[2:]
            data[name][ten] = arr
        if not data[name]:
            data.pop(name)
    K = json.load(open(SP / f"raw/core_{C.replace('-', '')}.json"))
    ud = max(d for d in K['ust'] if d <= C); u = K['ust'][ud]
    data['USA'] = {'2Y': [u['2 Yr'], None, None, None, None, None], '5Y': [u['5 Yr'], None, None, None, None, None], '10Y': [u['10 Yr'], None, None, None, None, None]}
    pap = dict(date=f"{dmy(C)} closes (PAP/Bloomberg table published {pt['published']}; US = US Treasury {dmy(ud)} curve{'' if ud == C else ' (no Treasury session on ' + dmy(C) + ')'}; live US/Japan quotes excluded)",
               source="PAP/Bloomberg 'Rentowności obligacji wybranych państw' table on strefainwestorow.pl (morning of the report); US from the US Treasury curve",
               audit_note="Only closes dated the cut-off day; rows printed live on the report morning are excluded; stale holiday rows are kept as printed and flagged in the research notes.",
               cols=["close", "1D", "5D", "1M", "3M", "12M"], url=pt['url'], data=data, published=pt['published'])
    hdr = dt.date.fromisoformat(C).strftime('%d.%m.%Y')
    irs = dict(pillars=cv['irs'], header=hdr, src_label=SANT.format(d=dmy(R)), published=f"read from the Santander Codziennik of {dmy(R)} (table headed {hdr})",
               short='LSEG bid via the Santander daily', missing_note='7Y not published.', side_note=SIDE,
               audit_note='Only the cut-off-day levels are used; bid side (~1-2bp below mid); 7Y not published.')
    irs.update(SPECIAL.get(R, {}))
    stale = R in SPECIAL
    w = dict(f['wibor']); w['source_label'] = "GPW Benchmark WIBOR/WIBID reference rates (2021 annual table), cross-checked with the Santander daily"
    spec = dict(report_date=R, market_cutoff=C, info_cutoff=I, settlement_note="normal T+2",
                wibor=w, polstr=None, irs=irs, fra=cv['fra'], cds5y=None if stale else v.get('cds5y'), pl_bund_10y=None if stale else v.get('pl_bund_10y'),
                euribor=f['euribor'], pribor=f['pribor'], bubor=f['bubor'], fx=f['nbp_fx'],
                fpc={t: dict(close=x['close'], vol=x['vol'], traded=x['traded'], last_trade_date=x.get('last_trade_date') or C) for t, x in f['fpc'].items()},
                pap=pap, pap_close=v['pap_close'])
    if R == '2021-11-02':  # TBSP periodic change effective 29 Oct (communique 27 Oct, holdings 27 Oct)
        spec['index_portfolios'] = str(REPO / 'data/snapshots/_inputs/2021-master/index_portfolios_2021-10-29.json')
    spec.update(FD.get('_all', {}))
    spec.update(FD.get(R, {}))
    if R in CURVE_FROM:  # stale carry: the audit rows must show the real as-of of the levels
        st = dict(as_of="9 Nov 2021 close (STALE: no Santander issue on 12 Nov; 10 Nov levels not available point-in-time)")
        spec.setdefault('audit_updates', {}).update({'PLN IRS curve': st, 'FRA strip': st})
    return spec

if __name__ == '__main__':
    (J / 'specs').mkdir(parents=True, exist_ok=True)
    for R, C, I in DAYS:
        spec = spec_for(R, C, I)
        if R == '2021-10-29':
            continue  # the seed spec is assembled by write_seed_nov21.py
        json.dump(spec, open(J / f"specs/{R}.json", 'w'), indent=1, ensure_ascii=False)
        print(R, C, 'irs', spec['irs']['pillars'], 'fra', spec['fra'].get('1x4'), spec['fra'].get('9x12'), 'pap rows', len(spec['pap']['data']), 'facts' if R in FD else 'NO FACTS')
