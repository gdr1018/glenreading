#!/usr/bin/env python3
"""Download missing book covers into images/ISBN.jpg.

Reads the book list from index.html. For each book with an "isbn", saves the
Open Library cover for that ISBN unless images/ISBN.jpg already exists.
A book's optional "cover" field overrides the source: another ISBN, a full
image URL, or "none" to skip. Prints the books it could not find a cover for.
"""
import json
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
IMAGES = ROOT / "images"
MIN_BYTES = 2000  # Open Library's blank 1x1 placeholder is tiny
UA = "gdr1018-reading-covers/1.0 (+https://github.com/gdr1018/glenreading)"


def load_books():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    m = re.search(r'<script type="application/json" id="books">(.*?)</script>', html, re.S)
    if not m:
        sys.exit("Could not find the book list in index.html")
    data = json.loads(m.group(1))
    for year, books in data.items():
        for b in books:
            yield year, b


def source_url(book):
    cover = str(book.get("cover", "")).strip()
    if cover.lower() == "none":
        return None
    if cover.startswith("http"):
        return cover
    isbn = cover if re.fullmatch(r"\d{10}|\d{13}", cover) else book["isbn"]
    return f"https://covers.openlibrary.org/b/isbn/{isbn}-L.jpg?default=false"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read()
            return body if len(body) >= MIN_BYTES else None
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def main():
    IMAGES.mkdir(exist_ok=True)
    added, missing = [], []
    for year, b in load_books():
        isbn = b.get("isbn")
        if not isbn:
            missing.append(f"{year}: {b['title']} (no ISBN)")
            continue
        target = IMAGES / f"{isbn}.jpg"
        if target.exists():
            continue
        url = source_url(b)
        if url is None:
            continue
        body = None
        for attempt in range(3):
            try:
                body = fetch(url)
                break
            except Exception as e:  # network hiccup: back off and retry
                print(f"  retry {attempt + 1} for {b['title']}: {e}")
                time.sleep(2 * (attempt + 1))
        if body:
            target.write_bytes(body)
            added.append(f"{year}: {b['title']} -> images/{isbn}.jpg")
        else:
            missing.append(f"{year}: {b['title']} ({isbn})")
        time.sleep(0.5)  # be polite to Open Library

    print(f"Added {len(added)} cover(s).")
    for line in added:
        print("  +", line)
    if missing:
        print(f"No cover found for {len(missing)} book(s); the page shows a colored title card instead:")
        for line in missing:
            print("  -", line)


if __name__ == "__main__":
    main()
