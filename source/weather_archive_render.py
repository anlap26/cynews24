# -*- coding: utf-8 -*-
"""Render monthly weather archive pages and links."""
import datetime
import os
import re

import weather_archive as wa
import weather_page

TEXT = weather_page.read_json(os.path.join(wa.HERE, "weather_archive_text.json"))
RU_PREP = ["январе","феврале","марте","апреле","мае","июне","июле","августе","сентябре","октябре","ноябре","декабре"]
EL_ACC = ["Ιανουάριο","Φεβρουάριο","Μάρτιο","Απρίλιο","Μάιο","Ιούνιο","Ιούλιο","Αύγουστο","Σεπτέμβριο","Οκτώβριο","Νοέμβριο","Δεκέμβριο"]


def label(l, key):
    y, m = wa.parse_month(key)
    name = weather_page.CONTENT[l]["months"][m-1]
    if l == "en":
        return f"{name} {y}"
    return f"{name} {y}"


def when(l, key):
    y, m = wa.parse_month(key)
    if l == "ru":
        return f"{RU_PREP[m-1]} {y}"
    if l == "el":
        return f"{EL_ACC[m-1]} του {y}"
    return label(l, key)


def num(l, v):
    s = f"{v:.1f}"
    if s == "-0.0":
        s = "0.0"
    return s if l == "en" else s.replace(".", ",")


def short_date(l, day):
    d = datetime.date.fromisoformat(day)
    if l == "en":
        return f"{d.day} {weather_page.CONTENT[l]['months'][d.month-1][:3]}"
    return f"{d.day:02d}.{d.month:02d}"


def summarize(d):
    entries = []
    cities = {}
    rainy = set()
    for city, _, _ in wa.CITIES:
        vals = [(day, d["days"][day][city]) for day in sorted(d["days"]) if city in d["days"][day]]
        entries.extend((day, city, v) for day, v in vals)
        if vals:
            n = len(vals)
            rd = sum(1 for _, v in vals if v["precip"] >= wa.RAIN_MM)
            cities[city] = {
                "n": n,
                "tmax": sum(v["tmax"] for _, v in vals) / n,
                "tmin": sum(v["tmin"] for _, v in vals) / n,
                "precip": sum(v["precip"] for _, v in vals),
                "wind": max(v["wind"] for _, v in vals),
                "rain": rd,
            }
            rainy.update(day for day, v in vals if v["precip"] >= wa.RAIN_MM)
    days = wa.month_days(d["month"])
    full = sum(1 for day in days if all(c[0] in d["days"].get(day, {}) for c in wa.CITIES))
    out = {"cities": cities, "rainy": len(rainy), "full": full, "total": len(days),
           "warm": None, "cold": None, "recent": any(v["source"] == "recent" for _, _, v in entries)}
    if entries:
        hi = max(v["tmax"] for _, _, v in entries)
        lo = min(v["tmin"] for _, _, v in entries)
        out["warm"] = (hi, [(day, city) for day, city, v in entries if v["tmax"] == hi])
        out["cold"] = (lo, [(day, city) for day, city, v in entries if v["tmin"] == lo])
    return out


def extreme(b, l, ext, kind):
    t = TEXT[l]
    names = {c[0]: t["cities"][i] for i, c in enumerate(wa.CITIES)}
    value, places = ext
    day, city = places[0]
    return t[kind].format(value=num(l, value), city=names[city], dates=b.fdate(day, l))


def tie_note(b, l, ext):
    t = TEXT[l]
    names = {c[0]: t["cities"][i] for i, c in enumerate(wa.CITIES)}
    if len(ext[1]) <= 1:
        return ""
    prefix = {"en": "The same value was also recorded:", "ru": "Такая же температура была также:",
              "el": "Η ίδια τιμή καταγράφηκε επίσης:"}[l]
    return " " + prefix + " " + "; ".join(f"{names[c]}, {b.fdate(day, l)}" for day, c in ext[1][1:]) + "."


STYLE = """<style>
.wa-tablewrap{overflow-x:auto;margin:0 0 22px}
.wa-table{width:100%;border-collapse:collapse;font-size:14px;line-height:1.4}
.wa-table th,.wa-table td{padding:7px 6px;text-align:right;border-bottom:1px solid rgba(127,127,127,.25)}
.wa-table thead th{padding-top:8px;border-bottom:2px solid rgba(127,127,127,.45)}
.wa-table th:first-child{text-align:left}
.wa-table tbody th{font-weight:600}
</style>"""


def table(headers, rows, caption=None, e=None):
    cap = f'<caption style="text-align:left;font-weight:700;padding:6px 0">{e(caption)}</caption>' if caption else ""
    head = "".join(f'<th scope="col">{e(h)}</th>' for h in headers)
    return (f'<div class="wa-tablewrap"><table class="wa-table">'
            f'{cap}<thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>')


CELL = ""
FIRST = 'scope="row"'


def index_block(b, l, months=None):
    months = wa.load_all() if months is None else months
    t = TEXT[l]
    if not months:
        return ""
    items = []
    for key in sorted(months, reverse=True):
        items.append(f'<li><a href="{b.href(wa.path(l, key))}">{b.e(label(l, key))}</a></li>')
    return (f'<section id="archive" style="margin:26px 0"><h2>{b.e(t["archive"])}</h2>'
            f'<p>{b.e(t["archiveIntro"])}</p><ul>{"".join(items)}</ul></section>')


def old_link(b, l, slug, months=None):
    m = re.match(r"cyprus-weather-\d{1,2}-([a-z]+)-(\d{4})", slug or "")
    if not m or m.group(1) not in weather_page.MONTHS:
        return ""
    key = f"{m.group(2)}-{weather_page.MONTHS.index(m.group(1)) + 1:02d}"
    months = wa.load_all() if months is None else months
    t = TEXT[l]
    if key in months:
        return (f'<p style="margin:10px 0 0">{b.e(t["oldLink"])} '
                f'<a style="font-weight:700" href="{b.href(wa.path(l, key))}">{b.e(t["title"].format(when=when(l, key)))}</a></p>')
    if months:
        return f'<p style="margin:10px 0 0"><a href="{b.href(f"/{l}/{weather_page.SLUG}/")}#archive">{b.e(t["archive"])}</a></p>'
    return ""


def visible_days(d, days, today):
    return [day for day in days if day < today or day in d["days"]]


def render(b, l, key, months=None):
    e = b.e
    months = wa.load_all() if months is None else months
    d = months[key]
    t = TEXT[l]
    w = when(l, key)
    name = label(l, key)
    title = t["title"].format(when=w)
    desc = t["desc"].format(when=w)
    p = wa.path(l, key)
    pathfn = lambda x: wa.path(x, key)
    hub = f"/{l}/{weather_page.SLUG}/"
    trail = [(b.UI[l]["crumb_home"], f"/{l}/"), (weather_page.CONTENT[l]["h1"], hub), (name, p)]
    s = summarize(d)
    y, m = wa.parse_month(key)
    days = wa.month_days(key)
    names = {c[0]: t["cities"][i] for i, c in enumerate(wa.CITIES)}

    complete = s["full"] == s["total"]
    if not s["cities"]:
        status = t["empty"].format(month=name)
    elif complete:
        status = t["complete"].format(total=s["total"])
    elif key < b.TODAY[:7]:
        status = t["incomplete"].format(n=s["full"], total=s["total"])
    else:
        status = t["partial"].format(n=s["full"], total=s["total"])

    if s["recent"]:
        status += " " + {
            "en": "Some recent days contain preliminary data marked with an asterisk.",
            "ru": "За некоторые последние дни указаны предварительные данные, отмеченные звёздочкой.",
            "el": "Ορισμένες πρόσφατες ημέρες περιέχουν προσωρινά δεδομένα, σημειωμένα με αστερίσκο.",
        }[l]
    faq = []
    body = f'<p class="dek">{e(t["lead"].format(when=w))}</p><p>{e(status)}</p>'
    body += f'<p class="meta">{e(t["updated"])}: <time datetime="{e(d["updated"])}">{e(b.fdate(d["updated"], l))}</time></p>'
    nav = [f'<a href="{b.href(hub)}">{e(weather_page.CONTENT[l]["h1"])}</a>']
    prev, nxt = wa.shift_month(key, -1), wa.shift_month(key, 1)
    if prev in months:
        nav.insert(0, f'<a rel="prev" href="{b.href(wa.path(l, prev))}">← {e(label(l, prev))}</a>')
    if nxt in months:
        nav.append(f'<a rel="next" href="{b.href(wa.path(l, nxt))}">{e(label(l, nxt))} →</a>')
    body += f'<nav aria-label="{e(t["archive"])}" style="display:flex;flex-wrap:wrap;gap:8px 18px;margin:16px 0 24px">{"".join(nav)}</nav>'
    body += '<div class="body">'

    if s["cities"]:
        warm = extreme(b, l, s["warm"], "warm") + tie_note(b, l, s["warm"])
        cold = extreme(b, l, s["cold"], "cold") + tie_note(b, l, s["cold"])
        rain = t["rain"].format(n=s["rainy"])
        body += f'<h2 id="summary">{e(t["summary"])}</h2><ul><li>{e(warm)}</li><li>{e(cold)}</li><li>{e(rain)}</li></ul>'
        rows = []
        for city, _, _ in wa.CITIES:
            c = s["cities"].get(city)
            if not c:
                vals = ["—"] * 5
            else:
                vals = [num(l, c["tmax"]), num(l, c["tmin"]), num(l, c["precip"]), str(c["rain"]), num(l, c["wind"])]
            rows.append(f'<tr><th {FIRST}>{e(names[city])}</th>' + "".join(f"<td>{e(v)}</td>" for v in vals) + "</tr>")
        body += table([t["city"], t["avgMax"], t["avgMin"], t["totalRain"], t["rainDays"], t["wind"]], rows, e=e)
        body += f'<p class="meta">{e(t["define"])}</p>'

        faq.append((t["qWarm"].format(when=w), warm + " " + cold))
        rain_details = ", ".join(f'{names[c]}: {s["cities"][c]["rain"]}' for c, _, _ in wa.CITIES if c in s["cities"])
        faq.append((t["qRain"].format(when=w), t["aRain"].format(n=s["rainy"], details=rain_details)))
        avg = "; ".join(f'{names[c]}: {num(l, s["cities"][c]["tmax"])} °C / {num(l, s["cities"][c]["tmin"])} °C'
                        for c, _, _ in wa.CITIES if c in s["cities"])
        faq.append((t["qAvg"], t["aAvg"].format(details=avg)))

    normal = wa.NORMAL_RAIN[m-1]
    body += f'<h2 id="normal">{e(t["normalH"])}</h2><p>{e(t["normal"].format(month=weather_page.CONTENT[l]["months"][m-1], normal=num(l, normal)))}</p>'
    if complete:
        average = sum(s["cities"][c[0]]["precip"] for c in wa.CITIES) / len(wa.CITIES)
        body += f'<p>{e(t["compare"].format(avg=num(l, average), pct=round(average / normal * 100)))}</p>'
    else:
        body += f'<p>{e(t["comparePartial"])}</p>'
    body += f'<p class="meta"><a href="{e(wa.NORMAL_URL)}" rel="noopener">{e(t["normalSource"])}</a></p>'

    if visible_days(d, days, b.TODAY):
        city_nav = " · ".join(f'<a href="#{c}">{e(names[c])}</a>' for c, _, _ in wa.CITIES)
        body += f'<p style="margin-top:24px">{city_nav}</p>'
        if s["recent"]:
            body += f'<p class="meta">{t["recent"]}</p>'
        visible = [day for day in days if day < b.TODAY or day in d["days"]]
        for city, _, _ in wa.CITIES:
            body += f'<h2 id="{city}">{e(names[city])} — {e(name)}</h2>'
            if not visible:
                body += f'<p>{e(t["empty"].format(month=name))}</p>'
                continue
            rows = []
            for day in visible:
                v = d["days"].get(day, {}).get(city)
                star = " *" if v and v["source"] == "recent" else ""
                first = f'<th {FIRST}><time datetime="{day}" title="{e(b.fdate(day, l))}">{e(short_date(l, day))}</time>{star}</th>'
                if v:
                    cells = "".join(f'<td>{e(num(l, v[f[0]]))}</td>' for f in wa.FIELDS)
                else:
                    cells = f'<td colspan="4">{e(t["pending"])}</td>'
                rows.append(f"<tr>{first}{cells}</tr>")
            body += table([t["date"], t["tmax"], t["tmin"], t["precip"], t["wind"]], rows, e=e)

    else:
        for city, _, _ in wa.CITIES:
            body += f'<h2 id="{city}">{e(names[city])} — {e(name)}</h2><p>{e(t["pending"])}</p>'

    if not s["cities"]:
        faq.append((t["qWhen"], t["aWhen"]))
    faq.append((t["qSource"], t["aSource"]))
    body += f'<h2 id="source">{e(t["sourceH"])}</h2><p>{t["source"]}</p>'
    if s["recent"]:
        body += f'<p>{t["recent"]}</p>'
    body += f'<p>{e(t["timezone"])}</p>'
    body += f'<h2 id="faq">{e(t["faq"])}</h2>'
    for q, a in faq:
        body += f'<h3>{e(q)}</h3><p>{e(a)}</p>'
    body += "</div>"

    related = [(hub, weather_page.CONTENT[l]["h1"])]
    for slug in ("cyprus-weather-by-month", "beaches-in-cyprus", "best-things-to-do-cyprus-2026",
                 "flights-to-cyprus", "ambulance-emergency-numbers-cyprus"):
        story = b.BYSLUG.get(slug)
        if story and l in b.indexable_langs(story):
            related.append((f"/{l}/{slug}/", story["title"][l]))
        if len(related) == 3:
            break
    if len(related) < 3:
        related.append((f"/{l}/travel/", {"en": "Cyprus travel", "ru": "Путешествия по Кипру", "el": "Ταξίδια στην Κύπρο"}[l]))
    body += (f'<section id="related"><h2>{e(t["related"])}</h2><ul>'
             + "".join(f'<li><a href="{b.href(u)}">{e(n)}</a></li>' for u, n in related[:3])
             + "</ul></section>")

    places = {"@type": "Place", "name": "Cyprus"}
    ld = [{
        "@context": "https://schema.org", "@type": "WebPage",
        "name": title, "description": desc, "url": b.abs_(p), "inLanguage": l,
        "datePublished": d["created"], "dateModified": d["updated"],
        "publisher": b.publisher_ld(), "about": places,
        "isBasedOn": "https://open-meteo.com/en/docs/historical-weather-api",
    }, b.breadcrumb_ld(trail)]
    available = sorted(d["days"])
    if available:
        ld.append({
            "@context": "https://schema.org", "@type": "Dataset",
            "name": title,
            "description": t["lead"].format(when=w) + " " + t["aSource"],
            "url": b.abs_(p), "inLanguage": l,
            "creator": {"@type": "Organization", "name": "Open-Meteo", "url": "https://open-meteo.com/"},
            "publisher": b.publisher_ld(),
            "license": "https://creativecommons.org/licenses/by/4.0/",
            "isBasedOn": "https://open-meteo.com/en/docs/historical-weather-api",
            "temporalCoverage": f"{available[0]}/{available[-1]}",
            "spatialCoverage": [
                {"@type": "Place", "name": names[c],
                 "geo": {"@type": "GeoCoordinates", "latitude": lat, "longitude": lon}}
                for c, lat, lon in wa.CITIES
            ],
            "variableMeasured": ["temperature_2m_max", "temperature_2m_min", "precipitation_sum", "wind_speed_10m_max"],
            "dateModified": d["updated"],
        })
    ld.append({
        "@context": "https://schema.org", "@type": "FAQPage", "inLanguage": l,
        "mainEntity": [{"@type": "Question", "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq],
    })
    kw = [title.split(":")[0], weather_page.CONTENT[l]["h1"], t["archive"]]
    h = b.head(l, f"{title} | {b.SITE}", desc, kw, p, pathfn, "/assets/og-default.jpg",
               jsonld=ld, mod=d["updated"])
    h += b.header(l, pathfn, "weather")
    crumbs = " › ".join(f'<a href="{b.href(u)}">{e(n)}</a>' for n, u in trail[:-1])
    h += (f'<main id="main" class="wrap"><nav class="crumb" aria-label="breadcrumb">{crumbs}</nav>'
          f'<article class="a">{STYLE}<h1>{e(title)}</h1>{body}</article></main>' + b.footer(l))
    return h
