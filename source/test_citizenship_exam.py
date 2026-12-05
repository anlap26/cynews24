# -*- coding: utf-8 -*-
"""The /citizenship-exam/ section: data integrity, honest labelling, schema, hreflang, sitemap and quiz data."""
import json
import re
import unittest

import build
import citizenship_exam as cx
import citizenship_exam_bank as bank
import citizenship_exam_data as D

LD = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)


def ld_types(html):
    out = []
    for m in LD.finditer(html):
        j = json.loads(m.group(1).replace("<\\/", "</"))
        t = j.get("@type")
        out += t if isinstance(t, list) else [t]
    return out


class Bank(unittest.TestCase):
    def test_count_and_ids(self):
        qs = cx.questions()
        self.assertEqual(len(qs), 84)
        self.assertEqual(len({q["id"] for q in qs}), 84)

    def test_every_question_is_complete(self):
        for q in cx.questions():
            self.assertIn(q["t"], bank.TOPICS)
            self.assertTrue(2 <= len(q["o"]) <= 4)
            self.assertTrue(0 <= q["a"] < len(q["o"]), q["id"])
            for l in ("el", "ru", "en"):
                self.assertTrue(q["q"][l].strip(), (q["id"], l))
                self.assertTrue(q["x"][l].strip(), (q["id"], l))
                for o in q["o"]:
                    self.assertTrue(o[l].strip(), (q["id"], l))
            self.assertTrue(q["s"], q["id"])

    def test_sources_exist_and_are_https(self):
        for q in cx.questions():
            for k in q["s"]:
                self.assertIn(k, D.SOURCES, (q["id"], k))
        for k, (name, url) in D.SOURCES.items():
            self.assertTrue(url.startswith("https://"), k)

    def test_no_duplicate_options(self):
        for q in cx.questions():
            els = [o["el"] for o in q["o"]]
            self.assertEqual(len(els), len(set(els)), q["id"])

    def test_bank_json(self):
        j = json.loads(cx.bank_json())
        self.assertEqual(len(j["questions"]), 84)
        self.assertEqual((j["pass_citizenship"], j["pass_residence"], j["count"], j["minutes"]), (15, 13, 25, 45))
        for q in j["questions"]:
            for k in q["s"]:
                self.assertIn(k, j["sources"])


class Pages(unittest.TestCase):
    def test_every_page_in_every_language(self):
        for l in cx.LANGS:
            for s in cx.SLUGS:
                h = cx.page(build, l, s)
                path = cx.section_path(l, s)
                self.assertIn(f'<link rel="canonical" href="{build.abs_(path)}">', h)
                for x in cx.LANGS:
                    self.assertIn(f'hreflang="{x}" href="{build.abs_(cx.section_path(x, s))}"', h)
                self.assertIn('hreflang="x-default"', h)
                types = ld_types(h)
                for t in ("Article", "BreadcrumbList", "FAQPage"):
                    self.assertIn(t, types, (l, s))
                self.assertIn('<meta name="keywords"', h)
                self.assertIn("citizenship-exam", h)
                self.assertNotIn("TODO", h)

    def test_quiz_schema_and_script(self):
        for l in cx.LANGS:
            h = cx.page(build, l, "quiz")
            self.assertIn("WebApplication", ld_types(h))
            self.assertIn("Quiz", ld_types(h))
            self.assertIn('id="exam-quiz"', h)
            self.assertIn("exam-quiz.js", h)

    def test_dates_page_has_events_and_correct_dates(self):
        h = cx.page(build, "en", "dates-fees-registration")
        self.assertEqual(ld_types(h).count("Event"), 3)
        for needle in ("6 March 2027", "3 July 2027", "20 November 2027", "11–18 January 2027", "17–24 May 2027", "4–11 October 2027", "€20"):
            self.assertIn(needle, h)

    def test_honest_labelling(self):
        for l in cx.LANGS:
            h = cx.page(build, l, "question-bank")
            self.assertIn(D.UI[l]["level_note"], h)
            self.assertIn("84", h)
            self.assertIn("https://archeia.moec.gov.cy/mc/544/", h)    # the official syllabus is linked

    def test_section_in_nav_footer_and_sitemap(self):
        for l in cx.LANGS:
            h = build.header(l, lambda x: f"/{x}/", None)
            self.assertIn(f"/{l}/citizenship-exam/", h)
            self.assertIn(f"/{l}/citizenship-exam/", build.footer(l))
        sm = build.sitemap()
        for l in cx.LANGS:
            for s in cx.SLUGS:
                self.assertIn(f"<loc>{build.abs_(cx.section_path(l, s))}</loc>", sm)

    def test_mycytax_cross_link(self):
        for l in cx.LANGS:
            self.assertIn("mycytax.com", cx.page(build, l, ""))

    def test_internal_links_resolve(self):
        pages = {cx.section_path(l, s) for l in cx.LANGS for s in cx.SLUGS}
        for l in cx.LANGS:
            for s in cx.SLUGS:
                h = cx.page(build, l, s)
                for href in re.findall(r'href="(/%s/citizenship-exam/[^"#?]*)' % l, h):
                    self.assertIn(href, pages, (l, s, href))

    def test_every_page_data_complete(self):
        for s, P in cx.ALL.items():
            for key in ("title", "h1", "desc", "kw", "intro", "update", "faq"):
                for l in cx.LANGS:
                    self.assertTrue(P[key][l], (s, key, l))
            for l in cx.LANGS:
                self.assertLessEqual(len(P["desc"][l]), 330, (s, l))
            for sec in P["sections"]:
                for k in sec.get("src", []):
                    self.assertIn(k, D.SOURCES, (s, k))


if __name__ == "__main__":
    unittest.main()
