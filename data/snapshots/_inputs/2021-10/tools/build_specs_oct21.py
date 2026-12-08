"""Assemble the October 2021 day specs (+ the 30 Sep 2021 entry seed spec) from the research files of this month.

usage: python build_specs_oct21.py            (writes ../specs/2021-MM-DD.json and ../seed/seed_spec_2021-09-30.json)

Market part (all values dated C = the previous Polish session):
  research/santander_daily_tables.json  Santander Bank Polska "Codziennik" (archived at erste.pl) of R morning, tables headed C:
                                        PLN IRS 1-10Y (bid), FRA, WIBOR O/N-1Y fixings of C, CDS 5Y, PL-Bund 10Y spread, 2/5/10Y benchmarks.
  research/money_markets.json           EURIBOR (Bundesbank), PRIBOR (CNB), BUBOR (MNB), NBP table A, keyed by C.
  research/curves_pap.json              cross-country 2/5/10Y closes dated C with levels 1D/5D/1M/3M/12M before (agent mkt).
  research/catalyst.json                Catalyst closes of BGK FPC and PFR lines (agent mkt).
  research/wibid.json                   WIBID fixings (agent mkt), optional.
Narrative part: research/facts_days.json (write_facts_oct21.py), merged per R (and '_all').
"""
import datetime as dt
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
M = HERE.parent
REPO = M.parents[3]
RS = M / 'research'
L = lambda f: json.load(open(RS / f)) if (RS / f).exists() else {}
DT, MM, CP, CAT, WB, FD = (L('santander_daily_tables.json'), L('money_markets.json'), L('curves_pap.json'), L('catalyst.json'),
                           L('wibid.json'), L('facts_days.json'))
CAL = [r for r in json.load(open(REPO / 'data/snapshots/_inputs/2021-master/calendar_2021.json'))['reports'] if '2021-09-30' <= r['R'] <= '2021-10-29']
SHOWN = ['Polska', 'Niemcy', 'USA', 'Wielka Brytania', 'Francja', 'Włochy', 'Hiszpania', 'Czechy', 'Węgry', 'Japonia', 'Portugalia', 'Irlandia', 'Turcja']


def dmy(d):
    d = dt.date.fromisoformat(d)
    return f"{d.day} {d:%b %Y}"


def market(R, C, I):
    d = DT[R]
    hdr = dt.date.fromisoformat(C).strftime('%d.%m.%Y')
    assert d['header'].replace('/', '.') == hdr, (R, d['header'])
    w = d['wibor']
    wb = (WB.get(C) or {})
    wibor = {'on': w['O/N'], 'tn': w['T/N'], 'sw': w['SW'], '1m': w['1M'], '3m': w['3M'], '6m': w['6M'], '1y': w['1Y'],
             'wibid': {k: wb.get(k) for k in ('on', 'tn', 'sw', '1m', '3m', '6m')},
             'src': f"WIBOR fixings of {dmy(C)} as printed in the Santander Bank Polska Codziennik of {dmy(R)} (WIBOR table headed {hdr})"
                    + (f"; WIBID: {wb['src']}" if wb.get('src') else "; WIBID not available"),
             'src_row_date': C,
             'source_label': "GPW Benchmark WIBOR fixings (as printed in the Santander Bank Polska daily of the report morning)",
             'audit_note': "WIBOR O/N, T/N, S/W and 1M-1Y fixings of the cut-off day (9M not printed)."}
    irs = dict(pillars={k: d['irs'].get(k) for k in ('1', '2', '3', '4', '5')} | {'7': None} | {k: d['irs'].get(k) for k in ('8', '10')},
               header=hdr,
               src_label=f"Refinitiv end-of-day interbank bid rates in the Santander Bank Polska daily (Codziennik) of {dmy(R)}, archived at erste.pl",
               published=f"read from the Santander Bank Polska Codziennik of {dmy(R)} (uploaded {d['upload'][11:16]}; table headed {hdr})",
               short="Refinitiv bid via the Santander daily", missing_note="7Y not available.",
               audit_note="Only the cut-off-day levels are used; bid side (~1-2bp below mid); 7Y not available.")
    fra = {k: d['fra'][k] for k in ('1x4', '3x6', '6x9', '9x12', '3x9', '6x12')}
    mm = MM[C]
    pri = mm['pribor']
    if pri is None:  # Czech holiday on C: last PRIBOR fixing before C
        Cp = max(c for c in MM if c < C and MM[c]['pribor'])
        pri = dict(MM[Cp]['pribor'], src=MM[Cp]['pribor']['src'] + f" (no fixing on {dmy(C)}, Czech holiday: {dmy(Cp)} fixing)")
    fpc = {t: dict(close=x['close'], vol=x['vol'], traded=x['traded'], last_trade_date=x.get('last_trade_date')) for t, x in (CAT.get(C) or {}).items() if x and x.get('close') is not None}
    cp = CP.get(C) or {}
    rows = cp.get('rows', {})
    pap = dict(date=f"{dmy(C)} closes ({cp.get('label', 'table built from closes dated C: Santander daily, Bundesbank, BoE, US Treasury, MoF Japan, ÁKK; no 2021 PAP/Bloomberg table exists')}; US = US Treasury {dmy(C)} curve)",
               source=cp.get('source', ''), audit_note=cp.get('audit_note', f"Only closes dated {dmy(C)} and earlier (columns 1D-12M = closes on the earlier dates). DE/UK are fitted curves (Bundesbank, BoE), FR/IT/ES/PT/IE 10Y derived from Santander spreads to Bunds; CZ not obtainable."),
               cols=["close", "1D", "5D", "1M", "3M", "12M"], url=cp.get('url', ''),
               data={k: rows[k] for k in SHOWN if k in rows}, published=cp.get('published', ''))
    b = d['bonds']
    pap_close = dict(url=f"https://www.erste.pl/regulation_file_server/download?id={d['id']}&lang=pl_PL", time=d['upload'], quote_time="close (Refinitiv bid)",
                     y2=b['2Y']['y'], y5=b['5Y']['y'], y10=b['10Y']['y'], bonds={b[k]['ticker']: b[k]['y'] for k in ('2Y', '5Y', '10Y')},
                     eurpln=d['fx']['EURPLN']['close'], usdpln=d['fx']['USDPLN']['close'],
                     note=f"Interbank benchmark yields (2Y {b['2Y']['ticker']}, 5Y {b['5Y']['ticker']}, 10Y {b['10Y']['ticker']}) and FX closes of {dmy(C)} from the Santander daily of {dmy(R)}.")
    return dict(report_date=R, market_cutoff=C, info_cutoff=I, settlement_note="normal T+2", wibor=wibor, polstr=None, irs=irs, fra=fra,
                cds5y=d['cds5y'], pl_bund_10y=d['pl_bund_10y'], euribor=mm['euribor'], pribor=pri, bubor=mm['bubor'], fx=mm['fx'], fpc=fpc,
                pap=pap, pap_close=pap_close)


def merge(spec, extra):
    for k, v in extra.items():
        spec[k] = v
    return spec


if __name__ == '__main__':
    (M / 'specs').mkdir(exist_ok=True)
    (M / 'seed').mkdir(exist_ok=True)
    for r in CAL:
        R, C, I = r['R'], r['C'], r['I'][:10]
        spec = market(R, C, I)
        merge(spec, FD.get('_all', {}))
        merge(spec, FD.get(R, {}))
        if R == '2021-09-30':  # entry seed: day spec + base block (write_facts_oct21.py puts it in facts_days['_seed'])
            spec = dict(_note="Entry seed spec of the October 2021 month (report 30 Sep 2021, C 29 Sep, I 29 Sep 23:59). Schema: _inputs/2021-engine/ENGINE_2021.md.",
                        **{k: spec[k] for k in ('report_date', 'market_cutoff', 'info_cutoff')}, info_cutoff_time="2021-09-29 23:59",
                        master="data/snapshots/_inputs/2021-master", raw="data/snapshots/_inputs/2021-10/seed/raw",
                        **{k: v for k, v in spec.items() if k not in ('report_date', 'market_cutoff', 'info_cutoff')})
            spec['base'] = FD.get('_seed', {})
            json.dump(spec, open(M / 'seed/seed_spec_2021-09-30.json', 'w'), indent=1, ensure_ascii=False)
        else:
            json.dump(spec, open(M / f'specs/{R}.json', 'w'), indent=1, ensure_ascii=False)
        print(R, C, 'irs', spec['irs']['pillars']['2'], spec['irs']['pillars']['10'], 'fra9x12', spec['fra']['9x12'], 'wibor3m', spec['wibor']['3m'],
              'fpc', len(spec['fpc']), 'pap', len(spec['pap']['data']), 'facts', 'facts' in spec)
