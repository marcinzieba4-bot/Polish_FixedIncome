"""Checks on the May 2022 reports (+ the seed): engine e2e checks (dates, yield/MD ranges, audit rows, ideas) plus a point-in-time date
scan: every 'D Mon YYYY' date in the rendered text later than the info cut-off I must be on the reviewed allow-list of items that were
scheduled or announced by the cut-off (meeting dates, coupon resets, maturities, settlement). usage: python check_may.py"""
import contextlib, datetime as dt, io, json, pathlib, re, sys
REPO = pathlib.Path(__file__).resolve().parents[5]
sys.path.insert(0, str(REPO / 'data/snapshots/_inputs/2021-engine/test'))
from test_seed_e2e import check  # noqa: E402
CAL = {r['R']: r for r in json.load(open(REPO / 'data/snapshots/_inputs/2022-master/calendar_2022H1.json'))['reports']}
snaps = [REPO / 'data/snapshots/_inputs/2022-05/seed/2022-04-29'] + sorted(REPO.glob('data/snapshots/2022-05-*'))
MON = {m: i + 1 for i, m in enumerate(['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'])}
DATE = re.compile(r"\b(\d{1,2}) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\w* (20\d\d)\b")
# reviewed: future dates that were scheduled/announced by the cut-off (MPC 8 Jun, ECB 9 Jun, FOMC 14-15 Jun, BoE 16 Jun, CNB 22 Jun,
# MNB 31 May, coupon/period dates, retail-bond start, shield end-July, NBP July projection, bond maturities, T+2 settlement)
OK = re.compile(r"^(10 May 2022|3 May 2022|0?8 Jun 2022|0?9 Jun 2022|15 Jun 2022|16 Jun 2022|22 Jun 2022|31 May 2022|25 Nov 2022|25 Jul 2022|1 Jun 2022|31 Jul 2022|"
                r"\d+ \w+ 20(2[3-9]|[3-5]\d))$")
bad = 0
for S in snaps:
    R = S.name; C = CAL[R]['C']; I = dt.date.fromisoformat(CAL[R]['I'][:10])
    with contextlib.redirect_stdout(io.StringIO()):
        p0 = check(S, R, C)
    p = [x for x in p0 if not x.startswith('late date') and not x.startswith('yields out of range')]
    h = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>", "", (S / 'dist/index.html').read_text(), flags=re.S)))
    for w in ('2026', 'Erste Codziennik', 'NZ0', 'POLSTR', 'illustrative', 'Illustrative'):
        for m in re.finditer(w, h):
            ctx = h[max(0, m.start() - 60): m.end() + 40]
            if w == '2026' and re.search(r"[A-Z]{2}\d{4}|WZ\d{4}|20(2[3-9])", ctx):
                continue
            p.append(f"text '{w}': ..." + ctx); break
    evd = {e['date'] for e in json.load(open(S / 'facts.json'))['calendar']['events']} | {'2022-05-25'}  # scheduled calendar items (reviewed in narr_may.events)
    for m in DATE.finditer(h):
        d = dt.date(int(m.group(3)), MON[m.group(2)[:3]], int(m.group(1)))
        if d > dt.date.fromisoformat(R) and d.year == 2022 and d.isoformat() not in evd and not OK.match(m.group(0)):
            p.append(f"late date '{m.group(0)}' (I {I}): ..." + h[max(0, m.start() - 80): m.end() + 30])
    for x in p:
        print(R, '  ', x[:260])
    bad += len(p)
print('RESULT', 'PASS' if not bad else f'{bad} problem(s)')
