# Ski resort status

A one-page board of North American ski resorts: what's open, base depth, recent and forecast snow, lifts and runs open, Epic/Ikon pass, favorites, and a details panel per resort.

- `index.html` – the whole site. It loads `data/resorts.json`, and falls back to the snapshot embedded in the page if that file can't be loaded.
- `scripts/refresh.py` – pulls the state and province reports from OnTheSnow and rewrites `data/resorts.json` (Python standard library only).
- `.github/workflows/refresh.yml` – runs the refresh every hour, commits the new data, and deploys the site to GitHub Pages.

Run the refresh by hand from the Actions tab ("Refresh data and deploy" → Run workflow), or locally with `python3 scripts/refresh.py`.

Pass lists (Epic, Ikon, Ikon bonus) live in `scripts/refresh.py` and are for the 2026-27 season.
