"""Quasi-sovereign rows (BGK FPC fixed, PFR) for a report from the master quasi_master.json (key `lines`, which seed_snapshot.py does not read).
Month-only workaround (2021-03): the seed gets them via base.quasi_inputs, chained days via patch_snapshot() after pit_snapshot.
Outstanding = last outstanding_path cum_bn whose publication date <= the info cut-off I and whose settlement <= T+2 is not required (issued amount)."""
import json, pathlib
REPO = pathlib.Path(__file__).resolve().parents[5]
QM = json.load(open(REPO / 'data/snapshots/_inputs/2021-master/quasi_master.json'))


def _out(l, I):
    ps = [p for p in l.get('outstanding_path', []) if (p.get('published') or p['trade_date']) <= I]
    return round(ps[-1]['cum_bn'], 3) if ps else None


def rows(C, I):
    fixed, pfr = [], []
    for l in QM['lines']:
        if l['maturity'] <= C or l['first_issue'] > C or l['coupon_type'] != 'fixed':
            continue
        if l['ticker'].startswith('FPC'):
            if l.get('catalyst_listing') and l['catalyst_listing'] <= C:
                fixed.append([l['ticker'], l['isin'], float(l['coupon']), l['maturity'], _out(l, I), None, '', None])
        else:
            pfr.append([l['ticker'], float(l['coupon']), l['maturity'], _out(l, I)])
    fixed.sort(key=lambda r: r[3]); pfr.sort(key=lambda r: r[2])
    return fixed, pfr


def dmy(d):
    import datetime as dt
    d = dt.date.fromisoformat(d); return f"{d.day} {d:%b %Y}"


def patch_snapshot(snap, spec):
    """Add newly listed FPC lines / update outstanding after pit_snapshot (prices from the spec fpc block, pit_snapshot's note rule)."""
    snap = pathlib.Path(snap); S = json.load(open(spec)); C, I = S['market_cutoff'], S['info_cutoff']
    Q = json.load(open(snap / 'quasi_inputs.json'))
    old = {r[0]: r for r in Q['fixed']}
    fixed, pfr = rows(C, I)
    for r in fixed:
        if r[0] in old:
            r[5], r[6], r[7] = old[r[0]][5], old[r[0]][6], old[r[0]][7]
        x = S['fpc'].get(r[0])
        if x and r[5] is None:
            r[5] = x['close']
            r[6] = (f"Catalyst close {dmy(C)}" + (f" on {x['vol']:g} bonds (stale: treat as indicative)" if x.get('vol') is not None and x['vol'] < 10 else "")
                    if x.get('traded', True) else f"no trade on {dmy(C)}; last Catalyst close {dmy(x['last_trade_date'])} (stale: treat as indicative)")
    Q['fixed'] = fixed; Q['pfr'] = pfr
    json.dump(Q, open(snap / 'quasi_inputs.json', 'w'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    import sys
    print(json.dumps(rows(sys.argv[1], sys.argv[2]), indent=0))
