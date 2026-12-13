"""Extract pre-open PAP/Bloomberg tables and admit corroborated European closes.

Usage: python pap.py START_R END_R CACHE_DIR OUTPUT_JSON
Dates are ISO calendar dates. Run for July through December with the project venv.
The output maps report date to a core_rates.pap-compatible object. The next
edition proves row dating via its 1D column and contributes no report value.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
import json
from pathlib import Path
import re
import time

from bs4 import BeautifulSoup
import requests

BASE_URL = "https://strefainwestorow.pl/wiadomosci"
SLUG = "rentownosci-obligacji-wybranych-panstw"
SOURCE = "PAP Biznes / Bloomberg, Rentowności obligacji wybranych państw (Strefa Inwestorów)"
COUNTRY_SHORT_TENOR = {
    "Czechy": "2Y",
    "Francja": "2Y",
    "Hiszpania": "2Y",
    "Irlandia": "2Y",
    "Niemcy": "2Y",
    "Polska": "2Y",
    "Portugalia": "2Y",
    "Węgry": "3Y",
    "Wielka Brytania": "2Y",
    "Włochy": "2Y",
}
NO_POLISH_SESSION = {
    date(2022, 8, 15), date(2022, 11, 1), date(2022, 11, 11), date(2022, 12, 26),
    date(2023, 1, 6),
}


def sessions(start, end):
    return [start + timedelta(days=offset) for offset in range((end - start).days + 1)
            if (start + timedelta(days=offset)).weekday() < 5
            and start + timedelta(days=offset) not in NO_POLISH_SESSION]


def edition_url(day):
    return f"{BASE_URL}/{day:%Y%m%d}/{SLUG}"


def parse_html(day, html):
    soup = BeautifulSoup(html, "lxml")
    article = soup.find("article")
    if article is None:
        raise ValueError(f"{day}: page has no PAP article")
    timestamps = [t.get_text(strip=True) for t in article.select("time")]
    expected_date = day.strftime("%d.%m.%Y")
    if len(timestamps) < 2 or timestamps[0] != expected_date:
        raise ValueError(f"{day}: unexpected publication date/time {timestamps}")
    published = datetime.strptime(" ".join(timestamps[:2]), "%d.%m.%Y %H:%M")
    if published.hour >= 9:
        raise ValueError(f"{day}: publication is at or after 09:00 Warsaw")
    table = article.find("table")
    if table is None:
        raise ValueError(f"{day}: no yield table in article")
    rows = [[td.get_text(" ", strip=True) for td in tr.find_all(["td", "th"])]
            for tr in table.find_all("tr")]
    expected_columns = ["Kraj", "Obligacje", f"Rentowność {day.isoformat()}", "1D", "5D", "1M", "3M", "12M"]
    first_row = rows[0]
    split_header = ["Kraj", "Obligacje", "Rentowność", "", "", "", "", ""]
    if first_row == split_header:
        first_row = [a + " " + b if a and b else a or b for a, b in zip(first_row, rows[1])]
        rows = rows[1:]
    if first_row != expected_columns:
        raise ValueError(f"{day}: unrecognized or misdated columns {first_row}")
    values = {}
    for fields in rows[1:]:
        if len(fields) != 8 or fields[0] not in COUNTRY_SHORT_TENOR:
            continue
        country, term, *quotes = fields
        match = re.fullmatch(r"(2|3|5|10)-letnie", term)
        if not match:
            continue
        nums = [float(q.replace(",", ".")) if re.fullmatch(r"[+-]?\d+(?:[,.]\d+)?", q) else None for q in quotes]
        values.setdefault(country, {})[f"{match.group(1)}Y"] = nums
    if not values:
        raise ValueError(f"{day}: no recognized European yields")
    return published, values


def fetch(day, cache):
    path = cache / f"{day}.html"
    if path.exists():
        try:
            return day, parse_html(day, path.read_bytes()), ""
        except (ValueError, KeyError) as err:
            return day, None, str(err)
    for attempt in range(3):
        try:
            response = requests.get(edition_url(day), timeout=12, headers={"User-Agent": "Mozilla/5.0"})
            if response.status_code == 404:
                return day, None, "HTTP 404 edition unavailable"
            response.raise_for_status()
            parsed = parse_html(day, response.content)
            path.write_bytes(response.content)
            return day, parsed, ""
        except (requests.RequestException, ValueError, KeyError) as err:
            if attempt == 2:
                return day, None, str(err)
            time.sleep(2**attempt)


def validated_data(current, following):
    data = {}
    flags = []
    for country, short in COUNTRY_SHORT_TENOR.items():
        by_tenor = current.get(country, {})
        next_rows = following.get(country, {})
        required = (short, "5Y", "10Y")
        rejected = [tenor for tenor in required if tenor not in by_tenor or tenor not in next_rows
                    or by_tenor[tenor][0] is None or by_tenor[tenor][0] != next_rows[tenor][1]]
        if rejected:
            flags.append(f"{country}: {', '.join(rejected)}")
        else:
            data[country] = {tenor: by_tenor[tenor] for tenor in required}
    return data, flags


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("start", type=date.fromisoformat)
    parser.add_argument("end", type=date.fromisoformat)
    parser.add_argument("cache", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    dates = sessions(args.start - timedelta(days=7), args.end + timedelta(days=7))
    with ThreadPoolExecutor(max_workers=3) as executor:
        editions = {}
        for day, parsed, error in executor.map(lambda day: fetch(day, args.cache), dates):
            editions[day] = parsed
            if error:
                print(f"{day}: {error}", flush=True)

    out = {}
    for close, report, following in zip(dates, dates[1:], dates[2:]):
        if not args.start <= report <= args.end:
            continue
        candidate, crosscheck = editions[report], editions[following]
        data, flags = validated_data(candidate[1], crosscheck[1]) if candidate and crosscheck else ({}, [])
        if data and "Niemcy" not in data:
            # The comparison table derives every spread from Germany's verified 10Y.
            flags.append("all country spreads omitted because the German close was unconfirmed")
            data = {}
        note = ("European closing rows are accepted only where all three close quotes agree exactly "
                "with the next edition's 1D quotes. The later edition confirms the dating only. "
                "Japan, US and Turkey quotes are excluded.")
        if not candidate or not crosscheck:
            note += " The current or confirming edition was unavailable."
        elif flags:
            note += " Unconfirmed rows: " + "; ".join(flags) + "."
        out[report.isoformat()] = dict(
            date=close.isoformat(),
            published=candidate[0].strftime("%Y-%m-%d %H:%M Europe/Warsaw") if candidate else "",
            url=edition_url(report),
            source=SOURCE,
            audit_note=note,
            validation_url=edition_url(following) if crosscheck else None,
            data=data,
            cols=["close", "1D", "5D", "1M", "3M", "12M"],
        )
        print(f"{report}: C={close}, {len(data)} corroborated countries", flush=True)
    args.output.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")


if __name__ == "__main__":
    main()
