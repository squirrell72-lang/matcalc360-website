# MatCalc360.com — Cloudflare Pages migration

This repository preserves the public marketing website currently served by Emergent, including its existing sitemap, calculator URLs, compiled React assets and layout. The original editable React project is not yet available; the captured deployment is a reproducible migration backup, not a claim to have recovered the original source. Original deployed files are downloaded only from the owner's public site, and source maps are not copied.

The website remains connected to calculators on matcalc360.pro. The migration adds optional Google Analytics on the real .com domain, with simple privacy controls and no analytics on staging hosts. Existing SEO URLs must be preserved. Do not change DNS until the Cloudflare Pages preview has been checked.

Build output: `site/`. No package installation is required to serve the captured static site. Run `python3 scripts/capture_live_site.py` only while Emergent remains the source of the live .com domain.
