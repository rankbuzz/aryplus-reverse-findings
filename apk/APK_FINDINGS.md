# base.apk reverse findings — ARY PLUS

**APK:** `base.apk` (project root, ~53 MB, placed 2026-12-01)  
**Decoded:** `_base_apk_re/` (apktool + jadx)

## App identity

| Field | Value |
|-------|-------|
| App name | **ARY PLUS** (`@string/app_name`) |
| Package | `com.release.arylive` |
| Version | **3.8.2** (`versionCode` 182) |
| Min/Target SDK | 24 / 36 |
| Brand / web | `aryplus.tv` (deep links); legacy brand ARY ZAP / `aryzap.com` |
| Firebase | project `ary-zap-5b32f` |
| Player | **AndroidX Media3 / ExoPlayer** (`PlayerView`, Cronet) |
| Ads | AdMob + Facebook Audience Network + custom `ads.aryzap.com` (ReviveSdk) |
| PairIP | `com.pairip.application.Application` (Play Protect / license wrapper) |

## Media types — LIVE **and** VOD

This is **not** a pure live-TV APK. It is a full OTT app:

| Type | Evidence |
|------|----------|
| **Live TV / live events** | Activity `LiveStreams`; deep link `https://aryplus.tv/live/...`; player `PlayerLiveChannel`; API `series/byCatID/{id}/{loc}` with category **`LIVE STREAMING`**; loyalty flag `activeIsLive` |
| **VOD series / episodes** | `VideoProfile`, `CdnPlayer`, `series/{id}`, `cdn/{id}`, `cdn/pg/{id}`; deep link `/series/` |
| **Shorts / reels** | `shorts`, `shorts/user-feed/...`; deep link `/shorts/` |
| **News webviews** | `arynews.tv`, `arydigital.tv`, `a-sports.tv` open_post APIs |
| **DRM** | Widevine via `drmLicenseServer` + `.../widevine`; token API `drm/token/{hlsUrl}` |

**Verdict:** Haan — **live streams hain**, saath me dramas/VOD/shorts bhi. CRICFy jaisa pure sports-aggregator nahi; official ARY OTT client hai.

## Bootstrap / config flow

```
Splash
  → Firebase Remote Config keys:
       API_BASE_URL_PROD   (must be https + host *.aryplus.tv)
       RE_BASE_URL_PROD
       ANALYTICS_BASE_URL_PROD
       FE_BASE_URL
       API_X_API_KEY / RE_X_API_KEY / ANALYTICS_X_API_KEY
       FORCE_UPDATE
  → saved to SharedPreferences MyAppPreferences
       API_ENDPOINT, RE_BASE_URL, ANALYTICS_BASE_URL, keys…
  → Retrofit client cm.a()
       base = API_ENDPOINT
       headers: x-api-key, android-app-version=3.8.2, device-type=mobile,
                Authorization: Bearer <Firebase id token>
  → GET apps/{bundleId}  → AppConfig (image CDN, DRM license server,
       builderID, locationApi, feature toggles, …)
  → homev2 / live category / series / cdn episode URLs
```

Hardcoded fallback RE host (recommendations): `https://re.aryzap.com/`  
(DNS from this machine currently failed — may be geo/CDN gated.)

Default Mongo-style IDs in code:
- `builderID` default `669a61e5242f1e89dbc62f88` (overwritten by `apps` config)
- `introScreen` `683e9a7dc06ea091066d131a`

## Main API surface (`hm` Retrofit interface)

Relative to Firebase `API_BASE_URL_PROD` (not hardcoded in APK):

- `apps/{bundleId}` — app config  
- `homev2/v2/{id}/{loc}` — home feed  
- `series/byCatID/{id}/{loc}` — category (live uses `"LIVE STREAMING"`)  
- `series/{id}` — single series  
- `cdn/{id}` / `cdn/pg/{id}` — episode/CDN payload (`Episode.videoSource`)  
- `dm/{id}` — Dailymotion-linked episode  
- `drm/token/{hlsUrl}` — DRM token for HLS URL  
- `shorts…`, `search…`, `fav…`, `watch-history…`, `loyalty…`, `ad-experience`, geo `/{endpoint}?deviceID=`

Playback field: **`videoSource`** (HLS `.m3u8` / DASH `.mpd` / Smooth `.ism`).  
Mime pick in `CdnPlayer.A()` by extension.

## Live playback path

1. `LiveStreams` → `hm.m("LIVE STREAMING", country)` → list of `HomeDataV3.Series`  
2. Open series / channel → episode `videoSource` URL  
3. `PlayerLiveChannel` ExoPlayer:
   - clear stream: play URI directly  
   - DRM: license `vj6.x + "widevine"` with headers `x-api-key` + Bearer  
4. Optional subtitle/side URL in `m0`

## Live media probe (this machine, 2026-12-01)

| URL | Result |
|-----|--------|
| `https://arynewsm.aryzap.com/v1/.../main.m3u8` (public ARY News sample) | **200 HLS OK** (master → 1080p) |
| APK-embedded sample `7rgnwbg2npl8-hls-push.5centscdn.com/.../playlist.m3u8` | SSL hostname mismatch (stale/broken sample) |
| `arydigital.aryzap.com` / `aryqtv` / `arymusik` root | 403 without signed path |
| Guessed `api*.aryplus.tv` hosts | **DNS NXDOMAIN** — real API host only in Firebase RC |
| `images.aryplus.tv` | 403 without object path |
| `cms.aryplus.tv` | SPA shell (no API secrets in JS) |
| `ads.aryzap.com` | 503 at probe time |

So: **live CDN exists on `*.aryzap.com` HLS**; catalog/API needs RC `API_BASE_URL_PROD` + `x-api-key` (not in cleartext APK).

## Hardcoded / notable hosts in APK

- `https://aryplus.tv` / series / shorts / privacy  
- `https://images.aryplus.tv` (image base from config `appImagePath`)  
- `https://re.aryzap.com/`  
- `https://ads.aryzap.com`  
- `http://feedback.aryplus.tv/`  
- `https://7rgnwbg2npl8-hls-push.5centscdn.com/...` (fallback sample HLS)  
- News bridges: `arynews.tv`, `arydigital.tv`, `a-sports.tv`  

## Diff vs CRICFy

| | CRICFy | This APK (ARY PLUS) |
|--|--------|---------------------|
| Niche | Aggregated sports IPTV lists | Official ARY OTT (live + VOD) |
| Catalog crypto | AES payload decrypt | Firebase RC + API key + Bearer |
| Live host | rotating `cfy*.top` | `*.aryzap.com` HLS (+ DRM) |
| Player | Media3 | Media3 + Widevine |

## Artifacts

- `_base_apk_re/apktool/` — decoded resources/smali  
- `_base_apk_re/jadx/` — Java (871 jadx errors, app code readable)  
- `_base_apk_re/findings/APK_URLS.txt`  
- `_base_apk_re/findings/LIVE_API_PROBE.json`  
- `_base_apk_re/findings/LIVE_MEDIA_MORE.json`  
- Tools under `_base_apk_re/tools/`

## Next (if dumping full live list)

1. Pull Firebase Remote Config / device `MyAppPreferences` after one app launch → `API_ENDPOINT` + `API_X_API_KEY`  
2. `GET {API}/apps/com.release.arylive` → builder + DRM + image path  
3. `GET {API}/series/byCatID/LIVE%20STREAMING/PK` (+ auth headers)  
4. For each series → `cdn/{id}` / episodes → `videoSource` HLS; DRM ones need `drm/token/...` + Widevine license  
