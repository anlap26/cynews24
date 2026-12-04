# -*- coding: utf-8 -*-
"""Mechanical SEO checks for news articles.

News dated 2026-12-02 or later must have a keyword-first title of 60 characters
or fewer, an explicit meta description of 110–175 characters, a kw list, and a
lead photograph at least 1200px wide. Older news is reported as a warning and
does not fail the run. Guides are not in this test. The writing rules are in
docs/NEWS-SEO.md.
"""
import os
import sys
import unittest

import build

# First day the standing news-SEO brief applied (PR #21 and afterwards).
SEO_FROM = "2026-12-02"
TITLE_MAX = 60
DESC_MIN = 110
DESC_MAX = 175
IMAGE_MIN = 1200
LANGS = ("ru", "en", "el")


def _langs(story):
    return [lang for lang in LANGS if lang not in story.get("missing", ())]


def _image_width(story):
    geo = build.lead_geometry(story)
    if geo.get("placeholder"):
        return 0
    size = geo.get("native") or geo.get("native_lead") or (0, 0)
    return size[0]


def _news_stories():
    return [story for story in build.STORIES if not story.get("guide")]


class NewsSeoTests(unittest.TestCase):
    def test_new_news_meets_seo_fields(self):
        failures = []
        for story in _news_stories():
            if story["date"] < SEO_FROM:
                continue
            slug = story["slug"]
            width = _image_width(story)
            if width < IMAGE_MIN:
                failures.append(f"{slug}: lead photograph is {width}px wide; need {IMAGE_MIN}px")
            for lang in _langs(story):
                title = story["title"][lang]
                desc = story["desc"][lang]
                kws = story["kw"][lang]
                where = f"{slug} [{lang}]"
                if not title.strip():
                    failures.append(f"{where}: title is empty")
                elif len(title) > TITLE_MAX:
                    failures.append(
                        f"{where}: title is {len(title)} characters (max {TITLE_MAX}): {title}"
                    )
                if not desc.strip():
                    failures.append(f"{where}: desc (meta description) is missing")
                elif not (DESC_MIN <= len(desc) <= DESC_MAX):
                    failures.append(
                        f"{where}: desc is {len(desc)} characters "
                        f"(want {DESC_MIN}–{DESC_MAX}): {desc}"
                    )
                if not kws:
                    failures.append(f"{where}: kw list is empty")
        self.assertFalse(failures, "News SEO failures (docs/NEWS-SEO.md):\n" + "\n".join(failures))

    def test_older_news_is_warned_not_failed(self):
        warnings = []
        for story in _news_stories():
            if story["date"] >= SEO_FROM:
                continue
            slug = story["slug"]
            width = _image_width(story)
            if width < IMAGE_MIN and slug not in build.KNOWN_SMALL_LEADS:
                warnings.append(f"{slug}: lead photograph is {width}px wide")
            for lang in _langs(story):
                title = story["title"][lang]
                desc = story["desc"][lang]
                kws = story["kw"][lang]
                where = f"{slug} [{lang}]"
                if not title.strip() or len(title) > TITLE_MAX:
                    warnings.append(f"{where}: title length {len(title)}")
                if not (desc and DESC_MIN <= len(desc) <= DESC_MAX):
                    warnings.append(f"{where}: desc length {len(desc or '')}")
                if not kws:
                    warnings.append(f"{where}: kw list is empty")
        if warnings:
            print(
                f"SEO warnings for news dated before {SEO_FROM} "
                f"({len(warnings)} notes; not a failure):",
                file=sys.stderr,
            )
            # A full list would drown the test output; keep a short sample.
            for line in warnings[:12]:
                print(f"  {line}", file=sys.stderr)
            if len(warnings) > 12:
                print(f"  … and {len(warnings) - 12} more", file=sys.stderr)
        # Older stories must not fail this test, even when the warnings list is long.
        self.assertTrue(True)


NO_SOURCE_LINKS = (
    "cyprus-earthquake-paphos-3-december-2026",
    "cyprus-weather-3-december-2026-rain-snow-troodos",
    "larnaca-airport-woman-10800-cigarettes-london",
    "moving-to-cyprus-with-kids",
    "vasiliko-lng-terminal-eppo-arrest-december-2026",
    "limassol-murder-plot-phone-cells-arrests",
    "cyprus-inflation-november-2026",
    "kyiv-oasis-shopping-centre-strike-obolon",
    "jensen-huang-senate-hearing-chips-smuggled",
    "edmundo-gonzalez-returns-venezuela",
    "eisenkot-coalition-talks-sunday-deadline",
    "gaza-stabilization-force-500-troops-60-days",
    "things-to-do-cyprus-this-weekend-5-6-december-2026",
)


class NoSourceBlockTests(unittest.TestCase):
    """Anna's rule of 3 December 2026: these articles show no source links on the page."""

    def test_articles_have_no_sources_block_or_citation(self):
        for slug in NO_SOURCE_LINKS:
            story = build.BYSLUG[slug]
            self.assertFalse(story["sources"], slug)
            for lang in ("ru", "en", "el"):
                html = build.page_article(lang, story)
                self.assertNotIn('<section class="src"', html, (slug, lang))
                self.assertNotIn('"isBasedOn"', html, (slug, lang))
                self.assertNotIn('"citation"', html, (slug, lang))
