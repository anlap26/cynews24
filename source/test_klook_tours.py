# -*- coding: utf-8 -*-
import html
import os
import re
import unittest
from urllib.parse import parse_qs, urlparse

os.environ.setdefault("BASE","https://cynews24.net")
import build
import klook_tours

class KlookToursTests(unittest.TestCase):
    def page(self, lang, slug):
        if slug == "_travel":
            return build.page_travel(lang)
        if slug == "_events":
            return build.page_events(lang)
        return build.page_article(lang, build.BYSLUG[slug])

    def test_selected_pages_have_tracked_disclosed_links(self):
        for slug, keys in klook_tours.PAGES.items():
            for lang in build.LANGS:
                with self.subTest(slug=slug,lang=lang):
                    page=self.page(lang,slug)
                    blocks=re.findall(r'<section class="klook-tours".*?</section>',page,re.S)
                    self.assertEqual(len(blocks),1)
                    block=blocks[0]
                    self.assertIn(html.escape(klook_tours.TEXT[lang][1]),block)
                    links=re.findall(r'<a href="([^"]+)" target="_blank" rel="([^"]+)">',block)
                    self.assertEqual(len(links),len(keys))
                    for (url,rel),key in zip(links,keys):
                        self.assertEqual(set(rel.split()),{"sponsored","nofollow"})
                        parsed=urlparse(html.unescape(url))
                        self.assertEqual((parsed.scheme,parsed.netloc,parsed.path),("https","tp.media","/r"))
                        self.assertEqual(parse_qs(parsed.query),{
                            "campaign_id":["137"],"marker":["808586"],"p":["4110"],
                            "trs":["603740"],"u":[klook_tours.TARGETS[key]]})

    def test_other_articles_do_not_get_the_block(self):
        self.assertNotIn('class="klook-tours"',build.page_article("en",build.BYSLUG["esim-mobile-data-cyprus"]))

if __name__=="__main__":
    unittest.main()
