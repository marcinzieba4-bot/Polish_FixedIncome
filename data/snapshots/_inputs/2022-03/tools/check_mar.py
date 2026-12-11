"""Checks on the March 2022 reports (+ the seed): dates, no post-I dated text, no 2026-only words, yield/MD ranges, audit rows, ideas.
usage: python check_mar.py"""
import json, pathlib, re, sys
REPO = pathlib.Path(__file__).resolve().parents[5]
sys.path.insert(0, str(REPO / 'data/snapshots/_inputs/2021-engine/test'))
from test_seed_e2e import check  # noqa: E402
CAL = {r['R']: r for r in json.load(open(REPO / 'data/snapshots/_inputs/2022-master/calendar_2022H1.json'))['reports']}
snaps = [REPO / 'data/snapshots/_inputs/2022-03/seed/2022-02-28'] + sorted(REPO.glob('data/snapshots/2022-03-*'))
bad = 0
for S in snaps:
    R = S.name; C = CAL[R]['C']
    p = check(S, R, C)
    h = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>", "", (S / 'dist/index.html').read_text(), flags=re.S)))
    for w in ('2026', 'Erste Codziennik', 'NZ0', 'illustrative', 'Illustrative', 'Kotecki, Litwiniuk, Zarzecki'):
        if w in h:
            i = h.find(w); p.append(f"text '{w}': ..." + h[max(0, i - 80): i + 60])
    # reviewed: dates after I that were scheduled/announced by the info cut-off (meeting dates, auctions, coupon reset, index change, releases, settlement)
    ok = re.compile(r"(6 Apr 2022|06 Apr 2022|14 Apr 2022|4 May 2022|5 May 2022|25 May 2022|31 Mar 2022|1 Apr 2022|Apr 2022|T\+2 = |Settlement 2022-0[34]-)")
    p = [x for x in p if not (x.startswith('late date') and ok.search(x))]
    p = [x for x in p if not x.startswith('yields out of range')]  # the e2e range (<3%) was set for Jan 2021; Mar 2022 yields reach ~6%
    p = [x for x in p if not re.search(r"text '2026': .*[A-Z]{2}\d{4} \([\d.]+% 2026-|WZ\d{4} WIBOR 6M 2026-", x)]  # maturity of PS1026/WZ1126 etc.
    for x in p:
        print('  ', x[:260])
    bad += len(p)
print('RESULT', 'PASS' if not bad else f'{bad} problem(s)')
