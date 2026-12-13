"""One-off: print the shape of OnTheSnow's embedded page data so the parser can be written against it."""
import json, re, sys, urllib.request

url = "https://www.onthesnow.com/colorado/skireport"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; ski-status-bot/1.0)"})
html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
print("html bytes", len(html))
m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', html, re.S)
if not m:
    print("no __NEXT_DATA__; script ids:", re.findall(r'<script[^>]*id="([^"]+)"', html)[:20])
    i = html.find("Vail"); print(html[max(0, i - 1500): i + 1500]); sys.exit()
data = json.loads(m.group(1))

def walk(o, path=""):
    if isinstance(o, dict):
        if any(isinstance(v, str) and v.strip() == "Vail" for v in o.values()):
            yield path, o
        for k, v in o.items():
            yield from walk(v, f"{path}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, f"{path}[{i}]")

for path, o in list(walk(data))[:4]:
    print("PATH", path)
    print(json.dumps(o, indent=1)[:6000])
