"""Build the April 2021 point-in-time snapshots: python run_chain.py [FIRST_R]
Seed: _inputs/2021-04/seed/2021-03-31 (built by seed_snapshot.py from seed/seed_spec_2021-03-31.json; not published).
Each day: pit_snapshot (previous snapshot + day spec + raw) -> analytics -> auction_study -> floaters_linkers -> quasi -> core_compare -> build_report."""
import json
import pathlib
import re
import shutil
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[5]
IN = REPO / 'data/snapshots/_inputs/2021-04'
RAW = IN / 'seed/raw'
FIRST = sys.argv[1] if len(sys.argv) > 1 else None
LOGS = IN / 'logs'
LOGS.mkdir(exist_ok=True)
STEPS = lambda prev, S, spec, C: (['src/pit_snapshot.py', str(prev), str(S), str(spec), str(RAW)], ['src/analytics.py', C, '--snap', str(S)],
                                  ['src/auction_study.py', '--snap', str(S)], ['src/floaters_linkers.py', C, '--snap', str(S)],
                                  ['src/quasi.py', C, '--snap', str(S)], ['src/core_compare.py', C, '--snap', str(S)], ['src/build_report.py', str(S)])
prev = IN / 'seed/2021-03-31'
for spec in sorted((IN / 'specs').glob('2021-04-*.json')):
    R = spec.stem
    S = REPO / 'data/snapshots' / R
    if FIRST and R < FIRST:
        prev = S
        continue
    C = json.loads(spec.read_text())['market_cutoff']
    assert re.fullmatch(r'2021-04-\d\d', S.name)
    if S.exists():
        shutil.rmtree(S)
    log = LOGS / f'{R}.txt'
    with open(log, 'w') as lg:
        for cmd in STEPS(prev, S, spec, C):
            r = subprocess.run([sys.executable] + cmd, cwd=REPO, stdout=lg, stderr=subprocess.STDOUT)
            if r.returncode:
                sys.exit(f'{R}: {cmd[0]} failed, see {log}')
    print(R, 'ok', log.read_text().splitlines()[0][:150])
    prev = S
