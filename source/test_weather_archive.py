# -*- coding: utf-8 -*-
import copy
import datetime
import json
import os
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import build
import weather_archive as wa
import weather_archive_render as wr
import weather_page

ROOT = Path(wa.ROOT)


def payload(extra, null_from=None):
    if "past_days" in extra:
        today = datetime.date.fromisoformat(extra["_today"]) if "_today" in extra else None
        days = []
    else:
        start = datetime.date.fromisoformat(extra["start_date"])
        end = datetime.date.fromisoformat(extra["end_date"])
        days = [(start + datetime.timedelta(days=i)).isoformat() for i in range((end-start).days+1)]
    return make_payload(days, null_from)


def make_payload(days, null_from=None, rain=0.0):
    out = []
    for i, _ in enumerate(wa.CITIES):
        daily = {"time": list(days)}
        for name, api, _ in wa.FIELDS:
            base = {"tmax": 18.0 + i, "tmin": 8.0 - i, "precip": rain, "wind": 12.0}[name]
            daily[api] = [None if null_from and d >= null_from else base for d in days]
        out.append({"daily": daily, "daily_units": {api: unit for _, api, unit in wa.FIELDS}})
    return out


class UpdateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = self.tmp.name
        self.calls = []
        self.today = None
        self.null_from = None
        self.fail_archive = False
        self.fail_recent = False

    def fetch(self, endpoint, extra):
        self.calls.append((endpoint, dict(extra)))
        if endpoint == wa.ARCHIVE_API:
            if self.fail_archive:
                raise OSError("archive unavailable")
            return payload(extra, self.null_from)
        if self.fail_recent:
            raise OSError("recent unavailable")
        today = datetime.date.fromisoformat(self.today)
        span = int(extra["past_days"])
        days = [(today + datetime.timedelta(days=i)).isoformat() for i in range(-span, 2)]
        return make_payload(days, rain=2.0)

    def run_update(self, day):
        self.today = day
        return wa.update(day, directory=self.dir, fetch=self.fetch, log=lambda *a: None)

    def data(self):
        return wa.load_all(self.dir)

    def test_fallback_is_labelled_and_replaced_by_archive(self):
        self.null_from = "2026-12-27"
        self.run_update("2027-01-01")
        d = self.data()
        self.assertEqual(list(d), ["2026-12", "2027-01"])
        self.assertEqual(len(d["2026-12"]["days"]), 31)
        self.assertEqual(d["2026-12"]["days"]["2026-12-26"]["limassol"]["source"], "archive")
        self.assertEqual(d["2026-12"]["days"]["2026-12-31"]["paphos"]["source"], "recent")
        self.assertEqual(d["2027-01"]["days"], {})

        self.null_from = None
        self.run_update("2027-01-02")
        d = self.data()
        self.assertEqual(d["2026-12"]["days"]["2026-12-31"]["paphos"]["source"], "archive")
        self.assertEqual(list(d["2027-01"]["days"]), ["2027-01-01"])
        self.assertEqual(self.run_update("2027-01-02")["changed"], [])

    def test_outage_keeps_existing_data_and_creates_new_month(self):
        self.run_update("2027-01-31")
        before = copy.deepcopy(self.data())
        self.fail_archive = self.fail_recent = True
        result = self.run_update("2027-02-01")
        d = self.data()
        self.assertEqual(len(result["errors"]), 2)
        self.assertEqual(d["2026-12"], before["2026-12"])
        self.assertEqual(d["2027-01"], before["2027-01"])
        self.assertEqual(d["2027-02"]["days"], {})

        self.fail_archive = self.fail_recent = False
        self.run_update("2027-02-02")
        d = self.data()
        self.assertEqual(len(d["2027-01"]["days"]), 31)
        self.assertEqual(list(d["2027-02"]["days"]), ["2027-02-01"])

    def test_recovers_months_after_missed_runs(self):
        self.run_update("2027-01-01")
        self.run_update("2027-03-02")
        d = self.data()
        self.assertEqual(list(d), ["2026-12", "2027-01", "2027-02", "2027-03"])
        self.assertEqual(len(d["2027-02"]["days"]), 28)
        self.assertEqual(list(d["2027-03"]["days"]), ["2027-03-01"])

    def test_saved_data_contains_only_past_days(self):
        today = wa.today_cyprus().isoformat()
        for key, d in wa.load_all().items():
            for day in d["days"]:
                self.assertLess(day, today)


class PageTests(unittest.TestCase):
    def test_monthly_pages_in_three_languages(self):
        months = wa.load_all()
        self.assertIn("2026-12", months)
        self.assertIn("2027-01", months)
        sitemap = build.sitemap()
        for key, d in months.items():
            for lang in ("en", "ru", "el"):
                p = wa.path(lang, key)
                html = wr.render(build, lang, key, months)
                self.assertIn(f'<link rel="canonical" href="https://cynews24.net{p}">', html)
                self.assertNotIn('<meta name="robots" content="noindex', html)
                self.assertIn(f"<loc>https://cynews24.net{p}</loc>", sitemap)
                self.assertIn("https://open-meteo.com/en/docs/historical-weather-api", html)
                for other in ("en", "ru", "el"):
                    self.assertIn(f'hreflang="{other}" href="https://cynews24.net{wa.path(other, key)}"', html)
                types = []
                for chunk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
                    node = json.loads(chunk)
                    types.append(node.get("@type"))
                for kind in ("WebPage", "BreadcrumbList", "FAQPage"):
                    self.assertEqual(types.count(kind), 1, (lang, key, kind))
                related = re.search(r'<section id="related">.*?</section>', html, re.S).group(0)
                self.assertEqual(related.count("<a "), 3)
                for city, _, _ in wa.CITIES:
                    self.assertIn(f'<h2 id="{city}">', html)
                self.assertIn(f'href="{p}"', weather_page.render(build, lang))

    def test_titles_and_december_tables(self):
        html = wr.render(build, "en", "2026-12")
        self.assertIn("<h1>Cyprus weather in December 2026: daily temperatures and rain</h1>", html)
        self.assertEqual(html.count('<time datetime="2026-12-01"'), 4)
        self.assertEqual(html.count('<time datetime="2026-12-31"'), 4)
        self.assertIn("<h1>Погода на Кипре в декабре 2026: температура и осадки по дням</h1>",
                      wr.render(build, "ru", "2026-12"))

    def test_old_daily_forecasts_link_to_their_month(self):
        count = 0
        for slug, story in build.BYSLUG.items():
            if not weather_page.is_archive(slug):
                continue
            m = re.match(r"cyprus-weather-\d+-([a-z]+)-(\d{4})", slug)
            key = f"{m.group(2)}-{weather_page.MONTHS.index(m.group(1))+1:02d}"
            for lang in ("en", "ru", "el"):
                count += 1
                html = build.page_article(lang, story)
                self.assertIn(f'href="{wa.path(lang, key)}"', html, (lang, slug))
                self.assertIn('<meta name="robots" content="noindex,follow">', html)
        self.assertGreater(count, 0)

    def test_archive_workflow_is_separate_and_skips_social(self):
        workflow = (ROOT / ".github/workflows/weather-archive.yml").read_text(encoding="utf8")
        self.assertIn("[skip-social]", workflow)
        self.assertNotIn("secrets.", workflow)
        self.assertNotIn("facebook", workflow.lower())
        self.assertNotIn("telegram", workflow.lower())
        self.assertNotIn("workflow_run", workflow)
        social = (ROOT / ".github/workflows/weather-social.yml").read_text(encoding="utf8")
        self.assertIn('workflows: ["Build site"]', social)
        self.assertNotIn("Update weather archive", social)
