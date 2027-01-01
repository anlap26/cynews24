# -*- coding: utf-8 -*-
import copy
import datetime
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from zoneinfo import ZoneInfo
from unittest import mock

import build
import news_publish
import social_utm
import weather_page
import weather_post

TZ = ZoneInfo("Asia/Nicosia")


class WeatherPageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "source/content").mkdir(parents=True)
        self.state = self.root / "state.json"
        self.state.write_text(json.dumps({"posted": {}}))
        self.d = copy.deepcopy(weather_page.load())
        self.d["date"] = "2027-02-03"
        self.pages = {}
        with mock.patch.object(weather_page, "load", return_value=self.d):
            for lang in ("en", "ru", "el"):
                self.pages[lang] = weather_page.render(build, lang)

    def run_post(self, hour=7, day=3, dry=False, fail=None, live=True):
        now = datetime.datetime(2027, 2, day, hour, 0, tzinfo=TZ)

        def get(url):
            lang = url.split("https://cynews24.net/")[1].split("/")[0]
            return (200, self.pages[lang].encode()) if live else (404, b"")

        def send(channel, payload):
            if channel == fail:
                return False, "failure"
            self.sent.append(channel)
            return True, "1"

        ticks = iter(range(0, 1000000, 600))
        return weather_post.run(
            dry=dry, now=now, data=self.d, state_path=str(self.state),
            get=get, send=send, sleep=lambda _: None,
            monotonic=lambda: next(ticks), env={}, root=str(self.root),
            log=lambda *_: None)

    def test_pages_are_indexable_and_translated(self):
        for lang, html in self.pages.items():
            self.assertIn(f'<link rel="canonical" href="https://cynews24.net/{lang}/cyprus-weather/">', html)
            self.assertNotIn('<meta name="robots" content="noindex', html)
            self.assertLess(html.index('id="today-forecast"'), html.index('id="climate"'))
            self.assertIn("https://www.dom.org.cy/WARNING/", html)

    def test_old_daily_forecasts_are_noindex_and_absent_from_sitemaps(self):
        s = build.BYSLUG["cyprus-weather-31-december-2026"]
        sm = build.sitemap()
        for lang in ("en", "ru", "el"):
            html = build.page_article(lang, s)
            self.assertIn('<meta name="robots" content="noindex,follow">', html)
            self.assertIn(f'href="/{lang}/cyprus-weather/"', html)
            self.assertNotIn(f"<loc>https://cynews24.net/{lang}/{s['slug']}/</loc>", sm)
            self.assertIn(f"<loc>https://cynews24.net/{lang}/cyprus-weather/</loc>", sm)
        self.assertFalse(weather_page.is_archive("cyprus-weather-by-month"))

    def test_posts_once_per_channel(self):
        self.sent = []
        self.assertEqual(self.run_post(dry=True), 0)
        self.assertEqual(self.sent, [])
        self.assertEqual(self.run_post(fail="telegram_ru"), 1)
        self.assertEqual(self.sent, ["facebook", "telegram_en"])
        self.assertEqual(self.run_post(), 0)
        self.assertEqual(self.sent, ["facebook", "telegram_en", "telegram_ru"])
        self.assertEqual(self.run_post(), 0)
        self.assertEqual(len(self.sent), 3)

    def test_no_post_outside_morning_or_before_live(self):
        self.sent = []
        self.run_post(hour=12)
        self.run_post(day=2)
        self.run_post(day=4)
        self.assertEqual(self.run_post(live=False), 1)
        self.assertEqual(self.sent, [])

    def test_legacy_post_prevents_duplicate(self):
        self.sent = []
        slug = weather_page.legacy_slug(self.d["date"])
        (self.root / "source/content/facebook-posted.json").write_text(
            json.dumps({"posted": {slug: {"status": "sent"}}}))
        self.run_post()
        self.assertEqual(self.sent, ["telegram_ru", "telegram_en"])

    def test_validation(self):
        bad = copy.deepcopy(self.d)
        del bad["el"]
        with self.assertRaises(ValueError):
            weather_page.validate(bad)

    def test_social_tags(self):
        for source in social_utm.SOURCES:
            self.assertEqual(
                social_utm.tag("https://cynews24.net/en/a/?x=1#top", source),
                f"https://cynews24.net/en/a/?utm_source={source}&utm_medium=social&x=1#top")
        self.assertEqual(social_utm.tag("https://example.com/a", "facebook"), "https://example.com/a")
        text = social_utm.tag_text('<a href="https://cynews24.net/en/a/?x=1&amp;y=2">Read</a>', "telegram")
        self.assertIn("utm_source=telegram&amp;utm_medium=social", text)

    def test_new_world_news_is_rejected(self):
        news_publish.check_world_archive()
        d = self.root / "articles"
        d.mkdir()
        (d / "new.json").write_text(json.dumps({"cat": "world"}))
        with self.assertRaises(SystemExit):
            news_publish.check_world_archive(str(d))


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class AnalyticsFilterTests(unittest.TestCase):
    def test_filter(self):
        with mock.patch.object(build, "GA4_ID", "G-TEST12345"):
            snippet = build.ga4_snippet()
        js = snippet[len("<script>"):-len("</" + "script>")]
        harness = r"""
const vm=require('vm');
const input=JSON.parse(require('fs').readFileSync(0,'utf8'));
function run(o){
 const store=Object.assign({},o.store||{}), calls=[], scripts=[];
 const u=new URL(o.url||'https://cynews24.net/en/');
 const ctx={URL,URLSearchParams,Date,
  location:u, navigator:{userAgent:o.ua||'Mozilla/5.0 Chrome/120',webdriver:!!o.webdriver},
  localStorage:{getItem:k=>store[k]||null,setItem:(k,v)=>store[k]=v,removeItem:k=>delete store[k]},
  document:{referrer:o.ref||'',prerendering:!!o.prerender,addEventListener(){},createElement(){return {}},head:{appendChild(x){scripts.push(x.src)}}},
  gtag(){calls.push(Array.from(arguments));}};
 ctx.window=ctx; vm.createContext(ctx); vm.runInContext(input.js,ctx);
 return {loaded:scripts.length,calls,store};
}
const cases=[
 {},
 {ua:'facebookexternalhit/1.1'},
 {ua:'Facebot'},
 {ua:'meta-externalagent/1.1'},
 {webdriver:true},
 {url:'https://cynews24.net/en/?cynews_internal=1'},
 {store:{'cynews24-internal':'1'}},
 {store:{'cynews24-internal':'1'},url:'https://cynews24.net/en/?cynews_internal=0'},
 {ua:'Mozilla/5.0 [FBAN/FBIOS;FBAV/450.0]'},
 {ua:'Mozilla/5.0 (Linux; Android 12; CUBOT NOTE 20) Chrome/120'},
 {url:'http://localhost:8000/en/'},
 {ref:'https://www.threads.com/@cynews24'},
 {ref:'https://l.facebook.com/',url:'https://cynews24.net/en/?utm_source=telegram&utm_medium=social'},
 {prerender:true}
];
console.log(JSON.stringify(cases.map(run)));
"""
        out = subprocess.run(["node", "-e", harness], input=json.dumps({"js": js}),
                             text=True, capture_output=True, check=True)
        r = json.loads(out.stdout)
        self.assertEqual([x["loaded"] for x in r], [1, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0])
        self.assertEqual(r[5]["store"].get("cynews24-internal"), "1")
        self.assertEqual(r[11]["calls"][-1][2], {"campaign_source": "threads", "campaign_medium": "social"})
        self.assertEqual(r[12]["calls"][-1][2], {})
