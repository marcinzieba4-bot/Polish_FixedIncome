"""Dated commentary inputs for the 2023-2025 retrospective reports (src/build_retrospective.py).

  python src/narrative.py validate <file> [<file> ...]   check month files (YYYY-MM.json) or core files (core*.json)
  python src/narrative.py preview <year> <report date>   print the commentary one report would get

A year's inputs live in data/snapshots/_inputs/<year>/narrative/: one file per month (<year>-MM.json) and core.json.
The format is the one of the July-December 2022 inputs (data/snapshots/_inputs/2022-H2/narrative/README.md), and
data/snapshots/_inputs/<year>/narrative/README.md describes the year. compose() reads only entries published by
23:59 Warsaw time on the evening before the report date, and raises if anything later reaches a report.
"""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path
import re
import sys
from zoneinfo import ZoneInfo

WARSAW = ZoneInfo("Europe/Warsaw")
TOPICS = {"mpc_decision", "mpc_comment", "cpi", "core_inflation", "gdp", "macro_data", "projection", "fiscal", "funding",
          "supply", "rating", "bank_view", "market", "other"}
CORE_TOPICS = {"core_market"}
CAL_TYPES = {"MPC", "CB", "Data", "Auction", "Supply", "Rating", "Index", "Cash flow", "Retail", "Fiscal", "Holiday",
             "Politics", "Other"}
COUNTRIES = ["Poland", "Euro area", "United States", "United Kingdom", "Czechia", "Hungary", "Romania"]
TONES = {"avoid", "wait", "go"}
NEEDS = {"mpc_decision": ("nbp_reference",), "cpi": ("cpi", "period"), "core_inflation": ("core", "period"),
         "gdp": ("gdp_yoy", "period"), "market": ("session",)}
PUBLISHED = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d(:\d\d)?\+0[12]:00$")
DAY = re.compile(r"^\d{4}-\d\d-\d\d$")
MON = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
TXT_DATE = re.compile(r"(?<![\d.])(\d{1,2})(?:\s*[-–]\s*\d{1,2})?\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?"
                      r"(?:\s+(\d{4}))?(?!\d)", re.I)
ISO_DATE = re.compile(r"(?<!\d)(\d{4})-(\d\d)-(\d\d)(?!\d)")
HINDSIGHT = re.compile(r"\b(turned out|in hindsight|eventually|ultimately|would later|later proved|proved to be|the last hike|"
                       r"final hike|the last cut|final cut|end of the (hiking |easing )?cycle was confirmed|as it turned)\b", re.I)
CB_SHORT = {"Poland": "NBP", "Euro area": "ECB", "United States": "Fed", "United Kingdom": "BoE", "Czechia": "CNB",
            "Hungary": "MNB", "Romania": "NBR"}


def at(stamp):
    return dt.datetime.fromisoformat(stamp)


def warsaw_offset_ok(stamp):
    t = at(stamp)
    return t.utcoffset() == t.astimezone(WARSAW).utcoffset()


def info_end(info):
    """23:59:59 Warsaw time on the information cutoff day."""
    d = dt.date.fromisoformat(info)
    return dt.datetime(d.year, d.month, d.day, 23, 59, 59, tzinfo=WARSAW)


def folder_year(path):
    """The report year of a file in data/snapshots/_inputs/<year>/narrative/, or None elsewhere."""
    name = Path(path).resolve().parent.parent.name
    return int(name) if re.fullmatch(r"\d{4}", name) else None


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
    missing = [k for k in ("id", "published", "topic", "text", "source") if not it.get(k)]
    if missing:
        errors.append(f"{tag}: missing {', '.join(missing)}")
        return
    if not PUBLISHED.match(it["published"]):
        errors.append(f"{tag}: published must look like 2023-07-06T15:32:00+02:00")
        return
    if not warsaw_offset_ok(it["published"]):
        errors.append(f"{tag}: {it['published']} does not carry the Warsaw UTC offset of that date")
    pub = at(it["published"])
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
    if it.get("time_unknown") and it["published"][11:16] != "23:59":
        warnings.append(f"{tag}: time_unknown items should use 23:59")


def check_calendar(events, errors, where=""):
    for i, e in enumerate(events):
        tag = f"{where}calendar[{i}] {e.get('date', '?')} {e.get('title', '')[:30]}"
        missing = [k for k in ("date", "type", "title", "announced", "source_date") if not e.get(k)]
        if missing:
            errors.append(f"{tag}: missing {', '.join(missing)}")
        if not (DAY.match(e.get("date", "")) and DAY.match(e.get("announced", ""))):
            errors.append(f"{tag}: date and announced must be YYYY-MM-DD")
            continue
        if e["announced"] > e["date"]:
            errors.append(f"{tag}: announced after the event date")
        if e.get("type") not in CAL_TYPES:
            errors.append(f"{tag}: unknown type {e.get('type')}")
        if e.get("source") and not re.match(r"^https?://", e["source"]):
            errors.append(f"{tag}: source must be a URL")
        if e.get("withdrawn") and not (DAY.match(e["withdrawn"]) and e["withdrawn"] >= e["announced"]):
            errors.append(f"{tag}: withdrawn must be a date on or after announced")


def validate(path):
    path = Path(path)
    d = json.loads(path.read_text())
    errors, warnings = [], []
    year = folder_year(path)
    if path.name.startswith("core"):
        start = f"{year - 1}-12-31T23:59:59+01:00" if year else None
        for i, s in enumerate(d.get("states", [])):
            tag = f"states[{i}] {s.get('country')} {s.get('published', '')[:10]}"
            for k in ("country", "published", "bank", "rate_disp", "last", "next", "stance", "tone", "source"):
                if s.get(k) in (None, ""):
                    errors.append(f"{tag}: missing {k}")
            if s.get("country") not in COUNTRIES:
                errors.append(f"{tag}: country must be one of {COUNTRIES}")
            if not PUBLISHED.match(s.get("published", "")):
                errors.append(f"{tag}: bad published")
            elif not warsaw_offset_ok(s["published"]):
                errors.append(f"{tag}: published does not carry the Warsaw UTC offset of that date")
            if s.get("tone") not in TONES:
                errors.append(f"{tag}: tone must be avoid, wait or go")
            if not isinstance(s.get("rate"), (int, float)):
                errors.append(f"{tag}: rate must be a number")
        if start and d.get("states"):
            for c in COUNTRIES:
                if not any(s.get("country") == c and PUBLISHED.match(s.get("published", "")) and at(s["published"]) <= at(start)
                           for s in d["states"]):
                    errors.append(f"{c}: no state as of {start[:10]}")
        for i, s in enumerate(d.get("cpi", [])):
            tag = f"cpi[{i}] {s.get('country')} {s.get('published', '')[:10]}"
            if s.get("country") not in COUNTRIES or not PUBLISHED.match(s.get("published", "")) \
                    or not isinstance(s.get("v"), (int, float)) or not s.get("m") or not s.get("source"):
                errors.append(f"{tag}: needs country, published, numeric v, m, source")
            elif not warsaw_offset_ok(s["published"]):
                errors.append(f"{tag}: published does not carry the Warsaw UTC offset of that date")
        ids = [it.get("id") for it in d.get("items", [])]
        dup = sorted({i for i in ids if ids.count(i) > 1})
        if dup:
            errors.append(f"duplicate ids: {dup[:10]}")
        for it in d.get("items", []):
            check_item(it, errors, warnings, CORE_TOPICS, where="items/")
        check_calendar(d.get("calendar", []), errors)
        warnings.append(f"states: {len(d.get('states', []))}; cpi: {len(d.get('cpi', []))}; items: {len(d.get('items', []))}; "
                        f"calendar events: {len(d.get('calendar', []))}")
    else:
        month = d.get("month", "")
        if not (re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", month) and path.stem == month and (year is None or month[:4] == str(year))):
            errors.append("month must be YYYY-MM, match the file name and lie in the folder's year")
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
        sessions = sorted({(it.get("data") or {}).get("session") for it in d.get("items", []) if it.get("topic") == "market"} - {None})
        warnings.append(f"items by topic: {dict(sorted(topics.items()))}; calendar events: {len(d.get('calendar', []))}; "
                        f"sessions with a market recap: {len(sessions)}")
    return errors, warnings


def load(folder):
    """All commentary inputs in <folder> (a year's narrative directory), or None when it holds no month files."""
    folder = Path(folder)
    months = sorted(p for p in folder.glob("[0-9][0-9][0-9][0-9]-[01][0-9].json"))
    if not months:
        return None
    items, calendar, core = [], [], {}
    for p in months:
        errors, _ = validate(p)
        if errors:
            raise ValueError(f"{p}: {errors[:3]}")
        d = json.loads(p.read_text())
        items += d.get("items", [])
        calendar += d.get("calendar", [])
    if (folder / "core.json").is_file():
        errors, _ = validate(folder / "core.json")
        if errors:
            raise ValueError(f"core.json: {errors[:3]}")
        core = json.loads((folder / "core.json").read_text())
        items += core.get("items", [])
        calendar += core.get("calendar", [])
    ids = [it["id"] for it in items]
    if len(ids) != len(set(ids)):
        raise ValueError(f"{folder}: duplicate ids across files: {sorted({i for i in ids if ids.count(i) > 1})[:10]}")
    items = [dict(it, _at=at(it["published"])) for it in items]
    items.sort(key=lambda it: (it["_at"], it["id"]))
    states = sorted(core.get("states", []), key=lambda s: (at(s["published"]), s["country"]))
    cpi = sorted(core.get("cpi", []), key=lambda s: (at(s["published"]), s["country"]))
    return dict(items=items, calendar=calendar, states=states, cpi=cpi)


KEY_TERMS = ("press conference", "minutes", "inflation report", "projection", "core inflation", "cpi", "hicp", "gdp", "pmi",
             "wage", "employment", "industrial", "retail", "ppi", "construction", "balance of payments", "current account",
             "payroll", "switch", "buyback", "budget", "election", "decision")


def is_decision(e):
    """A rate decision, judged from the title: not minutes, a press conference or a meeting without a decision."""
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


def dm(day):
    d = day if isinstance(day, dt.date) else dt.date.fromisoformat(str(day)[:10])
    return f"{d.day} {d:%b}"


def dmy(day):
    d = day if isinstance(day, dt.date) else dt.date.fromisoformat(str(day)[:10])
    return f"{d.day} {d:%b %Y}"


def sentence(text):
    text = text.strip()
    return text if text.endswith((".", "!", "?")) else text + "."


def dated(it):
    """An item as printed: 'Speaker (D Mon): text.' or 'text (D Mon).'"""
    body = sentence(it["text"])
    if it.get("speaker"):
        return f"{it['speaker']} ({dm(it['published'])}): {body}"
    return f"{body[:-1]} ({dm(it['published'])})."


def latest(items, topic, end, since=None, n=1, where=None):
    pool = [it for it in items if it["topic"] == topic and it["_at"] <= end and (since is None or it["_at"] >= since)
            and (where is None or where(it))]
    return pool[-n:]


def fra_move(rate):
    """Basis points of NBP moves the 9x12 FRA prices against spot 3M WIBOR (positive = hikes)."""
    return round((rate["fra_9x12"] - rate["wibor_3m"]) * 100)


def compose(inputs, report, cutoff, info, rate=None, nbp_rate=None):
    """The commentary of one report from the entries published by 23:59 Warsaw on the information cutoff day.

    rate is the dated swap bulletin the report uses (FRA strip and 3M WIBOR) and nbp_rate the reference rate in effect
    at the market close; both are checked against the commentary inputs. Returns texts, tables, audit rows and the ids
    of every item used."""
    end = info_end(info)
    R = dt.date.fromisoformat(report)
    items = [it for it in inputs["items"] if it["_at"] <= end]
    used, out = [], {"report": report}

    def take(lst):
        used.extend(lst)
        return lst

    def window(days):
        return end - dt.timedelta(days=days)

    # calendar: events public by the cutoff (and not withdrawn by then), from the report date over two weeks
    live = [e for e in inputs["calendar"] if e["announced"] <= info and not (e.get("withdrawn") and e["withdrawn"] <= info)]
    unique = distinct(live)
    out["events"] = [dict(date=e["date"], type=e["type"], title=e["title"], note=e.get("note", ""), source_date=e["source_date"],
                          source=e.get("source", "")) for e in unique if report <= e["date"] <= (R + dt.timedelta(days=13)).isoformat()][:18]
    upcoming = sorted((e for e in live if e["type"] == "MPC" and e["date"] >= report and is_decision(e)), key=lambda e: e["date"])
    next_mpc = upcoming[0]["date"] if upcoming else None
    out["next_mpc"] = next_mpc

    # policy and rate expectations
    # the latest meeting within 75 days: its headline decision (first item) and its latest statement point
    recent = latest(items, "mpc_decision", end, since=window(75), n=50)
    meeting = [it for it in recent if recent[-1]["_at"] - it["_at"] <= dt.timedelta(hours=36)]
    statement = [it for it in meeting[1:] if it["_at"].date() == meeting[0]["_at"].date()] or meeting[1:]
    decision = take(meeting[:1] + statement[-1:])
    last_decision = latest(items, "mpc_decision", end)
    if last_decision:
        decided = last_decision[-1]["data"]["nbp_reference"]
        settled = (dt.date.fromisoformat(cutoff) - last_decision[-1]["_at"].date()).days >= 2
        if nbp_rate is not None and settled and abs(decided - nbp_rate) > 1e-9:
            raise ValueError(f"{report}: NBP reference {nbp_rate} at the close vs {decided} decided on {last_decision[-1]['published'][:10]}")
        out["nbp_decided"] = decided
    parts = []
    if rate and rate.get("fra_9x12") is not None and rate.get("wibor_3m") is not None:
        fra = rate.get("fra") or {}
        strip = ", ".join(f"{k} {fra[k]:.2f}" for k in ("1x4", "3x6", "6x9", "9x12") if fra.get(k) is not None) \
            or f"9x12 {rate['fra_9x12']:.2f}"
        bp = fra_move(rate)
        move = f"roughly {abs(bp)}bp of NBP {'hikes' if bp > 0 else 'cuts'}" if bp else "no net NBP move"
        parts.append(f"FRAs quoted on {dm(rate['asof'])} ({strip} vs WIBOR 3M {rate['wibor_3m']:.2f}) price {move} within 12 months.")
    parts += [dated(it) for it in decision]
    parts += [dated(it) for it in take(latest(items, "mpc_comment", end, since=window(21), n=2))]
    if parts:
        out["pricing_text"] = " ".join(parts)
    soon = [e for e in out["events"] if e["date"] <= (R + dt.timedelta(days=6)).isoformat()
            and e["type"] in ("MPC", "Data", "CB", "Auction", "Rating", "Fiscal", "Politics")]
    if soon:
        out["risk_text"] = "Due in the next week: " + "; ".join(f"{e['title']} ({dm(e['date'])})" for e in soon[:6]) + "."

    # macro
    cpi = take(latest(items, "cpi", end))
    core_cpi = take(latest(items, "core_inflation", end, since=window(70)))
    if cpi:
        c = cpi[-1]
        out["cpi"] = dict(v=c["data"]["cpi"], period=c["data"]["period"], published=c["published"],
                          core=core_cpi[-1]["data"]["core"] if core_cpi else None,
                          core_period=core_cpi[-1]["data"]["period"] if core_cpi else None)
    nbp_proj = re.compile(r"\bNBP\b.*\bprojection|\bprojection\b.*\bNBP\b|Inflation Report", re.I)
    proj = take(latest(items, "projection", end, since=window(150), where=lambda it: bool(nbp_proj.search(it["text"]))))
    proj += take(latest(items, "projection", end, since=window(60), where=lambda it: not nbp_proj.search(it["text"])))
    proj.sort(key=lambda it: it["_at"])
    gdp = take(latest(items, "gdp", end, since=window(120)))
    if proj or gdp:
        out["projection_text"] = " ".join(dated(it) for it in proj + gdp)
    fiscal = take(latest(items, "fiscal", end, since=window(60), n=2))
    if fiscal:
        out["fiscal_text"] = " ".join(dated(it) for it in fiscal)
    funding = take(latest(items, "funding", end, since=window(45), n=2))
    rating = take(latest(items, "rating", end, since=window(120)))
    if funding or rating:
        out["fiscal_risk_text"] = " ".join(dated(it) for it in funding + rating)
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
        out["backdrop_text"] = " ".join(back)

    # supply and timing
    supply = take(latest(items, "supply", end, since=window(35), n=3))
    if supply:
        out["plan_text"] = " ".join(dated(it) for it in supply)
    auctions = [(e["date"], e["title"]) for e in unique if e["type"] == "Auction" and report <= e["date"] <= (R + dt.timedelta(days=21)).isoformat()]
    timing = []
    if auctions:
        timing.append("Next MoF auctions: " + "; ".join(f"{title} ({dm(day)})" for day, title in auctions[:3]) + ".")
    if next_mpc:
        timing.append("Next MPC decision: " + ("today." if next_mpc == report else f"{dm(next_mpc)}."))
    if timing:
        out["timing_text"] = " ".join(timing)

    # central banks and core markets
    states = {}
    for s in inputs["states"]:
        if at(s["published"]) <= end:
            states[s["country"]] = s
    if states:
        table = []
        peer_cpi = {}
        if cpi:
            peer_cpi["Poland"] = dict(v=cpi[-1]["data"]["cpi"], m=cpi[-1]["data"]["period"], published=cpi[-1]["published"])
        for s in inputs["cpi"]:
            if at(s["published"]) <= end and s["country"] != "Poland":
                peer_cpi[s["country"]] = dict(v=s["v"], m=s["m"], published=s["published"])
        for country in COUNTRIES:
            s = states.get(country)
            if not s:
                continue
            row = {k: s.get(k, "") for k in ("bank", "rate", "rate_disp", "last", "next", "stance", "tone", "pricing", "published", "source")}
            row["country"] = country
            if country == "Poland" and rate and rate.get("fra_9x12") is not None:
                bp = fra_move(rate)
                row["pricing"] = (f"FRAs ~{abs(bp)}bp of {'hikes' if bp > 0 else 'cuts'} within 12M ({dm(rate['asof'])})" if bp
                                  else f"FRAs price no net move ({dm(rate['asof'])})")
            row["cpi"] = peer_cpi.get(country)
            table.append(row)
        out["central_banks"] = table
        regime = "; ".join(f"the {CB_SHORT[c]} at {states[c]['rate_disp']}%" for c in COUNTRIES if c in states)
        core_items = take(latest(items, "core_market", end, since=window(7), n=2))
        out["core_text"] = (f"Policy rates as known on {dm(info)}: {regime}. " + " ".join(dated(it) for it in core_items)).strip()

    # guard and audit
    late = [it["id"] for it in used if it["_at"] > end]
    if late:
        raise ValueError(f"{report}: entries published after the cutoff: {late}")
    audit = []
    groups = (("NBP rates, MPC decisions and comments", ("mpc_decision", "mpc_comment")),
              ("CPI, core CPI, GDP, macro data, projections", ("cpi", "core_inflation", "gdp", "macro_data", "projection")),
              ("Budget, financing and MoF supply", ("fiscal", "funding", "supply")),
              ("Ratings, bank views, session recap, other", ("rating", "bank_view", "market", "other")),
              ("Core markets", ("core_market",)))
    for name, topics in groups:
        g = [it for it in used if it["topic"] in topics]
        if g:
            newest = max(g, key=lambda it: it["_at"])
            audit.append((name, newest["published"][:10], newest["source"],
                          f"{len(g)} dated items, each published by {dmy(info)} 23:59 Warsaw time (latest {newest['published'][11:16]} on "
                          f"{dm(newest['published'])})"))
    if states:
        newest = max(states.values(), key=lambda s: at(s["published"]))
        audit.append(("Central banks and peer CPI", newest["published"][:10], newest["source"],
                      "Latest decision of each bank and latest CPI release published by the cutoff"))
    out["audit"] = audit
    out["ids"] = sorted({it["id"] for it in used})
    return out


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ("validate", "preview"):
        sys.exit(__doc__)
    if sys.argv[1] == "preview":
        source = Path(__file__).resolve().parents[1] / "data/snapshots/_inputs" / sys.argv[2]
        inputs = load(source / "narrative")
        report = sys.argv[3]
        cutoff = json.loads((source / "sessions.json").read_text())["report_market_cutoffs"][report]
        info = (dt.date.fromisoformat(report) - dt.timedelta(days=1)).isoformat()
        out = compose(inputs, report, cutoff, info)
        print(json.dumps({k: v for k, v in out.items() if k != "audit"}, indent=1, ensure_ascii=False, default=str))
        return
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
