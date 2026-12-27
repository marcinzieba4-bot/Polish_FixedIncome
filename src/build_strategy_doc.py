"""Render REPORT.md (the strategy document) as the page served at zembihf.xyz/polishfi/strategy/.

Usage: python src/build_strategy_doc.py [--out dist/polishfi/strategy/index.html]
Needs markdown-it-py. The three charts come from data/strategy/history/backtest_history.json["report"]
(python src/strategy_history_backtest.py --report).
"""
import datetime as dt
import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
md = (ROOT / 'REPORT.md').read_text()
R = json.load(open(ROOT / 'data/strategy/history/backtest_history.json'))['report']['runs']
B = 'Portfolio B: S1 + S5b + S6 0.5'
W, H, ml, mr, mt, mb = 760, 330, 56, 150, 16, 34


def chart(cid, title, sub, series, cls, step, fmt_end, area=False, legend=True, min_label=None):
    """series: list of (label, [(date, value)]); cls: css class per series."""
    dates = [d for d, _ in series[0][1]]
    d0, d1 = dt.date.fromisoformat(dates[0]), dt.date.fromisoformat(dates[-1])
    X = lambda d: ml + (dt.date.fromisoformat(d) - d0).days / (d1 - d0).days * (W - ml - mr)
    vals = [v for _, s in series for _, v in s]
    ymin = int(min(0, min(vals)) // step) * step
    ymax = (int(max(0, max(vals)) // step) + (1 if max(vals) > 0 else 0)) * step
    Y = lambda v: mt + (ymax - v) / (ymax - ymin) * (H - mt - mb)
    p = []
    for v in range(ymin, ymax + 1, step):
        lab = '0' if v == 0 else (f'+{v}' if v > 0 else f'−{-v}')
        p.append(f'<line class="grid{" zero" if v == 0 else ""}" x1="{ml}" x2="{W - mr}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>'
                 f'<text class="tick" x="{ml - 8}" y="{Y(v) + 4:.1f}" text-anchor="end">{lab}</text>')
    for y in range(2021, 2027):
        x = X(f'{y}-01-04' if y == 2021 else f'{y}-01-02')
        p.append(f'<text class="tick" x="{x:.1f}" y="{H - mb + 20}">{y}</text>'
                 f'<line class="grid" x1="{x:.1f}" x2="{x:.1f}" y1="{H - mb}" y2="{H - mb + 5}"/>')
    ends = []
    for n, (l, s) in enumerate(series):
        pts = ' '.join(f'{X(d):.1f},{Y(v):.1f}' for d, v in s)
        if area:
            p.append(f'<polygon class="area {cls[n]}" points="{X(s[0][0]):.1f},{Y(0):.1f} {pts} {X(s[-1][0]):.1f},{Y(0):.1f}"/>')
        p.append(f'<polyline class="line {cls[n]}" points="{pts}"/>')
        ends.append([Y(s[-1][1]), n, l, s[-1][1]])
    if fmt_end:
        ends.sort()
        last = -1e9
        for e in ends:
            y = max(e[0], last + 30); last = y
            p.append(f'<circle class="dot {cls[e[1]]}" cx="{W - mr:.1f}" cy="{e[0]:.1f}" r="4"/>'
                     f'<text class="endlab" x="{W - mr + 10}" y="{y - 3:.1f}">{html.escape(e[2])}</text>'
                     f'<text class="endval" x="{W - mr + 10}" y="{y + 12:.1f}">{fmt_end(e[3])}</text>')
    if min_label:
        d, v = min(series[0][1], key=lambda t: t[1])
        p.append(f'<circle class="dot {cls[0]}" cx="{X(d):.1f}" cy="{Y(v):.1f}" r="4"/>'
                 f'<text class="endlab" x="{X(d) + 10:.1f}" y="{Y(v) + 4:.1f}">{min_label(d, v)}</text>')
    data = {'d': dates, 's': [[v for _, v in s] for _, s in series], 'l': [l for l, _ in series], 'c': cls}
    leg = ('<div class="legend">' + ''.join(f'<span><i class="sw {cls[n]}"></i>{html.escape(l)}</span>' for n, (l, _) in enumerate(series)) + '</div>') if legend else ''
    return f'''<figure class="viz-root">
<figcaption><strong>{title}</strong><br><span class="sub">{sub}</span></figcaption>
<div class="chartwrap"><svg id="{cid}" viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(title)}">
{''.join(p)}
<line class="crosshair" x1="0" x2="0" y1="{mt}" y2="{H - mb}" visibility="hidden"/>
<rect class="hit" x="{ml}" y="{mt}" width="{W - ml - mr}" height="{H - mt - mb}" fill="transparent"/>
</svg><div class="tip" hidden></div></div>{leg}
<script type="application/json" class="cdata">{json.dumps(data)}</script>
</figure>'''


fmt = lambda v: ('+' if v >= 0 else '−') + f'{abs(v):,.0f}bp'
cost = [(f'Bid/ask {c}', [(d, v) for d, v in R[c][B]['cum']]) for c in ('0.04', '0.06', '0.08', '0.10')]
c1 = chart('c-cost', 'Portfolio B: cumulative net P&amp;L vs TBSP at each bid/ask, bp of NAV',
           'S1 + S5b + S6 at 0.5 dur-yr (hybrid). Switches priced at one spread. 4 Jan 2021 – 11 Dec 2026, in-sample.',
           cost, ['o1', 'o2', 'o3', 'o4'], 100, fmt)
sl = [('S6 auction, 0.5 dur-yr', R['0.06']['S6 auction 0.5']['cum']), ('S1 rich/cheap', R['0.06']['S1 rich/cheap']['cum']),
      ('S5b policy duration', R['0.06']['S5b policy duration']['cum'])]
c2 = chart('c-sleeves', 'Each sleeve run alone: cumulative net P&amp;L vs TBSP at bid/ask 0.06, bp of NAV',
           'Sampled every 5 sessions. S5b was on for only 71 sessions, May – Nov 2026.', sl, ['s1', 's2', 's3'], 100, fmt)
cum = R['0.06'][B]['cum']
pk, uw = 0.0, []
for d, v in cum:
    pk = max(pk, v)
    uw.append((d, round(v - pk, 2)))
mo = lambda d: dt.date.fromisoformat(d).strftime('%-d %b %Y')
c3 = chart('c-dd', 'Portfolio B: drawdown from the previous high at bid/ask 0.06, bp of NAV',
           'Daily. The worst, −126bp, came in 10 sessions in June 2022, when the 10Y basket yield swung +150bp and then −115bp.',
           [('Drawdown', uw)], ['o2'], 25, None, area=True, legend=False,
           min_label=lambda d, v: f'{fmt(v)}, {mo(d)}')
from markdown_it import MarkdownIt
body = MarkdownIt('commonmark', {'html': True}).enable('table').render(md)
for marker, svg in [('Chart: Portfolio B cumulative net P&amp;L at each bid/ask (rendered page).', c1),
                    ('Chart: cumulative net P&amp;L of each sleeve run alone at 0.06 (rendered page).', c2),
                    ('Chart: Portfolio B drawdown from its previous high at 0.06 (rendered page).', c3)]:
    m = f'<p><em>{marker}</em></p>'
    assert m in body, marker
    body = body.replace(m, svg)
js = '''
document.querySelectorAll('figure.viz-root').forEach(fig=>{
 const svg=fig.querySelector('svg'),hit=fig.querySelector('.hit'),xh=fig.querySelector('.crosshair'),tip=fig.querySelector('.tip');
 const D=JSON.parse(fig.querySelector('.cdata').textContent);const ML=%d,PW=%d,VW=%d;
 const t0=new Date(D.d[0]),t1=new Date(D.d[D.d.length-1]);const X=d=>ML+(new Date(d)-t0)/(t1-t0)*PW;
 const fmt=v=>(v>=0?'+':'−')+Math.abs(v).toFixed(0)+'bp';
 function move(ev){const p=svg.createSVGPoint();p.x=ev.clientX;p.y=ev.clientY;const q=p.matrixTransform(svg.getScreenCTM().inverse());
  let lo=0,hi=D.d.length-1;while(hi-lo>1){const m=(lo+hi)>>1;if(X(D.d[m])<q.x)lo=m;else hi=m}
  const i=Math.abs(X(D.d[lo])-q.x)<Math.abs(X(D.d[hi])-q.x)?lo:hi;const x=X(D.d[i]);
  xh.setAttribute('x1',x);xh.setAttribute('x2',x);xh.setAttribute('visibility','visible');
  tip.innerHTML='<b>'+D.d[i]+'</b>'+D.l.map((l,k)=>'<div><i class="sw '+D.c[k]+'"></i>'+l+': <b>'+fmt(D.s[k][i])+'</b></div>').join('');
  tip.hidden=false;const r=svg.getBoundingClientRect();const px=(x/VW)*r.width;
  tip.style.left=(px>r.width*0.55?px-tip.offsetWidth-12:px+12)+'px';tip.style.top='8px';}
 hit.addEventListener('mousemove',move);hit.addEventListener('mouseleave',()=>{tip.hidden=true;xh.setAttribute('visibility','hidden')});
});''' % (ml, W - ml - mr, W)
css = '''
.page{max-width:980px;margin:0 auto;padding:28px 22px 60px;font:15px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}
:root{color-scheme:light;--surface-1:#ffffff;--text-primary:#191919;--text-secondary:#666666;--grid:#e6e6e6;--rule:#d0d0d0;--head:#f5f5f5;
--series-1:#257de0;--series-2:#f47230;--series-3:#00b894;--o1:#0e3d7e;--o2:#1b64be;--o3:#338ced;--o4:#84b9f3}
@media (prefers-color-scheme: dark){:root:where(:not([data-theme="light"])){color-scheme:dark;--surface-1:#191919;--text-primary:#efefef;
--text-secondary:#9c9c9c;--grid:#333333;--rule:#444444;--head:#232323;--series-1:#338ced;--series-2:#e76624;--series-3:#00a888;
--o1:#cce3fd;--o2:#84b9f3;--o3:#338ced;--o4:#1757ac}}
body{margin:0;background:var(--surface-1);color:var(--text-primary)}\n.crumbs{display:flex;gap:8px;flex-wrap:wrap;font-size:13px;margin:0 0 18px;padding:8px 12px;border-radius:8px;background:var(--head)}\n.crumbs a{text-decoration:none}
h1{font-size:26px;line-height:1.25;margin:0 0 6px} h2{font-size:19px;margin:34px 0 10px;padding-top:12px;border-top:1px solid var(--rule)}
h3{font-size:16px;margin:24px 0 8px}
a{color:var(--series-1)} code{font-size:13px;background:var(--head);padding:1px 4px;border-radius:4px}
pre{background:var(--head);padding:10px 12px;border-radius:6px;overflow-x:auto} pre code{background:none;padding:0}
table{border-collapse:collapse;margin:10px 0 16px;font-size:13.5px;display:block;overflow-x:auto;max-width:100%}
th,td{border-bottom:1px solid var(--rule);padding:6px 9px;text-align:left;vertical-align:top} th{background:var(--head);font-weight:600}
td{font-variant-numeric:tabular-nums}
.viz-root{margin:16px 0 22px;padding:0} figcaption{margin-bottom:8px} .sub{color:var(--text-secondary);font-size:13px}
.chartwrap{position:relative} svg{width:100%;height:auto;display:block}
.grid{stroke:var(--grid);stroke-width:1} .grid.zero{stroke:var(--text-secondary);stroke-width:1}
.tick{fill:var(--text-secondary);font-size:11px} .line{fill:none;stroke-width:2;stroke-linejoin:round;stroke-linecap:round}
.s1{--c:var(--series-1)} .s2{--c:var(--series-2)} .s3{--c:var(--series-3)} .o1{--c:var(--o1)} .o2{--c:var(--o2)} .o3{--c:var(--o3)} .o4{--c:var(--o4)}
.line{stroke:var(--c)} .area{fill:var(--c);opacity:.18;stroke:none} .dot{fill:var(--c);stroke:var(--surface-1);stroke-width:2}
.endlab{fill:var(--text-primary);font-size:12px} .endval{fill:var(--text-secondary);font-size:12px;font-variant-numeric:tabular-nums}
.crosshair{stroke:var(--text-secondary);stroke-width:1;stroke-dasharray:3 3}
.tip{position:absolute;background:var(--surface-1);border:1px solid var(--rule);border-radius:6px;padding:6px 9px;font-size:12px;
box-shadow:0 2px 8px rgba(0,0,0,.15);pointer-events:none;white-space:nowrap} .tip div{margin-top:2px}
.legend{display:flex;flex-wrap:wrap;gap:14px;font-size:12.5px;color:var(--text-primary);margin-top:6px}
.sw{display:inline-block;width:12px;height:3px;border-radius:2px;margin-right:6px;vertical-align:middle;background:var(--c)}
'''
REPO = "https://github.com/marcinzieba4-bot/Polish_FixedIncome/blob/claude/cool-brown-kfpw8g/"
body = re.sub(r'href="([A-Za-z0-9_./-]+\.(?:md|py|json))"', lambda m: f'href="{REPO}{m.group(1)}" rel="noopener"', body)
TOP = """<nav class="crumbs"><a href="/polishfi/">&larr; Polish fixed income desk</a><span>&middot;</span>
<a href="/polishfi/#strategy">Today&rsquo;s brief: what to do now</a></nav>"""
out = ROOT / (sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else "dist/polishfi/strategy/index.html")
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
               f'<meta name="robots" content="noindex, nofollow, noarchive">'
               f'<title>Strategy: POLGB overlay vs TBSP</title><style>{css}</style></head><body><main class="page">{TOP}{body}</main>'
               f'<script>{js}</script></body></html>')
print('wrote', out, out.stat().st_size)
