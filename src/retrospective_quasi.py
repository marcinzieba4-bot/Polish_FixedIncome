"""Point-in-time Catalyst analytics for traded Polish quasi-sovereigns."""

from __future__ import annotations

from datetime import date

from analytics import Bond, add_bdays


def quasi_term_lookup(earlier_master, dated_terms):
    """Index issue terms by ISIN and retain their conservative availability dates."""
    terms = {}
    for row in earlier_master["lines"]:
        if not row["isin"] or not row["catalyst_listing"]:
            continue
        first_notice = row["issues"][0]
        terms[row["isin"]] = dict(row, published=first_notice["published"], source=first_notice["source_url"])
    terms.update({row["isin"]: row for row in dated_terms})
    return terms


def quasi_rows(sessions, static_terms, cutoff, info, polgb_curve=None, swap=None, curve_range=None):
    """Price fresh Catalyst prints and compare within the observed POLGB maturity range.

    If supplied, the swap callable must correspond to the same market cutoff and
    return None outside its observed tenor range.
    """
    bulletin = sessions.get(cutoff)
    if not bulletin or bulletin["published"] > info:
        return [], None

    settle = add_bdays(date.fromisoformat(cutoff), 2)
    rows = []
    for quote in bulletin["quotes"]:
        if min(quote["volume"], quote["trades"], quote["close"]) <= 0:
            raise ValueError(f"{cutoff}: invalid Catalyst trade for {quote['ticker']}")
        isin = quote["isin"]
        term = static_terms.get(isin)
        maturity = date.fromisoformat(quote["maturity"])
        row = dict(quote, coupon_type=None, ttm=None, ytm=None, md=None, spread_polgb_bp=None,
                   asw_bp=None, terms_published=None, terms_source=None, valuation_note=None)
        rows.append(row)
        if not term or max(term["first_issue"], term["catalyst_listing"], term["published"]) > cutoff:
            continue
        if term["ticker"] != quote["ticker"] or term["maturity"] != quote["maturity"]:
            raise ValueError(f"{cutoff}: Catalyst identity disagrees with issue terms for {isin}")
        row.update(coupon_type=term["coupon_type"], terms_published=term["published"],
                   terms_source=term["source"])
        if term["coupon_type"] != "fixed" or term["freq"] != 1 or maturity <= settle:
            continue
        if abs(term["coupon"] - quote["coupon"]) > 0.000001:
            raise ValueError(f"{cutoff}: Catalyst coupon disagrees with fixed issue terms for {isin}")
        if quote["issuer"] == "PFR":
            row["valuation_note"] = "Irregular final coupon period. Observed close only."
            continue

        bond = Bond(quote["ticker"], isin, term["coupon"], maturity)
        expected_accrued = bond.accrued(settle) * quote["nominal"] / 100
        if abs(quote["accrued"] - expected_accrued) > 0.02:
            row["valuation_note"] = "Coupon entitlement affects accrued interest. Observed close only."
            continue

        ytm = bond.yield_from_clean(quote["close"], settle)
        ttm = bond.ttm(settle)
        row.update(ytm=ytm * 100, ttm=ttm, md=bond.risk(ytm, settle)["mod"])
        if polgb_curve is not None and curve_range is not None and curve_range[0] <= ttm <= curve_range[1]:
            same_cash_flows = polgb_curve.price(bond, settle) - bond.accrued(settle)
            matched_yield = bond.yield_from_clean(same_cash_flows, settle)
            row["spread_polgb_bp"] = (ytm - matched_yield) * 10000
        if swap is not None:
            swap_mark = swap(ttm)
            if swap_mark is not None:
                row["asw_bp"] = (row["ytm"] - swap_mark) * 100

    audit = {key: bulletin[key] for key in ("published", "published_at", "source")}
    audit["asof"] = cutoff
    return rows, audit
