# google-data scripts

Python 3.9+, standard library only. Run from the skill folder; every script has `--help`. JSON goes to stdout (or `--out FILE.json`); `--out FILE.csv` writes the flat rows. `--save` writes `snapshots/google/YYYY-MM-DD-<source>.json` in the active client's folder (same day = overwritten). Exit code 2 with a one-line message on a credentials, input or API error. Credentials: [setup.md](setup.md#how-the-scripts-find-credentials). 429 and 5xx answers are retried three times with backoff (1, 2, 4 s); quotas: [rate-limits-quotas.md](rate-limits-quotas.md).

`gapi.py` is the shared helper for the four scripts (retry, quota project, dates, snapshots); it isn't run directly. `omlib.py` is a generated copy: don't edit it.

## pagespeed.py: PageSpeed Insights v5

```bash
python3 scripts/pagespeed.py https://example.com/ https://example.com/pricing --strategy both --save
python3 scripts/pagespeed.py https://example.com/ --strategy mobile --category seo --out pagespeed.csv
```

- Per URL and strategy: `lab` (performance score 0–100, LCP, CLS, TBT, FCP, Speed Index; label it lab data), `field.url` and `field.origin` (CrUX p75 LCP, INP, CLS, FCP, TTFB with category; `{"available": false}` when there's none), `cwv` (pass/fail at p75: LCP ≤ 2,500 ms, INP ≤ 200 ms, CLS ≤ 0.1; URL level first, else origin), `opportunities` (top `--top` audits by estimated savings in ms, plus bytes).
- PSI sends field CLS × 100; the script divides by 100. When PSI falls back to origin data for a URL, `field.url` says so.
- Lighthouse 13 replaced most opportunity audits with insight audits (`render-blocking-insight`, `image-delivery-insight`…); both kinds are read.
- No `GOOGLE_API_KEY`: works at a low shared quota; a 429 says to add a key.

## crux.py: CrUX API and CrUX History API

```bash
python3 scripts/crux.py https://example.com                     # origin, PHONE
python3 scripts/crux.py https://example.com/pricing --form-factor ALL
python3 scripts/crux.py https://example.com --history --periods 25 --trend-periods 8 --save
```

- Target with no path = origin; with a path = URL (`--scope` overrides). `--form-factor PHONE|DESKTOP|TABLET|ALL`.
- `current`: p75 per metric (CLS converted from its string), rating, good / needs-improvement / poor shares, collection period. `cwv`: pass/fail.
- `--history`: weekly p75 series (28-day windows ending on Sundays; `null` = ineligible week) and a trend per metric: mean of the recent half of the last `--trend-periods` periods vs the earlier half; within 5% = flat; lower is better. Windows overlap, so don't read week-to-week moves.
- 404 = not enough Chrome traffic: `"data": false` with a plain message, exit 0. Needs `GOOGLE_API_KEY`.

## gsc.py: Search Console

```bash
python3 scripts/gsc.py sites
python3 scripts/gsc.py query --site sc-domain:example.com --dimensions query,page --filter country=ind --row-limit 5000
python3 scripts/gsc.py query --site sc-domain:example.com --dimensions page --compare previous --out pages.csv
python3 scripts/gsc.py quick-wins --site sc-domain:example.com --min-impressions 200 --save
python3 scripts/gsc.py inspect https://example.com/a https://example.com/b --site sc-domain:example.com
```

- `--site` defaults to `google.search_console.property` in `connectors.json`. Dates default to the 28 days ending 3 days ago (`--start/--end` or `--days`).
- `--filter DIM OP VALUE`, repeatable (ANDed): `~` contains, `!~` not contains, `=` equals, `!=` not equals, `=~` regex (RE2), `!=~` not regex. Country is ISO alpha-3 (`ind`), device `MOBILE`/`DESKTOP`/`TABLET`.
- `query`: `totals` come from a request without dimensions (the only correct site total), `rows` have clicks, impressions, `ctr` (0–1) and position. `--row-limit` is the total wanted; pages of 25,000 via `startRow`. `--compare previous|year` adds the earlier period, `totals_delta` and per-row `*_delta` (position delta below 0 = better). `--type` web, image, video, news, discover, googleNews. Notes flag the 2025-05-13 to 2026-04-27 impressions logging error.
- `quick-wins`: query+page rows at position 4–20, impressions ≥ `--min-impressions` (100), CTR below the expected CTR for the position, sorted by `extra_clicks_if_expected`. The expected-CTR curve (28% at 1, 6% at 5, 2% at 10, 0.5% at 20) is a **rough assumption** from public click-curve studies, not Google data: use it to rank work, never as a benchmark in a report.
- `inspect`: verdict, coverage state, robots/indexing/fetch state, last crawl, crawled as, Google vs declared canonical (`canonical_mismatch`), sitemaps, referring URLs, rich result types and issues, mobile usability only if Google still returns it (deprecated). Quota: 2,000 a day per property.

## ga4.py: GA4 Data API

```bash
python3 scripts/ga4.py organic --property 123456789 --save
python3 scripts/ga4.py channels --property 123456789 --start 2026-11-01 --end 2026-11-30
python3 scripts/ga4.py landing-pages --property 123456789 --channel "Organic Search" --country India --out lp.csv
python3 scripts/ga4.py key-events --property 123456789
python3 scripts/ga4.py custom --property 123456789 --dimensions deviceCategory --metrics sessions,keyEvents
```

- `--property` defaults to `google.ga4.property_id` in `connectors.json`. Dates default to the 28 days ending yesterday; `28daysAgo`, `yesterday` and `today` also work.
- Presets: `organic` (landing pages, Organic Search only: sessions, engagedSessions, engagementRate, keyEvents, totalUsers), `channels` (by `sessionDefaultChannelGroup`), `landing-pages`, `key-events` (by `eventName`, `isKeyEvent = true`). `conversions` is refused: it's `keyEvents` now.
- Output: `totals`, `rows`, `row_count`, token `quota` used and left, and notes for sampling, thresholding and the "(other)" row.
