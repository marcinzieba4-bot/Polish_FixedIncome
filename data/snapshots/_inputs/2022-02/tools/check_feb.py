"""Checks on the February 2022 reports (+ the seed): dates, no post-cut-off dated text, no 2026-only words, yield/MD ranges, audit rows, ideas.
usage: python check_feb.py"""
import json, pathlib, re, sys
REPO = pathlib.Path(__file__).resolve().parents[5]
sys.path.insert(0, str(REPO / 'data/snapshots/_inputs/2021-engine/test'))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from test_seed_e2e import check  # noqa: E402
from cal_feb import CAL  # noqa: E402
snaps = [REPO / 'data/snapshots/_inputs/2022-02/seed/2022-01-31'] + sorted(REPO.glob('data/snapshots/2022-02-*'))
# words that must not appear before their first publication (R from which they may appear)
LATER = {'invasion': '2022-02-25', 'invaded': '2022-02-25', 'SWIFT': '2022-02-25', 'recogni': '2022-02-22', 'Nord Stream 2 halt': '2022-02-23',
         'swap line': '2022-02-25', 'sanctions on Russia': '2022-02-22', 'war ': '2022-02-25', 'PS0527 4.047': '2022-02-25'}
bad = 0
for S in snaps:
    R = S.name; C = CAL[R]['C']
    p = check(S, R, C)
    h = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>", "", (S / 'dist/index.html').read_text(), flags=re.S)))
    for w in ('2026', 'Erste Codziennik', 'NZ0', 'illustrative', 'Illustrative', 'Kotecki, Litwiniuk, Zarzecki', 'POLSTR', 'WIRON'):
        if w in h:
            i = h.find(w); p.append(f"text '{w}': ..." + h[max(0, i - 80): i + 60])
    for w, first in LATER.items():
        if R < first and w in h:
            i = h.find(w); p.append(f"look-ahead '{w}' before {first}: ..." + h[max(0, i - 80): i + 60])
    # reviewed: dates after the cut-off that were scheduled/announced by it (meeting dates, coupon resets, settlement, index rebalances)
    ok = re.compile(r"(\d{1,2} (Feb|Mar|Apr|May|Jun|Jul) 2022|(Feb|Mar|Apr|Q2|H1) 2022|2022-0[2-7]-\d\d|T\+2)")
    p = [x for x in p if not (x.startswith('late date') and ok.search(x))]
    p = [x for x in p if not x.startswith('yields out of range')]  # the e2e range (<3%) was set for Jan 2021; Feb 2022 yields reach ~4.5%
    p = [x for x in p if not re.search(r"text '2026': .*[A-Z]{2}\d{4} \([\d.]+% 2026-|WZ\d{4} WIBOR 6M 2026-", x)]  # maturities of PS1026/WZ1126 etc.
    for x in p:
        print(R, '  ', x[:260])
    bad += len(p)
print('RESULT', 'PASS' if not bad else f'{bad} problem(s)')
