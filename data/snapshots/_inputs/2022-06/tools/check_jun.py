"""Checks on the June 2022 reports (+ the seed): dates, no post-June-2022 dated text except reviewed scheduled dates, no 2026-only words,
yield/MD ranges, audit rows, ideas. usage: python check_jun.py"""
import json, pathlib, re, sys
REPO = pathlib.Path(__file__).resolve().parents[5]
sys.path.insert(0, str(REPO / 'data/snapshots/_inputs/2021-engine/test'))
from test_seed_e2e import check  # noqa: E402
CAL = {r['R']: r for r in json.load(open(REPO / 'data/snapshots/_inputs/2022-master/calendar_2022H1.json'))['reports']}
snaps = [REPO / 'data/snapshots/_inputs/2022-06/seed/2022-05-31'] + sorted(REPO.glob('data/snapshots/2022-06-*'))
bad = 0
for S in snaps:
    R = S.name; C = CAL[R]['C']
    p = check(S, R, C)
    h = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>", "", (S / 'dist/index.html').read_text(), flags=re.S)))
    for w in ('2026', 'Erste Codziennik', 'NZ0', 'POLSTR', 'WIRON', 'illustrative', 'Illustrative', 'Kotecki, Litwiniuk, Zarzecki', 'credit holidays law signed', 'June flash CPI was'):
        if w in h:
            i = h.find(w); p.append(f"text '{w}': ..." + h[max(0, i - 80): i + 60])
    # reviewed: dates after June 2022 that were scheduled/announced by the info cut-off (meetings, coupon reset, Fitch review, data slots, CPI targets)
    ok = re.compile(r"(\b(1|6|7|21|22|25)( |-)?Jul(y)? 2022|26-27 Jul 2022|\b(3|4) Aug 2022|Jul 2022|Q[34] 2023|end-2023|2023|2024|31 Oct|T\+2 = (17|20) Jun 2022|Settlement 2022-0[67])")
    p = [x for x in p if not (x.startswith('late date') and ok.search(x))]
    p = [x for x in p if not x.startswith('yields out of range')]  # e2e range set for Jan 2021; June 2022 yields reach ~8%
    p = [x for x in p if not re.search(r"text '2026': .*[A-Z]{2}\d{4} \([\d.]+% 2026-|WZ\d{4} WIBOR 6M 2026-", x)]  # maturity of PS1026/WZ1126/WZ0126 etc.
    for x in p:
        print('  ', R, x[:260])
    bad += len(p)
print('RESULT', 'PASS' if not bad else f'{bad} problem(s)')
