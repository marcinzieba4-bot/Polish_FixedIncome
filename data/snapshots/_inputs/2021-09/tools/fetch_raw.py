import json, subprocess, sys, time, pathlib
REPO = pathlib.Path('/home/user/Polish_FixedIncome')
RAW = pathlib.Path('/tmp/claude-0/s/233404062864/scratchpad/raw')
cal = json.load(open(REPO/'data/snapshots/_inputs/2021-master/calendar_2021.json'))['reports']
Cs = sorted({x['C'] for x in cal if '2021-08-31' <= x['R'] <= '2021-09-30'})
print(Cs, flush=True)
jobs = [(C, f'core_{C.replace("-","")}.json', None) for C in Cs] + [(C, f'bondspot_{C.replace("-","")}.json', ['src/fetch_bondspot.py', C, '--out', str(RAW/f'bondspot_{C.replace("-","")}.json')]) for C in Cs]
for C, name, cmd in jobs:
    if True:
        if (RAW/name).exists(): continue
        for k in range(6):
            if cmd: r = subprocess.run([sys.executable]+cmd, cwd=REPO, capture_output=True, text=True)
            else: r = subprocess.run([sys.executable, 'fetch_core_asof.py', C, '2020-08-24', str(RAW/name)], cwd=REPO/'src', capture_output=True, text=True)
            if r.returncode == 0 and (RAW/name).exists(): print(C, name, 'ok', flush=True); time.sleep(5); break
            print(C, name, 'fail', k, r.stderr[-200:], flush=True); time.sleep(30*(k+1))
