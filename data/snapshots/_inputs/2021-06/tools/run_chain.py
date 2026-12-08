"""Build the June 2021 point-in-time snapshots: python run_chain.py [FIRST_R]
Chain starts from the entry seed _inputs/2021-06/seed/2021-05-31 (seed_snapshot.py + analytics chain).
Each day: pit_snapshot (previous snapshot + day spec + raw) -> analytics -> auction_study -> floaters_linkers -> quasi -> core_compare -> build_report."""
import json, pathlib, re, shutil, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common_jun import REPO, SP, MON  # noqa: E402
ROOT = REPO / 'data/snapshots'
RAW = SP / 'jun/raw'
FIRST = sys.argv[1] if len(sys.argv) > 1 else None
days = sorted(p.stem for p in (MON / 'specs').glob('2021-06-*.json'))
prev = MON / 'seed/2021-05-31'
for R in days:
    if FIRST and R < FIRST:
        prev = ROOT / R
        continue
    spec = MON / 'specs' / f'{R}.json'
    C = json.loads(spec.read_text())['market_cutoff']
    S = ROOT / R
    assert re.fullmatch(r'\d{4}-\d\d-\d\d', S.name)
    if S.exists():
        shutil.rmtree(S)
    log = SP / f'jun/logs_{R}.txt'
    with open(log, 'w') as lg:
        for cmd in (['src/pit_snapshot.py', str(prev), str(S), str(spec), str(RAW)], ['src/analytics.py', C, '--snap', str(S)],
                    ['src/auction_study.py', '--snap', str(S)], ['src/floaters_linkers.py', C, '--snap', str(S)], ['src/quasi.py', C, '--snap', str(S)],
                    ['src/core_compare.py', C, '--snap', str(S)], ['src/build_report.py', str(S)]):
            r = subprocess.run([sys.executable] + cmd, cwd=REPO, stdout=lg, stderr=subprocess.STDOUT)
            if r.returncode:
                sys.exit(f'{R}: {cmd[0]} failed, see {log}')
    print(R, 'ok', log.read_text().splitlines()[0][:140])
    prev = S
