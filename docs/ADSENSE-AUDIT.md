# AdSense "Low value content" audit — 3 December 2026

Publisher `ca-pub-1547877294743851`. Status on 3 Dec 2026: "Needs attention", policy "Low value content".
Review has **not** been requested yet. This file is the audit, what the PR changed, and what is left for the publisher.
Re-run the numbers with `cd source && python3 audit_content.py` (`--csv ../docs/thin-stories.csv` rewrites the list of short news pages).

## What AdSense is really judging
Google does not publish a word count. "Low value content" means the site looks like it offers little that is original, useful or maintained:
thin or rewritten-from-others pages, little sign of who runs it, ads or affiliate offers more prominent than the content, and a site that is new
and has not shown steady publishing. cynews24.net is about 30 days old (stories dated 4 Nov – 3 Dec 2026, 22 publishing days).

## Findings (live site and repo, 3 Dec 2026)
| Area | Finding | Status |
|---|---|---|
| Volume | 182 stories: 133 news, 49 guides. en indexable by section: politics 24, economy 38, real estate 23, society 54, tourism 12, world 30, **sport 1** | Sport now hidden (below) |
| Short news | 399 news pages (133 stories x languages). Body words: median 327, mean 356, min 72. **24 pages under 150 words, 71 under 200, 128 under 250.** 36 distinct stories are under 200 words in at least one language, 12 under 150 | **Not fixable by code.** List in `docs/thin-stories.csv` |
| Guides | 101 pages, median ~700 words, min ~400. These are the strongest pages | OK |
| Unique value | Only 5 of 133 news stories have a FAQ; 106 of 133 have no internal link in the body. Long guides are the original content; short rewrites add little | Needs content |
| Near-duplicates | `camera-fines-180-days` vs `traffic-camera-fines-180-days` (34% shared 6-word phrases), `integrated-water-management-law` vs `water-management-law` (18%), `buying-property-cyprus-foreigner` vs `buying-property-cyprus` (18%), and 7 development reviews at 15–18% (template-like) | Needs an editorial decision: merge or differentiate |
| Untranslated | 46 el/ru fallbacks (ru 13, el 33) are noindex and being translated in a separate PR | Not in this PR |
| Sources claims | About, editorial policy, footer and section descriptions said every article links its sources and "every story is in all three languages". Both are false (11 newest stories have no Sources box; 46 translations missing). "Aggregator" also reads as a low-value label | **Fixed** |
| Attribution | 171 of 182 stories still show a Sources box. New stories omit it by Anna's rule. The About page describes the site as rewrites of other outlets' reports, so a site with no source links resembles scraped or aggregated content | **Question for Anna** |
| Trust pages | Existed: About, Editorial policy, Affiliate disclosure, Privacy (with AdSense/cookies), Cookies, Advertising. **Missing: Terms of use, a Contact page.** No named editor, no company/registration, no address, no bio | Terms and Contact **added**; names need Anna |
| ads.txt | `google.com, pub-1547877294743851, DIRECT, f08c47fec0942fa0` present, 200, text/plain | OK, now covered by a test |
| AdSense code | Script in `<head>` of every page, Consent Mode default denied. No `google-adsense-account` meta | Meta **added** |
| Navigation | Two sales items in the main menu ("Advertise", "Advertise & Contact"). Sport (1 story) in the menu. 0 broken internal links across 653 pages | Fixed: one ad link, thin sections hidden |
| Monetisation | 447 of 653 pages have no sponsored link, 66 have 5 or more (flights guide 14, car rental 10, where to stay 10). Travelpayouts script loaded on **every** page, including About and Privacy. A large property lead form ended **every** article, including an accident report | Script off trust pages; lead form only on property/relocation/real-estate stories |
| Technical | Lighthouse mobile: perf 93–100, a11y 97, SEO 100, LCP 1.0–2.9 s, CLS 0. Failures: accent colour contrast 4.44:1 (needs 4.5), logo `aria-label` differing from visible text | Both **fixed**. Speed and mobile UX are not the cause |
| Interest signals | No analytics or Search Console data to show real readers | Needs Anna |

## What this PR changes
- New `source/trust_pages.py`: rewritten About and Editorial policy (accurate; the "how stories are reported and verified" section), new Terms of use and Contact pages, in ru/en/el. No names, company or address are invented.
- `source/publisher.json`: empty fields for editor name/role/bio, legal entity, registration, address, phone. When any is filled, About and Contact show a "Publisher details" block.
- Footer and section copy no longer claim source links or full trilingual coverage; "aggregator" replaced by "digest and practical guides".
- Terms and Contact in the footer and sitemap. One advertising link in the main menu (the other stays in the footer).
- `<meta name="google-adsense-account">` added. Travelpayouts script no longer loads on trust pages.
- Property lead form shown only for real-estate, property and relocation stories and named projects (`LEAD_FORM_ALL_STORIES = False` in `build.py`; set True to bring it back everywhere. This is a deliberate revenue trade-off for quality).
- Sections with fewer than 3 indexable stories in a language (now Sport) leave the menu and sitemap and become `noindex,follow` until they reach 3.
- Accent colour `#b8501a` (contrast 4.6–5.0:1) and logo label fix.
- Tests `test_adsense_quality.py` (13 checks, including: new news dated 4 Dec or later must have 200+ body words).

## Publisher decisions (3 Dec 2026)
- No editor name, company or address will be published. About, Contact and the Editorial policy now speak only of the CyNews 24 editorial team and of contact by email or form. `publisher.json` stays empty; no placeholder block is shown.
- The 36 short stories (71 language pages under 200 body words) are not expanded. Each thin language version is `noindex,follow` and is left out of the sitemap and the news sitemap. The list is `docs/thin-stories.csv`; a test keeps it in step with the word-count rule.
- Sources boxes on the 171 older stories stay as they are.
- The property lead form stays limited to property topics.

## Still not in this PR
- The 46 untranslated el/ru fallbacks are being handled in a separate PR (another executor). That work also touches noindex logic, so a small merge conflict in `build.py` is possible.
- No new articles. Structure, trust pages and closing thin pages to the index do not by themselves replace the need for more original content before requesting AdSense review.
- Search Console / GA4 still need to be enabled by the publisher.
- Governing law for the Terms is still omitted (no jurisdiction was given).

## Update — 5 December 2026 (second pass, "expand, don't close")
Publisher direction: expand pages that have value; `noindex` only for pages that are hopeless and have no search traffic.
- **Expanded (original, source-bound explainers, en/ru/el):** 24 stories got a "background / what it means for residents / how to protect yourself" section with internal links. Thin pages (under 200 body words) fell from 71 to 29, so 42 language pages came back into the index and the sitemaps automatically. No numbers were added that are not in the story or computed from it.
- **Still noindex,follow (no Search Console clicks, little to add):** 29 language pages of 15 short stories (foreign briefs with no Cyprus angle, two sensitive crime reports). Run `python3 audit_content.py --csv ../docs/thin-stories.csv` for the list.
- **Near-duplicate guides:** the five city cost-of-living guides (77% shared phrases) carry `"noindex": true` until each has its own content; the national guide stays indexed.
- **Sales forms:** advertising, advertise and property-consultation are `noindex,follow` and out of the sitemap (forms, not content).
- **Regional desks** got a short editorial introduction each, so the hubs are no longer lists of two cards.
- **About** now has a visible FAQ with FAQPage markup; About, Contact and Editorial policy include the publisher Organization node.
- **No AdSense script on noindex pages.** The account meta and ads.txt are unchanged.
- Still open: expand the ~100 pages of 200–300 words; differentiate the city guides; a named editor and a postal address (publisher decision).
