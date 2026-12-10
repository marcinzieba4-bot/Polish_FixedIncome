"""Extract exclusively dated close tables from Santander Codziennik (Erste archive)."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import urljoin

from bs4 import BeautifulSoup

ARCHIVE = 'https://www.erste.pl/serwis-ekonomiczny/codziennik/archiwum'
IRS_TENORS = ('1L', '2L', '3L', '4L', '5L', '8L', '10L')
WIBOR_TENORS = ('O/N', 'T/N', 'SW', '2W', '1M', '3M', '6M', '1Y')
FRA_TENORS = ('1x4', '3x6', '6x9', '9x12', '3x9', '6x12')
NUM = r'[+−-]?\d+(?:[.,]\d+)?'


def download(url, path):
    if path.exists():
        return
    temp = path.with_suffix('.partial')
    subprocess.run(['curl', '-fLsS', '--max-time', '35', '--retry', '2',
                    '-A', 'Mozilla/5.0', '-o', str(temp), url], check=True)
    temp.rename(path)


def listing(path, start, end):
    download(ARCHIVE, path)
    soup = BeautifulSoup(path.read_text(encoding='utf-8'), 'lxml')
    issues = {}
    for box in soup.select('.item-box[data-item-group-id]'):
        day_text = box.select('.economic_service_list_of_documents_with_filter__date span')
        if not day_text or not re.fullmatch(r'\d{2}-\d{2}-\d{4}', day_text[-1].text.strip()):
            continue
        issue_date = datetime.strptime(day_text[-1].text.strip(), '%d-%m-%Y').date()
        if not start <= issue_date <= end:
            continue
        url = urljoin(ARCHIVE, box.a['href'])
        stamp = re.search(r'/time(\d{14})/download', url)
        issues[issue_date.isoformat()] = {
            'source': url,
            'publication_date': issue_date.isoformat(),
            'archive_stamp': datetime.strptime(stamp[1], '%Y%m%d%H%M%S').isoformat() if stamp else None,
        }
    return dict(sorted(issues.items()))


def soft(text):
    """Some archival PDFs have letter-spaced headings."""
    return r'[ \t]*'.join(re.escape(c) for c in text if c != ' ')


def portion(text, start, end=None):
    first = re.search(r'^\s*' + soft(start), text, flags=re.MULTILINE | re.IGNORECASE)
    if not first:
        raise ValueError(f'Cannot locate heading: {start}')
    rest = text[first.end():]
    if end is None:
        return rest
    return re.split(r'^\s*' + soft(end), rest, maxsplit=1, flags=re.MULTILINE | re.IGNORECASE)[0]


def number(value):
    return float(value.replace('−', '-').replace(',', '.'))


def rows(text, names, count):
    result = {}
    for name in names:
        pattern = r'^[ \t]*' + soft(name) + r'[ \t]+(' + r')[ \t]+('.join([NUM] * count) + r')(?:[ \t]|$)'
        row = re.search(pattern, text, flags=re.MULTILINE | re.IGNORECASE)
        if not row:
            raise ValueError(f'Cannot locate parsed row: {name}')
        result[name] = [number(value) for value in row.groups()]
    return result


def columns(data, position):
    return {key: values[position] for key, values in data.items()}


def parse(path, issue):
    body = subprocess.run(['pdftotext', '-layout', str(path), '-'], check=True,
                          stdout=subprocess.PIPE, text=True).stdout
    rate_table = portion(body, 'Rynek stopy procentowej')
    head = re.match(r'[ \t]*(\d{2})\s*([./-])\s*(\d{2})\s*\2\s*(\d{4})', rate_table)
    if not head:
        raise ValueError('Missing prior-close date at the rate table heading')
    calendar_date = date(int(head[4]), int(head[3]), int(head[1])).isoformat()
    irs = rows(portion(rate_table, 'Stawki IRS', 'Stawki WIBOR'), IRS_TENORS, 6)
    wibor_rows = rows(portion(rate_table, 'Stawki WIBOR', 'Stawki FRA'), WIBOR_TENORS, 2)
    fra_rows = rows(portion(rate_table, 'Stawki FRA', 'Miary ryzyka fiskalnego'), FRA_TENORS, 2)
    dated = {
        'market_cutoff': calendar_date,
        'table_heading': head[0].strip(),
        'irs': {currency: {key[:-1]: value for key, value in columns(irs, index).items()}
                for currency, index in (('PLN', 0), ('USD', 2), ('EUR', 4))},
        'irs_change_bp': {currency: {key[:-1]: value for key, value in columns(irs, index).items()}
                         for currency, index in (('PLN', 1), ('USD', 3), ('EUR', 5))},
        'wibor': {key.lower().replace('/', ''): value for key, value in columns(wibor_rows, 0).items()},
        'wibor_change_bp': {key.lower().replace('/', ''): value for key, value in columns(wibor_rows, 1).items()},
        'fra': columns(fra_rows, 0),
        'fra_change_bp': columns(fra_rows, 1),
    }
    try:
        risk = rows(portion(rate_table, 'Miary ryzyka fiskalnego'), ('Polska',), 4)['Polska']
        dated.update(cds5y=risk[0], pl_bund_10y=risk[2])
    except ValueError:
        dated.update(cds5y=None, pl_bund_10y=None)
    bench_table = portion(rate_table, 'Obligacje na rynku', 'Stawki IRS')
    benchmark = re.findall(r'^[ \t]*([A-Z]{2}\d{4})\s*\((2L|5L|10L)\)\s+(' + NUM + r')\s+(' + NUM + ')',
                           bench_table, flags=re.MULTILINE)
    dated['polgb_benchmarks'] = {tenor[:-1]: {'ticker': ticker, 'yield': number(yield_), 'change_bp': number(chg)}
                                for ticker, tenor, yield_, chg in benchmark}
    if calendar_date >= issue['publication_date']:
        raise ValueError(f'Closing table {calendar_date} is not earlier than issue {issue["publication_date"]}')
    return dict(issue, **dated)


def extract(args):
    args.cache.mkdir(parents=True, exist_ok=True)
    issues = listing(args.archive or args.cache / 'archive.html', args.start, args.end)
    if not issues:
        raise ValueError('Archive yielded zero issues in the requested date range')

    def read(item):
        day, issue = item
        pdf = args.cache / f'{day}.pdf'
        try:
            download(issue['source'], pdf)
            row = parse(pdf, issue)
        except (ValueError, subprocess.CalledProcessError) as error:
            return day, dict(issue, error=str(error))
        return day, row

    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        data = dict(executor.map(read, issues.items()))
    previous = None
    for day, row in data.items():
        if 'error' in row:
            print(f'{day}: {row["error"]}')
            continue
        same_pln_rates = (previous is not None and row['irs']['PLN'] == previous['irs']['PLN']
                          and row['fra'] == previous['fra'])
        if same_pln_rates:
            row['identical_to_issue'] = previous['publication_date']
            print(f'{day}: repeated rates table from {previous["publication_date"]} (label {row["market_cutoff"]})')
        previous = row
    args.output.parent.mkdir(exist_ok=True, parents=True)
    args.output.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    valid = sum('error' not in row for row in data.values())
    print(f'{valid}/{len(data)} issues parsed into {args.output}')
    if valid != len(data):
        raise SystemExit(1)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('start', type=date.fromisoformat)
    cli.add_argument('end', type=date.fromisoformat)
    cli.add_argument('output', type=Path)
    cli.add_argument('--cache', type=Path, required=True)
    cli.add_argument('--archive', type=Path)
    cli.add_argument('--workers', type=int, default=3)
    extract(cli.parse_args())
