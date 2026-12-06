# -*- coding: utf-8 -*-
"""Week-in-review digest and auto-publisher rules (from 6 December 2026)."""
import datetime
import os
import tempfile
import unittest

import build
import news_publish
import week_in_review


class NewsPublishRulesTests(unittest.TestCase):
    def test_impact_helpers_on_a_stub(self):
        body = (
            "Lead paragraph about the bill.\n\n"
            f"## {news_publish.IMPACT_H['en']}\n\n"
            + ("Residents will see the change on their next water bill, which is issued quarterly. " * 8)
            + "\n\n## Next steps\n\nParliament votes next week."
        )
        # 8 * 15 words = 120. Adjust by counting.
        stub = {"body": {"en": build._paras(body)}, "cat": "society", "date": "2026-12-06", "guide": False}
        n = news_publish.impact_word_count(stub, "en")
        self.assertGreaterEqual(n, 80)
        self.assertTrue(news_publish.requires_impact(stub))
        self.assertTrue(news_publish.impact_optional_ok(stub, "en"))

    def test_world_news_may_omit_impact(self):
        stub = {
            "body": {"en": build._paras("A fire in another country with no Cyprus link.")},
            "cat": "world",
            "date": "2026-12-06",
            "guide": False,
        }
        self.assertFalse(news_publish.requires_impact(stub))
        self.assertTrue(news_publish.impact_optional_ok(stub, "en"))
        self.assertEqual(news_publish.impact_word_count(stub, "en"), 0)

    def test_old_cyprus_news_is_not_required_to_have_the_new_heading(self):
        # Pre-rule stories stay as they are.
        old = [s for s in build.STORIES if news_publish.is_cyprus_news(s) and s["date"] < news_publish.PUBLISH_FROM]
        self.assertTrue(old)
        self.assertFalse(any(news_publish.requires_impact(s) for s in old))

    def test_new_auto_published_news_must_be_250_words(self):
        short = [
            (s["slug"], l, news_publish.body_word_count(s, l))
            for s in build.STORIES
            if not s.get("guide") and s["date"] >= news_publish.PUBLISH_FROM
            for l in ("ru", "en", "el")
            if l not in s["missing"] and news_publish.body_word_count(s, l) < news_publish.MIN_PUBLISH_WORDS
        ]
        self.assertEqual(short, [], "auto-published news from 6 Dec 2026 must have 250+ words per language")

    def test_new_cyprus_news_has_impact_section_80_to_120_words(self):
        bad = []
        for s in build.STORIES:
            if not news_publish.requires_impact(s):
                continue
            for l in ("ru", "en", "el"):
                if l in s["missing"]:
                    continue
                n = news_publish.impact_word_count(s, l)
                if not (news_publish.IMPACT_MIN_WORDS <= n <= news_publish.IMPACT_MAX_WORDS):
                    bad.append((s["slug"], l, n))
        self.assertEqual(bad, [], "Cyprus news from 6 Dec 2026 needs the 80–120 word impact section")

    def test_world_news_from_publish_date_if_impact_present_is_80_to_120(self):
        bad = []
        for s in build.STORIES:
            if s.get("guide") or s.get("cat") != "world" or s["date"] < news_publish.PUBLISH_FROM:
                continue
            for l in ("ru", "en", "el"):
                if l in s["missing"]:
                    continue
                if not news_publish.impact_optional_ok(s, l):
                    bad.append((s["slug"], l, news_publish.impact_word_count(s, l)))
        self.assertEqual(bad, [])


class WeekBoundsTests(unittest.TestCase):
    def test_sunday_of_a_wednesday_is_that_week_s_sunday(self):
        # 2 Dec 2026 is a Wednesday; week closes 6 Dec.
        self.assertEqual(week_in_review.sunday_of("2026-12-02"), datetime.date(2026, 12, 6))
        self.assertEqual(week_in_review.sunday_of("2026-12-06"), datetime.date(2026, 12, 6))
        self.assertEqual(week_in_review.sunday_of("2026-11-30"), datetime.date(2026, 12, 6))

    def test_week_bounds_monday_to_sunday(self):
        mon, sun = week_in_review.week_bounds("2026-12-06")
        self.assertEqual(mon, datetime.date(2026, 11, 30))
        self.assertEqual(sun, datetime.date(2026, 12, 6))
        with self.assertRaises(ValueError):
            week_in_review.week_bounds("2026-12-05")


class WeekInReviewGenerateTests(unittest.TestCase):
    def setUp(self):
        self.monday, self.sunday, self.items, self.art = week_in_review.generate("2026-12-06")

    def test_selects_cyprus_news_only(self):
        self.assertTrue(self.items)
        self.assertTrue(all(s["cat"] != "world" and not s.get("guide") and not week_in_review.is_digest(s)
                            for s in self.items))
        slugs = {s["slug"] for s in self.items}
        # A known Cyprus story and a known world story from that week:
        self.assertIn("uk-youth-visas-cyprus-500", slugs)
        self.assertNotIn("china-jikeng-tunnel-fire-26", slugs)

    def test_each_language_is_500_plus_with_seo_fields_and_impact(self):
        for l in ("ru", "en", "el"):
            block = self.art[l]
            self.assertLessEqual(len(block["title"]), 60, (l, block["title"]))
            self.assertTrue(110 <= len(block["desc"]) <= 175, (l, len(block["desc"]), block["desc"]))
            self.assertTrue(block["kw"])
            self.assertGreaterEqual(block["_words"], 500, (l, block["_words"]))
            self.assertTrue(
                news_publish.IMPACT_MIN_WORDS <= block["_impact_words"] <= news_publish.IMPACT_MAX_WORDS,
                (l, block["_impact_words"]),
            )
            self.assertIn(f"## {news_publish.IMPACT_H[l]}", block["body"])
            # Links to our articles and a hub:
            self.assertIn(f"/{l}/", block["body"])
            self.assertIn(f"/{l}/politics/", block["body"])
            # Impact section keeps markdown links to our reports (not stripped titles).
            self.assertGreaterEqual(block["body"].count(f"](/{l}/"), 3)


    def test_schema_and_related_would_render_as_news(self):
        # Load through the same path the site uses, without writing a file that stays in the tree.
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, self.art["slug"] + ".json")
            with open(path, "w", encoding="utf8") as f:
                f.write(week_in_review.dump_article(self.art))
            story = build.load_story(path)
        self.assertFalse(story.get("guide"))
        self.assertEqual(story["cat"], "society")
        html = build.page_article("en", story)
        self.assertIn("NewsArticle", html)
        self.assertIn(news_publish.IMPACT_H["en"], html)
        self.assertIn('name="keywords"', html)
        self.assertRegex(html, r"Related guides|Читайте также|Διαβάστε επίσης")
        self.assertNotIn("noindex", html)
        self.assertGreaterEqual(build.body_words(story, "en"), 500)

    def test_dry_run_does_not_write(self):
        import io
        from contextlib import redirect_stdout
        path = week_in_review.article_path(self.sunday)
        existed = os.path.exists(path)
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = week_in_review.main(["--date", "2026-12-06", "--dry-run"])
        self.assertEqual(rc, 0)
        self.assertEqual(os.path.exists(path), existed)
        self.assertIn("Dry run", buf.getvalue())
