import json, datetime as dt, calendar
M = '/home/user/Polish_FixedIncome/data/snapshots/_inputs/2022-master/'
F = json.load(open(M + 'bondspot_fixing_full_2020-08-24_2022-06-30.json'))
ser = json.load(open('mof_series.json'))
S = sorted(F); END = '2022-06-30'
info = {}
for d in S:
    for r in F[d]:
        e = info.setdefault(r['ticker'], dict(isin=r['isin'], first=d, last=d, n=0))
        e['last'] = d; e['n'] += 1
MES = []
y, m = 2020, 8
while (y, m) <= (2022, 6):
    MES.append(f'{y}-{m:02d}-{calendar.monthrange(y, m)[1]:02d}'); m += 1
    if m == 13: y, m = y + 1, 1
SRC = 'MoF wholesale bond database Obligacje_Hurtowe.xlsm (Kupon column; issue terms), gov.pl/web/finanse/bony-i-obligacje-hurtowe1'
def cpn(c): return round(c * 100, 4) if isinstance(c, (int, float)) else c
fixed, flo = [], []
for t, e in sorted(info.items(), key=lambda kv: (ser.get(kv[0], {}).get('maturity') or '', kv[0])):
    m = ser[t]
    first_sale = min((o[0] for o in m['ops'] if o[1] == 'S'), default=None)
    rec = dict(ticker=t, isin=e['isin'], coupon=cpn(m['coupon']), maturity=m['maturity'], first_sale=first_sale,
               first_fixing=(None if e['first'] == S[0] else e['first']), last_fixing=e['last'], n_fixings=e['n'],
               coupon_source=SRC, outstanding_mln={})
    for me in MES:
        if m['maturity'] > me and first_sale and first_sale <= me:
            rec['outstanding_mln'][me] = round(sum((o[3] or 0) for o in m['ops'] if o[0] <= me), 3)
    if e['first'] == S[0]: rec['on_fixing_from_start'] = True
    else: rec['note'] = f"first BondSpot fixing {e['first']} (first wholesale sale {first_sale}); add to bonds_static from the report whose C >= {e['first']}"
    if e['last'] < END:
        rec['note'] = (rec.get('note', '') + ' ' if rec.get('note') else '') + f"last BondSpot fixing {e['last']} (maturity {m['maturity']}); drop from the report whose C > {e['last']}"
    (fixed if t[:2] in ('OK', 'PS', 'DS', 'WS') else flo).append(rec)
sold = []
for t, m in sorted(ser.items(), key=lambda kv: (kv[1]['maturity'] or '', kv[0])):
    if t in info or not m['maturity'] or m['maturity'] <= END: continue
    fs = min((o[0] for o in m['ops'] if o[1] == 'S'), default=None)
    if not fs or fs > END: continue
    if t[:2] not in ('OK', 'PS', 'DS', 'WS', 'WZ', 'IZ'): continue
    sold.append(dict(ticker=t, isin=m['isin'], coupon=cpn(m['coupon']), maturity=m['maturity'], first_sale=fs,
                     outstanding_mln={me: round(sum((o[3] or 0) for o in m['ops'] if o[0] <= me), 3) for me in MES if fs <= me},
                     note=f"sold/switched into by the MoF (first wholesale sale {fs}) but not on the BondSpot fixing on any session 24 Aug 2020 - 30 Jun 2022 (fixing archive scan); not in bonds_static for H1 2022 reports"))
out = dict(_source="Universe = every bond on the Treasury BondSpot Poland fixing (https://www.bondspot.pl/fixing_obligacji?date=YYYYMMDD) on any session 24 Aug 2020 - 30 Jun 2022 (%d sessions; historical archive fetched retrospectively on 10 Dec 2026 and read only for the dated fixing lists; 2020-2021 sessions identical to the 2021 master). Coupons, maturities, first wholesale sale dates and outstanding amounts from the MoF wholesale bond database Obligacje_Hurtowe.xlsm (sheet Operacje; https://www.gov.pl/web/finanse/bony-i-obligacje-hurtowe1, downloaded 10 Dec 2026). outstanding_mln = cumulative sales minus buybacks/switch-backs by TRADE date up to each month-end (PLN m; includes non-auction transfers 'OB'; the database is a later compilation: month-end values are facts as of that date, but a report may use only month-ends <= its C, and MoF published the outstanding figures with a lag). first_fixing = first BondSpot fixing date (null when the bond was on the fixing on 24 Aug 2020, on_fixing_from_start=true). A bond enters bonds_static for report R when first_fixing <= C(R) and leaves after last_fixing (redemption: drop from the report whose C > last_fixing)." % len(S),
           bonds=fixed, floaters_linkers_on_fixing=flo, sold_not_on_fixing=sold)
json.dump(out, open(M + 'bonds_master.json', 'w'), indent=1, ensure_ascii=False)
for b in fixed + flo: print(b['ticker'], b['coupon'], b['maturity'], b['first_sale'], b['first_fixing'], b['last_fixing'], b['n_fixings'])
print('--- sold not fixed'); [print(b['ticker'], b['first_sale'], b['maturity']) for b in sold]
