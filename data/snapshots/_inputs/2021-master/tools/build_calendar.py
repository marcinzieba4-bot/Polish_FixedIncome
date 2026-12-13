import json, datetime as dt
B = json.load(open('bonds_tmp.json'))
S = B['sessions'] + ['2022-01-03', '2022-01-04', '2022-01-05']
D = lambda s: dt.date.fromisoformat(s)
def tz(d):
    return 'CET' if d < dt.date(2021, 3, 28) or d >= dt.date(2021, 10, 31) else 'CEST'
def ny_gap(d):
    us_dst = dt.date(2021, 3, 14) <= d < dt.date(2021, 11, 7)
    return (6 if tz(d) == 'CEST' else 6) if us_dst == (tz(d) == 'CEST') else 5
rows = []
Rs = [s for s in S if '2020-12-30' <= s <= '2021-12-30']
prevI = None
for R in Rs:
    i = S.index(R); C = S[i - 1]
    I = (D(R) - dt.timedelta(days=1)).isoformat()
    pr = S[i - 1]  # previous report date = previous session
    wfrom = D(pr).isoformat()  # day after previous report's I (= previous R - 1 day) is previous R itself
    rows.append(dict(R=R, weekday=D(R).strftime('%a'), C=C, I=I + ' 23:59', window_from=wfrom, window_to=I,
                     T2_from_R=S[i + 2], tz_R=tz(D(R)), ny_warsaw_gap_h=ny_gap(D(C)),
                     role=('entry seed for January (last 2020 report)' if R == '2020-12-30' else None)))
nonsess = [d for d in (json.load(open('nonsess.json')))]
json.dump(dict(rows=rows, nonsession_weekdays=nonsess), open('calendar_tmp.json', 'w'), indent=1)
for r in rows[:4] + rows[-3:]: print(r)
print(len(rows))
