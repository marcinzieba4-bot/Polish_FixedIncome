"""Stage targeted revisions to the published H2 reports and archive."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import sys


def load(path):
    return json.loads(path.read_bytes())


def links(markup):
    return set(re.findall(r"""href=['"](/polishfi/\d{4}-\d\d-\d\d)['"]""", markup))


def stage(engine, original, recovery, live):
    sys.path.insert(0, str(engine.resolve() / 'src'))
    import build_archive

    published_rows = load(original / 'archive-rows.json')
    published_coverage = load(original / 'coverage.json')
    revised_rows = {r['report']: r for r in load(recovery / 'archive-rows.json')}
    revised_coverage = {r['report']: r for r in load(recovery / 'coverage.json')}
    old_rows = {r['report']: r for r in published_rows}
    old_coverage = {r['report']: r for r in published_coverage}
    assert revised_rows.keys() == revised_coverage.keys()
    assert all(old_coverage[date]['mode'] == 'market-close' and row['mode'] == 'desk'
               for date, row in revised_coverage.items())
    dates = sorted(old_rows)
    rows = [revised_rows.get(date, old_rows[date]) for date in dates]
    coverage = [revised_coverage.get(date, old_coverage[date]) for date in dates]

    archive = live.read_text()
    h2 = '<section class="year" id="y2022">'
    start = archive.index(h2)
    end = archive.index('<section class="year" id="y2021">', start)
    assert 'July–December 2022' in archive[start:end]
    assert links(archive[start:end]) == {f'/polishfi/{d}' for d in dates}, 'The live 2022 section gained other reports'
    estimate_count = sum(r.get('swap_recovery') == 'estimated' for r in coverage)
    remaining = sum(r['mode'] == 'market-close' for r in coverage)
    missing_fra = sum('Prior-close 9x12 FRA unverified' in r['gaps'] for r in coverage)
    build_archive.YEAR_NOTE['2022'] = (
        'Each report uses the prior Warsaw market close. The 1–3Y and 1–4Y durations use TBSP replicas through '
        '25 November and the official GPW Benchmark portfolios from 28 November. '
        f'{estimate_count} reports use historical swap estimates, marked with an asterisk next to the date. '
        'Each report identifies the source, method and which inputs are estimated.'
        + (f' {missing_fra} reports leave the 9x12 FRA pricing cell blank because the source did not contain that tenor.' if missing_fra else '')
        + (f' {remaining} market-close reports retain gaps where the swap curve could not be verified.' if remaining else '')
    )
    section = build_archive.year_section('2022', rows).replace('2022 series <span', 'July–December 2022 <span', 1)
    for date, row in revised_coverage.items():
        if row.get('swap_recovery') == 'estimated':
            label = build_archive.dmy(date, False)
            anchor = f"<a href='/polishfi/{date}'>{label}</a>"
            assert anchor in section
            section = section.replace(anchor, f"<a href='/polishfi/{date}'>{label}</a><span title='Includes estimated swap inputs'>*</span>", 1)
    combined = archive[:start] + section + '\n' + archive[end:]
    assert links(combined) == links(archive)
    output = recovery / 'site' / 'polishfi'
    index = output / 'archive' / 'index.html'
    index.parent.mkdir(parents=True, exist_ok=True)
    index.write_text(combined)
    for date in sorted(revised_rows):
        n = dates.index(date)
        previous = dates[n - 1] if n else None
        following = dates[n + 1] if n + 1 < len(dates) else None
        html = (recovery / 'snapshots' / date / 'dist' / 'index.html').read_text()
        assert 'prior-close swap inputs' in html and f'Polish FI Desk {date}' in html
        if revised_coverage[date].get('swap_recovery') == 'estimated':
            assert 'Estimated prior-close swap inputs' in html
        path = output / date / 'index.html'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(html)
        build_archive.inject(path, build_archive.nav_html(previous, following, '2022', False), '<div class="wrap" id="app">')
        assert '/polishfi/archive#y2022' in path.read_text()
    expected = {date: sha256((original / 'site' / 'polishfi' / date / 'index.html').read_bytes()).hexdigest() for date in revised_rows}
    (recovery / 'replacement-manifest.json').write_text(json.dumps(expected, indent=2) + '\n')
    (recovery / 'coverage-merged.json').write_text(json.dumps(coverage, indent=2, ensure_ascii=False) + '\n')
    (recovery / 'archive-rows-merged.json').write_text(json.dumps(rows, indent=2, ensure_ascii=False) + '\n')
    print(f'Staged {len(revised_rows)} updated reports. The archive retains all {len(links(archive))} existing links.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('engine', type=Path)
    parser.add_argument('original', type=Path)
    parser.add_argument('recovery', type=Path)
    parser.add_argument('live_archive', type=Path)
    args = parser.parse_args()
    stage(args.engine, args.original, args.recovery, args.live_archive)
