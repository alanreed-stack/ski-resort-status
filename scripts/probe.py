"""One-off: print the table headers and rows of an OnTheSnow state report."""
import re, urllib.request, html as H
for slug in ["colorado", "oregon"]:
    req = urllib.request.Request(f"https://www.onthesnow.com/{slug}/skireport", headers={"User-Agent": "Mozilla/5.0 (compatible; ski-status-bot/1.0)"})
    page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    clean = lambda s: H.unescape(re.sub(r"<[^>]+>", " ", s)).split()
    for t in re.findall(r"<table.*?</table>", page, re.S):
        print("TABLE")
        for tr in re.findall(r"<tr.*?</tr>", t, re.S)[:40]:
            cells = re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", tr, re.S)
            print(" | ".join(" ".join(clean(c)) for c in cells), re.findall(r'href="([^"]+)"', tr)[:1])
