# Today's Recalls

Static site generator for U.S. recall data (cars, food, consumer products).

- `fetch.py` downloads public-domain data from NHTSA, FDA (openFDA) and CPSC.
- `build.py` turns it into a static website in `site/`.
- `.github/workflows/build.yml` runs both every day and publishes to GitHub Pages.

Data sources: NHTSA recall flat files, openFDA food enforcement API, CPSC Recalls API.
This site is independent and not affiliated with any government agency.
