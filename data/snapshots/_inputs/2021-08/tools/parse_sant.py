import re, subprocess, json, sys, glob, os
SP='/tmp/claude-0/s/601113116367/scratchpad'
out={}
for f in sorted(glob.glob(SP+'/dl/santander/2021*.pdf')):
    t=subprocess.run(['pdftotext','-layout','-f','2','-l','2',f,'-'],capture_output=True,text=True).stdout
    d=os.path.basename(f)[:8]; R=f'{d[:4]}-{d[4:6]}-{d[6:]}'
    r={'file':os.path.basename(f)}
    m=re.search(r'Rynek stopy procentowej\s+(\d\d[./]\d\d[./]\d{4})',t); r['header_rates']=m and m.group(1)
    m=re.search(r'Poprzednia sesja na rynku FX\s+(\d\d[./]\d\d[./]\d{4})',t); r['header_fx']=m and m.group(1)
    def num(s): return float(s.replace(',','.'))
    bonds={}
    for m in re.finditer(r'^\s*([A-Z]{2}\d{4}) \((\d+L)\)\s+(-?[\d.]+)\s+(-?\d+)',t,re.M):
        bonds[m.group(2)]=dict(series=m.group(1),y=num(m.group(3)),chg=int(m.group(4)))
    r['bonds']=bonds
    irs={};usd={};eur={}
    for m in re.finditer(r'^\s*(\d+)L\s+(-?[\d.]+)\s+(-?\d+)\s+(-?[\d.]+)\s+(-?\d+)\s+(-?[\d.]+)\s+(-?\d+)',t,re.M):
        k=m.group(1); irs[k]=num(m.group(2)); usd[k]=num(m.group(4)); eur[k]=num(m.group(6))
        irs['chg'+k]=int(m.group(3))
    r['irs']=irs; r['usd_irs']=usd; r['eur_irs']=eur
    w={}
    sec=t[t.find('Stawki WIBOR'):t.find('Stawki FRA')]
    for m in re.finditer(r'^\s*(O/N|T/N|SW|2W|1M|3M|6M|1Y)\s+(-?[\d.]+)\s+(-?\d+)',sec,re.M):
        w[m.group(1)]=num(m.group(2))
    r['wibor']=w
    fra={}
    sec=t[t.find('Stawki FRA'):t.find('Miary ryzyka')]
    for m in re.finditer(r'^\s*(\dx\d+)\s+(-?[\d.]+)\s+(-?\d+)',sec,re.M):
        fra[m.group(1)]=num(m.group(2))
    r['fra']=fra
    m=re.search(r'^\s*Polska\s+(\d+)\s+(-?\d+)\s+(\d+)\s+(-?\d+)',t,re.M)
    r['cds5y']=m and int(m.group(1)); r['pl_bund_10y']=m and int(m.group(3))
    sec=t[t.find('Dzisiejsze otwarcie'):]
    fx={}
    for k in ('EURPLN','USDPLN','CHFPLN'):
        m=re.search(k+r'\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)',t)
        if m: fx[k]=dict(min=num(m.group(1)),max=num(m.group(2)),open=num(m.group(3)),close=num(m.group(4)),fixing=num(m.group(5)))
    r['fx_prev']=fx
    out[R]=r
json.dump(out,open(SP+'/aug/santander.json','w'),indent=1)
for R,r in out.items():
    print(R,r['header_rates'],r['header_fx'],len(r['irs'])//2,r['irs'].get('5'),r['wibor'].get('O/N'),r['wibor'].get('3M'),len(r['fra']),r['fra'].get('9x12'),r['cds5y'],r['pl_bund_10y'],{k:(v['series'],v['y']) for k,v in r['bonds'].items()})
