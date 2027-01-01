# -*- coding: utf-8 -*-
"""Repost old CyNews 24 guides to the Telegram channels, one guide per hour.

On 25 Dec 2026 Kelli asked to repeat the old guides that the Facebook backlog
posts, in Telegram as well, one per hour. The queue is
source/content/telegram-backlog.json: the 66 guides of facebook-backlog.json,
with the guides most useful around New Year, January and winter first.

@cynews24 gets the Russian version (/ru/) and @cynews24en the English one
(/en/), the same guide in both channels in the same run. A guide without one
language goes only to the channel of the language it has. Posts use the same
format, photo and link as the normal Telegram posts (telegram_post.build_post)
and are sent with disable_notification=true.

State lives in source/content/telegram-backlog-posted.json, separate from
telegram-posted.json, which is never changed here.

First pass: about one guide an hour, no end date. When every guide has been
handled once, the repeat starts right away: 3 guides a day, in the Cyprus-time
slots 10:00-14:00, 14:00-18:00 and from 18:00, one guide per slot, with no end
date. Each slot takes the guide that was posted longest ago (first pass or
earlier repeat). A guide is never repeated within REPEAT_GAP (3 days; with 66
guides at 3 a day the gap grows to about 22 days by itself), and a guide past
its valid_until or removed from the site is skipped. Before a channel is sent,
that channel is recorded as "sending" and saved to main; afterwards it becomes
"sent". A channel recorded as sending or sent is never sent again, so a
failure after sending to one channel cannot duplicate it. Each guide is
handled once. Runs never post twice within MIN_GAP.

TELEGRAM_BOT_TOKEN is the existing repository secret. It is never printed.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import subprocess
import sys
import time
from zoneinfo import ZoneInfo

import facebook_backlog as fbq
import telegram_post as tg

ROOT = tg.ROOT
DEFAULT_QUEUE = os.path.join(ROOT, "source", "content", "telegram-backlog.json")
DEFAULT_STATE = os.path.join(ROOT, "source", "content", "telegram-backlog-posted.json")
LANGS = ("ru", "en")
MIN_GAP = datetime.timedelta(minutes=50)
REPEAT_SLOTS = (10, 14, 18)  # Cyprus-time hours where the three daily slots start
REPEAT_GAP = datetime.timedelta(days=3)  # minimum; longest-ago first makes it ~22 days
STATE_REL = os.path.join("source", "content", "telegram-backlog-posted.json")
COMMIT_MESSAGE = "Telegram: отмечены повторно отправленные старые гайды"
NOTE = (
    "Old guides reposted to Telegram by telegram_backlog.py. Per guide and language: "
    "'sending' is written before the channel is sent, 'sent' after. Either means do not send again."
)
DONE = {"sending", "sent", "skipped"}


def load_queue(path: str) -> tuple[list[dict], dict]:
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    queue = data.get("queue") if isinstance(data, dict) else None
    excluded = data.get("excluded") if isinstance(data, dict) else None
    if not isinstance(queue, list) or not isinstance(excluded, dict):
        raise SystemExit(f"{path}: expected an object with a queue list and an excluded map")
    seen = set()
    for entry in queue:
        slug = entry.get("slug") if isinstance(entry, dict) else None
        if not slug or slug in seen or slug in excluded:
            raise SystemExit(f"{path}: bad, duplicate or excluded queue slug {slug!r}")
        seen.add(slug)
    return queue, excluded


def empty_state() -> dict:
    return {"note": NOTE, "posted": {}}


def load_state(path: str) -> dict:
    if not os.path.exists(path):
        return empty_state()
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict) or not isinstance(data.get("posted"), dict):
        raise SystemExit(f"{path}: expected an object with a posted map")
    data.setdefault("note", NOTE)
    return data


def save_state(path: str, state: dict) -> None:
    temporary = path + ".tmp"
    with open(temporary, "w", encoding="utf-8") as handle:
        handle.write(json.dumps(state, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    os.replace(temporary, path)


def parse_time(value) -> datetime.datetime | None:
    try:
        moment = datetime.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    return moment if moment.tzinfo else moment.replace(tzinfo=datetime.timezone.utc)


def record(state: dict, slug: str, lang: str) -> dict | None:
    entry = state.get("posted", {}).get(slug)
    if not isinstance(entry, dict):
        return None
    item = entry.get(lang)
    return item if isinstance(item, dict) else None


def lang_done(state: dict, slug: str, lang: str) -> bool:
    item = record(state, slug, lang)
    return bool(item and item.get("status") in DONE)


def mark(state: dict, slug: str, lang: str, status: str, moment: datetime.datetime, message_id: str = "") -> None:
    entry = state.setdefault("posted", {}).setdefault(slug, {})
    item = {"at": tg.stamp(moment), "status": status}
    if message_id:
        item["message_id"] = str(message_id)
    entry[lang] = item


def last_attempt(state: dict) -> datetime.datetime | None:
    latest = None
    for entry in state.get("posted", {}).values():
        if not isinstance(entry, dict):
            continue
        for item in entry.values():
            if isinstance(item, dict) and item.get("status") in {"sending", "sent"}:
                moment = parse_time(item.get("at"))
                if moment and (latest is None or moment > latest):
                    latest = moment
    return latest


def languages(article) -> list[str]:
    return [lang for lang in LANGS if article.translated.get(lang)]


def guide_open(state: dict, slug: str, article) -> bool:
    """True while some language of the guide has not been handled yet."""
    langs = languages(article)
    return bool(langs) and any(not lang_done(state, slug, lang) for lang in langs)


def silent(payload: dict) -> dict:
    post = dict(payload)
    post["disable_notification"] = True
    return post


def send_silent(token: str, payload: dict, *, post, get, sleep) -> tuple[bool, str]:
    """telegram_post.deliver, but every attempt keeps disable_notification=true."""
    payload = silent(payload)
    ok, info = tg.send_telegram(token, payload, post=post, sleep=sleep)
    if ok or payload.get("method") != "sendPhoto" or not tg.url_fetch_failed(info):
        return ok, info
    photo = payload.get("photo") or ""
    if photo:
        busted = dict(payload)
        busted["photo"] = tg.cache_busted(photo)
        ok, info = tg.send_telegram(token, busted, post=post, sleep=sleep, attempts=2)
        if ok:
            return True, info
        if not tg.url_fetch_failed(info):
            return False, info
        status, image = get(photo)
        if status == 200 and tg.is_image_ready(image):
            ok, info = send_photo_bytes_silent(token, payload, image, post=post, sleep=sleep)
            if ok or not tg.url_fetch_failed(info):
                return ok, info
    message = silent(tg.text_payload(payload))
    return tg.send_telegram(token, message, post=post, sleep=sleep, attempts=2)


def send_photo_bytes_silent(token: str, payload: dict, image: bytes, *, post, sleep, attempts: int = 3) -> tuple[bool, str]:
    body, content_type = tg.multipart_body(
        [
            ("chat_id", str(payload["chat_id"])),
            ("caption", tg.telegram_tracked_body(payload).get("caption") or ""),
            ("parse_mode", payload.get("parse_mode") or "HTML"),
            ("disable_notification", "true"),
        ],
        "photo.jpg",
        image,
        "image/jpeg",
    )
    url = f"https://api.telegram.org/bot{token}/sendPhoto"
    last = "no response"
    for attempt in range(attempts):
        try:
            status, raw = post(url, body, content_type=content_type)
        except Exception as exc:
            last = tg.redact(str(exc), token)
            if attempt == attempts - 1:
                return False, last
            sleep(2)
            continue
        ok, info, retry_after = tg.parse_telegram(status, raw)
        if ok:
            return True, info
        last = tg.redact(info, token)
        if status not in {0, 429, 500, 502, 503, 504} or attempt == attempts - 1:
            return False, last
        sleep(retry_after if retry_after is not None else 2)
    return False, last


def page_problem(lang: str, slug: str, article, page_get, image_get) -> str:
    status, body, robots = page_get(tg.article_url("https://cynews24.net", lang, slug))
    if 300 <= status < 400:
        return f"redirect (HTTP {status})"
    if status != 200:
        return f"HTTP {status}"
    if "noindex" in (robots or "").lower():
        return "noindex (X-Robots-Tag)"
    mismatch = tg.page_mismatch(body, lang, slug, article.titles[lang])
    if mismatch == "title":
        # A changed live title is fine when the canonical still names this page.
        canon = tg._CANON_RE.search(body.decode("utf-8", errors="replace"))
        href = tg._HREF_RE.search(canon.group(0)) if canon else None
        if not href or tg.canonical_path(href.group(1)) != f"/{lang}/{slug}/":
            return "canonical points elsewhere (retired or merged page)"
    elif mismatch:
        return mismatch
    text = body.decode("utf-8", errors="replace")
    if slug in fbq.ATEX_SLUGS or fbq._ATEX.search(text):
        return "page about Atex Developers"
    if article.image_key:
        image_status, image_body = image_get(tg.image_url("https://cynews24.net", article.image_key))
        if not (image_status == 200 and tg.is_image_ready(image_body)):
            return f"photo not available (HTTP {image_status})"
    return ""


def slot_key(local: datetime.datetime) -> str | None:
    """The repeat slot that is open at this Cyprus time, or None before 10:00."""
    start = None
    for hour in REPEAT_SLOTS:
        if local.hour >= hour:
            start = hour
    return None if start is None else f"{local.date().isoformat()}T{start:02d}"


def repeat_entries(state: dict) -> list[dict]:
    entries = state.setdefault("repeat", [])
    if not isinstance(entries, list):
        raise SystemExit("telegram backlog state: repeat must be a list")
    return entries


def last_shown(state: dict, slug: str) -> datetime.datetime | None:
    """When the guide was last sent (first pass or repeat), any channel."""
    latest = None
    items = list((state.get("posted", {}).get(slug) or {}).values())
    for entry in repeat_entries(state):
        if entry.get("slug") == slug:
            items.extend(v for k, v in entry.items() if k in LANGS and isinstance(v, dict))
    for item in items:
        if isinstance(item, dict) and item.get("status") in {"sending", "sent"}:
            moment = parse_time(item.get("at"))
            if moment and (latest is None or moment > latest):
                latest = moment
    return latest


def last_repeat_attempt(state: dict) -> datetime.datetime | None:
    latest = None
    for entry in repeat_entries(state):
        for lang in LANGS:
            item = entry.get(lang)
            if isinstance(item, dict) and item.get("status") in {"sending", "sent"}:
                moment = parse_time(item.get("at"))
                if moment and (latest is None or moment > latest):
                    latest = moment
    return latest


def repeat_lang_done(entry: dict, lang: str) -> bool:
    item = entry.get(lang)
    return isinstance(item, dict) and item.get("status") in DONE | {"failed"}


def run_repeat(queue, excluded, guides, state, *, now, today, base, page_get, image_get,
               send, log, save, token) -> int:
    local = now.astimezone(ZoneInfo("Asia/Nicosia"))
    entries = repeat_entries(state)
    # Finish a repeat guide whose other channel is still open (for example the
    # run stopped after one channel), without starting a new slot.
    current = None
    if entries:
        last = entries[-1]
        article = guides.get(last.get("slug"))
        if article is not None and any(
            lang in last and not repeat_lang_done(last, lang) for lang in languages(article)
        ):
            current = last
    if current is None:
        slot = slot_key(local)
        if slot is None:
            log("Telegram repeat: before 10:00 Cyprus time; nothing is posted this run.")
            return 0
        if any(entry.get("slot") == slot for entry in entries):
            log(f"Telegram repeat: slot {slot} already had its guide; nothing is posted this run.")
            return 0
        last = last_repeat_attempt(state) or last_attempt(state)
        if last is not None and now - last < MIN_GAP:
            log("Telegram repeat: the previous guide went out less than 50 min ago; waiting.")
            return 0
        order = [e for e in queue if e["slug"] not in excluded and guides.get(e["slug"]) is not None]
        if not order:
            log("Telegram repeat: no guides in the queue.")
            return 0
        # Longest ago first: the guide whose last post (first pass or repeat) is
        # the oldest. Guides never sent (skipped in the first pass) come first.
        epoch = datetime.datetime.min.replace(tzinfo=datetime.timezone.utc)
        ranked = sorted(
            range(len(order)),
            key=lambda i: (last_shown(state, order[i]["slug"]) or epoch, i),
        )
        chosen = None
        for index in ranked:
            entry = order[index]
            slug = entry["slug"]
            until = entry.get("valid_until")
            if until and today > datetime.date.fromisoformat(until):
                log(f"repeat skip slug={slug}: dated guide, useful only until {until}")
                continue
            shown = last_shown(state, slug)
            if shown is not None and now - shown < REPEAT_GAP:
                continue
            article = guides[slug]
            todo = languages(article)
            problems = {lang: page_problem(lang, slug, article, page_get, image_get) for lang in todo}
            good = [lang for lang in todo if not problems[lang]]
            if not good:
                log(f"::warning title=Telegram::repeat {slug} skipped: " + "; ".join(f"{l}: {problems[l]}" for l in todo))
                continue
            chosen = (index, slug, article, good)
            break
        if chosen is None:
            log("Telegram repeat: no guide is eligible now (3-day gap, dated or removed); nothing is posted.")
            return 0
        index, slug, article, good = chosen
        current = {"slug": slug, "slot": slot, "at": tg.stamp(now)}
        for lang in good:
            current[lang] = {"status": "pending"}
        entries.append(current)
    slug = current["slug"]
    article = guides[slug]
    sent = failed = 0
    for lang in languages(article):
        item = current.get(lang)
        if not isinstance(item, dict) or item.get("status") != "pending":
            continue
        # Record the attempt before sending, so it is never sent twice.
        current[lang] = {"at": tg.stamp(now), "status": "sending"}
        try:
            save()
        except SystemExit as exc:
            log(f"::error title=Telegram::could not save the Telegram backlog state before sending: {tg.redact(str(exc), token)}")
            return 1
        post = silent(tg.build_post(article, lang, base))
        ok, info = send(post)
        info = tg.redact(info, token)
        if not ok:
            failed += 1
            current[lang] = {"at": tg.stamp(now), "status": "failed"}
            log(f"::error title=Telegram::repeat {slug} [{lang}] to {post['chat_id']} failed: {info}")
        else:
            sent += 1
            current[lang] = {"at": tg.stamp(now), "status": "sent", "message_id": str(info or "")}
            log(f"sent repeat slug={slug} lang={lang} https://t.me/{post['chat_id'].lstrip('@')}/{info or '-'}")
        try:
            save()
        except SystemExit as exc:
            log(f"::warning title=Telegram::state not saved yet: {tg.redact(str(exc), token)}")
    log(f"Telegram repeat: guide {slug} (slot {current.get('slot')}): sent {sent}, failed {failed}.")
    return 1 if failed else 0


def pick(queue, excluded, guides, state, today, log):
    """The guide to handle this run: the first open one whose pages can be checked later.
    Guides already partly handled come first, so a guide is finished before the next starts."""
    candidates = []
    for entry in queue:
        slug = entry["slug"]
        if slug in excluded:
            continue
        article = guides.get(slug)
        if article is None:
            continue
        if not guide_open(state, slug, article):
            continue
        until = entry.get("valid_until")
        if until and today > datetime.date.fromisoformat(until):
            candidates.append(("expired", slug, article, until))
            continue
        started = any(lang_done(state, slug, lang) for lang in LANGS)
        candidates.append(("started" if started else "new", slug, article, until))
    return candidates


def run(
    queue, excluded, guides, state, *,
    now: datetime.datetime,
    today: datetime.date,
    token: str,
    dry_run: bool,
    base: str,
    page_get,
    image_get,
    send,
    log,
    save,
    reload_state=None,
) -> int:
    log("TELEGRAM_BOT_TOKEN is " + ("configured" if token else "not set") + " (value not printed).")
    candidates = pick(queue, excluded, guides, state, today, log)
    open_count = sum(1 for c in candidates if c[0] != "expired")
    log(f"Telegram backlog: {open_count} guide(s) still to post.")

    if dry_run:
        for kind, slug, article, until in candidates[:3]:
            for lang in languages(article):
                post = silent(tg.build_post(article, lang, base))
                log(f"DRY RUN {kind} slug={slug} lang={lang} channel={post['chat_id']} silent={post['disable_notification']}")
        log("DRY RUN: nothing was sent and the state file was not changed.")
        return 0

    if not token:
        log("::notice title=Telegram::TELEGRAM_BOT_TOKEN is not set, so nothing was posted. The state file was not changed.")
        return 0

    last = last_attempt(state)
    if last is not None and now - last < MIN_GAP:
        minutes = int((now - last).total_seconds() // 60)
        log(f"Telegram backlog: the last old guide was handled {minutes} min ago; at most one per hour, so nothing is posted this run.")
        return 0

    if not candidates:
        log("Telegram backlog: the first pass is complete; repeat mode, 3 guides a day.")
        return run_repeat(queue, excluded, guides, state, now=now, today=today, base=base,
                          page_get=page_get, image_get=image_get, send=send, log=log, save=save, token=token)

    # Expired dated guides are recorded as skipped without sending.
    expired = [c for c in candidates if c[0] == "expired"]
    if expired:
        for _, slug, article, until in expired:
            for lang in languages(article):
                if not lang_done(state, slug, lang):
                    mark(state, slug, lang, "skipped", now)
            log(f"skip slug={slug}: dated guide, useful only until {until}")
        save()
        candidates = [c for c in candidates if c[0] != "expired"]

    chosen = None
    for kind, slug, article, until in sorted(candidates, key=lambda c: c[0] != "started"):
        todo = [lang for lang in languages(article) if not lang_done(state, slug, lang)]
        problems = {lang: page_problem(lang, slug, article, page_get, image_get) for lang in todo}
        good = [lang for lang in todo if not problems[lang]]
        if good:
            chosen = (slug, article, todo, good, problems)
            break
        for lang in todo:
            mark(state, slug, lang, "skipped", now)
            log(f"::warning title=Telegram::backlog {slug} [{lang}] skipped: {problems[lang]}")
        save()
    if chosen is None:
        log("Telegram backlog: posted 0; no remaining guide has a usable page.")
        return 0

    slug, article, todo, good, problems = chosen
    for lang in todo:
        if lang not in good:
            mark(state, slug, lang, "skipped", now)
            log(f"::warning title=Telegram::backlog {slug} [{lang}] skipped: {problems[lang]}")

    if reload_state is not None:
        try:
            reload_state()
        except Exception as exc:
            log(f"Could not refresh Telegram backlog state: {tg.redact(str(exc), token)}")
        last = last_attempt(state)
        if last is not None and now - last < MIN_GAP and not any(
            (record(state, slug, lang) or {}).get("status") == "sending" for lang in LANGS
        ):
            log("Telegram backlog: another run handled an old guide meanwhile; nothing is posted this run.")
            return 0

    sent = 0
    failed = 0
    for lang in good:
        if lang_done(state, slug, lang):
            log(f"skip slug={slug} [{lang}]: already recorded; not sending again")
            continue
        # Record the attempt before sending, so a crash or a failed save after
        # sending can never send this channel the same guide twice.
        mark(state, slug, lang, "sending", now)
        try:
            save()
        except SystemExit as exc:
            log(f"::error title=Telegram::could not save the Telegram backlog state before sending: {tg.redact(str(exc), token)}")
            return 1
        post = silent(tg.build_post(article, lang, base))
        ok, info = send(post)
        info = tg.redact(info, token)
        if not ok:
            failed += 1
            mark_failed(state, slug, lang, now, info)
            log(f"::error title=Telegram::backlog {slug} [{lang}] to {post['chat_id']} failed: {info}")
            try:
                save()
            except SystemExit:
                pass
            continue
        mark(state, slug, lang, "sent", now, info)
        sent += 1
        channel = post["chat_id"].lstrip("@")
        log(f"sent backlog slug={slug} lang={lang} https://t.me/{channel}/{info or '-'}")
        try:
            save()
        except SystemExit as exc:
            log(f"::warning title=Telegram::sent but state not saved yet: {tg.redact(str(exc), token)}")
    left = sum(1 for e in queue if e["slug"] not in excluded and guides.get(e["slug"]) is not None
               and guide_open(state, e["slug"], guides[e["slug"]]))
    log(f"Telegram backlog: guide {slug}: sent {sent}, failed {failed}; {left} guide(s) left.")
    return 1 if failed else 0


def mark_failed(state: dict, slug: str, lang: str, now: datetime.datetime, info: str) -> None:
    """A definite rejection (bot not admin, chat not found, bad request) is final
    for this channel. Anything else stays 'sending', which is never resent."""
    text = (info or "").lower()
    definite = any(word in text for word in (
        "chat not found", "bot is not a member", "not enough rights", "bot was kicked",
        "unauthorized", "chat_id is empty", "have no rights",
    ))
    if definite:
        mark(state, slug, lang, "failed", now)


def _git(args, check=True):
    result = subprocess.run(args, cwd=ROOT, text=True, capture_output=True)
    if check and result.returncode != 0:
        raise SystemExit(f"git {' '.join(args[1:])} failed: {(result.stderr or result.stdout).strip()}")
    return result


def sync_from_remote(path: str, log=print) -> None:
    fetched = _git(["git", "fetch", "-q", "origin", "main"], check=False)
    if fetched.returncode != 0:
        log("Could not fetch origin/main; using the checked-out state.")
        return
    shown = _git(["git", "show", f"origin/main:{STATE_REL}"], check=False)
    if shown.returncode != 0:
        return
    try:
        remote = json.loads(shown.stdout or "{}")
    except json.JSONDecodeError:
        return
    merge_into(path, remote)


def merge_repeat(local: dict, other: dict) -> bool:
    """Union of repeat entries, matched by slot; per channel, a final status wins over sending/pending."""
    changed = False
    mine = repeat_entries(local)
    for entry in other.get("repeat") or []:
        if not isinstance(entry, dict):
            continue
        match = next((m for m in mine if m.get("slot") == entry.get("slot") and m.get("slug") == entry.get("slug")), None)
        if match is None:
            mine.append(json.loads(json.dumps(entry)))
            changed = True
            continue
        for lang in LANGS:
            theirs = entry.get(lang)
            ours = match.get(lang)
            if isinstance(theirs, dict) and (not isinstance(ours, dict) or (
                ours.get("status") in {"sending", "pending"} and theirs.get("status") not in {"sending", "pending"}
            )):
                match[lang] = theirs
                changed = True
    if other.get("repeat_next") is not None and local.get("repeat_next") is None:
        local["repeat_next"] = other["repeat_next"]
        changed = True
    return changed


def merge_into(path: str, other: dict) -> None:
    local = load_state(path)
    changed = merge_repeat(local, other)
    for slug, entry in (other.get("posted") or {}).items():
        if not isinstance(entry, dict):
            continue
        target = local["posted"].setdefault(slug, {})
        for lang, item in entry.items():
            if lang not in target:
                target[lang] = item
                changed = True
            elif isinstance(item, dict) and item.get("status") == "sent" and target[lang].get("status") != "sent":
                target[lang] = item
                changed = True
    if changed:
        save_state(path, local)


def commit_and_push(path: str, sleep=time.sleep) -> None:
    """Commit only the backlog state file and push to main, rebasing and retrying."""
    _git(["git", "config", "user.name", "cynews24-telegram[bot]"])
    _git(["git", "config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com"])
    for attempt in range(1, 7):
        _git(["git", "add", "--", STATE_REL])
        diff = _git(["git", "diff", "--cached", "--quiet", "--", STATE_REL], check=False)
        if diff.returncode == 1:
            _git(["git", "commit", "-q", "-m", COMMIT_MESSAGE, "--", STATE_REL])
        push = _git(["git", "push", "-q", "origin", "HEAD:main"], check=False)
        if push.returncode == 0:
            return
        print(f"Push failed ({attempt}/6); rebasing onto origin/main.", flush=True)
        _git(["git", "fetch", "-q", "origin", "main"], check=False)
        pull = _git(["git", "pull", "--rebase", "-q", "origin", "main"], check=False)
        if pull.returncode != 0:
            conflicts = (_git(["git", "diff", "--name-only", "--diff-filter=U"], check=False).stdout or "").split()
            if conflicts and all(name == STATE_REL for name in conflicts):
                merged = empty_state()
                for stage in ("2", "3"):
                    shown = _git(["git", "show", f":{stage}:{STATE_REL}"], check=False)
                    try:
                        data = json.loads(shown.stdout or "{}")
                    except json.JSONDecodeError:
                        data = {}
                    for slug, entry in (data.get("posted") or {}).items():
                        target = merged["posted"].setdefault(slug, {})
                        for lang, item in entry.items():
                            if lang not in target or (item.get("status") == "sent" and target[lang].get("status") != "sent"):
                                target[lang] = item
                for stage in ("2", "3"):
                    shown = _git(["git", "show", f":{stage}:{STATE_REL}"], check=False)
                    try:
                        merge_repeat(merged, json.loads(shown.stdout or "{}"))
                    except json.JSONDecodeError:
                        pass
                current = load_state(path)
                save_state(path, merged)
                merge_into(path, current)
                _git(["git", "add", "--", STATE_REL])
                _git(["git", "-c", "core.editor=true", "rebase", "--continue"], check=False)
            else:
                _git(["git", "rebase", "--abort"], check=False)
        sleep(min(5 * attempt, 20))
    raise SystemExit("could not push the Telegram backlog state")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Repost one old CyNews 24 guide to Telegram.")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--queue", default=DEFAULT_QUEUE)
    parser.add_argument("--state", default=DEFAULT_STATE)
    parser.add_argument("--base", default=os.environ.get("BASE", "https://cynews24.net"))
    args = parser.parse_args(argv)
    dry_run = args.dry_run or tg.env_flag("DRY_RUN")
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    queue, excluded = load_queue(args.queue)
    guides = {}
    directory = tg.DEFAULT_ARTICLES
    for name in sorted(os.listdir(directory)):
        if name.endswith(".json"):
            article = tg.load_article(os.path.join(directory, name))
            guides[article.slug] = article
            if article.file_stem:
                guides.setdefault(article.file_stem, article)
    push = tg.env_flag("PUSH_STATE") and not dry_run and bool(token)
    if push:
        sync_from_remote(args.state)
    state = load_state(args.state)

    def save():
        save_state(args.state, state)
        if push:
            commit_and_push(args.state)

    def reload_state():
        sync_from_remote(args.state, log=lambda m: None)
        fresh = load_state(args.state)
        merge_state(state, fresh)

    return run(
        queue, excluded, guides, state,
        now=tg.utcnow(),
        today=tg.cyprus_today(),
        token=token,
        dry_run=dry_run,
        base=args.base.rstrip("/"),
        page_get=fbq.page_get,
        image_get=tg.http_get,
        send=lambda payload: send_silent(token, payload, post=tg.http_post, get=tg.http_get, sleep=time.sleep),
        log=lambda message: print(tg.redact(message, token), flush=True),
        save=save,
        reload_state=reload_state if push else None,
    )


def merge_state(state: dict, fresh: dict) -> None:
    merge_repeat(state, fresh)
    for slug, entry in fresh.get("posted", {}).items():
        target = state["posted"].setdefault(slug, {})
        for lang, item in entry.items():
            if lang not in target or (item.get("status") == "sent" and target[lang].get("status") != "sent"):
                target[lang] = item


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit as exc:
        if isinstance(exc.code, int):
            raise
        print(exc.code or exc, file=sys.stderr)
        sys.exit(1)
