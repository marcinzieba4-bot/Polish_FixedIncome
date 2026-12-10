import json, glob, sys
M21 = '/home/user/Polish_FixedIncome/data/snapshots/_inputs/2021-master/'
OUT = '/home/user/Polish_FixedIncome/data/snapshots/_inputs/2022-master/'
DL = sys.argv[1]
days = {}
for f in sorted(glob.glob(DL + '/*.json')):
    d = json.load(open(f))
    if d['fixing']: days[d['date']] = d
tb = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else {}
h = json.load(open(M21 + 'fixing_history_2020-08-24_2021-12-30.json'))
full = json.load(open(M21 + 'bondspot_fixing_full_2020-08-24_2021-12-30.json'))
# consistency check on overlap
for d in ['2021-12-27', '2021-12-28', '2021-12-29', '2021-12-30']:
    a = {r['ticker']: (r['fix_price'], r['fix_yld']) for r in days[d]['fixing']}
    b = {r['ticker']: (r['fix_price'], r['fix_yld']) for r in full[d]}
    assert a == b, d
def hist(d):
    e = {'_tbsp': tb.get(d)}
    for r in days[d]['fixing']: e[r['ticker']] = [r['fix_price'], r['fix_yld']]
    return e
H = {}
for d, v in h.items():
    v = dict(v); v['_tbsp'] = tb.get(d, None); H[d] = v
F = dict(full)
for d in sorted(days):
    if '2021-12-31' <= d <= '2022-06-30':
        H[d] = hist(d); F[d] = days[d]['fixing']
json.dump(H, open(OUT + 'fixing_history_2020-08-24_2022-06-30.json', 'w'), indent=0)
json.dump(F, open(OUT + 'bondspot_fixing_full_2020-08-24_2022-06-30.json', 'w'), separators=(',', ':'))
HH = {d: hist(d) for d in sorted(days) if '2022-07-01' <= d <= '2022-10-14'}
import os; os.makedirs(OUT + 'hindsight', exist_ok=True)
json.dump(HH, open(OUT + 'hindsight/fixing_history_2022-07-01_2022-10-14.json', 'w'), indent=0)
print(len(H), len(F), len(HH), sum(1 for d in H if H[d]['_tbsp'] is None))
