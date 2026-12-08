"""Assemble the May 2021 day specs (market part) from the research files of this folder; merge per-day facts from
SP/may/facts_days.json (write_facts_may.py). Also writes the market part of the entry seed (R 2021-04-30) to SP/may/seed_market.json.
Sources: research/fixings.json (WIBOR/WIBID incl. O/N T/N S/W, EURIBOR, PRIBOR, BUBOR, NBP FX, Catalyst FPC/PFR closes),
research/curves_irs.json (Santander Bank Polska Codziennik IRS/FRA/CDS/PL-Bund via erste.pl; PAP FX/FI closes),
research/curves_xc.json (PAP/Bloomberg cross-country table; US = Treasury par curve, JP = MoF JGB curve).
2021 specifics: polstr null (no POLSTR); the 30 Apr 2021 TBSP.Index change is loaded by the 4 May report (C = 30 Apr);
WZ May/Nov lines reset to 0.25% on 25 May (MoF notice 20 May 12:40) -> floaters_update from the 26 May report (C = 25 May)."""
import json, datetime as dt, pathlib
HERE = pathlib.Path(__file__).resolve().parent
RES = HERE.parent / 'research'
REPO = HERE.parents[4]
SP = pathlib.Path('/tmp/claude-0/s/035869046389/scratchpad')
J = SP / 'may'
FX = json.load(open(RES / 'fixings.json'))['by_date']
IR = json.load(open(RES / 'curves_irs.json'))
XC = json.load(open(RES / 'curves_xc.json'))
FD = json.load(open(J / 'facts_days.json')) if (J / 'facts_days.json').exists() else {}
CAL = json.load(open(REPO / 'data/snapshots/_inputs/2021-master/calendar_2021.json'))['reports']
CAL = {r['R']: r for r in CAL}
MOF = json.load(open(REPO / 'data/snapshots/_inputs/2021-master/mof_operations_master.json'))
WZ_MAYNOV = ('WZ1122', 'WZ0524', 'WZ0525', 'WZ1126', 'WZ0528', 'WZ1129', 'WZ1131')


def dmy(d):
    d = dt.date.fromisoformat(d); return f"{d.day} {d:%b %Y}"


def market(R):
    C = CAL[R]['C']; I = CAL[R]['I'][:10]
    f = FX[C]; v = IR[R]; x = XC[R]
    assert v['C'] == C and x['C'] == C, (R, C, v['C'], x['C'])
    w = {k: f['wibor'][k] for k in ('on', 'tn', 'sw', '1m', '3m', '6m', '1y')}
    w['wibid'] = f['wibor']['wibid']
    w.update(src=f['wibor']['src'], src_row_date=f['wibor']['src_row_date'], src_fetched=f['wibor']['src_fetched'],
             source_label="GPW Benchmark WIBOR/WIBID fixings (2021 annual table)",
             audit_note="WIBOR O/N, T/N, S/W and 1M-1Y fixings of the cut-off day (GPW Benchmark 2021 table; cross-checked with the Santander daily).")
    s = v['irs_src']
    hdr = s.get('header_date') or dt.date.fromisoformat(C).strftime('%d.%m.%Y')
    pub = s['publisher']
    derived = hdr != dt.date.fromisoformat(C).strftime('%d.%m.%Y')
    how = (f" (tables headed {hdr}, a Polish holiday: levels = {hdr} print minus its change column, i.e. the {dmy(C)} close)" if derived else "")
    irs = dict(pillars=v['irs'], header=hdr if not derived else f"{hdr} ({dmy(C)} levels)",
               src_label=f"Refinitiv end-of-day interbank bid rates in the {pub}" + how,
               published=f"read from the {pub} (table headed {hdr})" + how,
               short='Refinitiv bid via Santander', missing_note='7Y not available.',
               side_note='Bid side, so roughly 1-2bp below mid.',
               audit_note='Only the cut-off-day levels are used; bid side (~1-2bp below mid); 7Y not available.' + how)
    pap = dict(date=f"{dmy(C)} closes ({x['published']})", source=x['source'], audit_note=x['audit_note'],
               cols=["close", "1D", "5D", "1M", "3M", "12M"], url=x['url'], data=x['data'],
               row_stamps={}, published=x['published'], flags=x.get('flags', []))
    spec = dict(report_date=R, market_cutoff=C, info_cutoff=I, settlement_note="normal T+2",
                wibor=w, polstr=None, irs=irs, fra=v['fra'], cds5y=v['cds5y'], pl_bund_10y=v['pl_bund_10y'],
                euribor=f['euribor'], pribor=f['pribor'], bubor=f['bubor'], fx=f['nbp_fx'],
                fpc={t: dict(close=q['close'], vol=q['vol'], traded=q['traded'], last_trade_date=q.get('last_trade_date')) for t, q in f['fpc'].items() if q.get('last_trade_date')},  # never-traded lines (reference price only) are listed unpriced
                pap=pap, pap_close=v['pap_close'])
    ops = [o for o in MOF if '2021-04-29' < o['date'] <= C]  # MoF results: same-day release (PAP-confirmed in the plfacts research)
    if ops:
        spec['mof_ops_add'] = ops
    if R == '2021-05-04':
        spec['index_portfolios'] = str(REPO / 'data/snapshots/_inputs/2021-master/index_portfolios_2021-04-30.json')
    if R >= '2021-05-26':
        spec['floaters_update'] = {t: {'coupon': 0.25, 'period_start': '2021-05-25'} for t in WZ_MAYNOV}
    return spec


if __name__ == '__main__':
    out = HERE.parent / 'specs'
    out.mkdir(exist_ok=True)
    days = sorted(r for r in IR if r != '2021-04-30')
    assert len(days) == 20, days
    for R in days:
        spec = market(R)
        spec.update(FD.get('_all', {}))
        spec.update(FD.get(R, {}))
        json.dump(spec, open(out / f"{R}.json", 'w'), indent=1, ensure_ascii=False)
        print(R, spec['market_cutoff'], 'irs', spec['irs']['pillars']['5'], 'fra9x12', spec['fra']['9x12'], 'facts' if R in FD else 'NO FACTS')
    J.mkdir(parents=True, exist_ok=True)
    seed = market('2021-04-30')
    json.dump(seed, open(J / 'seed_market.json', 'w'), indent=1, ensure_ascii=False)
    SB = json.load(open(J / 'seed_base.json'))  # written by write_facts_may.py
    seed.update(info_cutoff_time='2021-04-29 23:59', master='data/snapshots/_inputs/2021-master', policy=SB['policy'], facts={},
                new_facts_audit=SB['new_facts_audit'], base=SB['base'])
    (HERE.parent / 'seed').mkdir(exist_ok=True)
    json.dump(seed, open(HERE.parent / 'seed/seed_spec_2021-04-30.json', 'w'), indent=1, ensure_ascii=False)
    print('seed spec written')
