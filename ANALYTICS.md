# Analytics and social links

## Excluding visits from Google Analytics

Google Analytics is not loaded for known crawlers and link-preview bots, automated browsers, local previews, or browsers marked as internal. Pages that are prerendered load analytics only when the visitor opens them. People reading the site inside the Facebook or Instagram app are still counted.

## Owner visits

- Open https://cynews24.net/en/?cynews_internal=1 once in each browser you use to exclude that browser.
- Open https://cynews24.net/en/?cynews_internal=0 to count that browser again.
- Opening the site's `/admin/` page also marks that browser as internal.

## Social links

Facebook and Telegram workflows tag all CyNews 24 links they send with `utm_source=facebook` or `utm_source=telegram`, and `utm_medium=social`. Threads posts are published by the owner; generate a tagged link with:

```bash
python3 source/social_utm.py threads /en/cyprus-weather/
```

If a visitor arrives without UTM tags and the browser sends a Facebook, Telegram or Threads referrer, analytics records that visit as social traffic from the corresponding network.
