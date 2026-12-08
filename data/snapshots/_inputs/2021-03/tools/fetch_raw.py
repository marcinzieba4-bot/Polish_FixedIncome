"""Fetch raw BondSpot fixing/session files and core-rate files for every cut-off date C of the March 2021 reports (+ the seed C).
usage: python fetch_raw.py RAWDIR  (retries around src/fetch_bondspot.py's flaky connection; skips files already present)"""
import json, pathlib, subprocess, sys, time
import requests
REPO = pathlib.Path(__file__).resolve().parents[5]
sys.path.insert(0, str(REPO / 'src'))
RAW = pathlib.Path(sys.argv[1]).resolve(); RAW.mkdir(parents=True, exist_ok=True)
CAL = json.load(open(REPO / 'data/snapshots/_inputs/2021-master/calendar_2021.json'))
rows = CAL['reports'] if 'reports' in CAL else CAL['rows']
CS = sorted({r['C'] for r in rows if '2021-02-26' <= r['R'] <= '2021-03-31'} | {'2021-02-25'})
_get0 = requests.get
def _get(*a, **k):
    k['timeout'] = 40
    for i in range(8):
        try:
            return _get0(*a, **k)
        except requests.RequestException:
            time.sleep(3 * (i + 1))
    return _get0(*a, **k)
requests.get = _get
import fetch_bondspot as fb  # noqa: E402
fb.UA = {"User-Agent": "Mozilla/5.0"}
for C in CS:
    p = RAW / f"bondspot_{C.replace('-', '')}.json"
    if not p.exists():
        sys.argv = ['x', C, '--out', str(p)]
        fb.ROOT = pathlib.Path('/')
        fb.main()
    q = RAW / f"core_{C.replace('-', '')}.json"
    if not q.exists():
        subprocess.run([sys.executable, 'fetch_core_asof.py', C, '2020-08-24', str(q)], cwd=REPO / 'src', check=False)
    print(C, p.exists(), q.exists(), flush=True)
# second pass: the ECB data portal intermittently returns 503 -> empty estr; refetch those core files
for k in range(6):
    bad = [C for C in CS if not json.load(open(RAW / f"core_{C.replace('-', '')}.json")).get('estr')]
    print('empty estr:', bad, flush=True)
    if not bad:
        break
    for C in bad:
        q = RAW / f"core_{C.replace('-', '')}.json"; q.unlink()
        subprocess.run([sys.executable, 'fetch_core_asof.py', C, '2020-08-24', str(q)], cwd=REPO / 'src', check=False)
    time.sleep(60)
