# -*- coding: utf-8 -*-
"""End-of-page related block: 4–6 same-language links, no self-link."""
import re
import unittest

import build

LANGS = ("ru", "en", "el")
HEADING = build.RELATED_H


def _ld(html):
    return [__import__("json").loads(x) for x in re.findall(
        r'<script type="application/ld\+json">(.*?)</script>', html, re.S)]


def _itemlists(html):
    out = []
    for block in _ld(html):
        nodes = block if isinstance(block, list) else block.get("@graph", [block])
        for node in nodes:
            if node.get("@type") == "ItemList" and node.get("name") in HEADING.values():
                out.append(node)
    return out


class RelatedPagesTests(unittest.TestCase):
    def _check(self, html, lang, slug):
        m = re.search(
            r"<!-- related:start -->(.*?)<!-- related:end -->", html, re.S)
        self.assertIsNotNone(m, slug)
        block = m.group(1)
        self.assertIn(f"<h2 id=\"related-h\">{HEADING[lang]}</h2>", block)
        hrefs = re.findall(r'<article class="card">.*?<a href="([^"]+)"', block, re.S)
        # card has two anchors (image + title); unique paths
        paths = []
        for h in re.findall(r'href="(/[^"]+/)"', block):
            if h not in paths and f"/{lang}/" in h:
                paths.append(h)
        # exclude nav crumbs / footer inside the section (should only be cards)
        card_links = re.findall(r'<article class="card">.*?</article>', block, re.S)
        self.assertGreaterEqual(len(card_links), 4, (slug, lang, len(card_links)))
        self.assertLessEqual(len(card_links), 6, (slug, lang, len(card_links)))
        self_path = f"/{lang}/{slug}/"
        for card in card_links:
            self.assertNotIn(f'href="{self_path}"', card)
        lists = _itemlists(html)
        self.assertTrue(lists, slug)
        self.assertEqual(len(lists[0]["itemListElement"]), len(card_links))

    def test_news_page_has_news_and_guides(self):
        news = next(s for s in build.news_sorted() if "en" not in s.get("missing", ()))
        for lang in LANGS:
            if lang in news.get("missing", ()) or build.story_thin(news, lang):
                continue
            html = build.page_article(lang, news)
            self._check(html, lang, news["slug"])
            block = re.search(r"<!-- related:start -->(.*?)<!-- related:end -->", html, re.S).group(1)
            slugs = re.findall(r'href="/' + lang + r'/([^"]+)/"', block)
            unique = []
            for s in slugs:
                if s not in unique and s not in ("world",) and "/" not in s:
                    unique.append(s)
            related_stories = [build.BYSLUG[s] for s in unique if s in build.BYSLUG]
            guides = [x for x in related_stories if x.get("guide")]
            news_items = [x for x in related_stories if not x.get("guide")]
            self.assertGreaterEqual(len(guides), 1, unique)
            self.assertLessEqual(len(guides), 2, unique)
            self.assertGreaterEqual(len(news_items), 1, unique)

    def test_guide_prefers_guides(self):
        guide = next(s for s in build.STORIES if s.get("guide") and "en" not in s.get("missing", ()))
        html = build.page_article("en", guide)
        self._check(html, "en", guide["slug"])
        block = re.search(r"<!-- related:start -->(.*?)<!-- related:end -->", html, re.S).group(1)
        slugs = []
        for s in re.findall(r'href="/en/([^"]+)/"', block):
            if s in build.BYSLUG and s not in slugs:
                slugs.append(s)
        related = [build.BYSLUG[s] for s in slugs]
        guides = [x for x in related if x.get("guide")]
        self.assertGreaterEqual(len(guides), 4)

    def test_no_self_in_picker(self):
        s = next(x for x in build.STORIES if x.get("guide"))
        items = build.pick_related("ru", s)
        self.assertNotIn(s["slug"], [x["slug"] for x in items])
        self.assertTrue(4 <= len(items) <= 6)

    def test_property_keeps_re_rel_class_and_shows_four_to_six(self):
        if "cyprus-vat-on-new-property" not in build.BYSLUG:
            self.skipTest("sample property guide missing")
        s = build.BYSLUG["cyprus-vat-on-new-property"]
        html = build.page_article("en", s)
        self.assertIn('class="rel re-rel"', html)
        self._check(html, "en", s["slug"])
