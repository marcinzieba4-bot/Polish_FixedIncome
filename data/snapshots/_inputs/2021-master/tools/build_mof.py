import json, collections, sys
rows = json.load(open(sys.argv[1]))
agg = collections.OrderedDict()
for d in sorted(rows, key=lambda r: r['#ID']):
    k = (d['DataTransakcji'][:10], d['DataRozliczenia'][:10], d['TypTransakcji'], d['TypOperacji'])
    agg.setdefault(k, []).append(d)
def f(x):
    return None if x in (None, '') else x
out = []
for (date, settle, typ, op), v in agg.items():
    lines = []
    for x in v:
        price = f(x['CenaŚr']) if f(x['CenaŚr']) is not None else f(x['CenaMinLubZamiany'])
        if typ == 'O':
            price = None
        ln = dict(series=x['Seria'], sold=x['SprzedażLubOdkupŁącznie'], demand=f(x['PopytŁączny']),
                  avg_yld=(round(x['RentŚr'] * 100, 4) if f(x['RentŚr']) is not None else None), price=price)
        if typ == 'O' and f(x['CenaMinLubZamiany']) is not None:
            ln['switch_price'] = x['CenaMinLubZamiany']
        if f(x['PodażMax']) is not None or f(x['PodażMin']) is not None:
            ln['offer_min'] = f(x['PodażMin']); ln['offer_max'] = f(x['PodażMax'])
        ln['isin'] = x['KodISIN']; ln['maturity'] = x['DataWykupu'][:10] if x['DataWykupu'] else None
        ln['coupon'] = (x['Kupon'] * 100 if isinstance(x['Kupon'], (int, float)) else x['Kupon'])
        lines.append(ln)
    out.append(dict(date=date, settle=settle, type=typ, op=op, lines=lines, published=None))
json.dump(out, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False)
print(len(out), collections.Counter((o['type'], o['op']) for o in out))
