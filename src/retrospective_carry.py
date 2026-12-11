"""Model fixed-rate carry and roll from the dated retrospective market inputs."""
from __future__ import annotations

from datetime import date
import math
import re

import numpy as np
from scipy.optimize import least_squares

from analytics import Bond, Curve, add_bdays, add_months, horizon_split, nss_zero, yf, zspread


CARRY_METHOD = (
    "Returns are percentages of starting dirty value. The Nelson–Siegel–Svensson "
    "discount curve fitted to that close stays fixed by time to cash flow, "
    "and each bond retains its fitted z-spread. Cash coupons and principal are "
    "held without reinvestment. Financing, when available, uses simple ACT/365 "
    "at the displayed rate through the earlier of the horizon and redemption."
)

FUNDING_METHOD = (
    "Funding uses the nominal-weighted BondSpot general-collateral repo rate "
    "for trades starting within one day and lasting at most three days. If "
    "there is no qualifying trade, the last eligible Santander WIBOR T/N quote "
    "is an unsecured financing proxy. The short-term input is held flat as a "
    "scenario assumption over the financing period."
)


def _funding(market, rate, cutoff):
    repo = []
    for row in market["repo"]:
        term = re.fullmatch(r"(\d+)/(\d+)", row["term"])
        if not row["name"].upper().startswith("GC") or not term:
            continue
        start, end = map(int, term.groups())
        if start > 1 or not 1 <= end - start <= 3:
            continue
        quoted = row["avg"]
        nominal = row["nominal_mln"]
        if quoted is not None and math.isfinite(quoted) and nominal and math.isfinite(nominal) and nominal > 0:
            repo.append((quoted, nominal))
    if repo:
        if market["quotes_date"] != cutoff or not market["session_url"]:
            raise ValueError(f"{cutoff}: repo financing summary is missing its date or source")
        volume = sum(nominal for _, nominal in repo)
        return {
            "rate": sum(quoted * nominal for quoted, nominal in repo) / volume,
            "asof": cutoff,
            "published": cutoff,
            "source": market["session_url"],
            "label": "BondSpot short general-collateral repo",
            "method": "gc_repo",
            "eligible_rows": len(repo),
            "nominal_mln": volume,
        }
    if rate:
        proxy = rate["wibor"].get("T/N")
        if proxy is not None and math.isfinite(proxy):
            return {
                "rate": proxy,
                "asof": rate["asof"],
                "published": rate["published"],
                "source": rate["source"],
                "label": "Santander WIBOR T/N proxy",
                "method": "wibor_tn_proxy",
            }
    return None


def _fit_curve(quotes, settle):
    """Fit the analytics NSS model using vectorized dated cash-flow prices."""
    flows = [[(yf(settle, payment), amount) for _, payment, amount in bond.flows(settle)]
             for bond, _, _, _ in quotes]
    width = max(map(len, flows))
    times = np.zeros((len(flows), width))
    cash = np.zeros_like(times)
    for i, series in enumerate(flows):
        times[i, :len(series)], cash[i, :len(series)] = zip(*series)

    dirty = np.asarray([clean + bond.accrued(settle) for bond, clean, _, _ in quotes])
    dv = dirty * np.asarray([bond.risk(y, settle)["mod"] for bond, _, y, _ in quotes])
    weight = np.asarray([w for _, _, _, w in quotes])

    def residual(parameters):
        model = np.sum(cash * np.exp(-nss_zero(times, parameters) * times), axis=1)
        return (model - dirty) / dv * 1e4

    bounds = ([0., -.15, -.30, -.30, .20, 2.5], [.15, .15, .30, .30, 6., 30.])
    candidates = []
    for front, back in ((.7, 4.), (1.5, 8.), (3., 15.)):
        initial = [.06, -.022, 0., 0., front, back]
        result = least_squares(lambda p: residual(p) * weight, initial, bounds=bounds,
                               loss="soft_l1", f_scale=3., max_nfev=120)
        candidates.append(result)
    fit = min(candidates, key=lambda value: value.cost)
    return Curve(fit.x), float(np.sqrt(np.mean(residual(fit.x) ** 2)))


def _horizon(bond, clean, y, curve, spread, settle, months, funding):
    maturity_within_horizon = bond.maturity <= add_months(settle, months)
    rate = funding["rate"] if funding else 0.
    # The standard engine reinvests after redemption. Zero the funding rate for
    # that branch, then charge financing only over the bond's life.
    result = horizon_split(bond, clean, y, curve, spread, settle, months,
                           0. if maturity_within_horizon else rate)
    if maturity_within_horizon and funding:
        cost = rate * (bond.maturity - settle).days / 365.
        net = result["total"] - cost
        years = (add_months(settle, months) - settle).days / 365.
        result.update(funding=cost, net=net, ann_net=net / years)
    if not funding:
        result.update(funding=None, net=None, ann_net=None, breakeven_bp=None)
    return result


def calculate_carry(bonds, market, rate, *, report_date, cutoff):
    """Calculate 3M and 12M carry from a single report's eligible inputs."""
    cutoff_date = date.fromisoformat(cutoff)
    report = date.fromisoformat(report_date)
    if cutoff_date >= report or market["date"] != cutoff:
        raise ValueError(f"{report_date}: fixed-rate input does not match the previous close")
    if rate:
        observed = date.fromisoformat(rate["asof"])
        published = date.fromisoformat(rate["published"])
        if observed > cutoff_date or not observed <= published < report:
            raise ValueError(f"{report_date}: funding proxy falls outside the information cutoff")
    if market["repo"] and market["quotes_date"] != cutoff:
        raise ValueError(f"{report_date}: financing trades do not match the previous close")

    funding = _funding(market, rate, cutoff)
    settle = add_bdays(cutoff_date, 2)
    quotes = []
    for row in bonds:
        clean = row["fix_price"]
        if clean is None:
            continue
        bond = Bond(row["ticker"], row["isin"], row["coupon"], date.fromisoformat(row["maturity"]))
        y = bond.yield_from_clean(clean, settle)
        weight = .5 if bond.ttm(settle) < .75 else 1.
        bid, ask = row["bid"], row["ask"]
        if bid is not None and ask is not None and ask - bid > .6:
            weight *= .6
        quotes.append((bond, clean, y, weight))

    result = {"funding": funding, "settlement": settle.isoformat(), "fit": None,
              "curve": None, "bonds": {}, "method": CARRY_METHOD, "funding_method": FUNDING_METHOD}
    if len(quotes) < 6:
        return result

    curve, rmse_bp = _fit_curve(quotes, settle)
    result.update(curve=curve, fit={"count": len(quotes), "rmse_bp": rmse_bp})
    for bond, clean, y, _ in quotes:
        accrued = bond.accrued(settle)
        spread = zspread(bond, curve, clean + accrued, settle)
        fitted = bond.yield_from_clean(curve.price(bond, settle) - accrued, settle)
        result["bonds"][bond.isin] = {
            "ticker": bond.ticker,
            "zspread_bp": spread * 1e4,
            "fit_yield_bp": fitted * 1e4,
            "horizons": {months: _horizon(bond, clean, y, curve, spread, settle, months, funding)
                         for months in (3, 12)},
        }
    return result
