# -*- coding: utf-8 -*-
"""Write docs/templates/real-estate-guide.html: the property guide template as one standalone file.

The page is the real English rendering of the sample guide (cyprus-vat-on-new-property),
so the markup, the CSS and the JSON-LD are exactly what build.py publishes. The site CSS
is inlined in a <style> element and site links are made absolute, so the file opens on
its own in a browser. Run from source/:  python3 make_property_template.py
"""
import os
import re

import build

SLUG = "cyprus-vat-on-new-property"
OUT = os.path.join(os.path.dirname(build.HERE), "docs", "templates", "real-estate-guide.html")
SITE = "https://cynews24.net"

DOC = """<!--
  CyNews 24 — Real estate & property guide template (standalone copy)
  =====================================================================
  Source of truth: source/build.py (page_article with "template": "property",
  re_quick_html, re_steps_html, re_mistakes_html, re_calc_html, re_related_html,
  ad_slot, and the "Real estate & property guides" block in CSS). Regenerate this
  file with:  cd source && python3 make_property_template.py

  Article JSON (source/content/articles/<slug>.json) fields used by the template:
    top level : slug, cat "real-estate", date, updated, img, guide: true,
                template "property", cluster, calculators [MyCyTax keys from
                RE_CALCULATORS], related [slugs of guides and news]
    per lang  : title (<title>, <= 60 chars, keyword first), h1, lede, desc (meta,
                110-175 chars), alt, kw, quick {answer, figures[2-6]{label,value}},
                body (explanation; ## H2 / ### H3), steps[{name,text}],
                mistakes[{name,text}], faq[3-4 {q,a}]
    no "sources": Anna's rule, no source links on the page.

  Block order inside <article class="a re-guide">:
    breadcrumb (Home > Real estate > Property guides) > H1 > lede > byline > photo >
    "Key figures in 30 seconds" > AD re-top > body > "Step by step" > AD re-mid >
    "Common buyer and renter mistakes" > MyCyTax calculators > FAQ > tags >
    language links > Telegram line ; after the article: property consultation form >
    AD re-end > "Related guides & news".

  AdSense: each insertion point keeps an HTML comment marker "ADSENSE_SLOT". Unit IDs
  live in source/adsense.json. While a slot is empty or a '#' placeholder, only the
  comment is emitted (no grey box, no reserved height). Once the client is a real
  ca-pub-… value and the slot has a numeric unit ID, ad_slot() renders an
  <ins class="adsbygoogle"> unit inside <div class="adslot"> with min-height 280px
  (250px under 600px wide) so a late ad cannot shift the text (no CLS). The site
  already loads adsbygoogle.js under Consent Mode in <head>.

  JSON-LD: Article (not NewsArticle; guides stay out of news-sitemap.xml),
  BreadcrumbList, FAQPage, and HowTo built from the steps.
-->
"""


def absolute(html):
    html = re.sub(r'(href|src)="/(?!/)', rf'\1="{SITE}/', html)
    html = re.sub(r'(srcset|imagesrcset)="([^"]+)"',
                  lambda m: m.group(1) + '="' + re.sub(r'(^|,\s*)/(?!/)', rf'\1{SITE}/', m.group(2)) + '"', html)
    return html


def main():
    s = build.BYSLUG[SLUG]
    page = build.page_article("en", s)
    head = page[:page.index("</head>")]
    lds = re.findall(r'<script type="application/ld\+json">.*?</script>', head, re.S)
    title = re.search(r"<title>.*?</title>", head, re.S).group(0)
    metas = [m for m in re.findall(r"<(?:meta|link)[^>]+>", head)
             if any(k in m for k in ('name="description"', 'name="viewport"', 'rel="canonical"', 'hreflang=', 'name="robots"', 'property="og:'))]
    main_html = page[page.index('<main id="main"'):page.index("</main>") + len("</main>")]
    out = [DOC, '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n', title, "\n"]
    out += [m + "\n" for m in metas]
    out += ["<style>\n", build.CSS, "\n</style>\n"]
    out += [x + "\n" for x in lds]
    out += ['</head>\n<body>\n<header class="top"><div class="wrap"><a href="https://cynews24.net/en/" style="font-weight:800;font-size:22px;color:inherit;text-decoration:none;display:inline-block;padding:12px 0">CyNews 24</a></div></header>\n']
    out += [absolute(main_html), "\n<footer class=\"wrap\" style=\"padding:24px 16px;font-size:13px;color:#5a5f66\">© CyNews 24</footer>\n</body>\n</html>\n"]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf8") as f:
        f.write("".join(out))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
