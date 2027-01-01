# -*- coding: utf-8 -*-
"""Monthly archive of past Cyprus weather. See WEATHER.md.

The site build only reads saved JSON; the daily workflow calls --update to fetch data.
"""
import argparse
import calendar
import copy
import datetime
import glob
import json
import math
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

import weather_page

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA_DIR = os.path.join(HERE, "content", "weather-archive")
TZ = ZoneInfo("Asia/Nicosia")
START = "2026-12"
ARCHIVE_API = "https://archive-api.open-meteo.com/v1/archive"
FORECAST_API = "https://api.open-meteo.com/v1/forecast"
CITIES = [
    ("limassol", 34.7071, 33.0226),
    ("nicosia", 35.1856, 33.3823),
    ("larnaca", 34.9229, 33.6232),
    ("paphos", 34.7754, 32.4245),
]
FIELDS = [
    ("tmax", "temperature_2m_max", "°C"),
    ("tmin", "temperature_2m_min", "°C"),
    ("precip", "precipitation_sum", "mm"),
    ("wind", "wind_speed_10m_max", "km/h"),
]
# Department of Meteorology, area-average rainfall 1961-1990 for the area under
# government control, printed in its monthly rainfall bulletin.
NORMAL_URL = ("https://dom.org.cy/CLIMATOLOGY/English/Final%20Precipitation%20Data/"
              "2025/November/Monthly%20Area%20Average%20Precipitation_Cyprus_ENG_2025_26.pdf")
NORMAL_RAIN = [102.4, 81.6, 61.9, 29.9, 19.6, 6.0, 2.6, 2.9, 4.5, 32.7, 53.3, 105.6]
RAIN_MM = 1.0


def today_cyprus():
    return datetime.datetime.now(TZ).date()


def parse_month(key):
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", key or ""):
        raise ValueError(f"invalid archive month: {key}")
    y, m = map(int, key.split("-"))
    return y, m


def month_days(key):
    y, m = parse_month(key)
    return [datetime.date(y, m, d).isoformat() for d in range(1, calendar.monthrange(y, m)[1] + 1)]


def shift_month(key, delta):
    y, m = parse_month(key)
    n = y * 12 + m - 1 + delta
    return f"{n // 12:04d}-{n % 12 + 1:02d}"


def path(l, key):
    y, m = parse_month(key)
    return f"/{l}/{weather_page.SLUG}/{y}/{weather_page.MONTHS[m-1]}/"


def numeric(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def load_all(directory=None):
    directory = directory or DATA_DIR
    out = {}
    for p in sorted(glob.glob(os.path.join(directory, "*.json"))):
        d = weather_page.read_json(p)
        key = os.path.basename(p)[:-5]
        days = set(month_days(key))
        if d.get("month") != key or not isinstance(d.get("days"), dict):
            raise ValueError(f"invalid weather archive: {p}")
        for day, cities in d["days"].items():
            if day not in days:
                raise ValueError(f"{p}: {day} is outside {key}")
            for city, v in cities.items():
                if city not in {c[0] for c in CITIES}:
                    raise ValueError(f"{p}: unknown city {city}")
                if v.get("source") not in ("archive", "recent") or not all(numeric(v.get(f[0])) for f in FIELDS):
                    raise ValueError(f"{p}: invalid values for {day} {city}")
        out[key] = d
    return out


def get_json(endpoint, extra):
    q = {
        "latitude": ",".join(str(c[1]) for c in CITIES),
        "longitude": ",".join(str(c[2]) for c in CITIES),
        "daily": ",".join(f[1] for f in FIELDS),
        "timezone": "Asia/Nicosia",
        "temperature_unit": "celsius",
        "wind_speed_unit": "kmh",
        "precipitation_unit": "mm",
    }
    q.update(extra)
    url = endpoint + "?" + urllib.parse.urlencode(q)
    last = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "CyNews24-weather-archive/1.0 (https://cynews24.net)"})
            with urllib.request.urlopen(req, timeout=45) as r:
                return json.load(r)
        except Exception as exc:
            last = exc
            if attempt < 2:
                time.sleep(2 * (attempt + 1))
    raise last


def rows(payload, source):
    if isinstance(payload, dict):
        payload = [payload]
    if not isinstance(payload, list) or len(payload) != len(CITIES):
        raise ValueError("Open-Meteo returned an unexpected number of locations")
    out = {}
    for city, loc in zip(CITIES, payload):
        daily = loc.get("daily") or {}
        units = loc.get("daily_units") or {}
        for _, api, unit in FIELDS:
            if units.get(api) != unit:
                raise ValueError(f"Open-Meteo unit mismatch for {api}: {units.get(api)}")
            if len(daily.get(api) or []) != len(daily.get("time") or []):
                raise ValueError(f"Open-Meteo length mismatch for {api}")
        for i, day in enumerate(daily.get("time") or []):
            vals = {name: daily[api][i] for name, api, _ in FIELDS}
            if all(numeric(v) for v in vals.values()):
                out.setdefault(day, {})[city[0]] = dict(vals, source=source)
    return out


def record(months, day, city):
    return months.get(day[:7], {}).get("days", {}).get(day, {}).get(city)


def update(today=None, directory=None, fetch=get_json, log=print):
    """Fill completed Cyprus days and create every month up to the current one."""
    directory = directory or DATA_DIR
    today = today or today_cyprus()
    if isinstance(today, str):
        today = datetime.date.fromisoformat(today)
    yesterday = today - datetime.timedelta(days=1)
    current = today.isoformat()[:7]
    months = load_all(directory)
    before = copy.deepcopy(months)

    key = START
    while key <= current:
        months.setdefault(key, {"month": key, "created": today.isoformat(),
                                "updated": today.isoformat(), "days": {}})
        key = shift_month(key, 1)

    needed = []
    for key in sorted(months):
        for day in month_days(key):
            if START <= key and day <= yesterday.isoformat():
                for city, _, _ in CITIES:
                    v = record(months, day, city)
                    if not v or v["source"] != "archive":
                        needed.append((day, city))
                        break

    errors = []
    historical = {}
    recent = {}
    if needed:
        first = needed[0][0]
        last = yesterday.isoformat()
        try:
            historical = rows(fetch(ARCHIVE_API, {
                "start_date": first, "end_date": last, "models": "era5_seamless"
            }), "archive")
        except Exception as exc:
            errors.append(f"historical API: {exc}")

        def apply(data, source):
            for key in months:
                for day in month_days(key):
                    if day > last or day not in data:
                        continue
                    for city, v in data[day].items():
                        old = record(months, day, city)
                        if old and (old["source"] == "archive" or source == "recent"):
                            continue
                        months[key]["days"].setdefault(day, {})[city] = v

        apply(historical, "archive")
        missing = [
            day for key in sorted(months) for day in month_days(key)
            if START <= key and day <= last
            and any(not record(months, day, c[0]) for c in CITIES)
        ]
        # The forecast API supports at most 92 past days.
        recent_missing = [d for d in missing if (today - datetime.date.fromisoformat(d)).days <= 92]
        if recent_missing:
            span = (today - datetime.date.fromisoformat(recent_missing[0])).days
            try:
                recent = rows(fetch(FORECAST_API, {
                    "past_days": str(max(1, span)), "forecast_days": "1"
                }), "recent")
                # Only fill days that were missing; never use today's or future values.
                recent = {d: v for d, v in recent.items() if d < today.isoformat()}
                apply(recent, "recent")
            except Exception as exc:
                errors.append(f"recent API: {exc}")

    changed = []
    os.makedirs(directory, exist_ok=True)
    for key in sorted(months):
        d = months[key]
        if key in before and d["days"] == before[key]["days"]:
            continue
        d["days"] = {
            day: {c[0]: d["days"][day][c[0]] for c in CITIES if c[0] in d["days"][day]}
            for day in sorted(d["days"])
        }
        d["updated"] = today.isoformat()
        p = os.path.join(directory, f"{key}.json")
        tmp = p + ".tmp"
        with open(tmp, "w", encoding="utf8") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
            f.write("\n")
        os.replace(tmp, p)
        changed.append(key)

    for e in errors:
        log("WARNING:", e)
    log("Weather archive changed:", ", ".join(changed) if changed else "nothing")
    return {"changed": changed, "errors": errors}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--update", action="store_true", help="fetch completed days and create monthly files")
    ap.add_argument("--check", action="store_true", help="validate saved archive files")
    args = ap.parse_args()
    if args.update:
        result = update()
        # Keep a newly created month even if fetching failed, but report a complete outage.
        if len(result["errors"]) >= 2:
            return 2 if not result["changed"] else 0
        return 0
    months = load_all()
    print("Weather archive valid:", ", ".join(months) or "empty")
    return 0


if __name__ == "__main__":
    sys.exit(main())
