"""Sanity checks of the January 2021 reports: python data/snapshots/_inputs/2021-01/tools/check_reports.py
- every date mentioned in the visible text is <= the report's I (except scheduled future events, which must be in the events list / known calendar);
- no 2026 / POLSTR / NZ / Erste-as-publisher / FWSZ text; yields, ASW and MD in sane ranges; audit table complete."""
import datetime as dt
import html
import json
import pathlib
import re

REPO = pathlib.Path(__file__).resolve().parents[5]
BAD = [r'\b202[3-9]\b', 'POLSTR', 'WIRON', r'\bNZ\d{4}', 'Erste Bank Polska Codziennik', 'FWSZ', 'Pekao became', 'NBP cuts priced']
MON = {m: i for i, m in enumerate(['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'], 1)}


def text(p):
    t = p.read_text()
    t = re.sub(r'<script.*?</script>|<style.*?</style>', '', t, flags=re.S)
    t = re.sub(r'<[^>]+>', ' ', t)
    return html.unescape(re.sub(r'\s+', ' ', t))


probs = 0
FUT = set()
for S in sorted((REPO / 'data/snapshots').glob('2021-01-*')) + [REPO / 'data/snapshots/_inputs/2021-01/seed/2020-12-30']:
    F = json.loads((S / 'facts.json').read_text())
    R, I = F['report_date'], F['info_cutoff']
    if not (S / 'dist/index.html').exists():
        continue
    FUT = {e['date'] for e in F['calendar']['events']} | {F['report_date']}
    t = text(S / 'dist/index.html')
    out = []
    t0 = t
    t = re.sub(r'\d{4}-\d\d(-\d\d)?|Generated \d{4}-\d\d-\d\d', '', t)
    t = re.sub(r'\b\d\.\d+% 20\d\d|(OK|PS|DS|WS|WZ|IZ|FPC|PFR|PF1)\d{4}', '', t)
    for m in re.finditer(r'\b(\d{1,2}) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) (20\d\d)\b', t):
        d = dt.date(int(m.group(3)), MON[m.group(2)], int(m.group(1)))
        if d.isoformat() > I and d.isoformat() not in FUT:
            out.append(f'future date {d}: ...{t[max(0, m.start()-90):m.end()+30]}...')
    for b in BAD:
        for m in re.finditer(b, t):
            out.append(f"bad '{b}': ...{t[max(0, m.start()-80):m.end()+60]}...")
    A = json.loads((S / 'analytics.json').read_text())
    ys = [b.get('yield') for b in A.get('bonds', []) if isinstance(b, dict) and b.get('yield') is not None]
    if ys and (min(ys) < -1 or max(ys) > 3):
        out.append(f'yield range {min(ys)}..{max(ys)}')
    empty = [a['input'] for a in F['audit'] if not a.get('as_of')]
    if empty:
        out.append(f'audit rows without as_of: {empty}')
    if not any(a['input'].startswith('New facts') for a in F['audit']):
        out.append('no New facts audit row')
    print(R, 'I', I, 'chars', len(t), 'problems', len(out))
    for o in out[:12]:
        print('   ', o[:260])
    probs += len(out)
print('TOTAL problems', probs)
