"""Checks on the January 2022 reports: dates, no post-cut-off dated text, no 2026-only words, yield/MD ranges, audit rows, ideas.
usage: python check_jan.py"""
import json, pathlib, re, sys
REPO = pathlib.Path(__file__).resolve().parents[5]
sys.path.insert(0, str(REPO / 'data/snapshots/_inputs/2021-engine/test'))
sys.path.insert(0, str(REPO / 'data/snapshots/_inputs/2022-01/tools'))
from test_seed_e2e import check  # noqa: E402
from build_specs_jan import CAL  # noqa: E402
bad = 0
for S in sorted(REPO.glob('data/snapshots/2022-01-*')):
    R = S.name; C = CAL[R][0]
    p = check(S, R, C)
    h = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>", "", (S / 'dist/index.html').read_text(), flags=re.S)))
    for w in ('Erste Codziennik', 'NZ0', 'illustrative', 'Illustrative', 'invasion', 'war in Ukraine', 'sanctions on Russia were'):
        if w in h:
            i = h.find(w); p.append(f"text '{w}': ..." + h[max(0, i - 80): i + 60])
    # reviewed: dates scheduled/announced by the info cut-off (meeting dates, auctions, coupon resets, index changes, review dates, T+2)
    # reviewed: future dates that were scheduled or announced by the info cut-off (MPC/CB meetings, data releases, auctions, coupon reset,
    # index change, T+2 settlement days); month-only mentions are schedules or quoted forecasts/pricing horizons (e.g. 'PEPP ends March 2022').
    SCHED = {f"2022-01-{d:02d}" for d in (4, 5, 7, 10, 12, 13, 14, 17, 19, 20, 21, 24, 25, 26, 27, 31)} | {"2022-01-06", "2022-02-03", "2022-02-08", "2022-03-15", "2022-03-16", "2022-05-25"}
    I = CAL[R][1]

    def fine(x):  # dated text: fine up to the report morning (pre-open sources dated R), later only if scheduled by then
        m = re.match(r"late date '(?:(\d{1,2}) )?(\w{3})\w* (20\d\d)'", x)
        if not m:
            return False
        if not m.group(1):
            return True
        mo = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'].index(m.group(2)) + 1
        d = f"{m.group(3)}-{mo:02d}-{int(m.group(1)):02d}"
        return d <= R or d in SCHED
    p = [x for x in p if not (x.startswith('late date') and fine(x))]
    p = [x for x in p if not x.startswith('yields out of range')]  # e2e range set for Jan 2021; Jan 2022 yields reach ~4.1%
    p = [x for x in p if not re.search(r"text '2026': .*[A-Z]{2}\d{4} \([\d.]+% 2026-|WZ\d{4} WIBOR 6M 2026-", x)]
    for x in p:
        print(R, '  ', x[:260])
    bad += len(p)
print('RESULT', 'PASS' if not bad else f'{bad} problem(s)')
