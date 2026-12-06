# News article SEO

Every **news** article on CyNews 24 (not a long-form `guide`) must be written so people can find it in Google, Google News and the other search engines, in English, Russian and Greek. This is the standing method used on [pull request #21](https://github.com/anlap26/cynews24/pull/21) (2 December 2026 stories and the 4–6 December weekend guide). Follow it for every new story. Do not change facts, invent quotes or soften a source to fit a keyword.

Site-wide topic words (Cyprus news, city names, property) live in `source/SEO-keywords.md`. This page is about **the query for this story**.

## 1. Keyword research, in each language

Before you write the title, look up what people actually type.

- Search the story in Google (or another engine) in **en**, **ru** and **el**.
- Use autocomplete and the related-searches / “people also ask” rows where you can get them (WebSearch is fine when you cannot open Google itself).
- Pick **one primary query** per language (the phrase a reader would type) and two or three secondary queries.
- Prefer queries that name Cyprus and the event: `Cyprus Schengen 2026`, `Кипр Шенген 2026`, `Κύπρος Σένγκεν 2026`, `things to do in Cyprus this weekend`, `куда сходить на Кипре на выходных`.
- Do not target a keyword the article does not support. If the sources do not give a figure or a name, do not put it in the title.

## 2. Fields the generator uses

Articles are JSON files in `source/content/articles/`. Russian (`ru`) is required; `en` and `el` should be present for news. Each language object needs:

| Field | Role |
|---|---|
| `title` | H1 and the unique part of the `<title>` tag. The build appends ` \| CyNews 24` when the site name is not already in the title. |
| `lede` | The dek under the H1. Keep it factual. |
| `desc` | Meta description, Open Graph description and the NewsArticle `description`. **Required for news.** Do not leave this out and rely on a truncated lede. |
| `body` | Paragraphs separated by a blank line. `## ` lines become H2s. Markdown links `[text](/en/slug/)` are internal links. |
| `alt` | Lead-image alt text. Honest: say what the photo shows, and say when it is not from this event. |
| `kw` | Article tags, `<meta name="keywords">` and NewsArticle `keywords`. The first entry should be the primary query. |
| `faq` | Optional. A list of `{ "q", "a" }` objects. Rendered on the page and as FAQPage JSON-LD. Answers must be facts already in the article. |

The build already emits canonical URLs, hreflang (`en` / `ru` / `el` / `x-default`), NewsArticle JSON-LD (headline, dates, author, publisher, image), and inclusion in `sitemap.xml` and, for stories in the last 48 hours, `news-sitemap.xml`. You do not add those tags by hand. You do have to give the build correct titles, descriptions, keywords and a wide enough photograph.

## 3. Title (≤ 60 characters, keyword first)

- Write the **unique** title in 60 characters or fewer. The visible title tag will be `{title} | CyNews 24`.
- Put the primary query at the front, then a short factual claim.
- No clickbait, no question that the piece does not answer, no invented number.

Examples from PR #21:

| Language | Title | Primary query |
|---|---|---|
| en | Cyprus Schengen 2026: Commission says the island is ready | Cyprus Schengen 2026 |
| ru | Кипр Шенген 2026: Еврокомиссия признала остров готовым | Кипр Шенген 2026 |
| el | Κύπρος Σένγκεν 2026: η Επιτροπή λέει ότι είναι έτοιμη | Κύπρος Σένγκεν 2026 |
| en | Things to do in Cyprus this weekend, 4–6 December 2026 | things to do in Cyprus this weekend |
| ru | Куда сходить на Кипре на выходных, 4–6 декабря 2026 | куда сходить на Кипре на выходных |
| en | UK travel advice: Cyprus Christmas markets terror warning | UK travel advice Cyprus |
| en | Christodoulides: British bases in Cyprus should go | British bases Cyprus |

## 4. Meta description (about 155 characters)

- Write `desc` around 155 characters (acceptable band in the automated check: 110–175).
- Repeat the primary query once, state the news, and stop. Do not stuff extra keywords.
- Stay inside the facts of the sources.

Example (161 characters): “The Commission said on 1 December 2026 that Cyprus is ready for Schengen. Non-EU travellers are still checked on departure; Green Line crossings will not change.”

## 5. First paragraph, H2s, alt text, `kw`

- The **first body paragraph** must contain the primary query, or a natural close variant (`Cyprus is ready for Schengen`, `UK travel advice for Cyprus`). Do not bolt the phrase on in a way that changes the meaning.
- Use H2s (`## `) where the story has sections. Include a keyword when it is natural (`## The Green Line and Schengen`, `## Limassol events, 4–6 December`). Do not invent headings that over-claim (a section about a general fast-track procedure is not “Syria only” unless the sources say so).
- Alt text describes the file photograph. If it is a library shot, say so (`A Cyprus Police car by a harbour. It is not a photograph of the Nicosia operation`).
- `kw` is a short list: primary query first, then secondary queries and proper names. Five to seven entries is enough.

## 6. Photograph and NewsArticle JSON-LD

- The lead photo (`img` in `credits.json`, or an uploaded `image`) must be **at least 1200 pixels wide**, 16:9 if you can. A new article with a narrower photo does not build.
- Use a photograph you have the rights to use. Credit it in `source/credits.json`. Do not hotlink a copyrighted photo.
- The build writes NewsArticle JSON-LD with `headline`, `datePublished` / `dateModified` (Cyprus time, UTC+2), `author` and `publisher` (CyNews 24), and an `ImageObject` at 1200×675. After a local build, check one article if you have changed the template; you should not need to edit JSON-LD by hand.

## 7. Canonical, hreflang, sitemaps

These come from the build, provided the article is a normal published story (not a `guide`, and not a missing translation):

- `<link rel="canonical">` points at `https://cynews24.net/{lang}/{slug}/`.
- hreflang alternates for `en`, `ru`, `el` and `x-default` (English). A missing translation is `noindex` and is left out of the hreflang cluster and the sitemaps.
- `sitemap.xml` lists every indexable article.
- `news-sitemap.xml` lists news stories whose publication time is within the last 48 hours, which is what Google News expects.

Leave slugs stable once the article is live. A new story may still be renamed before the first merge if the slug is weak; prefer a keyword-first slug (`cyprus-schengen-…`) when you can.

## 8. Internal links (at least three)

Each news story should contain **at least three** internal links, in every language you publish, to a mix of:

- the section hub (`/en/politics/`, `/ru/tourism/`, `/el/society/`, `/en/events/`);
- an older related story or guide (the Schengen 2026 guide, the previous DISY vote, the Nicosia Christmas Market piece, and so on);
- another current story when they genuinely share a fact (the Schengen paper and the British bases article both mention the Sovereign Base Areas).

Write the links in the body as Markdown: `[Cyprus and Schengen in 2026](/en/cyprus-schengen-2026/)`. Use the same language in the path (`/ru/…`, `/el/…`). Do not link a Greek page to a guide that has no Greek translation (it is `noindex`). The weekend guide should also be linked from the homepage “This week” band and from the events hub (`EVENT_RELATED` / `EVENT_INTRO` / `week_home` in `source/build.py`) when you add a new weekend listing.

## 9. FAQ, only from facts

Add a `faq` block when readers have a few clear questions the article already answers (a weekend guide, a “is Cyprus in Schengen?” update). Each answer must already be in the body. No new numbers, dates or claims. Four short questions are enough. The weekend guide in PR #21, for example, asked whether the Nicosia Christmas Market was open that weekend, which cities were covered, which listed villages had free entry, and what the UK travel advice said — all taken from the piece.

## 10. Checks before you open the pull request

- Run `python -m unittest discover -s source -p 'test_*.py'` from `source/`. `source/test_news_seo.py` **fails** a news article dated 2 December 2026 or later that is missing `desc` or `kw`, whose title is longer than 60 characters, whose `desc` is outside 110–175 characters, or whose lead photograph is under 1200 pixels wide. Older news is reported as a warning and does not fail the run.
- Build once (`BASE=https://cynews24.net OUT=/tmp/cyn python3 build.py` from `source/`) and spot-check one article: title tag, meta description, first paragraph, H2s, alt, NewsArticle JSON-LD, hreflang, canonical, and the sitemaps.
- Put new stories on the home pages in `source/content/home.json` when they belong there. Update `source/test_travel_block.py` if a travel-related slug appears.
- Do not merge unless you were asked to merge. A merge starts **Build site**; that workflow then starts Telegram and Facebook unless the starting commit message contains `[skip-social]`.

## 11. No source links on the page (standing rule from 3 December 2026)

Do not put source links or "source:" lines in the article text, and leave the `sources` field out of the article JSON. With no `sources`, the page renders no "Sources" block and the NewsArticle markup carries no `isBasedOn` or `citation`. Keep the verified source URLs in your hand-off report instead. Attribution words that keep a sentence accurate ("police said", "the Customs Department said", "according to the Euro-Mediterranean Seismological Centre") stay, without a link. `source/test_news_seo.py` (`NoSourceBlockTests`) checks the articles listed there.

## 12. Trezor and other partner boxes

The Trezor link is one config value: the `trezor` entry of `source/affiliates.json`, exposed in the build as `TREZOR_AFFILIATE_URL`. Put the real affiliate URL there. While the entry is empty or a `#` placeholder such as `#TREZOR_AFFILIATE_URL`, no Trezor box is rendered anywhere. Crypto stories and the Economy page get the crypto box; the guides listed in `TREZOR_PLACEMENTS` (`source/build.py`) get the savings box. Links are `rel="sponsored nofollow noopener"` and sit above the disclosure link.

## 13. Property guides (real estate section)

Evergreen property pages use the property template: `guide: true`, `cat: "real-estate"`, `template: "property"`, plus `quick`, `steps`, `mistakes`, 3–4 `faq`, `calculators` (MyCyTax keys) and `related`. They live at `/{l}/<slug>/`, sit under Home › Real estate › Property guides (`/{l}/real-estate/guides/`), are Article (not NewsArticle) and stay out of the news sitemap and social posting. Pick the one target page per query cluster from `docs/REAL-ESTATE-PLAN.md` before writing, so two pages do not compete for the same query. `source/test_property_guides.py` checks the template.

## Do not

- Change a fact, a quote, a number, a date or a source to insert a keyword.
- Imply a claim the sources do not make (for example that all 69 people arrested in Nicosia were Syrian, when the reports did not give every nationality).
- Stuff the same phrase into the title, every heading and the alt text.
- Hotlink or paste a photograph you cannot license.

## 14. Auto-published news (from 6 December 2026)

These rules apply to every auto-published news item, Cyprus and world, dated 6 December 2026 or later. Daily volume is unchanged: do not cut the number of Cyprus or world items in order to make them longer. Write fewer only when a story cannot honestly reach the word count and has to be merged with a related story or skipped.

1. **At least 250 words** in every language version (`ru`, `en`, `el`). Count the body the way the build does (headings and paragraphs; markdown link labels count, destinations do not). If the sources do not support 250 words of real information, merge the item with a related story or skip it. Do not pad with filler, repetition or generic background.
2. **Every Cyprus news item** (any category except `world`) must include a fact-based section of 80–120 words under the exact heading:
   - ru: `## Что это значит для жителей Кипра`
   - en: `## What it means for Cyprus residents`
   - el: `## Τι σημαίνει για τους κατοίκους της Κύπρου`  
   Use only facts already in the story or clearly computed from it. No invented impact.
3. **World news:** keep picking the most interesting world stories as now. There is **no** Cyprus-angle filter. Add the same “what it means” section only when the facts genuinely connect to Cyprus or its residents; otherwise leave the section out. If the section is included, it must still be 80–120 words and fact-based.
4. **Week in review.** A weekly digest, “Итоги недели” / “Week in review” / “Ανασκόπηση εβδομάδας”, of 500 words or more in each language, summarises that week’s main Cyprus news with links to our articles. It is generated by `source/week_in_review.py` and published on Sunday evening, Asia/Nicosia, by the **Week in review** workflow. World news is left out of the digest. The page is ordinary news: NewsArticle schema, keywords, and the automatic Related block. Do not write this digest by hand unless the workflow failed.

`source/test_week_in_review.py` and `source/news_publish.py` enforce the word-count and impact-section rules for news dated 6 December 2026 or later. The thin-page noindex floor stays at 200 words, so older short stories are not newly closed to the index.
