# ARY PLUS — reverse findings (APK + Web)

Research dump for **ARY PLUS** (`com.release.arylive` / [aryplus.tv](https://aryplus.tv/)).

| Field | Value |
|-------|-------|
| App | ARY PLUS (ex ARY ZAP) |
| Package | `com.release.arylive` |
| APK version probed | **3.8.2** (`versionCode` 182) |
| Web | https://aryplus.tv/ |
| API | https://be.aryplus.tv |
| Date | 2026-12-01 |

> **Note:** Stream URLs / tokens can expire or change. Web `x-api-key` is embedded in the public site JS bundle (not a server secret).

---

## What this app is

Official ARY OTT client — **not** a CRICFy-style IPTV aggregator.

- **Live TV** + **live events**
- **VOD** dramas / series / movies / telefilms
- **Shorts (Snips)**
- **Shows** (Tamasha, Jeeto Pakistan, etc.)
- Player: AndroidX **Media3 / ExoPlayer** (app) · Radiant Media Player + HLS.js (web)
- Some titles use **Widevine / FairPlay** DRM; the live channels listed below were `drmEnabled: false` when dumped

---

## Live streams (working when dumped)

API: `GET https://be.aryplus.tv/api/series/byCatID/LIVE%20STREAMING/PK`  
Header: `x-api-key: ak_37515186786306625012043079404171`

| # | Title | Type | Web page | HLS (`seiresCDN`) | Probe |
|---|-------|------|----------|-------------------|-------|
| 1 | ARY Digital - Live Stream | live | [open](https://aryplus.tv/live/6613c6e55dc7c44b470f024a) | `https://arydigitalm.aryzap.com/v1/0183ea2408f90b8ed5941a38bc72/018ad63a21f809831f17036fbae4/main.m3u8` | 200 OK |
| 2 | ARY News - Live Stream | live | [open](https://aryplus.tv/live/6613c6aa6777654b16d4e9e1) | `https://arynewsm.aryzap.com/v1/0183ea205add0b8ed5941a38bc6f/018ad63928611ea50695040da296/main.m3u8` | 200 OK |
| 3 | ARY QTV - Live Stream | live | [open](https://aryplus.tv/live/6613cb944753ce45bad667a7) | `https://aryqtvm.aryzap.com/v1/0183ea2a0eec0b8ed5941a38bc76/0183ea2a4e470b8ed5aa4d793457/main.m3u8` | 200 OK |
| 4 | ARY Musik - Live Stream | live | [open](https://aryplus.tv/live/6613cbc54753ce45bad667a9) | `https://arymusikm.aryzap.com/v1/01847ac7a4930b8ed5aa6ed04aba/01847ac8f5f70b8ed5aa6ed04abd/main.m3u8` | 200 OK |
| 5 | ARY Zindagi - Live Stream | live | [open](https://aryplus.tv/live/6613cb5a4753ce45bad667a5) | `https://aryzindagim.aryzap.com/v1/01847acaa0f70b8ed5aa6ed04abe/01847acacfc30b8ed5aa6ed04ac1/main.m3u8` | 200 OK |
| 6 | South Africa vs Bangladesh - ODI Series 2026 | live-event | [open](https://aryplus.tv/live/6b0d9801a3f1093abecc16e6) | `https://fifam.aryzap.com/v1/0183ea164f0a0b8ed5941a38bc67/018ad63817721ea5578a0267bac7/main.m3u8` | 200 OK |

CDN host pattern: `https://<channel>m.aryzap.com/v1/<token>/<token>/main.m3u8`

---

## Series / VOD (home feed)

- Home API: `GET https://be.aryplus.tv/api/v2/homev2/v2/669f5e353fe1bf91a6a4e273/PK`
- **37** home rows, **~218** unique titles in dump
- Full list: [`web/WEB_SERIES_FROM_HOME.md`](web/WEB_SERIES_FROM_HOME.md)
- Raw home JSON: [`raw/WEB_HOME.json`](raw/WEB_HOME.json)

### Home categories (rows)

Slider · LATEST ON ARY PLUS · LIVE EVENT · ARY PLUS EXCLUSIVE · Continue Watching · Recommended For You · TOP 10 PICKS · DRAMAS · PAKISTAN INFLUENCER AWARDS · MOST POPULAR IN YOUR REGION · **LIVE STREAMING** · MOVIES · TAMASHA · TELEFILMS · PODCASTS · BINGEWORTHY · ROMANCE · EVERGREEN · HORROR · COMEDY · WOMEN EMPOWERMENT · CRIME · THRILLER · WATCH WITH YOUR FAMILY · SUSPENSE · SOCIAL · JUST FOR LAUGHS · GEMS · FEELING LOW · TRAGEDY · DANISH'S ERA · SABA-MANIA · HUMAYUN SAEED SPECIAL · SPORTS · OST · RELIGIOUS · Casts

### Sample series links

| Title | Type | Link |
|-------|------|------|
| Rutba | show | https://aryplus.tv/series/6aabeb956ff05a2ba20dc641 |
| Meray Paas Tum Ho | show | https://aryplus.tv/series/66e2cc73e0e68500cc143055 |
| Kabhi Main Kabhi Tum | show | https://aryplus.tv/series/6683e59ff3416429c7d90a0e |
| Tamasha Season 5 UNCUT | programs | https://aryplus.tv/series/6a9811d5c0a7971117a5772e |
| Jeeto Pakistan | programs | https://aryplus.tv/series/669a5959398ab0adb46b6344 |
| Bulbulay Season 2 | show | https://aryplus.tv/series/669a5256d6776c09bafbef6c |

Episode play URL field (app/web): `videoSource` via `GET /api/cdn/{id}`

---

## Architecture (short)

### Android APK
1. Firebase project `ary-zap-5b32f`
2. Remote Config keys: `API_BASE_URL_PROD`, `RE_BASE_URL_PROD`, `ANALYTICS_BASE_URL_PROD`, `API_X_API_KEY`, …
3. Must be HTTPS host under `*.aryplus.tv`
4. Retrofit interface loads `apps/{id}`, `homev2`, `series/byCatID/...`, `cdn/{id}`, `drm/token/{hlsUrl}`
5. Live screen calls category **`LIVE STREAMING`**
6. DRM license: config `drmLicenseServer` + `widevine` path; web also has FairPlay

Detail: [`apk/APK_FINDINGS.md`](apk/APK_FINDINGS.md)

### Web (aryplus.tv)
1. SPA shell + large bundle `assets/index-*.js`
2. Axios `baseURL = https://be.aryplus.tv`
3. Request interceptor sets public `x-api-key`
4. Live URLs come from series field **`seiresCDN`** (API typo)
5. Players: Radiant Media Player; DRM endpoints under `/api/v3/drm/...`

Detail: [`web/WEB_COMPLETE.md`](web/WEB_COMPLETE.md)

---

## Important hosts

| Host | Role |
|------|------|
| `https://aryplus.tv` | Web app |
| `https://be.aryplus.tv` | Main CMS/API |
| `https://images.aryplus.tv` | Posters / images |
| `https://analytics.aryplus.tv` | Analytics |
| `https://re.aryplus.tv` / `https://re.aryzap.com` | Recommendations (legacy) |
| `https://ads.aryzap.com` | Ads SDK |
| `https://*.aryzap.com` | Live HLS edges (`arynewsm`, `arydigitalm`, …) |
| `https://cdn.aryzap.com` | Legacy fetcher |
| `https://pay.aryplus.tv` | Payments |
| `https://social.aryplus.tv` | Social |
| `https://feedback.aryplus.tv` | Feedback |

---

## Repo layout

```
README.md                 ← this file
apk/                      ← APK reverse notes + hardcoded URLs
web/                      ← web live list, series list, scrape notes
raw/                      ← JSON dumps (home, live cat, bundle parse, probes)
tools/                    ← Python helpers used for dump/probe
```

---

## Reproduce live dump

```bash
python tools/dump_be_aryplus.py
# needs network; writes findings under local _base_apk_re/findings/
```

Or manually:

```bash
curl -s "https://be.aryplus.tv/api/series/byCatID/LIVE%20STREAMING/PK" \
  -H "x-api-key: ak_37515186786306625012043079404171" \
  -H "Origin: https://aryplus.tv" \
  -H "Referer: https://aryplus.tv/"
```

---

## Disclaimer

For personal reverse-engineering / interoperability research only. Respect ARY PLUS terms, DRM, and copyright. Do not redistribute paid/DRM content.
