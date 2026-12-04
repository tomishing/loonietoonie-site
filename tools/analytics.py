"""Cookieless visit counter (Cloudflare Web Analytics) on every site page.

Usage, from the site root:  python3 tools/analytics.py
Reads the public site token from tools/analytics_token.txt and puts the beacon
just before </body> in every .html page, replacing an earlier copy. With an
empty token file it removes the beacon. Website only: never add it to the app.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOKEN_FILE = Path(__file__).resolve().parent / "analytics_token.txt"
START, END = "<!-- visit counter -->", "<!-- /visit counter -->"
BLOCK = re.compile(r"\n?[ \t]*" + re.escape(START) + r".*?" + re.escape(END), re.S)


def snippet() -> str:
    token = TOKEN_FILE.read_text().strip() if TOKEN_FILE.exists() else ""
    if not token:
        return ""
    if not re.fullmatch(r"[0-9a-f]{32}", token):
        sys.exit(f"Unexpected token in {TOKEN_FILE}: expected 32 hex characters")
    return (
        f"    {START}\n"
        "    <script type=\"module\" src=\"https://static.cloudflareinsights.com/beacon.min.js\""
        f" data-cf-beacon='{{\"token\": \"{token}\"}}'></script>\n"
        f"    {END}\n"
    )


def apply(html: str) -> str:
    html = BLOCK.sub("", html)
    s = snippet()
    return html.replace("  </body>", s + "  </body>", 1) if s else html


def main() -> None:
    changed = 0
    for page in sorted(ROOT.rglob("*.html")):
        if ".git" in page.parts:
            continue
        old = page.read_text()
        new = apply(old)
        if "</body>" in old and new != old:
            page.write_text(new)
            changed += 1
    print(f"{changed} pages updated")


if __name__ == "__main__":
    main()
