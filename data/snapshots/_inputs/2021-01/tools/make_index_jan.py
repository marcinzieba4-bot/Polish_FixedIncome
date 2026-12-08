"""Month copies of the TBSP.Index portfolio files used by the January 2021 reports (month-only workaround).
- index_portfolios_2020-11-30.json: portfolio in force at C = 29 Dec 2020 (entry seed); parsed from GPWB 'Portfel_TBSP.Index_2020_11_26.pdf'
  (kept by session D in 2021-master/research/index_pdf/), same schema as D's files.
- index_portfolios_2020-12-30.json: D's file with the rule text's look-ahead end date ("...-19 Feb 2022") removed (a 2021 report cannot know it).
Run from the repo root: python data/snapshots/_inputs/2021-01/tools/make_index_jan.py"""
import copy, json, pathlib, re, subprocess
REPO = pathlib.Path(__file__).resolve().parents[5]
M = REPO / 'data/snapshots/_inputs/2021-master'
OUT = REPO / 'data/snapshots/_inputs/2021-01'
D = json.loads((M / 'index_portfolios_2020-12-30.json').read_text())
fix_rule = lambda s: s.replace('version in force 30 Apr 2020-19 Feb 2022', 'version in force from 30 Apr 2020')
dec = copy.deepcopy(D)
for v in dec['indices'].values():
    v['rule'] = fix_rule(v['rule'])
dec['_source'] += ' [M01 copy: rule text without the later end date of the rulebook version.]'
(OUT / 'index_portfolios_2020-12-30.json').write_text(json.dumps(dec, indent=1, ensure_ascii=False))
pdf = M / 'research/index_pdf/Portfel_TBSP.Index_2020_11_26.pdf'
txt = subprocess.run(['pdftotext', '-layout', str(pdf), '-'], capture_output=True, text=True).stdout
units = {m.group(2): int(m.group(3).replace(' ', '')) for m in re.finditer(r'^\s*\d+\s+(PL\d{10})\s+([A-Z]{2}\d{4})\s+([\d ]+?)\s+\d+,\d+\s*$', txt, re.M)}
assert len(units) == 17, units
nov = copy.deepcopy(dec)
nov.pop('changes_vs_2020-11-30', None)
nov.update(_source=("GPW Benchmark 'TBSP.Index (Komunikat)' for the periodic change of 30 Nov 2020 (portfolio after the change, holdings as of 25 Nov 2020; "
                    "attachment Portfel_TBSP.Index_2020_11_26.pdf, 1 page: portfolio table only - no statistics, so official fields are null and n is the count of bonds). "
                    "Parsed by M01 from the PDF kept by session D (2021-master/research/index_pdf). TBSP.Index was the only Treasury bond index GPW Benchmark published."),
           source_url='https://gpwbenchmark.pl/pub/BENCHMARK/files/PDF/komunikaty_indeksowe/Portfel_TBSP.Index_2020_11_26.pdf',
           published='2020-11-26', published_time=None, published_basis='File name / communique date 26 Nov 2020 (time not established).',
           effective='2020-11-30', next_rebalance='2020-12-30',
           next_rebalance_note='2020-12-30 = last session of Dec 2020 (31 Dec is not a session; Regulamin pt 4.4.3-4.4.4)')
nov['indices']['TBSP.Index']['units'] = dict(sorted(units.items(), key=lambda kv: -kv[1]))
nov['indices']['TBSP.Index']['official'] = dict(ytm=None, mac_dur=None, mod_dur=None, maturity=None, coupon=None, n=len(units), value_mln=None)
(OUT / 'index_portfolios_2020-11-30.json').write_text(json.dumps(nov, indent=1, ensure_ascii=False))
print('nov', len(units), 'dec', len(dec['indices']['TBSP.Index']['units']))
