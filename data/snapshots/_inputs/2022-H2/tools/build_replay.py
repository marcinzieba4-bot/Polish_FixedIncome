"""Merge six dated research workstreams and rebuild the H2 2022 desk reports."""
import argparse
import contextlib
import datetime as dt
import html
import io
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit


def load(path):
    return json.loads(path.read_text())


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=1, allow_nan=False) + '\n')


def week_days(first, last, holidays):
    while first <= last:
        if first.weekday() < 5 and first not in holidays:
            yield first
        first += dt.timedelta(days=1)


def market_records(root):
    records = {}
    for month in range(7, 13):
        for path in sorted((root / f'{month:02}').rglob('bondspot_????????.json')):
            current = load(path)
            date = current['date']
            assert current['quotes_date'] == date and current.get('tbsp_index') is None, path
            assert current['fixing'] and current['quotes'], path
            if date in records:
                keys = ('ticker', 'isin', 'fix_price', 'fix_yld')
                def prices(record):
                    return sorted(tuple(item[k] for k in keys) for item in record['fixing'])
                if prices(records[date]) != prices(current):
                    raise ValueError(f'Conflicting BondSpot values on {date}: {path}')
            records[date] = current
    return records


def collect(root, filename, cls):
    result = cls()
    for month in range(7, 13):
        path = root / f'{month:02}' / filename
        if path.is_file():
            obj = load(path)
            if isinstance(result, list):
                result.extend(obj)
            else:
                result.update(obj)
    return result


def pricing_bonds(date, market, master, mof_series):
    from seed_snapshot import select_bonds

    static = select_bonds(master, date, {})
    rows = {r['ticker']: r for r in static['bonds']}
    for row in market['fixing']:
        ticker = row['ticker']
        if ticker in rows or not ticker.startswith(('OK', 'PS', 'DS', 'WS')):
            continue
        terms = mof_series.get(ticker)
        if not terms or not isinstance(terms['coupon'], (float, int)):
            continue
        if terms['maturity'] <= date or not any(o[0] <= date and o[1] == 'S' for o in terms['ops']):
            continue
        if terms['isin'] != row['isin']:
            raise ValueError(f'{date}: ISIN mismatch for {ticker}')
        rows[ticker] = dict(ticker=ticker, isin=terms['isin'], maturity=terms['maturity'], coupon=terms['coupon'] * 100)
    static['_source'] += ' New H2 lines use Ministry of Finance issue terms and enter only once seen on the dated fixing.'
    static['bonds'] = sorted(rows.values(), key=lambda row: row['maturity'])
    return static


def portfolios_for(report, cutoff, master, updates, static):
    from analytics import PL_HOLIDAYS
    from pit_snapshot import ensure_replicas
    from seed_snapshot import select_index

    portfolio = select_index(master, cutoff, report, {})
    official = {}
    canonical = ('GPWB-B1Y3Y', 'GPWB-B1Y4Y', 'TBSP.Index')
    for update in updates:
        if update['effective_for_report'] > report or update['published'] >= report:
            continue
        if 'TBSP.Index' in update['indices']:
            portfolio = {**update, 'indices': {'TBSP.Index': update['indices']['TBSP.Index']}}
        official.update({k: {**v, 'effective': update['effective'], 'published': update['published'], 'source_url': update['source_url']}
                         for k, v in update['indices'].items() if k in canonical[:2]})
    if official:
        portfolio['indices'] = {**{k: official[k] for k in canonical[:2] if k in official}, 'TBSP.Index': portfolio['indices']['TBSP.Index']}
    else:
        ensure_replicas(portfolio, static['bonds'])
    effective = dt.date.fromisoformat(portfolio['effective'])
    after_effective = effective + dt.timedelta(days=1)
    next_month = (effective.replace(day=28) + dt.timedelta(days=4)).replace(day=1)
    if after_effective >= next_month or not list(week_days(after_effective, next_month - dt.timedelta(days=1), PL_HOLIDAYS)):
        after_effective = next_month
        next_month = (next_month.replace(day=28) + dt.timedelta(days=4)).replace(day=1)
    portfolio['next_rebalance'] = list(week_days(after_effective, next_month - dt.timedelta(days=1), PL_HOLIDAYS))[-1].isoformat()
    return portfolio


def trusted_market(report, cutoff, santander):
    row = santander.get(report, {})
    return row if row.get('market_cutoff') == cutoff and row.get('publication_date') <= report and not row.get('identical_to_issue') else {}


def cash_bonds(market, static, settle):
    from analytics import Bond

    fixed = {row['ticker']: row for row in market['fixing']}
    quotes = {row['ticker']: row for row in market['quotes']}
    priced = []
    for terms in static['bonds']:
        ticker = terms['ticker']
        bond = Bond(ticker, terms['isin'], terms['coupon'], dt.date.fromisoformat(terms['maturity']))
        if bond.maturity <= settle + dt.timedelta(days=7):
            continue
        fixing = fixed.get(ticker, {})
        quote = quotes.get(ticker, {})
        close = fixing.get('fix_price')
        source = 'fixing'
        if close is None and quote.get('bid') is not None and quote.get('ask') is not None:
            close = (quote['bid'] + quote['ask']) / 2
            source = 'session mid'
        if close is None:
            continue
        ytm = bond.yield_from_clean(close, settle)
        risk = bond.risk(ytm, settle)
        priced.append(dict(ticker=ticker, ttm=bond.ttm(settle), clean=close, ytm=100 * ytm, mod=risk['mod'],
                           maturity=terms['maturity'], dirty=risk['dirty'], src=source, bs_yield=fixing.get('fix_yld')))
    return priced


def index_duration(portfolio, bonds):
    lookup = {row['ticker']: row for row in bonds}
    indices = {}
    for code, index in portfolio['indices'].items():
        units = index['units']
        if not units or not units.keys() <= lookup.keys():
            continue
        weight = {ticker: qty * lookup[ticker]['dirty'] for ticker, qty in units.items()}
        indices[code] = dict(label=index['label'], mod=sum(weight[t] * lookup[t]['mod'] for t in weight) / sum(weight.values()))
    return indices


def latest(series, date):
    possible = [day for day in series if day <= date]
    return (series[max(possible)], max(possible)) if possible else (None, None)


def build_core(out, cutoff, core, interbank, wibor, row, pap, fx):
    import core_compare

    snapshot = {
        'cutoff': cutoff,
        'bund': {term: {d: v for d, v in values.items() if d <= cutoff} for term, values in core['bund'].items()},
        'ust': {d: v for d, v in core['ust'].items() if d <= cutoff},
        'estr': {d: v for d, v in core['estr'].items() if d < cutoff},
        'sofr': {d: v for d, v in core['sofr'].items() if d < cutoff},
        'pap': pap if pap and pap.get('date') == cutoff and pap.get('data') else {'date': None, 'url': None, 'data': {}},
    }
    dates = {}
    ibor = {}
    for market in ('euribor', 'pribor', 'bubor'):
        values = {d: v[market] for d, v in interbank['observations'].items() if market in v}
        ibor[market], dates[market] = latest(values, cutoff)
    if not ibor['euribor']:
        return False
    eur = ibor['euribor']
    usd, usd_date = latest(snapshot['ust'], cutoff)
    # 1Y hedges use the established covered-parity benchmark when a market
    # forward is unavailable, with the original ACT/360 adjustment.
    hedge = dict(PLN=wibor['1y'], EUR=eur['12m'] * 365 / 360, USD=usd['1 Yr'],
                 method=f'Covered interest parity on 1Y rates: WIBOR ({cutoff}), EURIBOR ({dates["euribor"]}), US Treasury ({usd_date}).')
    local_rates = {k: hedge[k] for k in ('PLN', 'EUR', 'USD')}
    if ibor['pribor']:
        local_rates['CZK'] = ibor['pribor']['1y'] * 365 / 360
    if ibor['bubor']:
        local_rates['HUF'] = ibor['bubor']['12m'] * 365 / 360
    snapshot['euribor'] = eur
    inputs = dict(money={'EUR': {**eur, 'estr': latest(snapshot['estr'], cutoff)[0]},
                         'USD': {'3m': usd['3 Mo'], 'sofr': latest(snapshot['sofr'], cutoff)[0]}},
                  hedge_rates_1y=hedge, ibor_1y=local_rates, fx=fx,
                  pap_cols={'d6': 0, 'm1': 3, 'm12': 5},
                  interbank_dates=dates,
                  eur_irs={'pillars': row['irs'].get('EUR', {})})
    dump(out / 'core_rates.json', snapshot)
    dump(out / 'core_inputs.json', inputs)
    # Today's dated bid quotes only. Historical horizon swaps are left blank
    # where a matching source has not been supplied.
    curves = {k: {'tenors': {t: [v, None, None, None] for t, v in p.items()},
                  'dates': [cutoff], 'url': row['source']}
              for k, p in row['irs'].items() if k in ('PLN', 'EUR', 'USD') and len(p) > 1}
    if 'PLN' in curves and 'EUR' in curves:
        dump(out / 'swaps.json', curves)
    with contextlib.redirect_stdout(io.StringIO()):
        core_compare.main(dt.date.fromisoformat(cutoff), out)
    return True


def build_quasi(out, master, cutoff, info, settle, catalyst):
    import quasi
    from seed_snapshot import select_quasi

    terms = select_quasi(master, cutoff, info, {})
    terms['fixed'] = [r for r in terms['fixed'] if r[3] > settle.isoformat()]
    for r in (*terms['fixed'], *terms['floaters']):
        quote = catalyst['fpc'].get(r[0], {})
        traded = quote.get('last_trade_date')
        if not traded or traded > cutoff or quote.get('close') is None:
            continue
        if len(r) == 8:
            r[5] = quote['close']
            r[6] = f"Catalyst close {traded}" + (f" (volume {quote['vol']})" if traded == cutoff else ' (stale: no new trade)')
        else:
            r[4] = quote['close']
    terms.update(duedate=cutoff,
                 lede='Indicative secondary-market spreads for dated BGK FPC and PFR terms. Catalyst is thinly traded; the table flags carried prices.',
                 sources='GPW Catalyst daily cash-market statistics and the dated 2022 BGK/PFR issue master.')
    dump(out / 'quasi_inputs.json', terms)
    with contextlib.redirect_stdout(io.StringIO()):
        quasi.main(dt.date.fromisoformat(cutoff), out)


def source_link(label, url):
    if urlsplit(url).scheme != 'https':
        raise ValueError(f'Expected an HTTPS source for {label}')
    return f'<a href="{html.escape(url, quote=True)}">{html.escape(label)}</a>'


def core_and_facts(core, cutoff, facts, window, pap, fx):
    audited = []
    for title, series, key, url in (
        ('Bund 10Y', core['bund']['10'], None, 'https://api.statistiken.bundesbank.de/'),
        ('UST 10Y', core['ust'], '10 Yr', 'https://home.treasury.gov/resource-center/data-chart-center/interest-rates'),
        ('EUR/PLN NBP table A', fx, 'EUR', 'https://api.nbp.pl/'),
        ('USD/PLN NBP table A', fx, 'USD', 'https://api.nbp.pl/'),
    ):
        value, date = latest(series, cutoff)
        if key and value:
            value = value.get(key)
        if value is not None:
            audited.append((title, value, date, url))
    for label, series, url in (
        ('€STR', core['estr'], 'https://data-api.ecb.europa.eu/'),
        ('SOFR', core['sofr'], 'https://markets.newyorkfed.org/static/docs/markets-api.html'),
    ):
        # Both are published on the following local business day. This conservative
        # cutoff keeps the observation out when publication timing is uncertain.
        value, date = latest(series, (dt.date.fromisoformat(cutoff) - dt.timedelta(days=1)).isoformat())
        if value is not None:
            audited.append((label, value, date, url))
    lines = ''.join(f'<tr><td class="l">{source_link(label, url)}</td><td>{value:.4f}</td><td>{date}</td></tr>'
                    for label, value, date, url in audited)
    articles = ''.join(
        f'<li><time>{html.escape(f["published"])}</time> · {html.escape(f["text"])} '
        f'({source_link("source", f["source"])}).</li>'
        for f in facts if window <= f['published'][:10]
    )
    comparison = ''
    if pap and pap.get('data') and pap.get('date') == cutoff:
        countries = pap['data']
        bund_10y = countries['Niemcy']['10Y'][0]
        rows = []
        for country, tenors in countries.items():
            short = '2Y' if '2Y' in tenors else '3Y'
            short_yield, five_year, ten_year = (tenors[t][0] for t in (short, '5Y', '10Y'))
            slope = (ten_year - short_yield) * 100
            spread = (ten_year - bund_10y) * 100
            rows.append(
                f'<tr><td class="l">{html.escape(country)}</td><td>{short}</td><td>{short_yield:.2f}</td>'
                f'<td>{five_year:.2f}</td><td>{ten_year:.2f}</td><td>{slope:+.0f}</td><td>{spread:+.0f}</td></tr>'
            )
        comparison = (
            '<h3>European government bond closes</h3>'
            f'<p>Closes for {cutoff} from the ' + source_link('PAP/Bloomberg table', pap['url'])
            + f', published {html.escape(pap["published"])}. '
            'Spread to Germany uses the 10Y yield from the same table.</p>'
            '<div class="tablewrap"><table class="t"><thead><tr><th>Market</th><th>Short tenor</th>'
            '<th>Short yield (%)</th><th>5Y yield (%)</th><th>10Y yield (%)</th>'
            '<th>10Y minus short (bp)</th><th>10Y vs Germany (bp)</th></tr></thead><tbody>'
            + ''.join(rows) + '</tbody></table></div>'
        )
    return (
        '<section class="card" id="dated-context"><h2>Core markets and dated releases</h2>'
        '<p>Latest verified values at the cut-off, with observation dates shown.</p>'
        '<div class="tablewrap"><table class="t"><thead><tr><th>Market input</th><th>Level</th><th>Observation date</th>'
        '</tr></thead><tbody>' + lines + '</tbody></table></div>' + comparison
        + ('<h3>New information since the previous report</h3><ul>' + articles + '</ul>' if articles else '')
        + '</section>'
    )


def fallback_page(out, engine, fact, bonds, bench, indices, supplement, why, market, funding):
    asof = fact['report_date']
    cutoff = fact['market_cutoff']
    info = fact['info_cutoff']
    tiles = ''.join(f'<li>POLGB {tenor}Y ({html.escape(row["ticker"])}) {row["ytm"]:.2f}%</li>' for tenor, row in bench.items())
    md = ''.join(f'<li>{html.escape(row["label"])} modified duration {row["mod"]:.2f}</li>' for row in indices.values())
    rows = ''.join(f'<tr><td>{html.escape(r["ticker"])}</td><td>{r["maturity"]}</td><td>{r["clean"]:.2f}</td><td>{r["ytm"]:.2f}%</td>'
                   f'<td>{r["mod"]:.2f}</td><td>{html.escape(r["src"])}</td></tr>' for r in bonds)
    rate = '' if funding is None else f'<p>Repo (funding) {funding["funding"]:.2f}% ({html.escape(funding["rule"])}).</p>'
    context = []
    if fact['policy'].get('nbp_reference') is not None:
        context.append(f'NBP reference {fact["policy"]["nbp_reference"]:.2f}%.')
    if cpi := fact['macro'].get('cpi'):
        context.append(f'Latest Polish CPI {cpi["v"]:.1f}% year on year ({html.escape(cpi.get("m", ""))}).')
    context_line = '<p>' + ' '.join(context) + '</p>' if context else ''
    body = (
        f'<header class="top"><div><h1>Polish fixed income desk — {asof}</h1>'
        f'<p class="meta">Market close {cutoff} · information through {info} · Warsaw time</p></div></header>'
        f'<div class="note"><b>Coverage.</b> {html.escape("; ".join(why))}.'
        ' Estimates that depend on the missing source are omitted.</div>'
        f'<section class="card"><h2>POLGB close and index duration</h2>{context_line}<ul>{tiles}{md}</ul>{rate}'
        '<div class="tablewrap"><table class="t"><thead><tr><th>Bond</th><th>Maturity</th><th>Clean price</th>'
        f'<th>Yield</th><th>Mod. duration</th><th>Source</th></tr></thead><tbody>{rows}</tbody></table></div></section>'
        + supplement
        + '<section class="card"><h2>Point-in-time audit</h2><p>'
        + source_link('BondSpot second fixing', market['fixing_url']) + ' · '
        + source_link('BondSpot final session', market['session_url']) + '. The current TBSP index level is excluded.</p></section>'
    )
    template = (engine / 'src' / 'template.html').read_text().split('<!--BODY-->')[0]
    template = template.replace('<title>Polish FI Desk</title>', f'<title>Polish FI Desk {asof}</title>')
    (out / 'dist').mkdir(exist_ok=True)
    (out / 'dist' / 'index.html').write_text(template + body + '</div></body></html>')


def archive_row(fact, bench, analysis, fra, funding, irs, ideas):
    benchmark = {str(tenor): (row['ticker'], row['ytm'], row.get('asw_bp')) for tenor, row in bench.items()}
    policy = fact['policy']
    carry = None
    rv = None
    if analysis.get('curve') and ideas:
        lookup = {row['ticker']: row for row in analysis['bonds']}
        carry_idea = next((x for x in ideas if x['type'] == 'carry'), None)
        if carry_idea and carry_idea['instruments']:
            top = lookup[carry_idea['instruments'][0]]
            be = top['h12']['breakeven_bp']
            if be is not None:
                carry = (top['ticker'], top['h12']['total'], round(be))
        switch = next((x for x in ideas if x['type'] == 'rv_switch'), None)
        if switch:
            sell, buy = switch['instruments']
            rv = (sell, buy, (lookup[buy]['ytm'] - lookup[sell]['ytm']) * 100)
    return dict(report=fact['report_date'], cutoff=fact['market_cutoff'], info=fact['info_cutoff'],
                md={k: v['mod'] for k, v in analysis['indices'].items()},
                md_labels=[v['label'] for v in analysis['indices'].values()], irs_src='Refinitiv via Santander' if irs else None,
                y=benchmark, nbp=policy.get('nbp_reference'), fra=fra, funding=funding['funding'] if funding else None,
                carry=carry, rv=rv, asw_idea=None)


def build(root, engine, master, output, month_filter, requested_reports=(), recovered=None):
    sys.path.insert(0, str(engine / 'src'))
    import analytics
    import auction_study
    import build_report
    from floaters_linkers import main as floater_analysis
    from pit_snapshot import repo_stats
    from seed_snapshot import select_floaters

    market = market_records(root)
    santander = collect(root, 'santander.json', dict)
    pap = load(root / 'common' / 'pap.json') if (root / 'common' / 'pap.json').is_file() else {}
    facts = sorted(collect(root, 'facts.json', list), key=lambda x: x['published'])
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import narrative
    narrative_inputs = narrative.load(root)  # dated commentary inputs; None when narrative/ holds no month files
    wibor_overrides = {}
    for path in (root / 'common' / 'wibor-supplement.json', root / '10' / 'wibor_override.json', root / '12' / 'raw' / 'wibor-year-end.json'):
        if path.is_file():
            wibor_overrides.update(load(path))
    fx = {}
    for path in sorted((root / 'common').glob('fx-q*.json')):
        for row in load(path):
            if row.get('table') == 'A' and 'rates' in row:
                fx[row['effectiveDate']] = {r['code']: r['mid'] for r in row['rates']}
    updates_file = root / 'portfolios' / 'portfolios.json'
    updates = load(updates_file) if updates_file.is_file() else []
    core = load(root / 'common' / 'core-series.json')
    interbank_path = root / 'common' / 'interbank.json'
    interbank = load(interbank_path) if interbank_path.is_file() else {}
    ops = load(root / 'common' / 'mof-operations.json')
    series = load(root / 'common' / 'mof-series.json')
    history = load(master / 'fixing_history_2020-08-24_2022-06-30.json')
    history.update({day: {'_tbsp': None, **{r['ticker']: [r['fix_price'], r['fix_yld']] for r in m['fixing']}}
                    for day, m in market.items()})
    reports = list(week_days(dt.date(2022, 7, 1), dt.date(2022, 12, 30), analytics.PL_HOLIDAYS))
    prior = dt.date(2022, 6, 30)
    summary = []
    index = []
    for report_date in reports:
        report = report_date.isoformat()
        cutoff = prior.isoformat()
        info = (report_date - dt.timedelta(days=1)).isoformat()
        previous_report = cutoff
        prior = report_date
        if month_filter and report_date.month != month_filter:
            continue
        if requested_reports and report not in requested_reports:
            continue
        if cutoff not in market:
            summary.append(dict(report=report, cutoff=cutoff, mode='missing', gaps=['verified BondSpot close absent']))
            continue
        mark = market[cutoff]
        catalyst_path = root / '08' / 'raw' / f'catalyst_{cutoff.replace("-", "")}.json'
        catalyst = load(catalyst_path) if catalyst_path.is_file() else {}
        row = trusted_market(report, cutoff, santander)
        recovery = (recovered or {}).get(report)
        if recovery:
            if row or recovery['market_cutoff'] != cutoff or not recovery.get('audit_note'):
                raise ValueError(f'Unexpected recovery override for {report}')
            row = recovery
        wibor = row.get('wibor', {})
        override = wibor_overrides.get(cutoff, {})
        if override and not wibor:
            wibor = override.get('wibor', {})
        pln = row.get('irs', {}).get('PLN', {})
        funding = repo_stats(mark['repo'], (wibor.get('tn') or wibor.get('on'), 'WIBOR T/N or O/N')) if mark['repo'] or wibor.get('tn') or wibor.get('on') else None
        static = pricing_bonds(cutoff, mark, master, series)
        portfolio = portfolios_for(report, cutoff, master, updates, static)
        # Exact present portfolio weights are required once an announced rebalance applies.
        fresh = portfolio['next_rebalance'] >= report or portfolio['effective'] >= cutoff
        settle = analytics.add_bdays(dt.date.fromisoformat(cutoff), 2)
        bonds = cash_bonds(mark, static, settle)
        eligible = [r for r in bonds if r['src'] == 'fixing' and r['ttm'] > .9]
        bench = {t: min(eligible, key=lambda r: abs(r['ttm'] - t)) for t in (2, 5, 10)}
        supported = [f for f in facts if f['published'][:10] <= info]
        latest_rate = next((f for f in reversed(supported) if 'nbp_reference' in f), {})
        latest_cpi = next((f for f in reversed(supported) if 'cpi' in f), {})
        policy = {k: latest_rate[k] for k in ('nbp_reference',) if k in latest_rate}
        fra90, w3 = row.get('fra', {}).get('9x12'), wibor.get('3m')
        fra = round((fra90 - w3) * 100) if fra90 is not None and w3 is not None else None
        if fra is not None:
            policy['pricing_text'] = f'12M FRAs price roughly {abs(fra)}bp of NBP {"hikes" if fra > 0 else "cuts"}.' if fra else '12M FRAs price no net NBP move.'
        fact = dict(report_date=report, market_cutoff=cutoff, info_cutoff=info, policy=policy,
                    macro={'cpi': {'v': latest_cpi['cpi'], 'm': latest_cpi.get('period', '')}} if latest_cpi else {},
                    calendar={'events': []}, audit=[
                        dict(input='POLGB fixing and session', as_of=cutoff, published=cutoff, source=mark['fixing_url'],
                             note='Second fixing and final session checked against document dates. Current TBSP sidebar excluded.'),
                        dict(input='Index portfolios', as_of=portfolio['effective'], published=portfolio.get('published'),
                             source=portfolio['source_url'], note='Latest verified portfolio in force and known by the information cut-off.'),
                        dict(input='MoF auctions', as_of=cutoff, published='same-day assumption',
                             source='https://www.gov.pl/web/finanse/bony-i-obligacje-hurtowe1',
                             note='Historical transaction rows only through the cut-off. Same-day release assumed where timestamp unavailable.'),
                    ])
        if recovery:
            fact['audit'].append(dict(input='PLN IRS and FRA recovery', as_of=cutoff, published=row['publication_date'],
                                      source=row['source'], note=row['audit_note']))
            basis = row.get('wibor_basis') or 'WIBOR reference-date check recorded in the recovery inputs.'
            fact['audit'].append(dict(input='WIBOR', as_of=cutoff, published=cutoff,
                                      source=row.get('wibor_source') or override.get('source') or row['source'], note=basis))
        elif row:
            fact['audit'].append(dict(input='PLN IRS, FRA and WIBOR', as_of=cutoff, published=row['publication_date'],
                                      source=row['source'], note='Only the explicitly dated prior-close table is used. Archive upload: ' + row['archive_stamp']))
        elif wibor:
            fact['audit'].append(dict(input='WIBOR', as_of=cutoff, published=cutoff, source=override.get('source', ''),
                                      note='Dated original GPW Benchmark fixings reproduced in the annual archive.'))
        if 'GPWB-B1Y3Y' in portfolio['indices']:
            short = portfolio['indices']['GPWB-B1Y3Y']
            if short['source_url'] != portfolio['source_url']:
                fact['audit'].append(dict(input='Official GPWB 1–3Y and 1–4Y launch portfolios', as_of=short['effective'],
                                          published=short['published'], source=short['source_url'],
                                          note='Starting portfolios effective at the opening of the 28 November session, weighted at the dated prior close.'))
        for topic, item in (('NBP reference', latest_rate), ('Poland CPI', latest_cpi)):
            if item:
                fact['audit'].append(dict(input=topic, as_of=item.get('period', '') or item['published'],
                                          published=item['published'], source=item['source'], note=item['text']))
        if row and interbank:
            for name, source in interbank['sources'].items():
                dates = {d: True for d, v in interbank['observations'].items() if name in v}
                fixing_date = latest(dates, cutoff)[1]
                if fixing_date:
                    fact['audit'].append(dict(input=name.upper(), as_of=fixing_date, published=fixing_date, source=source,
                                              note='Original dated benchmark observation; a historical mirror may have posted it later.'))
        if catalyst and row:
            catalyst_date = catalyst.get('market_data_date', cutoff)
            fact['audit'].append(dict(input='Catalyst BGK/PFR closes', as_of=catalyst_date, published=catalyst_date,
                                      source=catalyst['source'],
                                      note=catalyst.get('availability_note', 'Only dated trades through the close. Carried last trades are marked with their original date.')))
        if narrative_inputs:
            narrative.apply(fact, narrative_inputs, report, cutoff, info, fra_row=row.get('fra') if row else None,
                            wibor=wibor, settle=settle, holidays=analytics.PL_HOLIDAYS)
        supplement = core_and_facts(core, cutoff, supported, previous_report, pap.get(report), fx)
        out = output / 'snapshots' / report
        dump(out / 'facts.json', fact)
        dump(out / f'bondspot_{cutoff.replace("-", "")}.json', mark)
        dump(out / 'bonds_static.json', static)
        dump(out / 'index_portfolios.json', portfolio)
        good_indices = index_duration(portfolio, bonds) if fresh else {}
        gaps = []
        if not pln or not all(k in wibor for k in ('3m', '6m', '1y')):
            gaps.append('No verified same-close PLN IRS/WIBOR table')
        if not funding:
            gaps.append('Neither a usable repo trade nor a dated WIBOR funding fallback was available')
        if len(good_indices) != len(portfolio['indices']):
            gaps.append('Complete dated constituent prices or portfolio weights were unavailable')
        if not gaps:
            anchor_rows = [r for r in mark['fixing'] if r['ticker'] in {b['ticker'] for b in bonds if b['ttm'] < 1} and r['fix_yld'] is not None]
            if not anchor_rows:
                anchor_rows = [r for r in mark['fixing'] if r['ticker'] in {b['ticker'] for b in bonds if b['ttm'] < 1.5} and r['fix_yld'] is not None]
            anchor = round(sum(r['fix_yld'] for r in anchor_rows) / len(anchor_rows), 3)
            mi = dict(asof=cutoff, money_market=dict(wibor_3m=wibor['3m'], wibor_6m=wibor['6m'], wibor_1y=wibor['1y'],
                                                    funding_rate=round(funding['funding'], 3),
                                                    overnight_label=f"WIBOR O/N {wibor['on']:.2f}" if wibor.get('on') is not None else '',
                                                    repo_label=funding['rule'], source=f'BondSpot session and Santander dated table, {cutoff}'),
                      irs=dict(pillars=pln, asof=cutoff, source=row['source'],
                               short_source=f'{cutoff} (recovered prior-close data)' if recovery else f'{cutoff} (Refinitiv via Santander)'),
                      curve=dict(front_anchor=dict(tau=.25, rate=anchor, weight=.5), source='NSS fit to BondSpot; front anchor from dated short POLGB fixings'),
                      policy=policy)
            dump(out / 'market_inputs.json', mi)
            dump(out / 'fixing_history.json', {d: history[d] for d in sorted(history) if d <= cutoff})
            dump(out / 'mof_operations.json', [o for o in ops if '2020-07-09' <= o['date'] <= cutoff])
            a = analytics.build(out / f'bondspot_{cutoff.replace("-", "")}.json', dt.date.fromisoformat(cutoff), out)
            dump(out / 'analytics.json', a)
            index_bonds = {r['ticker']: r for r in a['bonds']}
            bench = {t: index_bonds[row['ticker']] for t, row in bench.items()}
            if interbank:
                context, _ = latest(fx, cutoff)
                build_core(out, cutoff, core, interbank, wibor, row, pap.get(report),
                           {'eurpln_spot': context['EUR'], 'usdpln_spot': context['USD']} if context else {})
            if catalyst:
                build_quasi(out, master, cutoff, info, settle, catalyst)
            floaters, notes = select_floaters(master, cutoff, info, {})
            dump(out / 'floaters.json', floaters)
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    floater_analysis(dt.date.fromisoformat(cutoff), out)
            except (ValueError, IndexError) as error:
                gaps.append(f'Floater/linker model unavailable ({error})')
                (out / 'fl.json').unlink(missing_ok=True)
            original = sys.argv
            try:
                sys.argv = ['auction_study.py', '--snap', str(out)]
                with contextlib.redirect_stdout(io.StringIO()):
                    auction_study.main()
            finally:
                sys.argv = original
            build_report.main(out)
            path = out / 'dist' / 'index.html'
            body = path.read_text().replace('<section class="card" id="auctions">', supplement + '<section class="card" id="auctions">', 1)
            if recovery:
                status = 'Estimated prior-close swap inputs' if recovery.get('reconstructed') else 'Recovered prior-close swap inputs'
                notice = (f'<p class="note"><b>{status}.</b> {html.escape(row["audit_note"])} '
                          f'{source_link("Source", row["source"])}.</p>')
                if fra is None:
                    observed = ', '.join(f'{tenor} at {rate:.2f}%' for tenor, rate in row.get('fra', {}).items())
                    notice += ('<p class="note">The 9x12 FRA and the NBP pricing estimate that depends on it are unavailable.'
                               + (f' Other estimated FRA points from the source chart are {html.escape(observed)}.' if observed else '')
                               + ' Swap rates between published pillars are interpolated. Asset-swap and floater metrics based on those rates are model estimates.</p>')
                body = body.replace('<nav class="toc"', notice + '<nav class="toc"', 1)
            path.write_text(body)
            mode = 'desk'
        else:
            a = {'asof': cutoff, 'bonds': bonds, 'indices': good_indices, 'market_inputs': {'irs': {}}}
            dump(out / 'analytics.json', a)
            (out / 'ideas.json').unlink(missing_ok=True)
            fallback_page(out, engine, fact, bonds, bench, good_indices, supplement, gaps, mark, funding)
            mode = 'market-close'
        if recovery and mode == 'desk' and fra is None:
            gaps.append('Prior-close 9x12 FRA unverified')
        summary.append(dict(report=report, cutoff=cutoff, mode=mode, gaps=gaps,
                            **({'swap_recovery': 'estimated' if recovery.get('reconstructed') else 'observed'} if recovery and mode == 'desk' else {})))
        ideas = load(out / 'ideas.json')['ideas'] if (out / 'ideas.json').is_file() else []
        index.append(archive_row(fact, bench, a, fra, funding, pln, ideas))
    suffix = f'-{month_filter:02}' if month_filter else ''
    dump(output / f'coverage{suffix}.json', summary)
    dump(output / f'archive-rows{suffix}.json', index)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('research', type=Path)
    parser.add_argument('engine', type=Path)
    parser.add_argument('master', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--month', type=int, choices=range(7, 13))
    parser.add_argument('--report', action='append', default=[])
    parser.add_argument('--swap-recovery', type=Path)
    args = parser.parse_args()
    default_recovery = args.research / 'common' / 'swap-recovery.json'
    recovered = load(args.swap_recovery or default_recovery) if args.swap_recovery or default_recovery.is_file() else {}
    summary = build(args.research, args.engine, args.master, args.output, args.month, args.report, recovered)
    for mode in ('desk', 'market-close', 'missing'):
        dates = [x['report'] for x in summary if x['mode'] == mode]
        print(mode, len(dates), ', '.join(dates) if mode != 'desk' else '')


if __name__ == '__main__':
    main()
