# -*- coding: utf-8 -*-
"""Consent, Bing, analytics placeholder, feeds and the Instagram footer. No network."""
from __future__ import annotations

import unittest
from unittest import mock

import build

KEY = "c9b38f2f2d7a4e59bfc566f01e259c2e"
NOT_GA = {
    "en": "does not use Google Analytics",
    "ru": "не использует Google Analytics",
    "el": "δεν χρησιμοποιεί Google Analytics",
}


class ConsentTests(unittest.TestCase):
    def setUp(self):
        build.GA4_ID = ""
        build.BING_VERIFICATION = ""
        build._GA_WARNED = False

    def tearDown(self):
        build.GA4_ID = ""
        build.BING_VERIFICATION = ""
        build._GA_WARNED = False

    def test_consent_default_is_before_adsense(self):
        html = build.google_tags()
        self.assertLess(html.find("gtag('consent','default'"), html.find("adsbygoogle.js"))
        self.assertNotIn("googletagmanager.com", html)
        for signal in ("ad_storage", "ad_user_data", "ad_personalization", "analytics_storage"):
            self.assertIn(f"'{signal}':'denied'", html)

    def test_ga4_tag_respects_consent_order(self):
        build.GA4_ID = "G-TEST12345"
        html = build.google_tags()
        default = html.find("gtag('consent','default'")
        tag = html.find("googletagmanager.com/gtag/js?id=G-TEST12345")
        ads = html.find("adsbygoogle.js")
        self.assertTrue(0 <= default < tag < ads)
        self.assertIn('gtag("config","G-TEST12345")', html)

    def test_invalid_measurement_id_is_not_loaded(self):
        build.GA4_ID = "UA-123"
        self.assertEqual(build.ga4_snippet(), "")
        self.assertNotIn("googletagmanager.com", build.google_tags())

    def test_bing_meta_is_omitted_until_configured(self):
        self.assertEqual(build.bing_meta(), "")
        html = build.head("en", "T", "D", ["k"], "/en/", lambda x: f"/{x}/", "/assets/og-default.jpg")
        self.assertNotIn("msvalidate.01", html)
        self.assertLess(html.find("adsbygoogle.js"), html.find("</head>"))
        self.assertLess(html.find("gtag('consent','default'"), html.find("adsbygoogle.js"))

    def test_bing_meta_uses_the_configured_value(self):
        build.BING_VERIFICATION = 'AB"CD'
        self.assertEqual(build.bing_meta(), '<meta name="msvalidate.01" content="AB&quot;CD" />')

    def test_root_and_404_load_consent_before_ads(self):
        for html in (build.page_404(),):
            self.assertLess(html.find("gtag('consent','default'"), html.find("adsbygoogle.js"))
            self.assertIn('id="cookie-banner"', html)
            self.assertIn("Accept", html)
            self.assertIn("Reject", html)
        root = build.page_root()
        # The bare domain is a real trilingual homepage: canonical /, x-default of the
        # three editions, no automatic redirect. Consent Mode defaults load before AdSense.
        self.assertLess(root.find("gtag('consent','default'"), root.find("adsbygoogle.js"))
        self.assertNotIn('http-equiv="refresh"', root)
        self.assertNotIn("location.replace('/'+t", root)
        self.assertIn('rel="canonical" href="https://cynews24.net/"', root)
        self.assertIn('hreflang="x-default" href="https://cynews24.net/"', root)
        self.assertIn('id="cookie-banner"', root)
        home = build.page_home("en")
        self.assertIn('rel="canonical" href="https://cynews24.net/en/"', home)
        self.assertIn('hreflang="x-default" href="https://cynews24.net/"', home)
        thanks = build.page_lead_thanks("en")
        self.assertIn("noindex", thanks)
        self.assertNotIn('rel="alternate" hreflang', thanks)

    def test_banner_languages_and_consent_update(self):
        self.assertIn("Принять", build.cookie_banner("ru"))
        self.assertIn("Отклонить", build.cookie_banner("ru"))
        self.assertIn("Αποδοχή", build.cookie_banner("el"))
        self.assertIn("Απόρριψη", build.cookie_banner("el"))
        js = build.COOKIE_BANNER_JS
        self.assertIn('gtag("consent","update"', js)
        self.assertIn('"granted"', js)
        self.assertIn('"denied"', js)
        self.assertIn("cynews24-consent", js)
        self.assertIn("data-cookie-settings", js)

    def test_privacy_mentions_analytics_only_when_enabled(self):
        for lang, phrase in NOT_GA.items():
            privacy = _flat(build.privacy_for(lang))
            cookies = _flat(build.cookies_for(lang))
            self.assertIn(phrase, privacy)
            self.assertIn(phrase, cookies)
            self.assertIn("cynews24-consent", privacy)
            self.assertIn("cynews24-consent", cookies)
        build.GA4_ID = "G-LIVE123"
        for lang, phrase in NOT_GA.items():
            privacy = _flat(build.privacy_for(lang))
            cookies = _flat(build.cookies_for(lang))
            self.assertNotIn(phrase, privacy)
            self.assertNotIn(phrase, cookies)
            self.assertIn("G-LIVE123", privacy)
            self.assertIn("G-LIVE123", cookies)
            self.assertIn("cynews24-consent", privacy)

    def test_footer_has_instagram_beside_telegram_and_cookie_settings(self):
        with mock.patch.object(build, "mycytax_catalog", return_value=object()), \
             mock.patch.object(build.mycytax, "projects_html", return_value=""):
            html = build.footer("ru")
        self.assertLess(html.find("https://t.me/cynews24"), html.find("https://www.instagram.com/cynews24/"))
        self.assertIn("data-cookie-settings", html)
        self.assertIn("Настройки cookie", html)
        self.assertIn('href="/ru/cookies/"', html)
        self.assertNotIn("facebook.com", html)
        self.assertIn("https://www.instagram.com/cynews24/", build.footer_social("en"))
        self.assertIn("https://www.instagram.com/cynews24/", build.footer_social("el"))
        self.assertNotIn("youtube.com", html)
        self.assertNotIn("youtube.com", build.header("en", lambda x: f"/{x}/"))
        self.assertNotIn("youtube.com", " ".join(build.same_as()))

    def test_threads_profile_is_linked_beside_the_other_social_profiles(self):
        url = "https://www.threads.com/@cynews24"
        icon = "M18.263 11.097"
        self.assertEqual(build.THREADS_URL, url)
        self.assertIn(url, build.same_as())
        self.assertLess(build.same_as().index("https://www.instagram.com/cynews24/"), build.same_as().index(url))
        for lang in ("ru", "en", "el"):
            self.assertIn(url, build.org_ld(lang)["sameAs"])
            for html in (build.header(lang, lambda x: f"/{x}/"), build.footer_social(lang)):
                self._threads_link_ok(html, url, icon)
            footer = build.footer_social(lang)
            self.assertLess(footer.find("https://t.me/cynews24"), footer.find("https://www.instagram.com/cynews24/"))
            self.assertLess(footer.find("https://www.instagram.com/cynews24/"), footer.find(url))
            self.assertNotIn("facebook.com", footer)
        with mock.patch.object(build, "mycytax_catalog", return_value=object()), \
             mock.patch.object(build.mycytax, "projects_html", return_value=""):
            for lang in ("ru", "en", "el"):
                about = build.page_about(lang)
                contact = build.page_advertising(lang)
                advertise = build.page_advertise(lang)
                for html in (about, contact, advertise):
                    self._threads_link_ok(html, url, icon)
                self.assertIn(url, contact)
                self.assertGreaterEqual(contact.count(url), 2)

    def _threads_link_ok(self, html, url, icon):
        needle = f'href="{url}"'
        start = 0
        found = 0
        while True:
            at = html.find(needle, start)
            if at < 0:
                break
            open_end = html.find(">", at)
            tag = html[html.rfind("<a", 0, at):open_end + 1]
            close = html.find("</a>", open_end)
            self.assertIn('target="_blank"', tag)
            self.assertIn('rel="noopener"', tag)
            self.assertNotIn("noreferrer", tag)
            self.assertIn('aria-label="Threads"', tag)
            inner = html[open_end:close]
            self.assertIn(icon, inner)
            self.assertIn('aria-hidden="true"', inner)
            found += 1
            start = close
        self.assertGreaterEqual(found, 1)

    def test_homepage_recommends_the_peachick_club(self):
        with mock.patch.object(build, "mycytax_catalog", return_value=object()), \
             mock.patch.object(build.mycytax, "projects_html", return_value=""):
            en = build.page_home("en")
            ru = build.page_home("ru")
            el = build.page_home("el")
        link='href="https://www.youtube.com/@thepeachickclub" target="_blank" rel="noopener"'
        self.assertIn("Editor&#x27;s pick: cartoons for kids, made in Cyprus", en)
        self.assertIn("Real peachicks from Cyprus", en)
        self.assertIn(link, en)
        self.assertIn("От редакции: мультики для детей, снятые на Кипре", ru)
        self.assertIn("Смотреть на YouTube", ru)
        self.assertIn(link, ru)
        self.assertIn("Επιλογή σύνταξης: κινούμενα για παιδιά, γυρισμένα στην Κύπρο", el)
        self.assertIn("Δείτε στο YouTube", el)
        self.assertIn(link, el)
        self.assertFalse(any("youtube.com" in url for url in build.same_as()))

    def test_sitemap_lists_cookie_policy_and_the_key_is_32_hex(self):
        sm = build.sitemap()
        for lang in ("ru", "en", "el"):
            self.assertIn(f"https://cynews24.net/{lang}/cookies/", sm)
        self.assertEqual(build.indexnow_key(), KEY)
        self.assertEqual(len(KEY), 32)


def _flat(page):
    return " ".join(p for _title, paras in page["sections"] for p in paras)
