"""Refresh data/resorts.json from OnTheSnow's state and province ski reports.

Run by the scheduled GitHub Action in .github/workflows/refresh.yml. Standard library only.
"""
import html
import json
import re
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

STATES = {
    "CO": "colorado", "UT": "utah", "WY": "wyoming", "MT": "montana", "ID": "idaho",
    "NM": "new-mexico", "CA": "california", "WA": "washington", "OR": "oregon",
    "VT": "vermont", "NH": "new-hampshire", "ME": "maine", "NY": "new-york",
    "BC": "british-columbia", "AB": "alberta", "QC": "quebec",
}

# Short display names, keyed by OnTheSnow resort slug (from /<state>/<slug>/skireport).
NAME_OVERRIDES = {
    "durango-mountain-resort": "Purgatory",
    "ski-cooper": "Cooper",
    "ski-granby-ranch": "Granby Ranch",
}

# Suffixes dropped from OnTheSnow names to get the short name people use.
SUFFIXES = [
    " Ski & Snowboard Resort", " Ski and Snowboard Park", " Ski & Snowboard Area", " Mountain Resort",
    " Recreation Resort", " Alpine Resort", " Ski Resort", " Ski Area", " Ski Park", " Resort",
]

EPIC = {"Heavenly", "Kirkwood", "Northstar California", "Stevens Pass", "Attitash", "Crotched Mountain",
        "Hunter Mountain", "Mount Snow", "Mount Sunapee", "Okemo", "Stowe Mountain", "Wildcat Mountain",
        "Beaver Creek", "Breckenridge", "Crested Butte", "Keystone", "Park City", "Telluride", "Vail",
        "Whistler Blackcomb", "Fernie Alpine", "Kicking Horse", "Kimberley", "Mont Sainte Anne", "Nakiska",
        "Stoneham"}
IKON = {"Aspen Snowmass", "Steamboat", "Winter Park", "Copper Mountain", "Arapahoe Basin", "Eldora",
        "Palisades Tahoe", "Sierra-at-Tahoe", "Mammoth Mountain", "June Mountain", "Bear Mountain",
        "Snow Summit", "Snow Valley", "Jackson Hole", "Big Sky", "Sun Valley", "Schweitzer",
        "Stratton Mountain", "Sugarbush", "Killington", "Pico Mountain", "Crystal Mountain",
        "The Summit at Snoqualmie", "Mt. Bachelor", "Sunday River", "Sugarloaf", "Loon Mountain",
        "Taos Ski Valley", "Deer Valley", "Solitude", "Brighton", "Alta", "Snowbird", "Snowbasin",
        "Tremblant", "Le Massif de Charlevoix", "Revelstoke", "Red Mountain", "Cypress Mountain",
        "Panorama", "Panorama Mountain", "Sun Peaks", "SilverStar", "Banff Sunshine", "Lake Louise", "Mt. Norquay"}
IKON_BONUS = {"Tamarack", "Cranmore", "Cranmore Mountain", "Grouse Mountain"}

UA = {"User-Agent": "ski-resort-status/1.0 (github.com/alanreed-stack/ski-resort-status)"}

# Resorts whose own websites publish live lift and trail status (Vail Resorts' FR.TerrainStatusFeed).
# Keys are the short names refresh.py produces from OnTheSnow; values are the resort's domain.
RESORT_SITES = {
    "Whistler Blackcomb": "whistlerblackcomb.com", "Vail": "vail.com", "Breckenridge": "breckenridge.com",
    "Keystone": "keystoneresort.com", "Beaver Creek": "beavercreek.com", "Park City": "parkcitymountain.com",
    "Heavenly": "skiheavenly.com", "Northstar California": "northstarcalifornia.com", "Kirkwood": "kirkwood.com",
    "Stowe Mountain": "stowe.com", "Mount Snow": "mountsnow.com", "Wildcat Mountain": "skiwildcat.com",
}
# Lift status codes in the feed: 0 closed, 1 open, 2 on hold, 3 scheduled.
LIFT_RUNNING = {1, 2, 3}


def short_name(name, slug):
    if slug in NAME_OVERRIDES:
        return NAME_OVERRIDES[slug]
    for s in SUFFIXES:
        if name.endswith(s) and len(name) > len(s) + 2:
            return name[: -len(s)]
    return name


def pass_for(name):
    if name in EPIC:
        return "E"
    if name in IKON:
        return "I"
    if name in IKON_BONUS:
        return "B"
    return ""


def text(cell):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", cell)).split())


def inches(s):
    m = re.fullmatch(r'([\d.]+)"', s)
    if not m:
        return None
    v = float(m.group(1))
    return int(v) if v == int(v) else v


def frac(s):
    m = re.fullmatch(r"(\d+|-) / (\d+|-)", s)
    if not m:
        return None, None
    return tuple(None if g == "-" else int(g) for g in m.groups())


def fetch(url):
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=UA)
            return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
        except Exception as e:  # noqa: BLE001 - retry any network error
            print(f"  retry {attempt + 1} for {url}: {e}", file=sys.stderr)
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"could not fetch {url}")


def resort_site_status(domain):
    """Lift and trail counts from a Vail Resorts site, or None if the feed isn't there."""
    page = fetch(f"https://www.{domain}/the-mountain/mountain-conditions/terrain-and-lift-status.aspx")
    m = re.search(r"FR\.TerrainStatusFeed\s*=\s*(\{.*?\});\s*\n", page, re.S)
    if not m:
        return None
    feed = json.loads(m.group(1))
    lifts, trails = {}, {}
    for area in feed.get("GroomingAreas") or []:
        for lift in area.get("Lifts") or []:
            lifts[lift["Id"]] = lift
        for trail in area.get("Trails") or []:
            trails[trail["Id"]] = trail
    for lift in feed.get("Lifts") or []:
        lifts[lift["Id"]] = lift
    if not trails:
        return None
    ms = re.search(r"\d+", feed.get("Date") or "")
    when = datetime.fromtimestamp(int(ms.group()) / 1000, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") if ms else None
    return {
        "lo": sum(1 for x in lifts.values() if x.get("Status") in LIFT_RUNNING) if lifts else None,
        "lt": len(lifts) or None,
        "ro": sum(1 for x in trails.values() if x.get("IsOpen")),
        "rt": len(trails),
        "src": "resort",
        "src_time": when,
    }


def parse_state(st, slug):
    page = fetch(f"https://www.onthesnow.com/{slug}/skireport")
    out = []
    for table in re.findall(r"<table.*?</table>", page, re.S):
        rows = re.findall(r"<tr.*?</tr>", table, re.S)
        if not rows:
            continue
        head = [text(c).lower() for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", rows[0], re.S)]
        closed = any("projected opening" in h for h in head)
        if not closed and not any("lifts" in h for h in head):
            continue
        for tr in rows[1:]:
            cells = [text(c) for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", tr, re.S)]
            href = re.search(r'href="/[^/]+/([^/]+)/skireport"', tr)
            if not cells or not href:
                continue
            col = dict(zip(head, cells))
            name = short_name(cells[0], href.group(1))
            r = {"name": name, "st": st, "pass": pass_for(name), "slug": href.group(1),
                 "fc": inches(col.get("3 day snow forecast", ""))}
            if closed:
                r.update(s="C", opens=col.get("projected opening", ""))
            else:
                base = col.get("base", "").rstrip('"')
                lo, lt = frac(col.get("lifts open", ""))
                ro, rt = frac(col.get("runs open", ""))
                r.update(s="W" if lo == 0 and not ro else "O",
                         base=base if re.fullmatch(r"[\d.]+(-[\d.]+)?", base) else "",
                         lo=lo, lt=lt, ro=ro, rt=rt, snow=inches(col.get("3 day snowfall", "")))
            out.append(r)
    m = re.search(r"(\d+)% of normal", text(page))
    return out, (int(m.group(1)) if m else None)


def main():
    resorts, snowpack, failed = [], {}, []
    for st, slug in STATES.items():
        try:
            rows, sp = parse_state(st, slug)
        except Exception as e:  # noqa: BLE001 - one bad state should not sink the rest
            print(f"{st}: FAILED {e}", file=sys.stderr)
            failed.append(st)
            continue
        print(f"{st}: {len(rows)} resorts, snowpack {sp}")
        resorts += rows
        if sp is not None:
            snowpack[st] = sp
        time.sleep(1)
    by_name = {r["name"]: r for r in resorts}
    for name, domain in RESORT_SITES.items():
        r = by_name.get(name)
        if not r or r["s"] == "C":
            continue
        try:
            live = resort_site_status(domain)
        except Exception as e:  # noqa: BLE001 - fall back to OnTheSnow numbers
            print(f"{name}: resort site failed ({e}); keeping OnTheSnow numbers", file=sys.stderr)
            continue
        if not live:
            print(f"{name}: no lift/trail feed on {domain}; keeping OnTheSnow numbers")
            continue
        print(f"{name}: resort site {live['ro']}/{live['rt']} runs")
        # Only runs are taken from the resort. Its lift feed lists some lifts as "scheduled" after hours and
        # leaves others out, so lift counts stay with OnTheSnow's daily report.
        live.pop("lo"), live.pop("lt")
        r.update(live, site=f"https://www.{domain}/the-mountain/mountain-conditions/terrain-and-lift-status.aspx")
        time.sleep(1)
    path = Path(__file__).resolve().parent.parent / "data" / "resorts.json"
    if failed:
        # Keep the last good rows for any state that failed this time.
        try:
            old = json.loads(path.read_text())
            resorts += [r for r in old["resorts"] if r["st"] in failed]
            snowpack.update({k: v for k, v in old.get("snowpack", {}).items() if k in failed})
        except (OSError, ValueError, KeyError):
            pass
    if len(resorts) < 50:
        sys.exit(f"only {len(resorts)} resorts parsed; refusing to overwrite data")
    matched = {r["name"] for r in resorts if r["pass"]}
    groups = [EPIC, IKON, IKON_BONUS - {"Cranmore Mountain"}, {"Panorama", "Panorama Mountain"}]
    missing = sorted(n for g in groups[:3] for n in g if n not in matched and not (n.startswith("Panorama") and matched & groups[3]))
    if missing:
        print("pass names not matched:", ", ".join(missing))
    data = {
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": "OnTheSnow state and province ski reports",
        "stale_states": failed,
        "snowpack": snowpack,
        "resorts": sorted(resorts, key=lambda r: (r["st"], r["name"])),
    }
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    print(f"wrote {len(resorts)} resorts to {path}")


if __name__ == "__main__":
    main()
