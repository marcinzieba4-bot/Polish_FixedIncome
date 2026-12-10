import datetime as dt, json, sys, time, pathlib, requests, concurrent.futures as cf
from bs4 import BeautifulSoup
out = pathlib.Path(sys.argv[1]); out.mkdir(exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0"}
def num(s):
    s=(s or '').replace('\xa0','').replace(' ','').replace(',','.')
    try: return float(s)
    except: return None
def one(d):
    f = out / f"{d}.json"
    if f.exists(): return
    r=None
    for k in range(5):
        try:
            r = requests.get(f"https://www.bondspot.pl/fixing_obligacji?date={d:%Y%m%d}&month={d.month}&year={d.year}", headers=UA, timeout=20); r.raise_for_status(); break
        except Exception as e:
            r=None; time.sleep(3*(k+1))
    if r is None: print('FAIL',d,flush=True); return
    s = BeautifulSoup(r.text, 'lxml'); tabs = s.find_all('table')
    lvl=None; rows=[]
    for tr in tabs[0].find_all('tr'):
        c=[x.get_text(' ',strip=True) for x in tr.find_all(['td','th'])]
        if c and c[0]=='Wartość:' and len(c)>1: lvl=num(c[1])
    if len(tabs)>2:
        for tr in tabs[2].find_all('tr')[1:]:
            c=[x.get_text(' ',strip=True) for x in tr.find_all(['td','th'])]
            if len(c)>=9: rows.append(dict(ticker=c[1],isin=c[2],bid=num(c[3]),ask=num(c[4]),bid_yld=num(c[5]),ask_yld=num(c[6]),fix_price=num(c[7]),fix_yld=num(c[8])))
    f.write_text(json.dumps(dict(date=str(d), tbsp=lvl, fixing=rows)))
ds=[]; d=dt.date.fromisoformat(sys.argv[2])
while d<=dt.date.fromisoformat(sys.argv[3]):
    if d.weekday()<5: ds.append(d)
    d+=dt.timedelta(days=1)
with cf.ThreadPoolExecutor(4) as ex: list(ex.map(one, ds))
print('done',flush=True)
