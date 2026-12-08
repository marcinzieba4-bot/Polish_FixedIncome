"""Build the August 2021 point-in-time snapshots: python run_chain.py SNAPROOT [FIRST_R]
1) entry seed (30 Jul 2021 report) -> _inputs/2021-08/seed/2021-07-30/ (seed_snapshot.py + analytics chain; not published);
2) each day: pit_snapshot (from the previous snapshot + day spec + raw) -> analytics -> auction_study -> floaters_linkers -> quasi -> core_compare -> build_report.
RAW = scratchpad aug/raw: bondspot_<C>.json (fetch_bondspot.py, one request at a time), core_<C>.json (one fetch_core_asof.py run filtered to C), hist.json (master fixing history)."""
import json, pathlib, re, shutil, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent
M = HERE.parent
REPO = HERE.parents[4]
SP = pathlib.Path('/tmp/claude-0/s/601113116367/scratchpad')
RAW = SP / 'aug/raw'
ROOT = pathlib.Path(sys.argv[1]).resolve()
FIRST = sys.argv[2] if len(sys.argv) > 2 else None
LOGS = SP / 'aug/logs'; LOGS.mkdir(parents=True, exist_ok=True)
SEED = M / 'seed/2021-07-30'


def chain(S, C, log, first=None):
    with open(log, 'a') as lg:
        cmds = ([first] if first else []) + [['src/analytics.py', C, '--snap', str(S)], ['src/auction_study.py', '--snap', str(S)], ['src/floaters_linkers.py', C, '--snap', str(S)],
                                             ['src/quasi.py', C, '--snap', str(S)], ['src/core_compare.py', C, '--snap', str(S)], ['src/build_report.py', str(S)]]
        for cmd in cmds:
            r = subprocess.run([sys.executable] + cmd, cwd=REPO, stdout=lg, stderr=subprocess.STDOUT)
            if r.returncode:
                sys.exit(f'{S.name}: {cmd[0]} failed, see {log}')


if not FIRST:
    if SEED.exists():
        shutil.rmtree(SEED)
    log = LOGS / 'seed_2021-07-30.txt'; log.write_text('')
    chain(SEED, '2021-07-29', log, ['src/seed_snapshot.py', str(M / 'seed/seed_spec_2021-07-30.json'), str(SEED), str(RAW)])
    print('seed 2021-07-30 ok')
days = sorted(p.stem for p in (M / 'specs').glob('2021-08-*.json'))
prev = SEED
for R in days:
    if FIRST and R < FIRST:
        prev = ROOT / R
        continue
    spec = M / 'specs' / f'{R}.json'
    C = json.loads(spec.read_text())['market_cutoff']
    S = ROOT / R
    assert re.fullmatch(r'\d{4}-\d\d-\d\d', S.name) and S.parent == ROOT
    if S.exists():
        shutil.rmtree(S)
    log = LOGS / f'{R}.txt'; log.write_text('')
    chain(S, C, log, ['src/pit_snapshot.py', str(prev), str(S), str(spec), str(RAW)])
    print(R, 'ok', log.read_text().splitlines()[0][:150])
    prev = S
