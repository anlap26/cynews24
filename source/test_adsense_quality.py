# -*- coding: utf-8 -*-
"""Guards for the AdSense 'low value content' fixes (December 2026)."""
import re
import unittest

import audit_content
import build
import news_publish

LANGS = ("ru", "en", "el")
ADS_LINE = "google.com, pub-1547877294743851, DIRECT, f08c47fec0942fa0"
TRUST = ("about", "editorial-team", "editorial-policy", "terms", "contact", "privacy", "cookies", "affiliate-disclosure")


def page(l, slug):
    kind = {"about": build.ABOUT, "editorial-policy": build.POLICY, "terms": build.TERMS, "contact": build.CONTACT, "editorial-team": build.TEAM}
    if slug in kind:
        schema = "ContactPage" if slug == "contact" else ("ProfilePage" if slug == "editorial-team" else "WebPage")
        return build.page_info(l, slug, kind[slug][l], schema)
    return {"privacy": lambda: build.page_info(l, slug, build.privacy_for(l), "WebPage"),
            "cookies": lambda: build.page_info(l, slug, build.cookies_for(l), "WebPage"),
            "affiliate-disclosure": lambda: build.page_info(l, slug, build.DISCLOSURE[l], "WebPage")}[slug]()


class AdsenseQualityTests(unittest.TestCase):
    def test_ads_txt_has_the_publisher_line(self):
        self.assertIn(ADS_LINE, build.ADS_TXT.splitlines())

    def test_adsense_script_and_account_meta_on_every_page_kind(self):
        meta = '<meta name="google-adsense-account" content="ca-pub-1547877294743851">'
        story = build.STORIES[0]
        pages = [build.page_home("en"), build.page_article("en", story), page("en", "about")]
        for html in pages:
            self.assertIn(meta, html)
            self.assertIn("adsbygoogle.js?client=ca-pub-1547877294743851", html)

    def test_trust_pages_exist_in_footer_sitemap_and_are_indexable(self):
        sm = build.sitemap()
        for l in LANGS:
            footer = build.footer(l)
            for slug in TRUST:
                html = page(l, slug)
                self.assertNotIn("noindex", re.search(r'<meta name="robots" content="([^"]*)">', html).group(1))
                self.assertIn(f"<loc>https://cynews24.net/{l}/{slug}/</loc>", sm.replace(build.BASE, "https://cynews24.net") if build.BASE != "https://cynews24.net" else sm)
                self.assertIn(f'href="/{l}/{slug}/"', footer)

    def test_trust_pages_have_real_content(self):
        for d in (build.ABOUT, build.POLICY, build.TERMS, build.CONTACT, build.TEAM):
            for l in LANGS:
                text = " ".join(p for _h, ps in d[l]["sections"] for p in ps)
                self.assertGreater(audit_content.words(text), 100, (d[l]["t"], l))

    def test_site_copy_does_not_promise_what_the_site_does_not_do(self):
        """Every story is not in all three languages, and new stories carry no Sources box."""
        banned = ["every story is available in all three", "каждый материал доступен на всех трёх", "ends with a sources box",
                  "lists its sources and links to them", "link to their sources", "with sources linked", "linked sources",
                  "со ссылками на источники", "содержат ссылки на источники", "aggregator", "агрегатор", "συναθροιστ",
                  "παραπέμπουν στις πηγές", "με συνδέσμους στις πηγές"]
        texts = []
        for l in LANGS:
            texts += [build.UI[l]["footer"], build.HOME_D[l]] + list(build.CAT_D[l].values())
            texts += [p for d in (build.ABOUT, build.POLICY, build.TERMS, build.CONTACT, build.TEAM) for _h, ps in d[l]["sections"] for p in ps]
            texts.append(build.AD[l]["pitch"])
        blob = "\n".join(texts).lower()
        for phrase in banned:
            self.assertNotIn(phrase.lower(), blob, phrase)

    def test_partner_script_is_only_on_content_pages(self):
        marker = "emrldtp.com"  # Travelpayouts Drive loader
        self.assertIn(marker, build.TRAVELPAYOUTS_DRIVE)
        self.assertIn(marker, build.page_article("en", build.STORIES[0]))
        for slug in TRUST:
            self.assertNotIn(marker, page("en", slug), slug)

    def test_property_lead_form_only_where_property_is_the_topic(self):
        news = next(s for s in build.STORIES if s["cat"] == "society" and not s.get("guide") and s["slug"] not in build.BBF_BY_SLUG)
        self.assertFalse(build.lead_form_wanted(news))
        self.assertNotIn('id="consult"', build.page_article("en", news))
        re_story = next(s for s in build.STORIES if s["cat"] == "real-estate")
        self.assertTrue(build.lead_form_wanted(re_story))
        self.assertIn('id="consult"', build.page_article("en", re_story))

    def test_thin_category_is_hidden_and_noindex(self):
        thin = [(l, c) for l in LANGS for c in build.CATS if build.cat_thin(l, c)]
        self.assertIn(("en", "sport"), thin)
        for l, c in thin:
            self.assertNotIn(f'href="/{l}/{c}/"', build.header(l, lambda x: f"/{x}/"))
            self.assertIn("noindex", re.search(r'<meta name="robots" content="([^"]*)">', build.page_cat(l, c)).group(1))
            self.assertNotIn(f"<loc>https://cynews24.net/{l}/{c}/</loc>", build.sitemap().replace(build.BASE, "https://cynews24.net"))
        self.assertFalse(build.cat_thin("en", "society"))

    def test_only_one_advertising_link_in_the_main_menu(self):
        nav = build.header("en", lambda x: f"/{x}/")
        self.assertEqual(nav.count('class="promo"'), 1)

    def test_logo_link_has_no_label_that_differs_from_its_text(self):
        self.assertNotIn('class="logo" href="/en/" aria-label', build.header("en", lambda x: f"/{x}/"))

    def test_publisher_block_hidden_until_filled(self):
        empty = build.load_publisher("/nonexistent.json")
        for l in LANGS:
            self.assertEqual(build.publisher_block(l, empty), "")
        filled = dict(empty, editor_name="Test Editor", address="1 Test Street")
        out = build.publisher_block("en", filled)
        self.assertIn("Test Editor", out)
        self.assertIn("1 Test Street", out)

    def test_auto_published_news_from_6_dec_is_at_least_250_words(self):
        """Auto-published news dated on or after 2026-12-06 needs at least 250 words per language."""
        short = [(s["slug"], l, build.body_words(s, l))
                 for s in build.STORIES if not s.get("guide") and s["date"] >= news_publish.PUBLISH_FROM
                 for l in LANGS if l not in s["missing"]
                 if build.body_words(s, l) < news_publish.MIN_PUBLISH_WORDS]
        self.assertEqual(short, [], "auto-published news must have at least 250 words of original body text")

    def test_new_news_is_not_thin(self):
        """News dated on or after 2026-12-04 needs at least 200 words in every language it has."""
        short = [(s["slug"], l, build.body_words(s, l))
                 for s in build.STORIES if not s.get("guide") and s["date"] >= audit_content.NEW_NEWS_FROM
                 for l in LANGS if l not in s["missing"]
                 if build.body_words(s, l) < build.MIN_INDEX_WORDS]
        self.assertEqual(short, [], "new news must have at least 200 words of original body text")

    def test_thin_news_is_noindex_and_out_of_sitemaps(self):
        """News under 200 body words in a language is noindex,follow and is left out of both sitemaps."""
        sm = build.sitemap().replace(build.BASE, "https://cynews24.net")
        news = build.news_sitemap().replace(build.BASE, "https://cynews24.net")
        csv_rows = []
        import csv, os
        path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "docs", "thin-stories.csv")
        with open(path, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                csv_rows.append((int(row["words"]), row["lang"], row["slug"]))
        thin = []
        for s in build.STORIES:
            for l in LANGS:
                if build.story_thin(s, l):
                    # Pages closed on purpose ("noindex": true or "noindex_langs") are not the under-200 list.
                    if not s.get("guide") and build.body_words(s, l) < build.MIN_INDEX_WORDS:
                        thin.append((build.body_words(s, l), l, s["slug"]))
                    html = build.page_article(l, s)
                    robots = re.search(r'<meta name="robots" content="([^"]*)">', html).group(1)
                    self.assertEqual(robots, "noindex,follow", (s["slug"], l))
                    loc = f"<loc>https://cynews24.net/{l}/{s['slug']}/</loc>"
                    self.assertNotIn(loc, sm, (s["slug"], l))
                    self.assertNotIn(loc, news, (s["slug"], l))
        self.assertGreaterEqual(len(thin), 1)
        self.assertEqual(sorted(thin), sorted(csv_rows), "docs/thin-stories.csv must match the current under-200 list")
        long = next(s for s in build.STORIES if not s.get("guide") and "en" in build.indexable_langs(s))
        html = build.page_article("en", long)
        self.assertIn("index", re.search(r'<meta name="robots" content="([^"]*)">', html).group(1))
        self.assertNotIn("noindex", re.search(r'<meta name="robots" content="([^"]*)">', html).group(1))
        self.assertIn(f"<loc>https://cynews24.net/en/{long['slug']}/</loc>", sm)

    def test_about_contact_and_policy_are_generic_and_have_no_placeholders(self):
        """No invented editor, company or address, and no empty 'Publisher details' block."""
        banned = ("the publisher is anna", "publisher: anna", "издатель — анна", "издатель: анна",
                  "εκδότρια είναι η άννα", "εκδότρια: άννα", "[address]", "[name]", "tbd", "todo", "xxxxx")
        for slug, data in (("about", build.ABOUT), ("editorial-policy", build.POLICY), ("contact", build.CONTACT), ("editorial-team", build.TEAM)):
            for l in LANGS:
                html = page(l, slug)
                low = html.lower()
                for phrase in banned:
                    self.assertNotIn(phrase, low, (slug, l, phrase))
                self.assertNotIn('class="publisher"', html)
                self.assertIn("cynews24@gmail.com", html)
                self.assertNotIn("noindex", re.search(r'<meta name="robots" content="([^"]*)">', html).group(1))

    def test_accent_colour_meets_contrast(self):
        def lum(h):
            c = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]
            c = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in c]
            return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]
        acc = re.search(r"--acc:(#[0-9a-f]{6})", build.CSS).group(1)
        for bg in ("#ffffff", "#f5f6f7"):
            a, b = sorted([lum(acc), lum(bg)], reverse=True)
            self.assertGreaterEqual((a + .05) / (b + .05), 4.5, (acc, bg))


if __name__ == "__main__":
    unittest.main()


class CityGuideUniquenessTests(unittest.TestCase):
    CITY_SLUGS = [
        "cost-of-living-nicosia-2026",
        "cost-of-living-limassol-2026",
        "cost-of-living-larnaca-2026",
        "cost-of-living-paphos-2026",
        "cost-of-living-famagusta-ayia-napa-2026",
    ]

    def test_city_guides_are_indexed_and_not_near_duplicates(self):
        """City cost-of-living guides are unique enough to be indexed and listed in the sitemap."""
        sm = build.sitemap().replace(build.BASE, "https://cynews24.net")
        for slug in self.CITY_SLUGS:
            s = build.BYSLUG[slug]
            self.assertFalse(s.get("noindex"), slug)
            for l in LANGS:
                html = build.page_article(l, s)
                robots = re.search(r'<meta name="robots" content="([^"]*)">', html).group(1)
                self.assertNotIn("noindex", robots, (slug, l))
                self.assertIn(f"<loc>https://cynews24.net/{l}/{slug}/</loc>", sm)

        def sixgrams(text):
            words = re.findall(r"\w+", text.lower(), flags=re.UNICODE)
            return {" ".join(words[i:i+6]) for i in range(len(words)-5)}

        from itertools import combinations
        for l in LANGS:
            phrases = {slug: sixgrams("\n".join(build.BYSLUG[slug]["body"][l])) for slug in self.CITY_SLUGS}
            for a, b in combinations(self.CITY_SLUGS, 2):
                inter = len(phrases[a] & phrases[b])
                denom = min(len(phrases[a]), len(phrases[b])) or 1
                self.assertLess(inter / denom, 0.30, (l, a, b, inter / denom))



class EditorialTeamTests(unittest.TestCase):
    def test_editorial_team_page_is_a_profile_of_the_organization(self):
        import json
        for l in LANGS:
            html = page(l, "editorial-team")
            self.assertIn("<h1>", html)
            self.assertNotIn("noindex", re.search(r'<meta name="robots" content="([^"]*)">', html).group(1))
            self.assertIn('<meta name="description"', html)
            self.assertIn('<meta name="keywords"', html)
            nodes = []
            for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
                nodes.append(json.loads(raw))
            profiles = [n for n in nodes if n.get("@type") == "ProfilePage"]
            self.assertEqual(len(profiles), 1, l)
            main = profiles[0]["mainEntity"]
            self.assertEqual(main["@type"], "Organization")
            self.assertEqual(main["url"], f"https://cynews24.net/{l}/editorial-team/")
            self.assertEqual(main["name"], build.TEAM[l]["t"])
            self.assertIn("editorial-policy", html)
            self.assertIn(f'href="/{l}/contact/"', html)

    def test_article_byline_and_author_point_at_the_team_page(self):
        import json
        story = next(s for s in build.STORIES if not s.get("guide") and "en" not in s.get("missing", ()))
        for l in LANGS:
            html = build.page_article(l, story)
            self.assertIn(f'<a href="/{l}/editorial-team/" rel="author">{build.UI[l]["byline"]}</a>', html)
            raw = re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S).group(1)
            # first block may not be the article; find NewsArticle/Article
            found = False
            for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
                node = json.loads(raw)
                if node.get("@type") in ("NewsArticle", "Article"):
                    self.assertEqual(node["author"]["@type"], "Organization")
                    self.assertEqual(node["author"]["url"], f"https://cynews24.net/{l}/editorial-team/")
                    self.assertEqual(node["author"]["name"], build.UI[l]["byline"])
                    found = True
            self.assertTrue(found, l)
