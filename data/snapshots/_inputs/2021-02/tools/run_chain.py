"""Build the February 2021 point-in-time snapshots: python run_chain.py SNAPROOT [FIRST_R] [--seed]
--seed: build the entry seed (29 Jan 2021 report) from seed_spec_2021-01-29.json with src/seed_snapshot.py into
        data/snapshots/_inputs/2021-02/seed/2021-01-29 (seeds are not published), then chain it.
Each day: pit_snapshot (previous snapshot + day spec + raw) -> analytics -> auction_study -> floaters_linkers -> quasi -> core_compare -> build_report.
Raw folder: SP/raw (bondspot_YYYYMMDD.json, core_YYYYMMDD.json from fetch_bondspot.py / fetch_core_asof.py; hist.json = the 2021 master fixing history)."""
import json
import pathlib
import re
import shutil
import subprocess
import sys

REPO = pathlib.Path('/home/user/Polish_FixedIncome')
SP = pathlib.Path('/tmp/claude-0/s/889148265314/scratchpad')
IN = REPO / 'data/snapshots/_inputs/2021-02'
args = [a for a in sys.argv[1:] if not a.startswith('--')]
ROOT = pathlib.Path(args[0]).resolve()
FIRST = args[1] if len(args) > 1 else None
RAW = SP / 'raw'
SEED = IN / 'seed' / '2021-01-29'
LOG = SP / 'feb' / 'logs'
LOG.mkdir(parents=True, exist_ok=True)


def chain(S, C, lg):
    for cmd in (['src/analytics.py', C, '--snap', str(S)], ['src/auction_study.py', '--snap', str(S)], ['src/floaters_linkers.py', C, '--snap', str(S)],
                ['src/quasi.py', C, '--snap', str(S)], ['src/core_compare.py', C, '--snap', str(S)], ['src/build_report.py', str(S)]):
        r = subprocess.run([sys.executable] + cmd, cwd=REPO, stdout=lg, stderr=subprocess.STDOUT)
        if r.returncode:
            sys.exit(f'{S.name}: {cmd[0]} failed, see {lg.name}')


if '--seed' in sys.argv:
    if SEED.exists():
        shutil.rmtree(SEED)
    with open(LOG / 'seed_2021-01-29.txt', 'w') as lg:
        r = subprocess.run([sys.executable, 'src/seed_snapshot.py', str(IN / 'seed' / 'seed_spec_2021-01-29.json'), str(SEED), str(RAW)], cwd=REPO, stdout=lg, stderr=subprocess.STDOUT)
        if r.returncode:
            sys.exit('seed failed, see logs/seed_2021-01-29.txt')
        chain(SEED, '2021-01-28', lg)
    print('seed 2021-01-29 ok')

days = sorted(p.stem for p in (IN / 'specs').glob('2021-02-*.json'))
prev = SEED
for R in days:
    if FIRST and R < FIRST:
        prev = ROOT / R
        continue
    spec = IN / 'specs' / f'{R}.json'
    C = json.loads(spec.read_text())['market_cutoff']
    S = ROOT / R
    assert re.fullmatch(r'\d{4}-\d\d-\d\d', S.name) and S.parent == ROOT
    if S.exists():
        shutil.rmtree(S)
    log = LOG / f'{R}.txt'
    with open(log, 'w') as lg:
        r = subprocess.run([sys.executable, 'src/pit_snapshot.py', str(prev), str(S), str(spec), str(RAW)], cwd=REPO, stdout=lg, stderr=subprocess.STDOUT)
        if r.returncode:
            sys.exit(f'{R}: pit_snapshot failed, see {log}')
        chain(S, C, lg)
    print(R, 'ok', log.read_text().splitlines()[0][:150])
    prev = S
