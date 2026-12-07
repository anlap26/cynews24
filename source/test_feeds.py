# -*- coding: utf-8 -*-
"""RSS for Bing / Microsoft Start / Flipboard / NewsBreak: valid XML, images, self link, not blocked in robots."""
import re
import unittest
import xml.dom.minidom as minidom

import build


class FeedTests(unittest.TestCase):
    def test_feed_per_language_is_valid_and_complete(self):
        for l in ("ru", "en", "el"):
            xml = build.rss(l)
            minidom.parseString(xml.encode("utf8"))
            self.assertIn(f'<atom:link href="https://cynews24.net/{l}/feed.xml" rel="self"', xml)
            self.assertIn("<lastBuildDate>", xml)
            n = xml.count("<item>")
            self.assertTrue(0 < n <= build.RSS_ITEMS)
            self.assertEqual(n, xml.count("<media:content"))
            self.assertEqual(n, xml.count("<enclosure"))
            for link in re.findall(r"<link>(https://cynews24\.net/[^<]+)</link>", xml)[1:]:
                self.assertTrue(link.startswith(f"https://cynews24.net/{l}/"))

    def test_feeds_are_not_disallowed_in_robots(self):
        src = open(build.__file__, encoding="utf8").read()
        self.assertNotIn("Disallow: /en/feed.xml", src)
        self.assertNotIn("Disallow: /feed.xml", src)

    def test_root_feed_xml_is_kept_as_english_alias(self):
        src = open(build.__file__, encoding="utf8").read()
        self.assertIn('w("/feed.xml", rss("en"))', src)
        self.assertNotIn("stale_feed", src)


if __name__ == "__main__":
    unittest.main()
