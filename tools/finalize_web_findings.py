#!/usr/bin/env python3
import json
import ssl
import urllib.error
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "findings"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/155.0.0.0 Safari/537.36"
CTX = ssl.create_default_context()
KEY = "ak_37515186786306625012043079404171"


def probe(url):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": UA, "Referer": "https://aryplus.tv/", "Origin": "https://aryplus.tv"},
    )
    try:
        with urllib.request.urlopen(req, timeout=20, context=CTX) as r:
            b = r.read(4096)
            return r.status, b.lstrip().startswith(b"#EXTM3U"), b[:160].decode("utf-8", "replace").replace("\n", " | ")
    except urllib.error.HTTPError as e:
        return e.code, False, ""
    except Exception as e:
        return None, False, str(e)


live = [
    {
        "title": "ARY Digital - Live Stream",
        "id": "6613c6e55dc7c44b470f024a",
        "type": "live",
        "web": "https://aryplus.tv/live/6613c6e55dc7c44b470f024a",
        "m3u8": "https://arydigitalm.aryzap.com/v1/0183ea2408f90b8ed5941a38bc72/018ad63a21f809831f17036fbae4/main.m3u8",
    },
    {
        "title": "ARY News - Live Stream",
        "id": "6613c6aa6777654b16d4e9e1",
        "type": "live",
        "web": "https://aryplus.tv/live/6613c6aa6777654b16d4e9e1",
        "m3u8": "https://arynewsm.aryzap.com/v1/0183ea205add0b8ed5941a38bc6f/018ad63928611ea50695040da296/main.m3u8",
    },
    {
        "title": "ARY QTV - Live Stream",
        "id": "6613cb944753ce45bad667a7",
        "type": "live",
        "web": "https://aryplus.tv/live/6613cb944753ce45bad667a7",
        "m3u8": "https://aryqtvm.aryzap.com/v1/0183ea2a0eec0b8ed5941a38bc76/0183ea2a4e470b8ed5aa4d793457/main.m3u8",
    },
    {
        "title": "ARY Musik - Live Stream",
        "id": "6613cbc54753ce45bad667a9",
        "type": "live",
        "web": "https://aryplus.tv/live/6613cbc54753ce45bad667a9",
        "m3u8": "https://arymusikm.aryzap.com/v1/01847ac7a4930b8ed5aa6ed04aba/01847ac8f5f70b8ed5aa6ed04abd/main.m3u8",
    },
    {
        "title": "ARY Zindagi - Live Stream",
        "id": "6613cb5a4753ce45bad667a5",
        "type": "live",
        "web": "https://aryplus.tv/live/6613cb5a4753ce45bad667a5",
        "m3u8": "https://aryzindagim.aryzap.com/v1/01847acaa0f70b8ed5aa6ed04abe/01847acacfc30b8ed5aa6ed04ac1/main.m3u8",
    },
    {
        "title": "South Africa vs Bangladesh - ODI Series 2026",
        "id": "6b0d9801a3f1093abecc16e6",
        "type": "live-event",
        "web": "https://aryplus.tv/live/6b0d9801a3f1093abecc16e6",
        "m3u8": "https://fifam.aryzap.com/v1/0183ea164f0a0b8ed5941a38bc67/018ad63817721ea5578a0267bac7/main.m3u8",
    },
]

for c in live:
    st, ok, head = probe(c["m3u8"])
    c["probe_status"] = st
    c["hls_ok"] = ok
    c["head"] = head
    print(c["title"], st, "OK" if ok else "FAIL")

# parse home for series titles
home = json.loads((OUT / "WEB_HOME.json").read_text(encoding="utf-8"))
rows = home.get("home") if isinstance(home, dict) else None
series_titles = []
seen = set()
if isinstance(rows, list):
    for row in rows:
        if not isinstance(row, dict):
            continue
        name = row.get("name") or row.get("title")
        data = row.get("data") or {}
        items = []
        if isinstance(data, dict):
            items = data.get("series") or data.get("episode") or data.get("slider", {}).get("sliderData") or []
            if not items and data.get("series"):
                items = data["series"]
        if isinstance(items, list):
            for it in items:
                if not isinstance(it, dict):
                    continue
                # slider nesting
                inner = it.get("data") if isinstance(it.get("data"), dict) else it
                title = inner.get("title") or inner.get("name") or it.get("title")
                sid = inner.get("_id") or inner.get("id") or it.get("_id")
                stype = inner.get("seriesType") or it.get("seriesType")
                if title and title not in seen:
                    seen.add(title)
                    series_titles.append(
                        {
                            "title": title,
                            "id": sid,
                            "type": stype,
                            "row": name,
                            "web": f"https://aryplus.tv/series/{sid}" if sid else None,
                        }
                    )

report = {
    "api_base": "https://be.aryplus.tv",
    "web": "https://aryplus.tv/",
    "x_api_key_web": KEY,
    "home_id": "669f5e353fe1bf91a6a4e273",
    "live_channels": live,
    "home_series_sample": series_titles[:80],
    "home_series_count_unique": len(series_titles),
    "menu": ["Exclusive", "Dramas", "Telefilms", "Snips", "Shows", "Streams"],
}
(OUT / "WEB_COMPLETE.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

md = [
    "# Complete web findings — https://aryplus.tv/",
    "",
    "## Backend",
    "- API: `https://be.aryplus.tv`",
    "- Web x-api-key (from JS): `ak_37515186786306625012043079404171`",
    "- Home id: `669f5e353fe1bf91a6a4e273`",
    "- Live category API: `GET /api/series/byCatID/LIVE%20STREAMING/PK`",
    "",
    "## Live streams (all from API)",
    "",
]
for c in live:
    md.append(f"### {c['title']}")
    md.append(f"- type: `{c['type']}`")
    md.append(f"- id: `{c['id']}`")
    md.append(f"- page: {c['web']}")
    md.append(f"- m3u8: `{c['m3u8']}`")
    md.append(f"- probe: status={c['probe_status']} hls_ok={c['hls_ok']}")
    md.append("")

md += [
    f"## Series / VOD from home feed (unique titles: {len(series_titles)})",
    "",
]
for s in series_titles[:60]:
    md.append(f"- **{s['title']}** — `{s.get('type')}` — {s.get('web')} _(row: {s.get('row')})_")
md.append("")
md.append("Raw: `WEB_COMPLETE.json`, `WEB_HOME.json`, `WEB_LIVE_CAT.json`")
(OUT / "WEB_COMPLETE.md").write_text("\n".join(md), encoding="utf-8")
print("series unique", len(series_titles))
print("wrote WEB_COMPLETE.md")
