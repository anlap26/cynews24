# -*- coding: utf-8 -*-
"""Cyprus tours and activities on Klook, tracked through Travelpayouts (CyNews24)."""
import html
from urllib.parse import quote, urlencode

def _search(query):
    return "https://www.klook.com/en-US/search/result/?" + urlencode({"q": query})

TARGETS = {
    "paphos": "https://www.klook.com/en-US/activity/169523-sightseeing-in-paphos-and-the-western-coast-of-cyprus/",
    "troodos": "https://www.klook.com/en-US/activity/148147-beauty-nature-and-charm-of-troodos-mountains-day-tour-from-paphos/",
    "limassol": _search("Limassol Cyprus"),
    "ayia_napa": _search("Ayia Napa Cyprus"),
    "boat": _search("Cyprus boat trip"),
    "cyprus": _search("Cyprus"),
}

LABELS = {
    "en": {
        "limassol": "Search Limassol tours and activities on Klook",
        "paphos": "Sightseeing tour of Paphos and the west coast of Cyprus",
        "ayia_napa": "Search Ayia Napa tours and activities on Klook",
        "troodos": "Troodos Mountains day tour from Paphos",
        "boat": "Search Cyprus boat trips on Klook",
        "cyprus": "Search all Cyprus activities on Klook",
    },
    "ru": {
        "limassol": "Найти на Klook экскурсии и развлечения в Лимасоле",
        "paphos": "Экскурсия по Пафосу и западному побережью Кипра",
        "ayia_napa": "Найти на Klook экскурсии и развлечения в Айя-Напе",
        "troodos": "Однодневная экскурсия в горы Троодос из Пафоса",
        "boat": "Найти на Klook морские прогулки на Кипре",
        "cyprus": "Найти на Klook все развлечения на Кипре",
    },
    "el": {
        "limassol": "Αναζήτηση εκδρομών και δραστηριοτήτων στη Λεμεσό στο Klook",
        "paphos": "Περιήγηση στην Πάφο και τη δυτική ακτή της Κύπρου",
        "ayia_napa": "Αναζήτηση εκδρομών και δραστηριοτήτων στην Αγία Νάπα στο Klook",
        "troodos": "Ημερήσια εκδρομή στο Τρόοδος από την Πάφο",
        "boat": "Αναζήτηση κρουαζιερών στην Κύπρο στο Klook",
        "cyprus": "Αναζήτηση όλων των δραστηριοτήτων στην Κύπρο στο Klook",
    },
}

TEXT = {
    "en": ("Tours and activities in Cyprus on Klook", "These are affiliate links: we may earn a commission at no extra cost to you."),
    "ru": ("Экскурсии и развлечения на Кипре на Klook", "Это партнёрские ссылки: мы можем получить комиссию без доплаты для вас."),
    "el": ("Εκδρομές και δραστηριότητες στην Κύπρο στο Klook", "Αυτοί είναι σύνδεσμοι συνεργατών: ενδέχεται να λάβουμε προμήθεια χωρίς επιπλέον χρέωση για εσάς."),
}

ALL = ("limassol", "paphos", "ayia_napa", "troodos", "boat", "cyprus")
PAGES = {
    "cyprus-new-year-2027-events-29-december-3-january": ALL,
    "best-things-to-do-cyprus-2026": ALL,
    "beaches-in-cyprus": ("boat", "ayia_napa", "paphos", "limassol"),
    "where-to-stay-in-cyprus": ALL,
    "cyprus-weather-by-month": ALL,
    "flights-to-cyprus": ALL,
    "cyprus-christmas-villages-1-3-january-2027": ("troodos", "limassol", "paphos", "cyprus"),
    "weekend-events-25-27-december": ALL,
}

# Permanent hubs.
HUBS = ("_travel", "_events")
PAGES.update({hub: ALL for hub in HUBS})

def link(key):
    return ("https://tp.media/r?campaign_id=137&marker=808586&p=4110&trs=603740&u="
            + quote(TARGETS[key], safe=""))

def render(lang, slug):
    keys = PAGES.get(slug)
    if not keys or lang not in TEXT:
        return ""
    title, disclosure = TEXT[lang]
    e = html.escape
    items = "".join(
        '<li><a href="' + e(link(k)) + '" target="_blank" rel="sponsored nofollow">'
        + e(LABELS[lang][k]) + '</a></li>' for k in keys)
    return ('<section class="klook-tours" aria-label="' + e(title) + '"><h2>' + e(title)
            + '</h2><ul>' + items + '</ul><p class="fine">' + e(disclosure) + '</p></section>')
