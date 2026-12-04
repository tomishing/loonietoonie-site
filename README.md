# LoonieToonie website

Public pages for LoonieToonie: Expense Tracker, served by GitHub Pages at https://loonietoonietracker.com (home page, privacy policy, data deletion steps). The Google OAuth consent screen and the Google Play listing link to these pages, so keep the URLs stable.

Static files only: edit, commit, push to `main`, and Pages publishes them.

## Visit counter

Every page carries the Cloudflare Web Analytics beacon (cookieless; named in the privacy policy). The public site token is in `tools/analytics_token.txt`. After adding a page, run `python3 tools/analytics.py` from the site root to put the beacon on it; the household spending generator adds it itself. Empty the token file and run the script again to remove it. Never add it to the app.
