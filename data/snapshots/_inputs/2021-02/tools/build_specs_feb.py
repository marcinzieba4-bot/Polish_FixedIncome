"""Assemble the February 2021 day specs (+ the 29 Jan 2021 entry seed spec) from the research files.
Market part: research/fixings.json (WIBOR incl. O/N-T/N-S/W, WIBID, EURIBOR, PRIBOR, BUBOR, NBP table A, Catalyst FPC/PFR closes) and
research/curves_pap_1/2.json (Santander Bank Polska Codziennik archived at erste.pl: IRS/FRA/PL-Bund; PAP/Bloomberg cross-country table;
PAP FX/FI close). Facts part: SP/feb/facts_days.json written by write_facts_feb.py (merged on top, per R, and '_all').
Rules as in build_specs_nov.py (2026); 2021 specifics: polstr null; CDS 5Y null (the Santander cell prints 50 with zero change on every
day from 4 Jan to 1 Mar 2021: not a C-dated quote); IRS/FRA labelled Refinitiv/Datastream bid in the Santander daily.
python build_specs_feb.py  -> SP/feb/specs/R.json and SP/feb/seed_spec_2021-01-29.json (needs SP/agent_feb_base/base.json)."""
import json, datetime as dt, pathlib, copy
SP = pathlib.Path('/tmp/claude-0/s/889148265314/scratchpad')
REPO = pathlib.Path('/home/user/Polish_FixedIncome')
RES = REPO / 'data/snapshots/_inputs/2021-02/research'
FX = json.load(open(RES / 'fixings.json'))['by_date']
CV = {**json.load(open(RES / 'curves_pap_1.json')), **json.load(open(RES / 'curves_pap_2.json'))}
J = SP / 'feb'
FD = json.load(open(J / 'facts_days.json')) if (J / 'facts_days.json').exists() else {}
MASTER = 'data/snapshots/_inputs/2021-master'
PLN = dict(PL='Polska', HU='Węgry', CZ='Czechy', TR='Turcja', IE='Irlandia', IT='Włochy', PT='Portugalia', ES='Hiszpania', DE='Niemcy', FR='Francja', UK='Wielka Brytania')
CAL = json.load(open(REPO / MASTER / 'calendar_2021.json'))['reports']


def dmy(d):
    d = dt.date.fromisoformat(d); return f"{d.day} {d:%b %Y}"


ROWS = {r['R']: r for r in CAL} if isinstance(CAL, list) else CAL
DAYS = [(R, x['C'], x['I'][:10]) for R, x in sorted(ROWS.items()) if '2021-01-29' <= R <= '2021-02-26'] if isinstance(CAL, dict) else \
       [(r['R'], r['C'], r['I'][:10]) for r in CAL if '2021-01-29' <= r['R'] <= '2021-02-26']
SETTLE = {'2021-01-29': 'normal T+2'}


def market(R, C, I):
    v = CV[R]; f = FX[C]
    assert v['C'] == C, (R, v['C'], C)
    pt = v['pap_table']
    data, stamps, notes = {}, {}, []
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
            stamps[f"{name} {ten[:-1]}-letnie"] = 'not stamped (2021 edition has no stamp column)'
        if not data[name]:
            data.pop(name)
    K = json.load(open(SP / f"raw/core_{C.replace('-', '')}.json"))
    ud = max(d for d in K['ust'] if d <= C); u = K['ust'][ud]
    data['USA'] = {'2Y': [u['2 Yr'], None, None, None, None, None], '5Y': [u['5 Yr'], None, None, None, None, None], '10Y': [u['10 Yr'], None, None, None, None, None]}
    pap = dict(date=f"{dmy(C)} closes (PAP/Bloomberg table published {pt['published']}; US = US Treasury {dmy(ud)} curve{'' if ud == C else ' (no Treasury session on ' + dmy(C) + ')'}; live US/Japan quotes excluded)",
               source="PAP Biznes/Bloomberg 'Rentowności obligacji wybranych państw' (strefainwestorow.pl) of the report morning; US from the US Treasury curve",
               audit_note="Only closes dated " + dmy(C) + " (current column = the C close; the 2021 table has no time stamps); Turkey rows irregular in Feb 2021 (not displayed).",
               cols=["close", "1D", "5D", "1M", "3M", "12M"], url=pt['url'], data=data, row_stamps=stamps, published=pt['published'])
    hdr = dt.date.fromisoformat(C).strftime('%d.%m.%Y')
    lab = f"Refinitiv/Datastream end-of-day interbank bid rates in the Santander Bank Polska daily (Codziennik) of {dmy(R)}, archived at erste.pl"
    irs = dict(pillars=v['irs'], header=hdr, src_label=lab,
               published=f"read from the Santander Bank Polska Codziennik of {dmy(R)} (table headed {hdr}; archived at erste.pl)", short='bid via the Santander daily',
               missing_note='7Y not available.',
               audit_note='Only the cut-off-day levels are used; bid side (~1-2bp below mid); 7Y not available; the CDS cell is stale in Feb 2021 (50, unchanged) and is not used.')
    w = copy.deepcopy(f['wibor'])
    fpc = {}
    for t, x in f['fpc'].items():
        if not x.get('last_trade_date'):  # never traded on Catalyst (PFR0925): no price, listed unpriced from the master
            continue
        fpc[t] = dict(close=x['close'], vol=x['vol'], traded=x['traded'], last_trade_date=x.get('last_trade_date'))
    spec = dict(report_date=R, market_cutoff=C, info_cutoff=I, settlement_note=SETTLE.get(R, 'normal T+2'),
                wibor=w, polstr=None, irs=irs, fra=v['fra'], cds5y=None, pl_bund_10y=v['pl_bund_10y'],
                euribor=f['euribor'], pribor=f['pribor'], bubor=f['bubor'], fx=f['nbp_fx'], fpc=fpc, pap=pap, pap_close=v['pap_close'])
    return spec


if __name__ == '__main__':
    (J / 'specs').mkdir(parents=True, exist_ok=True)
    for R, C, I in DAYS:
        spec = market(R, C, I)
        if R == '2021-02-01':  # GPWB periodic change effective after the 29 Jan session (communique 27 Jan 18:47)
            spec['index_portfolios'] = str(REPO / MASTER / 'index_portfolios_2021-01-29.json')
        if R == '2021-02-23':  # OK0423: first BondSpot fixing 22 Feb 2021 (first wholesale sale 23 Jul 2020)
            spec['bonds_static_add'] = {"bonds": [{"ticker": "OK0423", "isin": "PL0000112900", "coupon": 0.0, "maturity": "2023-04-25"}],
                                        "note": "OK0423 (zero coupon, 25 Apr 2023; first sold 23 Jul 2020) added from the 22 Feb 2021 close, its first BondSpot fixing."}
        spec.update(FD.get('_all', {}))
        spec.update(FD.get(R, {}))
        if R == '2021-01-29':
            base = json.load(open(J / 'seed_base.json'))
            spec.update(info_cutoff_time='2021-01-28 23:59', master=MASTER, raw='data/snapshots/_inputs/2021-02/seed/raw', base=base)
            json.dump(spec, open(J / f"seed_spec_{R}.json", 'w'), indent=1, ensure_ascii=False)
        else:
            json.dump(spec, open(J / f"specs/{R}.json", 'w'), indent=1, ensure_ascii=False)
        print(R, C, I, 'irs', spec['irs']['pillars'], 'fra', spec['fra']['1x4'], spec['fra']['9x12'], 'pap rows', len(spec['pap']['data']))
