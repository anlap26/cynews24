# -*- coding: utf-8 -*-
"""Permanent weather page and the daily forecast data. See WEATHER.md."""
import datetime
import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(HERE, "content", "weather", "today.json")
STATE = os.path.join(HERE, "content", "weather-posted.json")
SLUG = "cyprus-weather"
DAILY_RE = re.compile(
    r"cyprus-weather-(?:[1-9]|[12][0-9]|3[01])-"
    r"(?:january|february|march|april|may|june|july|august|september|october|november|december)-[0-9]{4}"
    r"(?:-[a-z0-9-]+)?"
)
MONTHS = ["january", "february", "march", "april", "may", "june",
          "july", "august", "september", "october", "november", "december"]
OFFICIAL = {
    "forecast": "https://www.dom.org.cy/FORECAST/index.html",
    "warn": "https://www.dom.org.cy/WARNING/",
    "alarm": "https://www.meteoalarm.org/en/live/region/CY",
    "heat": "https://www.dom.org.cy/AWS/AWS_HS_Light.html",
    "air": "https://www.airquality.gov.cy/",
    "climate": "https://www.dom.org.cy/CLIMATOLOGY/English",
}

with open(os.path.join(HERE, "weather_content.json"), encoding="utf8") as _f:
    CONTENT = json.load(_f)


def read_json(path):
    with open(path, encoding="utf8") as f:
        return json.load(f)


def validate(d):
    if not isinstance(d, dict):
        raise ValueError("weather forecast must be a JSON object")
    day = d.get("date")
    if not isinstance(day, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day):
        raise ValueError("weather forecast date must be YYYY-MM-DD")
    datetime.date.fromisoformat(day)
    if not isinstance(d.get("source_url"), str) or not d["source_url"].startswith("https://"):
        raise ValueError("weather forecast source_url must be an https URL")
    for lang in ("en", "ru", "el"):
        block = d.get(lang)
        if not isinstance(block, dict):
            raise ValueError(f"weather forecast is missing {lang}")
        for key in ("summary", "details", "warnings", "outlook"):
            value = block.get(key)
            if not isinstance(value, str):
                raise ValueError(f"weather forecast {lang}.{key} must be text")
            if key == "summary" and not value.strip():
                raise ValueError(f"weather forecast {lang}.summary must not be empty")
        if sum(len(block[k]) for k in ("summary", "details", "warnings", "outlook")) > 3000:
            raise ValueError(f"weather forecast {lang} is too long for a social post (3000 characters max)")
    return d


def load(path=DATA):
    return validate(read_json(path))


def fingerprint(d):
    return hashlib.sha256(json.dumps(d, ensure_ascii=False, sort_keys=True).encode("utf8")).hexdigest()[:16]


def is_archive(slug):
    return bool(DAILY_RE.fullmatch(slug or ""))


def legacy_slug(day):
    d = datetime.date.fromisoformat(day)
    return f"cyprus-weather-{d.day}-{MONTHS[d.month-1]}-{d.year}"


def archive_notice(b, l, s):
    if not is_archive(s.get("slug")):
        return ""
    c = CONTENT[l]
    import weather_archive_render
    monthly = weather_archive_render.old_link(b, l, s.get("slug"))
    return (f'<aside class="weather-archive" style="border:2px solid #1d4ed8;border-radius:10px;padding:14px 18px;margin:16px 0">'
            f'<p style="margin:0">{b.e(c["archive"])} '
            f'<a style="font-weight:700" href="{b.href(f"/{l}/{SLUG}/")}">{b.e(c["archiveLink"])}</a></p>{monthly}</aside>')


def render(b, l):
    e = b.e
    c = CONTENT[l]
    d = load()
    f = d[l]
    path = f"/{l}/{SLUG}/"
    pathfn = lambda x: f"/{x}/{SLUG}/"
    trail = [(b.UI[l]["crumb_home"], f"/{l}/"), (c["h1"], path)]
    ld = [{
        "@context": "https://schema.org", "@type": "WebPage",
        "name": c["title"], "description": c["desc"], "url": b.abs_(path),
        "inLanguage": l, "dateModified": d["date"],
        "publisher": b.publisher_ld(),
        "about": {"@type": "Place", "name": "Cyprus"},
        "isBasedOn": d["source_url"],
    }, b.breadcrumb_ld(trail)]
    h = b.head(l, f'{c["title"]} | {b.SITE}', c["desc"], c["kw"], path, pathfn,
               "/assets/og-default.jpg", jsonld=ld, mod=d["date"])
    h += b.header(l, pathfn, "weather")
    crumbs = " › ".join(f'<a href="{b.href(p)}">{e(n)}</a>' for n, p in trail[:-1])
    h += f'<main id="main" class="wrap"><nav class="crumb" aria-label="breadcrumb">{crumbs}</nav><article class="a">'
    h += f'<h1>{e(c["h1"])}</h1>'

    hidden = "" if d["date"] != b.TODAY else " hidden"
    h += (f'<section id="today-forecast" data-weather-date="{e(d["date"])}" data-weather-version="{fingerprint(d)}"'
          f' style="background:rgba(37,99,235,.08);border:1px solid rgba(37,99,235,.35);border-radius:12px;padding:18px 20px;margin:18px 0 28px">'
          f'<h2 style="margin-top:0">{e(c["today"].format(date=b.fdate(d["date"], l, True)))}</h2>'
          f'<p id="weather-stale"{hidden}><strong>{e(c["stale"])}</strong> '
          f'<a href="{OFFICIAL["forecast"]}" rel="noopener">{e(c["links"]["forecast"])}</a></p>'
          f'<p style="font-size:1.15em"><strong>{e(f["summary"])}</strong></p>')
    if f["details"].strip():
        h += f'<p>{e(f["details"])}</p>'
    if f["warnings"].strip():
        h += f'<p><strong>{e(c["warnings"])}:</strong> {e(f["warnings"])} <a href="{OFFICIAL["warn"]}" rel="noopener">{e(c["links"]["warn"])}</a></p>'
    if f["outlook"].strip():
        h += f'<p><strong>{e(c["outlook"])}:</strong> {e(f["outlook"])}</p>'
    h += f'<p class="meta"><a href="{e(d["source_url"])}" rel="noopener">{e(c["source"])}</a></p></section>'
    h += ('<script>(function(){var s=document.getElementById("today-forecast"),n=document.getElementById("weather-stale");'
          'try{var p=new Intl.DateTimeFormat("en-CA",{timeZone:"Asia/Nicosia",year:"numeric",month:"2-digit",day:"2-digit"}).formatToParts(new Date());'
          'var o={};p.forEach(function(x){o[x.type]=x.value});n.hidden=(o.year+"-"+o.month+"-"+o.day)===s.getAttribute("data-weather-date");}catch(e){}})();</script>')

    def ext(key):
        return f'<a href="{OFFICIAL[key]}" target="_blank" rel="noopener">{e(c["links"][key])}</a>'

    h += '<div class="body">'
    for key, title, text in c["sections"]:
        h += f'<h2 id="{key}">{e(title)}</h2><p>{e(text)}</p>'
        if key == "climate":
            rows = "".join(f'<tr><th scope="row">{e(m)}</th><td>{e(r)}</td></tr>' for m, r in zip(c["months"], c["rows"]))
            h += (f'<div style="overflow-x:auto"><table><thead><tr><th scope="col">{e(c["month"])}</th>'
                  f'<th scope="col">{e(c["expect"])}</th></tr></thead><tbody>{rows}</tbody></table></div>')
            monthly = b.BYSLUG.get("cyprus-weather-by-month")
            extra = ""
            if monthly and l not in monthly.get("missing", ()):
                extra = f' · <a href="{b.href(f"/{l}/cyprus-weather-by-month/")}">{e(monthly["title"][l])}</a>'
            h += f'<p>{e(c["more"])} {ext("climate")}{extra}</p>'
        elif key == "heat":
            h += f'<p>{ext("heat")}</p>'
        elif key == "dust":
            h += f'<p>{ext("air")}</p>'
        elif key == "warnings":
            h += "<ul>" + "".join(f"<li>{ext(k)}</li>" for k in ("warn", "forecast", "alarm")) + "</ul>"
    h += "</div>"

    import weather_archive_render
    h += weather_archive_render.index_block(b, l)

    related = []
    for slug in ("beaches-in-cyprus", "best-things-to-do-cyprus-2026", "flights-to-cyprus", "ambulance-emergency-numbers-cyprus"):
        s = b.BYSLUG.get(slug)
        if s and l in b.indexable_langs(s):
            related.append(f'<li><a href="{b.href(f"/{l}/{slug}/")}">{e(s["title"][l])}</a></li>')
    if related:
        h += f'<section><h2>{e(c["related"])}</h2><ul>{"".join(related)}</ul></section>'
    h += "</article></main>" + b.footer(l)
    return h
