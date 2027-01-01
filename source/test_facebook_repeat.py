# -*- coding: utf-8 -*-
"""Repeat-mode tests for old Facebook guides. No network and no posts."""
import copy
import dataclasses
import datetime
import json
import os
import tempfile
import unittest
from unittest import mock

import facebook_backlog as bl
import facebook_post as fb
from test_facebook_backlog import Harness, page

UTC = datetime.timezone.utc


def at(day, hour, minute=0):
    """Cyprus winter time in January 2027."""
    return datetime.datetime(2027, 1, 1, hour, minute, tzinfo=UTC) - datetime.timedelta(hours=2) + datetime.timedelta(days=day - 1)


class RepeatTests(unittest.TestCase):
    def harness(self, slugs=("newer", "older", "middle"), pages=None, send=None, excluded=None, queue_extra=None):
        h = Harness(list(slugs), pages=pages, send=send, excluded=excluded, queue_extra=queue_extra)
        dates = {"older": "2026-12-24T10:00:00Z", "middle": "2026-12-26T10:00:00Z", "newer": "2026-12-27T10:00:00Z"}
        for s in slugs:
            h.state["posted"][s] = {"at": dates.get(s, "2026-12-20T10:00:00Z"), "lang": "en",
                                    "status": "sent", "bucket": "backlog"}
        return h

    def run_at(self, h, now, **kwargs):
        local = now.astimezone(datetime.timezone(datetime.timedelta(hours=2)))
        return h.run(now=now, today=local.date().isoformat(), **kwargs)

    def slugs(self, h):
        return [p["link"].split("/en/")[1].split("/")[0] for p in h.sent]

    def test_cycles_from_oldest_and_preserves_first_records(self):
        h = self.harness()
        original = copy.deepcopy(h.state["posted"])
        for hour in (10, 14, 18):
            self.assertEqual(self.run_at(h, at(1, hour)), 0)
        self.assertEqual(self.slugs(h), ["older", "middle", "newer"])
        self.assertEqual(h.state["posted"], original)
        # Never immediately repeats a guide that was just repeated.
        self.run_at(h, at(2, 10))
        self.assertEqual(len(h.sent), 3)
        # After 30 days the next cycle starts again with the oldest repeat.
        self.run_at(h, at(31, 9))
        self.assertEqual(len(h.sent), 3)
        self.run_at(h, at(31, 10))
        self.assertEqual(self.slugs(h)[-1], "older")

    def test_three_slots_a_day_and_no_night_posts(self):
        h = self.harness(slugs=("older", "middle", "newer", "other"))
        for hour in range(24):
            self.run_at(h, at(1, hour))
            self.run_at(h, at(1, hour, 55))
        self.assertEqual(len(h.sent), 3)
        self.assertEqual([r["slot"] for r in h.state["repeat"].values()],
                         ["2027-01-01T10", "2027-01-01T14", "2027-01-01T18"])

    def test_first_pass_has_priority_and_recent_first_post_waits(self):
        h = self.harness()
        del h.state["posted"]["newer"]
        self.run_at(h, at(1, 10))
        self.assertEqual(self.slugs(h), ["newer"])
        self.run_at(h, at(1, 14))
        self.run_at(h, at(1, 18))
        self.run_at(h, at(2, 10))
        self.assertEqual(self.slugs(h), ["newer", "older", "middle"])

    def test_skips_noindex_weather_world_news_and_excluded(self):
        slugs = ["hidden", "header", "google", "source-hidden", "cyprus-weather-1-january-2027",
                 "world-story", "region-story", "excluded", "expired", "gone", "redirect", "older"]
        h = self.harness(slugs=slugs, excluded={"excluded": "excluded"},
                         queue_extra={"expired": {"valid_until": "2026-12-31"}})
        h.pages["hidden"] = (200, page(h.guides["hidden"].titles["en"], "hidden", noindex=True), "")
        h.pages["header"] = (200, page(h.guides["header"].titles["en"], "header"), "noindex")
        h.pages["google"] = (200, page(h.guides["google"].titles["en"], "google",
                                      extra='<meta content="noindex, follow" name="googlebot">'), "")
        h.pages["gone"] = (404, b"", "")
        h.pages["redirect"] = (301, b"", "")
        h.guides["world-story"] = dataclasses.replace(h.guides["world-story"], cat="world")
        g = bl.Guides()
        g.update(h.guides)
        g.metadata = {s: {"guide": True} for s in slugs}
        g.metadata["source-hidden"] = {"guide": True, "noindex": True}
        g.metadata["world-story"] = {"cat": "world"}
        g.metadata["region-story"] = {"cat": "society", "region": "europe"}
        h.guides = g
        self.assertEqual(self.run_at(h, at(1, 10)), 0)
        self.assertEqual(self.slugs(h), ["older"])
        self.run_at(h, at(1, 14))
        self.assertEqual(self.slugs(h), ["older"])

    def test_dry_run_changes_nothing(self):
        h = self.harness()
        before = copy.deepcopy(h.state)
        self.assertEqual(self.run_at(h, at(1, 10), dry_run=True), 0)
        self.assertEqual(h.sent, [])
        self.assertEqual(h.state, before)
        self.assertEqual(h.saves, 0)
        self.assertTrue(any("DRY RUN repeat slug=older" in line for line in h.logs))

    def test_token_failure_is_reported_and_can_be_retried(self):
        h = self.harness(send=lambda payload: (False, "Invalid OAuth access token; code=190"))
        self.assertEqual(self.run_at(h, at(1, 10)), 1)
        self.assertTrue(any("code=190" in line for line in h.logs))
        self.assertEqual([r["status"] for r in h.state["repeat"].values()], ["failed"])
        h._send = None
        self.assertEqual(self.run_at(h, at(1, 11)), 0)
        self.assertEqual(self.slugs(h), ["older"])

    def test_does_not_send_if_state_cannot_be_saved(self):
        h = self.harness()
        h.save = mock.Mock(side_effect=SystemExit("push failed"))
        self.assertEqual(self.run_at(h, at(1, 10)), 1)
        self.assertEqual(h.sent, [])

    def test_repeat_state_survives_backup_restore(self):
        h = self.harness()
        self.run_at(h, at(1, 10))
        with tempfile.TemporaryDirectory() as d:
            backup = os.path.join(d, "backup.json")
            current = os.path.join(d, "current.json")
            fb.save_state(backup, h.state)
            fb.save_state(current, {"note": "test", "posted": copy.deepcopy(h.state["posted"])})
            self.assertEqual(fb.main(["--merge-from", backup, "--state", current]), 0)
            restored = fb.load_state(current)
            self.assertEqual(restored["repeat"], h.state["repeat"])
            # An older backup must not undo a confirmed post.
            old = copy.deepcopy(h.state)
            for r in old["repeat"].values():
                r["status"] = "sending"
            self.assertEqual(fb.merge_repeats(restored, old), 0)


if __name__ == "__main__":
    unittest.main()
