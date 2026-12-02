#!/usr/bin/env python3
"""Download the Karnataka State Police crime PDFs for GeoSynth-Agent.

Run this on a computer in India. ksp.karnataka.gov.in refuses connections
from cloud machines abroad, so it cannot run in the cloud session.

It reads two KSP pages, finds every PDF link on them, downloads each PDF and
gives it a consistent name:

    ksp_pdfs/monthly/ksp_crime_review_2023_01.pdf ... (Monthly Crime Review)
    ksp_pdfs/annual/ksp_crime_in_karnataka_2015.pdf ... (Crime in Karnataka)

It also writes manifest.csv (source URL, link text, size, SHA-256).

Recommended: run it from inside your clone of the geosynth-agent repo with
    python scripts/download_ksp.py --out data/raw/ksp
then commit and push data/raw/ksp. (--zip also makes one zip file, if you
prefer to upload that instead.)

Needs only Python 3.8+ (no extra packages).

Usage:
    python download_ksp.py               # discover links and download
    python download_ksp.py --list-only   # only show what it found
    python download_ksp.py --from-html monthly=saved_monthly.html annual=saved_annual.html
        # use pages you saved from your browser (File > Save Page As),
        # if the script finds no links on the live pages

Running it again is safe: files already downloaded are skipped.
"""

import argparse
import csv
import hashlib
import re
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from html.parser import HTMLParser
from pathlib import Path

PAGES = {
    "monthly": "https://ksp.karnataka.gov.in/new-page/Monthly%20Crime%20Review/en",
    "annual": "https://ksp.karnataka.gov.in/new-page/Crime%20in%20Karnataka/en",
}
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
)
MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}
MONTH_RE = re.compile(
    r"(?<![a-z])(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?"
    r"|aug(?:ust)?|sept?(?:ember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)(?![a-z])"
)
YEAR_RE = re.compile(r"(?<!\d)(20[0-3]\d)(?!\d)")


class LinkCollector(HTMLParser):
    """Collects (url, visible text) for links, iframes, embeds and objects."""

    def __init__(self):
        super().__init__()
        self.links = []
        self._open = None  # [href, text parts] of the <a> being read

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a" and a.get("href"):
            self._open = [a["href"], [a.get("title") or ""]]
        elif tag in ("iframe", "embed") and a.get("src"):
            self.links.append((a["src"], a.get("title") or ""))
        elif tag == "object" and a.get("data"):
            self.links.append((a["data"], a.get("title") or ""))

    def handle_data(self, data):
        if self._open is not None:
            self._open[1].append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self._open is not None:
            href, parts = self._open
            self.links.append((href, " ".join(" ".join(parts).split())))
            self._open = None


def fetch(url, tries=4):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=90) as r:
                return r.read(), r.headers.get("Content-Type", "")
        except Exception as e:  # network errors: retry with back-off
            last = e
            time.sleep(2 * (i + 1))
    raise RuntimeError("could not fetch %s: %s" % (url, last))


def find_pdf_links(html, base_url):
    p = LinkCollector()
    p.feed(html)
    seen, out = set(), []
    for href, text in p.links:
        url = urllib.parse.urljoin(base_url, href.strip())
        if ".pdf" not in urllib.parse.unquote(url).lower():
            continue
        if url not in seen:
            seen.add(url)
            out.append((url, text))
    return out


def guess_period(text, url):
    """Return (year, month) from the link text, else from the file name."""
    for source in (text, urllib.parse.unquote(url.rsplit("/", 1)[-1])):
        s = source.lower().replace("_", " ").replace("-", " ")
        years = YEAR_RE.findall(s)
        months = MONTH_RE.findall(s)
        if years:
            month = MONTHS[months[0][:3]] if months else None
            return int(years[-1]), month
    return None, None


def target_name(kind, year, month, used):
    if kind == "monthly" and year and month:
        base = "ksp_crime_review_%d_%02d" % (year, month)
    elif kind == "annual" and year:
        base = "ksp_crime_in_karnataka_%d" % year
    else:
        base = "%s_unlabelled" % kind
    name, n = base + ".pdf", 2
    while name in used:  # e.g. an English and a Kannada copy of one month
        name, n = "%s_v%d.pdf" % (base, n), n + 1
    used.add(name)
    return name


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", default="ksp_pdfs", help="output folder")
    ap.add_argument("--list-only", action="store_true")
    ap.add_argument("--zip", action="store_true", help="also write <out>.zip")
    ap.add_argument("--from-html", nargs="*", default=[],
                    help="kind=path of a saved page, e.g. monthly=page.html")
    args = ap.parse_args()

    out = Path(args.out)
    saved = dict(x.split("=", 1) for x in args.from_html)
    rows, used = [], set()

    for kind, page_url in PAGES.items():
        print("\n== %s page: %s" % (kind, page_url))
        try:
            if kind in saved:
                html = Path(saved[kind]).read_text(encoding="utf-8", errors="replace")
            else:
                html = fetch(page_url)[0].decode("utf-8", errors="replace")
        except Exception as e:
            print("  ERROR reading page: %s" % e)
            continue
        links = find_pdf_links(html, page_url)
        print("  found %d PDF links" % len(links))
        if not links:
            print("  No PDF links found. The page may build its list with JavaScript.\n"
                  "  Open it in your browser, use File > Save Page As (complete page),\n"
                  "  then run:  python download_ksp.py --from-html %s=<saved file>" % kind)

        folder = out / kind
        folder.mkdir(parents=True, exist_ok=True)
        for url, text in links:
            year, month = guess_period(text, url)
            name = target_name(kind, year, month, used)
            row = {"kind": kind, "year": year or "", "month": month or "",
                   "saved_as": "%s/%s" % (kind, name), "url": url,
                   "link_text": text, "bytes": "", "sha256": "", "status": ""}
            print("  %-42s <- %s" % (name, text[:60] or url[-60:]))
            if args.list_only:
                row["status"] = "listed"
            else:
                path = folder / name
                try:
                    if path.exists() and path.stat().st_size > 0:
                        data, row["status"] = path.read_bytes(), "already_had"
                    else:
                        data = fetch(url)[0]
                        if not data.startswith(b"%PDF"):
                            raise RuntimeError("response is not a PDF")
                        path.write_bytes(data)
                        row["status"] = "downloaded"
                        time.sleep(1.0)  # be polite to the KSP server
                    row["bytes"] = len(data)
                    row["sha256"] = hashlib.sha256(data).hexdigest()
                except Exception as e:
                    row["status"] = "FAILED: %s" % e
                    print("    FAILED: %s" % e)
            rows.append(row)

    if not rows:
        print("\nNothing found.")
        return 1
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "manifest.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    ok = [r for r in rows if r["status"] in ("downloaded", "already_had")]
    bad = [r for r in rows if r["status"].startswith("FAILED")]
    unl = [r for r in rows if "unlabelled" in r["saved_as"]]
    print("\nPDFs ok: %d   failed: %d   without month/year: %d" % (len(ok), len(bad), len(unl)))
    if args.list_only or not args.zip:
        return 0

    zpath = Path(str(out) + ".zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_STORED) as z:  # PDFs are already compressed
        z.write(out / "manifest.csv", "manifest.csv")
        for r in ok:
            z.write(out / r["saved_as"], r["saved_as"])
    print("Wrote %s (%.0f MB). Upload this zip to the cloud session."
          % (zpath, zpath.stat().st_size / 1e6))
    return 0


if __name__ == "__main__":
    sys.exit(main())
