"""Portfolio and auction diagnostics for the 2023 point-in-time reports."""
from collections import defaultdict
from datetime import date
import math
from statistics import mean, median

from scipy.optimize import brentq

from analytics import Bond, SCENARIOS, add_bdays, add_months, yf


def portfolio_risk(portfolio, indices, lines, cutoff, carry):
    """Index stress uses exact initial cash flows and price-implied yields."""
    if not portfolio:
        return {}
    settle = add_bdays(date.fromisoformat(cutoff), 2)
    models = {}
    for row in lines:
        if row["fix_price"] is None:
            continue
        model = Bond(row["ticker"], row["isin"], row["coupon"], date.fromisoformat(row["maturity"]))
        ytm = model.yield_from_clean(row["fix_price"], settle)
        models[row["isin"]] = model, ytm, model.risk(ytm, settle)
    result = {}
    for name, summary in indices.items():
        constituents = portfolio["indices"][name]
        if "missing" in summary or not constituents.keys() <= models.keys():
            continue
        market_values = {isin: units * models[isin][2]["dirty"] for isin, units in constituents.items()}
        market_value = sum(market_values.values())
        weights = {isin: value / market_value for isin, value in market_values.items()}
        flows = [(t, amount * units) for isin, units in constituents.items()
                 for t, _, amount in models[isin][0].flows(settle)]
        irr = brentq(lambda y: sum(amount / (1 + y) ** t for t, amount in flows) - market_value, -0.5, 1)
        result[name] = {
            "irr_pct": irr * 100,
            "macaulay": sum(weights[i] * models[i][2]["mac"] for i in weights),
            "convexity": sum(weights[i] * models[i][2]["conv"] for i in weights),
            "constituents": sorted([
                {"ticker": models[i][0].ticker, "weight_pct": w * 100, "duration": models[i][2]["mod"],
                 "contribution": w * models[i][2]["mod"]} for i, w in weights.items()
            ], key=lambda row: -row["contribution"]),
            "scenarios": {},
            "horizons": {},
        }
        for scenario, shift in SCENARIOS.items():
            pnl = 0.0
            for isin, w in weights.items():
                model, ytm, risk = models[isin]
                bumped = model.dirty_from_yield(ytm + shift(model.ttm(settle)) / 10000, settle)
                pnl += w * (bumped / risk["dirty"] - 1) * 100
            result[name]["scenarios"][scenario] = pnl
        for months in (3, 12):
            values = [carry["bonds"].get(isin, {}).get("horizons", {}).get(months) for isin in weights]
            if any(value is None for value in values):
                continue
            result[name]["horizons"][months] = {
                k: sum(w * v[k] for w, v in zip(weights.values(), values))
                if all(v[k] is not None for v in values) else None
                for k in ("coupon", "pull", "roll", "total", "funding", "net")
            }
    return result


def same_bond_move(day, newer, older, terms):
    """Equal-weight yield change for matched fixed-rate bonds between 1.5 and 11 years."""
    earlier = {row["isin"]: row["fix_yld"] for row in older["fixing"] if row["fix_yld"] is not None}
    values = []
    for row in newer["fixing"]:
        isin = row["isin"]
        bond = terms.get(isin)
        if not bond or isin not in earlier or row["fix_yld"] is None or bond["first_sale"] > older["date"]:
            continue
        years = (date.fromisoformat(bond["maturity"]) - date.fromisoformat(day)).days / 365.25
        if 1.5 <= years <= 11:
            values.append((row["fix_yld"] - earlier[isin]) * 100)
    return mean(values) if len(values) >= 5 else None


def auction_cycle(auctions, dates, known_moves, cutoff, info):
    """Summarize observed sessions around auctions whose results were already known."""
    positions = {day: index for index, day in enumerate(dates)}
    eligible = {entry["auction_date"] for entry in auctions
                if entry["published"] <= info and entry["auction_date"] <= cutoff
                and entry["auction_date"] in positions}
    buckets = defaultdict(list)
    for day, change in known_moves.items():
        nearby = [positions[day] - positions[auction] for auction in eligible]
        rel = min((n for n in nearby if -3 <= n <= 2), key=lambda n: (abs(n), n), default=None)
        if rel is not None and day <= cutoff and change is not None:
            buckets[rel].append(change)
    return {
        "auctions": sorted(eligible),
        "rows": [{"offset": offset, "sessions": len(deltas), "mean_bp": mean(deltas), "median_bp": median(deltas),
                  "up_share": sum(x > 0 for x in deltas) / len(deltas)}
                 for offset, deltas in sorted(buckets.items())],
    }


def inflation_linkers(terms, market, nominal, model_bonds, cutoff, info):
    """Value the remaining indexed cash flow on the clean real-price convention."""
    settle = add_bdays(date.fromisoformat(cutoff), 2)
    settlement = settle.isoformat()
    fixings = {row["isin"]: row for row in market["fixing"]}
    quotes = {row["isin"]: row for row in market["quotes"]} if market["quotes_date"] == cutoff else {}
    maturity_range = [b["ttm"] for b in model_bonds]
    results = []
    for spec in terms:
        if not (spec["published"] <= cutoff <= info and spec["first_sale"] <= cutoff
                and settlement < spec["record_day"] and settlement < spec["maturity"]):
            continue
        if spec.get("first_settlement", settlement) > settlement:
            continue
        quote = fixings.get(spec["isin"], {})
        clean, quote_type = quote.get("fix_price"), "BondSpot fixing"
        source = market["fixing_url"]
        if clean is None:
            session = quotes.get(spec["isin"], {})
            bid, ask = session.get("bid"), session.get("ask")
            if session.get("last") and session.get("volume", 0):
                clean, quote_type = session["last"], "BondSpot last session transaction"
            elif bid is not None and ask is not None and 0 < bid <= ask:
                clean, quote_type = (bid + ask) / 2, "Indicative midpoint of session-best quotes"
            else:
                continue
            source = market["session_url"]
        if not math.isfinite(clean) or clean <= 0:
            continue
        model = Bond(spec["ticker"], spec["isin"], spec["coupon"], date.fromisoformat(spec["maturity"]))
        flows = model.flows(settle)
        if spec.get("coupon_periods"):
            result = scheduled_linker(spec, model, nominal, maturity_range, settle, clean, flows)
            if result is not None:
                results.append({
                    "ticker": model.ticker, "asof": cutoff, "settle": settlement, "terms": spec, "clean": clean,
                    "price_source": source, "quote_type": quote_type,
                } | result)
            continue
        if len(flows) != 1:
            continue
        years, _, principal_and_coupon = flows[0]
        dirty = clean + model.accrued(settle)
        y = (principal_and_coupon / dirty) ** (1 / years) - 1
        ttm = model.ttm(settle)
        comparable = (nominal and maturity_range and min(maturity_range) <= ttm <= max(maturity_range))
        p = nominal.price(model, settle) if comparable else None
        n = ((principal_and_coupon / p) ** (1 / years) - 1) if p else None
        results.append({
            "ticker": model.ticker, "asof": cutoff, "settle": settlement, "terms": spec, "clean": clean,
            "price_source": source, "quote_type": quote_type, "ttm": ttm, "real_yield": y * 100,
            "nominal_yield": n * 100 if n is not None else None, "real_duration": years / (1 + y),
            "breakeven": ((1 + n) / (1 + y) - 1) * 100 if n is not None else None,
            "real_return": (principal_and_coupon / dirty - 1) * 100,
            "scenarios": {inflation: (principal_and_coupon / dirty * (1 + inflation / 100) ** ttm - 1) * 100
                          for inflation in (0, 5, 10)},
        })
    return results


def scheduled_linker(spec, model, nominal, maturity_range, settle, clean, flows):
    """Reprice the contractual schedule using only hypothetical index growth."""
    payment_schedule = {p["end"]: p for p in spec["coupon_periods"]}
    entitlement = next((p for p in spec["coupon_periods"] if p["pay_day"] >= settle.isoformat()), None)
    if entitlement is None or entitlement["record_day"] <= settle.isoformat():
        return None
    amounts = []
    for t, nominal_date, amount in flows:
        pay = date.fromisoformat(payment_schedule[nominal_date.isoformat()]["pay_day"])
        years = t + (pay - nominal_date).days / 365.25
        amounts.append((years, pay, amount))

    def price(y):
        return sum(amount / (1 + y) ** t for t, _, amount in amounts)

    dirty = clean + model.accrued(settle)
    y = brentq(lambda value: price(value) - dirty, -.5, 1)
    duration = sum(t * amount / (1 + y) ** (t + 1) for t, _, amount in amounts) / dirty
    ttm = model.ttm(settle)
    nominal_yield = None
    if nominal and maturity_range and min(maturity_range) <= ttm <= max(maturity_range):
        p = sum(amount * math.exp(-nominal.z(yf(settle, pay)) * yf(settle, pay)) for _, pay, amount in amounts)
        nominal_yield = brentq(lambda value: price(value) - p, -.5, 1)

    horizon = min(add_months(settle, 12), amounts[-1][1])
    elapsed = yf(settle, horizon)
    past = [(yf(settle, pay), amount) for _, pay, amount in amounts if pay <= horizon]
    sale = sum(amount / (1 + y) ** (t - elapsed) for t, pay, amount in amounts if pay > horizon)

    def scenario(inflation):
        factor = 1 + inflation / 100
        total = sum(amount * factor ** t for t, amount in past) + sale * factor ** elapsed
        return (total / dirty - 1) * 100

    return {
        "ttm": ttm, "real_yield": y * 100, "real_duration": duration,
        "nominal_yield": nominal_yield * 100 if nominal_yield is not None else None,
        "breakeven": ((1 + nominal_yield) / (1 + y) - 1) * 100 if nominal_yield is not None else None,
        "real_return": scenario(0), "scenario_end": horizon.isoformat(),
        "scenarios": {inflation: scenario(inflation) for inflation in (0, 5, 10)},
    }
