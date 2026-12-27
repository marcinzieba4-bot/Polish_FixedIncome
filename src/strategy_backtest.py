"""Duration-neutral relative-value overlay on a TBSP-tracking POLGB portfolio: design, backtest, attribution.

Portfolio = TBSP.Index replica (GPW Benchmark units, MV weights) + overlay sleeves expressed in duration-years of NAV
(x_i = MV weight_i x modified duration_i). Every sleeve except the rare policy override is DV01-neutral, so active
duration is zero by construction. Positions are self-financing: excess P&L = sum_i w_i (TR_i - repo dt).

Sleeves
  S1 rv       rich/cheap reversion: overweight bonds that cheapened vs their own 20-session residual average,
              underweight bonds that richened, DV01-neutral inside three maturity buckets (1.5-3.5Y, 3.5-6.5Y, 6.5-11Y)
  S2 curve    5s10s mean reversion: flatten when 5s10s (fitted zero curve) is >1 sd above its 60-session mean, steepen when below
  S3 auction  MoF supply cycle: 2s10s steepener from close T-3 to the auction-day close, flattener from T0 to T+3
  S4 monthend TBSP extension: 2s10s flattener over the last two sessions of each month
  S5 policy   NBP anchor: 2s5s steepener while the 1y1y POLGB forward sits >75bp above the NBP rate with no hike in 3 months;
              tier 2 (rare, +0.5y duration cap): only when the gap is >150bp AND the 1Y zero is >25bp above the NBP rate

Timing: data-driven signals use the close of day t and trade at the close of t+1 (the report is read pre-open on t+1);
calendar sleeves (S3, S4) trade on a schedule known from the MoF monthly plan / index calendar.
Costs: half bid/offer of HS bp of yield on every change in a position (default 1.0bp; sensitivity 0.5 / 1.5).
In-sample (design) = sessions of the Jan-Mar 2026 reports; out-of-sample = 1 Apr - 11 Dec 2026 (BondSpot fixings).

Usage: python src/strategy_backtest.py [--hs 1.0]  ->  data/strategy/backtest.json
"""
from __future__ import annotations

import datetime as dt
import glob
import json
import math
import pathlib
import statistics as st
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import strategy_data as sd  # noqa: E402

ROOT = sd.ROOT
IS0, IS1, OOS1 = "2025-09-22", "2026-03-31", "2026-12-11"  # IS = price history in the Jan-Mar reports (from 25 Aug 2025, 20-session warm-up)
REP0 = "2026-01-02"  # first report session

# ------------------------------------------------------------------ parameters (fixed on the in-sample period)
PAR = dict(
    rv_a=0.0, rv_b=1.0, rv_entry=4.0, rv_exit=0.0, rv_size=0.15, rv_lookback=20,  # chosen on the training window (rv_grid)
    curve_lb=60, curve_entry=1.5, curve_exit=0.25, curve_size=0.25,
    auc_size=0.25, me_size=0.25,
    pol_gap_on=75.0, pol_gap_off=40.0, pol_size=0.25,
    t2_gap=150.0, t2_z1=25.0, t2_size=0.5, t2_stop=-20.0,
    auc10_size=0.25, auc10_pre=3, auc10_post=5,  # S6: 10Y supply cycle (in-sample study 2021-2026, INSAMPLE.md section 2)
    auc10_fund="cash",  # S6 funding: "cash" = outright vs repo/cash (the long leg needs borrowed cash); "hybrid" = the
                        # underweight is sold into cash, the overweight is a cash-neutral switch out of the 2Y basket (no borrowing)
    longonly_floor=0.9,  # max underweight = 90% of the benchmark holding
)
BUCKETS = [(1.5, 3.5), (3.5, 6.5), (6.5, 11.0)]
BASKETS = {"2Y": (1.5, 3.0), "5Y": (4.0, 6.0), "10Y": (8.0, 11.0)}
NBP = [("2026-03-05", 3.75), ("2025-12-04", 4.00), ("2025-11-06", 4.25), ("2025-10-09", 4.50), ("2025-09-04", 4.75)]
NBP_HIKES: list[str] = []  # no NBP hike in the sample (rate 3.75% from 5 Mar 2026 through the 1-2 Dec 2026 MPC)


def set_nbp(path):
    """path = [(first close at the level, NBP reference rate)] in date order (from the history panel)."""
    global NBP, NBP_HIKES
    NBP = sorted(((d, float(r)) for d, r in path), reverse=True)
    asc = sorted(NBP)
    NBP_HIKES = [d for (d0, r0), (d, r) in zip(asc, asc[1:]) if r > r0]


def nbp_ref(d):
    for dd, r in NBP:
        if d >= dd:
            return r
    return 5.0


def zc(params, T):
    b0, b1, b2, b3, l1, l2 = params
    x1, x2 = T / l1, T / l2
    f1 = (1 - math.exp(-x1)) / x1
    f2 = f1 - math.exp(-x1)
    f3 = (1 - math.exp(-x2)) / x2 - math.exp(-x2)
    return (b0 + b1 * f1 + b2 * f2 + b3 * f3) * 100


HS_PROFILES = {
    "model": [(3.5, 1.5), (6.5, 1.0), (99.0, 0.75)],  # half bid/offer in bp of yield by years to maturity (base case)
    "user": [(99.0, 0.45)],  # the user's execution: ~0.04 price bid/ask on 5Y = ~0.9bp -> ~1 / 2 / 3.4 ticks per side at 2/5/10Y
}


class Panel:
    def __init__(self, history=False, regime_costs=False, cost_profile="model", tick_cost=None, switch_pricing=False):
        self.hs_bucket = HS_PROFILES[cost_profile]
        self.tick_cost = tick_cost            # half bid/ask in price ticks per side, flat across bonds (overrides cost_profile)
        self.switch_pricing = switch_pricing  # same-close buys and sells trade as switch packages at one leg's spread
        P = sd.build(history=history)
        if P.get("nbp"):
            set_nbp(P["nbp"])
        self.history = history
        self.P = P
        self.cost_scale = self._cost_scale(P.get("spreads_bp")) if regime_costs else None
        self.D = P["dates"]
        self.i = {d: k for k, d in enumerate(self.D)}
        self.px = P["px"]
        self.tb = P["tbsp"]
        self.auc = P["auctions"]
        self.auc_days = self._auction_days(history)
        self.repo = self._repo()

    def _auction_days(self, history):
        """Sale and switch auction days: the parsed MoF/PAP operations (data/strategy/history/inputs.json, which also holds
        the Nov 2026 rows added through the report specs); outside the history run, joined with the MoF operations files."""
        days = set(self.auc)
        p = ROOT / "data/strategy/history/inputs.json"
        if p.exists():
            ev = {e["date"] for e in json.loads(p.read_text()).get("auction_events", [])}
            days = ev if history else days | ev
        return sorted(d for d in days if d in self.i)

    def _repo(self):
        snap = {}
        for p in glob.glob(str(ROOT / "data/snapshots/2026-*/analytics.json")):
            A = json.loads(pathlib.Path(p).read_text())
            snap[A["asof"]] = A["funding"]
        out, last = {}, None
        for d in self.D:
            if d in snap:
                last = snap[d]
            out[d] = last if (last is not None and "2026-01-01" <= d <= "2026-03-31") else max(nbp_ref(d) - 0.25, 0.0)
        return out

    @staticmethod
    def _cost_scale(spr):
        """Cost multiplier per month and bucket = median quoted BondSpot bid/ask that month / its Jan-Mar 2026 average
        (the window the base half-spreads were set on). Floored at 0.5."""
        if not spr:
            return None
        ref = [sum(spr[m][b] for m in ("2026-01", "2026-02", "2026-03")) / 3 for b in range(3)]
        out, last = {}, [1.0, 1.0, 1.0]
        for m in sorted(spr):
            last = [max(0.5, spr[m][b] / ref[b]) if spr[m][b] else last[b] for b in range(3)]
            out[m] = last
        return out

    def basket(self, d, name):
        """Benchmark-DV01-weighted basket of TBSP bonds in a tenor window: {ticker: share of the leg}."""
        lo, hi = BASKETS[name]
        w = {t: self.tb[d][t] * self.px[d][t][2] for t in self.tb[d] if t in self.px[d] and lo <= self.px[d][t][6] < hi}
        if not w:  # fall back to the nearest bond
            T = (lo + hi) / 2
            t = min(self.px[d], key=lambda k: abs(self.px[d][k][6] - T))
            return {t: 1.0}
        s = sum(w.values())
        return {t: v / s for t, v in w.items()}


# ------------------------------------------------------------------ sleeves: target positions decided at a close
def bucket_of(ttm):
    for lo, hi in BUCKETS:
        if lo <= ttm < hi:
            return (lo, hi)
    return None


def offset_basket(pn, d, bucket, exclude, amount):
    """Spread `amount` duration-years over the TBSP members of a bucket (benchmark-DV01 weights), skipping `exclude`."""
    lo, hi = bucket
    w = {t: pn.tb[d][t] * pn.px[d][t][2] for t in pn.tb[d] if t in pn.px[d] and lo <= pn.px[d][t][6] < hi and t not in exclude}
    s = sum(w.values())
    return {t: amount * v / s for t, v in w.items()} if s > 0 else {}


class S1RV:
    """Per-bond state machine on the rich/cheap residual (bp vs the fitted NSS curve; + = cheap).
    signal = a x (3-session mean residual - its own 20-session mean) + b x 3-session mean residual, de-meaned inside the bucket.
    Enter overweight (underweight) when signal > E (< -E); exit when it crosses back inside +-X. Each flagged bond carries
    SIZE duration-years; the bucket is DV01-neutralised with the benchmark basket of the other bucket members."""

    def __init__(self, a=None, b=None, E=None, X=None, size=None):
        self.a = PAR["rv_a"] if a is None else a
        self.b = PAR["rv_b"] if b is None else b
        self.E = PAR["rv_entry"] if E is None else E
        self.X = PAR["rv_exit"] if X is None else X
        self.size = PAR["rv_size"] if size is None else size
        self.state = {}

    def signal(self, pn, d):
        i = pn.i[d]
        L, S = PAR["rv_lookback"], 3
        if i < L + S:
            return {}
        sig = {}
        for t, v in pn.px[d].items():
            if v[5] is None or not (1.5 <= v[6] <= 11.0):
                continue
            rec = [pn.px[h][t][5] for h in pn.D[i - S + 1:i + 1] if t in pn.px[h] and pn.px[h][t][5] is not None]
            past = [pn.px[h][t][5] for h in pn.D[i - L - S + 1:i - S + 1] if t in pn.px[h] and pn.px[h][t][5] is not None]
            if len(rec) < S or len(past) < 0.7 * L:
                continue
            lvl = st.mean(rec)
            sig[t] = self.a * (lvl - st.mean(past)) + self.b * lvl
        out = {}
        for bk in BUCKETS:
            mem = [t for t in sig if bucket_of(pn.px[d][t][6]) == bk]
            if len(mem) < 3:
                continue
            m = st.median(sig[t] for t in mem)
            out.update({t: sig[t] - m for t in mem})
        return out

    def __call__(self, pn, d):
        sig = self.signal(pn, d)
        for t in list(self.state):
            if t not in sig:
                self.state.pop(t)
        for t, s in sig.items():
            cur = self.state.get(t, 0)
            if cur == 0:
                if s > self.E:
                    self.state[t] = 1
                elif s < -self.E:
                    self.state[t] = -1
            elif (cur == 1 and s < self.X) or (cur == -1 and s > -self.X):
                self.state[t] = 0
        x = {}
        for bk in BUCKETS:
            flag = {t: st_ for t, st_ in self.state.items() if st_ and bucket_of(pn.px[d][t][6]) == bk}
            if not flag:
                continue
            for t, st_ in flag.items():
                v = self.size * st_
                if v < 0:  # long-only: underweight capped at 90% of the benchmark holding
                    v = max(v, -PAR["longonly_floor"] * pn.tb[d].get(t, 0.0) * pn.px[d][t][2])
                x[t] = v
            resid = sum(x[t] for t in flag)
            off = offset_basket(pn, d, bk, set(flag), -resid)
            for t, v in off.items():
                x[t] = x.get(t, 0.0) + v
            if not off and abs(resid) > 1e-12:
                # no unflagged benchmark bond left in the bucket (thin 2021-22 curve): shrink the larger side so the
                # bucket still nets to zero duration
                lng = sum(x[t] for t in flag if x[t] > 0)
                sht = -sum(x[t] for t in flag if x[t] < 0)
                for t in flag:
                    if resid > 0 and x[t] > 0:
                        x[t] *= sht / lng
                    elif resid < 0 and x[t] < 0:
                        x[t] *= lng / sht
        x["_n"] = float(sum(1 for v in self.state.values() if v))
        return x


def legs(pn, d, long_leg, short_leg, size):
    x = {}
    for t, s in pn.basket(d, long_leg).items():
        x[t] = x.get(t, 0.0) + size * s
    for t, s in pn.basket(d, short_leg).items():
        x[t] = x.get(t, 0.0) - size * s
    return x


class S2Curve:
    """5s10s on the fitted zero curve: flatten when its 60-session z-score > +ZE, steepen when < -ZE; exit inside +-ZX."""

    def __init__(self):
        self.state = 0

    def __call__(self, pn, d):
        i = pn.i[d]
        L = PAR["curve_lb"]
        if i < L:
            return {}
        ser = [zc(pn.P["curve"][h], 10) - zc(pn.P["curve"][h], 5) for h in pn.D[i - L:i + 1]]
        mu, sdv = st.mean(ser), st.pstdev(ser)
        z = (ser[-1] - mu) / sdv if sdv > 0 else 0.0
        if self.state == 0:
            self.state = 1 if z > PAR["curve_entry"] else (-1 if z < -PAR["curve_entry"] else 0)
        elif (self.state == 1 and z < PAR["curve_exit"]) or (self.state == -1 and z > -PAR["curve_exit"]):
            self.state = 0
        a = PAR["curve_size"]
        x = legs(pn, d, "10Y", "5Y", a) if self.state == 1 else (legs(pn, d, "5Y", "10Y", a) if self.state == -1 else {})
        x["_z"] = z
        return x


def s3_auction(pn: Panel, d):
    """Scheduled: 2s10s steepener held from close T-3 through close T0; flattener held from close T0 through close T+3."""
    i = pn.i[d]
    x = {}
    for a in pn.auc:
        if a not in pn.i:
            continue
        k = i - pn.i[a]  # position held from the close of d
        if -3 <= k <= -1:
            for t, v in legs(pn, d, "2Y", "10Y", PAR["auc_size"]).items():
                x[t] = x.get(t, 0.0) + v
        elif 0 <= k <= 2:
            for t, v in legs(pn, d, "10Y", "2Y", PAR["auc_size"]).items():
                x[t] = x.get(t, 0.0) + v
    return x


def s6_auction10(pn: Panel, d):
    """S6, scheduled outright duration (the 10Y supply cycle): short SIZE duration-years of the benchmark 10Y basket from the
    close of T-3 to the close of T, long from the close of T to the close of T+5, for every MoF sale or switch auction T.
    Overlapping auctions add up (at most +2 x SIZE). In-sample 2021-2026: 10Y yield +4.2bp (t 3.2) from T-3 to T and
    -4.9bp (t -3.3) from T to T+5, net of the year's drift; break-even ~14.4 ticks per side."""
    i = pn.i[d]
    pre, post, size = PAR["auc10_pre"], PAR["auc10_post"], PAR["auc10_size"]
    sz = 0.0
    for a in pn.auc_days:
        k = i - pn.i[a]  # position held from the close of d
        if -pre <= k <= -1:
            sz -= size
        elif 0 <= k <= post - 1:
            sz += size
    if not sz:
        return {}
    b10 = pn.basket(d, "10Y")
    if PAR.get("auc10_fund", "cash") != "hybrid" or sz < 0:
        return {t: sz * s for t, s in b10.items()}
    # cash-neutral switch against the 2Y basket: equal market value in both legs, net duration = sz
    b2 = pn.basket(d, "2Y")
    a10 = sum(s / pn.px[d][t][2] for t, s in b10.items())  # market value per duration-year
    a2 = sum(s / pn.px[d][t][2] for t, s in b2.items())
    x10, x2 = sz * a2 / (a2 - a10), -sz * a10 / (a2 - a10)
    out = {t: x10 * s for t, s in b10.items()}
    for t, s in b2.items():
        out[t] = out.get(t, 0.0) + x2 * s
    return out


def s4_monthend(pn: Panel, d):
    """Scheduled: 2s10s flattener held from the close of the third-last session to the close of the last session of the month."""
    i = pn.i[d]
    if i + 3 >= len(pn.D):
        return {}
    if pn.D[i + 3][:7] != d[:7] and pn.D[i + 1][:7] == d[:7]:  # d is the 3rd- or 2nd-last session
        return legs(pn, d, "10Y", "2Y", PAR["me_size"])
    return {}


def policy_gap(pn, d):
    c = pn.P["curve"][d]
    f11 = 2 * zc(c, 2) - zc(c, 1)
    return (f11 - nbp_ref(d)) * 100, (zc(c, 1) - nbp_ref(d)) * 100


def _hiked(d):
    return any(h <= d and (dt.date.fromisoformat(d) - dt.date.fromisoformat(h)).days < 92 for h in NBP_HIKES)


class S5PolicyCurve:
    """Tier 1 (duration-neutral): 2s5s steepener while the 1y1y POLGB forward is > ON bp above the NBP rate and the NBP
    has not hiked in 3 months (the market prices hikes the MPC is not delivering); flattener in the mirror case."""

    def __init__(self):
        self.t1 = 0

    def __call__(self, pn, d):
        gap, z1 = policy_gap(pn, d)
        hk = _hiked(d)
        if self.t1 == 0:
            if gap > PAR["pol_gap_on"] and not hk:
                self.t1 = 1
            elif gap < -PAR["pol_gap_on"]:
                self.t1 = -1
        elif (self.t1 == 1 and (gap < PAR["pol_gap_off"] or hk)) or (self.t1 == -1 and gap > -PAR["pol_gap_off"]):
            self.t1 = 0
        x = legs(pn, d, "2Y", "5Y", PAR["pol_size"]) if self.t1 > 0 else (legs(pn, d, "5Y", "2Y", PAR["pol_size"]) if self.t1 < 0 else {})
        x["_gap"], x["_z1"], x["_on"] = gap, z1, float(self.t1)
        return x


class S5PolicyDuration:
    """Tier 2 (the only outright duration position, cap +0.5y): long the 2Y basket vs repo only when the 1y1y gap > 150bp
    AND the 1Y zero is > 25bp above the NBP rate with no hike in 3 months. Exit: 1Y zero back below the NBP rate, gap < 100bp,
    a hike, or a -20bp NAV stop (then locked until the gap has been back below 100bp)."""

    def __init__(self):
        self.on, self.pnl, self.locked = False, 0.0, False

    def __call__(self, pn, d):
        gap, z1 = policy_gap(pn, d)
        hk = _hiked(d)
        if self.on:
            if z1 < 0 or gap < 100 or hk or self.pnl < PAR["t2_stop"]:
                self.on = False
                self.locked = self.pnl < PAR["t2_stop"]
        elif not self.locked and gap > PAR["t2_gap"] and z1 > PAR["t2_z1"] and not hk:
            self.on, self.pnl = True, 0.0
        if self.locked and gap < 100:
            self.locked = False
        x = {t: PAR["t2_size"] * s for t, s in pn.basket(d, "2Y").items()} if self.on else {}
        x["_on"] = float(self.on)
        return x


# ------------------------------------------------------------------ engine
HS_BUCKET = [(3.5, 1.5), (6.5, 1.0), (99.0, 0.75)]  # half bid/offer in bp of yield by years to maturity (x hs multiplier)


def hs_bond(pn, d, t):
    v = pn.px[d].get(t)
    if v is None:  # matured / left the fixing: priced on the previous session
        k = pn.i[d]
        v = pn.px[pn.D[k - 1]].get(t) if k else None
    ttm = v[6] if v else 1.0
    if getattr(pn, "tick_cost", None):  # flat price ticks per side -> bp of yield: ticks x 100 / (dirty x modified duration)
        h = pn.tick_cost * 100.0 / (v[3] * max(v[2], 0.05)) if v else pn.tick_cost
    else:
        h = next(h for lim, h in getattr(pn, "hs_bucket", HS_BUCKET) if ttm < lim)
    if pn.cost_scale:
        sc = pn.cost_scale.get(d[:7])
        if sc:
            h *= sc[0 if ttm < 3.5 else 1 if ttm < 6.5 else 2]
    return h

ALL_SLEEVES = ("rv", "curve", "auction", "monthend", "pol_curve", "pol_dur", "auc10")
CORE_SLEEVES = ("rv", "pol_curve", "pol_dur")  # frozen on Jan-Mar 2026 (the out-of-sample record)
# Adopted 13 Dec 2026 after the 2021-2026 history and in-sample study (INSAMPLE.md): S1 rich/cheap + S5b policy tier + S6
# 10Y auction cycle; S5a dropped (lost over the history). Chosen with hindsight on 2021-2026, so not an out-of-sample result.
ADOPTED_SLEEVES = ("rv", "pol_dur", "auc10")
REJECTED = ("curve", "auction", "monthend")


def make_funcs(rv_kw=None):
    return dict(rv=S1RV(**(rv_kw or {})), curve=S2Curve(), auction=s3_auction, monthend=s4_monthend,
                pol_curve=S5PolicyCurve(), pol_dur=S5PolicyDuration(), auc10=s6_auction10)


LAGGED = {"rv", "curve", "pol_curve", "pol_dur"}


def trade_cost(pn, d, new, old):
    """bp of NAV to move from `old` to `new` (duration-years per bond). With pn.switch_pricing, the purchases and sales done at
    the same close trade as switch packages, which banks quote at the spread of one bond: cost = max(buys, sells), so the
    matched part is paid once and only the unmatched (outright) part pays in full."""
    buy = sell = 0.0
    for t in set(new) | set(old):
        dx = new.get(t, 0.0) - old.get(t, 0.0)
        if dx > 0:
            buy += dx * hs_bond(pn, d, t)
        elif dx < 0:
            sell -= dx * hs_bond(pn, d, t)
    return max(buy, sell) if getattr(pn, "switch_pricing", False) else buy + sell


def run(hs=1.0, start=IS0, end=OOS1, sleeves=CORE_SLEEVES, rv_kw=None, pn=None):
    pn = pn or Panel()
    D = [d for d in pn.D if start <= d <= end]
    funcs = make_funcs(rv_kw)
    pos = {s: {} for s in sleeves + ("lo_fix",)}  # positions held from the previous close (duration-years)
    pending = {s: {} for s in sleeves}            # data-driven targets waiting one session
    rows = []
    for k, d in enumerate(D):
        rec = dict(d=d, tbsp=pn.P["tbsp_tr"].get(d, 0.0) if k else 0.0, sleeves={}, cost={}, meta={})
        # 1) P&L of positions carried from the previous close
        if k:
            dprev = D[k - 1]
            dtau = (dt.date.fromisoformat(d) - dt.date.fromisoformat(dprev)).days / 365.0
            for s in pos:
                pnl = 0.0
                for t, x in pos[s].items():
                    if t not in pn.px[dprev]:
                        continue
                    tr = pn.px[d][t][4] if t in pn.px[d] and pn.px[d][t][4] is not None else 0.0
                    pnl += x / pn.px[dprev][t][2] * (tr - pn.repo[dprev] / 100 * dtau)
                rec["sleeves"][s] = pnl * 1e4  # bp of NAV
            if "pol_dur" in sleeves and funcs["pol_dur"].on:
                funcs["pol_dur"].pnl += rec["sleeves"]["pol_dur"]
        # 2) new targets at this close
        for s in sleeves:
            tgt = funcs[s](pn, d)
            rec["meta"].update({f"{s}{kk}": v for kk, v in tgt.items() if kk.startswith("_")})
            tgt = {kk: v for kk, v in tgt.items() if not kk.startswith("_")}
            if s in LAGGED:
                new, pending[s] = pending[s], tgt
            else:
                new = tgt
            new = {t: v for t, v in new.items() if t in pn.px[d] and abs(v) > 1e-6}
            rec["cost"][s] = trade_cost(pn, d, new, pos[s]) * hs
            pos[s] = new
        # 3) long-only repair at the net level: no bond more than 90% underweight; the excess moves to its bucket
        net = {}
        for s in sleeves:
            for t, v in pos[s].items():
                net[t] = net.get(t, 0.0) + v
        fix = {}
        for t, v in net.items():
            floor = -PAR["longonly_floor"] * pn.tb[d].get(t, 0.0) * pn.px[d][t][2]
            if v < floor - 1e-9:
                need = floor - v
                fix[t] = fix.get(t, 0.0) + need
                bk = bucket_of(pn.px[d][t][6]) or ((0.0, 1.5) if pn.px[d][t][6] < 1.5 else (11.0, 99.0))
                cap = {u: net.get(u, 0.0) + fix.get(u, 0.0) + PAR["longonly_floor"] * pn.tb[d][u] * pn.px[d][u][2]
                       for u in pn.tb[d] if u in pn.px[d] and u != t and bk[0] <= pn.px[d][u][6] < bk[1]}
                cap = {u: c for u, c in cap.items() if c > 0}
                tot = sum(cap.values())
                moved = min(need, tot)  # what the rest of the bucket can still absorb; the remainder is dropped (no shorts)
                for u, c in cap.items():
                    fix[u] = fix.get(u, 0.0) - moved * c / tot
        rec["cost"]["lo_fix"] = 0.0
        pos["lo_fix"] = fix
        for t, v in fix.items():
            net[t] = net.get(t, 0.0) + v
        rec["active_dur"] = sum(net.values())
        rec["mv"] = sum(v / pn.px[d][t][2] for t, v in net.items() if t in pn.px[d])  # overlay market value, share of NAV
        rec["floor_lost"] = sum(fix.values())  # duration the long-only floor could not re-place in the bucket
        rec["gross"] = sum(abs(v) for v in net.values()) / 2
        uw = [(-v) / (pn.tb[d][t] * pn.px[d][t][2]) for t, v in net.items() if v < 0 and pn.tb[d].get(t)]
        rec["max_uw_share"] = max(uw) if uw else 0.0
        rec["short_needed"] = any(v < -1e-6 and not pn.tb[d].get(t) for t, v in net.items())
        rec["pos"] = {s: {t: round(v, 5) for t, v in pos[s].items()} for s in pos}
        rec["net"] = net
        rows.append(rec)
    if rows:  # targets decided at the last close, traded at the next one (the live brief reads these)
        rows[-1]["pending"] = {s: {t: v for t, v in pending[s].items()} for s in sleeves if s in LAGGED}
        rows[-1]["live"] = dict(rv_state=dict(funcs["rv"].state) if "rv" in sleeves else {},
                                pol_dur=dict(on=funcs["pol_dur"].on, pnl=funcs["pol_dur"].pnl, locked=funcs["pol_dur"].locked)
                                if "pol_dur" in sleeves else {})
    # net-level costs (offsetting sleeve trades are not charged twice)
    prev = {}
    for r in rows:
        net = r.pop("net")
        r["net_cost"] = trade_cost(pn, r["d"], net, prev) * hs
        prev = net
    return rows, pn


def stats(rows, lo, hi, key):
    v = [key(r) for r in rows if lo <= r["d"] <= hi]
    if not v:
        return {}
    n = len(v)
    cum, peak, mdd, c = 0.0, 0.0, 0.0, 0.0
    for x in v:
        c += x
        peak = max(peak, c)
        mdd = min(mdd, c - peak)
    m, s = st.mean(v), (st.pstdev(v) if n > 1 else 0.0)
    return dict(n=n, total_bp=sum(v), ann_bp=m * 252, vol_bp=s * math.sqrt(252), ir=(m / s * math.sqrt(252) if s > 0 else None),
                maxdd_bp=mdd, hit=sum(x > 0 for x in v) / n)


def monthly(rows, key):
    out = {}
    for r in rows:
        out.setdefault(r["d"][:7], 0.0)
        out[r["d"][:7]] += key(r)
    return out


PERIODS = {"IS: Sep 2025-Mar 2026 (training)": (IS0, IS1), "Reports window: Jan-Mar 2026": (REP0, IS1),
           "OOS: Apr-Dec 2026": ("2026-04-01", OOS1), "Calendar 2026 to 11 Dec": (REP0, OOS1)}


def summarize(rows, sleeves, periods=None):
    gross = lambda r: sum(r["sleeves"].values())
    alpha = lambda r: gross(r) - r["net_cost"]
    res = {}
    for name, (lo, hi) in (periods or PERIODS).items():
        R = [r for r in rows if lo <= r["d"] <= hi]
        if not R:
            continue
        blk = dict(alpha=stats(rows, lo, hi, alpha), gross=stats(rows, lo, hi, gross),
                   cost_bp=sum(r["net_cost"] for r in R),
                   tbsp_pct=(math.prod(1 + r["tbsp"] for r in R) - 1) * 100,
                   port_pct=(math.prod(1 + r["tbsp"] + alpha(r) / 1e4 for r in R) - 1) * 100,
                   active_dur_avg=st.mean(r["active_dur"] for r in R), active_dur_max=max(abs(r["active_dur"]) for r in R),
                   days_with_duration=sum(abs(r["active_dur"]) > 0.01 for r in R), n_days=len(R),
                   gross_avg=st.mean(r["gross"] for r in R),
                   days_short_needed=sum(r["short_needed"] for r in R), max_uw_share=max(r["max_uw_share"] for r in R))
        blk["sleeves"] = {s: dict(gross=stats(rows, lo, hi, lambda r, s=s: r["sleeves"].get(s, 0.0)),
                                  standalone_cost_bp=sum(r["cost"].get(s, 0.0) for r in R)) for s in sleeves + ("lo_fix",)}
        res[name] = blk
    return res


def rv_grid(pn):
    """Small grid for the RV sleeve, chosen on the training window only (OOS shown for transparency, not used to choose)."""
    out = []
    for a_, b_ in ((1.0, 0.0), (0.0, 1.0), (1.0, 0.5)):
        for E in (2.0, 3.0, 4.0):
            for X in (0.0, 1.0):
                rows, _ = run(sleeves=("rv",), rv_kw=dict(a=a_, b=b_, E=E, X=X), pn=pn)
                sm = summarize(rows, ("rv",))
                k_is, k_oos = "IS: Sep 2025-Mar 2026 (training)", "OOS: Apr-Dec 2026"
                out.append(dict(a=a_, b=b_, E=E, X=X, is_net=sm[k_is]["alpha"]["total_bp"], is_ir=sm[k_is]["alpha"]["ir"],
                                is_cost=sm[k_is]["cost_bp"], oos_net=sm[k_oos]["alpha"]["total_bp"], oos_ir=sm[k_oos]["alpha"]["ir"],
                                oos_cost=sm[k_oos]["cost_bp"]))
    return out


def report(res):
    for name, blk in res.items():
        a = blk["alpha"]
        print(f"\n== {name}: TBSP {blk['tbsp_pct']:+.2f}%  portfolio {blk['port_pct']:+.2f}%  alpha {a['total_bp']:+.0f}bp "
              f"(ann {a['ann_bp']:+.0f}bp, TE {a['vol_bp']:.0f}bp, IR {(a['ir'] or 0):.2f}, maxDD {a['maxdd_bp']:.0f}bp) costs {blk['cost_bp']:.0f}bp "
              f"| active dur avg {blk['active_dur_avg']:+.3f} max {blk['active_dur_max']:.2f} on {blk['days_with_duration']}/{blk['n_days']}d "
              f"| gross {blk['gross_avg']:.2f} | short-needed {blk['days_short_needed']} max UW {blk['max_uw_share']:.0%}")
        for s, v in blk["sleeves"].items():
            g = v["gross"]
            print(f"   {s:9} gross {g['total_bp']:+6.1f}bp ann {g['ann_bp']:+6.1f} vol {g['vol_bp']:5.1f} IR {(g['ir'] or 0):+.2f}  standalone cost {v['standalone_cost_bp']:.1f}bp")


def main():
    hs = float(sys.argv[sys.argv.index("--hs") + 1]) if "--hs" in sys.argv else 1.0
    pn = Panel()
    grid = rv_grid(pn) if "--grid" in sys.argv else None
    if grid:
        print("RV grid (chosen on IS net):")
        for g in sorted(grid, key=lambda g: -g["is_net"]):
            print(f"  a={g['a']} b={g['b']} E={g['E']} X={g['X']}: IS net {g['is_net']:+6.1f}bp IR {(g['is_ir'] or 0):+.2f} cost {g['is_cost']:5.1f} | OOS net {g['oos_net']:+6.1f}bp IR {(g['oos_ir'] or 0):+.2f} cost {g['oos_cost']:5.1f}")
    rows, _ = run(hs=hs, sleeves=CORE_SLEEVES, pn=pn)
    res = summarize(rows, CORE_SLEEVES)
    report(res)
    # rejected ideas, run standalone for the record
    rej_rows, _ = run(hs=hs, sleeves=REJECTED, pn=pn)
    rejected = summarize(rej_rows, REJECTED)
    dn_rows, _ = run(hs=hs, sleeves=("rv", "pol_curve"), pn=pn)
    dur_neutral = summarize(dn_rows, ("rv", "pol_curve"))
    print("\n-- duration-neutral only (rv + pol_curve):", {k: (round(v["alpha"]["total_bp"], 1), round(v["alpha"]["ir"] or 0, 2)) for k, v in dur_neutral.items()})
    print("\n-- rejected sleeves (standalone):")
    for name, blk in rejected.items():
        print(" ", name, {s: (round(v["gross"]["total_bp"], 1), round(v["standalone_cost_bp"], 1)) for s, v in blk["sleeves"].items() if s != "lo_fix"})
    ad_rows, _ = run(hs=hs, sleeves=ADOPTED_SLEEVES, pn=pn)
    adopted = summarize(ad_rows, ADOPTED_SLEEVES)
    pn_u = Panel(cost_profile="user")
    adopted_user = summarize(run(hs=hs, sleeves=ADOPTED_SLEEVES, pn=pn_u)[0], ADOPTED_SLEEVES)
    print("\n-- adopted mix (S1 + S5b + S6) net bp / IR, model | user costs:",
          {k: (round(v["alpha"]["total_bp"], 1), round(v["alpha"]["ir"] or 0, 2), round(adopted_user[k]["alpha"]["total_bp"], 1))
           for k, v in adopted.items()})
    sens = {}
    for h in (0.5, 2.0):
        r2, _ = run(hs=h, sleeves=CORE_SLEEVES, pn=pn)  # same positions, costs x h
        sens[str(h)] = {k: v["alpha"] for k, v in summarize(r2, CORE_SLEEVES).items()}
        print("cost multiplier", h, {k: round(x["total_bp"], 1) for k, x in sens[str(h)].items()})
    out = dict(params=PAR, hs=hs, hs_bucket=HS_BUCKET, summary=res, rejected=rejected, duration_neutral_only=dur_neutral, cost_sensitivity=sens, rv_grid=grid,
               adopted=dict(sleeves=ADOPTED_SLEEVES, model_costs=adopted, user_costs=adopted_user,
                            last_positions=ad_rows[-1]["pos"], last_date=ad_rows[-1]["d"]),
               daily=[dict(d=r["d"], tbsp=r["tbsp"], sleeves=r["sleeves"], net_cost=r["net_cost"], active_dur=r["active_dur"],
                           gross=r["gross"], meta=r["meta"]) for r in rows],
               monthly={s: monthly(rows, lambda r, s=s: r["sleeves"].get(s, 0.0)) for s in CORE_SLEEVES + ("lo_fix",)} |
                       {"cost": monthly(rows, lambda r: -r["net_cost"]), "tbsp": monthly(rows, lambda r: r["tbsp"] * 1e4)},
               last_positions=rows[-1]["pos"], last_date=rows[-1]["d"])
    p = ROOT / "data" / "strategy" / "backtest.json"
    p.write_text(json.dumps(out, indent=1, default=float))
    print("wrote", p)


if __name__ == "__main__":
    main()
