"""Merge a retrospective report series into the deployed archive. Dry run by default."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from time import sleep
from urllib.parse import quote, urlencode
import xml.etree.ElementTree as ET

from botocore.auth import S3SigV4Auth, SigV4Auth
from botocore.awsrequest import AWSRequest
from botocore.credentials import Credentials
from bs4 import BeautifulSoup
import requests


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_YEAR = "2023"
REPORT_COUNTS = {"2023": 250, "2024": 249, "2025": 249}
SITE_PATH = "/polishfi"
SITE_LINK = re.compile(rf"{SITE_PATH}/(\d{{4}}-\d{{2}}-\d{{2}})/?")
SECTION = re.compile(r"</?section(?=\s|>)[^>]*>", re.IGNORECASE)
HTML_HEADERS = {
    "Content-Type": "text/html; charset=utf-8",
    "Cache-Control": "public, max-age=60, must-revalidate",
}


def report_links(element):
    return [
        match[1]
        for link in element.find_all("a", href=True)
        if (match := SITE_LINK.fullmatch(link["href"]))
    ]


def source_offset(html, tag):
    lines = html.split("\n", tag.sourceline)
    return sum(len(line) + 1 for line in lines[: tag.sourceline - 1]) + tag.sourcepos


def source_section(html, section):
    start = source_offset(html, section)
    depth = 0
    for token in SECTION.finditer(html, start):
        depth += -1 if token[0].startswith("</") else 1
        if depth == 0:
            return html[start:token.end()]
    raise ValueError(f"Unclosed archive section {section.get('id')}")


def load_reports(archive_path, snapshot_root, *, year=DEFAULT_YEAR, calendar_path=None):
    archive_html = archive_path.read_text(encoding="utf-8")
    archive = BeautifulSoup(archive_html, "html.parser")
    years = archive.select(f"section#y{year}")
    if len(years) != 1:
        raise ValueError(f"Local archive must contain one {year} section")
    links = report_links(years[0])
    dates = set(links)
    expected_count = REPORT_COUNTS[year]
    if len(links) != expected_count or len(dates) != expected_count:
        raise ValueError(f"Local archive must link exactly {expected_count} distinct {year} reports")
    if any(date.fromisoformat(report).year != int(year) for report in dates):
        raise ValueError(f"Local {year} section links another year")
    if calendar_path is None and year != DEFAULT_YEAR:
        calendar_path = ROOT / "data/snapshots/_inputs" / year / "sessions.json"
    if calendar_path is not None:
        calendar = json.loads(calendar_path.read_text(encoding="utf-8"))
        cutoffs = calendar.get("report_market_cutoffs", {})
        if dates != set(cutoffs):
            raise ValueError(f"Local {year} archive dates differ from the verified session calendar")
        if any(date.fromisoformat(cutoff) >= date.fromisoformat(report) for report, cutoff in cutoffs.items()):
            raise ValueError(f"The {year} calendar contains an invalid previous-close date")

    reports = {}
    for report in sorted(dates):
        path = snapshot_root / report / "dist" / "index.html"
        body = path.read_bytes()
        page = BeautifulSoup(body, "html.parser")
        heading = page.select_one("h1")
        report_date = date.fromisoformat(report)
        expected = f"Polish fixed income desk — {report_date.day} {report_date:%b %Y}"
        if heading is None or heading.get_text(strip=True) != expected:
            raise ValueError(f"Report date is missing from the heading in {path}")
        reports[report] = body
    return reports, source_section(archive_html, years[0])


def merge_archive(current_html, year_html, dates, *, year=DEFAULT_YEAR):
    current = BeautifulSoup(current_html, "html.parser")
    previous_dates = set(report_links(current))
    existing_year = current.select_one(f"section#y{year}")
    existing_year_link = current.select_one(f"nav.years a[href='#y{year}']")
    if existing_year is not None:
        if source_section(current_html, existing_year) == year_html and existing_year_link is not None:
            if dates <= previous_dates:
                return current_html
        raise ValueError(f"The live archive already contains a different {year} section")
    if existing_year_link is not None or previous_dates & dates:
        raise ValueError(f"The live archive contains partial {year} navigation")

    previous_year = int(year) - 1
    next_section = current.select_one(f"section#y{previous_year}")
    next_link = current.select_one(f"nav.years a[href='#y{previous_year}']")
    metadata = current.select_one("header .meta")
    if not previous_dates or any(tag is None for tag in (next_section, next_link, metadata)):
        raise ValueError("The live archive does not have the expected year navigation and report total")

    # Keep the deployed sections and their original markup intact.
    count_offset = current_html.index(">", source_offset(current_html, metadata)) + 1
    old_count = str(len(previous_dates))
    if current_html[count_offset:count_offset + len(old_count) + len(" reports")] != old_count + " reports":
        raise ValueError("The live archive count does not match its dated links")

    edits = [
        (source_offset(current_html, next_section), 0, year_html + "\n"),
        (source_offset(current_html, next_link), 0, f'<a href="#y{year}">{year}</a>'),
        (count_offset, len(old_count), str(len(previous_dates | dates))),
    ]
    introduction = current.select_one("header .sub")
    if introduction is not None:
        start = source_offset(current_html, introduction)
        end = current_html.index("</p>", start)
        sentence_end = current_html.find(". Each report ", start, end)
        if sentence_end >= 0:
            first, last = date.fromisoformat(min(dates)), date.fromisoformat(max(dates))
            span = f", and {first.day} {first:%b %Y} to {last.day} {last:%b %Y}"
            edits.append((sentence_end, 0, span))
    merged_html = current_html
    for offset, replaced_length, value in sorted(edits, reverse=True):
        merged_html = merged_html[:offset] + value + merged_html[offset + replaced_length:]
    merged = BeautifulSoup(merged_html, "html.parser")
    if set(report_links(merged)) != previous_dates | dates:
        raise ValueError("The merged archive does not preserve all original and new report links")
    return merged_html


class Publication:
    def __init__(self, year=DEFAULT_YEAR):
        self.year = year
        bucket = os.environ.get("PFI_S3_BUCKET", "")
        prefix = os.environ.get("PFI_S3_PREFIX", "").strip("/")
        region = os.environ.get("PFI_S3_REGION", "eu-north-1")
        self.distribution = os.environ.get("PFI_CF_DIST", "")
        if not re.fullmatch(r"[a-z0-9][a-z0-9.-]+", bucket):
            raise ValueError("Set PFI_S3_BUCKET to the verified website bucket")
        if not re.fullmatch(r"(?:[\w.-]+/)*polishfi", prefix) or ".." in prefix.split("/"):
            raise ValueError("Set PFI_S3_PREFIX to the verified polishfi object prefix")
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)+", region):
            raise ValueError("Set PFI_S3_REGION to the website bucket's region")
        if not re.fullmatch(r"[A-Z0-9]+", self.distribution):
            raise ValueError("Set PFI_CF_DIST to the verified CloudFront distribution")
        self.base = f"https://s3.{region}.amazonaws.com/{bucket}"
        self.prefix = prefix
        self.region = region
        key, secret = os.environ.get("AWS_Key"), os.environ.get("AWS_Pass")
        if not (key and secret):
            key, secret = os.environ.get("AWS_KEY"), os.environ.get("AWS_PASS")
        if not key or not secret:
            raise ValueError("Bind the existing project credentials through environment settings")
        self.credentials = Credentials(key.strip(), secret.strip())

    def request(self, method, url, *, operation, headers=None, body=None, expected=(200,), service="s3"):
        request = AWSRequest(method=method, url=url, data=body, headers=headers)
        if service == "s3":
            signer = S3SigV4Auth(self.credentials, service, self.region)
        else:
            signer = SigV4Auth(self.credentials, service, "us-east-1")
        signer.add_auth(request)
        read_attempts = 3 if method == "GET" else 1
        for attempt in range(read_attempts):
            try:
                response = requests.request(method, url, data=body, headers=dict(request.headers),
                                            timeout=(10, 30), allow_redirects=False)
            except requests.RequestException as error:
                raise RuntimeError(f"{operation} failed ({type(error).__name__})") from None
            if response.status_code not in (429, 503) or response.status_code in expected or attempt + 1 == read_attempts:
                break
            delay = response.headers.get("Retry-After", "")
            sleep(int(delay) if delay.isdigit() else 2 ** (attempt + 1))
        if response.status_code not in expected:
            raise RuntimeError(f"{operation} returned HTTP {response.status_code}")
        return response

    def object_url(self, relative_path):
        return f"{self.base}/{quote(self.prefix + '/' + relative_path, safe='/')}"

    def archive(self):
        response = self.request("GET", self.object_url("archive/index.html"), operation="Read deployed archive")
        etag = response.headers.get("ETag")
        if not etag:
            raise ValueError("The deployed archive has no ETag for a conditional update")
        return response.content.decode("utf-8"), etag

    def existing_reports(self):
        query = urlencode({"list-type": "2", "prefix": f"{self.prefix}/{self.year}-"}, quote_via=quote)
        response = self.request("GET", f"{self.base}/?{query}", operation=f"List deployed {self.year} reports")
        listing = ET.fromstring(response.content)
        if listing.findtext("{*}IsTruncated") != "false":
            raise ValueError(f"Could not verify the entire existing {self.year} report prefix")
        pattern = re.compile(rf"{re.escape(self.prefix)}/({self.year}-\d{{2}}-\d{{2}})/index\.html")
        return {
            match[1] for key in listing.findall("./{*}Contents/{*}Key")
            if (match := pattern.fullmatch(key.text or ""))
        }

    def get_report(self, report):
        return self.request("GET", self.object_url(f"{report}/index.html"), operation=f"Read {report} report")

    def verify_report(self, report, body):
        response = self.get_report(report)
        if response.content != body:
            raise ValueError(f"Existing {report} report differs from the locally generated file")

    def replacement_etag(self, report, body, baseline):
        response = self.get_report(report)
        if response.content == body:
            return None
        if response.content != baseline:
            raise ValueError(f"Existing {report} report differs from both the baseline and the corrected file")
        etag = response.headers.get("ETag")
        if not etag:
            raise ValueError(f"The deployed {report} report has no ETag for a conditional update")
        return etag

    def put_report(self, report, body):
        self.write_report(report, body, {"If-None-Match": "*"}, operation=f"Upload {report} report")

    def replace_report(self, report, body, etag):
        self.write_report(report, body, {"If-Match": etag}, operation=f"Conditionally replace {report} report")

    def write_report(self, report, body, condition, *, operation):
        headers = HTML_HEADERS | condition
        completed = (200, 409, 412)
        url = self.object_url(f"{report}/index.html")
        for attempt in range(3):
            response = self.request("PUT", url, headers=headers, body=body,
                                    operation=operation, expected=completed + (429, 503))
            if response.status_code in completed:
                self.verify_report(report, body)
                return
            if attempt < 2:
                delay = response.headers.get("Retry-After", "")
                sleep(int(delay) if delay.isdigit() else 2 ** (attempt + 1))
        raise RuntimeError(f"{operation} returned HTTP {response.status_code} after retries")

    def put_archive(self, archive_html, etag):
        body = archive_html.encode("utf-8")
        headers = HTML_HEADERS | {"If-Match": etag}
        self.request("PUT", self.object_url("archive/index.html"), headers=headers, body=body,
                     operation="Conditionally update deployed archive")
        actual_archive, _ = self.archive()
        if actual_archive != archive_html:
            raise ValueError("Read-back verification of the deployed archive failed")

    def invalidate(self, paths, fingerprint):
        if isinstance(paths, str):
            paths = (paths,)
        reference = f"pfi-{self.year}-{fingerprint}"
        items = "".join(f"<Path>{path}</Path>" for path in paths)
        body = (f'<InvalidationBatch xmlns="http://cloudfront.amazonaws.com/doc/2020-05-31/">'
                f'<Paths><Quantity>{len(paths)}</Quantity><Items>{items}</Items></Paths>'
                f'<CallerReference>{reference}</CallerReference></InvalidationBatch>').encode("utf-8")
        url = f"https://cloudfront.amazonaws.com/2020-05-31/distribution/{self.distribution}/invalidation"
        response = self.request("POST", url, headers={"Content-Type": "application/xml"}, body=body,
                                operation="Invalidate Polish fixed-income paths", expected=(200, 201),
                                service="cloudfront")
        invalidation_id = ET.fromstring(response.content).findtext("{*}Id")
        if not invalidation_id:
            raise ValueError("CloudFront did not return an invalidation ID")
        print(f"CloudFront invalidation {invalidation_id}")


def replace_reports(publication, reports, baseline_root, publish, *, year=DEFAULT_YEAR):
    baseline = {
        report: (baseline_root / report / "dist" / "index.html").read_bytes()
        for report in reports
    }
    changed = [report for report in reports if baseline[report] != reports[report]]
    with ThreadPoolExecutor(max_workers=4) as pool:
        etags = list(pool.map(
            lambda report: publication.replacement_etag(report, reports[report], baseline[report]),
            reports,
        ))
        pending = {report: etag for report, etag in zip(reports, etags) if etag is not None}
        if publish:
            list(pool.map(lambda report: publication.replace_report(report, reports[report], pending[report]), pending))
    if publish and changed:
        fingerprint = hashlib.sha256()
        for report in changed:
            fingerprint.update(report.encode("ascii"))
            fingerprint.update(hashlib.sha256(reports[report]).digest())
        publication.invalidate(f"{SITE_PATH}/{year}-*", f"correction-{fingerprint.hexdigest()}")
    mode = "Published" if publish else "Dry run verified"
    print(f"{mode} {len(reports)} {year} reports, with {len(pending)} conditional replacements "
          f"and {len(changed) - len(pending)} corrections already live. The archive is identical.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", choices=REPORT_COUNTS, default=DEFAULT_YEAR, help="Report year (default 2023)")
    parser.add_argument("--calendar", type=Path, help="Override the report year's verified session calendar")
    parser.add_argument("--archive", type=Path, default=ROOT / "dist/archive/index.html")
    parser.add_argument("--snapshots", type=Path, default=ROOT / "data/snapshots")
    parser.add_argument("--replace-from", type=Path, help="Require existing reports to match this original snapshot directory before correcting them")
    parser.add_argument("--publish", action="store_true", help="Write verified changes to the site")
    args = parser.parse_args()

    year = args.year
    reports, year_html = load_reports(args.archive, args.snapshots, year=year, calendar_path=args.calendar)
    publication = Publication(year)
    current_html, etag = publication.archive()
    merged_html = merge_archive(current_html, year_html, set(reports), year=year)
    existing = publication.existing_reports()
    if args.replace_from is not None:
        if merged_html != current_html:
            raise ValueError("Corrections require the generated and deployed archive sections to be identical")
        if existing != reports.keys():
            raise ValueError(f"Corrections require the existing site to contain exactly the local {year} report dates")
        replace_reports(publication, reports, args.replace_from, args.publish, year=year)
        return
    if existing - reports.keys():
        raise ValueError(f"The site already has {year} reports outside the local archive")
    missing = reports.keys() - existing
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(lambda report: publication.verify_report(report, reports[report]), sorted(existing)))
        if args.publish:
            list(pool.map(lambda report: publication.put_report(report, reports[report]), sorted(missing)))
    if args.publish:
        if merged_html != current_html:
            publication.put_archive(merged_html, etag)
        paths = (f"{SITE_PATH}/archive*", f"{SITE_PATH}/{year}-*") if year != DEFAULT_YEAR else f"{SITE_PATH}*"
        publication.invalidate(paths, hashlib.sha256(merged_html.encode("utf-8")).hexdigest())
    mode = "Published" if args.publish else "Dry run verified"
    original_count = len(set(report_links(BeautifulSoup(current_html, "html.parser"))) - reports.keys())
    print(f"{mode} {len(reports)} {year} reports, including {len(existing)} identical existing files. "
          f"The merged archive preserves {original_count} earlier report links.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, ET.ParseError) as error:
        sys.exit(str(error))
