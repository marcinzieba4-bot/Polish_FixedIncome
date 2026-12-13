import sys, json, csv, datetime as dt
sys.path.insert(0, '/tmp/claude-0/s/487561997053/scratchpad/pylib')
import xlrd
SP = '/tmp/claude-0/s/487561997053/scratchpad/'
CS = ['2021-09-29','2021-09-30','2021-10-01','2021-10-04','2021-10-05','2021-10-06','2021-10-07','2021-10-08','2021-10-11','2021-10-12','2021-10-13','2021-10-14','2021-10-15','2021-10-18','2021-10-19','2021-10-20','2021-10-21','2021-10-22','2021-10-25','2021-10-26','2021-10-27','2021-10-28']
eur = {}
for t, k in (('M01','1m'),('M03','3m'),('M06','6m'),('M12','12m')):
    for row in csv.reader(open(SP+f'dl/mm/eur_{t}.csv', encoding='utf-8-sig'), delimiter=';'):
        if row and len(row[0]) == 10 and row[0][4] == '-' and row[1] not in ('', '.'):
            eur.setdefault(row[0], {})[k] = float(row[1].replace(',', '.'))
pri = {}
for line in open(SP+'dl/mm/pribor.txt', encoding='utf-8'):
    p = line.strip().split('|')
    try: d = dt.datetime.strptime(p[0], '%d %b %Y').date().isoformat()
    except Exception: continue
    pri[d] = {'3m': float(p[12]), '6m': float(p[14]), '1y': float(p[18])}
wb = xlrd.open_workbook(SP+'dl/mm/bubor2.xls')
sh = wb.sheet_by_name('2021')
hdr = [str(sh.cell_value(r, c)) for r in range(0, 4) for c in range(sh.ncols)]
bub = {}
for r in range(sh.nrows):
    v = sh.cell_value(r, 0)
    if isinstance(v, float) and v > 40000:
        d = xlrd.xldate_as_datetime(v, wb.datemode).date().isoformat()
        try: bub[d] = {'3m': float(sh.cell_value(r, 6)), '6m': float(sh.cell_value(r, 9)), '12m': float(sh.cell_value(r, 15))}
        except Exception: pass
print('bubor header', [str(sh.cell_value(r, c)) for r in range(3) for c in (0, 6, 9, 15)])
nbp = {t['effectiveDate']: t for t in json.load(open(SP+'dl/mm/nbp.json'))}
out = {}
for C in CS:
    b = max(d for d in bub if d <= C)
    t = nbp[C]; r = {x['code']: x['mid'] for x in t['rates']}
    out[C] = dict(euribor={**eur[C], 'src': 'https://api.statistiken.bundesbank.de/rest/data/BBIG1/D.D0.EUR.MMKT.EURIBOR.{M01,M03,M06,M12}.BID._Z?format=csv (fetched 2026-12-08)'},
                  pribor={**pri[C], 'src': 'https://www.cnb.cz/en/financial-markets/money-market/pribor/fixing-of-interest-rates-on-interbank-deposits-pribor/year.txt?year=2021'} if C in pri else None,
                  bubor={'date': b, **bub[b], 'src': 'https://www.mnb.hu/letoltes/bubor2.xls (sheet 2021)'},
                  fx={'eur': r['EUR'], 'usd': r['USD'], 'chf': r['CHF'], 'table': t['no'], 'src': 'https://api.nbp.pl/api/exchangerates/tables/A/2021-09-20/2021-11-05/'})
    print(C, out[C]['euribor'].get('3m'), out[C]['pribor'] and out[C]['pribor']['3m'], b, out[C]['bubor']['3m'], r['EUR'], t['no'])
json.dump(out, open(SP+'mm_by_C.json', 'w'), indent=1)
