#!/usr/bin/env python3
"""Dump ARY PLUS web backend catalog with discovered x-api-key."""
import json
import re
import ssl
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "findings"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/155.0.0.0 Safari/537.36"
CTX = ssl.create_default_context()
BASE = "https://be.aryplus.tv"
KEY = "ak_37515186786306625012043079404171"
HOME_ID = "669f5e353fe1bf91a6a4e273"
RE_KEY = "nzwnGWugevBL_052X9HFZ2hY7ME1ccjBIH-OHHKdHQs"


def get(path, base=BASE, key=KEY, timeout=35):
    url = path if path.startswith("http") else base.rstrip("/") + "/" + path.lstrip("/")
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": UA,
            "Accept": "application/json, text/plain, */*",
            "Origin": "https://aryplus.tv",
            "Referer": "https://aryplus.tv/",
            "x-api-key": key,
            "android-app-version": "3.8.2",
            "device-type": "web",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
            body = r.read()
            return r.status, r.headers.get("Content-Type"), body, None
    except urllib.error.HTTPError as e:
        b = e.read() if e.fp else b""
        return e.code, e.headers.get("Content-Type") if e.headers else None, b, f"HTTP {e.code}"
    except Exception as e:
        return None, None, b"", f"{type(e).__name__}: {e}"


def jload(body):
    try:
        return json.loads(body.decode("utf-8", "replace"))
    except Exception:
        return None


report = {"meta": {"base": BASE, "home_id": HOME_ID}, "endpoints": {}}

# country
st, ct, body, err = get("/api/get-country")
report["endpoints"]["get-country"] = {
    "status": st,
    "err": err,
    "body": jload(body) or body[:300].decode("utf-8", "replace"),
}
print("country", st, report["endpoints"]["get-country"]["body"])

# apps / webConfig
for p in (
    "/api/apps/com.release.arylive",
    f"/api/apps/{HOME_ID}",
    f"/api/apps/{HOME_ID}/webConfig",
    "/api/apps/feature-toggles/com.release.arylive",
    f"/api/apps/feature-toggles/{HOME_ID}",
):
    st, ct, body, err = get(p)
    data = jload(body)
    report["endpoints"][p] = {"status": st, "err": err, "data": data if data is not None else body[:200].decode("utf-8", "replace")}
    print("EP", st, p, str(data)[:120] if data else body[:80])

# home
loc = "PK"
if isinstance(report["endpoints"]["get-country"].get("body"), dict):
    loc = (
        report["endpoints"]["get-country"]["body"].get("country")
        or report["endpoints"]["get-country"]["body"].get("countryCode")
        or report["endpoints"]["get-country"]["body"].get("code")
        or "PK"
    )
    if isinstance(loc, dict):
        loc = loc.get("code") or loc.get("countryCode") or "PK"

st, ct, body, err = get(f"/api/v2/homev2/v2/{HOME_ID}/{loc}")
home = jload(body)
report["home"] = {"status": st, "err": err, "data": home}
(OUT / "WEB_HOME.json").write_bytes(body if body else b"{}")
print("home", st, "keys", list(home.keys()) if isinstance(home, dict) else type(home), "len", len(body))

# LIVE STREAMING category
live_paths = [
    f"/api/series/byCatID/LIVE%20STREAMING/{loc}",
    f"/api/series/byCatID/live%20streaming/{loc}",
    f"/api/series/byCatID/status/pg/LIVE%20STREAMING/{loc}?limit=50&page=1",
    f"/api/series/byCatID/status/pg/live%20streaming/{loc}?limit=50&page=1",
]
live_data = None
for p in live_paths:
    st, ct, body, err = get(p)
    data = jload(body)
    report["endpoints"][p] = {
        "status": st,
        "err": err,
        "preview": (data if data is not None else body[:200].decode("utf-8", "replace")),
    }
    print("LIVE", st, p, str(data)[:150] if data else body[:100])
    if st == 200 and data:
        live_data = data
        (OUT / "WEB_LIVE_CAT.json").write_bytes(body)

# Extract series list from live
series_list = []
if isinstance(live_data, dict):
    series_list = live_data.get("series") or live_data.get("data") or []
elif isinstance(live_data, list):
    series_list = live_data

live_summary = []
for s in series_list if isinstance(series_list, list) else []:
    if not isinstance(s, dict):
        continue
    sid = s.get("_id") or s.get("id") or s.get("seriesId")
    title = s.get("title") or s.get("name") or s.get("seriesTitle")
    poster = s.get("imagePoster") or s.get("poster") or s.get("image")
    stype = s.get("seriesType") or s.get("type")
    drm = s.get("drmEnabled")
    live_summary.append(
        {
            "id": sid,
            "title": title,
            "seriesType": stype,
            "drmEnabled": drm,
            "poster": poster,
            "web": f"https://aryplus.tv/live/{sid}" if sid else None,
            "series_web": f"https://aryplus.tv/series/{sid}" if sid else None,
        }
    )

# For each live series, fetch cdn/series detail for videoSource
playable = []
for item in live_summary[:40]:
    sid = item.get("id")
    if not sid:
        continue
    # try series detail + cdn
    for p in (f"/api/series/{sid}", f"/api/cdn/{sid}", f"/api/cdn/ep/{sid}"):
        st, ct, body, err = get(p)
        data = jload(body)
        if st != 200 or not data:
            continue
        # collect videoSource fields
        sources = []
        if isinstance(data, dict):
            if data.get("videoSource"):
                sources.append(data.get("videoSource"))
            eps = data.get("episode") or data.get("episodes") or []
            if isinstance(eps, list):
                for ep in eps:
                    if isinstance(ep, dict) and ep.get("videoSource"):
                        sources.append(
                            {
                                "ep_id": ep.get("_id") or ep.get("id"),
                                "title": ep.get("title"),
                                "videoSource": ep.get("videoSource"),
                                "drmEnabled": ep.get("drmEnabled"),
                            }
                        )
            # nested
            for k in ("data", "series"):
                nested = data.get(k)
                if isinstance(nested, dict) and nested.get("videoSource"):
                    sources.append(nested.get("videoSource"))
        if sources:
            playable.append({"series": item, "endpoint": p, "sources": sources})
            print("PLAY", item.get("title"), p, str(sources)[:160])
            break

report["live_summary"] = live_summary
report["playable"] = playable

# also try cdn.aryzap.com fetcher
st, ct, body, err = get("https://cdn.aryzap.com/api/fetcher.php?budleId=aryzap.com", base="", key=KEY)
report["cdn_fetcher"] = {
    "status": st,
    "err": err,
    "data": jload(body) or body[:500].decode("utf-8", "replace"),
}
print("fetcher", st, str(report["cdn_fetcher"]["data"])[:200])

# re.aryplus.tv with RE key
st, ct, body, err = get("https://re.aryplus.tv/", base="", key=RE_KEY)
report["re_root"] = {"status": st, "err": err, "head": body[:200].decode("utf-8", "replace")}
print("re", st, report["re_root"]["head"][:100])

(OUT / "WEB_BE_DUMP.json").write_text(json.dumps(report, indent=2, default=str)[:2000000], encoding="utf-8")

# Simple markdown for user
md = [
    "# ARY PLUS web dump (`be.aryplus.tv`)",
    "",
    f"- API base: `{BASE}`",
    f"- Home builder id: `{HOME_ID}`",
    f"- Country used: `{loc}`",
    f"- Live series count: **{len(live_summary)}**",
    f"- Playable resolved: **{len(playable)}**",
    "",
    "## Live channels / series",
    "",
]
for i, s in enumerate(live_summary, 1):
    md.append(
        f"{i}. **{s.get('title')}** — id=`{s.get('id')}` type=`{s.get('seriesType')}` drm=`{s.get('drmEnabled')}`"
    )
    if s.get("web"):
        md.append(f"   - web: {s['web']}")
md += ["", "## Playable sources (sample)", ""]
for p in playable[:30]:
    md.append(f"### {p['series'].get('title')}")
    md.append(f"- via `{p['endpoint']}`")
    md.append(f"- `{json.dumps(p['sources'], ensure_ascii=False)[:500]}`")
    md.append("")
(OUT / "WEB_LIVE_LIST.md").write_text("\n".join(md), encoding="utf-8")
print("wrote WEB_LIVE_LIST.md / WEB_BE_DUMP.json")
print("live count", len(live_summary), "playable", len(playable))
