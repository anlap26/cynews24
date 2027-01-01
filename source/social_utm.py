#!/usr/bin/env python3
"""Tag CyNews 24 links sent to social networks.

Example for a Threads post:
  python3 source/social_utm.py threads /en/cyprus-weather/
"""
import argparse
import re
import urllib.parse

SOURCES = ("facebook", "telegram", "threads")
HOSTS = {"cynews24.net", "www.cynews24.net"}
LINK_RE = re.compile(r"https?://(?:www\.)?cynews24\.net(?:/[^\s<>\"')\]]*)?", re.I)


def tag(url: str, source: str) -> str:
    if source not in SOURCES:
        raise ValueError(f"unknown social source: {source}")
    if not url:
        return url
    if url.startswith("/") and not url.startswith("//"):
        url = "https://cynews24.net" + url
    parts = urllib.parse.urlsplit(url)
    if parts.scheme not in ("http", "https") or parts.netloc.lower() not in HOSTS:
        return url
    query = [(k, v) for k, v in urllib.parse.parse_qsl(parts.query, keep_blank_values=True)
             if k not in ("utm_source", "utm_medium")]
    query = [("utm_source", source), ("utm_medium", "social")] + query
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc, parts.path or "/",
                                    urllib.parse.urlencode(query), parts.fragment))


def tag_text(text: str, source: str) -> str:
    def replace(m):
        url = m.group(0)
        end = ""
        while url and url[-1] in ".,;:!?":
            end = url[-1] + end
            url = url[:-1]
        # HTML messages escape & as &amp;; restore before parsing.
        escaped = "&amp;" in url
        tagged = tag(url.replace("&amp;", "&"), source)
        if escaped:
            tagged = tagged.replace("&", "&amp;")
        return tagged + end
    return LINK_RE.sub(replace, text or "")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", choices=SOURCES)
    ap.add_argument("urls", nargs="+")
    args = ap.parse_args()
    for url in args.urls:
        print(tag(url, args.source))


if __name__ == "__main__":
    main()
