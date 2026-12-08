"""Shared helpers for the June 2021 month session (M06): calendar, paths, quasi rows from the master."""
import datetime as dt
import json
import pathlib

REPO = pathlib.Path(__file__).resolve().parents[5]
SP = pathlib.Path('/tmp/claude-0/s/315787740160/scratchpad')
MASTER = REPO / 'data/snapshots/_inputs/2021-master'
MON = REPO / 'data/snapshots/_inputs/2021-06'
RES = MON / 'research'
ENTRY = ('2021-05-31', '2021-05-28', '2021-05-30', '28-30 May')
DAYS = [('2021-06-01', '2021-05-31', '2021-05-31', '31 May'), ('2021-06-02', '2021-06-01', '2021-06-01', '1 Jun'),
        ('2021-06-04', '2021-06-02', '2021-06-03', '2-3 Jun'), ('2021-06-07', '2021-06-04', '2021-06-06', '4-6 Jun'),
        ('2021-06-08', '2021-06-07', '2021-06-07', '7 Jun'), ('2021-06-09', '2021-06-08', '2021-06-08', '8 Jun'),
        ('2021-06-10', '2021-06-09', '2021-06-09', '9 Jun'), ('2021-06-11', '2021-06-10', '2021-06-10', '10 Jun'),
        ('2021-06-14', '2021-06-11', '2021-06-13', '11-13 Jun'), ('2021-06-15', '2021-06-14', '2021-06-14', '14 Jun'),
        ('2021-06-16', '2021-06-15', '2021-06-15', '15 Jun'), ('2021-06-17', '2021-06-16', '2021-06-16', '16 Jun'),
        ('2021-06-18', '2021-06-17', '2021-06-17', '17 Jun'), ('2021-06-21', '2021-06-18', '2021-06-20', '18-20 Jun'),
        ('2021-06-22', '2021-06-21', '2021-06-21', '21 Jun'), ('2021-06-23', '2021-06-22', '2021-06-22', '22 Jun'),
        ('2021-06-24', '2021-06-23', '2021-06-23', '23 Jun'), ('2021-06-25', '2021-06-24', '2021-06-24', '24 Jun'),
        ('2021-06-28', '2021-06-25', '2021-06-27', '25-27 Jun'), ('2021-06-29', '2021-06-28', '2021-06-28', '28 Jun'),
        ('2021-06-30', '2021-06-29', '2021-06-29', '29 Jun')]
ALL = [ENTRY] + DAYS
CUT = {r: c for r, c, i, w in ALL}
INFO = {r: i for r, c, i, w in ALL}
WIN = {r: w for r, c, i, w in ALL}


def dmy(d):
    d = dt.date.fromisoformat(d)
    return f"{d.day} {d:%b %Y}"


def load(p):
    return json.load(open(p))


def quasi_rows(C, I):
    """Fixed-coupon FPC/PFR lines listed on Catalyst by C, outstanding = last cumulative size published by I (quasi_inputs convention)."""
    QM = load(MASTER / 'quasi_master.json')
    rows = []
    for l in QM['lines']:
        if l['coupon_type'] != 'fixed' or l['maturity'] <= C or not l.get('catalyst_listing') or l['catalyst_listing'] > C:
            continue
        path = [p for p in l.get('outstanding_path', []) if p['published'] <= I]
        out = path[-1]['cum_bn'] if path else None
        rows.append([l['ticker'], l['isin'], float(l['coupon']), l['maturity'], out, None, '', None])
    rows.sort(key=lambda r: (not r[0].startswith('FPC'), r[3]))
    return rows


def quasi_floaters(C, I):
    QM = load(MASTER / 'quasi_master.json')
    out = []
    for l in QM['lines']:
        if l['coupon_type'] == 'fixed' or l['maturity'] <= C or not l.get('catalyst_listing') or l['catalyst_listing'] > C:
            continue
        path = [p for p in l.get('outstanding_path', []) if p['published'] <= I]
        out.append([l['ticker'], f"WIBOR 6M + {l['margin']:.2f}%", l['maturity'], path[-1]['cum_bn'] if path else None, None])
    return out
