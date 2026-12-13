"""Constant-maturity PL (BondSpot fixing yields, fixed-rate OK/PS/DS/WS lines, linear in maturity), US (Treasury) and DE (Bundesbank) rows
with [close,1D,5D,1M,3M,12M] from series dated <= C."""
import json, datetime as dt
REPO='/home/user/Polish_FixedIncome'
H=json.load(open(REPO+'/data/snapshots/_inputs/2021-master/fixing_history_2020-08-24_2021-12-30.json'))
BM=json.load(open(REPO+'/data/snapshots/_inputs/2021-master/bonds_master.json'))
MAT={b['ticker']:b['maturity'] for b in BM['bonds']}
def interp(pts,T):
    pts=sorted(pts)
    for (a,ya),(b,yb) in zip(pts,pts[1:]):
        if a<=T<=b: return ya+(yb-ya)*(T-a)/(b-a)
    return None
def pl_cm(d,T):
    row=H[d]; D=dt.date.fromisoformat(d); pts=[]
    for t,v in row.items():
        if t.startswith('_') or t[:2] not in ('OK','PS','DS','WS') or t not in MAT or not v or v[1] is None: continue
        tau=(dt.date.fromisoformat(MAT[t])-D).days/365.25
        if tau>0.75: pts.append((tau,v[1]))
    y=interp(pts,T)
    if y is None and pts and T>max(pts)[0]: y=max(pts)[1]  # beyond the longest fixed-rate line: its yield (10Y = longest line, ~9Y)
    return None if y is None else round(y,2)
def lookbacks(dates,C):
    ds=sorted(d for d in dates if d<=C); i=len(ds)-1
    Cd=dt.date.fromisoformat(C)
    def back(days):
        tgt=(Cd-dt.timedelta(days=days)).isoformat(); c=[d for d in ds if d<=tgt]; return c[-1] if c else None
    return [ds[i], ds[i-1] if i>=1 else None, ds[i-5] if i>=5 else None, back(30), back(91), back(365)]
def row(series_by_date,C,fn):
    lb=lookbacks(series_by_date,C)
    return [fn(d) if d else None for d in lb], lb
def pl_row(C):
    out={}
    for T in (2,5,10):
        v,lb=row(H,C,lambda d: pl_cm(d,T)); out[f'{T}Y']=v
    return out,lb
def us_row(K,C):
    out={}
    for T,k in ((2,'2 Yr'),(5,'5 Yr'),(10,'10 Yr')):
        v,lb=row(K['ust'],C,lambda d: K['ust'][d].get(k)); out[f'{T}Y']=v
    return out,lb
def de_row(K,C):
    out={}
    for T in (2,5,10):
        s=K['bund'][str(T)]; v,lb=row(s,C,lambda d: s[d]); out[f'{T}Y']=v
    return out,lb
if __name__=='__main__':
    K=json.load(open('/tmp/claude-0/s/601113116367/scratchpad/aug/core_full_20210830.json'))
    for C in ('2021-07-29','2021-08-30'):
        print(C,pl_row(C),us_row(K,C)[0],de_row(K,C)[0])
