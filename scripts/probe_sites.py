"""One-off: find the lift and terrain data in Vail Resorts status pages."""
import re, urllib.request
UA = {"User-Agent": "ski-resort-status/1.0 (github.com/alanreed-stack/ski-resort-status)"}
for u in ["https://www.whistlerblackcomb.com/the-mountain/mountain-conditions/terrain-and-lift-status.aspx",
          "https://www.vail.com/the-mountain/mountain-conditions/terrain-and-lift-status.aspx"]:
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30)
        page = r.read().decode("utf-8", "replace")
    except Exception as e:
        print("URL", u, "ERR", e); continue
    print("URL", u, r.status, len(page))
    for key in ["TerrainStatusFeed", "terrainStatus", "LiftStatus", "GroomingAreas", "\"Lifts\"", "Trails", "api/", ".json"]:
        idx = [m.start() for m in re.finditer(re.escape(key), page)][:3]
        print("  KEY", key, idx)
        for i in idx[:1]:
            print("    ", page[max(0, i - 200):i + 900].replace("\n", " "))
