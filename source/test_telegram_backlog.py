# -*- coding: utf-8 -*-
"""Unit tests for the Telegram old-guide backlog. No network and no posts."""
from __future__ import annotations

import datetime
import html
import json
import os
import unittest

import telegram_backlog as tb
import telegram_post as tg

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
QUEUE = os.path.join(HERE, "content", "telegram-backlog.json")
FB_QUEUE = os.path.join(HERE, "content", "facebook-backlog.json")
UTC = datetime.timezone.utc


def page(title: str, lang: str, slug: str, *, noindex: bool = False) -> bytes:
    robots = "noindex,follow" if noindex else "index,follow"
    escaped = html.escape(title, quote=True)
    return (
        f'<!doctype html><html lang="{lang}"><head><title>{escaped} | CyNews 24</title>'
        f'<meta name="robots" content="{robots}">'
        f'<link rel="canonical" href="https://cynews24.net/{lang}/{slug}/">'
        f"</head><body><h1>{escaped}</h1></body></html>"
    ).encode("utf-8")


def jpeg() -> bytes:
    return b"\xff\xd8\xff" + b"x" * 120


def guide(slug: str, *, ru: bool = True, en: bool = True) -> tg.Article:
    title = f"Guide {slug}"
    return tg.Article(
        slug, "society", datetime.date(2026, 11, 27),
        {"ru": title if ru else "", "en": title if en else ""},
        {"ru": "Лид." if ru else "", "en": "Lead." if en else ""},
        {"ru": ru, "en": en}, "pic", slug,
    )


class Harness:
    def __init__(self, guides, *, pages=None, send=None, queue_extra=None, excluded=None):
        self.guides = {g.slug: g for g in guides}
        self.queue = [{"slug": g.slug, **(queue_extra or {}).get(g.slug, {})} for g in guides]
        self.excluded = excluded or {}
        self.state = tb.empty_state()
        self.pages = pages or {}
        self.sent = []
        self.saved_before_send = []
        self.logs = []
        self._send = send
        self.save_fails = False

    def page_get(self, url):
        parts = url.rstrip("/").split("/")
        slug, lang = parts[-1], parts[-2]
        return self.pages.get((slug, lang), (200, page(self.guides[slug].titles[lang] or "x", lang, slug), ""))

    def send(self, payload):
        self.saved_before_send.append(json.loads(json.dumps(self.state)))
        if self._send:
            result = self._send(payload)
            if result[0]:
                self.sent.append(payload)
            return result
        self.sent.append(payload)
        return True, str(100 + len(self.sent))

    def save(self):
        if self.save_fails:
            raise SystemExit("push failed")

    def run(self, *, now=None, today="2026-12-25", dry_run=False, token="token"):
        now = now or datetime.datetime(2026, 12, 25, 7, 0, tzinfo=UTC)
        return tb.run(
            self.queue, self.excluded, self.guides, self.state,
            now=now, today=datetime.date.fromisoformat(today), token=token, dry_run=dry_run,
            base="https://cynews24.net", page_get=self.page_get, image_get=lambda url: (200, jpeg()),
            send=self.send, log=self.logs.append, save=self.save,
        )


def later(hours):
    return datetime.datetime(2026, 12, 25, 7, 0, tzinfo=UTC) + datetime.timedelta(hours=hours)


class QueueRunTests(unittest.TestCase):
    def test_one_guide_both_channels_same_run_and_silent(self):
        h = Harness([guide("first"), guide("second")])
        self.assertEqual(h.run(), 0)
        self.assertEqual([p["chat_id"] for p in h.sent], ["@cynews24", "@cynews24en"])
        self.assertTrue(all(p["disable_notification"] is True for p in h.sent))
        self.assertIn("/ru/first/", h.sent[0]["url"])
        self.assertIn("/en/first/", h.sent[1]["url"])
        self.assertEqual(h.state["posted"]["first"]["ru"]["status"], "sent")
        self.assertNotIn("second", h.state["posted"])

    def test_gap_blocks_a_second_run_within_fifty_minutes(self):
        h = Harness([guide("first"), guide("second")])
        h.run()
        h.run(now=later(0) + datetime.timedelta(minutes=49))
        self.assertEqual(len(h.sent), 2)
        h.run(now=later(0) + datetime.timedelta(minutes=50))
        self.assertEqual(len(h.sent), 4)
        self.assertIn("/ru/second/", h.sent[2]["url"])

    def test_missing_language_posts_only_the_other(self):
        h = Harness([guide("ru-only", en=False)])
        h.run()
        self.assertEqual([p["chat_id"] for p in h.sent], ["@cynews24"])

    def test_attempt_is_saved_before_sending(self):
        h = Harness([guide("first")])
        h.run()
        self.assertEqual(h.saved_before_send[0]["posted"]["first"]["ru"]["status"], "sending")

    def test_failed_save_before_sending_sends_nothing(self):
        h = Harness([guide("first")])
        h.save_fails = True
        self.assertEqual(h.run(), 1)
        self.assertEqual(h.sent, [])

    def test_post_format_matches_normal_telegram_posts(self):
        g = guide("first")
        h = Harness([g])
        h.run()
        expected = tg.build_post(g, "ru", "https://cynews24.net")
        got = dict(h.sent[0])
        self.assertTrue(got.pop("disable_notification"))
        self.assertEqual(got, expected)
        self.assertIn("utm_source=telegram", got.get("caption", "") + json.dumps(got))

    def test_dry_run_sends_nothing(self):
        h = Harness([guide("first")])
        h.run(dry_run=True)
        self.assertEqual(h.sent, [])
        self.assertEqual(h.state["posted"], {})


class DuplicateTests(unittest.TestCase):
    def test_failure_after_one_channel_does_not_duplicate_it(self):
        calls = []

        def send(payload):
            calls.append(payload["chat_id"])
            if payload["chat_id"] == "@cynews24en":
                return False, "Bad Gateway"
            return True, "5"
        h = Harness([guide("first"), guide("second")], send=send)
        self.assertEqual(h.run(), 1)
        self.assertEqual(calls, ["@cynews24", "@cynews24en"])
        self.assertEqual(h.state["posted"]["first"]["ru"]["status"], "sent")
        self.assertEqual(h.state["posted"]["first"]["en"]["status"], "sending")
        # Next run, after the gap: neither channel of "first" is sent again; the next guide goes out.
        h.run(now=later(1))
        self.assertEqual(calls[2:], ["@cynews24", "@cynews24en"])
        self.assertIn("/ru/second/", h.sent[-1]["url"])


    def test_crash_left_sending_is_not_resent(self):
        h = Harness([guide("first")])
        h.state["posted"]["first"] = {"ru": {"at": "2026-12-25T05:00:00Z", "status": "sending"}}
        h.run()
        self.assertEqual([p["chat_id"] for p in h.sent], ["@cynews24en"])

    def test_each_guide_once_in_the_first_pass(self):
        h = Harness([guide("a"), guide("b")])
        for i in range(6):
            h.run(now=later(i))
        # Two guides, both channels; afterwards the repeat waits for the 3-day gap.
        self.assertEqual(len(h.sent), 4)
        self.assertTrue(any("first pass is complete" in line for line in h.logs))


def dec(day, hour, minute=7):
    from zoneinfo import ZoneInfo
    return datetime.datetime(2026, 12, int(day), hour, minute, tzinfo=ZoneInfo("Asia/Nicosia"))


def cyprus(day, hour, minute=7):
    from zoneinfo import ZoneInfo
    return datetime.datetime(2027, 1, day, hour, minute, tzinfo=ZoneInfo("Asia/Nicosia"))


class RepeatTests(unittest.TestCase):
    def finished(self, guides, **kw):
        h = Harness(guides, **kw)
        # First pass on 25 Dec 2026, one guide per hour.
        for i in range(len(guides)):
            h.run(now=later(i))
        self.assertEqual(len(h.sent), 2 * len(guides))
        return h

    def test_repeat_three_slots_a_day_right_after_first_pass(self):
        from zoneinfo import ZoneInfo
        tz = ZoneInfo("Asia/Nicosia")
        guides = [guide(f"g{i}") for i in range(6)]
        h = self.finished(guides)
        # First pass ended on 25 Dec; on 27 Dec fewer than 3 days have passed, nothing repeats.
        h.run(now=datetime.datetime(2026, 12, 27, 10, 7, tzinfo=tz), today="2026-12-27")
        self.assertEqual(len(h.sent), 12)
        # 29 Dec: 3 days after the first pass, the repeat starts without waiting 14 days.
        h.run(now=dec(29, 9), today="2026-12-29")
        self.assertEqual(len(h.sent), 12)
        h.run(now=dec(29, 10), today="2026-12-29")
        self.assertEqual(len(h.sent), 14)
        self.assertIn("/ru/g0/", h.sent[-2]["url"])
        self.assertEqual([p["chat_id"] for p in h.sent[-2:]], ["@cynews24", "@cynews24en"])
        self.assertTrue(all(p["disable_notification"] is True for p in h.sent))
        # Same slot again (fallback run): nothing.
        h.run(now=dec(29, 11), today="2026-12-29")
        self.assertEqual(len(h.sent), 14)
        h.run(now=dec(29, 14), today="2026-12-29")
        h.run(now=dec(29, 18, 40), today="2026-12-29")
        self.assertEqual(len(h.sent), 18)
        self.assertIn("/ru/g1/", h.sent[-4]["url"])
        self.assertIn("/ru/g2/", h.sent[-2]["url"])
        # Next day continues with the guide posted longest ago.
        h.run(now=dec(30, 10), today="2026-12-30")
        self.assertIn("/ru/g3/", h.sent[-2]["url"])

    def test_repeat_takes_the_guide_posted_longest_ago(self):
        guides = [guide(f"g{i}") for i in range(4)]
        h = self.finished(guides)
        # g0 was shown again on 26 Dec, so the longest-ago guide is g1, not g0.
        h.state["repeat"] = [{"slug": "g0", "slot": "2026-12-26T10", "at": "2026-12-26T08:07:00Z",
                              "ru": {"at": "2026-12-26T08:07:00Z", "status": "sent"},
                              "en": {"at": "2026-12-26T08:07:00Z", "status": "sent"}}]
        h.run(now=dec(30, 10), today="2026-12-30")
        self.assertIn("/ru/g1/", h.sent[-2]["url"])

    def test_sixty_six_guides_no_day_without_a_post_after_first_pass(self):
        from zoneinfo import ZoneInfo
        tz = ZoneInfo("Asia/Nicosia")
        guides = [guide(f"g{i:02d}") for i in range(66)]
        h = Harness(guides)
        start = datetime.datetime(2026, 12, 25, 8, 44, tzinfo=tz)
        posts = []  # (moment, slug) of every guide sent, first pass and repeat
        first_pass_done = None
        moment = start
        end = start + datetime.timedelta(days=60)
        while moment < end:
            before = len(h.sent)
            h.run(now=moment, today=moment.date().isoformat())
            if len(h.sent) > before:
                url = h.sent[before]["url"]
                slug = url.rstrip("/").split("/")[-1].split("?")[0]
                posts.append((moment, slug))
            if first_pass_done is None and not any(
                tb.guide_open(h.state, g.slug, g) for g in guides
            ):
                first_pass_done = moment
            moment += datetime.timedelta(minutes=30)
        self.assertIsNotNone(first_pass_done)
        days_with_posts = {m.date() for m, _ in posts}
        day = first_pass_done.date() + datetime.timedelta(days=1)
        last_day = end.date() - datetime.timedelta(days=1)
        while day <= last_day:
            self.assertIn(day, days_with_posts, f"no post on {day}")
            day += datetime.timedelta(days=1)
        # Repeats start right after the first pass, not 14 days later.
        repeats = [(m, s) for m, s in posts if m > first_pass_done]
        self.assertTrue(repeats)
        self.assertLess(repeats[0][0] - first_pass_done, datetime.timedelta(days=1, hours=12))
        # The same guide never repeats within 3 days.
        seen = {}
        for m, s in posts:
            if s in seen:
                self.assertGreaterEqual(m - seen[s], datetime.timedelta(days=3), s)
            seen[s] = m
        # Later the gap between repeats of one guide is well above 3 days.
        gaps = []
        last = {}
        for m, s in repeats:
            if s in last:
                gaps.append(m - last[s])
            last[s] = m
        self.assertTrue(gaps)
        self.assertGreaterEqual(min(gaps), datetime.timedelta(days=20))

    def test_repeat_skips_recent_dated_and_removed_guides(self):
        guides = [guide("dated"), guide("gone"), guide("ok")]
        h = self.finished(guides, queue_extra={"dated": {"valid_until": "2027-01-07"}})
        h.pages[("gone", "ru")] = (404, b"", "")
        h.pages[("gone", "en")] = (404, b"", "")
        h.run(now=cyprus(9, 10), today="2027-01-09")
        self.assertEqual(len(h.sent), 8)
        self.assertIn("/ru/ok/", h.sent[-2]["url"])

    def test_repeat_failure_after_one_channel_is_not_duplicated(self):
        def send(payload):
            if payload["chat_id"] == "@cynews24en" and "/en/g0/" in payload["url"] and h.state.get("repeat"):
                return False, "Bad Gateway"
            return True, "7"
        guides = [guide("g0"), guide("g1")]
        h = self.finished(guides)
        h._send = send
        h.run(now=cyprus(9, 10), today="2027-01-09")
        entry = h.state["repeat"][-1]
        self.assertEqual(entry["ru"]["status"], "sent")
        self.assertEqual(entry["en"]["status"], "failed")
        before = len(h.sent)
        h.run(now=cyprus(9, 11), today="2027-01-09")
        self.assertEqual(len(h.sent), before)
        self.assertFalse(any("/g0/" in p["url"] for p in h.sent[before:]))


class StopAndExclusionTests(unittest.TestCase):
    def test_no_end_date_after_31_dec(self):
        h = Harness([guide("a")])
        h.run(now=datetime.datetime(2027, 1, 3, 9, 0, tzinfo=UTC), today="2027-01-03")
        self.assertEqual(len(h.sent), 2)

    def test_excluded_expired_and_broken_pages_are_skipped(self):
        pages = {("gone", "ru"): (404, b"", ""), ("gone", "en"): (404, b"", ""),
                 ("hidden", "ru"): (200, page("Guide hidden", "ru", "hidden", noindex=True), ""),
                 ("hidden", "en"): (200, page("Guide hidden", "en", "hidden", noindex=True), "")}
        h = Harness([guide("christmas"), guide("old-holiday"), guide("gone"), guide("hidden"), guide("good")],
                    pages=pages, excluded={"christmas": "seasonal"},
                    queue_extra={"old-holiday": {"valid_until": "2026-12-20"}})
        h.run()
        self.assertEqual(len(h.sent), 2)
        self.assertIn("/ru/good/", h.sent[0]["url"])
        self.assertNotIn("christmas", h.state["posted"])

    def test_repository_queue_mirrors_facebook_queue(self):
        queue, excluded = tb.load_queue(QUEUE)
        fb_queue, fb_excluded = tb.load_queue(FB_QUEUE)
        self.assertEqual({e["slug"] for e in queue}, {e["slug"] for e in fb_queue})
        self.assertEqual(len(queue), 66)
        self.assertEqual(excluded, fb_excluded)
        self.assertIn("cyprus-christmas-new-year-opening-hours-2026", excluded)
        self.assertIn("cyprus-schengen-2026", excluded)
        with open(os.path.join(ROOT, ".github", "workflows", "build.yml"), encoding="utf-8") as handle:
            self.assertEqual(handle.read().count("!source/content/telegram-backlog-posted.json"), 2)
        with open(os.path.join(ROOT, ".github", "workflows", "telegram-backlog.yml"), encoding="utf-8") as handle:
            workflow = handle.read()
        self.assertIn("group: telegram-post", workflow)
        self.assertIn("secrets.TELEGRAM_BOT_TOKEN", workflow)


if __name__ == "__main__":
    unittest.main()
