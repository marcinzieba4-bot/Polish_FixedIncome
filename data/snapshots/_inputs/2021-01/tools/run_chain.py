"""Build the January 2021 point-in-time snapshots: python data/snapshots/_inputs/2021-01/tools/run_chain.py [FIRST_R]
Entry snapshot = seed/2020-12-30 (seed_snapshot.py). Each day: pit_snapshot (previous snapshot + day spec + raw) -> analytics -> auction_study
-> floaters_linkers -> quasi -> core_compare -> build_report. Snapshots go to data/snapshots/2021-01-DD/; logs to the scratchpad."""
import json
import pathlib
import re
import shutil
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[5]
J = REPO / 'data/snapshots/_inputs/2021-01'
RAW = pathlib.Path(json.load(open(J / 'paths.json'))['raw'])
LOGS = RAW.parent / 'logs'
LOGS.mkdir(exist_ok=True)
FIRST = sys.argv[1] if len(sys.argv) > 1 else None
ROOT = REPO / 'data/snapshots'
prev = J / 'seed' / '2020-12-30'
for spec in sorted((J / 'specs').glob('2021-01-*.json')):
    R = spec.stem
    if FIRST and R < FIRST:
        prev = ROOT / R
        continue
    C = json.loads(spec.read_text())['market_cutoff']
    S = ROOT / R
    assert re.fullmatch(r'2021-01-\d\d', S.name)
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
