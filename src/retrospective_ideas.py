"""Desk commentary and rule-based trade ideas for the 2023-2025 retrospective reports.

The ideas follow the rules of the 2021-2022 reports (src/build_report.py): best 12-month carry per year of duration, the
widest same-duration Z-spread gap, the widest long bond-swap spread, the floater with the best discount margin per year
of spread duration, the linker breakeven and the negative-carry screen of bonds under a year. They use only the numbers
already on the page; their risk lines quote the dated commentary.
"""
from __future__ import annotations

from html import escape
from itertools import combinations

from narrative import dm, dmy
from retrospective_sections import link, table

LABELS = {"go": ("go", "Play"), "wait": ("wait", "Play on entry"), "avoid": ("avoid", "Avoid")}


def trade_ideas(analytics, bonds, rate, commentary):
    """Ideas as dicts: status, idea, type, instruments, text, risk."""
    carry = analytics["carry"]
    funding = carry["funding"]
    fund = funding["rate"] if funding else None
    by_isin = {b["isin"]: b for b in bonds}
    risk_text = commentary.get("risk_text", "check the next MPC.")
    out = []

    # carry per year of duration, bonds with at least 1.5 years left
    ranked = [(by_isin[i], row["horizons"][12]) for i, row in carry["bonds"].items()
              if by_isin[i]["ttm"] >= 1.5 and row["horizons"][12].get("net") is not None and not row["horizons"][12].get("matures")]
    if ranked and fund is not None:
        leaders = sorted(ranked, key=lambda pair: pair[1]["net"] / pair[0]["md"], reverse=True)[:3]
        best, h = leaders[0]
        names = ", ".join(b["ticker"] for b, _ in leaders)
        per_dur = h["net"] / best["md"] * 100
        if h["net"] > .25:
            status, title = "go", f"Carry: own the best carry-per-risk lines ({names})"
        elif h["net"] > -.25:
            status, title = "wait", f"Carry: roughly flat over repo; best per unit of risk {names}"
        else:
            status, title = "avoid", f"Funded carry: negative across the curve (least negative per unit of risk: {names})"
        if rate and rate.get("fra_9x12") is not None:
            path = f"the FRA path (9x12 {rate['fra_9x12']:.2f}% vs WIBOR 3M {rate['wibor_3m']:.2f}%, {dm(rate['asof'])}) realises or the NBP path changes"
        else:
            path = "the NBP path changes"
        out.append(dict(status=status, idea=title, type="carry", instruments=[b["ticker"] for b, _ in leaders],
                        text=(f"{best['ticker']}: {h['total']:.2f}% over 12M on an unchanged curve, {h['net']:+.2f}% over repo "
                              f"({fund:.2f}%), {per_dur:+.0f}bp per duration year, breakeven {h['breakeven_bp']:+.0f}bp."),
                        risk=f"Risk: {path}; {risk_text}"))

    # same-duration relative value: the widest Z-spread gap within 0.35 years of modified duration
    residuals = [(by_isin[i], row["zspread_bp"]) for i, row in carry["bonds"].items()
                 if row.get("zspread_bp") is not None and by_isin[i]["ttm"] >= 1.5]
    pairs = [((a, za), (b, zb)) if za >= zb else ((b, zb), (a, za))
             for (a, za), (b, zb) in combinations(residuals, 2) if abs(a["md"] - b["md"]) <= .35]
    if pairs:
        (cheap, zc), (rich, zr) = max(pairs, key=lambda p: (p[0][1] - p[1][1], p[0][0]["ticker"], p[1][0]["ticker"]))
        gap = zc - zr
        out.append(dict(status="go" if gap >= 5 else "wait", idea=f"RV switch: sell {rich['ticker']}, buy {cheap['ticker']}",
                        type="rv_switch", instruments=[rich["ticker"], cheap["ticker"]],
                        text=(f"{(cheap['fix_yld'] - rich['fix_yld']) * 100:+.0f}bp of yield at similar duration "
                              f"({rich['md']:.2f} → {cheap['md']:.2f}); the Z-spread gap is {gap:.0f}bp."),
                        risk="Risk: residuals can persist (coupon and tax effects, index flows, auction supply of either line)."))

    # widest long bond-swap spread
    spreads = [x for x in analytics["fixed_spreads"] if x["ttm"] > 5]
    if rate and spreads and fund is not None:
        widest = max(spreads, key=lambda x: (x["spread"], x["ticker"]))
        running = widest["spread"] + (rate["wibor"]["6M"] - fund) * 100
        out.append(dict(status="wait", idea=f"Asset-swap long in the widest long bond ({widest['ticker']}, yield − IRS {widest['spread']:+.0f}bp)",
                        type="asw_long", instruments=[widest["ticker"]],
                        text=(f"Running carry ≈ bond–swap spread + (6M WIBOR {rate['wibor']['6M']:.2f}% − repo {fund:.2f}%) ≈ "
                              f"{running:+.0f}bp a year with little rate duration (swap quotes of {dm(rate['asof'])})."),
                        risk="Risk: fiscal or supply news widens bond–swap spreads. " + commentary.get("fiscal_risk_text", "")))

    # floater: best discount margin per year of spread duration
    floaters = [x for x in analytics["floaters"] if x["ttm"] > .9 and x.get("dm_bp") is not None and x.get("spread_dur")]
    if floaters:
        wz = max(floaters, key=lambda x: (x["dm_bp"] / x["spread_dur"], x["ticker"]))
        vs = wz.get("vs_fixed_bp")
        out.append(dict(status="go" if vs is not None and vs > 0 else "wait", idea=f"No-duration spread: {wz['ticker']}",
                        type="floater", instruments=[wz["ticker"]],
                        text=(f"DM {wz['dm_bp']:+.0f}bp over WIBOR, {wz['dm_bp'] / wz['spread_dur']:+.0f}bp per spread-duration year"
                              + (f", {vs:+.0f}bp vs the same-maturity fixed bond–swap spread" if vs is not None else "")
                              + f" (prices of {dm(wz['asof'])})."),
                        risk=f"Risk: spread widening hits floaters too (spread duration ~{wz['spread_dur']:.1f})."))

    # linker breakeven, when a nominal neighbour gives one
    linkers = [x for x in analytics["linkers"] if x.get("breakeven") is not None]
    if linkers:
        lk = linkers[0]
        cpi = commentary.get("cpi")
        latest = f" Latest CPI {cpi['v']:.1f}% y/y ({cpi['period']})." if cpi else ""
        out.append(dict(status="wait", idea=f"Linker vs nominal: {lk['ticker']}", type="linker", instruments=[lk["ticker"]],
                        text=(f"Real yield {lk['real_yield']:.2f}%, nominal neighbour {lk['nominal_yield']:.2f}%: breakeven inflation "
                              f"{lk['breakeven']:.2f}% to {dmy(lk['terms']['maturity'])}.{latest}"),
                        risk="Risk: inflation undershoots the breakeven; short maturity and wide bid/offer."))

    # negative-carry screen of bonds with less than a year left
    sub1 = [b for b in bonds if b["ttm"] < 1]
    if sub1 and fund is not None and max(b["fix_yld"] for b in sub1) < fund:
        lo, hi = min(b["fix_yld"] for b in sub1), max(b["fix_yld"] for b in sub1)
        out.append(dict(status="avoid", idea="Bonds with less than a year left", type="sub1y", instruments=[b["ticker"] for b in sub1],
                        text=f"Yields {lo:.2f}–{hi:.2f}% are below repo {fund:.2f}%: negative carry.",
                        risk="Hold deposits or lend in repo instead."))
    return out


def ideas_section(ideas, info):
    if not ideas:
        return ""
    cards = "".join(
        f'<div class="idea"><div class="hd"><b>{escape(x["idea"])}</b><span class="status {LABELS[x["status"]][0]}">'
        f'{LABELS[x["status"]][1]}</span></div><p>{escape(x["text"])}</p><p class="risk">{escape(x["risk"])}</p></div>'
        for x in ideas)
    return (f'<section class="card" id="ideas"><h2>What is worth playing <span class="tag">rule-based</span></h2>'
            f'<p class="lede">Generated by fixed rules from the numbers on this page: best 12-month carry per year of duration, '
            f'the widest same-duration Z-spread gap, the widest long bond–swap spread, the best floater margin per year of spread '
            f'duration, the linker breakeven and the negative-carry screen. Risks quote the commentary known on {dmy(info)}.</p>'
            f'<div class="ideas">{cards}</div></section>')


def paragraph(label, text):
    return f"<p><b>{label}.</b> {escape(text)}</p>" if text else ""


def commentary_section(c, info):
    """The dated commentary card, or an empty string when the year has no commentary inputs."""
    if not c:
        return ""
    cpi = c.get("cpi")
    lead = []
    if c.get("nbp_decided") is not None:
        lead.append(f"NBP reference rate decided <b>{c['nbp_decided']:.2f}%</b>")
    if cpi:
        core = f" · core {cpi['core']:.1f}% ({escape(cpi['core_period'])})" if cpi.get("core") is not None else ""
        lead.append(f"CPI <b>{cpi['v']:.1f}%</b> y/y ({escape(cpi['period'])}, GUS {dm(cpi['published'])}){core}")
    if c.get("next_mpc"):
        lead.append("MPC decision <b>today</b>" if c["next_mpc"] == c.get("report") else f"Next MPC decision <b>{dm(c['next_mpc'])}</b>")
    body = (f'<p>{" · ".join(lead)}</p>' if lead else "")
    body += "<h3>Policy and rate expectations</h3>" + (paragraph("Pricing and the MPC", c.get("pricing_text"))
                                                       or "<p>No dated MPC news in the preceding weeks.</p>")
    body += "<h3>Macro backdrop</h3>" + paragraph("Latest", c.get("backdrop_text")) + paragraph("Projections and growth", c.get("projection_text"))
    fiscal = (paragraph("Budget", c.get("fiscal_text")) + paragraph("Financing and ratings", c.get("fiscal_risk_text"))
              + paragraph("Supply", c.get("plan_text")) + paragraph("Timing", c.get("timing_text")))
    if fiscal:
        body += "<h3>Budget, financing and supply</h3>" + fiscal
    if c.get("central_banks"):
        rows = []
        for r in c["central_banks"]:
            real = f"{r['rate'] - r['cpi']['v']:+.1f}" if r.get("cpi") else "—"
            rows.append((escape(r["country"]), escape(r["bank"]), f"{escape(r['rate_disp'])}%", escape(r["last"]),
                         escape(r["next"]), f'<span class="status {r["tone"]}">{escape(r["stance"])}</span>',
                         f"{r['cpi']['v']:.1f} · {escape(r['cpi']['m'])}" if r.get("cpi") else "—", real, escape(r.get("pricing") or "—")))
        body += ("<h3>Central banks and core markets</h3>" + paragraph("Global", c.get("core_text"))
                 + table(["Country", "Central bank", "Rate", "Last decision", "Next decision", "Stance", "Latest CPI % y/y",
                          "Real rate", "Market pricing"], rows)
                 + "<p class='small'>Real rate = policy rate minus the latest CPI. Fed = midpoint of the target range. "
                   "Each row is the latest decision and CPI release published by the cutoff.</p>")
    if c.get("events"):
        body += "<h3>Calendar for the next two weeks</h3>" + table(["Date", "Type", "Event", "Note", "Known from"], (
            (dm(e["date"]), escape(e["type"]), link(e["source"], e["title"]) if e.get("source") else escape(e["title"]),
             escape(e["note"]), escape(e["source_date"])) for e in c["events"]))
    return (f'<section class="card" id="commentary"><h2>Desk commentary <span class="tag">as known on {dmy(info)}</span></h2>'
            f'<p class="lede">Composed from dated reports, each published by {dmy(info)} 23:59 Warsaw time; dates in brackets are '
            f'publication dates.</p>{body}</section>')
