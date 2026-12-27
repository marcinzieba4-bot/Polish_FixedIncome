"""Build a point-in-time snapshot directory from the previous one plus a day spec.

Usage: python src/pit_snapshot.py PREV_DIR OUT_DIR DAY_SPEC.json RAW_DIR
  RAW_DIR holds bondspot_YYYYMMDD.json (fetch_bondspot.py), hist.json (fetch_history.py, may run past the
  cut-off: it is truncated here) and core_YYYYMMDD.json (fetch_core_asof.py for the cut-off).
  DAY_SPEC holds the hand-collected, dated inputs: wibor, polstr, irs, fra, euribor, pribor, bubor, fx, fpc,
  pap, mof_ops_add, policy, facts (see README "Point-in-time reports").
  Years without POLSTR (e.g. 2021): "polstr": null -> the overnight row uses WIBOR O/N and the NZ basis is not touched.
  MoF operations live in mof_operations.json (older snapshots: mof_operations_2025H2.json; whichever exists is kept).

Point-in-time rules applied here:
  * BondSpot pages show the CURRENT TBSP level -> dropped (bondspot and history);
  * history and core series are cut at the market cut-off; SOFR (published T+1 at 08:00 New York time, i.e.
    after the Warsaw pre-open on the report date) is cut at the day before the cut-off;
  * repo funding = nominal-weighted special repo starting within one day and lasting <= 3 days, from the
    BondSpot session of the cut-off date; with no special repo trade: GC repo, else WIBOR T/N (O/N), labelled.
"""
import datetime as dt
import json
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
MOF_FILES = ("mof_operations.json", "mof_operations_2025H2.json")  # generic name first; the 2026 series uses the old one
STATIC = ["bonds_static.json", "index_portfolios.json", "floaters.json", "market_inputs.json",
          "core_inputs.json", "quasi_inputs.json", "facts.json"]
DEFAULT_HEDGE_NOTE = "With NBP cuts priced, the FX-implied PLN rate is likely below WIBOR 1Y, so these pickups are probably an upper bound"


def mof_file(d):
    """Name of the MoF-operations file inside snapshot folder d (generic name preferred, old name accepted)."""
    d = pathlib.Path(d)
    return next((n for n in MOF_FILES if (d / n).exists()), MOF_FILES[0])


def dmy(d):
    d = dt.date.fromisoformat(d) if isinstance(d, str) else d
    return f"{d.day} {d:%b %Y}"


def load(p):
    return json.loads(pathlib.Path(p).read_text())


def dump(p, o, indent=1):
    pathlib.Path(p).write_text(json.dumps(o, indent=indent, ensure_ascii=False))


def ensure_replicas(ip, bonds, windows=((1, 3), (1, 4))):
    """Years without published bucket indices (2021: TBSP.Index only): add rule-based replicas "TBSP 1-3Y bucket" /
    "TBSP 1-4Y bucket" = TBSP constituents with 1-3 / 1-4 years to maturity at the effective date, TBSP units.
    No-op when the file already has a bucket index (GPWB-B1Y3Y ...) or replicas."""
    ix = ip["indices"]
    if "TBSP.Index" not in ix or any(re.search(r"\d+Y\d+Y", k) or v.get("window") for k, v in ix.items()):
        return False
    mat = {b["ticker"]: dt.date.fromisoformat(b["maturity"]) for b in bonds}
    eff = dt.date.fromisoformat(ip["effective"])
    tb = ix["TBSP.Index"]["units"]
    ttm = lambda t: ((mat.get(t) or dt.date(2000 + int(t[4:6]), int(t[2:4]), 25)) - eff).days / 365.25
    new = {}
    for lo, hi in windows:
        new[f"TBSP-R{lo}Y{hi}Y"] = dict(label=f"TBSP {lo}-{hi}Y bucket (replica)", replica=True, window=[lo, hi],
                                        rule=f"Rule-based replica, not a published index: TBSP.Index constituents with {lo}-{hi} years to maturity at the {dmy(eff)} change, TBSP units",
                                        official=dict(ytm=None, mac_dur=None, mod_dur=None, maturity=None, coupon=None, n=None, value_mln=None),
                                        units={t: u for t, u in tb.items() if lo <= ttm(t) <= hi})
    ip["indices"] = {**new, **ix}
    return True


def repo_stats(repo, fallback=None):
    """fallback: (rate, label) used when the session has no repo trade at all (e.g. WIBOR T/N)."""
    def start_len(t):
        a, b = (int(x) for x in t.split("/"))
        return a, b - a
    spec = [(r, *start_len(r["term"])) for r in repo if not r["name"].startswith("GC")]
    gc = [r for r in repo if r["name"].startswith("GC")]
    short = [r for r, s, n in spec if s <= 1 and n <= 3]
    rule = "special repo starting within one day, <= 3 days"
    if not short:  # e.g. a Friday with only forward-starting trades: use the nearest start
        s0 = min((s for _, s, _ in spec), default=None)
        short = [r for r, s, n in spec if s == s0 and n <= 3] if s0 is not None else []
        rule = f"nearest-start special repo (start T+{s0})"
        if not short and s0 is not None:  # e.g. Easter, thin days: only longer trades at the nearest start
            n0 = min(n for _, s, n in spec if s == s0)
            short = [r for r, s, n in spec if s == s0 and n == n0]
            rule = f"nearest-start, shortest special repo (start T+{s0}, {n0} days; no trade of <= 3 days)"
    w = lambda rs: sum(r["avg"] * r["nominal_mln"] for r in rs) / sum(r["nominal_mln"] for r in rs) if rs else None
    term = [r["avg"] for r, s, n in spec if n > 3]
    funding = w(short)
    if funding is None:  # no special repo trade at all on the cut-off session: GC, else the money-market fallback
        if gc:
            funding, rule = w(gc), "GC repo (no special repo trade on the session)"
        elif fallback and fallback[0] is not None:
            funding, rule = fallback[0], f"{fallback[1]} (no repo trade on the session)"
        else:
            raise SystemExit("no repo trade on the cut-off session and no WIBOR T/N or O/N in the spec")
    return dict(funding=funding, rule=rule, n_short=len(short), gc=w(gc), gc_terms=sorted({r["term"] for r in gc}),
                term_lo=min(term) if term else None, term_hi=max(term) if term else None)


def main(prev, out, spec_path, raw):
    prev, out, raw = pathlib.Path(prev), pathlib.Path(out), pathlib.Path(raw)
    S = load(spec_path)
    C, R, I = S["market_cutoff"], S["report_date"], S["info_cutoff"]
    Cs = C.replace("-", "")
    out.mkdir(parents=True, exist_ok=True)
    for f in STATIC:
        shutil.copy(prev / f, out / f)
    MOF = mof_file(prev)
    shutil.copy(prev / MOF, out / MOF)
    import refresh_master_rows as rmr  # lazy: it imports seed_snapshot, which imports this module
    qmaster = rmr.master_for(load(out / "quasi_inputs.json"), C)
    if qmaster:  # 2020-21 master: bonds and floaters alive as of C/I (new lines enter, matured ones leave, coupons in force)
        for fn, fun in (("bonds_static.json", lambda x: rmr.refresh_bonds(x, qmaster, C)), ("floaters.json", lambda x: rmr.refresh_floaters(x, qmaster, C, I))):
            x, ch = fun(load(out / fn))
            if ch:
                dump(out / fn, x)
                print(f"{fn}:", "; ".join(ch))
    if S.get("index_portfolios"):  # periodic index change took effect since the previous snapshot
        shutil.copy(S["index_portfolios"], out / "index_portfolios.json")
    IPX = load(out / "index_portfolios.json")
    if ensure_replicas(IPX, load(out / "bonds_static.json")["bonds"]):
        dump(out / "index_portfolios.json", IPX)
    if S.get("bonds_static_add"):  # new fixed-rate line, first seen in the BondSpot fixing of the cut-off
        BS = load(out / "bonds_static.json")
        have = {b["ticker"] for b in BS["bonds"]}
        new = [b for b in S["bonds_static_add"]["bonds"] if b["ticker"] not in have]
        BS["bonds"] = sorted(BS["bonds"] + new, key=lambda b: b["maturity"])
        BS["_source"] += " " + S["bonds_static_add"]["note"]
        dump(out / "bonds_static.json", BS)

    # 1) BondSpot close of C, TBSP level dropped
    B = load(raw / f"bondspot_{Cs}.json")
    assert B["date"] == C and B["quotes_date"] == C, (B["date"], B["quotes_date"])
    B["tbsp_index"] = None
    B["_note"] = "tbsp_index removed: BondSpot fixing page shows the CURRENT index level regardless of date (look-ahead)"
    dump(out / f"bondspot_{Cs}.json", B)

    # 2) fixing history <= C, TBSP level dropped
    H = {d: {k: (None if k == "_tbsp" else v) for k, v in row.items()} for d, row in load(raw / "hist.json").items() if d <= C}
    assert max(H) == C, max(H)
    (out / "fixing_history.json").write_text(json.dumps(dict(sorted(H.items())), indent=0))

    # 3) core curves <= C, SOFR < C, PAP block from the spec
    K = load(raw / f"core_{Cs}.json")
    assert K["cutoff"] == C
    K["sofr"] = {d: v for d, v in K["sofr"].items() if d < C}
    K["pap"] = S["pap"]
    dump(out / "core_rates.json", K)
    ust = K["ust"][max(d for d in K["ust"] if d <= C)]

    # 4) market inputs
    M = load(out / "market_inputs.json")
    M["asof"] = C
    M["policy"].update(S.get("policy", {}))
    w = S["wibor"]
    fb = (w["tn"], "WIBOR T/N") if w.get("tn") is not None else ((w["on"], "WIBOR O/N") if w.get("on") is not None else None)
    rp = repo_stats(B["repo"], fb)
    mm = M["money_market"]
    if w.get("on") is not None:
        on_label = f"WIBOR O/N {w['on']:.2f}"
    else:  # WIBOR/WIBID O/N and S/W are no longer fixed after 30 Sep 2026: show the latest usable POLSTR instead
        ps = S.get("polstr") or {}
        on_label = (f"POLSTR {ps['value']:.2f} ({dmy(ps['date'])}); " if ps.get("value") is not None else "") + "WIBOR O/N discontinued after 30 Sep 2026"
    mm.update(wibor_1m=w["1m"], wibor_3m=w["3m"], wibor_6m=w["6m"], wibor_1y=w["1y"], wibor_on=w.get("on"),
              overnight_label=on_label, funding_rate=round(rp["funding"], 3), repo_special_on=round(rp["funding"], 3),
              repo_gc=round(rp["gc"], 3) if rp["gc"] else None)
    lab = f"special {rp['funding']:.2f}" if rp["n_short"] else f"{rp['rule'].split(' (')[0]} {rp['funding']:.2f}"
    if rp["term_lo"] is not None:
        lab += f", term {rp['term_lo']:.2f}-{rp['term_hi']:.2f}" if rp["term_hi"] != rp["term_lo"] else f", term {rp['term_lo']:.2f}"
    lab += f", GC {rp['gc']:.2f}" if rp["gc"] else ", no GC trade"
    mm["repo_label"] = lab
    mm["source"] = (f"WIBOR fixings of {dmy(C)} (GPW Benchmark delayed data); repo from the Treasury BondSpot Poland session of {dmy(C)}. "
                    f"Funding = nominal-weighted {rp['rule']} ({rp['funding']:.2f}%).")
    irs = S["irs"]
    M["irs"].update(pillars={k: v for k, v in irs["pillars"].items() if v is not None}, asof=f"{dmy(C)} close",
                    source=(f"PLN IRS vs 6M WIBOR at the {dmy(C)} close: {irs['src_label']} (table headed {irs['header']}; only the {dmy(C)} levels are used). "
                            f"{irs.get('side_note', 'Bid side, so roughly 1-2bp below mid.')} {irs.get('missing_note', '')} PCHIP interpolation through 6M WIBOR and the pillars; beyond 10Y extrapolated.").replace("  ", " "),
                    short_source=f"PLN IRS at the {dmy(C)} close ({irs.get('short', 'LSEG bid via Erste')}), WIBOR fixings {dmy(C)}")
    sub = [f for f in B["fixing"] if f["ticker"][:2] in ("OK", "PS", "DS") and (dt.date(2000 + int(f["ticker"][4:6]), int(f["ticker"][2:4]), 25) - dt.date.fromisoformat(C)).days < 365 and f["fix_yld"]]
    if not sub:  # no fixed-rate line inside a year: use the fixed-rate line(s) inside 18 months
        sub = [f for f in B["fixing"] if f["ticker"][:2] in ("OK", "PS", "DS", "WS") and (dt.date(2000 + int(f["ticker"][4:6]), int(f["ticker"][2:4]), 25) - dt.date.fromisoformat(C)).days < 548 and f["fix_yld"]]
    anchor = sum(f["fix_yld"] for f in sub) / len(sub)
    M["curve"]["front_anchor"]["rate"] = round(anchor, 3)
    M["curve"]["source"] = (f"NSS zero curve fitted to BondSpot closing fixings of {dmy(C)}; front end anchored at a 3M zero of {anchor:.2f}% = average of sub-1Y fixed POLGB yields ("
                            + ", ".join(f"{f['ticker']} {f['fix_yld']:.2f}%" for f in sub) + ").")
    dump(out / "market_inputs.json", M)

    # 5) floaters: coupon resets, POLSTR basis (only where POLSTR exists)
    FL = load(out / "floaters.json")
    p = S.get("polstr") or None
    for tk, upd in S.get("floaters_update", {}).items():  # coupon resets (MoF rate notices) once the new period has started
        FL["floaters"].setdefault(tk, {}).update(upd)   # setdefault: a new WZ line can enter with its full record
    if S.get("cpi_scenarios"):  # linker CPI scenarios (2nd = central) replaced once a new projection/forecast is published
        FL["cpi_scenarios"] = S["cpi_scenarios"]
        if S.get("cpi_scenarios_note"):  # ... and the "scenarios: ..." clause of the sources note with it
            FL["_sources"] = re.sub(r"scenarios: .*?(?= Coupons in force|$)", lambda m: "scenarios: " + S["cpi_scenarios_note"], FL.get("_sources", ""), count=1, flags=re.S)
    if p and p.get("value") is not None:
        FL["polstr_basis"] = round(w["6m"] - p["value"], 3)
        FL["basis_note"] = (f"WIBOR 6M {w['6m']:.2f}% ({dmy(C)}) minus POLSTR {p['value']:.2f}% (index date {dmy(p['date'])}, published the next business day; "
                            f"later index dates are published after the report time and are not used); running NZ period assumed at {FL['nz_running']:.2f}% compounded POLSTR")
    else:
        p = None
    dump(out / "floaters.json", FL)

    # 6) core inputs: money, CIP hedge rates, 1Y IBORs
    CI = load(out / "core_inputs.json")
    e, sofr = S["euribor"], K["sofr"][max(K["sofr"])]
    est_days = [d for d in (K.get("estr") or {}) if d <= C]
    if est_days:
        estr = K["estr"][max(est_days)]
    else:  # empty €STR series in the raw file: carry the previous snapshot's value, labelled
        estr = (CI.get("money") or {}).get("EUR", {}).get("estr")
        print(f"WARNING {R}: no €STR <= {C} in core_{Cs}.json; carrying the previous snapshot's €STR {estr}", file=sys.stderr)
        CI["estr_note"] = f"€STR missing in the fetch for {dmy(C)}: previous snapshot value carried"
    CI["money"] = {"EUR": {"3m": e["3m"], "6m": e["6m"], "12m": e["12m"], "estr": estr}, "USD": {"3m": ust["3 Mo"], "sofr": sofr}}
    eur1y = round(e["12m"] * 365 / 360, 3)
    # closing sentence of the hedge method: spec "hedge_note", else carried from the previous snapshot
    m_prev = re.search(r"1Y T-bill -?[\d.]+%\)\. (.+)$", (CI.get("hedge_rates_1y") or {}).get("method", ""), re.S)
    hedge_note = S.get("hedge_note") or (m_prev.group(1) if m_prev else DEFAULT_HEDGE_NOTE)
    # a missing 1Y fixing (WIBOR 1Y discontinued from 22 Dec 2026; PRIBOR published with a lag) is replaced by the spec's
    # labelled fallback (the last fixing published by the build), and the substitution is stated in the notes
    ib_notes = []
    w1y = w["1y"]
    if w1y is None:
        fbw = S["wibor_1y_fallback"]
        w1y = fbw["value"]
        ib_notes.append(fbw["note"])
    pr1y = S["pribor"]["1y"]
    if pr1y is None:
        fbp = S["pribor_fallback"]
        pr1y = fbp["1y"]
        ib_notes.append(fbp["note"])
    CI.pop("ibor_1y_note", None)
    if ib_notes:
        CI["ibor_1y_note"] = " ".join(ib_notes)
    CI["hedge_rates_1y"] = {"PLN": w1y, "EUR": eur1y, "USD": ust["1 Yr"],
                            "method": (f"no market forward points were found, so hedges use covered interest parity on 1Y fixings of {dmy(C)} (WIBOR 1Y {w1y:.2f}%, "
                                       f"EURIBOR 12M {e['12m']:.3f}% ACT/360, 1Y T-bill {ust['1 Yr']:.2f}%). "
                                       + (f"{ib_notes[0]} " if w["1y"] is None else "") + f"{hedge_note}")}
    CI["ibor_1y"] = {"PLN": w1y, "EUR": eur1y, "CZK": round(pr1y * 365 / 360, 3), "HUF": round(S["bubor"]["12m"] * 365 / 360, 3), "USD": ust["1 Yr"]}
    dump(out / "core_inputs.json", CI)

    # 7) quasi inputs: Catalyst closes
    Q = load(out / "quasi_inputs.json")
    if qmaster:  # 2020-21 master: lines issued/listed by C enter, amounts as published by I (prices from the fpc block below)
        Q, qch = rmr.refresh_quasi(Q, qmaster, C, I)
        if qch:
            print("quasi rows:", "; ".join(qch))
    old_label = dmy(load(prev / "market_inputs.json")["asof"])
    for row in Q["fixed"]:
        x = S["fpc"].get(row[0])
        if not x:
            continue
        if not x.get("traded", True) and (x.get("last_trade_date") is None or x.get("close") is None):  # never traded on Catalyst yet
            row[5], row[6] = None, "no Catalyst trade yet"
            continue
        row[5] = x["close"]
        if x.get("traded", True):
            row[6] = f"Catalyst close {dmy(C)}" + (f" on {x['vol']:g} bond{'s' if x['vol'] != 1 else ''} (stale: treat as indicative)" if x.get("vol") is not None and x["vol"] < 10 else "")
        else:
            row[6] = f"no trade on {dmy(C)}; last Catalyst close {dmy(x['last_trade_date'])} (stale: treat as indicative)"
    for row in Q.get("floaters", []):  # quasi floaters: [ticker, coupon_desc, maturity, outstanding_bn, price]
        x = S["fpc"].get(row[0])
        if x:
            row[4] = x["close"]
    for k in ("lede", "sources"):
        Q[k] = Q[k].replace(old_label, dmy(C))
    if S.get("quasi_lede"):
        Q["lede"] = S["quasi_lede"]
    if S.get("quasi_takeaways"):
        Q["takeaways_html"] = S["quasi_takeaways"]
    dump(out / "quasi_inputs.json", Q)

    # 8) MoF operations
    ops = load(out / MOF)
    ops += [o for o in S.get("mof_ops_add", []) if o["date"] <= C and o not in ops]
    dump(out / MOF, sorted(ops, key=lambda o: o["date"]))

    # 9) facts: dates, overrides, standard audit rows
    F = load(out / "facts.json")
    F.update(report_date=R, market_cutoff=C, info_cutoff=I, settlement_note=S.get("settlement_note", ""))
    for k, v in S.get("facts", {}).items():
        if isinstance(v, dict) and isinstance(F.get(k), dict) and not v.get("_replace"):
            F[k].update(v)
        else:
            F[k] = v.get("_value", v) if isinstance(v, dict) and v.get("_replace") else v
    F["calendar"]["events"] = [ev for ev in F["calendar"]["events"] if ev["date"] >= R]
    auto = {
        "POLGB prices & yields": dict(as_of=f"{dmy(C)} close", published=dmy(C), note="TBSP.Index level dropped: the page shows the current value."),
        "PLN IRS curve": dict(as_of=f"{dmy(C)} close", published=irs["published"], source=irs["src_label"], note=irs.get("audit_note", "Only the cut-off-day levels are used.")),
        "WIBOR, POLSTR": (dict(as_of=f"{dmy(C)} (WIBOR); {dmy(p['date'])} (POLSTR)", published=f"{dmy(C)} (fixings)", source="GPW Benchmark delayed data",
                               note=f"POLSTR index dates after {dmy(p['date'])} are published after the report time and are not used.") if p else
                          dict(as_of=dmy(C), published=f"{dmy(C)} (fixings)", source=w.get("source_label", "GPW Benchmark (WIBOR/WIBID fixings)"),
                               note=w.get("audit_note", "WIBOR O/N, T/N, S/W and 1M-1Y fixings of the cut-off day."))),
        "FRA strip": dict(as_of=f"{dmy(C)} close", published=irs["published"], source=irs["src_label"], note=""),
        "Fixing history (auction study, charts)": dict(as_of=f"{dmy(min(H))} - {dmy(C)}"),
        "Bund curve, UST curve, €STR, SOFR": dict(as_of=f"{dmy(C)} (SOFR {dmy(max(K['sofr']))})", published=f"<= {dmy(R)} pre-open",
                                                  source=f"Bundesbank BBSIS, US Treasury, ECB, NY Fed (observations <= {dmy(C)}; SOFR < {dmy(C)}: it is published T+1 at 08:00 New York time)"),
        "EURIBOR, PRIBOR, BUBOR": dict(as_of=f"{dmy(C)} (BUBOR {dmy(S['bubor']['date'])})", published="fixing dates", source="EMMI via Bundesbank; CNB; MNB"),
        "Cross-country yields": dict(as_of=S["pap"]["date"], published=S["pap"].get("published", ""),
                                     source=S["pap"].get("source", "PAP/Bloomberg table on strefainwestorow.pl; US from the US Treasury curve"),
                                     note=S["pap"].get("audit_note", "Rows carrying live quotes from the report morning are excluded.")),
        "BGK FPC prices & plans": dict(as_of=dmy(C), published="Catalyst daily", note="; ".join(f"{t}: {'no trade' if not x.get('traded', True) else 'vol ' + format(x['vol'], 'g')}" for t, x in S["fpc"].items())),
    }
    auto["WIBOR"] = auto["WIBOR, POLSTR"]  # a snapshot without POLSTR may name the row just "WIBOR"
    for a in F["audit"]:
        if a["input"] in auto:
            a.update(auto[a["input"]])
    if qmaster:  # engine-generated as_of of the index-portfolio / WZ-coupon rows follows the snapshot (audit_updates still win)
        rmr.refresh_audit(F, load(out / "index_portfolios.json"), FL, C)
    for a in F["audit"]:
        if a["input"] in S.get("audit_updates", {}):
            a.update(S["audit_updates"][a["input"]])
    for k in set(S.get("audit_updates", {})) - {a["input"] for a in F["audit"]}:
        print(f"WARNING {R}: audit_updates['{k}'] matches no audit row (rows: {', '.join(a['input'] for a in F['audit'])})", file=sys.stderr)
    F["audit"] = [a for a in F["audit"] if not a["input"].startswith("New facts")]
    nf = S.get("new_facts_audit")
    if nf:
        F["audit"].insert(len(F["audit"]) - 1, nf)
    dump(out / "facts.json", F)
    print("snapshot", out, "| funding", round(rp["funding"], 3), rp["rule"], "| GC", rp["gc"], "| anchor", round(anchor, 3), "| polstr basis", FL.get("polstr_basis"))


if __name__ == "__main__":
    main(*sys.argv[1:5])
