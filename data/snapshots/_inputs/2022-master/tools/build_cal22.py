import json, datetime as dt, glob, os
M = '/home/user/Polish_FixedIncome/data/snapshots/_inputs/2022-master/'
days = {}
for f in sorted(glob.glob('dl/bondspot/*.json')):
    d = json.load(open(f)); days[d['date']] = bool(d['fixing'])
c21 = json.load(open('/home/user/Polish_FixedIncome/data/snapshots/_inputs/2021-master/calendar_2021.json'))
S = sorted(set(c21['fixing_sessions']) | {d for d, v in days.items() if v})
nons = sorted(set(c21['nonsession_weekdays']) | {d for d, v in days.items() if not v})
D = dt.date.fromisoformat
def tz(d): return 'CET' if d < dt.date(2022, 3, 27) or d >= dt.date(2022, 10, 30) else 'CEST'
def ny_gap(d):
    us = dt.date(2022, 3, 13) <= d < dt.date(2022, 11, 6); eu = tz(d) == 'CEST'
    return 6 if us == eu else 5
rows = []
Rs = [s for s in S if '2022-01-03' <= s <= '2022-06-30']
roles = {'2022-01-31': 'entry seed for February (M02)', '2022-02-28': 'entry seed for March (M03)', '2022-03-31': 'entry seed for April (M04)',
         '2022-04-29': 'entry seed for May (M05)', '2022-05-31': 'entry seed for June (M06)'}
for R in Rs:
    i = S.index(R); C = S[i - 1]; I = (D(R) - dt.timedelta(days=1)).isoformat()
    rows.append(dict(R=R, weekday=D(R).strftime('%a'), C=C, I=I + ' 23:59', window_from=S[i - 1] if S[i-1] >= '2022-01-03' else '2021-12-30',
                     window_to=I, T2_from_R=S[i + 2], tz_R=tz(D(R)), ny_warsaw_gap_h=ny_gap(D(C)), month=R[:7], role=roles.get(R)))
# window_from = previous report date R-1 (= previous session); for 2022-01-03 the previous report is 2021-12-30
for k, r in enumerate(rows):
    r['window_from'] = rows[k - 1]['R'] if k else '2021-12-30'
cal = dict(_source="Polish session calendar for the H1 2022 reports, derived from the Treasury BondSpot Poland fixing archive (https://www.bondspot.pl/fixing_obligacji?date=YYYYMMDD, fetched 10 Dec 2026; a weekday with an empty fixing table = no session). R = report date (pre-open), C = previous session close, I = 23:59 Warsaw on the evening before R, window = publication dates window_from..window_to (Warsaw) new for R (window_from = previous report date). T2_from_R = second session after R. Warsaw CET (UTC+1) until Sun 27 Mar 2022 02:00, CEST (UTC+2) until Sun 30 Oct 2022 03:00; ny_warsaw_gap_h at C (US DST 13 Mar - 6 Nov 2022, so C dates 14-25 Mar 2022 have a 5h gap). January 2022 chains from the 2021 report 2021-12-30 (C 2021-12-29); entry seeds for M02-M06 are the last report of the previous month (role field). fixing_sessions covers 24 Aug 2020 - 14 Oct 2022 (sessions after 30 Jun 2022 only for T+2 and hindsight horizons). Holidays and central-bank meeting schedules as scheduled at the start of 2022 or when first announced, with the schedule's publication date where found (dates only, no outcomes); see research/notes_calendar.md.",
           reports=rows, nonsession_weekdays=[d for d in nons if d >= '2021-01-01'], fixing_sessions=[s for s in S if s >= '2020-08-24'],
           tbsp_index_close=None, tbsp_index_close_note="Not provided: the 'Wartosc' figure on the BondSpot fixing page is the CURRENT TBSP.Index value (page sidebar, the same on every historical date), not the close of that date; the 2021 master's tbsp_index_close / fixing_history _tbsp (2263.31 on every date) carry this artefact. The engine ignores _tbsp (pit_snapshot sets it to None). H1 2022 _tbsp values in fixing_history are null.")
old = json.load(open(M + 'calendar_2022H1.json')) if os.path.exists(M + 'calendar_2022H1.json') else {}
for k in ('holidays', 'cb_meetings'):
    cal[k] = old.get(k, 'pending (session D research in progress)')
json.dump(cal, open(M + 'calendar_2022H1.json', 'w'), indent=1, ensure_ascii=False)
from collections import Counter
print(len(rows), Counter(r['month'] for r in rows), [r for r in nons if r >= '2021-12-01'])
print(rows[0]); print([ (r['R'],r['ny_warsaw_gap_h']) for r in rows if r['ny_warsaw_gap_h']!=6])
