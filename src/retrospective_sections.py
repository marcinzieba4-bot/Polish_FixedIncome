"""Rendering helpers for the quantitative sections of the 2023 series."""
from html import escape
from itertools import combinations

from build_archive import dmy, fmt


SIGNED = "{:+.1f}"


def link(url, label):
    return f'<a href="{escape(url, quote=True)}">{escape(label)}</a>'


def table(headings, rows):
    head = "".join(f"<th scope='col'>{h}</th>" for h in headings)
    body = "".join("<tr>" + "".join(f"<td>{v}</td>" for v in row) + "</tr>" for row in rows)
    return f"<div class='tablewrap'><table class='t'><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>"


def carry_section(carry, bonds):
    funding = carry["funding"]
    funding_note = (
        f'<p>Funding assumption <b>{funding["rate"]:.2f}%</b> · '
        f'{link(funding["source"], funding["label"])} · observation {dmy(funding["asof"])}. '
        'The model holds this short-term rate constant for each horizon.</p>'
        if funding else "<p>No eligible funding observation. Gross returns are shown and excess returns are blank.</p>"
    )
    if not carry["bonds"]:
        return funding_note + "<p>Modeled returns unavailable for this close because the curve could not be fitted.</p>"
    by_isin = {b["isin"]: b for b in bonds}
    ordered = [(by_isin[i], row) for i, row in carry["bonds"].items()]
    ranked = [(b, row["horizons"][12]["net"]) for b, row in ordered
              if b["ttm"] >= 1.5 and row["horizons"][12]["net"] is not None]
    leaders = sorted(ranked, key=lambda pair: pair[1] / pair[0]["md"], reverse=True)[:3]
    rankings = " · ".join(f'{escape(b["ticker"])} {net / b["md"]:+.2f}' for b, net in leaders)
    tables = []
    for h in (3, 12):
        rows = []
        for b, row in ordered:
            values = row["horizons"][h]
            rows.append((
                escape(b["ticker"]) + (" · matures" if values.get("matures") else ""), fmt(b["ttm"]),
                *(fmt(values[k]) for k in ("coupon", "pull", "roll", "total", "funding", "net")),
                fmt(values["breakeven_bp"], SIGNED),
            ))
        tables.append(f'<h3>{h}-month horizon</h3>' + table(
            ["Bond", "Years left", "Coupon %", "Pull-to-par %", "Roll %", "Gross %", "Funding cost %", "Excess %", "Breakeven bp"],
            rows,
        ))
    fit = carry["fit"]
    return (funding_note + f'<p>Settlement {dmy(carry["settlement"])} · '
            f'Curve fit uses {fit["count"]} bonds with {fit["rmse_bp"]:.1f} bp RMS error.</p>'
            '<p>Gross return combines coupon income, pull-to-par and roll on the fitted curve, with the bond’s '
            'spread held constant. Excess return subtracts the funding assumption. Maturing bonds are redeemed at '
            'par and cash is held without reinvestment. Breakeven is the approximate horizon yield move that erases excess return.</p>'
            + (f"<p><b>Highest 12-month excess return per year of modified duration.</b> {rankings}</p>" if rankings else "")
            + "".join(tables))


def relative_value_section(carry, bonds, rate, fixed_spreads):
    fixed = {b["isin"]: b for b in bonds}
    residuals = [(fixed[i], row["zspread_bp"]) for i, row in carry["bonds"].items()
                 if row.get("zspread_bp") is not None and fixed[i]["ttm"] >= 1.5]
    residuals.sort(key=lambda pair: pair[1], reverse=True)
    nearby = ((a, za, b, zb) for (a, za), (b, zb) in combinations(residuals, 2)
              if abs(a["md"] - b["md"]) <= .35)
    switch = max(nearby, key=lambda pair: pair[1] - pair[3], default=None)
    rows = ((
        escape(b["ticker"]), fmt(b["ttm"]), fmt(b["md"]), fmt(b["fix_yld"]), fmt(z, SIGNED)
    ) for b, z in residuals)
    text = (
        '<p>Positive residuals indicate higher discount spreads versus the fixed-rate government curve. '
        'The ranking excludes bonds with less than 1.5 years to maturity.</p>'
        + table(["Bond", "Years left", "Mod. duration", "Fixing yield %", "Z-spread bp"], rows)
        if residuals else "<p>Curve residuals are unavailable for this close.</p>"
    )
    if switch:
        rich, cheap = switch[2], switch[0]
        text += (f'<p><b>Closest-duration relative value.</b> At the largest Z-spread gap among pairs within '
                 f'0.35 years of modified duration, {escape(cheap["ticker"])} is {switch[1] - switch[3]:.1f} bp '
                 f'wider than {escape(rich["ticker"])}. The observations share the same valuation date.</p>')
    if rate and fixed_spreads:
        text += (f'<h3>Fixed-rate yield minus IRS</h3><p>Matched market date {dmy(rate["asof"])} · '
                 f'bulletin available {dmy(rate["published"])}.</p>'
                 + table(["Bond", "Years left", "Fixing yield %", "PLN IRS %", "Indicative spread bp"], (
                    (escape(x["ticker"]), fmt(x["ttm"]), fmt(x["yield"]), fmt(x["irs"]), fmt(x["spread"], SIGNED))
                    for x in fixed_spreads
                 )))
    return text


def index_details(risk):
    if not risk:
        return ""
    scenarios = next(iter(risk.values()))["scenarios"]
    result = '<h3>Cash-flow yield and risk</h3>' + table(
        ["Index", "Cash-flow yield %", "Macaulay duration", "Convexity"],
        ((name, fmt(row["irr_pct"]), fmt(row["macaulay"]), fmt(row["convexity"])) for name, row in risk.items()),
    )
    result += '<h3>Instantaneous curve shocks</h3><p>Price changes in % of initial dirty market value.</p>' + table(
        ["Scenario", *risk], ((escape(scenario), *(fmt(row["scenarios"][scenario], SIGNED) for row in risk.values()))
                              for scenario in scenarios),
    )
    horizons = [(name, months, h) for name, row in risk.items() for months, h in row["horizons"].items()]
    if horizons:
        result += '<h3>Modelled index carry and roll</h3>' + table(
            ["Index", "Horizon", "Coupon %", "Pull-to-par %", "Roll %", "Gross %", "Funding cost %", "Excess %"],
            ((name, f"{months}M", *(fmt(v[k]) for k in ("coupon", "pull", "roll", "total", "funding", "net")))
             for name, months, v in horizons),
        )
    for name, row in risk.items():
        result += f'<details><summary>{escape(name)} duration contributions</summary>' + table(
            ["Bond", "Market weight %", "Mod. duration", "Weight × duration"],
            ((escape(c["ticker"]), fmt(c["weight_pct"]), fmt(c["duration"]), fmt(c["contribution"], "{:.3f}"))
             for c in row["constituents"]),
        ) + "</details>"
    return result


def coupon_links(row):
    evidence = row["coupon_evidence"] or [{"source_url": row["coupon_source"], "published": row["coupon_published"]}]
    return " · ".join(link(x["source_url"], dmy(x["published"])) for x in evidence)


def floater_section(rows, rate, market_url, price_marks=()):
    if not rows:
        if price_marks:
            return (f'<p>Observations from {link(market_url, dmy(price_marks[0]["asof"]) + " BondSpot close")}. '
                    'No eligible swap curve within the matching window. The observed prices and known coupons are shown.</p>'
                    + table(["Bond", "Maturity", "Clean price", "Coupon %", "Coupon evidence"], (
                        (escape(r["ticker"]), dmy(r["maturity"]), fmt(r["clean"]), fmt(r["current_coupon"]), coupon_links(r))
                        for r in price_marks
                    )))
        return "<p>No WIBOR floater had an eligible coupon notice and same-session price and swap curve.</p>"
    return (
        f'<p>Matched valuation date <b>{dmy(rate["asof"])}</b> · '
        f'{link(market_url, "BondSpot close")} · {link(rate["source"], "swap bulletin published " + dmy(rate["published"]))}.</p>'
        '<p>Future coupons are projected from the 6M WIBOR swap curve. Discount margin reprices the observed clean '
        'price. Spread duration shocks the margin and rate duration shifts the curve. The fixed comparison uses the '
        'same dated government-bond spread curve where the maturity is bracketed. Values are withheld when '
        'settlement enters the coupon entitlement window.</p>'
        + table(
            ["Bond", "Maturity", "Clean price", "Coupon %", "Coupon evidence", "Discount margin bp",
             "Spread duration", "Rate duration", "Fixed spread bp", "DM minus fixed bp"],
            ((escape(x["ticker"]), dmy(x["maturity"]), fmt(x["clean"]), fmt(x["current_coupon"]),
              coupon_links(x),
              fmt(x["dm_bp"], SIGNED),
              fmt(x["spread_dur"]), fmt(x["rate_dur"]), fmt(x["fixed_asw_bp"], SIGNED), fmt(x["vs_fixed_bp"], SIGNED))
             for x in rows),
        )
    )


def polstr_section(data):
    if not data:
        return ""
    terms = data["terms"]
    quote = data["quote"]
    observed = data["benchmark"]
    header = (f'<p>{link(terms["source"], terms["ticker"] + " issue terms")} · maturity {dmy(terms["maturity"])}. '
              'The coupon uses compounded POLSTR with no fixed spread.</p>')
    html_quote = (
        table(["Session", "Best bid", "Best ask"], [
            (link(data["quote_source"], dmy(data["asof"])), fmt(quote["bid"]), fmt(quote["ask"]))
        ]) if quote else '<p>BondSpot has no eligible session quote for this issue at the cutoff.</p>'
    )
    bench = (
        '<h3>Published POLSTR observations</h3>' + table(
            ["Benchmark date", "Published", "Overnight %", "1M compounded %", "3M compounded %"],
            [(dmy(observed["asof"]), link(observed["source"], dmy(observed["published"])),
              *(fmt(observed[k], "{:.4f}") for k in ("overnight", "comp_1m", "comp_3m")))],
        ) if observed else ""
    )
    return ('<section class="card"><h2>POLSTR floaters</h2>' + header + html_quote + bench
            + '<p>Session best quotes can come from different times during the day. The published compounded rates '
              'describe past observations. Discount margin and rate duration require a dated forward curve and an '
              'eligible valuation price.</p></section>')


def auction_cycle_section(cycle):
    if not cycle["rows"]:
        return "<p>No eligible result and fixing history for an auction-window estimate yet.</p>"
    return (
        f'<p>Uses {len(cycle["auctions"])} auctions with results already available at the cutoff. Each session '
        'measures the average change for the same fixed-rate bonds observed on both days, with 1.5 to 11 years '
        'to maturity. Small samples describe the available history.</p>'
        + table(["Session relative to auction", "Observations", "Mean bp", "Median bp", "Yield rose"],
                ((f'T{x["offset"]:+}', x["sessions"], fmt(x["mean_bp"], SIGNED), fmt(x["median_bp"], SIGNED),
                  f'{x["up_share"]:.0%}') for x in cycle["rows"]))
    )


def linker_section(rows):
    if not rows:
        return "<p>No eligible inflation-linked price with unsettled coupon entitlement in the source files for this close.</p>"
    scheduled = any(row.get("scenario_end") for row in rows)
    scenario_title = "12-month inflation sensitivity" if scheduled else "Hold-to-redemption sensitivity"
    scenario_text = (
        "Hypothetical growth in the bond’s reference index at the annualized rates shown below. The model holds "
        "the real yield constant, passes through contractual coupons and values the bond at the horizon."
        if scheduled else
        "Hypothetical growth in the bond’s reference index at annualized rates shown below."
    )
    return (
        '<p>The model treats the BondSpot clean quote as a real price. The nominal comparison discounts the same '
        'cash flows on the fitted government curve where the maturity is covered. Short remaining maturities magnify '
        'small price changes in annualized yields.</p>'
        + table(["Bond", "Price", "Quote type", "Real yield %", "Real duration", "Nominal fit %", "Breakeven %"], (
            (escape(x["ticker"]), fmt(x["clean"]), link(x["price_source"], x["quote_type"]),
             fmt(x["real_yield"]), fmt(x["real_duration"]), fmt(x["nominal_yield"]), fmt(x["breakeven"]))
            for x in rows
        ))
        + f'<h3>{scenario_title}</h3><p>{scenario_text} The scenario excludes '
        'actual future CPI, financing, settlement index ratios and the value of the par redemption floor.</p>'
        + table(["Bond", "0% growth", "5% growth", "10% growth"], (
            (escape(x["ticker"]), *(fmt(x["scenarios"][i]) for i in (0, 5, 10))) for x in rows
        ))
    )


def quasi_section(rows, bulletin):
    if not rows:
        return "<p>No eligible BGK or PFR electronic trades in the dated Catalyst bulletin.</p>"
    return (
        f'<p>Electronic trades on {dmy(bulletin["asof"])} · '
        f'{link(bulletin["source"], "Catalyst bulletin available " + dmy(bulletin["published"]))}.</p>'
        '<p>Yield and duration use the dated close and verified fixed-coupon terms. The government spread '
        'reprices the same cash flows using the fitted government curve within its observed maturity range. '
        'Thin trades give an indicative mark.</p>'
        + table(["Bond", "Issuer", "Maturity", "Coupon %", "Close", "Trades", "Units traded", "Yield %",
                 "Mod. duration", "Spread vs POLGB bp", "Valuation note"], (
            (escape(x["ticker"]), escape(x["issuer"]), dmy(x["maturity"]), fmt(x["coupon"]), fmt(x["close"]),
             x["trades"], fmt(x["volume"], "{:,.0f}"), fmt(x["ytm"]), fmt(x["md"]), fmt(x["spread_polgb_bp"], SIGNED),
             escape(x.get("valuation_note") or ""))
            for x in rows
        ))
    )
