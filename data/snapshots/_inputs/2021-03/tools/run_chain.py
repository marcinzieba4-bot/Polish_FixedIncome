"""Build the March 2021 point-in-time snapshots: python run_chain.py [--seed] [FIRST_R]
--seed: (re)build the entry seed _inputs/2021-03/seed/2021-02-26/ from seed/seed_spec_2021-02-26.json first.
Each day: pit_snapshot (previous snapshot + day spec + raw) -> quasi patch (month tool) -> analytics -> auction_study -> floaters_linkers
-> quasi -> core_compare -> build_report. Day specs: _inputs/2021-03/specs/R.json; raw: SP/m03/raw (bondspot_/core_ files, hist.json)."""
import json, pathlib, re, shutil, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[4]
sys.path.insert(0, str(HERE))
from quasi_rows import patch_snapshot  # noqa: E402
IN = HERE.parent
RAW = pathlib.Path('/tmp/claude-0/s/669514552024/scratchpad/m03/raw')
LOGS = pathlib.Path('/tmp/claude-0/s/669514552024/scratchpad/m03/logs'); LOGS.mkdir(parents=True, exist_ok=True)
args = [a for a in sys.argv[1:] if not a.startswith('--')]
FIRST = args[0] if args else None
SEED = IN / 'seed' / '2021-02-26'
OUT = REPO / 'data/snapshots'


def chain(S, C, log, pre=()):
    with open(log, 'a') as lg:
        for cmd in list(pre) + [['src/analytics.py', C, '--snap', str(S)], ['src/auction_study.py', '--snap', str(S)],
                                ['src/floaters_linkers.py', C, '--snap', str(S)], ['src/quasi.py', C, '--snap', str(S)],
                                ['src/core_compare.py', C, '--snap', str(S)], ['src/build_report.py', str(S)]]:
            if cmd[0] == 'PATCH':
                patch_snapshot(S, cmd[1]); continue
            r = subprocess.run([sys.executable] + cmd, cwd=REPO, stdout=lg, stderr=subprocess.STDOUT)
            if r.returncode:
                sys.exit(f'{S.name}: {cmd[0]} failed, see {log}')


if '--seed' in sys.argv:
    sp = IN / 'seed' / 'seed_spec_2021-02-26.json'
    if SEED.exists():
        shutil.rmtree(SEED)
    log = LOGS / 'seed.txt'; log.write_text('')
    with open(log, 'a') as lg:
        r = subprocess.run([sys.executable, 'src/seed_snapshot.py', str(sp), str(SEED), str(RAW)], cwd=REPO, stdout=lg, stderr=subprocess.STDOUT)
    if r.returncode:
        sys.exit(f'seed failed, see {log}')
    chain(SEED, json.load(open(sp))['market_cutoff'], log)
    print('seed ok')
days = sorted(p.stem for p in (IN / 'specs').glob('2021-03-*.json'))
prev = SEED
for R in days:
    S = OUT / R
    if FIRST and R < FIRST:
        prev = S; continue
    spec = IN / 'specs' / f'{R}.json'
    C = json.load(open(spec))['market_cutoff']
    assert re.fullmatch(r'2021-03-\d\d', S.name)
    if S.exists():
        shutil.rmtree(S)
    log = LOGS / f'{R}.txt'; log.write_text('')
    chain(S, C, log, pre=[['src/pit_snapshot.py', str(prev), str(S), str(spec), str(RAW)], ['PATCH', spec]])
    print(R, 'ok', flush=True)
    prev = S
