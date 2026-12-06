# -*- coding: utf-8 -*-
"""Sunday "Week in review" / "Итоги недели" digest for CyNews 24.

The week is Monday–Sunday in Asia/Nicosia. The digest summarises Cyprus news
from that week, with links to our articles. World news and earlier digests
are left out. It is meant to be published Sunday evening (18:00 Asia/Nicosia).

  python3 week_in_review.py --dry-run
  python3 week_in_review.py --date 2026-12-06 --dry-run
  python3 week_in_review.py --write
  python3 week_in_review.py --write --force
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import sys
from collections import OrderedDict

import build
import news_publish

HERE = os.path.dirname(os.path.abspath(__file__))
ART_DIR = os.path.join(HERE, "content", "articles")
HOME_PATH = os.path.join(HERE, "content", "home.json")
SLUG_PREFIX = "week-in-review-"
DIGEST_IMG = "summit-palace"
CAT_ORDER = ("politics", "economy", "real-estate", "society", "tourism", "sport")
MIN_DIGEST_WORDS = 500

CAT_H = {
    "en": {
        "politics": "Politics",
        "economy": "The economy",
        "real-estate": "Property and planning",
        "society": "Society and daily life",
        "tourism": "Travel and tourism",
        "sport": "Sport",
    },
    "ru": {
        "politics": "Политика",
        "economy": "Экономика",
        "real-estate": "Недвижимость и планирование",
        "society": "Общество и повседневная жизнь",
        "tourism": "Туризм и поездки",
        "sport": "Спорт",
    },
    "el": {
        "politics": "Πολιτική",
        "economy": "Οικονομία",
        "real-estate": "Ακίνητα και πολεοδομία",
        "society": "Κοινωνία και καθημερινότητα",
        "tourism": "Ταξίδια και τουρισμός",
        "sport": "Αθλητισμός",
    },
}

ALT = {
    "en": "The Presidential Palace in Nicosia. A library photograph, not taken for this week's digest.",
    "ru": "Президентский дворец в Никосии. Архивное фото, снято не для этого обзора недели.",
    "el": "Το Προεδρικό Μέγαρο στη Λευκωσία. Αρχειακή φωτογραφία, όχι από τη σύνταξη αυτής της ανασκόπησης.",
}

PHOTO_CREDIT_NOTE = {
    "en": "The photograph is of the Presidential Palace in Nicosia and is used under its open licence; it was not taken for this digest.",
    "ru": "На фотографии — Президентский дворец в Никосии; снимок используется по открытой лицензии и сделан не для этого обзора.",
    "el": "Η φωτογραφία δείχνει το Προεδρικό Μέγαρο στη Λευκωσία και χρησιμοποιείται με ανοιχτή άδεια· δεν τραβήχτηκε για αυτή την ανασκόπηση.",
}


def _nicosia_today():
    if os.environ.get("TODAY"):
        return datetime.date.fromisoformat(os.environ["TODAY"][:10])
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo("Asia/Nicosia")).date()
    except Exception:
        return (datetime.datetime.utcnow() + datetime.timedelta(hours=2)).date()


def sunday_of(day):
    """The Sunday that closes the week containing `day` (Mon–Sun)."""
    if isinstance(day, str):
        day = datetime.date.fromisoformat(day[:10])
    # weekday(): Mon=0 … Sun=6. Days until Sunday:
    return day + datetime.timedelta(days=(6 - day.weekday()))


def week_bounds(sunday):
    """Return (monday, sunday) as date objects for the digest week."""
    if isinstance(sunday, str):
        sunday = datetime.date.fromisoformat(sunday[:10])
    if sunday.weekday() != 6:
        raise ValueError(f"{sunday.isoformat()} is not a Sunday")
    return sunday - datetime.timedelta(days=6), sunday


def slug_for(sunday):
    if isinstance(sunday, datetime.date):
        sunday = sunday.isoformat()
    return SLUG_PREFIX + sunday


def is_digest(s):
    return str(s.get("slug") or "").startswith(SLUG_PREFIX)


def cyprus_week_stories(monday, sunday, stories=None):
    """Cyprus news in [monday, sunday], excluding guides, world news and earlier digests."""
    if isinstance(monday, datetime.date):
        monday, sunday = monday.isoformat(), sunday.isoformat()
    out = []
    for s in stories if stories is not None else build.STORIES:
        if s.get("guide") or is_digest(s) or s.get("cat") == "world":
            continue
        if monday <= s["date"] <= sunday:
            out.append(s)
    out.sort(key=lambda s: (CAT_ORDER.index(s["cat"]) if s["cat"] in CAT_ORDER else 99, s["date"], s["slug"]))
    return out


def _plain(text):
    text = re.sub(r"\[([^\]]*)\](\([^)]*\))", r"\1", text or "")
    return re.sub(r"\s+", " ", text).strip()


def _sentences(text, n=2):
    text = _plain(text)
    parts = re.split(r"(?<=[.!?…])\s+", text)
    parts = [p for p in parts if p]
    return " ".join(parts[:n]).strip()


def story_blurb(s, l):
    """One compact paragraph per story: the linked title and the published lede, no paraphrase."""
    title = s["title"][l]
    lede = _plain(s["lede"][l]).rstrip(".")
    return f"[{title}](/{l}/{s['slug']}/). {lede}."

    return chunk


def _fmt_span(monday, sunday, l):
    """'30 November – 6 December 2026' (and ru/el genitive month forms)."""
    if monday.year == sunday.year and monday.month == sunday.month:
        if l == "en":
            return f"{monday.day}–{sunday.day} {build.MONTHS[l][sunday.month-1]} {sunday.year}"
        return f"{monday.day}–{sunday.day} {build.MONTHS[l][sunday.month-1]} {sunday.year}"
    if l == "en":
        return (f"{monday.day} {build.MONTHS[l][monday.month-1]} – "
                f"{sunday.day} {build.MONTHS[l][sunday.month-1]} {sunday.year}")
    return (f"{monday.day} {build.MONTHS[l][monday.month-1]} — "
            f"{sunday.day} {build.MONTHS[l][sunday.month-1]} {sunday.year}")


def titles_for(monday, sunday):
    span = {l: _fmt_span(monday, sunday, l) for l in news_publish.IMPACT_H}
    # Unique title part must stay at or under 60 characters.
    return {
        "en": f"Week in review, {span['en']}",
        "ru": f"Итоги недели, {span['ru']}",
        "el": f"Ανασκόπηση εβδομάδας, {span['el']}",
    }


def _intro(monday, sunday, stories, l):
    span = _fmt_span(monday, sunday, l)
    n = len(stories)
    counts = OrderedDict()
    for s in stories:
        counts[s["cat"]] = counts.get(s["cat"], 0) + 1
    if l == "en":
        lead = (f"This Cyprus week in review covers the main stories from {span}, "
                f"as reported on CyNews 24. {n} Cyprus reports from the week are summarised below, "
                f"with links to the full articles.")
        bits = []
        for cat, c in counts.items():
            label = CAT_H[l][cat] if cat in CAT_H[l] else cat
            bits.append(f"{c} in {label.lower()}" if c else "")
        second = "The week ran across " + ", ".join(bits[:-1] + ["and " + bits[-1]]) + "." if bits else ""
        close = (f"Section hubs for [{CAT_H[l]['politics'].lower()}](/{l}/politics/), "
                 f"[{CAT_H[l]['society'].lower()}](/{l}/society/) and "
                 f"[events this week](/{l}/events/) sit alongside the reports.")
        return "\n\n".join(p for p in (lead, second, close) if p)
    if l == "ru":
        lead = (f"Итоги недели на Кипре за {span}: ниже — главное из наших публикаций этой недели, "
                f"со ссылками на полные материалы. В обзор вошли {n} кипрских репортажей CyNews 24.")
        bits = []
        for cat, c in counts.items():
            label = CAT_H[l][cat] if cat in CAT_H[l] else cat
            bits.append(f"{c} — {label.lower()}")
        second = "По разделам: " + "; ".join(bits) + "." if bits else ""
        close = (f"Рядом с материалами остаются разделы [{CAT_H[l]['politics'].lower()}](/{l}/politics/), "
                 f"[{CAT_H[l]['society'].lower()}](/{l}/society/) и "
                 f"[события недели](/{l}/events/).")
        return "\n\n".join(p for p in (lead, second, close) if p)
    lead = (f"Η ανασκόπηση εβδομάδας στην Κύπρο για το διάστημα {span} συγκεντρώνει τα κύρια θέματα "
            f"που καλύψαμε στο CyNews 24, με συνδέσμους στα πλήρη κείμενα. "
            f"Στην ανασκόπηση περιλαμβάνονται {n} κυπριακά ρεπορτάζ της εβδομάδας.")
    bits = []
    for cat, c in counts.items():
        label = CAT_H[l][cat] if cat in CAT_H[l] else cat
        bits.append(f"{c} στην ενότητα {label}")
    second = "Κατανομή: " + "; ".join(bits) + "." if bits else ""
    close = (f"Δίπλα στις ειδήσεις μένουν οι ενότητες [{CAT_H[l]['politics']}](/{l}/politics/), "
             f"[{CAT_H[l]['society']}](/{l}/society/) και "
             f"[οι εκδηλώσεις της εβδομάδας](/{l}/events/).")
    return "\n\n".join(p for p in (lead, second, close) if p)


def _impact(stories, l):
    """80–120 words, only facts already in this week's Cyprus stories."""
    prefer = {"economy": 0, "tourism": 1, "real-estate": 2, "society": 3, "politics": 4, "sport": 5}
    ranked = sorted(stories, key=lambda s: (prefer.get(s["cat"], 9), s["date"]))
    if l == "en":
        head = ("For people living in Cyprus, the facts of the week that most clearly touch daily life "
                "are these, taken from our reports:")
        tail = "The full pieces, with the figures and names as we reported them, are linked above and in the sections."
    elif l == "ru":
        head = ("Для жителей Кипра из публикаций этой недели прямо на повседневную жизнь больше всего влияют такие факты:")
        tail = "Полные материалы, с теми же цифрами и именами, что мы уже публиковали, собраны выше по разделам."
    else:
        head = ("Για τους κατοίκους της Κύπρου, τα γεγονότα της εβδομάδας που αγγίζουν πιο άμεσα την καθημερινότητα, "
                "όπως τα καταγράψαμε, είναι τα εξής:")
        tail = "Τα πλήρη κείμενα, με τα ίδια στοιχεία και ονόματα, υπάρχουν στους συνδέσμους παραπάνω."
    facts = []
    for s in ranked:
        one = _sentences(s["lede"][l], 1).rstrip(".")
        facts.append(f"[{s['title'][l]}](/{l}/{s['slug']}/): {one}.")
    # Grow from two facts until we are inside 80–120 words.
    i = 2
    text = " ".join([head] + facts[:i] + [tail])
    while news_publish.words(text) < news_publish.IMPACT_MIN_WORDS and i < len(facts):
        i += 1
        text = " ".join([head] + facts[:i] + [tail])
    while news_publish.words(text) > news_publish.IMPACT_MAX_WORDS and i > 2:
        i -= 1
        text = " ".join([head] + facts[:i] + [tail])
    return text


def _desc(monday, sunday, stories, l):
    span = _fmt_span(monday, sunday, l)
    n = len(stories)
    if l == "en":
        text = (f"Cyprus week in review, {span}: {n} CyNews 24 reports on politics, the economy "
                f"and daily life, with links to the full articles.")
    elif l == "ru":
        text = (f"Итоги недели на Кипре, {span}: {n} материалов CyNews 24 о политике, экономике "
                f"и повседневной жизни, со ссылками на полные тексты.")
    else:
        text = (f"Ανασκόπηση εβδομάδας στην Κύπρο, {span}: {n} ρεπορτάζ του CyNews 24 για πολιτική, "
                f"οικονομία και καθημερινότητα, με συνδέσμους στα πλήρη κείμενα.")
    # Keep desc inside 110–175 characters.
    if len(text) > 175:
        text = text[:174].rsplit(" ", 1)[0] + "."
    return text


def _kw(l, monday, sunday):
    year = str(sunday.year)
    if l == "en":
        return [
            "Cyprus week in review",
            f"week in review Cyprus {year}",
            "Cyprus news this week",
            "Cyprus politics",
            "Cyprus economy",
            "CyNews 24",
        ]
    if l == "ru":
        return [
            "итоги недели Кипр",
            f"итоги недели Кипр {year}",
            "новости Кипра за неделю",
            "политика Кипра",
            "экономика Кипра",
            "CyNews 24",
        ]
    return [
        "ανασκόπηση εβδομάδας Κύπρος",
        f"ανασκόπηση εβδομάδας Κύπρος {year}",
        "ειδήσεις Κύπρου της εβδομάδας",
        "πολιτική Κύπρου",
        "οικονομία Κύπρου",
        "CyNews 24",
    ]


def _lede(monday, sunday, stories, l):
    span = _fmt_span(monday, sunday, l)
    n = len(stories)
    if l == "en":
        return (f"A recap of {n} Cyprus stories we reported from {span}, grouped by topic, "
                f"with links to the original CyNews 24 articles.")
    if l == "ru":
        return (f"Краткий обзор {n} кипрских материалов, которые мы опубликовали с {span}, "
                f"по темам и со ссылками на исходные статьи CyNews 24.")
    return (f"Σύντομη ανακεφαλαίωση {n} κυπριακών θεμάτων που καλύψαμε από {span}, "
            f"ανά ενότητα και με συνδέσμους στα άρθρα του CyNews 24.")


def build_body(monday, sunday, stories, l):
    parts = [_intro(monday, sunday, stories, l)]
    by_cat = OrderedDict()
    for s in stories:
        by_cat.setdefault(s["cat"], []).append(s)
    for cat in CAT_ORDER:
        group = by_cat.get(cat)
        if not group:
            continue
        parts.append(f"## {CAT_H[l][cat]}")
        for s in group:
            parts.append(story_blurb(s, l))
    parts.append(PHOTO_CREDIT_NOTE[l])
    parts.append(f"## {news_publish.IMPACT_H[l]}")
    parts.append(_impact(stories, l))
    return "\n\n".join(parts)


def article_dict(monday, sunday, stories):
    titles = titles_for(monday, sunday)
    slug = slug_for(sunday)
    art = {
        "slug": slug,
        "cat": "society",
        "date": sunday.isoformat(),
        "img": DIGEST_IMG,
        "week_in_review": True,
    }
    for l in ("ru", "en", "el"):
        body = build_body(monday, sunday, stories, l)
        title = titles[l]
        if len(title) > 60:
            raise SystemExit(f"{l} title is {len(title)} characters (max 60): {title}")
        desc = _desc(monday, sunday, stories, l)
        if not (110 <= len(desc) <= 175):
            raise SystemExit(f"{l} desc is {len(desc)} characters (want 110–175): {desc}")
        art[l] = {
            "title": title,
            "lede": _lede(monday, sunday, stories, l),
            "desc": desc,
            "alt": ALT[l],
            "kw": _kw(l, monday, sunday),
            "body": body,
        }
        n = news_publish.words(re.sub(r"^## .+$", "", body, flags=re.M))
        # Count the same way the build will: headings stripped, link labels kept.
        fake = {"body": {l: build._paras(body)}}
        wc = news_publish.body_word_count(fake, l)
        if wc < MIN_DIGEST_WORDS:
            raise SystemExit(f"{l} digest is {wc} words (need {MIN_DIGEST_WORDS}+). Not writing.")
        imp = news_publish.impact_word_count(fake, l)
        if not (news_publish.IMPACT_MIN_WORDS <= imp <= news_publish.IMPACT_MAX_WORDS):
            raise SystemExit(f"{l} impact section is {imp} words (want 80–120). Not writing.")
        art[l]["_words"] = wc
        art[l]["_impact_words"] = imp
    return art


def generate(sunday=None, stories=None):
    sunday = sunday_of(sunday or _nicosia_today())
    monday, sunday = week_bounds(sunday)
    items = cyprus_week_stories(monday, sunday, stories=stories)
    if not items:
        raise SystemExit(f"No Cyprus news between {monday} and {sunday}; digest not built.")
    art = article_dict(monday, sunday, items)
    return monday, sunday, items, art


def article_path(sunday):
    return os.path.join(ART_DIR, slug_for(sunday) + ".json")


def dump_article(art):
    out = {k: v for k, v in art.items() if k in ("slug", "cat", "date", "img", "week_in_review")}
    for l in ("ru", "en", "el"):
        block = {k: v for k, v in art[l].items() if not k.startswith("_")}
        out[l] = block
    return json.dumps(out, ensure_ascii=False, indent=2) + "\n"


def update_home(slug):
    with open(HOME_PATH, encoding="utf8") as f:
        home = json.load(f)
    side = [x for x in ([home.get("lead")] + list(home.get("side") or [])) if x and x != slug]
    home["lead"] = slug
    home["side"] = side[:4]
    with open(HOME_PATH, "w", encoding="utf8") as f:
        json.dump(home, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return home


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", help="Sunday (or any day in the week) YYYY-MM-DD, Asia/Nicosia")
    ap.add_argument("--dry-run", action="store_true", help="Print the digest and write nothing")
    ap.add_argument("--write", action="store_true", help="Write the article JSON and update home.json")
    ap.add_argument("--force", action="store_true", help="Overwrite an existing digest for this Sunday")
    args = ap.parse_args(argv)
    if not args.write and not args.dry_run:
        args.dry_run = True
    day = args.date or os.environ.get("TODAY") or None
    monday, sunday, items, art = generate(day)
    path = article_path(sunday)
    print(f"Week {monday.isoformat()} – {sunday.isoformat()}: {len(items)} Cyprus stories")
    for l in ("ru", "en", "el"):
        print(f"  {l}: title {len(art[l]['title'])} chars, desc {len(art[l]['desc'])} chars, "
              f"{art[l]['_words']} words, impact {art[l]['_impact_words']} words")
        print(f"  title: {art[l]['title']}")
    if args.dry_run and not args.write:
        print("\n----- en body -----\n")
        print(art["en"]["body"])
        print("\nDry run: no files written.")
        return 0
    if os.path.exists(path) and not args.force:
        print(f"{path} already exists; leaving it in place (use --force to overwrite).")
        return 0
    os.makedirs(ART_DIR, exist_ok=True)
    with open(path, "w", encoding="utf8") as f:
        f.write(dump_article(art))
    home = update_home(art["slug"])
    print(f"Wrote {path}")
    print(f"Updated {HOME_PATH}: lead={home['lead']}, side={home['side']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
