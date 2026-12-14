"""One-off: parse FR.TerrainStatusFeed on Vail Resorts sites and summarise it."""
import json, re, urllib.request, collections
UA = {"User-Agent": "ski-resort-status/1.0 (github.com/alanreed-stack/ski-resort-status)"}
SITES = ["whistlerblackcomb.com", "vail.com", "breckenridge.com", "keystoneresort.com", "beavercreek.com",
         "parkcitymountain.com", "crestedbutteresort.com", "skiheavenly.com", "northstarcalifornia.com", "kirkwood.com",
         "stevenspass.com", "stowe.com", "okemo.com", "mountsnow.com", "huntermtn.com", "attitash.com",
         "skiwildcat.com", "mountsunapee.com", "crotchedmtn.com"]
first = True
for d in SITES:
    u = f"https://www.{d}/the-mountain/mountain-conditions/terrain-and-lift-status.aspx"
    try:
        page = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode("utf-8", "replace")
    except Exception as e:
        print("SITE", d, "ERR", e); continue
    m = re.search(r"FR\.TerrainStatusFeed\s*=\s*(\{.*?\});\s*\n", page, re.S)
    if not m:
        print("SITE", d, "no feed", len(page)); continue
    try:
        f = json.loads(m.group(1))
    except Exception as e:
        print("SITE", d, "json err", e, m.group(1)[-200:]); continue
    lifts = [l for a in f["GroomingAreas"] for l in a.get("Lifts", [])]
    trails = [t for a in f["GroomingAreas"] for t in a.get("Trails", [])]
    ls = collections.Counter(l["Status"] for l in lifts)
    tk = collections.Counter((t.get("IsOpen"), t.get("Status")) for t in trails)
    print("SITE", d, "date", f.get("Date"), "lifts", len(lifts), dict(ls), "trails", len(trails), dict(tk))
    if first and trails:
        print("  TRAIL KEYS", json.dumps(trails[0])[:600]); print("  TOP KEYS", list(f.keys())); first = False
