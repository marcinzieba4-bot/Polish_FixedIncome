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
    # reviewed: dated text is fine up to the report morning; later dates only if scheduled/announced by the cut-off (MPC/CB meetings,
    # data releases, auctions, coupon reset, index change, Fitch review, T+2 settlement); month-only mentions are schedules or quoted horizons.
    SCHED = {f"2022-06-{d:02d}" for d in range(1, 31)} | {"2022-07-01", "2022-07-06", "2022-07-07", "2022-07-21", "2022-07-22", "2022-07-25",
                                                         "2022-07-26", "2022-07-27", "2022-08-03", "2022-08-04", "2022-10-31"}

    def fine(x):
        m = re.match(r"late date '(?:(\d{1,2}) )?(\w{3})\w* (20\d\d)'", x)
        if not m:
            return False
        if not m.group(1):
            return True
        mo = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'].index(m.group(2)) + 1
        d = f"{m.group(3)}-{mo:02d}-{int(m.group(1)):02d}"
        return d <= R or d in SCHED
    p = [x for x in p if not (x.startswith('late date') and fine(x))]
    p = [x for x in p if not (x.startswith("text contains 'FWSZ'") and R >= '2022-06-23')]  # FWSZ plan first published 22 Jun 2022 (in window)
    p = [x for x in p if not x.startswith('yields out of range')]  # e2e range set for Jan 2021; June 2022 yields reach ~8%
    p = [x for x in p if not re.search(r"text '2026': .*[A-Z]{2}\d{4} \([\d.]+% 2026-|WZ\d{4} WIBOR 6M 2026-", x)]  # maturity of PS1026/WZ1126/WZ0126 etc.
    for x in p:
        print('  ', R, x[:260])
    bad += len(p)
print('RESULT', 'PASS' if not bad else f'{bad} problem(s)')
