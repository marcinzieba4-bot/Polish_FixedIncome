"""Insert the H2 reports into the deployed archive without rewriting its prior sections."""
import argparse
import collections
import html
import json
import re
import shutil
import sys
from pathlib import Path

from bs4 import BeautifulSoup


def links(markup):
    return set(re.findall(r"""href=['"](/polishfi/\d{4}-\d\d-\d\d)['"]""", markup))


def stage(engine, output, live_archive):
    sys.path.insert(0, str(engine / 'src'))
    import build_archive

    reports = sorted(json.loads((output / 'archive-rows.json').read_text()), key=lambda x: x['report'])
    coverage = json.loads((output / 'coverage.json').read_text())
    if not reports or len(reports) != len(coverage) or any(row['mode'] == 'missing' for row in coverage):
        raise SystemExit('A complete calendar of daily reports is required before staging')
    if len(reports) != len({row['report'] for row in reports}):
        raise SystemExit('Duplicate dates in the merged report set')
    existing = live_archive.read_text()
    old = links(existing)
    added = {f'/polishfi/{row["report"]}' for row in reports}
    if old & added:
        raise SystemExit('H2 report links already exist in the live archive; inspect existing publication before rebuilding')
    has_h1 = 'id="y2022"' in existing
    anchor = 'y2022-h2' if has_h1 else 'y2022'
    previous_latest = max((x.rsplit('/', 1)[-1] for x in old if x.startswith('/polishfi/2022-')), default=None)
    side_note = (
        'H2 2022 uses the previous Warsaw session close and information available by the prior evening. '
        'The dated Santander table is used for prior-session market quotes when corroborated. '
        'Durations for the 1–3Y and 1–4Y buckets follow the TBSP replica rules through 25 November. '
        'The official GPW Benchmark bucket portfolios take effect on 28 November. '
        'A dash indicates missing coverage. The reports explain each omitted estimate.'
    )
    build_archive.YEAR_NOTE['2022'] = html.escape(side_note)
    section = build_archive.year_section('2022', reports)
    section = section.replace('id="y2022"', f'id="{anchor}"', 1)
    section = section.replace('2022 series <span', 'July–December 2022 <span', 1)
    insertion = existing.find('<section class="year" id="y2021">')
    if insertion == -1:
        insertion = existing.rfind('<footer>')
    if insertion == -1:
        raise SystemExit('Unexpected live archive template')
    merged = existing[:insertion] + section + '\n' + existing[insertion:]
    year_nav = re.search(r'<nav class="months years" aria-label="Years">.*?</nav>', merged, re.S)
    if year_nav is None:
        raise SystemExit('Unexpected live archive year navigation')
    nav_markup = year_nav.group()
    nav_item = f'<a href="#{anchor}">{"2022 H2" if has_h1 else "2022"}</a>'
    old_year = nav_markup.find('<a href="#y2021">')
    if old_year == -1:
        old_year = nav_markup.index('</nav>')
    nav_markup = nav_markup[:old_year] + nav_item + nav_markup[old_year:]
    merged = merged[:year_nav.start()] + nav_markup + merged[year_nav.end():]
    merged, updated = re.subn(r'(<div class="meta">)\d+( reports ·)', rf'\g<1>{len(old | added)}\g<2>', merged, count=1)
    assert updated == 1
    old_intro = re.search(r'<p class="sub">(.*?)</p>', merged, re.S)
    if old_intro:
        intro = old_intro.group(1).replace('for every Warsaw session from', 'from', 1)
        first_date = build_archive.dmy(reports[0]['report'])
        last_date = build_archive.dmy(reports[-1]['report'])
        intro = intro.replace('. Each report', f', plus {first_date} to {last_date}. Each report', 1)
        intro = intro.replace('benchmarks, switches and trade ideas are chosen by fixed rules', 'available analytics follow the documented rules', 1)
        merged = merged[:old_intro.start(1)] + intro + merged[old_intro.end(1):]
    assert links(merged) == old | added
    site = output / 'site' / 'polishfi'
    archive = site / 'archive' / 'index.html'
    archive.parent.mkdir(parents=True, exist_ok=True)
    archive.write_text(merged)
    for i, report in enumerate(reports):
        date = report['report']
        source = output / 'snapshots' / date / 'dist' / 'index.html'
        path = site / date / 'index.html'
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, path)
        prev = reports[i - 1]['report'] if i else previous_latest
        nxt = reports[i + 1]['report'] if i + 1 < len(reports) else None
        nav = build_archive.nav_html(prev, nxt, '2022', False).replace('#y2022', f'#{anchor}')
        build_archive.inject(path, nav, '<div class="wrap" id="app">')
        page = BeautifulSoup(path.read_text(), 'html.parser')
        assert page.title and date in page.title.get_text(), date
        assert page.select_one(f'nav[aria-label="Archive"] a[href="/polishfi/archive#{anchor}"]'), date
    print(f'Staged {len(reports)} H2 reports and preserved {len(old)} existing archive links.')
    print('Modes:', dict(collections.Counter(row['mode'] for row in coverage)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('engine', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('live_archive', type=Path)
    args = parser.parse_args()
    stage(args.engine, args.output, args.live_archive)
