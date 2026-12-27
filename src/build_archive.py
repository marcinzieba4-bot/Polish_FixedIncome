"""Archive of the point-in-time daily reports + navigation links.

Usage: python src/build_archive.py [--year YYYY]
  - reads every data/snapshots/YYYY-MM-DD/ that has dist/index.html, and for reports not built in this checkout their row
    in data/snapshots/_archive_rows.json (refreshed on every full build) (built by build_report.py, build_retrospective.py
    or, for July-December 2022, the replay tool in data/snapshots/_inputs/2022-H2/tools)
  - writes dist/archive/index.html: one section per series year (newest first: 2026 back to 2021), each with its month
    navigation, two charts and one row per report (key numbers + link)
  - injects a nav bar (previous / archive / next report, following a run of consecutive reports: 4 Jan 2021 to the latest
    report is one run) into each report's
    dist/index.html and an "archive" link into dist/dashboard/index.html (idempotent, between <!--pfi-nav--> markers)
Publish with src/publish_site.py.
"""
import argparse
import datetime as dt
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
SNAP = ROOT / "data" / "snapshots"
OUT = ROOT / "dist" / "archive" / "index.html"
CACHE = SNAP / "_archive_rows.json"  # committed: one archive row per report (see main)
BASE = "/polishfi"
E = html.escape
NAV_RE = re.compile(r"\n?<!--pfi-nav-->.*?<!--/pfi-nav-->\n?", re.S)


def text(h):
    h = re.sub(r"<script.*?</script>", "", h, flags=re.S)
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h)))


def num(s):
    return float(s.replace("−", "-").replace("+", "")) if s not in (None, "?") else None


def extract(d):
    row_file = d / "dist" / "archive_row.json"
    if row_file.exists():
        return json.loads(row_file.read_text())
    h = (d / "dist" / "index.html").read_text()
    t = text(h)
    F = json.loads((d / "facts.json").read_text())
    A = json.loads((d / "analytics.json").read_text())
    g = lambda p: (m.group(1) if (m := re.search(p, t)) else None)
    ix = A["indices"]
    bm = re.findall(r"POLGB (2|5|10)Y \((\w+)\) ([−-]?[\d.]+)% ASW ([+−-]?\d+)bp", t)
    fra = re.search(r"price[ds]? (?:roughly (\d+)bp of NBP (cuts|hikes)|no net NBP move)", t)
    rv = re.search(r"Relative value: sell (\w+) [^)]*\) and buy (\w+) [^)]*\) at similar duration \([^)]*\): ([+−-]?\d+)bp of yield", t)
    carry = re.search(r"best in (\w+) \(([\d.]+)Y\): ([\d.]+)% over 12M on an unchanged curve, \+?(-?[\d.]+)% over repo \((-?\d+)bp per duration year, 12M breakeven (\d+)bp", t)
    asw_idea = re.search(r"Asset-swap long in the widest long bond \((\w+), ASW \+?(-?\d+)bp\)", t)
    return dict(
        report=F["report_date"], cutoff=F["market_cutoff"], info=F["info_cutoff"],
        md={k: ix[k]["mod"] for k in list(ix)[:3]}, md_labels=[ix[k]["label"] for k in list(ix)[:3]],
        irs_src=(re.search(r"\(([^)]*)\)", A["market_inputs"]["irs"].get("short_source", "")) or [None, None])[1],
        y={b[0]: (b[1], num(b[2]), num(b[3])) for b in bm},
        nbp=num(g(r"NBP reference ([\d.]+)%")),
        fra=(0 if fra and not fra.group(1) else (int(fra.group(1)) * (-1 if fra.group(2) == "cuts" else 1)) if fra else None),
        funding=num(g(r"Repo \(funding\) ([\d.]+)%")),
        carry=(carry.group(1), float(carry.group(3)), int(carry.group(6))) if carry else None,
        rv=(rv.group(1), rv.group(2), num(rv.group(3))) if rv else None,
        asw_idea=(asw_idea.group(1), int(asw_idea.group(2))) if asw_idea else None,
    )


def dmy(s, year=True):
    d = dt.date.fromisoformat(s)
    return f"{d.day} {d:%b}" + (f" {d.year}" if year else "")


def chart(rows, series, title, unit, height=240, zero=False, step_keys=()):
    """Static inline SVG line chart; colours come from the page's CSS variables (theme-aware)."""
    series = [s for s in series if any(s["get"](row) is not None for row in rows)]
    if not series:
        return ""
    W, H, l, r, t, b = 1000, height, 52, 16, 14, 30
    xs = [dt.date.fromisoformat(x["report"]) for x in rows]
    x0, x1 = xs[0].toordinal(), xs[-1].toordinal()
    vals = [v for s in series for v in (s["get"](x) for x in rows) if v is not None]
    lo, hi = min(vals + ([0] if zero else [])), max(vals + ([0] if zero else []))
    pad = (hi - lo) * 0.08 or 0.1
    lo, hi = lo - pad, hi + pad
    X = lambda d: l + (d.toordinal() - x0) / max(1, x1 - x0) * (W - l - r)
    Y = lambda v: t + (hi - v) / (hi - lo) * (H - t - b)
    # ticks
    span = hi - lo
    stepv = next(s for s in (0.05, 0.1, 0.2, 0.25, 0.5, 1, 2, 5, 10, 20, 25, 50, 100) if span / s <= 6)
    ticks, v = [], (lo // stepv + 1) * stepv
    while v < hi:
        ticks.append(round(v, 6)); v += stepv
    g = [f'<line x1="{l}" x2="{W - r}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="var(--grid)" stroke-width="1"/>'
         f'<text x="{l - 8}" y="{Y(v) + 4:.1f}" text-anchor="end" class="tk">{v:g}{unit}</text>' for v in ticks]
    if zero and lo < 0 < hi:
        g.append(f'<line x1="{l}" x2="{W - r}" y1="{Y(0):.1f}" y2="{Y(0):.1f}" stroke="var(--axis)" stroke-width="1.5"/>')
    months = sorted({(d.year, d.month) for d in xs})
    for yy, mm in months:
        d = dt.date(yy, mm, 1)
        if d.toordinal() >= x0:
            g.append(f'<line x1="{X(d):.1f}" x2="{X(d):.1f}" y1="{t}" y2="{H - b}" stroke="var(--grid)" stroke-dasharray="3 3"/>')
        g.append(f'<text x="{X(max(d, xs[0])) + 4:.1f}" y="{H - 10}" class="tk">{d:%b %Y}</text>')
    paths = []
    for s in series:
        pts = [(X(d), Y(v)) for d, x in zip(xs, rows) if (v := s["get"](x)) is not None]
        if s.get("step"):
            p = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}" + "".join(f" H{a:.1f} V{bb:.1f}" for a, bb in pts[1:])
        else:
            p = "M" + " L".join(f"{a:.1f},{bb:.1f}" for a, bb in pts)
        dash = ' stroke-dasharray="5 4"' if s.get("dash") else ""
        paths.append(f'<path d="{p}" fill="none" stroke="var({s["color"]})" stroke-width="{s.get("w", 2)}"{dash} stroke-linejoin="round"/>')
        lx, ly = pts[-1]
        paths.append(f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="3" fill="var({s["color"]})"/>')
    legend = "".join(f'<span class="lg"><i style="background:var({s["color"]})"></i>{E(s["name"])}</span>' for s in series)
    return (f'<figure class="card"><figcaption><b>{E(title)}</b><span class="legend">{legend}</span></figcaption>'
            f'<div class="cw"><svg viewBox="0 0 {W} {H}" role="img" aria-label="{E(title)}">{"".join(g)}{"".join(paths)}</svg></div></figure>')


def fmt(v, f="{:.2f}"):
    return "–" if v is None else f.format(v)


def sgn(v):
    return "–" if v is None else f"{v:+.0f}".replace("-", "−")


YEAR_NOTE = {  # how-to-read notes written for a finished series (kept verbatim); other years get a generated note
    "2026": ("Yields are BondSpot closing fixings of the benchmark bonds (2Y OK0128, 5Y PS0131, 10Y DS1035); ASW = yield − PLN IRS (LSEG bid via the Erste daily); "
             "“12M FRAs price” is WIBOR 3M minus the 9x12 FRA, i.e. the NBP move priced over a year;\nbest carry = highest coupon + pull-to-par + roll-down over repo per year of duration on an unchanged curve. "
             "Click a date for the full report (index duration, curve, rich/cheap, floaters &amp; linkers, carry &amp; roll, Poland vs core, auctions, ideas, audit)."),
    "2021": ("Yields are BondSpot closing fixings of the benchmark bonds (the fixing line nearest to 2, 5 and 10 years; on 30 Dec 2021: 2Y DS1023, 5Y PS1026, 10Y DS1030); "
             "ASW = yield − PLN IRS (Refinitiv bid via the Santander Bank Polska daily, archived at erste.pl); "
             "“12M FRAs price” is WIBOR 3M minus the 9x12 FRA, i.e. the NBP move priced over a year;\nbest carry = highest coupon + pull-to-par + roll-down over repo per year of duration on an unchanged curve. "
             "Click a date for the full report (index duration, curve, rich/cheap, floaters &amp; linkers, carry &amp; roll, Poland vs core, auctions, ideas, audit)."),
}


def year_note(year, rows):
    if year in YEAR_NOTE:
        return YEAR_NOTE[year]
    last = rows[-1]
    bm = ", ".join(f"{k}Y {last['y'][k][0]}" for k in ("2", "5", "10") if k in last["y"])
    src = sorted({x["irs_src"] for x in rows if x.get("irs_src")})
    return (f"Yields are BondSpot closing fixings of the benchmark bonds (the fixing line nearest to 2, 5 and 10 years; on {dmy(last['report'])}: {bm}); "
            f"ASW = yield − PLN IRS ({E('; '.join(src) or 'see each report')}); “12M FRAs price” is WIBOR 3M minus the 9x12 FRA, i.e. the NBP move priced over a year;\n"
            "best carry = highest coupon + pull-to-par + roll-down over repo per year of duration on an unchanged curve. "
            "Click a date for the full report (index duration, curve, rich/cheap, floaters &amp; linkers, carry &amp; roll, Poland vs core, auctions, ideas, audit).")


def year_section(year, rows):
    by_month = {}
    for x in rows:
        by_month.setdefault(x["report"][:7], []).append(x)
    y10 = lambda x: x["y"].get("10", (None, None, None))
    md_head = " / ".join(re.sub(r"^(GPWB |TBSP )", "", lab).replace(".Index", "").replace(" bucket (replica)", "*") for lab in rows[-1]["md_labels"])
    if md_head == "1-3Y / 1-4Y / TBSP" and any("replica" in lab for lab in rows[-1]["md_labels"]):
        md_head = "1-3Y* / 1-4Y* / TBSP"
    charts = (chart(rows, [dict(name="2Y POLGB", color="--s1", get=lambda x: x["y"].get("2", (0, None))[1]),
                           dict(name="5Y POLGB", color="--s4", get=lambda x: x["y"].get("5", (0, None))[1]),
                           dict(name="10Y POLGB", color="--s2", get=lambda x: y10(x)[1]),
                           dict(name="NBP reference", color="--muted", get=lambda x: x["nbp"], step=True, dash=True, w=1.5)],
                    "Benchmark yields and the NBP reference rate (%)", "%")
              + chart(rows, [dict(name="NBP move priced in 12M FRAs (bp, + = hikes)", color="--s3", get=lambda x: x["fra"]),
                             dict(name="10Y asset swap (bp)", color="--s2", get=lambda x: y10(x)[2]),
                             dict(name="2Y asset swap (bp)", color="--s1", get=lambda x: x["y"].get("2", (0, 0, None))[2])],
                      "Rate pricing and asset-swap spreads (bp)", "", zero=True, height=220))
    secs = []
    for m, xs in by_month.items():
        mlabel = dt.date.fromisoformat(m + "-01").strftime("%B %Y")
        trs = []
        for x in reversed(xs):
            y = x["y"]
            yl = " / ".join(fmt(y.get(k, (0, None))[1]) for k in ("2", "5", "10"))
            al = " / ".join(sgn(y.get(k, (0, 0, None))[2]) for k in ("2", "5", "10"))
            fr = "–" if x["fra"] is None else ("flat" if x["fra"] == 0 else f"{abs(x['fra'])}bp {'hikes' if x['fra'] > 0 else 'cuts'}")
            ca = f"{x['carry'][0]} <span class='mut'>({x['carry'][2]}bp)</span>" if x["carry"] else "–"
            rv = f"{x['rv'][0]} → {x['rv'][1]} <span class='mut'>({sgn(x['rv'][2])}bp)</span>" if x["rv"] else "–"
            trs.append(f"<tr><td class='l'><a href='{BASE}/{x['report']}'>{dmy(x['report'], False)}</a><div class='mut'>close {dmy(x['cutoff'], False)}</div></td>"
                       f"<td>{' / '.join(f'{v:.2f}' for v in x['md'].values())}</td><td>{yl}</td><td>{al}</td>"
                       f"<td>{fmt(x['nbp'])}%</td><td>{fr}</td><td>{fmt(x['funding'])}%</td><td class='l'>{ca}</td><td class='l'>{rv}</td></tr>")
        secs.append(f"""<section class="month" id="m{m}"><h2>{mlabel} <span class="mut">· {len(xs)} reports</span></h2>
<div class="tw"><table><thead><tr><th class="l">Report</th><th>Mod. duration<br><span class="mut">{md_head}</span></th><th>Yield %<br><span class="mut">2Y / 5Y / 10Y</span></th>
<th>ASW bp<br><span class="mut">2Y / 5Y / 10Y</span></th><th>NBP ref</th><th>12M FRAs<br><span class="mut">price</span></th><th>Repo</th><th class="l">Best carry<br><span class="mut">(12M breakeven)</span></th><th class="l">RV switch<br><span class="mut">(yield pick-up)</span></th></tr></thead>
<tbody>{"".join(trs)}</tbody></table></div></section>""")
    months_nav = "".join(f'<a href="#m{m}">{dt.date.fromisoformat(m + "-01"):%B}</a>' for m in by_month)
    rep_note = ("<br><span class='mut'>* rule-based maturity buckets of the TBSP portfolio (replicas, not published indices).</span>"
                if "*" in md_head else "")
    return f"""<section class="year" id="y{year}"><h2 class="yh">{year} series <span class="mut">· {len(rows)} reports, {dmy(rows[0]['report'])} – {dmy(rows[-1]['report'])}</span></h2>
<nav class="months" aria-label="Months {year}">{months_nav}</nav>
<div class="note"><b>How to read the table.</b> {year_note(year, rows)}{rep_note}</div>
{charts}
{"".join(reversed(secs))}
</section>"""


def retrospective_section(year, rows):
    by_month = {}
    for row in rows:
        by_month.setdefault(row["report"][:7], []).append(row)
    date_label = "Market fixing" if any(row.get("morning") for row in rows) else "Market close"
    colors = {"2": "--s1", "5": "--s4", "10": "--s2"}
    yields = [dict(name=f"{k}Y POLGB", color=color, get=lambda x, k=k: x["y"][k][1])
              for k, color in colors.items()]
    yields.append(dict(name="NBP reference", color="--muted", get=lambda x: x["nbp"], step=True, dash=True, w=1.5))
    charts = chart(rows, yields, "BondSpot benchmark yields and NBP reference rate (%)", "%")
    charts += chart(rows, [dict(name="10Y minus 2Y", color="--s2", get=lambda x: x["slope"])],
                    "Government bond curve slope (bp)", "", zero=True)
    ends = [
        f'<li><b>{k}Y</b> {rows[0]["y"][k][1]:.2f}% → {rows[-1]["y"][k][1]:.2f}% '
        f'({sgn((rows[-1]["y"][k][1] - rows[0]["y"][k][1]) * 100)} bp)</li>' for k in colors
    ]
    low, high = min(rows, key=lambda x: x["slope"]), max(rows, key=lambda x: x["slope"])
    nav = "".join(f'<a href="#m{m}">{dt.date.fromisoformat(m + "-01"):%B}</a>' for m in by_month)
    sections = []
    for m, items in reversed(by_month.items()):
        label = dt.date.fromisoformat(m + "-01").strftime("%B %Y")
        rendered = []
        for row in reversed(items):
            report, close = row["report"], row["cutoff"]
            marks = [row["y"][k] for k in ("2", "5", "10")]
            mark_cells = "".join(f'<td>{fmt(y)} <span class="mut">{E(ticker)}</span></td>' for ticker, y, _ in marks)
            durations = " / ".join(fmt(row["md"].get(k)) for k in ("GPWB-B1Y3Y", "GPWB-B1Y4Y", "TBSP.Index"))
            time = " · 09:30" if row.get("morning") else ""
            rendered.append(
                f'<tr><td class="l"><a href="{BASE}/{report}">{dmy(report, False)}</a></td>'
                f'<td>{dmy(close, False)}{time}</td>{mark_cells}'
                f'<td>{sgn(row["slope"])}</td><td>{sgn(row["move"])}</td><td>{durations}</td></tr>'
            )
        sections.append(f"""<section class="month" id="m{m}"><h3>{label} <span class="mut">· {len(items)} reports</span></h3>
<div class="tw"><table><thead><tr><th class="l">Report</th><th>{date_label}</th><th>2Y yield %</th><th>5Y yield %</th>
<th>10Y yield %</th><th>2s10s bp</th><th>Median move bp</th><th>Mod. duration<br><span class="mut">1–3Y / 1–4Y / TBSP</span></th></tr>
</thead><tbody>{"".join(rendered)}</tbody></table></div></section>""")
    return f"""<section class="year" id="y{year}">
<h2 class="yh">{year} series <span class="mut">· {len(rows)} reports, {dmy(rows[0]['report'])} – {dmy(rows[-1]['report'])}</span></h2>
<nav class="months" aria-label="Months {year}">{nav}</nav>
<p class="note">Each report uses the previous Warsaw fixing session and releases dated by the evening before the report.
Benchmark yields are the fixed-rate lines nearest 2, 5 and 10 years. The median move compares matching ISINs.
Index durations use the GPW Benchmark basket version available by the report cutoff.</p>
<div class="note"><b>First to last report close</b> · {dmy(rows[0]["cutoff"])} to {dmy(rows[-1]["cutoff"])}
<ul>{"".join(ends)}</ul>
<p>The 2s10s curve ranged from {sgn(low["slope"])} bp on {dmy(low["cutoff"])} to {sgn(high["slope"])} bp on {dmy(high["cutoff"])}.
Benchmark bonds can change as they age, so these changes describe rolling tenor marks.</p></div>
{charts}{"".join(sections)}</section>"""


def page(groups):
    """groups: {year: [rows]}; rendered newest year first."""
    years = sorted(groups, reverse=True)
    rows = [x for y in sorted(groups) for x in groups[y]]
    last = groups[years[0]][-1]
    span = " and ".join(f"{dmy(groups[y][0]['report'])} to {dmy(groups[y][-1]['report'])}" for y in years)
    years_nav = "".join(f'<a href="#y{y}">{y}</a>' for y in years) if len(years) > 1 else ""
    gen = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow"><title>POLGB Daily Archive</title>
<script>try{{var t=localStorage.getItem("pfi-theme");if(t)document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}</script>
<style>
:root {{ color-scheme: light; --page:#f9f9f7; --surface:#fcfcfb; --surface-2:#f4f4f1; --chip:#f0efec; --ink:#0b0b0b; --ink-2:#52514e; --muted:#898781;
  --grid:#e1e0d9; --axis:#c3c2b7; --ring:rgba(11,11,11,0.10); --gold:#9a6f12; --s1:#2a78d6; --s2:#eb6834; --s3:#1baf7a; --s4:#eda100; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ color-scheme: dark; --page:#0d0d0d; --surface:#1a1a19; --surface-2:#222220; --chip:#2a2a28;
  --ink:#f0efec; --ink-2:#c3c2b7; --muted:#898781; --grid:#2c2c2a; --axis:#383835; --ring:rgba(255,255,255,0.10); --gold:#c9a961; --s1:#3987e5; --s2:#d95926; --s3:#199e70; --s4:#c98500; }} }}
:root[data-theme="dark"] {{ color-scheme: dark; --page:#0d0d0d; --surface:#1a1a19; --surface-2:#222220; --chip:#2a2a28; --ink:#f0efec; --ink-2:#c3c2b7; --muted:#898781;
  --grid:#2c2c2a; --axis:#383835; --ring:rgba(255,255,255,0.10); --gold:#c9a961; --s1:#3987e5; --s2:#d95926; --s3:#199e70; --s4:#c98500; }}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; background: var(--page); color: var(--ink); }}
body {{ font-family: 'IBM Plex Sans', system-ui, -apple-system, 'Segoe UI', sans-serif; font-size: 14px; line-height: 1.5; }}
.wrap {{ max-width: 1180px; margin: 0 auto; padding: 28px 16px 72px; }}
a {{ color: var(--gold); }}
header {{ display: flex; justify-content: space-between; gap: 16px; align-items: flex-start; flex-wrap: wrap; }}
h1 {{ font-size: 28px; margin: 0; letter-spacing: -0.01em; text-wrap: balance; }}
h2 {{ font-size: 18px; margin: 32px 0 10px; }}
.sub {{ color: var(--ink-2); margin: 6px 0 0; max-width: 78ch; }}
.meta {{ color: var(--muted); font-size: 12px; text-transform: uppercase; letter-spacing: 0.08em; margin-top: 8px; }}
.btn {{ font: inherit; font-size: 12px; background: var(--chip); color: var(--ink-2); border: 1px solid var(--ring); border-radius: 999px; padding: 6px 12px; cursor: pointer; text-decoration: none; }}
.top-links {{ display: flex; gap: 8px; flex-wrap: wrap; }}
nav.months {{ display: flex; gap: 6px; flex-wrap: wrap; margin: 18px 0 0; }}
nav.months a {{ font-size: 13px; padding: 4px 10px; border-radius: 999px; background: var(--chip); color: var(--ink-2); text-decoration: none; }}
nav.years a {{ font-size: 14px; font-weight: 600; }}
h2.yh {{ font-size: 22px; margin: 40px 0 0; padding-top: 12px; border-top: 1px solid var(--grid); }}
.note {{ background: var(--surface-2); border: 1px solid var(--ring); border-radius: 10px; padding: 12px 14px; color: var(--ink-2); margin-top: 16px; }}
.card {{ background: var(--surface); border: 1px solid var(--ring); border-radius: 12px; padding: 12px 14px 6px; margin: 16px 0 0; }}
figcaption {{ display: flex; justify-content: space-between; gap: 10px; flex-wrap: wrap; font-size: 13px; margin-bottom: 4px; }}
.legend {{ display: flex; gap: 12px; flex-wrap: wrap; color: var(--ink-2); font-size: 12px; }}
.lg i {{ display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 5px; vertical-align: -1px; }}
.cw {{ overflow-x: auto; }}
.cw svg {{ display: block; width: 100%; min-width: 680px; height: auto; }}
svg .tk {{ fill: var(--muted); font-size: 12px; font-family: inherit; }}
.tw {{ overflow-x: auto; background: var(--surface); border: 1px solid var(--ring); border-radius: 12px; }}
table {{ border-collapse: collapse; width: 100%; font-variant-numeric: tabular-nums; font-size: 13px; }}
th, td {{ padding: 7px 10px; text-align: right; border-bottom: 1px solid var(--grid); white-space: nowrap; vertical-align: top; }}
th {{ font-weight: 600; color: var(--ink-2); font-size: 12px; background: var(--surface-2); }}
th.l, td.l {{ text-align: left; }}
tbody tr:hover {{ background: var(--surface-2); }}
.mut {{ color: var(--muted); font-weight: 400; font-size: 11px; }}
footer {{ color: var(--muted); font-size: 12px; margin-top: 28px; }}
</style></head><body><div class="wrap">
<header><div><h1>Polish fixed income — daily archive</h1>
<p class="sub">Point-in-time desk reports for every Warsaw session from {span}. Each report uses only the previous session's close and facts published by the evening before; benchmarks, switches and trade ideas are chosen by fixed rules, and every report ends with a source-and-date audit.</p>
<div class="meta">{len(rows)} reports · private page, not indexed</div></div>
<div class="top-links"><a class="btn" href="{BASE}">Live dashboard</a><a class="btn" href="{BASE}/{last['report']}">Latest archived report</a><button class="btn" id="themeBtn" type="button">Dark mode</button></div></header>
{('<nav class="months years" aria-label="Years">' + years_nav + '</nav>') if years_nav else ''}
{"".join((retrospective_section if "slope" in groups[y][0] else year_section)(y, groups[y]) for y in years)}
<footer>Generated {gen}. Not investment advice. Inputs, dated research and tools: repository data/snapshots/_inputs/.</footer>
</div>
<script>
(function(){{var b=document.getElementById("themeBtn");function cur(){{var a=document.documentElement.getAttribute("data-theme");if(a)return a;return matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light"}}
function set(t){{document.documentElement.setAttribute("data-theme",t);try{{localStorage.setItem("pfi-theme",t)}}catch(e){{}}b.textContent=t==="dark"?"Light mode":"Dark mode"}}
b.textContent=cur()==="dark"?"Light mode":"Dark mode";b.addEventListener("click",function(){{set(cur()==="dark"?"light":"dark")}});}})();
</script></body></html>"""


NAV_CSS = ("display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;font-size:13px;margin:0 0 14px;padding:8px 12px;border-radius:10px;"
           "background:var(--surface-2);border:1px solid var(--ring)")


def nav_html(prev, nxt, year=None, newest=True, anchor=False):
    """Links stay inside one run of consecutive reports; the end of an older run says so instead of pointing at a later series.
    anchor: point the archive link at the report's year section (every year except the newest)."""
    p = f'<a href="{BASE}/{prev}">← {dmy(prev)}</a>' if prev else f'<span style="color:var(--muted)">← first report{" of the " + year + " series" if year and not newest else ""}</span>'
    n = (f'<a href="{BASE}/{nxt}">{dmy(nxt)} →</a>' if nxt else
         ('<span style="color:var(--muted)">latest report →</span>' if newest else f'<span style="color:var(--muted)">last report of the {year} series →</span>'))
    arch = f"{BASE}/archive" + (f"#y{year}" if year and (anchor or not newest) else "")
    return (f'<!--pfi-nav--><nav aria-label="Archive" style="{NAV_CSS}">{p}<span><a href="{arch}">Daily archive</a> · '
            f'<a href="{BASE}">Live dashboard</a></span>{n}</nav><!--/pfi-nav-->\n')


def inject(path, snippet, anchor):
    h = NAV_RE.sub("", path.read_text())
    # drop blank lines left after the anchor so repeated runs give the same page
    h = re.sub(re.escape(anchor) + r"\n+", lambda m: anchor + "\n", h, count=1)
    i = h.find(anchor)
    assert i >= 0, (path, anchor)
    i += len(anchor)
    path.write_text(h[:i] + "\n" + snippet + h[i:])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, help="Build and add navigation only for this year")
    args = parser.parse_args()
    dirs = sorted(d for d in SNAP.iterdir()
                  if re.fullmatch(r"\d{4}-\d\d-\d\d", d.name) and (d / "dist" / "index.html").exists()
                  and (args.year is None or d.name[:4] == str(args.year)))
    # rows of reports not built in this checkout (dist/ is not tracked) come from the committed cache, so a fresh clone
    # rebuilds the whole archive after building only its new reports; the cache is refreshed from every local build
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    local = {d.name: extract(d) for d in dirs}
    if args.year is None and local:
        cache.update(local)
        CACHE.write_text(json.dumps(dict(sorted(cache.items())), separators=(",", ":")) + "\n")
    rows = [local.get(k) or cache[k] for k in sorted(set(local) | {k for k in cache if args.year is None or k[:4] == str(args.year)})]
    if not rows:
        parser.error("No built reports match the requested archive")
    groups = {}
    for x in rows:
        groups.setdefault(x["report"][:4], []).append(x)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(page(groups))
    # previous/next links follow a run of consecutive reports (at most 10 days apart) across year ends and across the
    # two report engines (2021-2022 and 2026 snapshots, 2023-2025 retrospective builds); a gap of more than 10 days ends a run
    runs = []
    for x in rows:
        d = dt.date.fromisoformat(x["report"])
        previous = runs[-1][-1] if runs else None
        if previous and (d - dt.date.fromisoformat(previous)).days <= 10:
            runs[-1].append(x["report"])
        else:
            runs.append([x["report"]])
    latest_year = max(groups)
    for run in runs:
        newest = run is runs[-1] and "slope" not in groups[run[-1][:4]][-1]
        for i, n in enumerate(run):
            if n not in local:  # not built here: its deployed page keeps its links (rebuild it to refresh them)
                continue
            inject(SNAP / n / "dist" / "index.html", nav_html(run[i - 1] if i else None, run[i + 1] if i + 1 < len(run) else None, n[:4], newest,
                                                              anchor=n[:4] != latest_year),
                   '<div class="wrap" id="app">')
    dash = ROOT / "dist" / "dashboard" / "index.html"
    update_dashboard = args.year is None and dash.exists()
    if update_dashboard:
        rng = "; ".join(f"{dmy(groups[y][0]['report'])} – {dmy(groups[y][-1]['report'])}" for y in sorted(groups, reverse=True))
        snippet = (f'<!--pfi-nav--><nav aria-label="Archive" style="{NAV_CSS}"><span>Point-in-time daily reports, {rng}</span>'
                   f'<a href="{BASE}/archive">Open the daily archive →</a></nav><!--/pfi-nav-->\n')
        inject(dash, snippet, '<div class="wrap" id="app">')
    print(f"archive: {len(rows)} reports -> {OUT.relative_to(ROOT)}; nav injected into {len(dirs)} reports" + (" + dashboard" if update_dashboard else ""))
    miss = [r["report"] for r in rows if "slope" not in r and
            (r["fra"] is None or r["carry"] is None or len(r["y"]) < 3)]
    if miss:
        print("rows with missing fields:", miss)


if __name__ == "__main__":
    main()
