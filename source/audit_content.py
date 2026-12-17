# -*- coding: utf-8 -*-
"""Content-quality audit for AdSense 'low value content' reviews.

Run:  cd source && python3 audit_content.py            (prints a summary)
      python3 audit_content.py --csv ../docs/thin-stories.csv   (writes the list of short news pages)

It reads source/content/articles/*.json through build.py and reports word counts per language,
the shortest news pages, stories missing a translation, categories with too few stories and
near-duplicate pairs. It changes nothing.
"""
import argparse, csv, re, statistics, sys
from itertools import combinations
import build

LANGS = ("ru", "en", "el")
MIN_NEWS_WORDS = build.MIN_INDEX_WORDS  # new news (dated on or after NEW_NEWS_FROM) must reach this
NEW_NEWS_FROM = "2026-12-04"

def story_text(s, l):
    """The article body only. Delegates to build so the noindex rule and this report stay in step."""
    return build.story_body_text(s, l)

def words(text):
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)   # markdown link -> its label
    return len(re.findall(r"[\w'’-]+", text, flags=re.UNICODE))

def row_words(s, l):
    return build.body_words(s, l)

def news_rows():
    rows = []
    for s in build.STORIES:
        if s.get("guide"): continue
        for l in LANGS:
            if l in s["missing"]: continue
            rows.append((row_words(s, l), l, s["slug"], s["date"], bool(s["sources"])))
    return sorted(rows)

def shingles(text, n=6):
    w = re.findall(r"\w+", text.lower())
    return {" ".join(w[i:i+n]) for i in range(max(0, len(w)-n+1))}

def near_duplicates(l="en", threshold=0.15):
    items = [(s["slug"], shingles(story_text(s, l))) for s in build.STORIES if l not in s["missing"]]
    out = []
    for (a, sa), (b, sb) in combinations(items, 2):
        if not sa or not sb: continue
        o = len(sa & sb) / min(len(sa), len(sb))
        if o >= threshold: out.append((round(o, 2), a, b))
    return sorted(out, reverse=True)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--csv"); a = ap.parse_args()
    rows = news_rows()
    counts = [r[0] for r in rows]
    print(f"news pages: {len(rows)}  median {statistics.median(counts):.0f}  mean {statistics.mean(counts):.0f}  min {min(counts)}  max {max(counts)}")
    for t in (150, 200, 250, 300):
        print(f"  under {t} words: {sum(1 for c in counts if c < t)}")
    print("shortest news pages:")
    for w, l, slug, date, has_src in rows[:15]:
        print(f"  {w:4d}  {l}  {slug}  ({date})")
    print("stories missing a translation:", {l: sum(1 for s in build.STORIES if l in s["missing"]) for l in LANGS})
    print("indexable stories per category (en):")
    for c in build.CATS:
        n = sum(1 for s in build.STORIES if s["cat"] == c and "en" in build.indexed_langs(s))
        print(f"  {c:12s} {n}{'   <- thin, hidden from menu' if build.cat_thin('en', c) else ''}")
    print("near-duplicate pairs (en, 6-word overlap >= 15%):")
    for o, x, y in near_duplicates()[:15]: print(f"  {o:.2f}  {x}  <>  {y}")
    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf-8") as f:
            wr = csv.writer(f); wr.writerow(["words", "lang", "slug", "date", "has_sources_box"])
            for r in rows:
                if r[0] < MIN_NEWS_WORDS: wr.writerow(r)
        print("wrote", a.csv)
    # Pages closed on purpose stay closed: this audit only reports and never edits article JSON.
    closed = {}
    for s in build.STORIES:
        if s.get("noindex") or s.get("noindex_langs"):
            reason = s.get("noindex_reason") or "unspecified"
            closed.setdefault(reason, []).append(s["slug"])
    print("pages closed on purpose (noindex), by reason:")
    for reason in sorted(closed):
        print("  %-12s %d articles" % (reason, len(closed[reason])))

if __name__ == "__main__":
    main()
