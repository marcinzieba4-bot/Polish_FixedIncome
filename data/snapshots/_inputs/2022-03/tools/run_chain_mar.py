"""Build the March 2022 point-in-time snapshots: python run_chain_mar.py [SP] [FIRST_R]
1) entry seed R 2022-02-28 -> _inputs/2022-03/seed/2022-02-28/ (src/seed_snapshot.py; not published)
2) each December day: pit_snapshot (previous snapshot + day spec + raw) -> analytics -> auction_study -> floaters_linkers -> quasi -> core_compare
   -> build_report, into data/snapshots/2022-03-DD/.
Raw = SP/mar/raw (bondspot_<C>.json from src/fetch_bondspot.py, core_<C>.json from src/fetch_core_asof.py C 2020-08-24, hist.json = the 2022 master
fixing history copy); day specs = SP/mar/specs (build_specs_mar.py, copied to _inputs/2022-03/specs)."""
import json, pathlib, re, shutil, subprocess, sys
REPO = pathlib.Path(__file__).resolve().parents[5]
SP = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/237197007510/scratchpad')
FIRST = sys.argv[2] if len(sys.argv) > 2 else None
W = SP / 'mar'; RAW = W / 'raw'
IN = REPO / 'data/snapshots/_inputs/2022-03'
SEED = IN / 'seed/2022-02-28'
STEPS = lambda S, C: (['src/analytics.py', C, '--snap', str(S)], ['src/auction_study.py', '--snap', str(S)], ['src/floaters_linkers.py', C, '--snap', str(S)],
                      ['src/quasi.py', C, '--snap', str(S)], ['src/core_compare.py', C, '--snap', str(S)], ['src/build_report.py', str(S)])


def run(cmds, log):
    with open(log, 'w') as lg:
        for cmd in cmds:
            r = subprocess.run([sys.executable] + cmd, cwd=REPO, stdout=lg, stderr=subprocess.STDOUT)
            if r.returncode:
                sys.exit(f'{cmd[0]} failed, see {log}')


if not FIRST:
    if SEED.exists():
        shutil.rmtree(SEED)
    run([['src/seed_snapshot.py', str(IN / 'seed/seed_spec_2022-02-28.json'), str(SEED), str(RAW)]] + list(STEPS(SEED, '2022-02-25')), W / 'logs_seed.txt')
    print('seed ok', (W / 'logs_seed.txt').read_text().splitlines()[0][:150])
days = sorted(p.stem for p in (IN / 'specs').glob('2022-03-*.json'))
prev = SEED
for R in days:
    S = REPO / 'data/snapshots' / R
    if FIRST and R < FIRST:
        prev = S; continue
    spec = IN / 'specs' / f'{R}.json'
    C = json.loads(spec.read_text())['market_cutoff']
    assert re.fullmatch(r'2022-03-\d\d', S.name)
    if S.exists():
        shutil.rmtree(S)
    log = W / f'logs_{R}.txt'
    run([['src/pit_snapshot.py', str(prev), str(S), str(spec), str(RAW)]] + list(STEPS(S, C)), log)
    print(R, 'ok', log.read_text().splitlines()[0][:150])
    prev = S
