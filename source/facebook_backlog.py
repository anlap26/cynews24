# -*- coding: utf-8 -*-
"""Post one old CyNews 24 guide to the Facebook Page per backlog run.

Old practical guides (dated before 12 Dec 2026 and not marked "social": true)
are left out by facebook_post.load_articles, so they were never posted. From
24 Dec 2026 (Kelli: "Давай") they go out gradually, one guide per run and never
twice within BACKLOG_MIN_GAP (50 minutes).

The ordered queue and the excluded guides are in
source/content/facebook-backlog.json. A run walks the queue from the top and
posts the first guide that is not recorded yet in facebook-posted.json and
whose live English page is HTTP 200 without a redirect, indexable, not an
Atex Developers page and carries og:title, og:description and og:image. A
guide that fails the page check is logged, left unmarked and skipped, and the
next guide is tried, so one broken page cannot block the queue. At most one
guide is posted per run. When Facebook rejects the post itself (token,
permissions, rate limit) the run stops and tries nothing else.

The message is the same as for new guides: title, lead and hashtags, with the
UTM-tagged link.

Only this backlog mode writes; the normal posting in facebook_post.py is not
changed, and new articles keep posting as before. Nothing is sent to Telegram.
Backlog posts are recorded in facebook-posted.json with "bucket": "backlog",
which is also how the 50-minute gap is measured. FB_PAGE_TOKEN and FB_PAGE_ID
are the existing repository secrets; secrets are never printed.
"""
from __future__ import annotations

import argparse
import datetime
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import facebook_post as fb
from telegram_post import _CANON_RE, _H1_RE, _HREF_RE, _TITLE_RE, canonical_path, plain_fragment

ROOT = fb.ROOT
DEFAULT_QUEUE = os.path.join(ROOT, "source", "content", "facebook-backlog.json")
DEFAULT_STATE = fb.DEFAULT_STATE
LANG = "en"
BACKLOG_MIN_GAP = datetime.timedelta(minutes=50)
# Pages about Atex Developers and its projects, which are being removed.
ATEX_SLUGS = {"bellissimo", "olivia", "the-city-home-2"}
_ATEX = re.compile(r"atex\s+developers", re.I)
_ROBOTS = re.compile(r'<meta[^>]+name=["\']robots["\'][^>]*content=["\']([^"\']*)', re.I)
_OG_TITLE = re.compile(r'<meta property="og:title" content="([^"]*)"')
USER_AGENT = "cynews24-facebook-backlog"


def load_queue(path: str) -> tuple[list[dict], dict[str, str]]:
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    queue = data.get("queue") if isinstance(data, dict) else None
    excluded = data.get("excluded") if isinstance(data, dict) else None
    if not isinstance(queue, list) or not isinstance(excluded, dict):
        raise SystemExit(f"{path}: expected an object with a queue list and an excluded map")
    seen = set()
    for entry in queue:
        if not isinstance(entry, dict) or not isinstance(entry.get("slug"), str) or not entry["slug"]:
            raise SystemExit(f"{path}: every queue entry needs a slug")
        if entry["slug"] in seen:
            raise SystemExit(f"{path}: duplicate queue slug {entry['slug']}")
        if entry["slug"] in excluded:
            raise SystemExit(f"{path}: {entry['slug']} is both queued and excluded")
        seen.add(entry["slug"])
    return queue, excluded


def load_guides(directory: str = fb.DEFAULT_ARTICLES) -> dict[str, fb.Article]:
    """Every article by slug and by file name, including the old guides that
    facebook_post.load_articles leaves out."""
    guides: dict[str, fb.Article] = {}
    for name in sorted(os.listdir(directory)):
        if not name.endswith(".json"):
            continue
        article = fb.load_article(os.path.join(directory, name))
        guides[article.slug] = article
        if article.file_stem:
            guides.setdefault(article.file_stem, article)
    return guides


def is_old_guide(path: str) -> bool:
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    return (
        isinstance(data, dict)
        and data.get("guide") is True
        and data.get("social") is not True
        and data.get("social") is not False
        and str(data.get("date") or "")[:10] < fb.GUIDES_SOCIAL_FROM
    )


def parse_time(value: str) -> datetime.datetime | None:
    try:
        moment = datetime.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=datetime.timezone.utc)
    return moment


def last_backlog_post(state: dict) -> datetime.datetime | None:
    latest = None
    for record in state.get("posted", {}).values():
        if not isinstance(record, dict) or record.get("bucket") != "backlog" or record.get("status") != "sent":
            continue
        moment = parse_time(record.get("at", ""))
        if moment is not None and (latest is None or moment > latest):
            latest = moment
    return latest


def recorded(state: dict, slug: str, article: fb.Article | None) -> bool:
    if fb.is_marked(state, slug):
        return True
    return article is not None and fb.article_marked(state, article)


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_OPENER = urllib.request.build_opener(_NoRedirect)


def page_get(url: str, timeout: float = 20) -> tuple[int, bytes, str]:
    """GET without following redirects: (status, body, X-Robots-Tag)."""
    request = urllib.request.Request(url, headers={
        "User-Agent": USER_AGENT,
        "Cache-Control": "no-cache",
        "Pragma": "no-cache",
        "Accept": "*/*",
    })
    try:
        with _OPENER.open(request, timeout=timeout) as response:
            return response.status, response.read(), response.headers.get("X-Robots-Tag", "") or ""
    except urllib.error.HTTPError as exc:
        body = exc.read() if exc.fp else b""
        robots = exc.headers.get("X-Robots-Tag", "") if exc.headers else ""
        return exc.code, body, robots or ""
    except Exception as exc:
        return 0, str(exc).encode("utf-8", errors="replace"), ""


def page_problem(status: int, body: bytes, robots_header: str, slug: str, title: str) -> str:
    """Empty when the live page may be posted: 200, not redirected, indexable,
    canonical on its own address, not about Atex, with the Open Graph tags."""
    if 300 <= status < 400:
        return f"redirect (HTTP {status})"
    if status != 200:
        return f"HTTP {status}"
    text = body.decode("utf-8", errors="replace")
    if "noindex" in (robots_header or "").lower():
        return "noindex (X-Robots-Tag)"
    for value in _ROBOTS.findall(text):
        if "noindex" in value.lower() or "none" in value.lower().split():
            return "noindex"
    if 'http-equiv="refresh"' in text.lower():
        return "redirect (meta refresh)"
    canon = _CANON_RE.search(text)
    href = _HREF_RE.search(canon.group(0)) if canon else None
    if not href or canonical_path(href.group(1)) != f"/{LANG}/{slug}/":
        return "canonical points elsewhere (retired or merged page)"
    if slug in ATEX_SLUGS or _ATEX.search(text):
        return "page about Atex Developers"
    if not _H1_RE.search(text):
        return "no h1"
    for prop in ("og:title", "og:description", "og:image"):
        if f'property="{prop}"' not in text:
            return f"no {prop}"
    if not fb.og_image_url(body).startswith("https://"):
        return "og:image is not an absolute https address"
    # Title check, accepting a changed live title (search title or retitle):
    # the <title>, og:title or h1 must still name this guide's subject words.
    expected = " ".join((title or "").split())
    title_match = _TITLE_RE.search(text)
    got = plain_fragment(title_match.group(1)) if title_match else ""
    if got == expected or got == f"{expected} | CyNews 24":
        return ""
    og = _OG_TITLE.search(text)
    h1 = _H1_RE.search(text)
    shown = " ".join([
        got,
        plain_fragment(og.group(1)) if og else "",
        plain_fragment(h1.group(1)) if h1 else "",
    ]).casefold()
    words = [w for w in re.findall(r"[a-z]{4,}", expected.casefold()) if w not in _STOP]
    if words and sum(w in shown for w in words) * 2 >= len(words):
        return ""
    return "title does not match this guide"


_STOP = {"with", "from", "that", "this", "what", "when", "where", "which", "your", "cyprus", "2026", "2027"}


def pending(queue: list[dict], excluded: dict, guides: dict, state: dict, today: datetime.date, log) -> list[tuple[str, fb.Article]]:
    items = []
    for entry in queue:
        slug = entry["slug"]
        article = guides.get(slug)
        if slug in excluded:
            continue
        if recorded(state, slug, article):
            continue
        if article is None:
            log(f"skip slug={slug}: no article file (retired); left unmarked")
            continue
        if not article.translated.get(LANG):
            log(f"skip slug={slug}: no English text; left unmarked")
            continue
        until = entry.get("valid_until")
        if until and today > datetime.date.fromisoformat(until):
            log(f"skip slug={slug}: dated guide, useful only until {until}; left unmarked")
            continue
        items.append((slug, article))
    return items


def run_backlog(
    queue: list[dict],
    excluded: dict,
    guides: dict,
    state: dict,
    *,
    today: datetime.date,
    now: datetime.datetime,
    token: str,
    page_id: str,
    dry_run: bool,
    base: str,
    page_get,
    image_get,
    send,
    probe,
    log,
    save,
    reload_state=None,
) -> int:
    fb._log_secrets(log, token, page_id, LANG)
    last = last_backlog_post(state)
    waiting = pending(queue, excluded, guides, state, today, log)
    log(f"Backlog: {len(waiting)} old guide(s) still to post.")

    if dry_run:
        if token and page_id:
            ok, info = probe()
            log(f"Facebook Page: {fb.redact(info, token, page_id)}" if ok else f"::warning title=Facebook::{fb.redact(info, token, page_id)}")
        if last is not None and now - last < BACKLOG_MIN_GAP:
            log(f"DRY RUN a backlog guide went out at {fb.stamp(last)}; a real run now would wait.")
        for slug, article in waiting[:3]:
            url = fb.article_url(base, LANG, slug)
            status, body, robots = page_get(url)
            problem = page_problem(status, body, robots, slug, article.titles[LANG])
            post = fb.build_post(article, LANG, base)
            log("\n".join([f"DRY RUN slug={slug} link={post['link']} page={'ok' if not problem else problem}",
                           "message:", post["message"], "---"]))
        log("DRY RUN: nothing was published and the state file was not changed.")
        return 0

    if not token or not page_id:
        which = "FB_PAGE_TOKEN" if not token else "FB_PAGE_ID"
        log(f"::notice title=Facebook::{which} is not set, so nothing was posted. The state file was not changed.")
        return 0

    if last is not None and now - last < BACKLOG_MIN_GAP:
        minutes = int((now - last).total_seconds() // 60)
        log(f"Backlog: the last old guide went out {minutes} min ago (at {fb.stamp(last)}); "
            "at most one per hour, so nothing is posted this run.")
        return 0

    if not waiting:
        log("Backlog: nothing left to post.")
        return 0

    ok, info = probe()
    info = fb.redact(info, token, page_id)
    if not ok or not fb.page_name_ok(info):
        log(f"::error title=Facebook::Page not reachable or not CyNews24 ({info}); nothing was posted.")
        return 1

    skipped = []
    for slug, article in waiting:
        url = fb.article_url(base, LANG, slug)
        status, body, robots = page_get(url)
        problem = page_problem(status, body, robots, slug, article.titles[LANG])
        if not problem:
            image = fb.og_image_url(body)
            image_status, image_body = image_get(image)
            if not (image_status == 200 and fb.is_image_ready(image_body)):
                problem = f"og:image not available (HTTP {image_status})"
        if problem:
            skipped.append(slug)
            log(f"::warning title=Facebook::backlog {slug} skipped this run and left unmarked: {problem}")
            continue
        if reload_state is not None:
            try:
                reload_state()
            except Exception as exc:
                log(f"Could not refresh Facebook state before posting: {fb.redact(str(exc), token, page_id)}")
            if recorded(state, slug, article):
                log(f"skip slug={slug}: already recorded as posted on main; not posting again")
                continue
            last = last_backlog_post(state)
            if last is not None and now - last < BACKLOG_MIN_GAP:
                log("Backlog: another run posted an old guide meanwhile; nothing is posted this run.")
                return 0
        post = fb.build_post(article, LANG, base)
        ok, info = send(post)
        info = fb.redact(info, token, page_id)
        if not ok:
            log(f"::error title=Facebook::backlog {slug} was not posted: {info}")
            log("Facebook rejected the post, so no other backlog item is tried this run.")
            return 1
        fb.mark_article(state, article, "sent", now, LANG)
        for key in (article.slug, article.file_stem):
            if key and key in state["posted"]:
                state["posted"][key]["bucket"] = "backlog"
                if info and info != "-":
                    state["posted"][key]["post"] = info
        log(f"sent backlog slug={slug} link={post['link']} post={info or '-'}")
        try:
            save()
        except SystemExit as exc:
            log(f"::error title=Facebook::posted {slug} but could not save Facebook state to main: "
                f"{fb.redact(str(exc), token, page_id)}")
            return 1
        left = len(pending(queue, excluded, guides, state, today, lambda m: None))
        log(f"Backlog: posted 1 old guide ({slug}); skipped {len(skipped)}; {left} left.")
        return 0
    log(f"Backlog: posted 0; every remaining guide failed its page check ({len(skipped)} skipped).")
    return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Post one old CyNews 24 guide to the Facebook Page.")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--queue", default=DEFAULT_QUEUE)
    parser.add_argument("--state", default=DEFAULT_STATE)
    parser.add_argument("--articles", default=fb.DEFAULT_ARTICLES)
    parser.add_argument("--base", default=os.environ.get("BASE", "https://cynews24.net"))
    parser.add_argument("--today", default=os.environ.get("TODAY") or "")
    args = parser.parse_args(argv)
    dry_run = args.dry_run or fb.env_flag("DRY_RUN")
    token = os.environ.get("FB_PAGE_TOKEN", "").strip()
    page_id = os.environ.get("FB_PAGE_ID", "").strip()
    today = datetime.date.fromisoformat(args.today) if args.today else fb.cyprus_today()
    queue, excluded = load_queue(args.queue)
    guides = load_guides(args.articles)
    push = fb.env_flag("PUSH_STATE") and not dry_run and bool(token) and bool(page_id)
    if push:
        fb.sync_state_from_remote(ROOT, args.state)
    state = fb.load_state(args.state)

    def save() -> None:
        fb.save_state(args.state, state)
        if push:
            fb.commit_and_push(ROOT, args.state)

    def reload_state() -> None:
        fb.sync_state_from_remote(ROOT, args.state, log=lambda m: None)
        fresh = fb.load_state(args.state)
        for slug, record in fresh.get("posted", {}).items():
            state["posted"].setdefault(slug, record)

    return run_backlog(
        queue, excluded, guides, state,
        today=today,
        now=fb.utcnow(),
        token=token,
        page_id=page_id,
        dry_run=dry_run,
        base=args.base.rstrip("/"),
        page_get=page_get,
        image_get=fb.http_get,
        send=lambda payload: fb.send_facebook(token, page_id, payload, post=fb.http_post, sleep=time.sleep),
        probe=lambda: fb.probe_page(page_id, token, fb.http_get),
        log=lambda message: print(fb.redact(message, token, page_id), flush=True),
        save=save,
        reload_state=reload_state if push else None,
    )


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit as exc:
        if isinstance(exc.code, int):
            raise
        print(exc.code or exc, file=sys.stderr)
        sys.exit(1)
