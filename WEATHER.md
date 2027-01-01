# Permanent Cyprus weather page

Pages: https://cynews24.net/en/cyprus-weather/, https://cynews24.net/ru/cyprus-weather/, https://cynews24.net/el/cyprus-weather/

## Daily morning routine

1. Pull the latest `main`.
2. Edit only `source/content/weather/today.json`. Set `date` to today's date in Cyprus (YYYY-MM-DD). Set `source_url` to the official https source. Replace `summary`, `details`, `warnings` and `outlook` in all three languages: `en`, `ru` and `el`. Use plain text. Keep every key; `summary` is required, and the other three may be empty strings. Do not create a new article in `source/content/articles/`.
3. Check the file: `python3 source/weather_post.py --check`
4. Commit and push to `main`:

```bash
git add source/content/weather/today.json
git commit -m "Weather: daily forecast YYYY-MM-DD"
git push origin HEAD:main
```

Use the actual date in the commit message. **Do not add `[skip-social]`** to the morning forecast commit. Push early in the morning (about 06:15–07:00 Cyprus time), and no later than before 12:00.

## What triggers the social post

- The push to `main` starts **Build site**. After a successful build, **Post daily weather** waits until the updated permanent page is live.
- It then sends one post to the Facebook Page (English) and one to each Telegram channel, `@cynews24` (Russian) and `@cynews24en` (English), linking to the permanent page with UTM tags.
- Posting happens only when the file's `date` is today in Cyprus and it is before 12:00 Cyprus time. Each channel gets at most one post per date. The workflow records this in `source/content/weather-posted.json`; do not edit that file.
- Morning retry runs at 08:17–10:17 Cyprus winter time (09:17–11:17 in summer) retry any channel that failed. Do not post manually.
- For a correction, edit the same file and add `[skip-social]` to the commit message. A correction never sends a second post on a date already posted.
- Threads is still posted manually by the owner. For Threads use `https://cynews24.net/en/cyprus-weather/?utm_source=threads&utm_medium=social`.

## Archive

Old daily weather articles remain online with `noindex,follow` and a prominent link to the permanent page. They are excluded from both sitemaps.

## Monthly weather archive

Pages: `/<en|ru|el>/cyprus-weather/<year>/<english-month>/`, for example https://cynews24.net/en/cyprus-weather/2026/december/. The archive starts in December 2026. Data are stored in `source/content/weather-archive/YYYY-MM.json`.

- Data come from Open-Meteo's Historical Weather API using ERA5-Seamless (Copernicus ERA5 and ERA5-Land). If reanalysis is not yet available, the latest days come from the Forecast API's `past_days` and are marked with an asterisk. Later runs replace them with reanalysis data. Days with no data remain pending.
- Only completed days in Cyprus time are stored.
- The workflow **Update weather archive** (`.github/workflows/weather-archive.yml`) runs daily at 01:35 UTC (03:35 Cyprus winter time, 04:35 summer time), with a retry at 13:35 UTC. It fills missing days, finishes the previous month and creates the current month. It builds the site itself, commits with `[skip-social]` and requests a GitHub Pages build. It does not send social posts or change the morning forecast or **Post daily weather**.
- The permanent weather page lists every month under "Archive by month", and each old daily forecast links to its month.

Manual commands from the repository root:

```bash
python3 source/weather_archive.py --update
python3 source/weather_archive.py --check
```
