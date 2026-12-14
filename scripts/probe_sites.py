"""One-off: look at how resort sites publish lift and terrain status."""
import re, urllib.request
URLS = [
 "https://www.whistlerblackcomb.com/the-mountain/mountain-conditions/terrain-and-lift-status.aspx",
 "https://www.vail.com/the-mountain/mountain-conditions/terrain-and-lift-status.aspx",
]
for u in URLS:
    try:
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "Accept": "text/html"})
        page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    except Exception as e:
        print(u, "ERR", e); continue
    print("URL", u, len(page))
    for m in re.finditer(r"(TerrainStatusFeed|terrainStatus|LiftStatus|liftStatus|__NEXT_DATA__|window\.__[A-Z_]+|FR\.[A-Za-z]+\s*=)", page):
        print("  hit", m.group(1), m.start(), page[m.start():m.start()+300].replace("\n"," "))
        break
    i = page.find("TerrainStatusFeed")
    if i >= 0:
        print(page[i:i+3000])
