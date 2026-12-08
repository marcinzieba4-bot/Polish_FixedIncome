"""Build the July 2021 point-in-time snapshots: python run_chain.py [FIRST_R]
Seed (30 Jun 2021, _inputs/2021-07/seed/2021-06-30, built by src/seed_snapshot.py) gets the analytics/report steps; then each day:
pit_snapshot (previous snapshot + day spec + raw) -> analytics -> auction_study -> floaters_linkers -> quasi -> core_compare -> build_report.
RAW (bondspot_<C>.json, core_<C>.json, hist.json = master fixing history) lives in the scratchpad (jul/raw)."""
import json
import pathlib
import re
import shutil
import subprocess
import sys

REPO = pathlib.Path('/home/user/Polish_FixedIncome')
SP = pathlib.Path('/tmp/claude-0/s/796656449330/scratchpad')
IN = REPO / 'data/snapshots/_inputs/2021-07'
RAW = SP / 'jul/raw'
SEED = IN / 'seed/2021-06-30'
FIRST = sys.argv[1] if len(sys.argv) > 1 else None
POST = lambda C, S: (['src/analytics.py', C, '--snap', str(S)], ['src/auction_study.py', '--snap', str(S)], ['src/floaters_linkers.py', C, '--snap', str(S)],
                     ['src/quasi.py', C, '--snap', str(S)], ['src/core_compare.py', C, '--snap', str(S)], ['src/build_report.py', str(S)])


def run(cmds, log):
    with open(log, 'w') as lg:
        for cmd in cmds:
            r = subprocess.run([sys.executable] + cmd, cwd=REPO, stdout=lg, stderr=subprocess.STDOUT)
            if r.returncode:
                sys.exit(f'{cmd[0]} failed, see {log}')


if not FIRST:
    run(POST('2021-06-29', SEED), SP / 'jul/logs_seed.txt')
    print('seed ok')
prev = SEED
for spec in sorted((IN / 'specs').glob('2021-07-*.json')):
    R = spec.stem
    S = REPO / 'data/snapshots' / R
    if FIRST and R < FIRST:
        prev = S
        continue
    C = json.loads(spec.read_text())['market_cutoff']
    assert re.fullmatch(r'\d{4}-\d\d-\d\d', S.name)
    if S.exists():
        shutil.rmtree(S)
    run((['src/pit_snapshot.py', str(prev), str(S), str(spec), str(RAW)],) + POST(C, S), SP / f'jul/logs_{R}.txt')
    print(R, 'ok', (SP / f'jul/logs_{R}.txt').read_text().splitlines()[0][:160])
    prev = S
