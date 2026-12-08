import re, sys, json, pathlib
SP = pathlib.Path('/tmp/claude-0/s/487561997053/scratchpad')
rows = [l.rstrip('\n').split('\t') for l in open(SP/'dl/erste_list.tsv', encoding='utf-8')]
num = lambda s: float(s.replace(',', '.'))
D = r'(\d\d[./]\d\d[./]\d{4})'
N = r'(-?\d+[.,]\d+)'
out = {}
for g, i, h, d, t in rows:
    tx = (SP/f'txt/{i}.txt').read_text(encoding='utf-8', errors='replace')
    dd, mm, yy = d.split('-'); R = f'{yy}-{mm}-{dd}'
    stamp = re.search(r'time(\d{14})', h).group(1)
    rec = {'id': i, 'title': t, 'upload': f'{stamp[:4]}-{stamp[4:6]}-{stamp[6:8]} {stamp[8:10]}:{stamp[10:12]}:{stamp[12:14]}'}
    m = re.search(r'Rynek stopy procentowej\s+'+D, tx); rec['header'] = m.group(1) if m else None
    m = re.search(r'Poprzednia sesja na rynku FX\s+'+D, tx); rec['fx_header'] = m.group(1) if m else None
    # bonds
    rec['bonds'] = {}
    for m in re.finditer(r'^([A-Z]{2}\d{4}) \((\d+)L\)\s+'+N+r'\s+(-?\d+)', tx, re.M):
        rec['bonds'][m.group(2)+'Y'] = dict(ticker=m.group(1), y=num(m.group(3)), ch=int(m.group(4)))
    irs, us, ez = {}, {}, {}
    for m in re.finditer(r'^(\d+)L\s+'+N+r'\s+(-?\d+)\s+'+N+r'\s+(-?\d+)\s+'+N+r'\s+(-?\d+)', tx, re.M):
        k = m.group(1); irs[k] = num(m.group(2)); us[k] = num(m.group(4)); ez[k] = num(m.group(6))
        irs[k+'_ch'] = int(m.group(3))
    rec['irs'], rec['usd_irs'], rec['eur_irs'] = irs, us, ez
    w = {}
    sec = tx.split('Stawki WIBOR')[1].split('Stawki FRA')[0] if 'Stawki WIBOR' in tx else ''
    for m in re.finditer(r'^(O/N|T/N|SW|2W|1M|3M|6M|9M|1Y)\s+'+N+r'\s+(-?\d+)', sec, re.M):
        w[m.group(1)] = num(m.group(2)); w[m.group(1)+'_ch'] = int(m.group(3))
    rec['wibor'] = w
    f = {}
    sec = tx.split('Stawki FRA')[1].split('Miary ryzyka')[0] if 'Stawki FRA' in tx else ''
    for m in re.finditer(r'^(\d+x\d+)\s+'+N+r'\s+(-?\d+)', sec, re.M):
        f[m.group(1)] = num(m.group(2)); f[m.group(1)+'_ch'] = int(m.group(3))
    rec['fra'] = f
    m = re.search(r'^Polska\s+(\d+)\s+(-?\d+)\s+(\d+)\s+(-?\d+)', tx, re.M)
    rec['cds5y'], rec['pl_bund_10y'] = (int(m.group(1)), int(m.group(3))) if m else (None, None)
    rec['cds_ch'], rec['spread_ch'] = (int(m.group(2)), int(m.group(4))) if m else (None, None)
    fx = {}
    for m in re.finditer(r'^(EURPLN|USDPLN|EURUSD)\s+(\d[.,]\d+)\s+(\d[.,]\d+)\s+(\d[.,]\d+)\s+(\d[.,]\d+)\s+(\d[.,]\d+|-)', tx, re.M):
        fx[m.group(1)] = dict(min=num(m.group(2)), max=num(m.group(3)), open=num(m.group(4)), close=num(m.group(5)), fixing=None if m.group(6) == '-' else num(m.group(6)))
    rec['fx'] = fx
    out[R] = rec
json.dump(out, open(SP/'daily_parsed.json', 'w'), indent=1, ensure_ascii=False)
for R in sorted(out):
    r = out[R]
    print(R, r['upload'][11:16], r['header'], r['fx_header'], len(r['irs'])//2, len(r['wibor'])//2, len(r['fra'])//2, r['cds5y'], r['pl_bund_10y'], {k: (v['ticker'], v['y']) for k, v in r['bonds'].items()}, 'FX' if r['fx'] else 'noFX')
