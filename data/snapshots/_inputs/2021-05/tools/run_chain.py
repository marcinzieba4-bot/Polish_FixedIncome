"""Build the May 2021 point-in-time snapshots: python run_chain.py SEED_DIR SNAPROOT RAW_DIR [FIRST_R] [LAST_R]
SEED_DIR = the entry seed snapshot (R 2021-04-30, built by seed_snapshot.py into _inputs/2021-05/seed/2021-04-30).
Each day: pit_snapshot (from the previous snapshot + day spec + raw) -> analytics -> auction_study -> floaters_linkers -> quasi
-> core_compare -> build_report. RAW_DIR holds bondspot_YYYYMMDD.json, core_YYYYMMDD.json and hist.json (= the 2021 master
fixing history; pit_snapshot truncates it at C)."""
import json
import pathlib
import re
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[4]
SEED, ROOT, RAW = (pathlib.Path(a).resolve() for a in sys.argv[1:4])
FIRST = sys.argv[4] if len(sys.argv) > 4 else None
LAST = sys.argv[5] if len(sys.argv) > 5 else None
LOGS = pathlib.Path('/tmp/claude-0/s/035869046389/scratchpad/may/logs')
LOGS.mkdir(parents=True, exist_ok=True)
days = sorted(p.stem for p in (HERE.parent / 'specs').glob('2021-05-*.json'))
prev = SEED
for R in days:
    if FIRST and R < FIRST:
        prev = ROOT / R
        continue
    if LAST and R > LAST:
        break
    spec = HERE.parent / 'specs' / f'{R}.json'
    C = json.loads(spec.read_text())['market_cutoff']
    S = ROOT / R
    assert re.fullmatch(r'\d{4}-\d\d-\d\d', S.name) and S.parent == ROOT
    if S.exists():
        shutil.rmtree(S)
    log = LOGS / f'logs_{R}.txt'
    with open(log, 'w') as lg:
        for cmd in (['src/pit_snapshot.py', str(prev), str(S), str(spec), str(RAW)], ['src/analytics.py', C, '--snap', str(S)],
                    ['src/auction_study.py', '--snap', str(S)], ['src/floaters_linkers.py', C, '--snap', str(S)], ['src/quasi.py', C, '--snap', str(S)],
                    ['src/core_compare.py', C, '--snap', str(S)], ['src/build_report.py', str(S)]):
            r = subprocess.run([sys.executable] + cmd, cwd=REPO, stdout=lg, stderr=subprocess.STDOUT)
            if r.returncode:
                sys.exit(f'{R}: {cmd[0]} failed, see {log}')
    print(R, 'ok', log.read_text().splitlines()[0][:150])
    prev = S
