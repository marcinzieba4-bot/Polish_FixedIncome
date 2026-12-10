"""Build the January 2022 point-in-time snapshots: python run_chain_jan.py [SP] [FIRST_R]
No entry seed: the chain starts from the last 2021 report data/snapshots/2021-12-30/ (read only, never modified).
Each January day: pit_snapshot (previous snapshot + day spec + raw) -> analytics -> auction_study -> floaters_linkers -> quasi -> core_compare
-> build_report, into data/snapshots/2022-01-DD/.
Raw = SP/jan/raw (bondspot_<C>.json from src/fetch_bondspot.py, core_<C>.json from src/fetch_core_asof.py C 2020-08-24, hist.json = copy of the
2022 master fixing history); day specs = _inputs/2022-01/specs (build_specs_jan.py)."""
import json, pathlib, re, shutil, subprocess, sys
REPO = pathlib.Path(__file__).resolve().parents[5]
SP = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/582353896974/scratchpad')
FIRST = sys.argv[2] if len(sys.argv) > 2 else None
W = SP / 'jan'; RAW = W / 'raw'
IN = REPO / 'data/snapshots/_inputs/2022-01'
START = REPO / 'data/snapshots/2021-12-30'
STEPS = lambda S, C: (['src/analytics.py', C, '--snap', str(S)], ['src/auction_study.py', '--snap', str(S)], ['src/floaters_linkers.py', C, '--snap', str(S)],
                      ['src/quasi.py', C, '--snap', str(S)], ['src/core_compare.py', C, '--snap', str(S)], ['src/build_report.py', str(S)])


def run(cmds, log):
    with open(log, 'w') as lg:
        for cmd in cmds:
            r = subprocess.run([sys.executable] + cmd, cwd=REPO, stdout=lg, stderr=subprocess.STDOUT)
            if r.returncode:
                sys.exit(f'{cmd[0]} failed, see {log}')


days = sorted(p.stem for p in (IN / 'specs').glob('2022-01-*.json'))
prev = START
for R in days:
    S = REPO / 'data/snapshots' / R
    if FIRST and R < FIRST:
        prev = S; continue
    spec = IN / 'specs' / f'{R}.json'
    C = json.loads(spec.read_text())['market_cutoff']
    assert re.fullmatch(r'2022-01-\d\d', S.name)
    if S.exists():
        shutil.rmtree(S)
    log = W / f'logs_{R}.txt'
    run([['src/pit_snapshot.py', str(prev), str(S), str(spec), str(RAW)]] + list(STEPS(S, C)), log)
    print(R, 'ok', log.read_text().splitlines()[0][:150])
    prev = S
