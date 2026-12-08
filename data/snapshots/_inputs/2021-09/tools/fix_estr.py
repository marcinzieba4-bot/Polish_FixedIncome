import csv, io, json, pathlib, time, requests
RAW = pathlib.Path('/tmp/claude-0/s/233404062864/scratchpad/raw')
url = "https://data-api.ecb.europa.eu/service/data/EST/B.EU000A2X2A25.WT?startPeriod=2020-08-24&endPeriod=2021-09-30&format=csvdata"
for k in range(6):
    t = requests.get(url, timeout=60).text
    E = {r["TIME_PERIOD"]: float(r["OBS_VALUE"]) for r in csv.DictReader(io.StringIO(t)) if r.get("OBS_VALUE")}
    if len(E) > 250: break
    time.sleep(10)
print(len(E))
for f in sorted(RAW.glob('core_*.json')):
    K = json.loads(f.read_text())
    if not K['estr']:
        K['estr'] = {d: v for d, v in E.items() if d <= K['cutoff']}
        f.write_text(json.dumps(K, indent=0)); print('fixed', f.name, len(K['estr']))
