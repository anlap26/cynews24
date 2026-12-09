# -*- coding: utf-8 -*-
"""Homepage 'this week' / афиша block: only current events, self-maintaining."""
import datetime
import re
import unittest

import build

LANGS = ("en", "ru", "el")
STALE_LEAD = (
    "4–6 December",
    "4–6 декабря",
    "4–6 Δεκεμβρίου",
    "weekend-events-4-6-december",
    "things-to-do-cyprus-this-weekend-5-6-december-2026",
)


class WeekendGuideSpan(unittest.TestCase):
    def test_parses_slugs(self):
        self.assertEqual(
            build.weekend_guide_span("weekend-events-4-6-december", "2026-12-02"),
            (datetime.date(2026, 12, 4), datetime.date(2026, 12, 6)),
        )
        self.assertEqual(
            build.weekend_guide_span(
                "things-to-do-cyprus-this-weekend-5-6-december-2026"
            ),
            (datetime.date(2026, 12, 5), datetime.date(2026, 12, 6)),
        )
        self.assertEqual(
            build.weekend_guide_span("weekend-events-14-15-november", "2026-11-14"),
            (datetime.date(2026, 11, 14), datetime.date(2026, 11, 15)),
        )


class CurrentWeekendGuide(unittest.TestCase):
    def tearDown(self):
        build.TODAY = build._today()

    def test_drops_past_guides_on_7_dec(self):
        build.TODAY = "2026-12-07"
        slug, end = build.current_weekend_guide()
        # 4–6 December has ended. The next list, 12–13 December, is still ahead.
        self.assertEqual(slug, "things-to-do-cyprus-this-weekend-12-13-december-2026")
        self.assertEqual(end, "2026-12-13")

    def test_picks_current_guide_on_5_dec(self):
        build.TODAY = "2026-12-05"
        slug, end = build.current_weekend_guide()
        self.assertIsNotNone(slug)
        self.assertEqual(end, "2026-12-06")
        self.assertIn(slug, {
            "weekend-events-4-6-december",
            "things-to-do-cyprus-this-weekend-5-6-december-2026",
        })


class WeekHome(unittest.TestCase):
    def tearDown(self):
        build.TODAY = build._today()

    def test_7_dec_hides_stale_weekend_guide_and_past_events(self):
        build.TODAY = "2026-12-07"
        today = datetime.date.fromisoformat(build.TODAY)
        for lang in LANGS:
            html = build.week_home(lang)
            self.assertIn('class="weekband"', html)
            self.assertIn('timeZone:"Asia/Nicosia"', html)
            self.assertIn("data-date=", html)
            for stale in STALE_LEAD:
                self.assertNotIn(stale, html, lang)
            ends = re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"', html)
            self.assertTrue(ends, lang)
            self.assertLessEqual(html.count('class="weekcard"'), 4, lang)
            for d in ends:
                self.assertGreaterEqual(datetime.date.fromisoformat(d), today, d)
            # Section stays even if client later hides every item
            self.assertIn("weekband-empty", html)
            self.assertIn('hidden', html)
            self.assertIn(f"/{lang}/events/", html)

    def test_empty_bucket_shows_fallback_link(self):
        build.TODAY = "2028-01-01"
        for lang in LANGS:
            html = build.week_home(lang)
            self.assertIn('class="weekband"', html)
            self.assertIn("weekband-empty", html)
            self.assertNotIn("<ul>", html)
            self.assertIn(f"/{lang}/events/", html)
            self.assertIn(build.EVL[lang]["week_empty"], html)
            self.assertNotRegex(html, r'weekband-empty[^>]* hidden')

    def test_event_buckets_skip_ended_events(self):
        build.TODAY = "2026-12-07"
        today = datetime.date.fromisoformat(build.TODAY)
        buckets = build.event_buckets()
        for ev in buckets["week"]:
            end = datetime.date.fromisoformat((ev.get("end") or ev["start"])[:10])
            self.assertGreaterEqual(end, today, ev["id"])
        self.assertTrue(buckets["week"])


if __name__ == "__main__":
    unittest.main()
