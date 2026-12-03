# -*- coding: utf-8 -*-
"""Real estate & property guides: the hub, the guide template and the sample guide."""
import json
import os
import re
import unittest

import build
import facebook_post
import telegram_post

HERE = os.path.dirname(os.path.abspath(__file__))
LANGS = ("ru", "en", "el")
SLUG = "cyprus-vat-on-new-property"


def _ld(html):
    return [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)]


def _flat(blocks):
    out = []
    for b in blocks:
        out.extend(b if isinstance(b, list) else b.get("@graph", [b]))
    return out


class PropertyGuideTemplateTests(unittest.TestCase):
    def setUp(self):
        self.s = build.BYSLUG[SLUG]

    def test_sample_guide_is_a_translated_property_guide(self):
        s = self.s
        self.assertTrue(s["guide"])
        self.assertEqual(s["template"], "property")
        self.assertEqual(s["cat"], "real-estate")
        self.assertEqual(s["missing"], set())
        self.assertEqual(s["sources"], [])
        for l in LANGS:
            self.assertLessEqual(len(s["title"][l]), 60, l)
            self.assertTrue(110 <= len(s["desc"][l]) <= 175, (l, len(s["desc"][l])))
            self.assertTrue(3 <= len(s["faq"][l]) <= 4, l)
            self.assertGreaterEqual(len(s["steps"][l]), 2, l)
            self.assertGreaterEqual(len(s["mistakes"][l]), 2, l)
            self.assertTrue(2 <= len(s["quick"][l]["figures"]) <= 6, l)
            links = set(re.findall(rf"\]\((/{l}/[^)]+)\)", "\n\n".join(s["body"][l])))
            self.assertGreaterEqual(len(links), 3, (l, links))

    def test_page_has_every_template_block_in_order(self):
        for l in LANGS:
            html = build.page_article(l, self.s)
            order = ['class="re-quick"', 'data-slot="re-top"', 'class="body"', 'class="re-steps"',
                     'data-slot="re-mid"', 'class="re-mistakes"', 'class="re-calc"', 'class="faq"',
                     'data-slot="re-end"', 'class="rel re-rel"']
            pos = [html.find(x) for x in order]
            self.assertNotIn(-1, pos, (l, dict(zip(order, pos))))
            self.assertEqual(pos, sorted(pos), l)
            self.assertEqual(html.count("<!-- ADSENSE_SLOT -->"), 3, l)
            self.assertIn(f'<h1>{build.e(self.s["h1"][l])}</h1>', html)
            # The generic MyCyTax box is replaced by the calculator block, not shown twice.
            self.assertNotIn('class="sister"', html)
            # Anna's rule: no source list on the page.
            self.assertNotIn('class="src"', html)

    def test_calculator_links_are_real_mycytax_urls_in_the_page_language(self):
        for l in LANGS:
            html = build.page_article(l, self.s)
            block = re.search(r'<aside class="re-calc".*?</aside>', html, re.S).group(0)
            urls = re.findall(r'href="([^"]+)"', block)
            self.assertEqual(len(urls), len(self.s["calculators"]))
            prefix = "https://mycytax.com/" if l == "en" else f"https://mycytax.com/{l}/"
            for key, url in zip(self.s["calculators"], urls):
                self.assertTrue(url.startswith(prefix), url)
                self.assertTrue(url.endswith(build.RE_CALCULATORS[key][0]), url)

    def test_schema_is_article_breadcrumb_and_faq(self):
        for l in LANGS:
            items = _flat(_ld(build.page_article(l, self.s)))
            types = [x.get("@type") for x in items]
            self.assertIn("Article", types)
            self.assertNotIn("NewsArticle", types)
            self.assertIn("FAQPage", types)
            art = next(x for x in items if x.get("@type") == "Article")
            self.assertNotIn("isBasedOn", art)
            self.assertNotIn("citation", art)
            faq = next(x for x in items if x.get("@type") == "FAQPage")
            self.assertEqual(len(faq["mainEntity"]), len(self.s["faq"][l]))
            for q in faq["mainEntity"]:
                self.assertEqual(q["@type"], "Question")
                self.assertEqual(q["acceptedAnswer"]["@type"], "Answer")
                self.assertTrue(q["acceptedAnswer"]["text"])
            crumbs = next(x for x in items if x.get("@type") == "BreadcrumbList")["itemListElement"]
            self.assertEqual([c["item"] for c in crumbs[:3]],
                             [build.abs_(f"/{l}/"), build.abs_(f"/{l}/real-estate/"), build.abs_(f"/{l}/real-estate/guides/")])

    def test_adslots_reserve_height(self):
        self.assertRegex(build.CSS, r"\.adslot\{[^}]*min-height:280px")
        self.assertRegex(build.CSS, r"@media\(max-width:600px\)\{\.adslot\{min-height:250px\}")

    def test_unknown_calculator_or_related_slug_fails_the_build(self):
        s = dict(self.s, calculators=["no-such-calculator"])
        orig = build.STORIES
        try:
            build.STORIES = [s]
            with self.assertRaises(SystemExit):
                build.check_property_guides()
            build.STORIES = [dict(self.s, related=["no-such-slug"])]
            with self.assertRaises(SystemExit):
                build.check_property_guides()
        finally:
            build.STORIES = orig
        build.check_property_guides()


class PropertyHubTests(unittest.TestCase):
    def test_hub_lists_clusters_news_and_calculators(self):
        for l in LANGS:
            html = build.page_property_hub(l)
            self.assertIn(f'href="{build.href(f"/{l}/{SLUG}/")}"', html)
            self.assertIn('class="re-news"', html)
            self.assertIn('class="re-calc"', html)
            self.assertEqual(html.count("<!-- ADSENSE_SLOT -->"), 2)
            self.assertIn(f'<link rel="canonical" href="{build.abs_(f"/{l}/real-estate/guides/")}"', html)
            for x in LANGS:
                self.assertIn(f'hreflang="{x}" href="{build.abs_(f"/{x}/real-estate/guides/")}"', html)
            types = [x.get("@type") for x in _flat(_ld(html))]
            self.assertIn("CollectionPage", types)
            self.assertIn("BreadcrumbList", types)
            # Empty clusters stay off the page: no published title-deeds guide yet.
            self.assertNotIn('id="title-deeds"', html)

    def test_category_page_and_sitemap_point_at_the_hub(self):
        for l in LANGS:
            self.assertIn(f'href="{build.href(f"/{l}/real-estate/guides/")}"', build.page_cat(l, "real-estate"))
        sm = build.sitemap()
        for l in LANGS:
            self.assertIn(f"<loc>{build.abs_(f'/{l}/real-estate/guides/')}</loc>", sm)
            self.assertIn(f"<loc>{build.abs_(f'/{l}/{SLUG}/')}</loc>", sm)
        self.assertNotIn(SLUG, build.news_sitemap())

    def test_sample_guide_is_not_auto_posted(self):
        # guide: true is already skipped by both scripts; the seeded state is a second lock.
        with open(os.path.join(HERE, "content", "telegram-posted.json"), encoding="utf8") as f:
            tg = json.load(f)["posted"][SLUG]
        self.assertEqual({tg["en"]["status"], tg["ru"]["status"]}, {"seeded"})
        with open(os.path.join(HERE, "content", "facebook-posted.json"), encoding="utf8") as f:
            fb = json.load(f)["posted"][SLUG]
        self.assertEqual(fb["status"], "seeded")


if __name__ == "__main__":
    unittest.main()
