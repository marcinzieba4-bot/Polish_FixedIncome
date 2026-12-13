import json, csv, re, datetime as dt
import pandas as pd
SP='/tmp/claude-0/s/601113116367/scratchpad'
DAYS=[('2021-07-30','2021-07-29','2021-07-29'),('2021-08-02','2021-07-30','2021-08-01'),('2021-08-03','2021-08-02','2021-08-02'),('2021-08-04','2021-08-03','2021-08-03'),('2021-08-05','2021-08-04','2021-08-04'),('2021-08-06','2021-08-05','2021-08-05'),('2021-08-09','2021-08-06','2021-08-08'),('2021-08-10','2021-08-09','2021-08-09'),('2021-08-11','2021-08-10','2021-08-10'),('2021-08-12','2021-08-11','2021-08-11'),('2021-08-13','2021-08-12','2021-08-12'),('2021-08-16','2021-08-13','2021-08-15'),('2021-08-17','2021-08-16','2021-08-16'),('2021-08-18','2021-08-17','2021-08-17'),('2021-08-19','2021-08-18','2021-08-18'),('2021-08-20','2021-08-19','2021-08-19'),('2021-08-23','2021-08-20','2021-08-22'),('2021-08-24','2021-08-23','2021-08-23'),('2021-08-25','2021-08-24','2021-08-24'),('2021-08-26','2021-08-25','2021-08-25'),('2021-08-27','2021-08-26','2021-08-26'),('2021-08-30','2021-08-27','2021-08-29'),('2021-08-31','2021-08-30','2021-08-30')]
S=json.load(open(SP+'/aug/santander.json'))
eur={}
for t,k in (('M01','1m'),('M03','3m'),('M06','6m'),('M12','12m')):
    for line in open(f'{SP}/dl/mm/eur_{t}.csv',encoding='utf-8',errors='ignore'):
        m=re.match(r'(\d{4}-\d\d-\d\d);(-?\d+,\d+)',line)
        if m: eur.setdefault(m.group(1),{})[k]=float(m.group(2).replace(',','.'))
pri={}
for line in open(SP+'/dl/mm/pribor2021.txt'):
    p=line.strip().split('|')
    try: d=dt.datetime.strptime(p[0],'%d %b %Y').date().isoformat()
    except Exception: continue
    v=[x for x in p[1:]]
    # columns: pairs PRIBID,PRIBOR for 1d,1w,2w,1m,2m,3m,6m,9m,1y
    def g(i):
        x=v[2*i+1]; return float(x) if x else None
    pri[d]={'3m':g(5),'6m':g(6),'1y':g(8)}
x=pd.read_excel(SP+'/dl/mm/bubor2.xls',sheet_name='2021',header=None)
bub={}
for _,r in x.iloc[2:].iterrows():
    try: d=pd.Timestamp(r[0]).date().isoformat()
    except Exception: continue
    bub[d]={'3m':float(r[6]),'6m':float(r[9]),'12m':float(r[15])}
A=json.load(open(SP+'/dl/mm/nbpA.json'))
nbp={t['effectiveDate']:t for t in A}
out={}
for R,C,I in DAYS:
    s=S[R]; assert s['header_rates'].replace('/','.')==dt.date.fromisoformat(C).strftime('%d.%m.%Y'),(R,s['header_rates'])
    w=s['wibor']
    wib=dict(on=w['O/N'],tn=w['T/N'],sw=w['SW'],**{'2w':w.get('2W')},**{'1m':w['1M'],'3m':w['3M'],'6m':w['6M'],'1y':w['1Y']},
             wibid=dict(on=None,tn=None,sw=None,**{'1m':None,'3m':None,'6m':None}),
             src=f"Santander Bank Polska daily (Codziennik) of {dt.date.fromisoformat(R).day} {dt.date.fromisoformat(R):%b %Y}, archived at erste.pl: table 'Stawki WIBOR' headed {s['header_rates']} ({s['file']})",
             src_row_date=C, src_fetched='2026-12-08', note='GPW Benchmark history not reachable (blocked); WIBID not printed in the daily (null)')
    bd=max(d for d in bub if d<=C)
    nd=max(d for d in nbp if d<=C); t=nbp[nd]; rt={r['code']:r['mid'] for r in t['rates']}
    ed=max(d for d in eur if d<=C)
    pd_=max(d for d in pri if d<=C)
    out[C]=dict(R=R,I=I,wibor=wib,
        euribor=dict(**eur[ed],src='https://api.statistiken.bundesbank.de/rest/data/BBIG1/D.D0.EUR.MMKT.EURIBOR.{M01,M03,M06,M12}.BID._Z?format=csv (fetched 2026-12-08)'+('' if ed==C else f' (row {ed})')),
        pribor=dict(**pri[pd_],src='https://www.cnb.cz/en/financial-markets/money-market/pribor/fixing-of-interest-rates-on-interbank-deposits-pribor/year.txt?year=2021'+('' if pd_==C else f' (row {pd_}: no fixing on {C})')),
        bubor=dict(date=bd,**bub[bd],src='https://www.mnb.hu/letoltes/bubor2.xls (sheet 2021)'),
        nbp_fx=dict(eur=rt['EUR'],usd=rt['USD'],chf=rt['CHF'],table=t['no'],src='https://api.nbp.pl/api/exchangerates/tables/A/2021-07-20/2021-09-03/'+('' if nd==C else f' (table of {nd})')),
        sant=dict(irs={k:s['irs'][k] for k in ('1','2','3','4','5','8','10')},irs_chg={k:s['irs']['chg'+k] for k in ('1','2','3','4','5','8','10')},
                  fra=s['fra'],cds5y=s['cds5y'],pl_bund_10y=s['pl_bund_10y'],eur_irs=s['eur_irs'],usd_irs=s['usd_irs'],bonds=s['bonds'],fx_prev=s['fx_prev'],header=s['header_rates'],file=s['file']))
    print(C,R,wib['on'],wib['3m'],out[C]['euribor']['3m'],pri[pd_]['3m'],pd_,bd,bub[bd]['3m'],t['no'],rt['EUR'])
json.dump(out,open(SP+'/aug/fixings_aug.json','w'),indent=1,ensure_ascii=False)
