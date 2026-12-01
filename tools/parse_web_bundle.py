#!/usr/bin/env python3
"""Parse aryplus.tv main JS bundle for API hosts, keys, live routes."""
import json
import re
import ssl
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "findings"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/155.0.0.0 Safari/537.36"
CTX = ssl.create_default_context()
JS = "https://aryplus.tv/assets/index-BOLbfvGj.js"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Referer": "https://aryplus.tv/"})
    with urllib.request.urlopen(req, timeout=60, context=CTX) as r:
        return r.read()


print("downloading", JS)
raw = get(JS)
(OUT / "web_index-BOLbfvGj.js").write_bytes(raw)
text = raw.decode("utf-8", "replace")
print("len", len(text))

patterns = {
    "urls": r"https?://[a-zA-Z0-9._\-:/?=&#%+~]{6,200}",
    "hosts_ary": r"[a-z0-9\-]+\.aryplus\.tv|[a-z0-9\-]+\.aryzap\.com",
    "env_keys": r"(?:VITE_|NEXT_PUBLIC_|REACT_APP_|API_|BASE_URL|X_API|x-api-key|FE_BASE|RE_BASE|ANALYTICS_)[A-Za-z0-9_]*",
    "api_paths": r"/(?:series|cdn|homev2|apps|live|drm|shorts|search|member|genres|packages|watch-history|ad-experience|loyalty)[A-Za-z0-9_\-/{}.%]*",
    "m3u8": r"https?://[^\"'\s]{10,250}\.m3u8[^\"'\s]*",
    "live_word": r"LIVE[ _]STREAMING|liveChannel|isLive|Streams",
}

found = {}
for name, pat in patterns.items():
    ms = sorted(set(re.findall(pat, text)))
    # filter noise
    if name == "urls":
        ms = [
            u
            for u in ms
            if any(
                x in u.lower()
                for x in (
                    "ary",
                    "api",
                    "cdn",
                    "m3u8",
                    "firebase",
                    "cloudfront",
                    "amazonaws",
                    "5cents",
                    "radiant",
                    "jitter",
                )
            )
            and "googleapis" not in u.lower()
            and "gstatic" not in u.lower()
            and "facebook" not in u.lower()
            and "doubleclick" not in u.lower()
        ]
    found[name] = ms
    print(name, len(ms))
    for m in ms[:50]:
        print(" ", m[:180])

# Look for be.aryplus nearby context snippets
snippets = []
for m in re.finditer(r".{0,80}be\.aryplus\.tv.{0,120}", text):
    snippets.append(m.group(0).replace("\n", " "))
for m in re.finditer(r".{0,60}x-api-key.{0,80}", text, flags=re.I):
    snippets.append(m.group(0).replace("\n", " "))
for m in re.finditer(r".{0,40}API_BASE.{0,80}", text):
    snippets.append(m.group(0).replace("\n", " "))
found["snippets"] = snippets[:80]
print("snippets", len(snippets))
for s in snippets[:30]:
    print(" SNIP", s[:200])

(OUT / "WEB_BUNDLE_PARSE.json").write_text(json.dumps(found, indent=2), encoding="utf-8")
print("wrote WEB_BUNDLE_PARSE.json")
