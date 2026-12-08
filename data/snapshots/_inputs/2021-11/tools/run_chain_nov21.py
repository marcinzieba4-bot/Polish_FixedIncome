"""Build the November 2021 point-in-time snapshots.
python run_chain_nov21.py seed            -> seed snapshot _inputs/2021-11/seed/2021-10-29 (seed_snapshot + analytics chain)
python run_chain_nov21.py chain [FIRST_R] -> data/snapshots/2021-11-DD for every spec in _inputs/2021-11/specs (from the seed or FIRST_R's predecessor)
Each day: pit_snapshot (previous snapshot + day spec + raw) -> analytics -> auction_study -> floaters_linkers -> quasi -> core_compare -> build_report.
RAW = scratchpad raw folder: bondspot_<C>.json, core_<C>.json (fetched by fetch_bondspot.py / fetch_core_asof.py) and hist.json
(= session D's fixing_history_2020-08-24_2021-12-30.json; pit_snapshot truncates it at C)."""
import json, pathlib, re, shutil, subprocess, sys
REPO = pathlib.Path('/home/user/Polish_FixedIncome')
RAW = pathlib.Path('/tmp/claude-0/s/432608683248/scratchpad/raw')
IN = REPO / 'data/snapshots/_inputs/2021-11'
LOGS = pathlib.Path('/tmp/claude-0/s/432608683248/scratchpad/nov21/logs'); LOGS.mkdir(parents=True, exist_ok=True)
SEED = IN / 'seed/2021-10-29'


def steps(S, C):
    return [['src/analytics.py', C, '--snap', str(S)], ['src/auction_study.py', '--snap', str(S)], ['src/floaters_linkers.py', C, '--snap', str(S)],
            ['src/quasi.py', C, '--snap', str(S)], ['src/core_compare.py', C, '--snap', str(S)], ['src/build_report.py', str(S)]]


def run(cmds, log):
    with open(log, 'w') as lg:
        for cmd in cmds:
            r = subprocess.run([sys.executable] + cmd, cwd=REPO, stdout=lg, stderr=subprocess.STDOUT)
            if r.returncode:
                sys.exit(f'{cmd[0]} failed, see {log}')


if sys.argv[1] == 'seed':
    if SEED.exists():
        shutil.rmtree(SEED)
    run([['src/seed_snapshot.py', str(IN / 'seed/seed_spec_2021-10-29.json'), str(SEED), str(RAW)]] + steps(SEED, '2021-10-28'), LOGS / 'seed.txt')
    print('seed ok')
    sys.exit()

FIRST = sys.argv[2] if len(sys.argv) > 2 else None
prev = SEED
for spec in sorted((IN / 'specs').glob('2021-11-*.json')):
    R = spec.stem
    S = REPO / 'data/snapshots' / R
    if FIRST and R < FIRST:
        prev = S
        continue
    C = json.loads(spec.read_text())['market_cutoff']
    assert re.fullmatch(r'2021-11-\d\d', S.name)
    if S.exists():
        shutil.rmtree(S)
    log = LOGS / f'{R}.txt'
    run([['src/pit_snapshot.py', str(prev), str(S), str(spec), str(RAW)]] + steps(S, C), log)
    print(R, 'ok', log.read_text().splitlines()[0][:150])
    prev = S
