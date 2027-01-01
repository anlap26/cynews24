# -*- coding: utf-8 -*-
"""Unit tests for the old-guide Facebook backlog. No network and no posts."""
from __future__ import annotations

import datetime
import html
import json
import os
import tempfile
import unittest

import facebook_backlog as bl
import facebook_post as fb

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
QUEUE = os.path.join(HERE, "content", "facebook-backlog.json")
STATE = os.path.join(HERE, "content", "facebook-posted.json")
ARTICLES = os.path.join(HERE, "content", "articles")
UTC = datetime.timezone.utc


def page(title: str, slug: str, *, noindex: bool = False, canonical: str | None = None,
         extra: str = "", lang: str = "en") -> bytes:
    robots = "noindex,follow" if noindex else "index,follow,max-image-preview:large"
    escaped = html.escape(title, quote=True)
    canonical = canonical or f"https://cynews24.net/{lang}/{slug}/"
    return (
        f'<!doctype html><html lang="{lang}"><head><title>{escaped} | CyNews 24</title>'
        f'<meta name="robots" content="{robots}">'
        f'<link rel="canonical" href="{canonical}">'
        f'<meta property="og:title" content="{escaped}">'
        f'<meta property="og:description" content="Lead.">'
        f'<meta property="og:image" content="https://cynews24.net/assets/img/{slug}-og.jpg">'
        f"{extra}</head><body><h1>{escaped}</h1></body></html>"
    ).encode("utf-8")


def jpeg() -> bytes:
    return b"\xff\xd8\xff" + b"x" * 120


def guide(slug: str, title: str | None = None) -> fb.Article:
    title = title or f"Guide about {slug.replace('-', ' ')}"
    return fb.Article(slug, "society", datetime.date(2026, 11, 27),
                      {"en": title, "ru": title, "el": ""},
                      {"en": f"Lead sentence for {slug}. Second sentence.", "ru": "", "el": ""},
                      {"en": True, "ru": True, "el": False}, slug, slug)


class Harness:
    def __init__(self, slugs, *, pages=None, state=None, send=None, excluded=None, queue_extra=None):
        self.guides = {s: guide(s) for s in slugs}
        self.queue = [{"slug": s, **(queue_extra or {}).get(s, {})} for s in slugs]
        self.excluded = excluded or {}
        self.state = state or fb.empty_state()
        self.pages = pages or {}
        self.sent = []
        self.saves = 0
        self.logs = []
        self._send = send

    def page_get(self, url):
        slug = url.rstrip("/").split("/")[-1]
        return self.pages.get(slug, (200, page(self.guides[slug].titles["en"], slug), ""))

    def send(self, payload):
        if self._send:
            result = self._send(payload)
            if result[0]:
                self.sent.append(payload)
            return result
        self.sent.append(payload)
        return True, f"post{len(self.sent)}"

    def save(self):
        self.saves += 1

    def run(self, *, now=None, today="2026-12-24", dry_run=False, token="token", page_id="8690"):
        now = now or datetime.datetime(2026, 12, 24, 20, 0, tzinfo=UTC)
        return bl.run_backlog(
            self.queue, self.excluded, self.guides, self.state,
            today=datetime.date.fromisoformat(today), now=now, token=token, page_id=page_id,
            dry_run=dry_run, base="https://cynews24.net", page_get=self.page_get,
            image_get=lambda url: (200, jpeg()), send=self.send,
            probe=lambda: (True, "CyNews24"), log=self.logs.append, save=self.save,
        )


class OnePerRunTests(unittest.TestCase):
    def test_one_guide_per_run_in_queue_order(self):
        h = Harness(["first-guide", "second-guide", "third-guide"])
        self.assertEqual(h.run(), 0)
        self.assertEqual(len(h.sent), 1)
        self.assertIn("/en/first-guide/?utm_source=facebook", h.sent[0]["link"])
        self.assertEqual(h.state["posted"]["first-guide"]["bucket"], "backlog")
        self.assertNotIn("second-guide", h.state["posted"])
        # The next run, within the hour, posts nothing.
        self.assertEqual(h.run(now=datetime.datetime(2026, 12, 24, 20, 30, tzinfo=UTC)), 0)
        self.assertEqual(len(h.sent), 1)
        # After the gap the next guide goes out, again only one.
        self.assertEqual(h.run(now=datetime.datetime(2026, 12, 24, 21, 0, tzinfo=UTC)), 0)
        self.assertEqual(len(h.sent), 2)
        self.assertIn("/en/second-guide/", h.sent[1]["link"])

    def test_gap_is_fifty_minutes(self):
        self.assertEqual(bl.BACKLOG_MIN_GAP, datetime.timedelta(minutes=50))
        h = Harness(["a-guide", "b-guide"])
        h.run()
        h.run(now=datetime.datetime(2026, 12, 24, 20, 49, tzinfo=UTC))
        self.assertEqual(len(h.sent), 1)
        h.run(now=datetime.datetime(2026, 12, 24, 20, 50, tzinfo=UTC))
        self.assertEqual(len(h.sent), 2)

    def test_message_matches_existing_guide_style(self):
        h = Harness(["rent-guide"])
        h.run()
        article = h.guides["rent-guide"]
        self.assertEqual(h.sent[0], fb.build_post(article, "en", "https://cynews24.net"))
        self.assertTrue(h.sent[0]["message"].endswith("#Society #Cyprus #CyprusNews"))

    def test_dry_run_posts_nothing_and_saves_nothing(self):
        h = Harness(["a-guide"])
        self.assertEqual(h.run(dry_run=True), 0)
        self.assertEqual(h.sent, [])
        self.assertEqual(h.saves, 0)
        self.assertEqual(h.state["posted"], {})

    def test_missing_secret_posts_nothing(self):
        h = Harness(["a-guide"])
        self.assertEqual(h.run(token=""), 0)
        self.assertEqual(h.sent, [])
        self.assertEqual(h.state["posted"], {})


class DuplicateTests(unittest.TestCase):
    def test_recorded_guides_are_not_posted_again_in_first_pass(self):
        state = fb.empty_state()
        state["posted"]["a-guide"] = {"at": "2026-12-01T00:00:00Z", "lang": "en", "status": "sent"}
        state["posted"]["b-guide"] = {"at": "2026-12-01T00:00:00Z", "lang": "en", "status": "seeded"}
        h = Harness(["a-guide", "b-guide", "c-guide"], state=state)
        h.run()
        self.assertEqual(len(h.sent), 1)
        self.assertIn("/en/c-guide/", h.sent[0]["link"])
        h.run(now=datetime.datetime(2026, 12, 24, 22, 0, tzinfo=UTC))
        h.run(now=datetime.datetime(2026, 12, 25, 2, 0, tzinfo=UTC))
        self.assertEqual(len(h.sent), 1)

    def test_recorded_under_file_name_counts(self):
        state = fb.empty_state()
        state["posted"]["old-file-name"] = {"at": "2026-12-01T00:00:00Z", "lang": "en", "status": "sent"}
        h = Harness(["a-guide"])
        h.guides["a-guide"] = fb.Article("a-guide", "society", datetime.date(2026, 11, 27),
                                         {"en": "Guide about a guide", "ru": "", "el": ""},
                                         {"en": "Lead.", "ru": "", "el": ""},
                                         {"en": True, "ru": False, "el": False}, None, "old-file-name")
        h.state = state
        self.assertEqual(bl.pending(h.queue, h.excluded, h.guides, h.state,
                                    datetime.date(2026, 12, 24), h.logs.append), [])
        h.run()
        # Not posted as a first pass; only the repeat cycle includes it again.
        self.assertEqual(len(h.sent), 1)
        self.assertEqual([r["slug"] for r in h.state["repeat"].values()], ["a-guide"])
        self.assertEqual(set(h.state["posted"]), {"old-file-name"})

    def test_state_refreshed_from_main_before_posting(self):
        h = Harness(["a-guide", "b-guide"])

        def reload_state():
            h.state["posted"]["a-guide"] = {"at": "2026-12-24T19:59:00Z", "lang": "en", "status": "sent"}
        code = bl.run_backlog(
            h.queue, h.excluded, h.guides, h.state,
            today=datetime.date(2026, 12, 24), now=datetime.datetime(2026, 12, 24, 20, 0, tzinfo=UTC),
            token="t", page_id="p", dry_run=False, base="https://cynews24.net", page_get=h.page_get,
            image_get=lambda url: (200, jpeg()), send=h.send, probe=lambda: (True, "CyNews24"),
            log=h.logs.append, save=h.save, reload_state=reload_state,
        )
        self.assertEqual(code, 0)
        self.assertEqual(len(h.sent), 1)
        self.assertIn("/en/b-guide/", h.sent[0]["link"])


class FailureSkipTests(unittest.TestCase):
    def test_broken_pages_are_skipped_and_left_unmarked(self):
        pages = {
            "gone-guide": (404, b"", ""),
            "moved-guide": (301, b"", ""),
            "hidden-guide": (200, page("Guide about hidden guide", "hidden-guide", noindex=True), ""),
            "merged-guide": (200, page("Guide about merged guide", "merged-guide",
                                       canonical="https://cynews24.net/en/other-guide/"), ""),
            "atex-guide": (200, page("Guide about atex guide", "atex-guide",
                                     extra="<p>A project by ATEX Developers Ltd</p>"), ""),
            "header-guide": (200, page("Guide about header guide", "header-guide"), "noindex"),
        }
        order = ["gone-guide", "moved-guide", "hidden-guide", "merged-guide", "atex-guide",
                 "header-guide", "good-guide", "later-guide"]
        h = Harness(order, pages=pages)
        self.assertEqual(h.run(), 0)
        self.assertEqual(len(h.sent), 1)
        self.assertIn("/en/good-guide/", h.sent[0]["link"])
        for slug in pages:
            self.assertNotIn(slug, h.state["posted"])

    def test_missing_image_is_skipped(self):
        h = Harness(["a-guide", "b-guide"])
        h_image = lambda url: (404, b"") if "a-guide" in url else (200, jpeg())
        bl.run_backlog(
            h.queue, h.excluded, h.guides, h.state,
            today=datetime.date(2026, 12, 24), now=datetime.datetime(2026, 12, 24, 20, 0, tzinfo=UTC),
            token="t", page_id="p", dry_run=False, base="https://cynews24.net", page_get=h.page_get,
            image_get=h_image, send=h.send, probe=lambda: (True, "CyNews24"),
            log=h.logs.append, save=h.save,
        )
        self.assertEqual(len(h.sent), 1)
        self.assertIn("/en/b-guide/", h.sent[0]["link"])
        self.assertNotIn("a-guide", h.state["posted"])

    def test_facebook_rejection_stops_the_run(self):
        h = Harness(["a-guide", "b-guide"], send=lambda payload: (False, "Invalid OAuth access token; code=190"))
        self.assertEqual(h.run(), 1)
        self.assertEqual(h.sent, [])
        self.assertEqual(h.state["posted"], {})
        self.assertTrue(any("code=190" in line for line in h.logs))
        self.assertTrue(any("no other backlog item" in line for line in h.logs))

    def test_changed_live_title_is_accepted_but_other_page_is_not(self):
        title = "Cost of living in Cyprus 2026: monthly budget for one, a couple and a family"
        changed = page("Living costs in Cyprus 2026: monthly budget", "cost-guide")
        self.assertEqual(bl.page_problem(200, changed, "", "cost-guide", title), "")
        other = page("Weekend events in Limassol", "cost-guide")
        self.assertIn("title", bl.page_problem(200, other, "", "cost-guide", title))


class ExclusionTests(unittest.TestCase):
    def test_excluded_and_expired_guides_are_not_posted(self):
        h = Harness(["christmas-hours", "dated-holiday", "good-guide"],
                    excluded={"christmas-hours": "seasonal"},
                    queue_extra={"dated-holiday": {"valid_until": "2026-12-20"}})
        h.run()
        self.assertEqual(len(h.sent), 1)
        self.assertIn("/en/good-guide/", h.sent[0]["link"])

    def test_dated_guide_posts_before_its_date(self):
        h = Harness(["dated-holiday"], queue_extra={"dated-holiday": {"valid_until": "2027-01-06"}})
        h.run()
        self.assertEqual(len(h.sent), 1)

    def test_atex_project_slugs_are_refused(self):
        for slug in ("bellissimo", "olivia", "the-city-home-2"):
            self.assertIn("Atex", bl.page_problem(200, page("Project", slug, canonical=f"https://cynews24.net/en/{slug}/"), "", slug, "Project"))

    def test_repository_queue_matches_the_old_guides(self):
        queue, excluded = bl.load_queue(QUEUE)
        state = fb.load_state(STATE)
        guides = bl.load_guides(ARTICLES)
        old = set()
        for name in os.listdir(ARTICLES):
            if name.endswith(".json") and bl.is_old_guide(os.path.join(ARTICLES, name)):
                article = fb.load_article(os.path.join(ARTICLES, name))
                if not fb.article_marked(state, article) or state["posted"].get(article.slug, {}).get("bucket") == "backlog":
                    old.add(article.slug)
        listed = {entry["slug"] for entry in queue} | set(excluded)
        self.assertEqual(listed, old)
        for slug in listed:
            self.assertNotIn(slug, bl.ATEX_SLUGS)
        for slug in ("cyprus-christmas-new-year-opening-hours-2026", "cyprus-schengen-2026"):
            self.assertIn(slug, excluded)


class WorkflowTests(unittest.TestCase):
    def test_backlog_workflow_is_separate_and_shares_the_lock(self):
        with open(os.path.join(ROOT, ".github", "workflows", "facebook-backlog.yml"), encoding="utf-8") as handle:
            text = handle.read()
        with open(os.path.join(ROOT, ".github", "workflows", "facebook.yml"), encoding="utf-8") as handle:
            normal = handle.read()
        self.assertIn("group: facebook-post", text)
        self.assertIn("group: facebook-post", normal)
        self.assertIn("cancel-in-progress: false", text)
        self.assertIn("facebook_backlog.py", text)
        self.assertNotIn("telegram_post", text)
        self.assertNotIn("telegram_digest", text)
        self.assertIn("secrets.FB_PAGE_TOKEN", text)
        self.assertIn("secrets.FB_PAGE_ID", text)
        self.assertNotIn("workflow_run", text)
        self.assertNotIn('cron: "0 16', text)
        self.assertNotIn("facebook_backlog", normal)


if __name__ == "__main__":
    unittest.main()
