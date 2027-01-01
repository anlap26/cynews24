# CyNews 24 — agent notes

This repository is the source and the generated GitHub Pages site for https://cynews24.net (Russian, English and Greek). Edit the source; the **Build site** workflow generates pages on `main`.

## Adding or editing news

**Editorial plan from 1 January 2027:** 3 Cyprus news stories a day, no world news, 4 guides a week, one weekly digest and one weekend events guide. The morning forecast updates the permanent weather page as described in [WEATHER.md](WEATHER.md). Existing world news remains online, but no new world news is published.

Follow **[docs/NEWS-SEO.md](docs/NEWS-SEO.md)** for every news article, in every language you publish. A short copy of the same rules is in `.cursor/rules/news-seo.mdc`.

In brief: research the query people actually type (en/ru/el); write a keyword-first `title` whose unique part is 60 characters or fewer (` | CyNews 24` is appended); write a `desc` of about 155 characters; put the primary keyword in the first paragraph; fill `kw` and honest image `alt`; use a lead photograph at least 1200px wide; add at least three internal links to hubs and related stories; add an FAQ only from facts already in the piece; never change facts for SEO. The worked examples are from [pull request #21](https://github.com/anlap26/cynews24/pull/21).

`source/test_news_seo.py` enforces the mechanical parts of that list for news dated 2 December 2026 or later, and warns (does not fail) on older stories.

Auto-published news dated 6 December 2026 or later must also follow **[docs/NEWS-SEO.md](docs/NEWS-SEO.md) §14**: 250+ body words per language, the “what it means for Cyprus residents” section on every Cyprus story (80–120 words). The Sunday week-in-review digest is `source/week_in_review.py` (workflow **Week in review**, 18:00 Asia/Nicosia). Tests: `source/test_week_in_review.py`.

## Layout

- Articles: `source/content/articles/*.json`. Russian is required; `en` and `el` should be provided for news. Homepage lead and side stories: `source/content/home.json`.
- Photographs and credits: `source/photos/`, `source/credits.json`. Events: `source/events.json`.
- Generator and tests: `source/build.py`, `source/test_*.py`. Site-wide keyword lists: `source/SEO-keywords.md`.
- Property listings: `docs/ADDING-PROPERTIES.md` and `data/properties.json`.
- Workflows: `.github/workflows/`. **Build site** commits generated pages. Telegram and Facebook should follow unless the triggering commit message contains `[skip-social]`. The automatic start failed after PR #21; the fix is in [docs/SOCIAL-TRIGGER-FIX.md](docs/SOCIAL-TRIGGER-FIX.md). Do not merge, post or send anything unless you were asked to.

## Checks

From `source/`:

```bash
python -m unittest discover -s source -p 'test_*.py'
BASE=https://cynews24.net python3 build.py
```

Use `OUT=/tmp/cyn` for a local preview that does not overwrite the committed site.
