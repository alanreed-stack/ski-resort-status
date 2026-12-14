"""One-off: find status feeds for more resorts."""
import json, re, time, urllib.request
UA = {"User-Agent": "ski-resort-status/1.0 (github.com/alanreed-stack/ski-resort-status)"}
def get(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20)
        return r.status, r.read().decode("utf-8", "replace")
    except Exception as e:
        return "ERR", str(e)[:120]
for d in ["okemo.com", "attitash.com", "mountsunapee.com", "stevenspass.com", "skicb.com", "huntermtn.com"]:
    for path in ["the-mountain/mountain-conditions/terrain-and-lift-status.aspx", "the-mountain/mountain-conditions/lift-and-terrain-status.aspx"]:
        s, t = get(f"https://www.{d}/{path}")
        print("VAIL", d, path[-30:], s, len(t), "feed" if "TerrainStatusFeed" in t else "")
for i in range(1, 121):
    s, t = get(f"https://mtnpowder.com/feed?resortId={i}")
    if s == 200 and t.startswith("{"):
        try:
            j = json.loads(t)
            trails = [tr for a in j.get("MountainAreas") or [] for tr in a.get("Trails") or []]
            st = {}
            for tr in trails:
                st[tr.get("StatusEnglish")] = st.get(tr.get("StatusEnglish"), 0) + 1
            print("MTNP", i, j.get("Name"), len(trails), st)
        except Exception as e:
            print("MTNP", i, "parse", e)
    elif i < 4:
        print("MTNP", i, s, t[:100])
    time.sleep(0.3)
