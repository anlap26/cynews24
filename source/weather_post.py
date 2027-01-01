#!/usr/bin/env python3
"""Post the permanent weather page once per day to Facebook and both Telegram channels."""
import argparse
import datetime
import html
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import facebook_post as fb
import telegram_post as tg
import weather_page as weather
from social_utm import tag

CHANNELS = {
    "facebook": "en",
    "telegram_ru": "ru",
    "telegram_en": "en",
}
CUTOFF_HOUR = 12


def legacy_done(day, channel, root=ROOT):
    slug = weather.legacy_slug(day)
    name = "facebook-posted.json" if channel == "facebook" else "telegram-posted.json"
    path = os.path.join(root, "source", "content", name)
    if not os.path.exists(path):
        return False
    posted = weather.read_json(path).get("posted", {})
    for key, value in posted.items():
        if key == slug or key.startswith(slug + "-"):
            if channel == "facebook":
                if value:
                    return True
            elif isinstance(value, dict):
                lang = CHANNELS[channel]
                if value.get(lang):
                    return True
    return False


def in_window(day, now):
    return day == now.date().isoformat() and now.hour < CUTOFF_HOUR


def build_message(d, channel, base="https://cynews24.net"):
    lang = CHANNELS[channel]
    c = weather.CONTENT[lang]
    f = d[lang]
    dt = datetime.date.fromisoformat(d["date"])
    date = dt.strftime("%d.%m.%Y")
    source = "facebook" if channel == "facebook" else "telegram"
    link = tag(f"{base.rstrip('/')}/{lang}/{weather.SLUG}/", source)
    title = f'{c["h1"]} — {date}'
    lines = []
    for key in ("summary", "details", "warnings", "outlook"):
        if f[key].strip():
            text = f[key].strip()
            if key in ("warnings", "outlook"):
                text = f"{c[key]}: {text}"
            lines.append(text)
    if channel == "facebook":
        tags = "#Cyprus #CyprusWeather"
        return {"message": title + "\n\n" + "\n\n".join(lines) + "\n\n" + tags, "link": link}
    text = "<b>" + html.escape(title) + "</b>\n\n" + html.escape("\n\n".join(lines))
    text += f'\n\n<a href="{html.escape(link, quote=True)}">{html.escape(tg.READ_MORE[lang])}</a>'
    return {"method": "sendMessage", "chat_id": tg.CHANNELS[lang], "parse_mode": "HTML",
            "text": text, "link_preview_options": {"is_disabled": False, "url": link}}


def live(body, lang, d, base):
    text = body.decode("utf8", errors="replace")
    canonical = f'<link rel="canonical" href="{base.rstrip("/")}/{lang}/{weather.SLUG}/">'
    return (canonical in text
            and f'data-weather-date="{d["date"]}"' in text
            and f'data-weather-version="{weather.fingerprint(d)}"' in text)


def save(state, path):
    with open(path, "w", encoding="utf8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)
        f.write("\n")


def run(*, dry=False, now=None, clock=None, data=None, state_path=None,
        get=None, send=None, persist=None, sleep=time.sleep, monotonic=time.monotonic,
        env=None, root=ROOT, log=print):
    env = os.environ if env is None else env
    clock = clock or (lambda: now or tg.cyprus_now())
    d = weather.validate(data) if data is not None else weather.load()
    state_path = state_path or weather.STATE
    state = weather.read_json(state_path)
    day = d["date"]
    base = (env.get("BASE") or "https://cynews24.net").rstrip("/")
    done = state.setdefault("posted", {}).setdefault(day, {})

    pending = []
    for channel in CHANNELS:
        if channel in done:
            continue
        if legacy_done(day, channel, root):
            done[channel] = {"status": "sent", "via": weather.legacy_slug(day),
                             "at": tg.stamp(datetime.datetime.now(datetime.timezone.utc))}
            log(f"{channel}: already handled by the legacy daily article")
            continue
        pending.append(channel)

    if pending and not in_window(day, clock()):
        log(f"Weather {day}: outside the morning posting window (same day, before 12:00 Cyprus time). Nothing sent.")
        return 0
    if not pending:
        log(f"Weather {day}: already posted to every channel.")
        return 0

    if dry:
        for channel in pending:
            log(f"DRY RUN {channel}: " + json.dumps(build_message(d, channel, base), ensure_ascii=False))
        return 0

    get = get or tg.http_get
    failed = False
    ready = {}
    deadline = monotonic() + 8 * 60

    def wait(lang):
        if lang in ready:
            return ready[lang]
        url = f"{base}/{lang}/{weather.SLUG}/"
        while True:
            status, body = get(f"{url}?check={weather.fingerprint(d)}-{int(time.time())}")
            if status == 200 and live(body, lang, d, base):
                ready[lang] = True
                return True
            if monotonic() >= deadline:
                log(f"Not live yet: {url} (HTTP {status})")
                ready[lang] = False
                return False
            sleep(20)

    for channel in pending:
        lang = CHANNELS[channel]
        if channel == "facebook":
            configured = bool(env.get("FB_PAGE_TOKEN") and env.get("FB_PAGE_ID"))
        else:
            configured = bool(env.get("TELEGRAM_BOT_TOKEN"))
        if not configured and send is None:
            log(f"{channel}: credentials are not configured; left unposted.")
            failed = True
            continue
        if not wait(lang):
            failed = True
            continue
        if not in_window(day, clock()):
            log(f"{channel}: morning posting window ended; not sent.")
            continue
        payload = build_message(d, channel, base)
        if send is not None:
            ok, info = send(channel, payload)
        elif channel == "facebook":
            ok, info = fb.send_facebook(env["FB_PAGE_TOKEN"], env["FB_PAGE_ID"], payload,
                                        post=fb.http_post, sleep=sleep, attempts=1)
        else:
            ok, info = tg.send_telegram(env["TELEGRAM_BOT_TOKEN"], payload,
                                        post=tg.http_post, sleep=sleep, attempts=1)
        if ok:
            done[channel] = {"status": "sent", "at": tg.stamp(datetime.datetime.now(datetime.timezone.utc))}
            save(state, state_path)
            log(f"{channel}: sent weather for {day}")
            if persist:
                persist()
        else:
            failed = True
            for secret in (env.get("FB_PAGE_TOKEN"), env.get("TELEGRAM_BOT_TOKEN")):
                if secret:
                    info = str(info).replace(secret, "***")
            log(f"{channel}: failed: {info}")

    if persist:
        persist()
    return 1 if failed else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true", help="validate the forecast file")
    ap.add_argument("--merge-backup", help="merge a saved posting-state backup")
    args = ap.parse_args(argv)
    if args.merge_backup:
        current = weather.read_json(weather.STATE)
        backup = weather.read_json(args.merge_backup)
        changed = False
        for day, channels in backup.get("posted", {}).items():
            target = current.setdefault("posted", {}).setdefault(day, {})
            for channel, value in channels.items():
                if channel not in target:
                    target[channel] = value
                    changed = True
        if changed:
            save(current, weather.STATE)
        return 0
    weather.load()
    if args.check:
        print("Weather forecast file is valid.")
        return 0
    dry = args.dry_run or os.environ.get("DRY_RUN", "").lower() in ("1", "true", "yes")

    path = weather.STATE
    with open(path, encoding="utf8") as f:
        original = f.read()
    last = {"value": original}

    def persist():
        state_path = path
        if tg_changed():
            tg.commit_and_push(ROOT, os.path.relpath(state_path, ROOT))
            with open(path, encoding="utf8") as f:
                last["value"] = f.read()

    def tg_changed():
        with open(path, encoding="utf8") as f:
            return f.read() != last["value"]

    push = os.environ.get("PUSH_STATE") == "1" and not dry
    previous = tg.COMMIT_MESSAGE
    tg.COMMIT_MESSAGE = "Weather: recorded daily social posts [skip-social]"
    try:
        return run(dry=dry, persist=persist if push else None)
    finally:
        tg.COMMIT_MESSAGE = previous


if __name__ == "__main__":
    sys.exit(main())
