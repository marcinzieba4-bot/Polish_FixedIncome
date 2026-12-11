"""Price dated WZ fixings against the contemporaneous WIBOR swap curve."""

from datetime import date
import math

from scipy.optimize import brentq

from analytics import add_bdays, irs_curve
from floaters_linkers import bootstrap, interp, schedule


RATE_BUMP = 0.0001  # 1 bp as a decimal


def discounted_flows(discount, times, payment_times, coupons):
    """Present value of each cash flow before applying the discount margin."""
    flows = []
    for i, t in enumerate(times):
        coupon = coupons[i]
        if coupon is None:
            start = times[i - 1]
            coupon = max(0.0, (discount(start) / discount(t) - 1.0) / (t - start) * 100)
        payment = payment_times[i]
        flows.append((payment, coupon / 2 * discount(payment)))
    maturity = times[-1]
    flows.append((maturity, 100.0 * discount(maturity)))
    return flows


def spread_price(flows, margin):
    return sum(flow * math.exp(-margin * t) for t, flow in flows)


def eligible_coupons(terms, asof, settle):
    periods = [p for p in terms["periods"] if p["notice_published"] <= asof
               and p["source_url"].startswith("https://")
               and all(e["published"] <= asof and e["source_url"].startswith("https://")
                       for e in p.get("wibor_evidence", ()))]
    current = [p for p in periods if p["start"] <= settle < p["end"]]
    if len(current) != 1:
        return None, {}
    period = current[0]
    # The standard clean-to-dirty conversion below assumes the buyer owns the next coupon.
    # Require the notice's entitlement date and omit settlement on that date or later.
    if not period.get("record_day") or settle >= period["record_day"]:
        return None, {}
    return period, {p["end"]: p for p in periods if p["end"] >= period["end"]}


def verified_wz_quotes(market, terms, settle):
    asof = market["date"]
    for row in market["fixing"]:
        spec = terms.get(row["ticker"])
        clean = row.get("fix_price")
        if (not spec or not row["ticker"].startswith("WZ") or spec["isin"] != row["isin"]
                or spec["first_sale"] > asof or spec["maturity"] <= settle
                or clean is None or not math.isfinite(clean) or clean <= 0):
            continue
        period, known = eligible_coupons(spec, asof, settle)
        if period is not None:
            yield row, spec, period, known


def observed_floaters(market, terms, info):
    """Keep the dated closing price and known coupon when no matching curve exists."""
    asof = market["date"]
    if asof > info or market.get("fixing_kind") == "first":
        return []
    settle = add_bdays(date.fromisoformat(asof), 2).isoformat()
    return [{
        "ticker": q["ticker"], "isin": q["isin"], "maturity": spec["maturity"], "asof": asof,
        "settle": settle, "clean": q["fix_price"], "current_coupon": period["coupon"],
        "coupon_published": period["notice_published"], "coupon_source": period["source_url"],
        "coupon_evidence": period.get("wibor_evidence", []), "announced_future_coupons": [],
    } for q, spec, period, _ in verified_wz_quotes(market, terms, settle)]


def price_floaters(rate, market, terms, fixed, info):
    """Return one result per verified BondSpot WZ fixing, using the same-day swap levels.

    Fixings and rate observations must share a market date. The rate bulletin must
    already be published by the information cutoff. Coupon notices must be known by
    the market date. Prices use T+2 Polish settlement and discount announced coupons
    on their stated payment dates. Projected coupons use the nominal period ends.
    """
    asof = market["date"]
    if asof != rate["asof"] or not asof < rate["published"] <= info:
        raise ValueError(f"{asof}: floater pricing requires a same-date market and eligible rate bulletin")
    settlement = add_bdays(date.fromisoformat(asof), 2)
    settle = settlement.isoformat()
    inputs = {"irs": {"pillars": rate["irs"]}, "money_market": {"wibor_6m": rate["wibor"]["6M"]}}
    swap = irs_curve(inputs)
    discount = bootstrap(inputs)
    bumped = bootstrap(inputs, bump=RATE_BUMP)
    fixed_curve = sorted((b["ttm"], (b["fix_yld"] - swap(b["ttm"])) * 100)
                         for b in fixed if b["ttm"] > 0.9 and b["fix_yld"] is not None)
    fixed_t, fixed_asw = zip(*fixed_curve) if fixed_curve else ((), ())

    rows = []
    for fixing, terms_row, period, known in verified_wz_quotes(market, terms, settle):
        ticker = fixing["ticker"]
        clean = fixing["fix_price"]
        maturity = terms_row["maturity"]
        prev, dates = schedule(maturity, terms_row["months"], settlement)
        if prev.isoformat() != period["start"] or dates[0].isoformat() != period["end"]:
            continue
        times = [(d - settlement).days / 365.0 for d in dates]
        dated_notices = [known.get(d.isoformat(), {}) for d in dates]
        coupons = [notice.get("coupon") for notice in dated_notices]
        payments = [date.fromisoformat(notice["payment_day"]) if notice.get("payment_day") else nominal
                    for notice, nominal in zip(dated_notices, dates, strict=True)]
        payment_times = [(d - settlement).days / 365.0 for d in payments]
        coupon = period["coupon"]
        accrual = coupon / 2 * (settlement - prev).days / (dates[0] - prev).days
        dirty = clean + accrual
        flows = discounted_flows(discount, times, payment_times, coupons)
        low, high = -0.05, 0.10
        if not spread_price(flows, high) <= dirty <= spread_price(flows, low):
            continue
        margin = brentq(lambda dm: spread_price(flows, dm) - dirty, low, high)
        spread_duration = sum(t * f * math.exp(-margin * t)
                              for t, f in flows) / dirty
        bumped_price = spread_price(discounted_flows(bumped, times, payment_times, coupons), margin)
        rate_duration = (dirty - bumped_price) / dirty / RATE_BUMP
        ttm = (date.fromisoformat(maturity) - settlement).days / 365.25
        comparator = interp(fixed_t, fixed_asw, ttm) if fixed_t and fixed_t[0] <= ttm <= fixed_t[-1] else None
        dm_bp = margin * 10000
        rows.append({
            "ticker": ticker, "isin": fixing["isin"], "asof": asof, "settle": settle,
            "maturity": maturity, "ttm": ttm, "clean": clean, "accrued": accrual,
            "current_coupon": coupon, "coupon_published": period["notice_published"],
            "coupon_source": period["source_url"], "coupon_basis": period.get("notice_basis"),
            "coupon_payment_day": payments[0].isoformat(),
            "coupon_evidence": [dict(e, title=f'Santander Codziennik {e["published"]} · WIBOR 6M {e["asof"]}')
                                for e in period.get("wibor_evidence", ())],
            "dm_bp": dm_bp, "spread_dur": spread_duration,
            "rate_dur": rate_duration, "fixed_asw_bp": comparator,
            "vs_fixed_bp": dm_bp - comparator if comparator is not None else None,
            "announced_future_coupons": [known[d.isoformat()] for d in dates[1:] if d.isoformat() in known],
        })
    return sorted(rows, key=lambda row: (row["maturity"], row["ticker"]))


def polstr_quotes(data, market, info):
    """Keep observable NZ terms, session quotes and separately dated benchmark rates."""
    if not data:
        return None
    terms = data["terms"]
    asof = market["date"]
    if not terms["published"] <= terms["first_sale"] <= asof <= info:
        return None
    quote = next((q for q in market["quotes"] if q["isin"] == terms["isin"]), None)
    if quote and (market["quotes_date"] != asof or not market["session_url"]):
        raise ValueError(f"{asof}: POLSTR floater quote lacks a verified session")
    if quote and not any((quote.get(k) or 0) > 0 for k in ("bid", "ask")):
        quote = None
    observed = max((x for x in data["observations"]
                    if x["asof"] <= asof and x["asof"] <= x["published"] <= info),
                   key=lambda row: (row["asof"], row["published"]), default=None)
    return {"terms": terms, "asof": asof, "quote": quote,
            "quote_source": market["session_url"] if quote else None, "benchmark": observed}
