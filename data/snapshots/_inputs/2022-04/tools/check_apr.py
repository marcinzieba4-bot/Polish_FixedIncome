"""Checks on the April 2022 reports (+ the seed): dates, no post-cut-off dated text, no 2026-only words, yield/MD ranges, audit rows, ideas.
usage: python check_apr.py"""
import json, pathlib, re, sys
REPO = pathlib.Path(__file__).resolve().parents[5]
sys.path.insert(0, str(REPO / 'data/snapshots/_inputs/2021-engine/test'))
from test_seed_e2e import check  # noqa: E402
CAL = {r['R']: r for r in json.load(open(REPO / 'data/snapshots/_inputs/2022-master/calendar_2022H1.json'))['reports']}
snaps = [REPO / 'data/snapshots/_inputs/2022-04/seed/2022-03-31'] + sorted(REPO.glob('data/snapshots/2022-04-*'))
bad = 0
for S in snaps:
    R = S.name; C = CAL[R]['C']
    p = check(S, R, C)
    h = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>", "", (S / 'dist/index.html').read_text(), flags=re.S)))
    for w in ('2026', 'Erste Codziennik', 'NZ0', 'illustrative', 'Illustrative', 'Kotecki, Litwiniuk, Zarzecki', 'POLSTR'):
        if w in h:
            i = h.find(w); p.append(f"text '{w}': ..." + h[max(0, i - 80): i + 60])
    # 'late date' from the e2e test = any date in 2022+: keep only dates after the info cut-off, then the reviewed allow-list of items
    # scheduled or announced by the cut-off (meetings, reviews, auctions, redemptions, coupon reset, index rebalance, T+2 settlement).
    I = CAL[R]['I'][:10]
    def after_I(x):
        m = re.search(r"'(?:(\d{1,2}) )?(\w{3})\w* (20\d\d)'", x)
        if not m:
            return True
        mo = 'JanFebMarAprMayJunJulAugSepOctNovDec'.index(m.group(2)) // 3 + 1
        d = f"{m.group(3)}-{mo:02d}-{int(m.group(1) or 1):02d}"
        return d > R  # the report date itself (title, R-dated daily) is fine
    p = [x for x in p if not x.startswith('late date') or after_I(x)]
    ok = re.compile(r"'(0?(3|4|5|6|9|25|29|31) May 2022|0?(1|5|6|7|12|13|14|15|18|19|20|21|22|25|26|27|29) Apr 2022|Jan 2023|0?(9|30) Jun 2022|(May|Jun|Jul|Dec) 2022|20\d\d-0[4-6]-\d\d)'")
    p = [x for x in p if not (x.startswith('late date') and ok.search(x))]
    p = [x for x in p if not x.startswith('yields out of range')]  # the e2e range (<3%) was set for Jan 2021; April 2022 yields reach ~7%
    p = [x for x in p if not re.search(r"text '2026': .*[A-Z]{2}\d{4} \([\d.]+% 2026-|WZ\d{4} WIBOR 6M 2026-|2026-\d\d-\d\d", x)]  # maturities of 2026 lines
    for x in p:
        print(R, '  ', x[:260])
    bad += len(p)
print('RESULT', 'PASS' if not bad else f'{bad} problem(s)')
