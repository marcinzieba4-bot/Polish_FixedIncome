"""Strategy report page: backtest vs TBSP, sleeve attribution, policy-gap signal, current positions.

Usage: python src/build_strategy_page.py  ->  dist/strategy/index.html  (reads data/strategy/backtest.json, tier2_sensitivity.json)
"""
from __future__ import annotations

import html
import json
import math
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
E = html.escape


def sg(x, d=1):
    r = round(x, d)
    return ("+" if r > 0 else "−" if r < 0 else "") + f"{abs(r):.{d}f}"


def main():
    B = json.loads((ROOT / "data/strategy/backtest.json").read_text())
    T2 = json.loads((ROOT / "data/strategy/tier2_sensitivity.json").read_text())
    daily = B["daily"]
    S = B["summary"]
    DN = B["duration_neutral_only"]
    K_IS, K_REP, K_OOS, K_CAL = list(S.keys())

    # ---- chart series
    dates = [r["d"] for r in daily]
    cum = {"alpha": [], "rv": [], "pol_curve": [], "pol_dur": []}
    acc = dict.fromkeys(cum, 0.0)
    for r in daily:
        s = r["sleeves"]
        acc["alpha"] += sum(s.values()) - r["net_cost"]
        for k in ("rv", "pol_curve", "pol_dur"):
            acc[k] += s.get(k, 0.0)
        for k in cum:
            cum[k].append(round(acc[k], 2))
    gap = [round(r["meta"].get("pol_curve_gap", float("nan")), 1) for r in daily]
    z1 = [round(r["meta"].get("pol_curve_z1", float("nan")), 1) for r in daily]
    t2 = [r["meta"].get("pol_dur_on", 0.0) for r in daily]
    bands, on = [], None
    for d, v in zip(dates, t2):
        if v and on is None:
            on = d
        if not v and on:
            bands.append([on, d])
            on = None
    if on:
        bands.append([on, dates[-1]])
    # 2026 total returns
    d26 = [r for r in daily if r["d"] >= "2026-01-02"]
    tb, pf, tbv, pfv = 1.0, 1.0, [], []
    for r in d26:
        a = (sum(r["sleeves"].values()) - r["net_cost"]) / 1e4
        tb *= 1 + r["tbsp"]
        pf *= 1 + r["tbsp"] + a
        tbv.append(round((tb - 1) * 100, 3))
        pfv.append(round((pf - 1) * 100, 3))
    charts = dict(
        alpha=dict(dates=dates, unit="bp", vlines=[["2026-04-01", "Out of sample from 1 Apr 2026"]],
                   series=[dict(name="Net alpha (all sleeves, after costs)", short="Net alpha", key="s1", v=cum["alpha"]),
                           dict(name="S5b policy duration (gross)", short="S5b", key="s4", v=cum["pol_dur"]),
                           dict(name="S1 structural rich/cheap (gross)", short="S1", key="s2", v=cum["rv"]),
                           dict(name="S5a policy curve (gross)", short="S5a", key="s3", v=cum["pol_curve"])]),
        gap=dict(dates=dates, unit="bp", bands=bands, refs=[[150, "Tier 2 gap 150bp"], [75, "Tier 1 gap 75bp"], [25, "Tier 2 1Y 25bp"]],
                 vlines=[["2026-04-01", "Out of sample"]],
                 series=[dict(name="1y1y POLGB forward − NBP rate", short="1y1y fwd", key="s1", v=gap),
                         dict(name="1Y POLGB zero − NBP rate", short="1Y zero", key="s2", v=z1)]),
        tr=dict(dates=[r["d"] for r in d26], unit="%",
                series=[dict(name="Portfolio (TBSP replica + overlay)", short="Portfolio", key="s1", v=pfv),
                        dict(name="TBSP.Index (rebuilt)", short="TBSP", key="s2", v=tbv)]),
    )

    # ---- 2021-2026 history (frozen rules on the whole retrospective archive)
    HP = ROOT / "data/strategy/history/backtest_history.json"
    hist_html = ""
    if HP.exists():
        HB = json.loads(HP.read_text())
        hd = HB["daily"]
        hdates = [r["d"] for r in hd]
        hc = {"alpha": [], "rv": [], "pol_curve": [], "pol_dur": []}
        acc = dict.fromkeys(hc, 0.0)
        for r in hd:
            s_ = r["sleeves"]
            acc["alpha"] += sum(s_.values()) - r["net_cost"]
            for k in ("rv", "pol_curve", "pol_dur"):
                acc[k] += s_.get(k, 0.0)
            for k in hc:
                hc[k].append(round(acc[k], 2))
        hb, on = [], None
        for r in hd:
            if r.get("t2") and on is None:
                on = r["d"]
            if not r.get("t2") and on:
                hb.append([on, r["d"]])
                on = None
        if on:
            hb.append([on, hdates[-1]])
        hikes = HB.get("nbp_hikes", [])
        vl = [["2025-09-01", "Design window"]] + ([[hikes[0], "First NBP hike"]] if hikes else [])
        charts["hist"] = dict(dates=hdates, unit="bp", vlines=vl, bands=hb,
                              series=[dict(name="Net alpha (all sleeves, after base costs)", short="Net alpha", key="s1", v=hc["alpha"]),
                                      dict(name="S5b policy duration (gross)", short="S5b", key="s4", v=hc["pol_dur"]),
                                      dict(name="S1 structural rich/cheap (gross)", short="S1", key="s2", v=hc["rv"]),
                                      dict(name="S5a policy curve (gross)", short="S5a", key="s3", v=hc["pol_curve"])])
        charts["hgap"] = dict(dates=hdates, unit="bp", bands=hb, vlines=vl,
                              refs=[[150, "Tier 2 gap 150bp"], [75, "Tier 1 ±75bp"], [-75, ""]],
                              series=[dict(name="1y1y POLGB forward − NBP rate", short="1y1y fwd", key="s1", v=[round(r["gap"], 1) if r.get("gap") is not None else None for r in hd]),
                                      dict(name="1Y POLGB zero − NBP rate", short="1Y zero", key="s2", v=[round(r["z1"], 1) if r.get("z1") is not None else None for r in hd])])
        HS, RS = HB["base_costs"]["summary"], HB["regime_costs"]["summary"]
        HDN, RDN = HB["base_costs"]["duration_neutral_only"], HB["regime_costs"]["duration_neutral_only"]
        RC = HB.get("replica_check", {})
        SHORT = {"Never seen: Jan 2021 - Aug 2025": "Never seen: 2021 – Aug 2025", "Design + first test: Sep 2025 - Dec 2026": "Design + test: Sep 2025 – 2026",
                 "Full: Jan 2021 - Dec 2026": "Full: 2021 – 2026"}
        hrows = ""
        for k in HS:
            b, a, sl = HS[k], HS[k]["alpha"], HS[k]["sleeves"]
            off = RC.get(k, {}).get("official")
            hrows += (f"<tr><td class='l nw'>{E(SHORT.get(k, k))}</td><td>{'' if off is None else f'{off:+.2f}%'}</td><td>{b['tbsp_pct']:+.2f}%</td><td>{b['port_pct']:+.2f}%</td>"
                      f"<td><b>{sg(a['total_bp'])}</b></td><td>{(a['ir'] or 0):.2f}</td><td>{a['maxdd_bp']:.0f}</td><td>{b['cost_bp']:.0f}</td>"
                      f"<td>{sg(RS[k]['alpha']['total_bp'])}</td><td>{sg(sl['rv']['gross']['total_bp'])}</td><td>{sg(sl['pol_curve']['gross']['total_bp'])}</td>"
                      f"<td>{sg(sl['pol_dur']['gross']['total_bp'])}</td><td>{b['days_with_duration']}/{b['n_days']}</td></tr>")
        erows = ""
        for y, e in HB["evidence_by_year"].items():
            erows += (f"<tr><td class='l'>{y}</td><td>{e['nbp_start']:.2f} → {e['nbp_end']:.2f}</td><td>{sg(e['gap_min'], 0)} … {sg(e['gap_max'], 0)}</td>"
                      f"<td>{e['rc_level_vs_fwd20_corr']:+.2f}</td><td>{e['auctions']}</td><td>{sg(e['s2s10_into_auction'], 2)}</td><td>{sg(e['s2s10_after_auction'], 2)}</td>"
                      f"<td>{sg(e['s2s10_month_end'], 2)} / {sg(e['s2s10_other'], 2)}</td></tr>")
        t2r = "".join(f"<tr><td class='l'>{E(x['start'])} → {E(x['end'])}</td><td>{x['days']}</td><td>{sg(x['gap'] or 0, 0)}</td><td>{sg(x['z1'] or 0, 0)}</td><td><b>{sg(x['pnl'])}</b></td></tr>"
                      for x in HB["tier2_episodes"])
        K_NS, K_FULL = "Never seen: Jan 2021 - Aug 2025", "Full: Jan 2021 - Dec 2026"
        T2C, V2 = HB["tier2_checks"], HB["v2_candidate"]
        g1 = {(r["E"], r["X"]): r for r in HB["s1_grid"]}

        def vrow(label, base, quoted, note=""):
            return (f"<tr><td class='l'>{E(label)}</td><td>{sg(base[K_NS])}</td><td>{sg(quoted[K_NS]) if quoted else ''}</td>"
                    f"<td>{sg(base['2026'])}</td><td><b>{sg(base[K_FULL])}</b></td><td>{sg(quoted[K_FULL]) if quoted else ''}</td><td class='l'>{E(note)}</td></tr>")
        net = lambda S_: {k: v["alpha"]["total_bp"] for k, v in S_.items()}
        vrows = (vrow("Frozen rules (S1 + S5a + S5b)", net(HS), net(RS), "as designed on 2025-26 data")
                 + vrow("Frozen rules without S5a (S1 + S5b)", net(HB["frozen_without_s5a"]["base_costs"]), net(HB["frozen_without_s5a"]["regime_costs"]),
                        "S5a lost 10bp gross over the never-seen years")
                 + vrow("S1 alone, entry 4bp (frozen)", net(HB["base_costs"]["rv_only"]), net(HB["regime_costs"]["rv_only"]), "gross positive in every year")
                 + vrow("S1 alone, entry 6bp (hindsight)", g1[(6.0, 0.0)]["base"], g1[(6.0, 0.0)]["quoted"], "fewer, larger dislocations")
                 + vrow("S1 alone, entry 8bp (hindsight)", g1[(8.0, 0.0)]["base"], g1[(8.0, 0.0)]["quoted"], "")
                 + vrow("Revised: S1 entry 6bp + S5b, no S5a (hindsight)", net(V2["base_costs"]), net(V2["regime_costs"]), "candidate; must earn its keep forward")
                 + vrow("S5b without the hike guard (gross)", T2C["without_hike_guard"]["by_period"], None, "−29bp Oct 2021, −39bp Mar 2022, −34bp Oct 2022"))
        hlede = (f"Same parameters, re-run on all {HS[K_FULL]['n_days']:,} sessions from 4 Jan 2021. Jan 2021 – Aug 2025 was never looked at when the rules were set. "
                 f"The rebuilt TBSP matches the official index within ±4bp in every year. Net alpha {sg(HS[K_FULL]['alpha']['total_bp'], 0)}bp over six years "
                 f"(IR {HS[K_FULL]['alpha']['ir']:.2f}); only {sg(HS[K_NS]['alpha']['total_bp'], 0)}bp of it in the never-seen years, and "
                 f"{sg(RS[K_NS]['alpha']['total_bp'], 0)}bp there if trades pay the quoted BondSpot bid/ask. Shaded = tier-2 duration on (2026 only).")
        hist_html = HIST_TEMPLATE.format(hrows=hrows, erows=erows, t2r=t2r, vrows=vrows).replace("<!--HLEDE-->", E(hlede))

    # ---- tables
    def prow(name, k, label=None):
        b = S[k]
        a = b["alpha"]
        return (f"<tr><td class='l'>{E(label or name)}</td><td>{b['tbsp_pct']:+.2f}%</td><td>{b['port_pct']:+.2f}%</td>"
                f"<td><b>{sg(a['total_bp'])}</b></td><td>{sg(a['ann_bp'], 0)}</td><td>{a['vol_bp']:.0f}</td><td>{(a['ir'] or 0):.2f}</td>"
                f"<td>{a['maxdd_bp']:.0f}</td><td>{b['cost_bp']:.0f}</td><td>{sg(DN[k]['alpha']['total_bp'])}</td><td>{b['days_with_duration']}/{b['n_days']}</td></tr>")
    period_rows = (prow("", K_IS, "Training: Sep 2025 – Mar 2026") + prow("", K_REP, "Reports window: Jan – Mar 2026")
                   + prow("", K_OOS, "Out of sample: Apr – 11 Dec 2026") + prow("", K_CAL, "Calendar 2026 to 11 Dec"))
    names = {"rv": "S1 structural rich/cheap", "pol_curve": "S5a policy curve (2s5s)", "pol_dur": "S5b policy duration (rare, ≤ +0.5y)"}
    sl_rows = "".join(
        f"<tr><td class='l'>{E(n)}</td>" + "".join(f"<td>{sg(S[k]['sleeves'][s]['gross']['total_bp'])}</td>" for k in (K_IS, K_OOS, K_CAL))
        + f"<td>{(S[K_CAL]['sleeves'][s]['gross']['ir'] or 0):.2f}</td><td>{S[K_CAL]['sleeves'][s]['standalone_cost_bp']:.1f}</td></tr>"
        for s, n in names.items())
    M = B["monthly"]
    months = sorted(M["tbsp"])
    mrows = ""
    for m in months:
        a = sum(M[s].get(m, 0.0) for s in ("rv", "pol_curve", "pol_dur", "lo_fix")) + M["cost"].get(m, 0.0)
        mrows += (f"<tr><td class='l'>{m}</td><td>{sg(M['tbsp'][m], 0)}</td><td>{sg(M['rv'].get(m, 0))}</td><td>{sg(M['pol_curve'].get(m, 0))}</td>"
                  f"<td>{sg(M['pol_dur'].get(m, 0))}</td><td>{sg(M['cost'].get(m, 0))}</td><td><b>{sg(a)}</b></td></tr>")
    grid = {(g["gap"], g["z1"]): g["oos_net"] for g in T2}
    t2rows = "".join(f"<tr><td class='l'>{g}bp</td>" + "".join(f"<td>{sg(grid[(g, z)])}</td>" for z in (0, 15, 25, 35)) + "</tr>" for g in (100, 125, 150, 175))
    lp = B["last_positions"]
    rv_pos = sorted(lp.get("rv", {}).items(), key=lambda kv: -kv[1])
    rv_txt = ", ".join(f"{t} {sg(v, 2)}y" for t, v in rv_pos if abs(v) >= 0.03)
    last = daily[-1]["meta"]

    tiles = [
        ("Alpha vs TBSP, 2026 to 11 Dec", f"{sg(S[K_CAL]['alpha']['total_bp'], 0)}bp", f"after costs · IR {S[K_CAL]['alpha']['ir']:.1f} · TE {S[K_CAL]['alpha']['vol_bp']:.0f}bp"),
        ("Out of sample, Apr – Dec 2026", f"{sg(S[K_OOS]['alpha']['total_bp'], 0)}bp", f"portfolio {S[K_OOS]['port_pct']:+.2f}% vs TBSP {S[K_OOS]['tbsp_pct']:+.2f}%"),
        ("Duration-neutral sleeves only", f"{sg(DN[K_CAL]['alpha']['total_bp'], 0)}bp", f"2026 · IR {DN[K_CAL]['alpha']['ir']:.1f}: real but thin after costs"),
        ("Rare duration tier", f"{sg(S[K_OOS]['sleeves']['pol_dur']['gross']['total_bp'], 0)}bp", f"2 episodes · on {S[K_CAL]['days_with_duration']} of {S[K_CAL]['n_days']} sessions"),
    ]
    if HP.exists():
        tiles = [
            ("Alpha vs TBSP, Jan 2021 – Dec 2026", f"{sg(HS[K_FULL]['alpha']['total_bp'], 0)}bp",
             f"frozen rules, base costs · IR {HS[K_FULL]['alpha']['ir']:.2f} · {sg(RS[K_FULL]['alpha']['total_bp'], 0)}bp at quoted bid/ask"),
            ("Never seen: Jan 2021 – Aug 2025", f"{sg(HS[K_NS]['alpha']['total_bp'], 0)}bp",
             f"≈ {sg(HS[K_NS]['alpha']['total_bp'] / 4.67, 0)}bp a year · {sg(RS[K_NS]['alpha']['total_bp'], 0)}bp at quoted bid/ask"),
            ("Calendar 2026 to 11 Dec", f"{sg(S[K_CAL]['alpha']['total_bp'], 0)}bp", f"IR {S[K_CAL]['alpha']['ir']:.1f} · of which the rare duration tier {sg(S[K_CAL]['sleeves']['pol_dur']['gross']['total_bp'], 0)}bp"),
            ("Rare duration tier, 2021–2026", "2 trades", f"both in 2026 · its hike guard avoided {sg(T2C['without_hike_guard']['by_period'][K_NS], 0)}bp in 2021–22"),
        ]
    tiles_html = "".join(f'<div class="tile"><div class="tl">{E(a)}</div><div class="tv">{E(b)}</div><div class="td">{E(c)}</div></div>' for a, b, c in tiles)

    body = f"""
<header class="hd">
  <h1>POLGB relative-value overlay vs TBSP</h1>
  <p class="sub">Strategy built from the 61 point-in-time desk reports (2 Jan – 31 Mar 2026), trained on Sep 2025 – Mar 2026 prices, tested on BondSpot fixings to {E(B['last_date'])}, then re-run unchanged over the whole 2021–2026 retrospective archive.
  TBSP replica + DV01-neutral sleeves; the only duration position is a rare, capped policy override. Costs: half bid/offer 1.5 / 1.0 / 0.75bp of yield (&lt;3.5Y / 3.5–6.5Y / &gt;6.5Y). Not investment advice.</p>
</header>
<div class="tiles">{tiles_html}</div>
{hist_html}

<section class="card" id="alpha">
  <h2>Cumulative alpha vs TBSP since 22 Sep 2025, by sleeve (bp of NAV)</h2>
  <p class="lede">Net alpha is after costs; sleeve lines are gross. The duration-neutral book adds a few bp a quarter; the rare policy-duration tier made the year.</p>
  <div class="legend" data-for="alpha"></div>
  <div class="chart" id="chAlpha" role="img" aria-label="Cumulative alpha by sleeve"></div>
</section>

<section class="card" id="gap">
  <h2>NBP policy gap: what the POLGB curve prices vs the NBP rate (bp)</h2>
  <p class="lede">Tier 1 (2s5s steepener) is on above 75bp. Tier 2 (+0.5y in the 2Y basket) needs the gap above 150bp <i>and</i> the 1Y zero more than 25bp above the NBP rate; shaded periods are tier 2. The NBP held at 3.75% from 5 Mar through the 1–2 Dec 2026 MPC.</p>
  <div class="legend" data-for="gap"></div>
  <div class="chart" id="chGap" role="img" aria-label="Policy gap"></div>
</section>

<section class="card" id="tr">
  <h2>Total return in 2026: portfolio vs TBSP (%)</h2>
  <div class="legend" data-for="tr"></div>
  <div class="chart short" id="chTr" role="img" aria-label="Total return portfolio vs TBSP"></div>
</section>

<section class="card" id="results">
  <h2>Results by period (net of costs)</h2>
  <div class="tw"><table class="t"><thead><tr><th class="l">Period</th><th>TBSP</th><th>Portfolio</th><th>Alpha bp</th><th>Ann. bp</th><th>TE bp</th><th>IR</th><th>Max DD bp</th><th>Costs bp</th><th>Duration-neutral only bp</th><th>Days with duration</th></tr></thead><tbody>{period_rows}</tbody></table></div>
  <h3>Gross P&amp;L by sleeve (bp)</h3>
  <div class="tw"><table class="t"><thead><tr><th class="l">Sleeve</th><th>Training</th><th>Out of sample</th><th>2026</th><th>Gross IR 2026</th><th>Standalone costs 2026</th></tr></thead><tbody>{sl_rows}</tbody></table></div>
  <h3>Monthly attribution (bp) — table view of the alpha chart</h3>
  <div class="tw"><table class="t"><thead><tr><th class="l">Month</th><th>TBSP return</th><th>S1</th><th>S5a</th><th>S5b</th><th>Costs</th><th>Net alpha</th></tr></thead><tbody>{mrows}</tbody></table></div>
  <h3>Tier-2 robustness: out-of-sample net bp by threshold</h3>
  <p class="lede">The thresholds were set after seeing the full gap history, so tier 2's out-of-sample P&amp;L is not clean. The grid shows it does not hinge on the exact choice: positive in 15 of 16 cells. Only the loosest cell (no 1Y condition) buys into the March sell-off.</p>
  <div class="tw"><table class="t narrow"><thead><tr><th class="l">Gap ↓ / 1Y over NBP →</th><th>0bp</th><th>15bp</th><th>25bp</th><th>35bp</th></tr></thead><tbody>{t2rows}</tbody></table></div>
</section>

<section class="card" id="evidence">
  <h2>What the reports' data say</h2>
  <div class="tw"><table class="t"><thead><tr><th class="l">Idea</th><th class="l">Evidence (training | out of sample)</th><th class="l">Verdict</th></tr></thead><tbody>
  <tr><td class="l">Rich/cheap level vs fitted curve</td><td class="l">corr with 20-day forward change −0.54 | −0.33</td><td class="l"><b>Traded (S1)</b>: enter at ±4bp, exit at the bucket median</td></tr>
  <tr><td class="l">Rich/cheap deviation from own 20-day mean</td><td class="l">corr −0.35 | −0.35, but loses after costs at every setting</td><td class="l">Rejected (too fast for the bid/offer)</td></tr>
  <tr><td class="l">Auction concession in the auctioned line</td><td class="l">+0.3bp | +0.3bp over 136 line-events; auction yield − same-day fixing −0.2 | +0.4bp</td><td class="l">No edge: buy at auctions for liquidity, not concession</td></tr>
  <tr><td class="l">Supply cycle on the curve</td><td class="l">2s10s +2.0 | +1.0bp into the auction (T−2..T−1), −0.5 | −1.7bp after (T+1..T+3)</td><td class="l">Execution rule: time long-end buying into supply</td></tr>
  <tr><td class="l">Month-end TBSP extension</td><td class="l">2s10s −0.3bp a day over the last two sessions vs +0.2 otherwise; ≈ 0 after costs</td><td class="l">Execution rule only</td></tr>
  <tr><td class="l">2s5s10s fly reversion</td><td class="l">corr −0.79 | +0.02</td><td class="l">Rejected: failed out of sample</td></tr>
  <tr><td class="l">5s10s reversion</td><td class="l">corr −0.33 | −0.27; rule −0.7 | +2.2bp gross</td><td class="l">Rejected: negative after costs in training</td></tr>
  <tr><td class="l">NBP policy gap</td><td class="l">−30 → +128bp in March; +40 to +196bp out of sample with the NBP on hold</td><td class="l"><b>Traded (S5a, S5b)</b></td></tr>
  </tbody></table></div>
</section>

<section class="card" id="now">
  <h2>Positions at the {E(B['last_date'])} close</h2>
  <ul class="tight">
    <li><b>Policy:</b> gap {last.get('pol_curve_gap', 0):.0f}bp, 1Y zero {sg(last.get('pol_curve_z1', 0), 0)}bp vs NBP 3.75% → S5a 2s5s steepener <b>on</b>; S5b <b>off</b> (needs gap &gt; 150bp and 1Y &gt; +25bp).</li>
    <li><b>S1 rich/cheap:</b> {E(rv_txt)} (duration-years; overweights are cheap new issues, underweights are rich low-coupon DS lines).</li>
    <li><b>Structural sleeves (9 Nov readings):</b> WZ1127 / WZ0528 instead of rich 1–2Y fixed (+44 / +34bp vs same-maturity ASW); long-end ASW carry (10Y ASW 110–118bp); BGK FPC0229 / FPC0630 / FPC0231 (+44 / +24 / +25bp over POLGB, buy at BGK auctions); IZ0836 breakeven 2.53% (small); EUR issuer basis +26 to +30bp → stay in local POLGBs.</li>
    <li>Active duration 0.00 · TBSP modified duration 3.57 · no shorts needed on any day; underweights capped at 90% of the benchmark holding.</li>
  </ul>
  <p class="small">Full rules, risk limits and caveats: STRATEGY.md in the repository. Code: src/strategy_data.py, src/strategy_backtest.py.</p>
</section>
"""
    page = TEMPLATE.replace("<!--BODY-->", body).replace("/*DATA*/", json.dumps(charts, separators=(",", ":")).replace("</", "<\\/"))
    out = ROOT / "dist" / "strategy" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page)
    print("wrote", out, f"{len(page) / 1024:.0f} KB")


HIST_TEMPLATE = """
<section class="card" id="history">
  <h2>2021–2026: the same frozen rules on the whole retrospective history (bp of NAV)</h2>
  <p class="lede"><!--HLEDE--></p>
  <div class="legend" data-for="hist"></div>
  <div class="chart" id="chHist" role="img" aria-label="Cumulative alpha by sleeve 2021-2026"></div>
  <h3>NBP policy gap 2021–2026 (bp); shaded = tier-2 duration on</h3>
  <div class="legend" data-for="hgap"></div>
  <div class="chart" id="chHGap" role="img" aria-label="Policy gap 2021-2026"></div>
  <h3>Results by year (net of costs vs the rebuilt TBSP)</h3>
  <div class="tw"><table class="t"><thead><tr><th class="l">Period</th><th>TBSP official</th><th>TBSP rebuilt</th><th>Portfolio</th><th>Alpha bp</th><th>IR</th><th>Max DD</th><th>Costs</th><th>Alpha at quoted b/a</th><th>S1 gross</th><th>S5a gross</th><th>S5b gross</th><th>Duration days</th></tr></thead><tbody>{hrows}</tbody></table></div>
  <h3>Variants: net bp (base costs | costs scaled to the quoted bid/ask)</h3>
  <div class="tw"><table class="t"><thead><tr><th class="l">Variant</th><th>Never seen, base</th><th>Never seen, quoted</th><th>2026, base</th><th>2021–2026, base</th><th>2021–2026, quoted</th><th class="l">Note</th></tr></thead><tbody>{vrows}</tbody></table></div>
  <h3>Tier-2 duration episodes, 2021–2026</h3>
  <div class="tw"><table class="t narrow"><thead><tr><th class="l">Decided</th><th>Sessions</th><th>Gap at entry bp</th><th>1Y − NBP at entry bp</th><th>Gross bp</th></tr></thead><tbody>{t2r}</tbody></table></div>
  <h3>The reports' evidence, re-tested year by year</h3>
  <p class="lede">Reversion: correlation of a bond's rich/cheap level (vs its bucket) with its change over the next 20 sessions. Auction columns: mean 2s10s change in bp from close T−3 to T−1 and from T to T+3. Month-end: mean daily 2s10s change on the last two sessions vs all other sessions.</p>
  <div class="tw"><table class="t"><thead><tr><th class="l">Year</th><th>NBP %</th><th>Policy gap bp</th><th>Rich/cheap reversion corr</th><th>Auctions</th><th>2s10s into auction</th><th>2s10s after auction</th><th>2s10s month-end / other days</th></tr></thead><tbody>{erows}</tbody></table></div>
</section>
"""


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex"><title>POLGB RV overlay vs TBSP</title>
<style>
.vz{color-scheme:light;--page:#f9f9f9;--surface:#ffffff;--ink:#191919;--ink2:#666666;--grid:#e7e7e7;--axis:#c2c2c2;--ring:rgba(11,11,11,.10);
 --s1:#257de0;--s2:#f47230;--s3:#00b894;--s4:#f2a600;--band:rgba(37,125,224,.08)}
@media (prefers-color-scheme:dark){:root:where(:not([data-theme="light"])) .vz{color-scheme:dark;--page:#0b0b0b;--surface:#191919;--ink:#efefef;--ink2:#9c9c9c;--grid:#303030;--axis:#474747;--ring:rgba(255,255,255,.10);
 --s1:#338ced;--s2:#e76624;--s3:#00a888;--s4:#d28e05;--band:rgba(51,140,237,.12)}}
:root[data-theme="dark"] .vz{color-scheme:dark;--page:#0b0b0b;--surface:#191919;--ink:#efefef;--ink2:#9c9c9c;--grid:#303030;--axis:#474747;--ring:rgba(255,255,255,.10);
 --s1:#338ced;--s2:#e76624;--s3:#00a888;--s4:#d28e05;--band:rgba(51,140,237,.12)}
html,body{margin:0}
.vz{background:var(--page);color:var(--ink);font:14px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;padding:20px;min-height:100vh;box-sizing:border-box}
.vz .wrap{max-width:1180px;margin:0 auto}
.vz h1{font-size:24px;margin:0 0 6px}.vz h2{font-size:17px;margin:0 0 4px}.vz h3{font-size:14px;margin:18px 0 6px}
.vz .sub,.vz .lede,.vz .small{color:var(--ink2)}.vz .small{font-size:12px}.vz .lede{margin:0 0 8px}
.vz .tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin:16px 0}
.vz .tile,.vz .card{background:var(--surface);border-radius:10px;box-shadow:0 0 0 1px var(--ring)}
.vz .tile{padding:14px 16px}.vz .tl{color:var(--ink2);font-size:13px}.vz .tv{font-size:28px;font-weight:600;margin:2px 0}.vz .td{color:var(--ink2);font-size:12.5px}
.vz .card{padding:16px 18px;margin:14px 0}
.vz .chart{position:relative;height:320px;width:100%}.vz .chart.short{height:260px}
.vz .legend{display:flex;flex-wrap:wrap;gap:6px 16px;margin:6px 0;color:var(--ink2);font-size:12.5px}
.vz .legend i{display:inline-block;width:14px;height:2px;border-radius:2px;vertical-align:middle;margin-right:6px}
.vz .tip{position:absolute;pointer-events:none;background:var(--surface);color:var(--ink);box-shadow:0 0 0 1px var(--ring),0 4px 14px rgba(0,0,0,.12);border-radius:8px;padding:8px 10px;font-size:12px;white-space:nowrap;display:none;z-index:3}
.vz .tip .dd{color:var(--ink2);margin-bottom:4px}.vz .tip .r{display:flex;align-items:center;gap:8px}.vz .tip .r i{width:12px;height:2px;border-radius:2px;display:inline-block}
.vz .tip b{font-variant-numeric:tabular-nums;min-width:52px;text-align:right;display:inline-block}.vz .tip span{color:var(--ink2)}
.vz .tw{overflow-x:auto}.vz table.t{border-collapse:collapse;width:100%;font-size:13px;font-variant-numeric:tabular-nums}
.vz table.t.narrow{width:auto;min-width:360px}
.vz .t td.nw{white-space:nowrap}.vz .t th,.vz .t td{padding:5px 8px;border-bottom:1px solid var(--grid);text-align:right;white-space:nowrap}
.vz .t th{color:var(--ink2);font-weight:500}.vz .t .l{text-align:left;white-space:normal}
.vz ul.tight{margin:6px 0 0 18px;padding:0}.vz ul.tight li{margin:4px 0}
.vz svg text{fill:var(--ink2);font-size:11px;font-variant-numeric:tabular-nums}.vz svg text.lab{fill:var(--ink);font-size:11.5px}
</style></head>
<body><div class="vz"><div class="wrap">
<!--BODY-->
</div></div>
<script>
const DATA = /*DATA*/;
const NS = "http://www.w3.org/2000/svg";
function el(tag, attrs, parent){const e=document.createElementNS(NS,tag);for(const k in attrs)e.setAttribute(k,attrs[k]);if(parent)parent.appendChild(e);return e;}
function cssVar(name){return getComputedStyle(document.querySelector('.vz')).getPropertyValue('--'+name).trim();}
function niceTicks(lo,hi,n){const span=hi-lo||1;const step0=span/n;const mag=Math.pow(10,Math.floor(Math.log10(step0)));const step=[1,2,2.5,5,10].map(m=>m*mag).find(s=>s>=step0);const t=[];for(let v=Math.ceil(lo/step)*step;v<=hi+1e-9;v+=step)t.push(+v.toFixed(6));return t;}
const MON=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
function fmtD(d){const [y,m,dd]=d.split("-");return (+dd)+" "+MON[+m-1]+" "+y;}
function legend(key,cfg){const box=document.querySelector('.legend[data-for="'+key+'"]');if(!box)return;box.textContent="";
 cfg.series.forEach(s=>{const sp=document.createElement('span');const i=document.createElement('i');i.style.background='var(--'+s.key+')';sp.appendChild(i);sp.appendChild(document.createTextNode(s.name));box.appendChild(sp);});}
function lineChart(id,cfg){
 const host=document.getElementById(id);host.textContent="";
 const W=host.clientWidth,H=host.clientHeight;const narrow=W<560;
 const m={l:44,r:narrow?12:150,t:12,b:26};const iw=W-m.l-m.r,ih=H-m.t-m.b;
 const svg=el('svg',{width:W,height:H,viewBox:`0 0 ${W} ${H}`},host);
 const n=cfg.dates.length;const x=i=>m.l+(n>1?i/(n-1)*iw:0);
 let lo=Infinity,hi=-Infinity;cfg.series.forEach(s=>s.v.forEach(v=>{if(Number.isFinite(v)){lo=Math.min(lo,v);hi=Math.max(hi,v);}}));
 (cfg.refs||[]).forEach(r=>{lo=Math.min(lo,r[0]);hi=Math.max(hi,r[0]);});lo=Math.min(lo,0);const pad=(hi-lo)*0.06;lo-=pad;hi+=pad;
 const y=v=>m.t+ih-(v-lo)/(hi-lo)*ih;const idx=d=>{let k=cfg.dates.indexOf(d);if(k<0)k=cfg.dates.findIndex(x=>x>=d);return k<0?n-1:k;};
 (cfg.bands||[]).forEach(b=>{const x0=x(idx(b[0])),x1=x(idx(b[1]));el('rect',{x:x0,y:m.t,width:Math.max(1,x1-x0),height:ih,fill:cssVar('band')},svg);});
 niceTicks(lo,hi,5).forEach(t=>{el('line',{x1:m.l,x2:m.l+iw,y1:y(t),y2:y(t),stroke:t===0?cssVar('axis'):cssVar('grid'),'stroke-width':1},svg);
   const tx=el('text',{x:m.l-6,y:y(t)+3.5,'text-anchor':'end'},svg);tx.textContent=t+(cfg.unit==='%'?'%':'');});
 const months=[];cfg.dates.forEach((d,i)=>{if(i===0||d.slice(0,7)!==cfg.dates[i-1].slice(0,7))months.push(i);});
 const every=Math.ceil(months.length/(narrow?4:9));months.forEach((i,k)=>{if(k%every)return;const d=cfg.dates[i];const tx=el('text',{x:x(i),y:H-8,'text-anchor':'middle'},svg);tx.textContent=MON[+d.slice(5,7)-1]+(d.slice(5,7)==='01'||k===0?" "+d.slice(2,4):"");});
 (cfg.refs||[]).forEach(r=>{el('line',{x1:m.l,x2:m.l+iw,y1:y(r[0]),y2:y(r[0]),stroke:cssVar('ink2'),'stroke-width':1.5,'stroke-dasharray':'6 4',opacity:.7},svg);
   const tx=el('text',{x:m.l+4,y:y(r[0])-4},svg);tx.textContent=r[1];});
 (cfg.vlines||[]).forEach(v=>{const xv=x(idx(v[0]));el('line',{x1:xv,x2:xv,y1:m.t,y2:m.t+ih,stroke:cssVar('ink2'),'stroke-width':1.5,'stroke-dasharray':'6 4',opacity:.7},svg);
   const tx=el('text',{x:xv+4,y:m.t+11},svg);tx.textContent=v[1];});
 const ends=[];
 cfg.series.forEach(s=>{let dstr="",pen=false;s.v.forEach((v,i)=>{if(!Number.isFinite(v)){pen=false;return;}dstr+=(pen?"L":"M")+x(i).toFixed(1)+" "+y(v).toFixed(1);pen=true;});
   el('path',{d:dstr,fill:'none',stroke:cssVar(s.key),'stroke-width':2,'stroke-linejoin':'round','stroke-linecap':'round'},svg);
   let k=s.v.length-1;while(k>0&&!Number.isFinite(s.v[k]))k--;ends.push({s,k,yy:y(s.v[k])});
   el('circle',{cx:x(k),cy:y(s.v[k]),r:4,fill:cssVar(s.key),stroke:cssVar('surface'),'stroke-width':2},svg);});
 if(!narrow){ends.sort((a,b)=>a.yy-b.yy);let prev=-1e9;ends.forEach(e=>{e.ly=Math.max(e.yy,prev+14);prev=e.ly;});
   ends.forEach(e=>{const v=e.s.v[e.k];const xe=x(e.k);if(Math.abs(e.ly-e.yy)>2)el('line',{x1:xe+5,x2:xe+12,y1:e.yy,y2:e.ly,stroke:cssVar('axis'),'stroke-width':1},svg);
     const tx=el('text',{x:xe+14,y:e.ly+4,class:'lab'},svg);const nm=e.s.short||e.s.name.split(" (")[0];tx.textContent=(v>0?"+":"")+v.toFixed(cfg.unit==='%'?2:0)+(cfg.unit==='%'?'%':'bp')+"  "+nm;});}
 // hover layer
 const tip=document.createElement('div');tip.className='tip';host.appendChild(tip);
 const cross=el('line',{y1:m.t,y2:m.t+ih,stroke:cssVar('axis'),'stroke-width':1,visibility:'hidden'},svg);
 const dots=cfg.series.map(s=>el('circle',{r:4,fill:cssVar(s.key),stroke:cssVar('surface'),'stroke-width':2,visibility:'hidden'},svg));
 const hit=el('rect',{x:m.l,y:m.t,width:iw,height:ih,fill:'transparent',tabindex:0},svg);
 function show(i){const xi=x(i);cross.setAttribute('x1',xi);cross.setAttribute('x2',xi);cross.setAttribute('visibility','visible');
   tip.textContent="";const dd=document.createElement('div');dd.className='dd';dd.textContent=fmtD(cfg.dates[i]);tip.appendChild(dd);
   cfg.series.forEach((s,j)=>{const v=s.v[i];const ok=Number.isFinite(v);dots[j].setAttribute('visibility',ok?'visible':'hidden');if(ok){dots[j].setAttribute('cx',xi);dots[j].setAttribute('cy',y(v));}
     const r=document.createElement('div');r.className='r';const ik=document.createElement('i');ik.style.background='var(--'+s.key+')';const b=document.createElement('b');
     b.textContent=ok?((v>0?"+":"")+v.toFixed(cfg.unit==='%'?2:1)+(cfg.unit==='%'?'%':'bp')):'–';const sp=document.createElement('span');sp.textContent=s.name;r.append(ik,b,sp);tip.appendChild(r);});
   tip.style.display='block';const tw=tip.offsetWidth;let left=xi+12;if(left+tw>W)left=xi-12-tw;tip.style.left=Math.max(0,left)+'px';tip.style.top=(m.t+4)+'px';}
 function hide(){tip.style.display='none';cross.setAttribute('visibility','hidden');dots.forEach(d=>d.setAttribute('visibility','hidden'));}
 let cur=n-1;
 hit.addEventListener('pointermove',ev=>{const r=svg.getBoundingClientRect();const px=ev.clientX-r.left;cur=Math.round(Math.min(1,Math.max(0,(px-m.l)/iw))*(n-1));show(cur);});
 hit.addEventListener('pointerleave',hide);hit.addEventListener('focus',()=>show(cur));hit.addEventListener('blur',hide);
 hit.addEventListener('keydown',ev=>{if(ev.key==='ArrowLeft'){cur=Math.max(0,cur-1);show(cur);}if(ev.key==='ArrowRight'){cur=Math.min(n-1,cur+1);show(cur);}});
}
function drawAll(){if(DATA.hist){legend('hist',DATA.hist);legend('hgap',DATA.hgap);lineChart('chHist',DATA.hist);lineChart('chHGap',DATA.hgap);}legend('alpha',DATA.alpha);legend('gap',DATA.gap);legend('tr',DATA.tr);lineChart('chAlpha',DATA.alpha);lineChart('chGap',DATA.gap);lineChart('chTr',DATA.tr);}
drawAll();let rt;window.addEventListener('resize',()=>{clearTimeout(rt);rt=setTimeout(drawAll,120);});
window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change',drawAll);
</script></body></html>"""


if __name__ == "__main__":
    main()
