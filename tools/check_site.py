#!/usr/bin/env python3
"""Check the built site in ./docs. Run after tools/build_site.py:

    python3 tools/check_site.py

It reports three things:
1. Links and files a page points at that do not exist.
2. Anything a page loads from another website (the site is meant to load nothing
   from elsewhere; ordinary links that visitors click may point anywhere).
3. A list of every placeholder still waiting for a real fact.
"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

DOCS = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "docs"
REPO_PATH = "/consultancy-site/"


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.found = []

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ("href", "src") and value:
                # A link a visitor clicks (<a>) may point anywhere; anything the page
                # itself loads (styles, scripts, images, fonts) must come from this site.
                self.found.append((value, tag != "a"))


def main():
    problems = []
    placeholders = {}
    for page in sorted(DOCS.rglob("*.html")):
        text = page.read_text(encoding="utf-8")
        parser = Links()
        parser.feed(text)
        for link, loaded in parser.found:
            if link.startswith(("http:", "https:", "mailto:", "tel:", "#")):
                if link.startswith("http") and loaded:
                    problems.append(f"{page.relative_to(DOCS)}: loads something from outside {link}")
                continue
            path = link.split("#")[0]
            if path.startswith(REPO_PATH):
                target = DOCS / path[len(REPO_PATH):]
            else:
                target = (page.parent / path).resolve()
            if not target.is_file():
                problems.append(f"{page.relative_to(DOCS)}: missing {link}")
        found = sorted(set(re.findall(r'class="ph">\[([^\]<]+)\]', text)))
        blocks = text.count('class="ph-block"')
        if found or blocks:
            placeholders[str(page.relative_to(DOCS))] = found + ["(placeholder box)"] * blocks

    print("Placeholders still to fill in:")
    for page, items in placeholders.items():
        print(f"  {page}")
        for item in items:
            print(f"    - {item}")
    print()
    if problems:
        print("Problems found:")
        for problem in problems:
            print(f"  {problem}")
        sys.exit(1)
    print("No broken links, and nothing is loaded from outside the site.")


if __name__ == "__main__":
    main()
