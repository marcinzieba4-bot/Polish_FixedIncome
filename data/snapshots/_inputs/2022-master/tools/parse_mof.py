import openpyxl, json, sys, datetime as dt
wb = openpyxl.load_workbook(sys.argv[1], read_only=True, data_only=True)
ws = wb['Operacje']; it = ws.iter_rows(values_only=True); hdr = next(it)
rows = []
for r in it:
    if r[0] is None: continue
    d = {h: (v.isoformat()[:10] if isinstance(v, dt.datetime) else v) for h, v in zip(hdr, r) if h}
    rows.append(d)
json.dump(rows, open(sys.argv[2], 'w'), ensure_ascii=False)
ser = {}
for d in rows:
    s = ser.setdefault(d['Seria'], dict(isin=d['KodISIN'], maturity=d['DataWykupu'], coupon=d['Kupon'], ops=[]))
    ser[d['Seria']]['ops'].append([d['DataTransakcji'], d['TypTransakcji'], d['TypOperacji'], d['SprzedażLubOdkupŁącznie'], d['DataRozliczenia']])
json.dump(ser, open(sys.argv[3], 'w'), ensure_ascii=False)
print(len(rows), max(r['DataTransakcji'] for r in rows))
