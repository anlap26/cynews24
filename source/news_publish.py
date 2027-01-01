# -*- coding: utf-8 -*-
"""Standing rules for auto-published CyNews 24 news (from 6 December 2026).

From 1 January 2027: 3 Cyprus news stories a day, no new world news,
4 guides a week, a weekly digest and a weekend events guide.
Existing world articles remain online as an archive.
"""
import re

# First day these rules apply. Older news keeps the earlier 200-word index floor.
PUBLISH_FROM = "2026-12-06"
MIN_PUBLISH_WORDS = 250
# The thin-page noindex floor stays at 200 so already-published stories are not closed.
MIN_INDEX_WORDS = 200
IMPACT_MIN_WORDS = 80
IMPACT_MAX_WORDS = 120

IMPACT_H = {
    "ru": "Что это значит для жителей Кипра",
    "en": "What it means for Cyprus residents",
    "el": "Τι σημαίνει για τους κατοίκους της Κύπρου",
}

_WORD_RE = re.compile(r"[\w'’-]+", re.UNICODE)


def words(text):
    """Same count as build.body_words: markdown link labels count, destinations do not."""
    text = re.sub(r"\[([^\]]*)\](\([^)]*\))", r"\1", text or "")
    return len(_WORD_RE.findall(text))


def body_paragraphs(s, l):
    body = (s.get("body") or {}).get(l) or []
    if isinstance(body, str):
        return [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
    return [p for p in body if isinstance(p, str) and p.strip()]


def body_text(s, l):
    parts = []
    for p in body_paragraphs(s, l):
        parts.append(p[3:] if p.startswith("## ") else p)
    return " ".join(parts)


def body_word_count(s, l):
    return words(body_text(s, l))


def impact_section(s, l):
    """Paragraphs under the exact impact heading, up to the next H2."""
    heading = IMPACT_H[l]
    collecting = False
    out = []
    for p in body_paragraphs(s, l):
        if p.startswith("## "):
            if collecting:
                break
            collecting = p[3:].strip() == heading
            continue
        if collecting:
            out.append(p)
    return out


def impact_word_count(s, l):
    return words(" ".join(impact_section(s, l)))


def is_cyprus_news(s):
    return (not s.get("guide")) and s.get("cat") != "world"


def requires_impact(s):
    """Cyprus news dated on or after PUBLISH_FROM must carry the impact section,
    unless the file sets "no_impact": true (event and visit pages, Kelli 25 Dec 2026)."""
    return is_cyprus_news(s) and not s.get("no_impact") and s.get("date", "") >= PUBLISH_FROM


def impact_optional_ok(s, l):
    """World news may omit the section. If it is present, the word count must still hold."""
    n = impact_word_count(s, l)
    if n == 0:
        return s.get("cat") == "world" or not requires_impact(s)
    return IMPACT_MIN_WORDS <= n <= IMPACT_MAX_WORDS


def check_world_archive(articles_dir=None, archive_path=None):
    """Fail if any world article was added after world news stopped (1 Jan 2027)."""
    import json
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    articles_dir = articles_dir or os.path.join(here, "content", "articles")
    archive_path = archive_path or os.path.join(here, "content", "world-archive.json")
    with open(archive_path, encoding="utf8") as f:
        allowed = set(json.load(f))
    bad = []
    for name in sorted(os.listdir(articles_dir)):
        if not name.endswith(".json"):
            continue
        with open(os.path.join(articles_dir, name), encoding="utf8") as f:
            d = json.load(f)
        if (d.get("cat") == "world" or d.get("region")) and name not in allowed:
            bad.append(name)
    if bad:
        raise SystemExit("New world news is disabled since 1 January 2027: " + ", ".join(bad))


if __name__ == "__main__":
    check_world_archive()
    print("No new world news.")
