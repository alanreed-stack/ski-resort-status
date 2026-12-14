"""One-off: see what Whistler's terrain status page returns to a plain request."""
import urllib.request
u = "https://www.whistlerblackcomb.com/the-mountain/mountain-conditions/terrain-and-lift-status.aspx"
r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "ski-resort-status/1.0 (github.com/alanreed-stack/ski-resort-status)"}), timeout=30)
print("STATUS", r.status, r.geturl())
print(r.read().decode("utf-8", "replace")[:2000])
