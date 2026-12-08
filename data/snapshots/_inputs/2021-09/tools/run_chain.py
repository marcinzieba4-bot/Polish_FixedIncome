"""Build the September 2021 point-in-time snapshots: python run_chain.py RAW_DIR [FIRST_R]
1) seed: src/seed_snapshot.py seed/seed_spec_2021-08-31.json -> seed/2021-08-31/ (entry snapshot, not published)
2) each day R (specs/R.json): pit_snapshot (previous snapshot + day spec + raw) -> analytics -> auction_study -> floaters_linkers
   -> quasi -> core_compare -> build_report, into data/snapshots/R/.
RAW_DIR holds bondspot_<C>.json and core_<C>.json (src/fetch_bondspot.py, src/fetch_core_asof.py) and hist.json
(= the master fixing_history file; pit_snapshot truncates it at C)."""
import json
import pathlib
import shutil
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[5]
M = REPO / 'data/snapshots/_inputs/2021-09'
RAW = pathlib.Path(sys.argv[1]).resolve()
FIRST = sys.argv[2] if len(sys.argv) > 2 else None
SEED_R = '2021-08-31'
LOGS = RAW.parent / 'logs'
LOGS.mkdir(exist_ok=True)


def run(cmds, log):
    with open(log, 'w') as lg:
        for cmd in cmds:
            r = subprocess.run([sys.executable] + [str(c) for c in cmd], cwd=REPO, stdout=lg, stderr=subprocess.STDOUT)
            if r.returncode:
                sys.exit(f'{cmd[0]} failed, see {log}')


seed = M / 'seed' / SEED_R
if not FIRST:
    if seed.exists():
        shutil.rmtree(seed)
    run([['src/seed_snapshot.py', M / f'seed/seed_spec_{SEED_R}.json', seed, RAW]], LOGS / f'seed_{SEED_R}.txt')
    print('seed ok')
prev = seed
for spec in sorted((M / 'specs').glob('2021-09-*.json')):
    R = spec.stem
    S = REPO / 'data/snapshots' / R
    if FIRST and R < FIRST:
        prev = S
        continue
    C = json.loads(spec.read_text())['market_cutoff']
    if S.exists():
        shutil.rmtree(S)
    run([['src/pit_snapshot.py', prev, S, spec, RAW], ['src/analytics.py', C, '--snap', S], ['src/auction_study.py', '--snap', S],
         ['src/floaters_linkers.py', C, '--snap', S], ['src/quasi.py', C, '--snap', S], ['src/core_compare.py', C, '--snap', S],
         ['src/build_report.py', S]], LOGS / f'{R}.txt')
    print(R, 'ok')
    prev = S
