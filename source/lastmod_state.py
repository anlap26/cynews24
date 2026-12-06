"""Stable sitemap <lastmod> values.

Search engines stop trusting lastmod when every URL carries the build date. Pages
whose date is known from their content (articles: published / updated) should use
that date directly. For everything else (hubs, trust pages, calculators) this store
keeps the date of the last build in which the page's main content actually changed:
a hash of the text inside <main> (header, footer, nav, aside, scripts, styles and
<time> elements removed) is saved next to the date in a small JSON file.

Usage:
    store = LastmodStore(path_to_json, today="2026-12-06")
    lm = store.date("/en/about/", "/abs/path/to/out/en/about/index.html")
    ...
    store.save()

A URL seen for the first time gets `first_seen` (default: today). Deleted pages are
dropped from the file on save when `prune=True`.
"""
import hashlib
import json
import os
import re

_DROP_BLOCKS = re.compile(r"<(script|style|noscript|svg|template)\b.*?</\1\s*>", re.S | re.I)
_DROP_CHROME = re.compile(r"<(header|footer|nav|aside)\b.*?</\1\s*>", re.S | re.I)
_DROP_TIME = re.compile(r"<time\b[^>]*>.*?</time\s*>", re.S | re.I)
_TAGS = re.compile(r"<[^>]+>")


def main_text(html):
    m = re.search(r"<main\b.*?</main\s*>", html, re.S | re.I)
    body = m.group(0) if m else html
    body = _DROP_BLOCKS.sub(" ", body)
    body = _DROP_CHROME.sub(" ", body)
    body = _DROP_TIME.sub(" ", body)
    body = _TAGS.sub(" ", body)
    return re.sub(r"\s+", " ", body).strip()


def content_hash(html):
    return hashlib.sha1(main_text(html).encode("utf-8")).hexdigest()[:16]


class LastmodStore:
    def __init__(self, path, today):
        self.path = path
        self.today = today
        self.seen = set()
        try:
            with open(path, encoding="utf-8") as f:
                self.data = json.load(f)
        except (OSError, ValueError):
            self.data = {}

    def date(self, url_path, html_file, first_seen=None):
        self.seen.add(url_path)
        try:
            with open(html_file, encoding="utf-8") as f:
                h = content_hash(f.read())
        except OSError:
            rec = self.data.get(url_path)
            return rec["d"] if rec else (first_seen or self.today)
        rec = self.data.get(url_path)
        if rec and rec.get("h") == h:
            return rec["d"]
        d = self.today if rec else (first_seen or self.today)
        if d > self.today:
            d = self.today
        self.data[url_path] = {"h": h, "d": d}
        return d

    def save(self, prune=True):
        if prune:
            self.data = {k: v for k, v in self.data.items() if k in self.seen}
        os.makedirs(os.path.dirname(os.path.abspath(self.path)), exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=0, sort_keys=True)
            f.write("\n")
