"""Publish the strategy desk: the live dashboard with today's "What to do now" card, and the strategy document page.

Targets come from the environment (never stored in this public repository):
  PFI_S3_BUCKET, PFI_S3_PREFIX (the folder that holds polishfi/index.html), PFI_CF_DIST (optional), PFI_SITE (optional,
  e.g. https://host/polishfi, used to check the live page after the upload). AWS keys: AWS_Key / AWS_Pass (see deploy.py).

Steps: download the live <prefix>/index.html (so the rest of the dashboard and the archive link stay as they are), keep a
copy in dist/polishfi/live_before.html, put the card in (src/build_strategy_desk.py, idempotent), build the strategy page
(src/build_strategy_doc.py), upload <prefix>/index.html and <prefix>/strategy/index.html, invalidate both paths, then
fetch the live page and check that it carries today's card.

Usage: python src/publish_strategy_desk.py [--dry-run]
"""
import os
import pathlib
import subprocess
import sys
import time
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from deploy import session  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
DIST = ROOT / "dist/polishfi"
HTML = dict(ContentType="text/html; charset=utf-8", CacheControl="public, max-age=60, must-revalidate")


def main():
    bucket, prefix = os.environ.get("PFI_S3_BUCKET"), os.environ.get("PFI_S3_PREFIX", "").strip("/")
    dist, site = os.environ.get("PFI_CF_DIST"), os.environ.get("PFI_SITE", "").rstrip("/")
    if not bucket or not prefix:
        sys.exit("set PFI_S3_BUCKET and PFI_S3_PREFIX (see the docstring)")
    s3 = session().client("s3")
    DIST.mkdir(parents=True, exist_ok=True)
    base = DIST / "live_before.html"
    base.write_bytes(s3.get_object(Bucket=bucket, Key=f"{prefix}/index.html")["Body"].read())
    py = sys.executable
    subprocess.run([py, str(ROOT / "src/build_strategy_desk.py"), "--page", str(base), "--out", str(DIST / "index.html")], check=True)
    subprocess.run([py, str(ROOT / "src/build_strategy_doc.py"), "--out", str(DIST / "strategy/index.html")], check=True)
    if "--dry-run" in sys.argv:
        print("dry run: built", DIST / "index.html", "and", DIST / "strategy/index.html")
        return
    for local, key in ((DIST / "strategy/index.html", "strategy/index.html"), (DIST / "index.html", "index.html")):
        s3.put_object(Bucket=bucket, Key=f"{prefix}/{key}", Body=local.read_bytes(), **HTML)
        print("uploaded", key, local.stat().st_size, "bytes")
    if dist:
        paths = ["/polishfi", "/polishfi/", "/polishfi/index.html", "/polishfi/strategy*"]
        r = session().client("cloudfront").create_invalidation(
            DistributionId=dist, InvalidationBatch=dict(Paths=dict(Quantity=len(paths), Items=paths), CallerReference=str(time.time())))
        print("invalidation", r["Invalidation"]["Id"], r["Invalidation"]["Status"])
    if site:
        import json
        stamp = json.loads((ROOT / "data/strategy/live/today.json").read_text())["generated"]
        for n in range(12):
            time.sleep(10 if n else 0)
            req = urllib.request.Request(f"{site}/?v={time.time():.0f}", headers={"User-Agent": "pfi-check", "Cache-Control": "no-cache"})
            page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
            sreq = urllib.request.Request(f"{site}/strategy/?v={time.time():.0f}", headers={"User-Agent": "pfi-check"})
            spage = urllib.request.urlopen(sreq, timeout=30).read().decode("utf-8", "ignore")
            ok = "<!--pfi-strategy-->" in page and stamp in page and "crumbs" in spage
            print(f"live check {n}: card {'built ' + stamp if ok else 'not yet'}; strategy page {'ok' if 'crumbs' in spage else 'missing'}")
            if ok:
                return
        sys.exit("the live page does not show today's card yet")


if __name__ == "__main__":
    main()
