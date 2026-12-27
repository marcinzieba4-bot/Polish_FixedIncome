"""The strategy desk on zembihf.xyz/polishfi/: a "What to do now" card (actions for the coming closes, the reasons, the
market background, the book and the live record) and a "Strategy document" button, put into the dashboard page.

Usage:
  python src/build_strategy_desk.py --page dist/polishfi/index.html [--out dist/polishfi/index.html]

Reads data/strategy/live/today.json (python src/strategy_live.py) and, when it is dated for the same close or later,
data/strategy/live/notes.json ({"asof": "YYYY-MM-DD", "bullets": [html, ...], "sources": [{"title", "url"}]}): the
day's market background, written by the daily run. The insert is idempotent: the block between <!--pfi-strategy-->
and <!--/pfi-strategy--> and the header button between <!--pfi-docbtn--> and <!--/pfi-docbtn--> are replaced.
"""
from __future__ import annotations

import datetime as dt
import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
LIVE = ROOT / "data/strategy/live"
DOC_URL = "/polishfi/strategy/"
BLOTTER_URL = "https://github.com/marcinzieba4-bot/Polish_FixedIncome/blob/claude/cool-brown-kfpw8g/data/strategy/live/blotter.json"

CSS = """
.sd .sd-grid{display:grid;grid-template-columns:minmax(0,1.7fr) minmax(260px,1fr);gap:18px;align-items:start}
@media (max-width:820px){.sd .sd-grid{grid-template-columns:1fr}}
.sd ol.sd-act{margin:4px 0 0;padding:0;list-style:none;counter-reset:a}
.sd ol.sd-act>li{position:relative;padding:10px 12px 10px 44px;margin:0 0 8px;background:var(--surface-2);border-radius:6px}
.sd ol.sd-act>li::before{counter-increment:a;content:counter(a);position:absolute;left:12px;top:10px;width:22px;height:22px;
 border-radius:50%;background:var(--ink);color:var(--surface);font-size:12px;font-weight:600;display:flex;align-items:center;justify-content:center}
.sd .sd-when{display:inline-block;font-size:11px;font-weight:600;letter-spacing:.04em;text-transform:uppercase;color:var(--gold);margin-right:6px}
.sd tr.sd-why-row td{color:var(--ink-2);border-bottom:1px solid var(--line)}
.sd .sd-tk{font-family:'IBM Plex Mono',monospace;font-size:12.5px;color:var(--ink-2);margin-top:4px}
.sd .sd-kpis{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.sd .sd-kpi{background:var(--surface-2);border-radius:6px;padding:9px 11px}
.sd .sd-kpi .l{font-size:11px;color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
.sd .sd-kpi .v{font-size:19px;font-weight:600;font-variant-numeric:tabular-nums;margin-top:1px}
.sd .sd-kpi .d{font-size:11.5px;color:var(--ink-2)}
.sd ul.sd-why{margin:4px 0 0;padding-left:18px}.sd ul.sd-why li{margin:6px 0;color:var(--ink-2)}.sd ul.sd-why b{color:var(--ink)}
.sd details{margin-top:12px;border:1px solid var(--grid);border-radius:6px;padding:8px 12px}
.sd details summary{cursor:pointer;font-weight:600;font-size:13.5px}
.sd .sd-src{font-size:12px;color:var(--muted);margin-top:6px}.sd .sd-src a{color:var(--gold)}
.sd .sd-stale{margin-top:14px;font-size:12.5px;color:var(--ink-2);background:var(--gold-soft);border-radius:6px;padding:8px 12px}
.sd .sd-chart{position:relative;margin-top:6px}.sd .sd-chart svg{display:block;width:100%;height:auto}
.sd .sd-chart text{font-family:'IBM Plex Sans',system-ui,sans-serif;fill:var(--muted);font-size:11px}
.sd .sd-chart .gl{stroke:var(--grid);stroke-width:1}.sd .sd-chart .z{stroke:var(--axis);stroke-width:1}
.sd .sd-chart .ln{fill:none;stroke:var(--s1);stroke-width:2;stroke-linejoin:round;stroke-linecap:round}
.sd .sd-chart .lv{stroke:var(--ink-2);stroke-width:1;stroke-dasharray:3 3}
.sd .sd-chart .dot{fill:var(--s1);stroke:var(--surface);stroke-width:2}
.sd .sd-chart .xh{stroke:var(--ink-2);stroke-width:1;stroke-dasharray:3 3}
.sd .sd-chart .lab{fill:var(--ink-2);font-size:11.5px}
.sd .sd-tip{position:absolute;pointer-events:none;background:var(--surface);color:var(--ink);border:1px solid var(--ring);
 box-shadow:0 6px 20px rgba(0,0,0,.14);border-radius:6px;padding:6px 9px;font-size:12px;white-space:nowrap}
.sd-docbtn{display:inline-block;font-size:12px;font-weight:600;text-decoration:none;background:var(--ink);color:var(--surface)!important;
 border-radius:999px;padding:6px 14px;margin-right:8px;border:1px solid var(--ink)}
.sd-docbtn:hover{background:var(--gold);border-color:var(--gold)}
.sd-btns{margin-top:12px}.sd-docbtn.sd-ghost{background:transparent;color:var(--ink)!important;border-color:var(--grid)}
.sd-docbtn.sd-ghost:hover{border-color:var(--gold);color:var(--gold)!important;background:transparent}
"""


def esc(x):
    return html.escape(str(x))


def day(d):
    return dt.date.fromisoformat(d).strftime("%a %-d %b")


def bp(v, nd=1):
    return ("+" if v >= 0 else "−") + f"{abs(v):.{nd}f}bp"


def pct(v):
    return f"{abs(v):.1f}%"


def basket_txt(b, total):
    """'DS1035 4.3%, DS0436 3.0%' for a leg of `total` % of NAV spread on basket weights b."""
    return ", ".join(f"{t} {pct(total * w)}" for t, w in sorted(b.items(), key=lambda kv: -kv[1]))


def s6_ticket(step, b10, b2):
    tr, hold = step["trade"], step["hold"]
    parts = []
    if tr["y10"]:
        parts.append(f'{"buy" if tr["y10"] > 0 else "sell"} {pct(tr["y10"])} of NAV in 10Y ({basket_txt(b10, abs(tr["y10"]))})')
    if tr["y2"]:
        parts.append(f'{"buy" if tr["y2"] > 0 else "sell"} {pct(tr["y2"])} in 2Y ({basket_txt(b2, abs(tr["y2"]))})')
    return "; ".join(parts), hold


def actions(t):
    out = []
    nxt = t["next_close"]
    tr = t["trades"]
    names = dict(rv="S1 rich/cheap", pol_dur="S5b policy duration", auc10="S6 auction cycle")
    any_trade = False
    for s, lst in tr.items():
        if lst:
            any_trade = True
            tk = ", ".join(f'{"buy" if x["mv"] > 0 else "sell"} {x["ticker"]} {pct(x["mv"])}' for x in lst)
            out.append((nxt, f"<b>{names[s]}: trade at the close.</b>", tk))
    if not any_trade:
        out.append((nxt, "<b>No trade at the close.</b> Hold the book: the rich/cheap pairs stay on, S6 and S5b are flat.", ""))
    s6 = t["s6"]
    for step in s6["schedule"][:4]:
        tk, hold = s6_ticket(step, s6["b10"], s6["b2"])
        aucs = ", ".join(day(a) for a in step["auctions"])
        if step["to_dur"] < 0 and step["from_dur"] >= 0:
            what = f'<b>S6: underweight the 10Y basket by {abs(step["to_dur"]):.2f} dur-yr</b> into the {aucs} auction.'
        elif step["to_dur"] > 0 and step["from_dur"] <= 0:
            what = (f'<b>S6: auction close: switch to +{step["to_dur"]:.2f} dur-yr</b>: buy back the underweight and add the '
                    f'2Y&rarr;10Y switch (cash-neutral). Hold five sessions.')
        elif step["to_dur"] == 0:
            what = "<b>S6: close the post-auction overweight</b> (switch 10Y back into 2Y)."
        else:
            what = f'<b>S6: move to {step["to_dur"]:+.2f} dur-yr</b> (overlapping auctions {aucs}).'
        out.append((step["close"], what, tk + ". Per PLN 100m of NAV the % figures are PLN millions."))
    if not s6["schedule"]:
        out.append(("", "<b>S6: no MoF auction date in the next five weeks on the calendar.</b> Add each one as soon as the "
                        "MoF publishes it (the underweight starts 3 sessions ahead).", ""))
    return out


def why(t):
    s6, s1, s5, rec = t["s6"], t["s1"], t["s5b"], t["record"]
    L = []
    up = s6["upcoming_auctions"]
    if up:
        a = up[0]
        entry = next((x["close"] for x in s6["schedule"] if a in x["auctions"]), None)
        hol = [day(h) for h in s6["holidays"] if entry and entry < h < a and dt.date.fromisoformat(h).weekday() < 5]
        kind = {"sale": "sale", "switch": "switch", "tbc": "type to be announced"}.get(s6["kinds"].get(a), "")
        L.append(f"<b>S6, the 10Y supply cycle.</b> In 2021&ndash;2026 the 10Y basket yield rose 4.2bp on average from three sessions "
                 f"before a MoF auction to the auction close and fell 4.9bp over the next five sessions (t &asymp; 3, after the "
                 f"year&rsquo;s drift). Next auction: <b>{day(a)}</b> ({kind}). "
                 + (f"With the market closed on {', '.join(hol)}, the {day(entry)} close is the T&minus;3 entry. " if hol and entry else "")
                 + ("If the MoF cancels or moves the auction, move or skip the trade. " if entry else "")
                 + "Break-even is about 14 ticks per side, against our 3.")
    lc = s6.get("last_cycle")
    if lc:
        L.append(f"<b>Last cycle ({day(lc['auction'])} {lc['kind'] or 'auction'}):</b> 10Y basket {bp(lc['y10_pre_bp'])} into the "
                 f"auction and {bp(lc['y10_post_bp'])} after it. "
                 + (f"S6 held nothing before it (the pre-auction short netted against the previous auction&rsquo;s long) and made "
                    f"{bp(lc['post_bp'])} after." if lc["pre_bp"] == 0 else
                    f"S6 made {bp(lc['pre_bp'])} before and {bp(lc['post_bp'])} after.")
                 + (" Single cycles are noisy: in 2021&ndash;2026 the 10Y rallied after only 66% of auctions, so one post-auction window in three loses. The edge is the average." if lc["pre_bp"] + lc["post_bp"] < 0 else ""))
    if s1["flags"]:
        top = sorted(s1["flags"], key=lambda f: -abs(f["signal_bp"]))[:3]
        tx = "; ".join(f'{f["ticker"]} {bp(f["signal_bp"])} ({"cheap, overweight" if f["side"] == "overweight" else "rich, underweight"})'
                       for f in top)
        n_o = sum(f["side"] == "overweight" for f in s1["flags"])
        L.append(f"<b>S1 rich/cheap: {len(s1['flags'])} positions</b> ({n_o} overweight, {len(s1['flags']) - n_o} underweight, "
                 f"{t['settings']['s1_size']:.2f} dur-yr each, duration-neutral inside each bucket). A bond enters at &plusmn;"
                 f"{t['settings']['s1_entry_bp']:.0f}bp of residual against the fitted curve (relative to its bucket) and leaves "
                 f"when it crosses back through zero. Largest now: {tx}."
                 + (" Watch: " + ", ".join(f'{w["ticker"]} {bp(w["signal_bp"])}' for w in s1["watch"]) + "." if s1["watch"] else ""))
    st = "on" if s5["on"] else ("locked after a stop" if s5["locked"] else "off")
    L.append(f"<b>S5b policy duration: {st}.</b> The 1y1y forward is {s5['gap_bp']:.0f}bp above the NBP rate "
             f"({s5['nbp']:.2f}%) against the {s5['entry_gap']:.0f}bp entry, and the 1Y zero is {bp(s5['z1_bp'], 0)} against the "
             f"NBP rate (entry: +{s5['entry_z1']:.0f}bp). "
             + ("The curve prices hikes beyond a year but not in the front end, so there is no outright long to take. "
                if not s5["on"] and s5["z1_bp"] < s5["entry_z1"] else "")
             + (f"Next MPC meeting: {t['market']['mpc_next_note']}." if t["market"].get("mpc_next_note") else ""))
    return L


def kpis(t):
    rec, mk = t["record"], t["market"]
    k = [("Active duration", f'{t["active_dur"]:+.2f}', f'dur-yr vs TBSP; at the next close {t["active_dur_next"]:+.2f}'),
         ("S6 now / next", f'{t["s6"]["now"]:+.2f} / {t["s6"]["next"]:+.2f}', "dur-yr, 10Y supply cycle"),
         ("Live since " + day(rec["since"]), bp(rec["net_bp"]), f'{rec["sessions"]} sessions, costs {rec["cost_bp"]:.1f}bp'),
         ("2026 to date", bp(rec["ytd_bp"], 0), "vs TBSP, net; backtest to 11 Dec, then live"),
         ("10Y basket", f'{mk["baskets"]["10Y"]["ytm"]:.2f}%', f'{bp(mk["baskets"]["10Y"]["chg_1w_bp"])} on the week'),
         ("2Y basket", f'{mk["baskets"]["2Y"]["ytm"]:.2f}%', f'{bp(mk["baskets"]["2Y"]["chg_1w_bp"])} on the week'),
         ("TBSP", f'{mk["tbsp_mtd_pct"]:+.2f}%', f'month to date; {mk["tbsp_ytd_pct"]:+.2f}% in 2026'),
         ("NBP reference", f'{mk["nbp"]:.2f}%', mk.get("mpc_next_note") or "")]
    return "".join(f'<div class="sd-kpi"><div class="l">{esc(a)}</div><div class="v">{b}</div><div class="d">{esc(c)}</div></div>'
                   for a, b, c in k)


def chart(t):
    cum = t["record"]["cum"]
    if len(cum) < 5:
        return ""
    base = cum[0][1]
    cum = [(d, round(v - base, 1)) for d, v in cum]
    W, H, ml, mr, mt, mb = 760, 220, 46, 86, 12, 26
    ds = [d for d, _ in cum]
    vs = [v for _, v in cum]
    d0, d1 = dt.date.fromisoformat(ds[0]), dt.date.fromisoformat(ds[-1])
    X = lambda d: ml + (dt.date.fromisoformat(d) - d0).days / max(1, (d1 - d0).days) * (W - ml - mr)
    step = 25 if max(abs(v) for v in vs) - min(0, min(vs)) < 150 else 50
    lo, hi = min(0, min(vs)), max(0, max(vs))
    ymin, ymax = int(lo // step) * step, (int(hi // step) + 1) * step
    Y = lambda v: mt + (ymax - v) / (ymax - ymin) * (H - mt - mb)
    p = []
    for v in range(ymin, ymax + 1, step):
        p.append(f'<line class="{"z" if v == 0 else "gl"}" x1="{ml}" x2="{W - mr}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>'
                 f'<text x="{ml - 6}" y="{Y(v) + 4:.1f}" text-anchor="end">{"0" if v == 0 else f"{v:+d}".replace("-", "−")}</text>')
    y0 = d0.year
    for y in range(y0, d1.year + 1):
        for m in (1, 4, 7, 10):
            dd = dt.date(y, m, 1)
            if d0 <= dd <= d1:
                p.append(f'<text x="{X(dd.isoformat()):.1f}" y="{H - 8}" text-anchor="middle">{dd.strftime("%b %y")}</text>')
    pts = " ".join(f"{X(d):.1f},{Y(v):.1f}" for d, v in cum)
    p.append(f'<polyline class="ln" points="{pts}"/>')
    ls = t["record"]["since"]
    if ds[0] <= ls <= ds[-1]:
        x = X(ls)
        p.append(f'<line class="lv" x1="{x:.1f}" x2="{x:.1f}" y1="{mt}" y2="{H - mb}"/>'
                 f'<text class="lab" x="{x - 4:.1f}" y="{mt + 10}" text-anchor="end">backtest | live</text>')
    p.append(f'<circle class="dot" cx="{X(ds[-1]):.1f}" cy="{Y(vs[-1]):.1f}" r="4"/>'
             f'<text class="lab" x="{X(ds[-1]) + 9:.1f}" y="{Y(vs[-1]) + 4:.1f}">{bp(vs[-1], 0)}</text>')
    data = json.dumps(dict(d=ds, v=vs, ml=ml, pw=W - ml - mr, vw=W))
    return f'''<div class="sd-chart" id="sdChart"><svg viewBox="0 0 {W} {H}" role="img"
aria-label="Cumulative active return of the strategy vs TBSP since January 2025, bp of NAV">{"".join(p)}
<line class="xh" x1="0" x2="0" y1="{mt}" y2="{H - mb}" visibility="hidden"/>
<rect x="{ml}" y="{mt}" width="{W - ml - mr}" height="{H - mt - mb}" fill="transparent" class="hit"/></svg>
<div class="sd-tip" hidden></div><script type="application/json">{data}</script></div>'''


JS = """<script>(function(){const c=document.getElementById('sdChart');if(!c)return;const svg=c.querySelector('svg'),hit=c.querySelector('.hit'),
xh=c.querySelector('.xh'),tip=c.querySelector('.sd-tip'),D=JSON.parse(c.querySelector('script').textContent);
const t0=new Date(D.d[0]),t1=new Date(D.d[D.d.length-1]),X=d=>D.ml+(new Date(d)-t0)/(t1-t0)*D.pw;
const f=v=>(v>=0?'+':'\\u2212')+Math.abs(v).toFixed(1)+'bp';
hit.addEventListener('mousemove',ev=>{const p=svg.createSVGPoint();p.x=ev.clientX;p.y=ev.clientY;const q=p.matrixTransform(svg.getScreenCTM().inverse());
let lo=0,hi=D.d.length-1;while(hi-lo>1){const m=(lo+hi)>>1;if(X(D.d[m])<q.x)lo=m;else hi=m}
const i=Math.abs(X(D.d[lo])-q.x)<Math.abs(X(D.d[hi])-q.x)?lo:hi,x=X(D.d[i]);xh.setAttribute('x1',x);xh.setAttribute('x2',x);
xh.setAttribute('visibility','visible');tip.innerHTML='<b>'+D.d[i]+'</b><br>cumulative '+f(D.v[i]);tip.hidden=false;
const r=svg.getBoundingClientRect(),px=x/D.vw*r.width;tip.style.left=(px>r.width*.6?px-tip.offsetWidth-10:px+10)+'px';tip.style.top='6px'});
hit.addEventListener('mouseleave',()=>{tip.hidden=true;xh.setAttribute('visibility','hidden')});})();</script>"""


def book_table(t):
    rows = "".join(f'<tr><td class="l">{esc(b["ticker"])}</td><td>{b["dur"]:+.3f}</td><td>{b["mv"]:+.2f}%</td><td>{b["tbsp_w"]:.2f}%</td></tr>'
                   for b in t["book"])
    return (f'<details><summary>The book after the {day(t["asof"])} close ({len(t["book"])} lines, all sleeves netted)</summary>'
            f'<div class="tablewrap"><table class="t"><thead><tr><th class="l">Bond</th><th>Active dur-yr</th><th>Active weight, % NAV</th>'
            f'<th>TBSP weight</th></tr></thead><tbody>{rows}</tbody></table></div>'
            f'<p class="small">Active = vs the TBSP holding. Long-only: no bond goes below 10% of its benchmark weight.</p></details>')



def blotter_html(t):
    """the trade blotter: net executions of the recent closes, the P&L of the booked book, the open book by sleeve."""
    b = t.get("blotter")
    if not b:
        return ""
    names = {"auc10": "S6", "rv": "S1", "pol_dur": "S5b", "lo_fix": "repair"}
    pn = " &middot; ".join(f"{names.get(k, k)} {bp(v)}" for k, v in b["pnl_bp"].items())
    rows = []
    for r in b["recent"]:
        why = "; ".join(esc(w["reason"]) for w in r["why"] if w["sleeve"] != "lo_fix") or "re-weights"
        for i, g in enumerate(r["legs"]):
            by = ", ".join(f"{names.get(k, k)} {v:+.2f}" for k, v in g["by"].items() if abs(v) >= 0.005)
            rows.append(f'<tr><td class="l">{day(r["d"]) if i == 0 else ""}</td><td class="l">{esc(g["ticker"])}</td>'
                        f'<td class="l">{g["side"]}</td><td>{g["mv_pct"]:+.2f}%</td><td>{g["nominal_pln_m"]:+.2f}</td>'
                        f'<td>{g["clean"]:.2f}</td><td>{g["ytm"]:.3f}%</td><td class="l small">{esc(by)}</td></tr>')
        rows.append(f'<tr class="sd-why-row"><td></td><td class="l small" colspan="7">{why}</td></tr>')
    op = "; ".join(f'{esc(o["name"])} {o["dur_yr"]:+.2f} dur-yr in {o["lines"]} lines ({o["gross_mv_pct"]:.1f}% of NAV gross)'
                   for o in b["open"].values()) or "flat"
    return (f'<h3>Trade blotter: booked since {day(b["start"])}</h3>'
            f'<p class="small">{b["n_trades"]} bond trades booked at the BondSpot fixing of each close; net P&amp;L of the booked book '
            f'<b>{bp(b["net_bp"])}</b> of NAV ({pn}), after {b["cost_bp"]:.1f}bp of spread at the model {t["settings"]["ticks_per_side"]:.0f} ticks per side. '
            f'Open after the {day(b["last"])} close: {op}.</p>'
            f'<div class="tablewrap"><table class="t"><thead><tr><th class="l">Close</th><th class="l">Bond</th><th class="l">Side</th>'
            f'<th>% of NAV</th><th>PLN m face per 100m NAV</th><th>Clean</th><th>Yield</th><th class="l">From sleeve, % NAV</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>'
            f'<p class="small">Net execution per bond across sleeves (what one would deal), last {len(b["recent"])} trading closes; re-weights under '
            f'{b["min_mv"]:.2f}% of NAV per bond are booked but not listed. Every row, sleeve by sleeve, is in the append-only '
            f'<a href="{BLOTTER_URL}" rel="noopener">blotter file</a>.</p>')

def card(t, notes=None):
    acts = "".join(f'<li>{f"<span class=sd-when>{day(w)} close</span>" if w else ""}{a}'
                   f'{f"<div class=sd-tk>{tk}</div>" if tk else ""}</li>' for w, a, tk in actions(t))
    whys = "".join(f"<li>{x}</li>" for x in why(t))
    nb = ""
    if notes and notes.get("asof", "") >= t["asof"] and notes.get("bullets"):
        src = " &middot; ".join(f'<a href="{esc(s["url"])}" rel="noopener">{esc(s["title"])}</a>' for s in notes.get("sources", []))
        nb = (f'<h3>Market background</h3><ul class="sd-why">{"".join(f"<li>{b}</li>" for b in notes["bullets"])}</ul>'
              + (f'<div class="sd-src">Sources: {src}</div>' if src else ""))
    st = t["settings"]
    return f"""<!--pfi-strategy-->
<style>{CSS}</style>
<section class="card sd" id="strategy">
<h2>What to do now <span class="tag">Strategy desk &middot; BondSpot close {day(t["asof"])}</span></h2>
<p class="lede">POLGB overlay against TBSP, Portfolio B: S1 rich/cheap + S5b policy duration + S6 auction cycle at
{st["s6_size"]:.2f} dur-yr with hybrid funding, priced at bid/ask {st["bidask"]:.2f} ({st["ticks_per_side"]:.0f} ticks per side).
Updated every session after the fixing. Full rules and the 2021&ndash;2026 record:
<a href="{DOC_URL}">strategy document</a>.</p>
<div class="sd-grid"><div><h3>Actions</h3><ol class="sd-act">{acts}</ol></div>
<div><h3>Status</h3><div class="sd-kpis">{kpis(t)}</div></div></div>
<h3>Why</h3><ul class="sd-why">{whys}</ul>
{nb}
<h3>Record: cumulative active return vs TBSP since 2 Jan 2025, bp of NAV, net of costs</h3>
{chart(t)}
<p class="small">Daily. Backtest to 11 Dec 2026 (frozen rules); live from 14 Dec. Hover for the value.</p>
{blotter_html(t)}
{book_table(t)}
<p class="sd-stale">This box is rebuilt after every BondSpot close (last: {esc(t["generated"])}). The sections below it are the
market desk snapshot from the 9 Nov 2026 close; for the daily point-in-time reports use the archive link at the top.</p>
</section>
{JS}
<!--/pfi-strategy-->"""


def inject(page, block):
    page = re.sub(r"\n<!--pfi-strategy-->.*?<!--/pfi-strategy-->", "", page, flags=re.S)
    page = re.sub(r"<!--pfi-docbtn-->.*?<!--/pfi-docbtn-->", "", page, flags=re.S)
    btn = (f'<!--pfi-docbtn--><div class="sd-btns"><a class="sd-docbtn" href="{DOC_URL}">Strategy document</a>'
           f'<a class="sd-docbtn sd-ghost" href="#strategy">What to do now</a></div><!--/pfi-docbtn-->')
    h = page.index('<header class="top">')
    m = page.index("</div>", page.index('<div class="meta">', h)) + len("</div>")
    page = page[:m] + btn + page[m:]
    link = '\n  <a href="#strategy">What to do now</a>'
    page = page.replace(link, "")
    page = page.replace('<nav class="toc" aria-label="Sections">', '<nav class="toc" aria-label="Sections">' + link, 1)
    i = page.index("</nav>", page.index('<nav class="toc"')) + len("</nav>")
    return page[:i] + "\n" + block + page[i:]


def main():
    a = sys.argv[1:]
    src = pathlib.Path(a[a.index("--page") + 1])
    out = pathlib.Path(a[a.index("--out") + 1]) if "--out" in a else src
    t = json.loads((LIVE / "today.json").read_text())
    npath = LIVE / "notes.json"
    notes = json.loads(npath.read_text()) if npath.exists() else None
    page = inject(src.read_text(encoding="utf-8"), card(t, notes))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    print("wrote", out, len(page.encode()), "bytes; as of", t["asof"])


if __name__ == "__main__":
    main()
