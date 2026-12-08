"""Build the October 2021 month: seed 30 Sep 2021 (-> _inputs/2021-10/seed/2021-09-30/), then chain 1-29 Oct into data/snapshots/2021-10-DD/.
usage: python run_chain.py RAW_DIR [FIRST_R]
RAW_DIR holds bondspot_<C>.json / core_<C>.json for every C (src/fetch_bondspot.py, src/fetch_core_asof.py) and hist.json
(= the master fixing_history_2020-08-24_2021-12-30.json; pit_snapshot truncates it at C).
Each day: pit_snapshot -> analytics -> auction_study -> floaters_linkers -> quasi -> core_compare -> build_report."""
import json, pathlib, re, shutil, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
M = HERE.parent
REPO = M.parents[3]
RAW = pathlib.Path(sys.argv[1]).resolve()
FIRST = sys.argv[2] if len(sys.argv) > 2 else None
LOGS = M / 'logs'
LOGS.mkdir(exist_ok=True)


def chain(S, C, lg, pre=()):
    for cmd in list(pre) + [['src/analytics.py', C, '--snap', str(S)], ['src/auction_study.py', '--snap', str(S)], ['src/floaters_linkers.py', C, '--snap', str(S)],
                            ['src/quasi.py', C, '--snap', str(S)], ['src/core_compare.py', C, '--snap', str(S)], ['src/build_report.py', str(S)]]:
        r = subprocess.run([sys.executable] + cmd, cwd=REPO, stdout=lg, stderr=subprocess.STDOUT)
        if r.returncode:
            sys.exit(f'{S.name}: {cmd[0]} failed, see {lg.name}')


seed = M / 'seed/seed_spec_2021-09-30.json'
S0 = M / 'seed/2021-09-30'
if not FIRST:
    if S0.exists():
        shutil.rmtree(S0)
    with open(LOGS / 'log_2021-09-30.txt', 'w') as lg:
        chain(S0, '2021-09-29', lg, pre=[['src/seed_snapshot.py', str(seed), str(S0), str(RAW)]])
    print('2021-09-30 seed ok')
prev = S0
for spec in sorted((M / 'specs').glob('2021-10-*.json')):
    R = spec.stem
    S = REPO / 'data/snapshots' / R
    if FIRST and R < FIRST:
        prev = S
        continue
    C = json.loads(spec.read_text())['market_cutoff']
    assert re.fullmatch(r'2021-10-\d\d', S.name)
    if S.exists():
        shutil.rmtree(S)
    with open(LOGS / f'log_{R}.txt', 'w') as lg:
        chain(S, C, lg, pre=[['src/pit_snapshot.py', str(prev), str(S), str(spec), str(RAW)]])
    print(R, 'ok')
    prev = S
