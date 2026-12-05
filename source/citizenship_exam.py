# -*- coding: utf-8 -*-
"""Generator for the /citizenship-exam/ section (ru / en / el).

build.py passes itself in as `B` (it cannot be imported here: it would run twice). The section is
static HTML plus one JSON file and one script for the quiz. No official exam question is reproduced:
the questions are CyNews 24's own practice questions (see citizenship_exam_bank.py)."""
import json
import re

import citizenship_exam_bank as bank
import citizenship_exam_data as D

SECTION = "citizenship-exam"
VERSION = "20261205"
CSS_PATH = "/assets/css/exam.css"
JS_PATH = "/assets/js/exam-quiz.js"
DATA_PATH = "/assets/data/exam-bank.json"
LANGS = D.LANGS
ALL = {**D.PAGES, **D.TOPICS_PAGES}
SLUGS = [s for s, _ in D.SUBNAV]                       # "" is the hub
ISO = D.VERIFIED + "T12:00:00+02:00"
MIN_QUIZ = 25


def section_path(l, slug=""):
    return f"/{l}/{SECTION}/" + (f"{slug}/" if slug else "")


def questions():
    """Bank with the per-question source overrides applied."""
    out = []
    for q in bank.BANK:
        q = dict(q)
        q["s"] = list(D.SRC_OVERRIDE.get(q["id"], q["s"]))
        out.append(q)
    return out


def source_link(key):
    name, url = D.SOURCES[key]
    return name, url


def bank_json():
    qs = questions()
    used = []
    for q in qs:
        for k in q["s"]:
            if k not in used:
                used.append(k)
    return json.dumps({
        "version": D.VERIFIED, "pass_citizenship": 15, "pass_residence": 13, "count": MIN_QUIZ, "minutes": 45,
        "sources": {k: list(D.SOURCES[k]) for k in used},
        "topics": {t: D.TOPIC_LABEL[t] for t in bank.TOPICS},
        "questions": [{"id": q["id"], "t": q["t"], "q": q["q"], "o": q["o"], "a": q["a"], "x": q["x"], "s": q["s"]} for q in qs],
    }, ensure_ascii=False, separators=(",", ":"))


# ---------------------------------------------------------------- rendering
def md(B, text):
    """**bold** plus the site's [label](url) links."""
    parts = text.split("**")
    out = []
    for i, p in enumerate(parts):
        html = B.render_inline(p)
        out.append(f"<strong>{html}</strong>" if i % 2 else html)
    return "".join(out)


def src_line(B, l, keys):
    if not keys:
        return ""
    links = []
    for k in keys:
        name, url = source_link(k)
        links.append(f'<a href="{B.e(url)}" target="_blank" rel="{B._ext_rel(url)}">{B.e(name)}</a>')
    return f'<p class="srcline"><b>{B.e(D.UI[l]["sources"])}:</b> {"; ".join(links)}</p>'


def table_html(B, l, tb):
    head = "".join(f"<th>{md(B, c)}</th>" for c in tb["head"][l])
    rows = "".join("<tr>" + "".join(f"<td>{md(B, c)}</td>" for c in r) + "</tr>" for r in tb["rows"][l])
    return f'<div class="tw"><table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>'


def question_html(B, l, q, n):
    u = D.UI[l]
    tr = (l != "el")
    opts = []
    for i, o in enumerate(q["o"]):
        mark = " class=\"ok\"" if i == q["a"] else ""
        t = B.e(o["el"]) + (f' <span class="tr">· {B.e(o[l])}</span>' if tr else "")
        opts.append(f"<li{mark}>{t}</li>")
    stem = B.e(q["q"]["el"]) + (f'<br><span class="tr">{B.e(q["q"][l])}</span>' if tr else "")
    ans = q["o"][q["a"]]
    ans_txt = B.e(ans["el"]) + (f' · {B.e(ans[l])}' if tr else "")
    links = []
    for k in q["s"]:
        name, url = source_link(k)
        links.append(f'<a href="{B.e(url)}" target="_blank" rel="{B._ext_rel(url)}">{B.e(name)}</a>')
    return (f'<div class="qa" id="q{q["id"]}"><p class="q"><b>{n}.</b> {stem}</p><ol class="opts" type="A">{"".join(opts)}</ol>'
            f'<details><summary>{B.e(u["answer"])}</summary><p><b>{B.e(u["answer"])}:</b> {ans_txt}</p>'
            f'<p><b>{B.e(u["why"])}:</b> {B.e(q["x"][l])}</p><p class="srcline">{"; ".join(links)}</p></details></div>')


def bank_html(B, l, limit=None, topics=None):
    u = D.UI[l]
    qs = questions()
    out = []
    n = 0
    for t in topics or bank.TOPICS:
        sub = [q for q in qs if q["t"] == t]
        if limit:
            sub = sub[:limit]
        if not sub:
            continue
        items = []
        for q in sub:
            n += 1
            items.append(question_html(B, l, q, n))
        out.append(f'<h3 id="bank-{t}">{B.e(D.TOPIC_LABEL[t][l])} <span class="cnt">({len([x for x in qs if x["t"] == t])} {B.e(u["questions"])})</span></h3>{"".join(items)}')
    return "".join(out)


def syllabus_html(B, l):
    items = []
    for names, el, slug in D.SYLLABUS:
        link = B.href(section_path(l, slug))
        items.append(f'<li><a href="{B.e(link)}">{B.e(names[l])}</a><br><span class="tr" lang="el">{B.e(el)}</span></li>')
    head = {"ru": "14 официальных тем экзамена (редакция 22 сентября 2026)", "en": "The 14 official exam topics (version of 22 September 2026)", "el": "Οι 14 επίσημες ενότητες (έκδοση 22 Σεπτεμβρίου 2026)"}[l]
    return f'<h2>{B.e(head)}</h2><ol class="syl">{"".join(items)}</ol>{src_line(B, l, ["syllabus", "notice-nov26"])}'


def glossary_html(B, l):
    head = {"ru": ["Греческий", "Русский", "English"], "en": ["Greek", "Русский", "English"], "el": ["Ελληνικά", "Русский", "English"]}[l]
    cols = [0, 1, 2]
    if l == "ru":
        cols = [0, 1, 2]
    rows = "".join(f'<tr><td lang="el"><b>{B.e(a)}</b></td><td lang="ru">{B.e(b)}</td><td lang="en">{B.e(c)}</td></tr>' for a, b, c in D.GLOSSARY)
    return f'<div class="tw"><table><thead><tr><th>{head[0]}</th><th>{head[1]}</th><th>{head[2]}</th></tr></thead><tbody>{rows}</tbody></table></div>'


def faq_html(B, l):
    items = []
    for q, a, keys in D.FAQ_FULL:
        items.append(f'<details class="faqi"><summary>{B.e(q[l])}</summary><div>{md(B, a[l])}{src_line(B, l, keys)}</div></details>')
    return "".join(items)


def quiz_html(B, l):
    u = D.UI[l]
    i18n = {
        "ru": dict(start="Начать (25 случайных вопросов)", topic="Тема", all="Все темы", timer="Таймер 45 минут", translation="Показывать перевод", next="Дальше", prev="Назад", finish="Завершить и проверить", of="из", result="Результат", score="Вы ответили верно на", pct="Это", pass_c="Выше проходного балла для гражданства (60%, 15 из 25).", pass_r="Достаточно для статуса долгосрочного резидента (50%, 13 из 25), но не для гражданства.", fail="Ниже проходного балла. Разберите ошибки и повторите.", again="Пройти ещё раз", review="Разбор ответов", correct="Верно", wrong="Неверно", yours="Ваш ответ", right="Правильный ответ", skipped="пропущено", time_up="Время вышло: 45 минут.", left="Осталось", loading="Загрузка вопросов…", error="Не удалось загрузить вопросы. Обновите страницу.", practice=u["practice"], answered="Отвечено", unanswered="Есть вопросы без ответа. Завершить?", src="Источники", questions="вопросов в банке", why="Пояснение"),
        "en": dict(start="Start (25 random questions)", topic="Topic", all="All topics", timer="45-minute timer", translation="Show translation", next="Next", prev="Back", finish="Finish and check", of="of", result="Result", score="You answered correctly", pct="That is", pass_c="Above the citizenship pass mark (60%, 15 of 25).", pass_r="Enough for long-term resident status (50%, 13 of 25) but not for citizenship.", fail="Below the pass mark. Study the mistakes and try again.", again="Try again", review="Review of answers", correct="Correct", wrong="Wrong", yours="Your answer", right="Correct answer", skipped="skipped", time_up="Time is up: 45 minutes.", left="Left", loading="Loading questions…", error="Could not load the questions. Reload the page.", practice=u["practice"], answered="Answered", unanswered="Some questions are unanswered. Finish?", src="Sources", questions="questions in the bank", why="Why"),
        "el": dict(start="Έναρξη (25 τυχαίες ερωτήσεις)", topic="Θέμα", all="Όλα τα θέματα", timer="Χρονόμετρο 45 λεπτών", translation="Εμφάνιση μετάφρασης", next="Επόμενη", prev="Πίσω", finish="Ολοκλήρωση και έλεγχος", of="από", result="Αποτέλεσμα", score="Απαντήσατε σωστά", pct="Δηλαδή", pass_c="Πάνω από τη βάση για πολιτογράφηση (60%, 15 στις 25).", pass_r="Αρκεί για επί μακρόν διαμένοντα (50%, 13 στις 25), όχι για πολιτογράφηση.", fail="Κάτω από τη βάση. Μελετήστε τα λάθη και ξαναδοκιμάστε.", again="Ξανά", review="Έλεγχος απαντήσεων", correct="Σωστό", wrong="Λάθος", yours="Η απάντησή σας", right="Σωστή απάντηση", skipped="παραλείφθηκε", time_up="Τέλος χρόνου: 45 λεπτά.", left="Απομένουν", loading="Φόρτωση ερωτήσεων…", error="Δεν φορτώθηκαν οι ερωτήσεις. Ανανεώστε τη σελίδα.", practice=u["practice"], answered="Απαντήθηκαν", unanswered="Υπάρχουν αναπάντητες ερωτήσεις. Ολοκλήρωση;", src="Πηγές", questions="ερωτήσεις στην τράπεζα", why="Εξήγηση"),
    }[l]
    i18n["lang"] = l
    i18n["tr_lang"] = l
    return (f'<div id="exam-quiz" class="quiz" data-src="{B.e(B.href(DATA_PATH) + "?v=" + VERSION)}" data-i18n="{B.e(json.dumps(i18n, ensure_ascii=False))}">'
            f'<p class="qload">{B.e(i18n["loading"])}</p><noscript><p>{B.e(u["noscript"])}</p></noscript></div>')


def render_section(B, l, sec):
    h = sec["h"]
    if h == "syllabus":
        return syllabus_html(B, l)
    if h == "bank":
        u = D.UI[l]
        hd = {"ru": "84 тренировочных вопроса с ответами", "en": "84 practice questions with answers", "el": "84 ερωτήσεις εξάσκησης με απαντήσεις"}[l]
        return (f'<h2 id="bank">{B.e(hd)}</h2><p class="note">{B.e(u["level_note"])}</p>' + bank_html(B, l))
    if h == "quiz":
        return quiz_html(B, l)
    if h == "faq":
        return faq_html(B, l)
    if h == "glossary":
        return glossary_html(B, l)
    out = [f"<h2>{B.e(h[l])}</h2>"]
    for p in sec.get("p", {}).get(l, []) if isinstance(sec.get("p"), dict) else []:
        out.append(f"<p>{md(B, p)}</p>")
    if "table" in sec:
        out.append(table_html(B, l, sec["table"]))
    if "ul" in sec:
        out.append("<ul>" + "".join(f"<li>{md(B, x)}</li>" for x in sec["ul"][l]) + "</ul>")
    if "facts" in sec:
        out.append("<ul class=\"facts\">" + "".join(f"<li>{md(B, f[{'ru': 0, 'en': 1, 'el': 2}[l]])}</li>" for f in sec["facts"]) + "</ul>")
    out.append(src_line(B, l, sec.get("src")))
    return "".join(out)


def page_keys(slug):
    """Source keys for the page-level list, in first-use order."""
    page = ALL[slug]
    keys = []
    for sec in page["sections"]:
        for k in sec.get("src", []) if isinstance(sec, dict) else []:
            if k not in keys:
                keys.append(k)
    if slug in D.TOPICS_PAGES or slug in ("question-bank", "quiz"):
        for q in questions():
            if slug in D.TOPIC_PAGE.values():
                topic = [t for t, s in D.TOPIC_PAGE.items() if s == slug][0]
                if q["t"] != topic:
                    continue
            for k in q["s"]:
                if k not in keys:
                    keys.append(k)
    return keys


def faq_ld(page, l):
    return {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": l,
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in page["faq"][l]]}


def event_ld(l):
    rows = [("2027-03-06", "2027-01-11", "2027-01-18"), ("2027-07-03", "2027-05-17", "2027-05-24"), ("2027-11-20", "2027-10-04", "2027-10-11")]
    name = {"ru": "Экзамен по основным элементам политической и социальной действительности Кипра", "en": "Cyprus exam on the basic elements of contemporary political and social reality", "el": "Εξέταση επαρκούς γνώσης βασικών στοιχείων της σύγχρονης πολιτικής και κοινωνικής πραγματικότητας της Κύπρου"}[l]
    out = []
    for d, a, b in rows:
        out.append({"@context": "https://schema.org", "@type": "Event", "name": f"{name} ({d})", "startDate": d,
                    "eventStatus": "https://schema.org/EventScheduled", "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
                    "location": {"@type": "Place", "name": "Cyprus", "address": {"@type": "PostalAddress", "addressCountry": "CY"}},
                    "organizer": {"@type": "GovernmentOrganization", "name": "Ministry of Education, Sport and Youth of Cyprus, Examination Service", "url": "https://www.moec.gov.cy/ypexams/"},
                    "description": f"Applications {a} to {b} through JCC Smart; fee EUR 20; 25 questions, 45 minutes, Greek.",
                    "inLanguage": "el",
                    "offers": {"@type": "Offer", "price": "20", "priceCurrency": "EUR", "url": "https://www.jccsmart.com/businesses/35000587/pay/7320", "validFrom": a, "validThrough": b, "availability": "https://schema.org/InStock"}})
    return out


def page(B, l, slug):
    P = ALL[slug]
    u = D.UI[l]
    title = P["title"][l]
    desc = P["desc"][l]
    h1 = P["h1"][l]
    path = section_path(l, slug)
    pathfn = lambda x, slug=slug: section_path(x, slug)
    kws = list(P["kw"][l]) + [B.SITE]
    home_name = B.UI[l]["crumb_home"]
    trail = [(home_name, f"/{l}/"), (D.MENU[l], section_path(l))]
    if slug:
        trail.append((dict(D.SUBNAV)[slug][l], path))
    ld = [{"@context": "https://schema.org", "@type": "Article", "@id": B.abs_(path) + "#article", "headline": title[:110], "description": desc,
           "inLanguage": l, "datePublished": ISO, "dateModified": ISO, "author": B.author_ld(l), "publisher": B.publisher_ld(),
           "mainEntityOfPage": B.abs_(path), "image": [B.abs_("/assets/og-default.jpg")], "keywords": ", ".join(P["kw"][l]),
           "about": {"@type": "Thing", "name": {"ru": "Экзамен на гражданство Кипра", "en": "Cyprus citizenship exam", "el": "Εξετάσεις πολιτογράφησης Κύπρου"}[l]}},
          B.breadcrumb_ld(trail), faq_ld(P, l)]
    if slug == "quiz":
        ld.append({"@context": "https://schema.org", "@type": "WebApplication", "name": h1, "url": B.abs_(path), "applicationCategory": "EducationalApplication",
                   "operatingSystem": "Any (web browser)", "inLanguage": l, "isAccessibleForFree": True, "description": desc,
                   "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"}, "publisher": {"@id": B.abs_("/") + "#org"}})
        ld.append({"@context": "https://schema.org", "@type": "Quiz", "name": h1, "description": desc, "inLanguage": l, "educationalUse": "Practice",
                   "learningResourceType": "Practice test", "educationalLevel": "Adult education", "isAccessibleForFree": True,
                   "assesses": [x[1] for x in D.SYLLABUS][:14], "audience": {"@type": "EducationalAudience", "educationalRole": "student"},
                   "publisher": {"@id": B.abs_("/") + "#org"}})
    elif slug:
        ld.append({"@context": "https://schema.org", "@type": "LearningResource", "name": h1, "description": desc, "inLanguage": l,
                   "learningResourceType": "Study guide", "educationalLevel": "B1" if slug == "greek-b1" else "Adult education", "isAccessibleForFree": True,
                   "teaches": [x[1] for x in D.SYLLABUS if x[2] == slug] or title, "audience": {"@type": "EducationalAudience", "educationalRole": "student"},
                   "publisher": {"@id": B.abs_("/") + "#org"}})
    else:
        ld.append({"@context": "https://schema.org", "@type": "ItemList", "name": D.MENU[l],
                   "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": B.abs_(section_path(l, s)), "name": n[l]} for i, (s, n) in enumerate(D.SUBNAV) if s]})
    if slug == "dates-fees-registration":
        ld += event_ld(l)
    extra = f'<link rel="stylesheet" href="{B.href(CSS_PATH)}?v={VERSION}">'
    h = B.head(l, f"{title} | {B.SITE}", desc, kws, path, pathfn, "/assets/og-default.jpg", typ="article", extra=extra, jsonld=ld, pub=ISO, mod=ISO, drive=False)
    h += B.header(l, pathfn, SECTION)
    crumb = (f'<nav class="crumb" aria-label="breadcrumb"><a href="{B.href(f"/{l}/")}">{B.e(home_name)}</a> › '
             + (f'<a href="{B.href(section_path(l))}">{B.e(D.MENU[l])}</a> › <span>{B.e(dict(D.SUBNAV)[slug][l])}</span>' if slug else f'<span>{B.e(D.MENU[l])}</span>') + '</nav>')
    sub = "".join(f'<a href="{B.href(section_path(l, s))}"{" aria-current=\"page\"" if s == slug else ""}>{B.e(n[l])}</a>' for s, n in D.SUBNAV)
    body = [crumb, f'<nav class="subnav" aria-label="{B.e(D.MENU[l])}">{sub}</nav>', f"<h1>{B.e(h1)}</h1>",
            f'<p class="leadin">{B.e(desc)}</p>',
            '<div class="intro">' + "".join(f"<p>{md(B, p)}</p>" for p in P["intro"][l]) + "</div>"]
    upd = "".join(f"<li>{md(B, x)}</li>" for x in P["update"][l])
    body.append(f'<aside class="updbox" aria-label="{B.e(u["update_box"])}"><h2>{B.e(u["update_box"])}: {B.e(B.fdate(D.VERIFIED, l))}</h2><ul>{upd}</ul></aside>')
    for sec in P["sections"]:
        body.append(render_section(B, l, sec))
    if slug in D.TOPICS_PAGES:
        topic = [t for t, s in D.TOPIC_PAGE.items() if s == slug][0]
        n_all = len([q for q in questions() if q["t"] == topic])
        hd = {"ru": f"Тренировочные вопросы по теме ({n_all})", "en": f"Practice questions on this topic ({n_all})", "el": f"Ερωτήσεις εξάσκησης για το θέμα ({n_all})"}[l]
        more = {"ru": "Все вопросы — в разделе", "en": "All questions are in", "el": "Όλες οι ερωτήσεις είναι στην ενότητα"}[l]
        body.append(f'<h2>{B.e(hd)}</h2><p class="note">{B.e(u["level_note"])}</p>' + bank_html(B, l, limit=5, topics=[topic])
                    + f'<p><a class="btn" href="{B.href(section_path(l, "quiz"))}">{B.e(u["quiz_go"])}</a> · {B.e(more)} <a href="{B.href(section_path(l, "question-bank"))}#bank-{topic}">{B.e(dict(D.SUBNAV)["question-bank"][l])}</a>.</p>')
    if slug == "":
        body.append(f'<p><a class="btn" href="{B.href(section_path(l, "quiz"))}">{B.e(u["quiz_go"])}</a></p>')
    # MyCyTax: the practical / legal side lives there, not here
    body.append(f'<aside class="mcx"><p><a href="{B.e(D.MYCYTAX_GUIDE[l])}" target="_blank" rel="noopener">{B.e(u["mycytax"])}</a>. <a href="{B.e(D.MYCYTAX_CALC[l])}" target="_blank" rel="noopener">{B.e({"ru": "Калькулятор стажа проживания", "en": "Residence-days calculator", "el": "Αριθμομηχανή ημερών διαμονής"}[l])}</a>.</p></aside>')
    keys = page_keys(slug)
    if keys:
        li = "".join(f'<li><a href="{B.e(D.SOURCES[k][1])}" target="_blank" rel="{B._ext_rel(D.SOURCES[k][1])}">{B.e(D.SOURCES[k][0])}</a></li>' for k in keys)
        body.append(f'<h2>{B.e(u["sources_h"])}</h2><ol class="srclist">{li}</ol>')
    body.append(f'<p class="note">{B.e(u["updated"])}: {B.e(B.fdate(D.VERIFIED, l))}. {B.e(u["level_note"])}</p>')
    h += f'<main id="main" class="wrap"><article class="adpage exam{" quizpage" if slug == "quiz" else ""}">' + "".join(body) + "</article>"
    if slug == "quiz":
        h += f'<script src="{B.href(JS_PATH)}?v={VERSION}" defer></script>'
    h += "</main>" + B.footer(l)
    return h


def sitemap_entries(B, entry):
    """entry(pathfn, lastmod, priority) from build.sitemap; one line per page and language."""
    out = []
    for s in SLUGS:
        prio = "0.9" if s in ("", "dates-fees-registration", "question-bank", "quiz") else "0.7"
        out.append(entry(lambda l, s=s: section_path(l, s), D.VERIFIED, prio))
    return "".join(out)


def write_all(B, w):
    """Write every page, the bank JSON, the quiz script and the stylesheet. Called from build.main()."""
    for l in LANGS:
        for s in SLUGS:
            w(section_path(l, s) + "index.html", page(B, l, s))
    w(DATA_PATH, bank_json())
    w(JS_PATH, QUIZ_JS)
    w(CSS_PATH, CSS)


CSS = r""".exam .updbox{background:#fff7ed;border:1px solid #f3c9a5;border-left:5px solid var(--acc);padding:10px 16px;margin:16px 0}
.exam .updbox h2{border:0;margin:0 0 6px;padding:0;font-size:17px}
.exam .updbox ul{margin:0;padding-left:20px}.exam .updbox li{margin:4px 0;line-height:1.45}
.exam .tw{overflow-x:auto;margin:10px 0 14px}.exam table{border-collapse:collapse;width:100%;font-size:15px}
.exam th,.exam td{border:1px solid var(--line);padding:7px 9px;text-align:left;vertical-align:top}.exam th{background:var(--soft)}
.exam .srcline{font-size:13px;color:var(--mut);margin:6px 0 14px}.exam .srcline a{color:var(--mut);text-decoration:underline}
.exam .facts li,.exam .intro p,.exam ul li{line-height:1.5;margin:6px 0}
.exam .note{font-size:14px;color:var(--mut)}.exam .btn{display:inline-block;background:var(--ink);color:#fff;padding:9px 16px;border-radius:6px;font-weight:700}
.exam .mcx{border:1px solid var(--line);background:var(--soft);padding:10px 14px;margin:20px 0}
.exam .syl li{margin:8px 0}.exam .tr{color:var(--mut);font-size:.92em}
.exam .qa{border:1px solid var(--line);padding:10px 14px;margin:10px 0;background:#fff}.exam .qa .q{margin:0 0 6px;font-weight:600}
.exam .opts{margin:4px 0 6px;padding-left:26px}.exam .opts li{margin:3px 0}.exam .qa details summary{cursor:pointer;font-weight:700;color:var(--acc)}
.exam .cnt{font-weight:400;color:var(--mut);font-size:.8em}.exam .faqi{border:1px solid var(--line);padding:8px 14px;margin:8px 0}.exam .faqi summary{cursor:pointer;font-weight:700}
.exam .srclist{font-size:14px;padding-left:22px}.exam .srclist li{margin:4px 0}
.quiz{margin:12px 0}.quiz .qbox{border:1px solid var(--line);padding:14px 16px;background:#fff;margin:10px 0}
.quiz .qtext{font-size:19px;font-weight:700;margin:0 0 4px}.quiz .qtr{color:var(--mut);margin:0 0 10px}
.quiz .opt{display:block;width:100%;text-align:left;border:1px solid var(--line);background:#fff;padding:10px 12px;margin:6px 0;border-radius:6px;font:inherit;cursor:pointer}
.quiz .opt:hover{border-color:var(--ink)}.quiz .opt[aria-pressed=true]{border-color:var(--ink);background:#eef2ff}
.quiz .opt small{display:block;color:var(--mut)}.quiz .bar{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:8px 0}
.quiz button.go{background:var(--ink);color:#fff;border:0;padding:10px 18px;border-radius:6px;font:inherit;font-weight:700;cursor:pointer}
.quiz button.sec{background:#fff;color:var(--ink);border:1px solid var(--ink)}.quiz select{font:inherit;padding:6px}
.quiz .timer{font-weight:700;margin-left:auto}.quiz .res{font-size:22px;font-weight:700}.quiz .good{color:#157347}.quiz .bad{color:#b02a37}
.quiz .rv{border-left:4px solid var(--line);padding:6px 12px;margin:10px 0}.quiz .rv.c{border-color:#157347}.quiz .rv.w{border-color:#b02a37}
.quiz .why{font-size:15px}.quiz .prog{height:6px;background:var(--line);border-radius:3px;overflow:hidden}.quiz .prog i{display:block;height:6px;background:var(--acc)}
"""

QUIZ_JS = r"""(function(){
'use strict';
var root=document.getElementById('exam-quiz'); if(!root) return;
var I=JSON.parse(root.getAttribute('data-i18n')||'{}'), L=I.lang||'en', DATA=null, S=null, timerId=null;
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function shuffle(a){a=a.slice();for(var i=a.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1));var t=a[i];a[i]=a[j];a[j]=t;}return a;}
function fmt(sec){var m=Math.floor(sec/60),s=sec%60;return (m<10?'0':'')+m+':'+(s<10?'0':'')+s;}
function stop(){if(timerId){clearInterval(timerId);timerId=null;}}
function menu(){
  stop();
  var topics=DATA.topics, opts='<option value="all">'+esc(I.all)+'</option>';
  Object.keys(topics).forEach(function(k){opts+='<option value="'+k+'">'+esc(topics[k][L])+'</option>';});
  root.innerHTML='<p class="note">'+esc(I.practice)+' · '+DATA.questions.length+' '+esc(I.questions)+'</p>'+
   '<div class="bar"><label>'+esc(I.topic)+': <select id="eq-topic">'+opts+'</select></label>'+
   '<label><input type="checkbox" id="eq-timer"> '+esc(I.timer)+'</label>'+
   (L==='el'?'':'<label><input type="checkbox" id="eq-tr" checked> '+esc(I.translation)+'</label>')+'</div>'+
   '<p><button class="go" id="eq-start">'+esc(I.start)+'</button></p>';
  var m=location.search.match(/[?&]topic=([a-z]+)/); if(m&&topics[m[1]]) document.getElementById('eq-topic').value=m[1];
  document.getElementById('eq-start').onclick=function(){
    var topic=document.getElementById('eq-topic').value, pool=DATA.questions.filter(function(q){return topic==='all'||q.t===topic;});
    var n=Math.min(DATA.count,pool.length), picked=shuffle(pool).slice(0,n);
    S={qs:picked.map(function(q){var order=shuffle(q.o.map(function(_,i){return i;}));return {q:q,order:order,pick:null};}),i:0,
       timer:document.getElementById('eq-timer').checked, tr:(L!=='el'&&document.getElementById('eq-tr').checked), left:DATA.minutes*60};
    if(S.timer){timerId=setInterval(function(){S.left--;var t=document.getElementById('eq-time');if(t)t.textContent=I.left+' '+fmt(Math.max(S.left,0));if(S.left<=0){stop();finish(true);}},1000);}
    show();
  };
}
function show(){
  var it=S.qs[S.i], q=it.q, h='';
  h+='<div class="prog"><i style="width:'+Math.round((S.i)/S.qs.length*100)+'%"></i></div>';
  h+='<div class="bar"><b>'+(S.i+1)+' '+esc(I.of)+' '+S.qs.length+'</b>'+(S.timer?'<span class="timer" id="eq-time">'+esc(I.left)+' '+fmt(Math.max(S.left,0))+'</span>':'')+'</div>';
  h+='<div class="qbox"><p class="qtext" lang="el">'+esc(q.q.el)+'</p>'+(S.tr?'<p class="qtr">'+esc(q.q[L])+'</p>':'');
  it.order.forEach(function(oi,pos){var o=q.o[oi];h+='<button type="button" class="opt" data-pos="'+pos+'" aria-pressed="'+(it.pick===pos)+'"><span lang="el">'+String.fromCharCode(65+pos)+'. '+esc(o.el)+'</span>'+(S.tr?'<small>'+esc(o[L])+'</small>':'')+'</button>';});
  h+='</div><div class="bar">'+(S.i>0?'<button class="go sec" id="eq-prev">'+esc(I.prev)+'</button>':'')+
     (S.i<S.qs.length-1?'<button class="go" id="eq-next">'+esc(I.next)+'</button>':'<button class="go" id="eq-fin">'+esc(I.finish)+'</button>')+'</div>';
  root.innerHTML=h;
  Array.prototype.forEach.call(root.querySelectorAll('.opt'),function(b){b.onclick=function(){it.pick=+b.getAttribute('data-pos');show();};});
  var n=document.getElementById('eq-next'),p=document.getElementById('eq-prev'),f=document.getElementById('eq-fin');
  if(n)n.onclick=function(){S.i++;show();}; if(p)p.onclick=function(){S.i--;show();};
  if(f)f.onclick=function(){var un=S.qs.filter(function(x){return x.pick===null;}).length; if(un&&!confirm(I.unanswered))return; finish(false);};
}
function finish(timeUp){
  stop();
  var ok=0; S.qs.forEach(function(x){if(x.pick!==null&&x.order[x.pick]===x.q.a)ok++;});
  var n=S.qs.length, pct=Math.round(ok/n*100), full=(n===DATA.count);
  var verdict=!full?'':(ok>=DATA.pass_citizenship?'<span class="good">'+esc(I.pass_c)+'</span>':ok>=DATA.pass_residence?'<span class="good">'+esc(I.pass_r)+'</span>':'<span class="bad">'+esc(I.fail)+'</span>');
  var h='<h2>'+esc(I.result)+'</h2>'+(timeUp?'<p class="bad">'+esc(I.time_up)+'</p>':'')+'<p class="res">'+esc(I.score)+' '+ok+' '+esc(I.of)+' '+n+' ('+pct+'%)</p><p>'+verdict+'</p>'+
    '<p><button class="go" id="eq-again">'+esc(I.again)+'</button></p><h2>'+esc(I.review)+'</h2>';
  S.qs.forEach(function(x,idx){
    var q=x.q, right=q.o[q.a], good=(x.pick!==null&&x.order[x.pick]===q.a), mine=x.pick===null?null:q.o[x.order[x.pick]];
    var src=q.s.map(function(k){var s=DATA.sources[k];return s?'<a href="'+esc(s[1])+'" target="_blank" rel="noopener">'+esc(s[0])+'</a>':'';}).join('; ');
    h+='<div class="rv '+(good?'c':'w')+'"><p><b>'+(idx+1)+'. </b><span lang="el">'+esc(q.q.el)+'</span>'+(L==='el'?'':'<br><span class="qtr">'+esc(q.q[L])+'</span>')+'</p>'+
      '<p>'+(good?'<span class="good">'+esc(I.correct)+'</span>':'<span class="bad">'+esc(I.wrong)+'</span>')+' · '+esc(I.yours)+': '+(mine?esc(mine.el)+(L==='el'?'':' ('+esc(mine[L])+')'):esc(I.skipped))+'</p>'+
      (good?'':'<p>'+esc(I.right)+': <b>'+esc(right.el)+'</b>'+(L==='el'?'':' ('+esc(right[L])+')')+'</p>')+
      '<p class="why"><b>'+esc(I.why)+':</b> '+esc(q.x[L])+'</p><p class="srcline">'+src+'</p></div>';
  });
  root.innerHTML=h; document.getElementById('eq-again').onclick=menu; root.scrollIntoView({behavior:'smooth',block:'start'});
}
fetch(root.getAttribute('data-src')).then(function(r){if(!r.ok)throw 0;return r.json();}).then(function(d){DATA=d;menu();}).catch(function(){root.innerHTML='<p class="bad">'+esc(I.error)+'</p>';});
})();
"""
