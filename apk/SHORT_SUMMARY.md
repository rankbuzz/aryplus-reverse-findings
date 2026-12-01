# ARY PLUS (`base.apk`) — short findings

- **App:** ARY PLUS · package `com.release.arylive` · **v3.8.2**
- **Media:** **Live TV + VOD series + Shorts** (official ARY OTT, not CRICFy-style aggregator)
- **Player:** Media3/ExoPlayer · Widevine DRM when `drmEnabled`
- **API base:** Firebase Remote Config `API_BASE_URL_PROD` (must be `*.aryplus.tv`) — **not hardcoded**
- **Live category API:** `series/byCatID/LIVE STREAMING/{loc}` (e.g. `PK`)
- **Playback field:** episode `videoSource` (`.m3u8` / `.mpd`)
- **Live CDN:** `*.aryzap.com` HLS — e.g. ARY News sample playlist **live OK** on probe
- **Full report:** `_base_apk_re/findings/FINDINGS.md`
