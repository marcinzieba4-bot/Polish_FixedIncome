"""Build a BondSpot retrospective from audited, dated source files."""
from __future__ import annotations

import argparse
from datetime import date, timedelta
from functools import lru_cache
from html import escape
import json
from pathlib import Path
import re
from statistics import median

from analytics import Bond, ROOT, add_bdays, irs_curve
from build_archive import dmy, fmt
import narrative
from retrospective_carry import calculate_carry
from retrospective_floaters import observed_floaters, polstr_quotes, price_floaters
from retrospective_ideas import commentary_section, ideas_section, trade_ideas
from retrospective_quasi import quasi_rows, quasi_term_lookup
from retrospective_risk import auction_cycle, inflation_linkers, portfolio_risk, same_bond_move
from retrospective_sections import (
    auction_cycle_section, carry_section, floater_section, index_details, link, linker_section,
    polstr_section, quasi_section, relative_value_section, table,
)


TENORS = (2, 5, 10)
INDEX_NAMES = ("GPWB-B1Y3Y", "GPWB-B1Y4Y", "TBSP.Index")


def read(path):
    return json.loads(path.read_text())


@lru_cache(maxsize=32)
def fixing(source, day):
    data = read(source / "bondspot" / f"bondspot_{day.replace('-', '')}.json")
    if data["date"] != day or not data["fixing"]:
        raise ValueError(f"{day}: missing or misdated BondSpot fixing")
    if data["quotes_date"] != day and (data["quotes"] or data["repo"]):
        raise ValueError(f"{day}: mismatched session summary")
    return data


def fixed_lines(data, terms, previous):
    settle = add_bdays(date.fromisoformat(data["date"]), 2)
    old = {r["isin"]: r["fix_yld"] for r in previous["fixing"] if r["fix_yld"] is not None}
    lines = []
    for row in data["fixing"]:
        static = terms.get(row["isin"])
        if not static or static["first_sale"] > data["date"] or row["fix_yld"] is None:
            continue
        maturity = date.fromisoformat(static["maturity"])
        if maturity <= settle:
            continue
        b = Bond(row["ticker"], row["isin"], static["coupon"], maturity)
        y = row["fix_yld"]
        risk = b.risk(y / 100, settle)
        dirty = row["fix_price"] + b.accrued(settle) if row["fix_price"] is not None else risk["dirty"]
        lines.append(dict(row, coupon=b.coupon, maturity=maturity.isoformat(), ttm=b.ttm(settle),
                          dirty=dirty, md=risk["mod"], dv01=dirty * risk["mod"] / 10000,
                          change_bp=(y - old[b.isin]) * 100 if b.isin in old else None))
    return sorted(lines, key=lambda row: (row["maturity"], row["ticker"]))


def benchmarks(lines):
    eligible = [b for b in lines if b["ttm"] > 0.9]
    return {str(t): min(eligible, key=lambda b: (abs(b["ttm"] - t), b["maturity"], b["ticker"])) for t in TENORS}


def index_durations(portfolios, bonds, cutoff, info):
    # Latest version known by the information cutoff: an unpublished rebalance must not change the report.
    portfolio = max((p for p in portfolios if p["effective"] <= cutoff and p["published"] <= info),
                    key=lambda p: p["effective"], default=None)
    if not portfolio:
        return None, {}
    fixes = {b["isin"]: b for b in bonds}
    result = {}
    for name in INDEX_NAMES:
        basket = portfolio["indices"][name]
        missing = [portfolio["tickers"][isin] for isin in basket if isin not in fixes]
        if missing:
            result[name] = dict(missing=missing)
            continue
        weights = {isin: units * fixes[isin]["dirty"] for isin, units in basket.items()}
        total = sum(weights.values())
        result[name] = {
            "count": len(basket),
            "duration": sum(fixes[isin]["md"] * mv for isin, mv in weights.items()) / total,
            "yield": sum(fixes[isin]["fix_yld"] * mv for isin, mv in weights.items()) / total,
        }
    return portfolio, result


def rate_comparison(rate, bonds):
    swap = irs_curve({"irs": {"pillars": rate["irs"]}, "money_market": {"wibor_6m": rate["wibor"]["6M"]}})
    marks = benchmarks(bonds)
    return {k: (b["ticker"], b["fix_yld"], float(swap(b["ttm"])),
                float((b["fix_yld"] - swap(b["ttm"])) * 100)) for k, b in marks.items()}


def fixed_swap_spreads(rate, bonds):
    swap = irs_curve({"irs": {"pillars": rate["irs"]}, "money_market": {"wibor_6m": rate["wibor"]["6M"]}})
    last_tenor = max(map(float, rate["irs"]))
    result = []
    for bond in bonds:
        if .5 <= bond["ttm"] <= last_tenor:
            sw = swap(bond["ttm"])
            result.append({"ticker": bond["ticker"], "ttm": bond["ttm"], "yield": bond["fix_yld"],
                           "irs": sw, "spread": (bond["fix_yld"] - sw) * 100})
    return result


def curve(lines, fitted=None):
    x_max = max(r["ttm"] for r in lines)
    low = min(r["fix_yld"] for r in lines) - .1
    high = max(r["fix_yld"] for r in lines) + .1

    def x(years):
        return 56 + years / x_max * 718

    def y(rate):
        return 20 + (high - rate) / (high - low) * 211

    ticks = []
    for rate in range(int(low) + 1, int(high) + 1):
        at = y(rate)
        ticks.append(f'<path d="M56 {at:.1f}H774" stroke="var(--grid)"/><text x="48" y="{at + 4:.1f}" text-anchor="end">{rate}%</text>')
    for years in range(0, int(x_max) + 1, 2):
        at = x(years)
        ticks.append(f'<path d="M{at:.1f} 20V231" stroke="var(--grid)"/><text x="{at:.1f}" y="253" text-anchor="middle">{years}Y</text>')
    points = "".join(
        f'<circle cx="{x(r["ttm"]):.1f}" cy="{y(r["fix_yld"]):.1f}" r="4"><title>{escape(r["ticker"])} · {r["fix_yld"]:.2f}%</title></circle>'
        for r in lines
    )
    guide = ""
    if fitted:
        grid = [x_max * i / 80 for i in range(1, 81) if x_max * i / 80 >= min(r["ttm"] for r in lines)]
        fitted_points = " ".join(f"{x(t):.1f},{y(fitted.par_yield(t)):.1f}" for t in grid)
        guide = f'<polyline points="{fitted_points}" fill="none" stroke="var(--s2)"><title>Fitted par yield curve</title></polyline>'
    return (f'<svg viewBox="0 0 800 260" role="img" aria-label="Fixed-rate bond yields by time to maturity">'
            f'<g fill="currentColor" font-size="12">{"".join(ticks)}</g>{guide}<g fill="var(--s1)">{points}</g></svg>')


def report_page(template, r, current, previous, bonds, known, fx, auctions, planned, portfolio, indices,
                rate, spreads, ust, nbp, sources, analytics, commentary=None, ideas=()):
    report, cutoff, info = r
    morning = current.get("fixing_kind") == "first"
    previous_morning = previous.get("fixing_kind") == "first"
    market_label = "Morning fixing 09:30" if morning else "Market close"
    previous_label = "Previous BondSpot morning fixing at 09:30" if previous_morning else "Previous BondSpot second fixing"
    bm = benchmarks(bonds)
    slope = (bm["10"]["fix_yld"] - bm["2"]["fix_yld"]) * 100
    changes = [b["change_bp"] for b in bonds if b["change_bp"] is not None]
    move = median(changes) if changes else None
    recent = [item for item in known if item["published"] >= (date.fromisoformat(report) - timedelta(days=14)).isoformat()]
    spotlight = sorted((b for b in bonds if b["change_bp"] is not None),
                       key=lambda b: (-abs(b["change_bp"]), b["ticker"]))[:3]
    events = table(["Source published", "Release", "Details"], (
        (dmy(item["published"]), link(item["source"], item["title"]),
         (f'{dmy(item["occurred"])} · ' if "occurred" in item else "") + escape(item["detail"]))
        for item in reversed(recent)
    )) if recent else "<p>No verified releases in the preceding 14 calendar days.</p>"
    inflation_rows = table(["CPI month", "Release stage", "Year-on-year %", "Month-on-month %", "Source published"], (
        (date.fromisoformat(x["observation_month"] + "-01").strftime("%B %Y"), escape(x["stage"]),
         fmt(x["yoy_pct"], "{:.1f}"), fmt(x["mom_pct"], "{:.1f}"), link(x["source"], dmy(x["published"])))
        for x in analytics["cpi"]
    ))
    quotes = table(["Bond", "ISIN", "Maturity", "Coupon %", "Fixing price", "Yield %",
                    "Change bp", "Mod. duration", "DV01 / PLN 100"], (
        (escape(b["ticker"]), escape(b["isin"]), dmy(b["maturity"]), fmt(b["coupon"]), fmt(b["fix_price"]),
         fmt(b["fix_yld"]), fmt(b["change_bp"], "{:+.0f}"), fmt(b["md"]), fmt(b["dv01"], "{:.4f}"))
        for b in bonds
    ))
    repos = table(["Bond or basket", "Term", "Mean %", "Nominal PLN m"], (
        (escape(row["name"]), escape(row["term"]), fmt(row["avg"]), fmt(row["nominal_mln"]))
        for row in current["repo"] if row["avg"] is not None
    )) if any(row["avg"] is not None for row in current["repo"]) else "<p>No repo print in the dated session summary.</p>"
    auction_rows = table(["Published", "Auction", "Result"], (
        (dmy(a["published"]), link(a["source"], a["title"]), escape(a["detail"])) for a in reversed(auctions)
    )) if auctions else "<p>No verified auction results in the preceding 30 calendar days.</p>"
    planned_rows = table(["Auction date", "Published", "Scheduled auction"], (
        (dmy(a["date"]), dmy(a["published"]), link(a["source"], a["title"]) + " · " + escape(a["detail"]))
        for a in planned
    )) if planned else "<p>No auction in the next 30 days from the monthly plans available by the cutoff.</p>"
    index_rows = table(["Index", "Bonds", "Yield %", "Mod. duration", "DV01 / PLN 1m"], (
        (name, row["count"], fmt(row["yield"]), fmt(row["duration"]), fmt(row["duration"] * 100))
        if "duration" in row else (name, "Missing fixing: " + escape(", ".join(row["missing"])), "—", "—", "—")
        for name, row in indices.items()
    )) if portfolio else "<p>The applicable portfolio's source version was unavailable by the information cutoff.</p>"
    if rate:
        rates_heading = (f'<p>Quote date <b>{dmy(rate["asof"])}</b> · Bulletin published {dmy(rate["published"])}'
                         f' · WIBOR 3M {rate["wibor_3m"]:.2f}% · 9×12 FRA {rate["fra_9x12"]:.2f}%</p>')
        fra_gap = (rate["fra_9x12"] - rate["wibor_3m"]) * 100
        rates_heading += f"<p>The 9×12 FRA was {fra_gap:+.0f} bp versus spot three-month WIBOR.</p>"
        spread_rows = table(["Tenor", "Bond", "Bond yield %", "Interpolated PLN IRS %", "Yield minus IRS bp"], (
            (f"{k}Y", escape(ticker), fmt(y), fmt(swap), fmt(spread, "{:+.0f}"))
            for k, (ticker, y, swap, spread) in spreads.items()
        ))
        rate_html = (rates_heading + spread_rows
                     + "<p>Bond yields and swaps use the same dated market observation. Yield minus IRS is an indicative spread.</p>")
    else:
        rate_html = "<p>No eligible dated PLN swap bulletin in the preceding 14 calendar days.</p>"
    if rate:
        core_rows = [(ccy, *(fmt(rate[field][str(t)]) for t in TENORS))
                     for ccy, field in (("PLN", "irs"), ("EUR", "eur_irs"), ("USD", "usd_irs"))]
        core_html = (f'<p>Interbank swap bids dated {dmy(rate["asof"])}. '
                     f'{link(rate["source"], "Bulletin published " + dmy(rate["published"]))}.</p>'
                     + table(["Currency", "2Y %", "5Y %", "10Y %"], core_rows))
    else:
        core_html = "<p>No eligible published swap bulletin for these markets in the preceding 14 calendar days.</p>"
    if ust:
        core_html += (
            f'<h3>U.S. Treasury par yields</h3><p>Observation {dmy(ust["date"])} · '
            f'{link(ust["source"], "First archived vintage " + dmy(ust["published"]))}.</p>'
            + table(["2Y %", "5Y %", "10Y %"], [tuple(fmt(ust["values"][str(t)]) for t in TENORS)])
        )
    audit = [
        ("Trading-session calendar", report, sources["calendar"], "Report sessions and previous fixing date"),
        ("BondSpot morning fixing at 09:30" if morning else "BondSpot second fixing", cutoff, current["fixing_url"],
         "Only the dated first fixing is available" if morning else "Dated closing yields and prices"),
        (previous_label, previous["date"], previous["fixing_url"], "Same-ISIN changes"),
        ("MoF wholesale bond terms", cutoff, sources["terms"], "Original coupon and maturity, gated by first sale and dated fixing"),
        ("BIS / NBP policy-rate archive", nbp["date"], sources["policy"], "Latest effective reference rate by the market close"),
    ]
    if current["session_url"]:
        audit.append(("BondSpot session summary", cutoff, current["session_url"], "Dated repo observations"))
    if portfolio:
        audit.append(("GPW Benchmark portfolio PDF", portfolio["published"], portfolio["source"],
                      f'Effective after the {dmy(portfolio["effective"])} fixing'))
    if rate:
        audit.append(("Santander Codziennik market table", rate["published"], rate["source"],
                      f'PLN market observations dated {dmy(rate["asof"])}. Matched to the BondSpot fixing on that date.'))
        if rate["asof"] != cutoff:
            audit.append(("BondSpot fixing matched to swaps", rate["asof"], sources["rates_fixing"],
                          "Same-date bond yields for the indicative spreads"))
    audit += [(ccy + "/PLN", entry["published"], entry["source"], f'NBP table {entry["table"]}')
              for ccy, entry in sorted(fx.items())]
    if ust:
        audit.append(("U.S. Treasury par yields", ust["date"], ust["source"],
                      f'ALFRED first vintage {dmy(ust["published"])} plus a calendar day for Warsaw eligibility'))
    carry = analytics["carry"]
    if carry["funding"]:
        funding = carry["funding"]
        audit.append(("Carry financing assumption", funding["published"], funding["source"],
                      f'{funding["label"]} dated {dmy(funding["asof"])}. Applied as a constant scenario rate.'))
    price_marks = analytics.get("floater_marks", [])
    for (published, url), tickers in coupon_sources(analytics["floaters"] + price_marks).items():
        audit.append(("WZ coupon evidence", published, url, ", ".join(sorted(tickers))))
    if nz := analytics.get("polstr"):
        terms = nz["terms"]
        audit.append(("POLSTR floater issue letter", terms["published"], terms["source"], terms["ticker"]))
        if nz["quote"]:
            audit.append(("POLSTR floater session quote", nz["asof"], nz["quote_source"], "BondSpot session best prices"))
        if benchmark := nz["benchmark"]:
            audit.append(("Published POLSTR", benchmark["published"], benchmark["source"],
                          f'Benchmark observation {dmy(benchmark["asof"])}'))
    for row in analytics["linkers"]:
        spec = row["terms"]
        audit.append((row["ticker"] + " issue letter", spec["published"], spec["source"], "Real coupon and record date"))
        audit.append((row["ticker"] + " price", row["asof"], row["price_source"], row["quote_type"]))
    if analytics["quasi_audit"]:
        bulletin = analytics["quasi_audit"]
        audit.append(("Catalyst daily trade bulletin", bulletin["published"], bulletin["source"],
                      f'Actual electronic trades on {dmy(bulletin["asof"])}'))
        for row in analytics["quasi"]:
            if row["terms_source"]:
                audit.append((row["ticker"] + " issue terms", row["terms_published"], row["terms_source"],
                              "Known terms matched to the dated Catalyst marks"))
    audit += (commentary or {}).get("audit", [])
    audit_html = table(["Input", "Date", "Provenance"], (
        (link(url, label), dmy(day), escape(note)) for label, day, url, note in audit
    ))
    marks = " · ".join(f"{k}Y {escape(b['ticker'])} <b>{b['fix_yld']:.2f}%</b>" for k, b in bm.items())
    movements = " · ".join(f"{escape(b['ticker'])} {b['change_bp']:+.0f} bp" for b in spotlight) or "—"
    morning_note = ("<p>The archive contains only the 09:30 fixing for this session. Curve and carry estimates use "
                    "those indicative prices.</p>" if morning else "")
    if previous_morning:
        morning_note += f'<p>Yield changes use the {dmy(previous["date"])} morning fixing at 09:30 as the comparison.</p>'
    fx_text = " · ".join(f"{ccy}/PLN <b>{entry['mid']:.4f}</b> ({dmy(entry['published'])})"
                         for ccy, entry in sorted(fx.items())) or "No verified observation."
    body = f"""<header><div>
<h1>Polish fixed income desk — {dmy(report)}</h1>
<p class="lede">{market_label} {dmy(cutoff)} · Information cutoff {dmy(info)}, Warsaw time</p></div>
<button class="btn" id="themeBtn" type="button">Dark mode</button></header>
{commentary_section(commentary, info)}{ideas_section(ideas, info)}<section class="card"><h2>Polish government bond curve</h2>
<p>{marks}</p><p>2s10s <b>{slope:+.0f} bp</b> · Median same-bond yield move <b>{fmt(move, '{:+.0f}')} bp</b></p>
<p>Largest matched moves since the previous fixing · {movements}</p>
{morning_note}{curve(bonds, carry["curve"])}
<p>Dots show observed yields and the line shows the fitted par curve.</p>
<p>Each benchmark is the eligible fixed-rate line nearest its stated maturity. Changes compare the same ISIN across sessions.</p></section>
<section class="card"><h2>PLN swaps and forward rates</h2>{rate_html}</section>
<section class="card"><h2>Carry and roll</h2>{carry_section(carry, bonds)}</section>
<section class="card"><h2>Fixed-rate relative value</h2>{relative_value_section(carry, bonds, rate, analytics["fixed_spreads"])}</section>
<section class="card"><h2>WIBOR floaters</h2>{floater_section(analytics["floaters"], rate, sources["rates_fixing"] or current["fixing_url"], price_marks)}</section>
{polstr_section(analytics.get("polstr"))}<section class="card"><h2>Inflation-linked government bonds</h2>{linker_section(analytics["linkers"])}</section>
<section class="card"><h2>Quasi-sovereigns</h2>{quasi_section(analytics["quasi"], analytics["quasi_audit"])}</section>
<section class="card"><h2>Policy and market releases</h2>
<p>NBP reference rate at the market close <b>{nbp["rate"]:.2f}%</b> · Effective {dmy(nbp["date"])}</p>
<p>NBP official reference exchange rates · {fx_text}</p>
<h3>Polish consumer prices</h3>{inflation_rows}<h3>Recent releases</h3>{events}</section>
<section class="card"><h2>Core markets</h2>{core_html}</section>
<section class="card"><h2>Index duration</h2>
<p>Calculated from announced GPW Benchmark constituents and {"dated 09:30" if morning else "previous-close"} dirty market values.</p>{index_rows}
{index_details(analytics["index_risk"])}</section>
<section class="card"><h2>Government bond auctions</h2>
<h3>Published results</h3>{auction_rows}<h3>Upcoming supply</h3>{planned_rows}
<h3>Auction-window history</h3>{auction_cycle_section(analytics["auction_cycle"])}</section>
<section class="card"><h2>BondSpot repo trades</h2>{repos}
<p>Repo rates describe the reported trades. They vary by collateral and tenor.</p></section>
<section class="card"><h2>Fixed-rate government bond fixings</h2>{quotes}</section>
<section class="card"><h2>Point-in-time audit</h2>{audit_html}
<p>Modified duration and DV01 use Act/Act ICMA cash flows and T+2 settlement. Carry uses the market cutoff and floaters use the eligible matched trade date shown above.</p>
<p>Historical analysis. Not investment advice.</p></section>"""
    html = template.replace("<title>Polish FI Desk</title>", f"<title>Polish FI Desk {report}</title>")
    html = html.replace("<!--BODY-->", body).replace("/*DATA*/", '{"bonds":[]}')
    return html, {"report": report, "cutoff": cutoff, "info": info, "morning": morning,
                  "y": {k: [b["ticker"], b["fix_yld"], None] for k, b in bm.items()},
                  "slope": slope, "move": move, "md": {k: r.get("duration") for k, r in indices.items()},
                  "nbp": nbp["rate"],
                  "rates_asof": rate["asof"] if rate else None, "rates_published": rate["published"] if rate else None,
                  "spreads": {k: row[3] for k, row in spreads.items()}}


def coupon_sources(floaters):
    grouped = {}
    for row in floaters:
        current = row.get("coupon_evidence") or [{"published": row["coupon_published"], "source_url": row["coupon_source"]}]
        evidence = [(p["published"], p["source_url"]) for p in current]
        for p in row["announced_future_coupons"]:
            support = p.get("wibor_evidence") or [{"published": p["notice_published"], "source_url": p["source_url"]}]
            evidence.extend((item["published"], item["source_url"]) for item in support)
        for key in evidence:
            grouped.setdefault(key, set()).add(row["ticker"])
    return grouped


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, default=2023)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--month", choices=[f"{n:02}" for n in range(1, 13)])
    parser.add_argument("--output", type=Path, default=ROOT / "data/snapshots")
    args = parser.parse_args()
    year = str(args.year)
    inputs = ROOT / "data/snapshots/_inputs"
    source = args.source if args.source is not None else inputs / year
    calendar = read(source / "sessions.json")
    cutoffs = calendar["report_market_cutoffs"]
    dates = sorted({d for month in calendar["months"].values() for d in month["sessions"]})
    prior = dict(zip(dates[1:], dates))
    terms_data = read(source / "bonds.json")
    terms = {row["isin"]: row for row in terms_data["bonds"]}
    events = sorted((item for path in source.glob("events-*.json") for item in read(path)), key=lambda a: a["published"])
    auctions = sorted(read(source / "auctions.json"), key=lambda a: a["published"])
    plans = read(source / "auction_plans.json")["monthly_plans"]
    portfolios = read(source / "portfolios.json")
    rates = read(source / "rates.json")
    ust_vintages = read(source / "ust_vintage.json")
    policy = read(source / "policy.json")
    fx = read(source / "fx.json")
    wz = read(source / "wz_periods.json")["floaters"]
    polstr_file = source / "polstr.json"
    polstr = read(polstr_file) if polstr_file.is_file() else None
    linkers = read(source / "linkers.json")["bonds"]
    cpi = sorted(read(source / "cpi_vintages.json"), key=lambda row: row["published"])
    catalyst = read(source / "catalyst_quasi.json")
    prior_quasi = read(inputs / "2023/catalyst_quasi_terms.json") if args.year > 2023 else []
    quasi_terms = quasi_term_lookup(read(inputs / "2022-master/quasi_master.json"),
                                    prior_quasi + read(source / "catalyst_quasi_terms.json"))
    polstr_records = [polstr["terms"], *polstr["observations"]] if polstr else []
    # dated commentary and trade ideas, for years with a narrative folder
    narrative_inputs = narrative.load(source / "narrative") if (source / "narrative").is_dir() else None
    for item in [*events, *auctions, *plans, *portfolios, *rates, *ust_vintages, *linkers, *cpi, *polstr_records,
                 *(v for values in fx.values() for v in values)]:
        published = date.fromisoformat(item["published"])
        if not item["source"].startswith("https://"):
            raise ValueError("Source URLs must use HTTPS")
        bulletin = re.search(r"/regulation_file_server/time(\d{8})\d{6}/", item["source"])
        if bulletin and bulletin[1] > published.strftime("%Y%m%d"):
            raise ValueError(f"{item['source']}: linked bulletin is newer than its stated publication date")

    template = (ROOT / "src/template.html").read_text()
    report_dates = [r for r in sorted(cutoffs) if not args.month or r[5:7] == args.month]
    moves = {}
    session_iterator = iter(dates[1:])
    next_session = next(session_iterator, None)
    for report in report_dates:
        cutoff = cutoffs[report]
        info = (date.fromisoformat(report) - timedelta(days=1)).isoformat()
        if not report.startswith(year + "-") or prior[report] != cutoff or not cutoff <= info < report:
            raise ValueError(f"{report}: inconsistent cutoff {cutoff}")
        current = fixing(source, cutoff)
        previous = fixing(source, prior[cutoff])
        while next_session is not None and next_session <= cutoff:
            newer = fixing(source, next_session)
            older = fixing(source, prior[next_session])
            if all(x.get("fixing_kind") != "first" for x in (newer, older)):
                moves[next_session] = same_bond_move(next_session, newer, older, terms)
            next_session = next(session_iterator, None)
        bonds = fixed_lines(current, terms, previous)
        if len(bonds) < 10:
            raise ValueError(f"{cutoff}: too few verified fixed-rate lines ({len(bonds)})")
        days30 = (date.fromisoformat(report) - timedelta(days=30)).isoformat()
        known_auctions = [a for a in auctions if days30 <= a["published"] <= info]
        next30 = (date.fromisoformat(report) + timedelta(days=30)).isoformat()
        planned = [a for a in plans if a["published"] <= info and report <= a["date"] <= next30]
        portfolio, indices = index_durations(portfolios, bonds, cutoff, info)
        days14 = (date.fromisoformat(report) - timedelta(days=14)).isoformat()
        eligible_rates = sorted(
            (x for x in rates if days14 <= x["asof"] <= cutoff and x["asof"] < x["published"] <= info
             and x["asof"] in prior and fixing(source, x["asof"]).get("fixing_kind") != "first"),
            key=lambda x: (x["asof"], -date.fromisoformat(x["published"]).toordinal()), reverse=True,
        )
        rate = next(iter(eligible_rates), None)
        funding_rate = next((x for x in eligible_rates if x["wibor"].get("T/N") is not None), None)
        rate_fixing = fixing(source, rate["asof"]) if rate else None
        matched_bonds = fixed_lines(rate_fixing, terms, {"fixing": []}) if rate else []
        spreads = rate_comparison(rate, matched_bonds) if rate else {}
        carry = calculate_carry(bonds, current, funding_rate, report_date=report, cutoff=cutoff)
        support = [b["ttm"] for b in bonds if b["isin"] in carry["bonds"]]
        close_curve = carry["curve"] if current.get("fixing_kind") != "first" else None
        quasi, quasi_audit = quasi_rows(catalyst, quasi_terms, cutoff, info, polgb_curve=close_curve,
                                       curve_range=(min(support), max(support)) if support else None)
        known_cpi = {row["observation_month"]: row for row in cpi if row["published"] <= info}
        analytics = {
            "carry": carry,
            "floaters": price_floaters(rate, rate_fixing, wz, matched_bonds, info) if rate else [],
            "linkers": inflation_linkers(linkers, current, carry["curve"], bonds, cutoff, info),
            "quasi": quasi,
            "quasi_audit": quasi_audit,
            "cpi": [known_cpi[m] for m in sorted(known_cpi, reverse=True)[:3]],
            "fixed_spreads": fixed_swap_spreads(rate, matched_bonds) if rate else [],
            "index_risk": portfolio_risk(portfolio, indices, bonds, cutoff, carry),
            "auction_cycle": auction_cycle(auctions, dates, moves, cutoff, info),
        }
        if polstr:
            analytics["polstr"] = polstr_quotes(polstr, current, info)
        if not rate:
            analytics["floater_marks"] = observed_floaters(current, wz, info)
        # A vintage date in the U.S. can extend into the next calendar date in Warsaw.
        ust = max((x for x in ust_vintages if days14 <= x["date"] <= cutoff and x["published"] < info),
                  key=lambda x: x["date"], default=None)
        nbp = max((x for x in policy["rates"] if x["date"] <= cutoff), key=lambda x: x["date"])
        latest_fx = {}
        for ccy, entries in fx.items():
            eligible = [v for v in entries if v["published"] <= cutoff]
            if eligible:
                latest_fx[ccy] = max(eligible, key=lambda v: v["published"])
        commentary, ideas = None, []
        if narrative_inputs:
            commentary = narrative.compose(narrative_inputs, report, cutoff, info, rate=rate, nbp_rate=nbp["rate"])
            ideas = trade_ideas(analytics, bonds, rate, commentary)
        page, summary = report_page(template, (report, cutoff, info), current, previous, bonds,
                                    [x for x in events if x["published"] <= info], latest_fx, known_auctions,
                                    planned, portfolio, indices, rate, spreads, ust, nbp,
                                    {"calendar": calendar["months"][report[:7]]["calendar_url"],
                                     "terms": terms_data["source_url"],
                                    "policy": policy["source"],
                                     "rates_fixing": rate_fixing["fixing_url"] if rate else None}, analytics,
                                    commentary, ideas)
        target = args.output / report / "dist"
        target.mkdir(parents=True, exist_ok=True)
        (target / "index.html").write_text(page, encoding="utf-8")
        (target / "archive_row.json").write_text(json.dumps(summary, allow_nan=False) + "\n", encoding="utf-8")
        audit_model = analytics | {"carry": {k: v for k, v in carry.items() if k != "curve"}}
        if narrative_inputs:
            audit_model |= {"ideas": ideas, "commentary_ids": commentary["ids"]}
        (target / "model_audit.json").write_text(json.dumps(audit_model, allow_nan=False) + "\n", encoding="utf-8")
    print(f"Built {len(report_dates)} point-in-time reports")


if __name__ == "__main__":
    main()
