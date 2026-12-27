"""Build the point-in-time snapshots of one month: python run_chain.py dec SNAPROOT [FIRST_R]
Each day: pit_snapshot (from the previous snapshot + day spec + raw) -> analytics -> auction_study -> floaters_linkers -> quasi -> core_compare -> build_report."""
import json
import pathlib
import re
import shutil
import subprocess
import sys

REPO = pathlib.Path('/home/user/Polish_FixedIncome')
SP = pathlib.Path('/tmp/claude-0/s/811493317670/scratchpad')
M, ROOT = sys.argv[1], pathlib.Path(sys.argv[2]).resolve()
FIRST = sys.argv[3] if len(sys.argv) > 3 else None
W = SP / M
PREV0 = {'oct': '2026-09-30', 'nov': '2026-10-30', 'dec': '2026-11-30'}[M]
days = sorted(p.stem for p in (W / 'specs').glob('2026-*.json'))
prev = REPO / 'data/snapshots' / PREV0 if not FIRST else None
for R in days:
    if FIRST and R < FIRST:
        prev = ROOT / R
        continue
    if prev is None:
        prev = REPO / 'data/snapshots' / PREV0
    spec = W / 'specs' / f'{R}.json'
    C = json.loads(spec.read_text())['market_cutoff']
    S = ROOT / R
    assert re.fullmatch(r'\d{4}-\d\d-\d\d', S.name) and S.parent == ROOT
    if S.exists():
        shutil.rmtree(S)
    log = W / f'logs_{R}.txt'
    with open(log, 'w') as lg:
        for cmd in (['src/pit_snapshot.py', str(prev), str(S), str(spec), str(W / 'raw')], ['src/analytics.py', C, '--snap', str(S)],
                    ['src/auction_study.py', '--snap', str(S)], ['src/floaters_linkers.py', C, '--snap', str(S)], ['src/quasi.py', C, '--snap', str(S)],
                    ['src/core_compare.py', C, '--snap', str(S)], ['src/build_report.py', str(S)]):
            r = subprocess.run([sys.executable] + cmd, cwd=REPO, stdout=lg, stderr=subprocess.STDOUT)
            if r.returncode:
                sys.exit(f'{R}: {cmd[0]} failed, see {log}')
    print(R, 'ok', log.read_text().splitlines()[0][:150])
    prev = S
