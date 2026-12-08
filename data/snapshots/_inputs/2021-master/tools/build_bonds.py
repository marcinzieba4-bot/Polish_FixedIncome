import json, glob, datetime as dt, sys
days = {}
for f in sorted(glob.glob('dl/bondspot/*.json')):
    d = json.load(open(f))
    if d['fixing']: days[d['date']] = d
ser = json.load(open('mof_series.json'))
S = sorted(days)
info = {}
for d in S:
    for r in days[d]['fixing']:
        e = info.setdefault(r['ticker'], dict(isin=r['isin'], first=d, last=d, n=0))
        e['last'] = d; e['n'] += 1
def outstanding(s, asof):
    return round(sum(o[3] or 0 for o in ser[s]['ops'] if o[0] <= asof and o[2] != 'ZG' or (o[0] <= asof and o[2] == 'ZG')), 3)
bonds, others = [], []
for t, e in sorted(info.items(), key=lambda kv: (ser.get(kv[0], {}).get('maturity') or '', kv[0])):
    m = ser.get(t)
    first_sale = min((o[0] for o in m['ops'] if o[1] == 'S'), default=None) if m else None
    cpn = m['coupon'] if m else None
    rec = dict(ticker=t, isin=e['isin'], coupon=(round(cpn * 100, 4) if isinstance(cpn, (int, float)) else cpn),
               maturity=m['maturity'] if m else None, first_sale=first_sale, first_fixing=e['first'],
               last_fixing=e['last'], n_fixings=e['n'],
               coupon_source='MoF wholesale bond database Obligacje_Hurtowe.xlsm (Kupon column; issue terms), gov.pl/web/finanse/bony-i-obligacje-hurtowe1',
               outstanding_mln={})
    for me in ['2020-08-31','2020-09-30','2020-10-31','2020-11-30','2020-12-31'] + [f'2021-{i:02d}-{[31,28,31,30,31,30,31,31,30,31,30,31][i-1]}' for i in range(1,13)]:
        if m and rec['maturity'] and rec['maturity'] > me:
            # settlement-based outstanding would need DataRozliczenia; trade-date based here
            rec['outstanding_mln'][me] = round(sum((o[3] or 0) for o in m['ops'] if o[0] <= me), 3)
    if e['first'] > '2020-08-24':
        rec['note'] = f"first BondSpot fixing {e['first']} (first wholesale sale {first_sale}); add to bonds_static from the report whose C >= {e['first']}"
    (bonds if t[:2] in ('OK', 'PS', 'DS', 'WS') else others).append(rec)
json.dump(dict(bonds=bonds, others=others, sessions=S, tbsp={d: days[d]['tbsp'] for d in S}), open('bonds_tmp.json', 'w'), indent=1)
for b in bonds + others: print(b['ticker'], b['isin'], b['coupon'], b['maturity'], b['first_sale'], b['first_fixing'], b['last_fixing'], b['n_fixings'])
print(len(S), S[0], S[-1])
