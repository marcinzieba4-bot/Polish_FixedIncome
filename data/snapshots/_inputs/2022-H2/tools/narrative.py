"""Dated commentary inputs for the July-December 2022 reports.

  python narrative.py validate <file> [<file> ...]   check month files (2022-MM.json) or core.json
  python narrative.py preview <research dir> <report date>   print the commentary fields one report would get
build_replay.py calls load() once and apply() for every report; apply() reads only entries published by 23:59 Warsaw
on the evening before the report date and raises if anything later slips through.
See ../narrative/README.md for the format.
"""
import datetime as dt
import json
import pathlib
import re
import sys

TOPICS = {"mpc_decision", "mpc_comment", "cpi", "core_inflation", "gdp", "macro_data", "projection", "fiscal", "funding",
          "supply", "rating", "bank_view", "market", "other"}
CORE_TOPICS = {"core_market"}
CAL_TYPES = {"MPC", "CB", "Data", "Auction", "Supply", "Rating", "Index", "Cash flow", "Retail", "Fiscal", "Holiday", "Other"}
COUNTRIES = ["Poland", "Euro area", "United States", "United Kingdom", "Czechia", "Hungary", "Romania"]
TONES = {"avoid", "wait", "go"}
NEEDS = {"mpc_decision": ("nbp_reference",), "cpi": ("cpi", "period"), "core_inflation": ("core", "period"),
         "gdp": ("gdp_yoy", "period"), "market": ("session",)}
PUBLISHED = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d(:\d\d)?\+0[12]:00$")
DAY = re.compile(r"^\d{4}-\d\d-\d\d$")
MON = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
TXT_DATE = re.compile(r"(?<![\d.])(\d{1,2})(?:\s*[-–]\s*\d{1,2})?\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?(?:\s+(\d{4}))?(?!\d)", re.I)
ISO_DATE = re.compile(r"(?<!\d)(\d{4})-(\d\d)-(\d\d)(?!\d)")
HINDSIGHT = re.compile(r"\b(turned out|in hindsight|eventually|ultimately|would later|later proved|proved to be|the last hike|"
                       r"final hike|end of the (hiking )?cycle was confirmed|as it turned)\b", re.I)


def text_dates(text, ref):
    """Calendar dates named in a text; a day-month without a year is read in the year that puts it nearest to ref."""
    out = []
    for m in TXT_DATE.finditer(text):
        day, mon, year = int(m.group(1)), MON[m.group(2)[:3].lower()], m.group(3)
        try:
            if year:
                out.append(dt.date(int(year), mon, day))
            else:
                cands = [dt.date(y, mon, day) for y in (ref.year - 1, ref.year, ref.year + 1)]
                out.append(min(cands, key=lambda c: abs((c - ref).days)))
        except ValueError:
            pass
    for m in ISO_DATE.finditer(text):
        try:
            out.append(dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3))))
        except ValueError:
            pass
    return out


def check_item(it, errors, warnings, topics, month=None, where=""):
    tag = f"{where}{it.get('id', '?')}"
    for k in ("id", "published", "topic", "text", "source"):
        if not it.get(k):
            errors.append(f"{tag}: missing {k}")
    if errors and errors[-1].startswith(tag):
        return
    if not PUBLISHED.match(it["published"]):
        errors.append(f"{tag}: published must look like 2022-07-07T15:32:00+02:00")
        return
    pub = dt.datetime.fromisoformat(it["published"])
    if it["topic"] not in topics:
        errors.append(f"{tag}: unknown topic {it['topic']}")
    if month and it["published"][:7] != month and not (it.get("context") and it["published"][:7] < month):
        errors.append(f"{tag}: published {it['published'][:10]} is outside {month} (context items must be earlier and marked)")
    if not re.match(r"^https?://", it["source"]):
        errors.append(f"{tag}: source must be a URL")
    if len(it["text"]) > 400:
        errors.append(f"{tag}: text longer than 400 characters")
    if it["topic"] in ("mpc_comment", "bank_view") and not it.get("speaker"):
        errors.append(f"{tag}: {it['topic']} needs speaker")
    for k in NEEDS.get(it["topic"], ()):
        if (it.get("data") or {}).get(k) is None:
            errors.append(f"{tag}: data.{k} required for {it['topic']}")
    if it["topic"] == "market":
        s = (it.get("data") or {}).get("session", "")
        if not DAY.match(s) or s > it["published"][:10]:
            errors.append(f"{tag}: data.session must be a date on or before published")
    later = [d for d in text_dates(it["text"], pub.date()) if d > pub.date()]
    if later and not it.get("forward_reference"):
        errors.append(f"{tag}: text names {', '.join(map(str, later))} after published; reword or add forward_reference")
    if HINDSIGHT.search(it["text"]):
        errors.append(f"{tag}: hindsight wording '{HINDSIGHT.search(it['text']).group(0)}'")
    if it.get("time_unknown") and not it["published"][11:16] == "23:59":
        warnings.append(f"{tag}: time_unknown items should use 23:59")


def check_calendar(events, errors, where=""):
    for i, e in enumerate(events):
        tag = f"{where}calendar[{i}] {e.get('date', '?')} {e.get('title', '')[:30]}"
        for k in ("date", "type", "title", "announced", "source_date"):
            if not e.get(k):
                errors.append(f"{tag}: missing {k}")
        if not (DAY.match(e.get("date", "")) and DAY.match(e.get("announced", ""))):
            errors.append(f"{tag}: date and announced must be YYYY-MM-DD")
            continue
        if e["announced"] > e["date"]:
            errors.append(f"{tag}: announced after the event date")
        if e.get("type") not in CAL_TYPES:
            errors.append(f"{tag}: unknown type {e.get('type')}")
        if e.get("withdrawn") and not (DAY.match(e["withdrawn"]) and e["withdrawn"] >= e["announced"]):
            errors.append(f"{tag}: withdrawn must be a date on or after announced")


def validate(path):
    path = pathlib.Path(path)
    d = json.loads(path.read_text())
    errors, warnings = [], []
    if path.name == "core.json":
        for i, s in enumerate(d.get("states", [])):
            tag = f"states[{i}] {s.get('country')} {s.get('published', '')[:10]}"
            for k in ("country", "published", "bank", "rate_disp", "last", "next", "stance", "tone", "source"):
                if s.get(k) in (None, ""):
                    errors.append(f"{tag}: missing {k}")
            if s.get("country") not in COUNTRIES:
                errors.append(f"{tag}: country must be one of {COUNTRIES}")
            if not PUBLISHED.match(s.get("published", "")):
                errors.append(f"{tag}: bad published")
            if s.get("tone") not in TONES:
                errors.append(f"{tag}: tone must be avoid, wait or go")
            if not isinstance(s.get("rate"), (int, float)):
                errors.append(f"{tag}: rate must be a number")
        for c in COUNTRIES:
            first = [s for s in d.get("states", []) if s.get("country") == c and s.get("published", "") <= "2022-06-30T23:59:59+02:00"]
            if not first:
                errors.append(f"{c}: no state as of 30 Jun 2022")
        for i, s in enumerate(d.get("cpi", [])):
            tag = f"cpi[{i}] {s.get('country')} {s.get('published', '')[:10]}"
            if s.get("country") not in COUNTRIES or not PUBLISHED.match(s.get("published", "")) or not isinstance(s.get("v"), (int, float)) \
                    or not s.get("m") or not s.get("source"):
                errors.append(f"{tag}: needs country, published, numeric v, m, source")
        for it in d.get("items", []):
            check_item(it, errors, warnings, CORE_TOPICS, where="items/")
        check_calendar(d.get("calendar", []), errors)
    else:
        month = d.get("month")
        if not (month and re.match(r"^2022-(0[7-9]|1[0-2])$", month) and path.stem == month):
            errors.append("month must be 2022-07 ... 2022-12 and match the file name")
        ids = [it.get("id") for it in d.get("items", [])]
        dup = sorted({i for i in ids if ids.count(i) > 1})
        if dup:
            errors.append(f"duplicate ids: {dup[:10]}")
        for it in d.get("items", []):
            check_item(it, errors, warnings, TOPICS, month)
        check_calendar(d.get("calendar", []), errors)
        topics = {}
        for it in d.get("items", []):
            topics[it.get("topic")] = topics.get(it.get("topic"), 0) + 1
        warnings.append(f"items by topic: {dict(sorted(topics.items()))}; calendar events: {len(d.get('calendar', []))}")
    return errors, warnings


WARSAW_SUMMER_END = dt.datetime(2022, 10, 30, 3, 0)
HOLIDAY_NAMES = {"2022-08-15": "Assumption Day", "2022-11-01": "All Saints' Day", "2022-11-11": "Independence Day",
                 "2022-12-26": "Second Day of Christmas"}
CORE_ORDER = COUNTRIES
CB_SHORT = {"Poland": "NBP", "Euro area": "ECB", "United States": "Fed", "United Kingdom": "BoE", "Czechia": "CNB",
            "Hungary": "MNB", "Romania": "NBR"}


def published_at(stamp):
    return dt.datetime.fromisoformat(stamp)


def info_end(info):
    """23:59:59 Warsaw on the information cutoff day, as an aware datetime."""
    day = dt.date.fromisoformat(info)
    offset = 1 if dt.datetime(day.year, day.month, day.day, 23, 59) >= WARSAW_SUMMER_END else 2
    return dt.datetime(day.year, day.month, day.day, 23, 59, 59, tzinfo=dt.timezone(dt.timedelta(hours=offset)))


def dm(day):
    d = day if isinstance(day, dt.date) else dt.date.fromisoformat(str(day)[:10])
    return f"{d.day} {d:%b}"


def dmy(day):
    d = day if isinstance(day, dt.date) else dt.date.fromisoformat(str(day)[:10])
    return f"{d.day} {d:%b %Y}"


def sentence(text):
    text = text.strip()
    return text if text.endswith((".", "!", "?")) else text + "."


def dated(it, with_speaker=True):
    """An item as printed: 'Speaker (D Mon): text.' or 'text (D Mon).'"""
    body = sentence(it["text"])
    if with_speaker and it.get("speaker"):
        return f"{it['speaker']} ({dm(it['published'])}): {body}"
    return f"{body[:-1]} ({dm(it['published'])})."


def load(root):
    """All commentary inputs under <root>/narrative, or None when there are none."""
    nd = pathlib.Path(root) / "narrative"
    months = sorted(nd.glob("2022-[01][0-9].json"))
    if not months:
        return None
    items, calendar = [], []
    for p in months:
        errors, _ = validate(p)
        if errors:
            raise ValueError(f"{p}: {errors[:3]}")
        d = json.loads(p.read_text())
        items += d.get("items", [])
        calendar += d.get("calendar", [])
    core = {}
    if (nd / "core.json").is_file():
        errors, _ = validate(nd / "core.json")
        if errors:
            raise ValueError(f"core.json: {errors[:3]}")
        core = json.loads((nd / "core.json").read_text())
        items += core.get("items", [])
        calendar += core.get("calendar", [])
    for it in items:
        it["_at"] = published_at(it["published"])
    items.sort(key=lambda it: it["_at"])
    states = sorted(core.get("states", []), key=lambda s: published_at(s["published"]))
    cpi = sorted(core.get("cpi", []), key=lambda s: published_at(s["published"]))
    return dict(items=items, calendar=calendar, states=states, cpi=cpi)


KEY_TERMS = ("press conference", "minutes", "inflation report", "projection", "core inflation", "cpi", "hicp", "gdp", "pmi",
             "wage", "employment", "industrial", "retail", "ppi", "construction", "balance of payments", "current account",
             "switch", "buyback", "budget", "decision")


def is_decision(e):
    """An MPC (or central-bank) rate decision, judged from the title: not minutes, a press conference or a non-decision meeting."""
    title = e["title"].lower()
    return bool(re.search(r"(?<!non-)(?<!non )decision", title)) and not any(k in title for k in ("minutes", "conference", "without rate"))


def event_key(e):
    """Same day, same type and the same main subject = the same event, whatever the wording of the title."""
    title = e["title"].lower()
    term = next((k for k in KEY_TERMS if k in title), None)
    if term == "decision" and not is_decision(e):
        term = None
    if e["type"] == "Auction":
        issuer = "bgk" if "bgk" in title else "mof"
        term = f"{issuer} {'switch' if 'switch' in title else 'buyback' if 'buyback' in title else 'sale'}"
    return (e["date"], e["type"], term or title)


def distinct(events):
    """One entry per event (event_key), keeping the entry that was public earliest, sorted by date."""
    best = {}
    for e in sorted(events, key=lambda e: (e["announced"], e["title"])):
        best.setdefault(event_key(e), e)
    return sorted(best.values(), key=lambda e: (e["date"], e["type"], e["title"]))


def latest(items, topic, end, since=None, n=1, where=None):
    pool = [it for it in items if it["topic"] == topic and it["_at"] <= end and (since is None or it["_at"] >= since)
            and (where is None or where(it))]
    return pool[-n:]


def apply(fact, inputs, report, cutoff, info, fra_row=None, wibor=None, settle=None, holidays=()):
    """Add the commentary fields to one report's facts; only entries published by the information cutoff are read."""
    end = info_end(info)
    R, C = dt.date.fromisoformat(report), dt.date.fromisoformat(cutoff)
    items = [it for it in inputs["items"] if it["_at"] <= end]
    used = []

    def take(lst):
        used.extend(lst)
        return lst

    def window(days):
        return end - dt.timedelta(days=days)

    # ---- calendar: events already public by the cutoff, from the report date over the next two weeks
    live = [e for e in inputs["calendar"] if e["announced"] <= info and not (e.get("withdrawn") and e["withdrawn"] <= info)]
    events = [dict(date=e["date"], type=e["type"], title=e["title"], note=e.get("note", ""), source_date=e["source_date"])
              for e in distinct(live) if report <= e["date"] <= (R + dt.timedelta(days=13)).isoformat()]
    upcoming_mpc = sorted((e for e in live if e["type"] == "MPC" and e["date"] >= report and is_decision(e)), key=lambda e: e["date"])
    next_mpc = upcoming_mpc[0]["date"] if upcoming_mpc else None

    # ---- policy
    policy = fact.setdefault("policy", {})
    # the latest meeting: its headline decision item plus the last statement point published the same day
    recent = latest(items, "mpc_decision", end, since=window(75), n=50)
    meeting = [it for it in recent if recent[-1]["_at"] - it["_at"] <= dt.timedelta(hours=36)]
    statement = [it for it in meeting[1:] if it["_at"].date() == meeting[0]["_at"].date()] or meeting[1:]
    decision = take(meeting[:1] + statement[-1:])
    last_decision = latest(items, "mpc_decision", end)
    if last_decision:
        rate = last_decision[-1]["data"]["nbp_reference"]
        if policy.get("nbp_reference") is not None and abs(policy["nbp_reference"] - rate) > 1e-9:
            raise ValueError(f"{report}: NBP reference {policy['nbp_reference']} in market facts vs {rate} in commentary inputs")
        policy["nbp_reference"] = rate
    if next_mpc:
        policy["next_mpc_label"] = "MPC: decision today" if next_mpc == report else f"MPC next: {dm(next_mpc)}"
    fra = (fra_row or {})
    w3 = (wibor or {}).get("3m")
    parts = []
    if fra.get("9x12") is not None and w3 is not None:
        strip = ", ".join(f"{k} {fra[k]:.2f}" for k in ("1x4", "3x6", "6x9", "9x12") if fra.get(k) is not None)
        bp = round((fra["9x12"] - w3) * 100)
        move = f"roughly {abs(bp)}bp of NBP {'hikes' if bp > 0 else 'cuts'}" if bp else "no net NBP move"
        parts.append(f"FRAs at the {dm(C)} close ({strip} vs WIBOR 3M {w3:.2f}) price {move} within 12 months.")
    elif policy.get("pricing_text"):
        parts.append(policy["pricing_text"])
    parts += [dated(it) for it in decision]
    comments = take(latest(items, "mpc_comment", end, since=window(21), n=2))
    parts += [dated(it) for it in comments]
    if parts:
        policy["pricing_text"] = " ".join(parts)
    soon = [e for e in events if e["date"] <= (R + dt.timedelta(days=6)).isoformat() and e["type"] in ("MPC", "Data", "CB", "Auction", "Rating", "Fiscal")]
    if soon:
        policy["risk_text"] = "Due in the next week: " + "; ".join(f"{e['title']} ({dm(e['date'])})" for e in soon[:6]) + "."

    # ---- macro
    macro = fact.setdefault("macro", {})
    cpi = take(latest(items, "cpi", end))
    core_cpi = take(latest(items, "core_inflation", end, since=window(70)))
    if cpi:
        c = cpi[-1]
        m = f"{c['data']['period']} (GUS, {dm(c['published'])})"
        if core_cpi:
            m += f"; core {core_cpi[-1]['data']['core']}% ({core_cpi[-1]['data']['period']})"
        old = macro.get("cpi", {}).get("v")
        if old is not None and abs(old - c["data"]["cpi"]) > 1e-9:
            print(f"warning {report}: CPI {old} in market facts vs {c['data']['cpi']} in commentary inputs", file=sys.stderr)
        macro["cpi"] = {"v": c["data"]["cpi"], "m": m}
    nbp_proj = re.compile(r"\bNBP\b.*\bprojection|\bprojection\b.*\bNBP\b|Inflation Report", re.I)
    proj = take(latest(items, "projection", end, since=window(150), where=lambda it: bool(nbp_proj.search(it["text"]))))
    proj += take(latest(items, "projection", end, since=window(60), where=lambda it: not nbp_proj.search(it["text"])))
    proj.sort(key=lambda it: it["_at"])
    gdp = take(latest(items, "gdp", end, since=window(120)))
    if proj or gdp:
        macro["projection_text"] = " ".join(dated(it) for it in proj + gdp)
    fiscal = take(latest(items, "fiscal", end, since=window(60), n=2))
    if fiscal:
        macro["fiscal_text"] = " ".join(dated(it) for it in fiscal)
    funding = take(latest(items, "funding", end, since=window(45), n=2))
    rating = take(latest(items, "rating", end, since=window(120)))
    if funding or rating:
        macro["fiscal_risk_text"] = " ".join(dated(it) for it in funding + rating)
    back = []  # the MPC decision is already in pricing_text
    if cpi:
        back.append(dated(cpi[-1]))
    back += [dated(it) for it in take(latest(items, "macro_data", end, since=window(7), n=2))]
    back += [dated(it) for it in take(latest(items, "other", end, since=window(7), n=1))]
    session = take(latest(items, "market", end, where=lambda it: it["data"]["session"] == cutoff)) or \
        take(latest(items, "market", end, since=window(4)))
    back += [f"{dm(it['data']['session'])} session: {sentence(it['text'])}" for it in session]
    back += [dated(it) for it in take(latest(items, "bank_view", end, since=window(14), n=1))]
    if back:
        macro["backdrop_text"] = " ".join(back)

    # ---- calendar texts
    cal = fact.setdefault("calendar", {})
    cal["events"] = events[:18]
    supply = take(latest(items, "supply", end, since=window(35), n=3))
    if supply:
        cal["plan_text"] = " ".join(dated(it) for it in supply)
    auctions = [(e["date"], e["title"]) for e in distinct(live) if e["type"] == "Auction"
                and report <= e["date"] <= (R + dt.timedelta(days=21)).isoformat()]
    timing = []
    if auctions:
        timing.append("Next MoF auctions: " + "; ".join(f"{title} ({dm(day)})" for day, title in auctions[:3]) + ".")
    if next_mpc:
        timing.append("Next MPC decision: " + ("today." if next_mpc == report else f"{dm(next_mpc)}."))
    if timing:
        cal["timing_text"] = " ".join(timing)

    # ---- central banks
    states = {}
    for s in inputs["states"]:
        if published_at(s["published"]) <= end:
            states[s["country"]] = s
    if states:
        pol = {}
        for country in CORE_ORDER:
            s = states.get(country)
            if not s:
                continue
            row = {k: s.get(k, "") for k in ("bank", "rate", "rate_disp", "last", "next", "stance", "tone", "pricing")}
            if country == "Poland" and fra.get("9x12") is not None and w3 is not None:
                bp = round((fra["9x12"] - w3) * 100)
                row["pricing"] = f"FRAs ~{abs(bp)}bp of {'hikes' if bp > 0 else 'cuts'} within 12M ({dm(C)} close)" if bp else f"FRAs price no net move ({dm(C)} close)"
            pol[country] = row
        fact["core_policy"] = pol
        peer_cpi = {}
        if cpi:
            peer_cpi["Poland"] = {"v": cpi[-1]["data"]["cpi"], "m": cpi[-1]["data"]["period"]}
        for s in inputs["cpi"]:
            if published_at(s["published"]) <= end and s["country"] != "Poland":
                peer_cpi[s["country"]] = {"v": s["v"], "m": s["m"]}
        fact["core_cpi"] = {c: peer_cpi[c] for c in CORE_ORDER if c in peer_cpi}
        last_moves = ", ".join(f"{CB_SHORT[c]} {dm(states[c]['published'])}" for c in CORE_ORDER if c in states)
        fact["core_policy_note"] = ("Real rate = policy rate − latest CPI. Fed rate = midpoint of the range. Sources: NBP/MPC, ECB, Fed, BoE, CNB, "
                                    "MNB, NBR press releases; CPI releases of GUS, Eurostat, BLS, ONS, CZSO, KSH, INS published by the info "
                                    f"cut-off (latest decisions: {last_moves}). Market pricing is quoted with its own date.")
        regime = "; ".join(f"the {CB_SHORT[c]} at {states[c]['rate_disp']}%" for c in CORE_ORDER if c in states)
        core_items = take(latest(items, "core_market", end, since=window(7), n=2))
        fact["core_text"] = f"Policy rates as known on {dm(info)}: {regime}. " + " ".join(dated(it) for it in core_items)
        fact["core_text"] = fact["core_text"].strip()

    # ---- settlement
    if settle:
        s = settle if isinstance(settle, dt.date) else dt.date.fromisoformat(str(settle))
        skipped = [C + dt.timedelta(days=k) for k in range(1, (s - C).days) if (C + dt.timedelta(days=k)).weekday() < 5
                   and (C + dt.timedelta(days=k)) in set(holidays)]
        fact["settlement_note"] = f"T+2 = {dmy(s)}" + (" (no session on " + ", ".join(
            f"{dmy(d)}" + (f", {HOLIDAY_NAMES[d.isoformat()]}" if d.isoformat() in HOLIDAY_NAMES else "") for d in skipped) + ")" if skipped else "")

    # ---- audit and guard
    late = [it["id"] for it in used if it["_at"] > end]
    if late:
        raise ValueError(f"{report}: entries published after the cutoff: {late}")
    groups = (("NBP rates, MPC decisions and comments", ("mpc_decision", "mpc_comment")),
              ("CPI, core CPI, GDP, macro data, projections", ("cpi", "core_inflation", "gdp", "macro_data", "projection")),
              ("Budget, financing and MoF supply", ("fiscal", "funding", "supply")),
              ("Ratings, bank views, session recap, other", ("rating", "bank_view", "market", "other")),
              ("Core markets", ("core_market",)))
    for name, topics in groups:
        g = [it for it in used if it["topic"] in topics]
        if g:
            newest = max(g, key=lambda it: it["_at"])
            fact.setdefault("audit", []).append(dict(
                input=name, as_of=dmy(newest["published"]), published=newest["published"][:16].replace("T", " "),
                source=newest["source"], note=f"{len(g)} dated items, each published by {dmy(info)} 23:59 Warsaw; ids in narrative_ids."))
    if events:
        fact.setdefault("audit", []).append(dict(input="Event calendar", as_of=f"schedule as known on {dmy(info)}",
                                                 published=max(e["announced"] for e in live),
                                                 source="narrative calendar entries",
                                                 note=f"Scheduled events for the two weeks from the report date; each listed only once its date was public."))
    if states:
        newest = max((s for s in states.values()), key=lambda s: published_at(s["published"]))
        fact.setdefault("audit", []).append(dict(input="Central banks (ECB, Fed, BoE, CNB, MNB, NBR), peer CPI",
                                                 as_of=dmy(newest["published"]), published=newest["published"][:16].replace("T", " "),
                                                 source=newest["source"], note="Latest decision of each bank and latest CPI release published by the cutoff."))
    fact["narrative_ids"] = sorted({it["id"] for it in used})
    return fact


def main():
    if len(sys.argv) == 4 and sys.argv[1] == "preview":
        inputs = load(sys.argv[2])
        R = dt.date.fromisoformat(sys.argv[3])
        snap = pathlib.Path(sys.argv[2]).parents[1] / sys.argv[3] / "facts.json"
        base = json.loads(snap.read_text()) if snap.is_file() else {}
        cutoff = base.get("market_cutoff", (R - dt.timedelta(days=1)).isoformat())
        fact = apply({k: v for k, v in base.items() if k in ("policy", "macro")}, inputs, R.isoformat(), cutoff,
                     (R - dt.timedelta(days=1)).isoformat())
        print(json.dumps({k: v for k, v in fact.items() if k != "audit"}, indent=1, ensure_ascii=False))
        return
    if len(sys.argv) < 3 or sys.argv[1] != "validate":
        sys.exit(__doc__)
    bad = 0
    for p in sys.argv[2:]:
        errors, warnings = validate(p)
        print(f"== {p}: {len(errors)} errors")
        for e in errors[:200]:
            print("  ERROR", e)
        for w in warnings:
            print("  note", w)
        bad += bool(errors)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
