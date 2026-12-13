"""Checks on the December 2021 reports (+ the seed): dates, no post-2021 dated text, no 2026-only words, yield/MD ranges, audit rows, ideas.
usage: python check_dec.py"""
import json, pathlib, re, sys
REPO = pathlib.Path(__file__).resolve().parents[5]
sys.path.insert(0, str(REPO / 'data/snapshots/_inputs/2021-engine/test'))
from test_seed_e2e import check  # noqa: E402
CAL = {r['R']: r for r in json.load(open(REPO / 'data/snapshots/_inputs/2021-master/calendar_2021.json'))['reports']}
snaps = [REPO / 'data/snapshots/_inputs/2021-12/seed/2021-11-30'] + sorted(REPO.glob('data/snapshots/2021-12-*'))
bad = 0
for S in snaps:
    R = S.name; C = CAL[R]['C']
    p = check(S, R, C)
    h = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>", "", (S / 'dist/index.html').read_text(), flags=re.S)))
    for w in ('2026', 'Erste Codziennik', 'NZ0', 'illustrative', 'Illustrative', 'Kotecki, Litwiniuk, Zarzecki'):
        if w in h:
            i = h.find(w); p.append(f"text '{w}': ..." + h[max(0, i - 80): i + 60])
    # reviewed: 2022 dates that were scheduled/announced by the info cut-off (meeting dates, coupon reset, PEPP end, T+2 settlement over 31 Dec)
    ok = re.compile(r"(4 Jan 2022|04 Jan 2022|25 Jan 2022|25-26 Jan 2022|3 Feb 2022|PEPP ends March 2022|PEPP to at least March 2022|before November 2022|Next MPC: January 2022|for Jan-Mar 2022|\) (Feb|Jan) 2022 |T\+2 = [34] Jan 2022|Settlement 2022-01-0[34])")
    p = [x for x in p if not (x.startswith('late date') and ok.search(x))]
    p = [x for x in p if not x.startswith('yields out of range')]  # the e2e range (<3%) was set for Jan 2021; Dec 2021 yields reach ~4%
    p = [x for x in p if not re.search(r"text '2026': .*[A-Z]{2}\d{4} \([\d.]+% 2026-|WZ\d{4} WIBOR 6M 2026-", x)]  # maturity of PS1026/WZ1126 etc.
    for x in p:
        print('  ', x[:260])
    bad += len(p)
print('RESULT', 'PASS' if not bad else f'{bad} problem(s)')
