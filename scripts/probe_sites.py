"""One-off: check the public Liftie API and Whistler's robots.txt."""
import json, urllib.request
UA = {"User-Agent": "ski-resort-status/1.0 (github.com/alanreed-stack/ski-resort-status)"}
def get(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30)
        return r.status, r.read().decode("utf-8", "replace")
    except Exception as e:
        return "ERR", str(e)
s, t = get("https://liftie.info/api/resort/whistler-blackcomb")
print("LIFTIE", s, t[:1500])
s, t = get("https://liftie.info/api/meta")
print("META", s, t[:300])
try:
    print("META count", len(json.loads(t)))
except Exception as e:
    print("meta parse", e)
s, t = get("https://www.whistlerblackcomb.com/robots.txt")
print("ROBOTS", s, t[:1500])
