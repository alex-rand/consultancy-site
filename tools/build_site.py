#!/usr/bin/env python3
"""Build the website's pages into ./docs (the folder GitHub Pages serves).

Run from the repository folder:

    python3 tools/build_site.py

Where the words live
--------------------
* Every word the site shows is in content/site.json. That file is normally changed
  through the website editor (a web page with labelled boxes), not by hand. This
  script only decides how the words are laid out.
* A value written entirely inside [square brackets] is a placeholder: it shows on
  the site with a yellow dashed highlight so nobody mistakes it for a real fact.
* In longer text, a blank line starts a new paragraph, lines starting with "- "
  make a bullet list, and a web address or [words](address) becomes a link.
* Colours, fonts and spacing are in docs/assets/css/site.css (edited by hand).

The script only writes the .html files. It never touches docs/assets.

    python3 tools/build_site.py --content OTHER.json --out OTHER_FOLDER

builds from another content file into another folder (the editor's preview uses this).
"""
import argparse
import html
import json
import math
import random
import re
from pathlib import Path

# --------------------------------------------------------------------------
# SETTINGS that are not words: change here, then rebuild.
# --------------------------------------------------------------------------
REPO_PATH = "/consultancy-site/"   # the part of the web address after github.io
HIDE_FROM_SEARCH = True  # keep True until the placeholders are filled in
YEAR = 2026

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs"
CONTENT = ROOT / "content" / "site.json"
C = {}  # the content, loaded in main()

NAV = [
    ("about.html", "About us"),
    ("services.html", "Services"),
    ("focus-areas.html", "Focus areas"),
    ("work-with-us.html", "Work with us"),
    ("projects.html", "Projects"),
    ("media.html", "Media and events"),
]


# --------------------------------------------------------------------------
# Turning words into safe HTML
# --------------------------------------------------------------------------
def is_ph(value):
    """True when the whole value is a [placeholder in square brackets]."""
    v = (value or "").strip()
    return len(v) > 2 and v.startswith("[") and v.endswith("]") and "](" not in v


def ph(text):
    """A visible placeholder for a fact that has not been supplied yet."""
    return f'<span class="ph">[{html.escape(text)}]</span>'


def t(value):
    """One line of text: a highlighted placeholder if in [brackets], otherwise the words themselves."""
    v = (value or "").strip()
    return ph(v[1:-1]) if is_ph(v) else html.escape(v)


_LINK = re.compile(r"\[([^\]\n]+)\]\(([^)\s]+)\)|(https?://[^\s<>()]+[^\s<>().,;:!?'\"])")
_SAFE = re.compile(r"^(https?://|mailto:|[a-z0-9][a-z0-9./_-]*\.html(#[\w-]+)?$|#[\w-]+$)", re.I)


def inline(text):
    """Words within a paragraph, with [words](address) and bare web addresses made into links."""
    out, last = [], 0
    for m in _LINK.finditer(text):
        out.append(html.escape(text[last:m.start()]))
        label, target = (m.group(1), m.group(2)) if m.group(2) else (m.group(3), m.group(3))
        if _SAFE.match(target):
            out.append(f'<a href="{html.escape(target)}">{html.escape(label)}</a>')
        else:
            out.append(html.escape(m.group(0)))
        last = m.end()
    out.append(html.escape(text[last:]))
    return "".join(out)


def rich(value):
    """Longer text: blank line = new paragraph, "- " lines = bullets, [brackets] paragraph = placeholder."""
    parts = []
    for block in re.split(r"\n\s*\n", (value or "").strip()):
        block = block.strip()
        if not block:
            continue
        if is_ph(block):
            parts.append(f"<p>{ph(block[1:-1])}</p>")
            continue
        para, bullets = [], []

        def flush():
            if para:
                parts.append("<p>" + inline(" ".join(para)) + "</p>")
                para.clear()
            if bullets:
                parts.append("<ul>" + "".join(f"<li>{inline(b)}</li>" for b in bullets) + "</ul>")
                bullets.clear()

        for line in block.split("\n"):
            line = line.strip()
            if re.match(r"^[-*•]\s+", line):
                if para:
                    flush()
                bullets.append(re.sub(r"^[-*•]\s+", "", line))
            elif line:
                if bullets:
                    flush()
                para.append(line)
        flush()
    return "".join(parts)


def block(value):
    """A whole section that is still a placeholder shows as a highlighted box; otherwise as rich text."""
    v = (value or "").strip()
    if is_ph(v):
        return f'<div class="ph-block"><p><strong>Placeholder.</strong> {html.escape(v[1:-1])}</p></div>'
    return rich(v)


def link_line(value, label):
    """A link field (events, articles): placeholder, a real link with fixed wording, or nothing."""
    v = (value or "").strip()
    if not v:
        return ""
    if is_ph(v):
        return f"<p>{ph(v[1:-1])}</p>"
    if _SAFE.match(v):
        return f'<p><a href="{html.escape(v)}">{label}</a></p>'
    return f"<p>{inline(v)}</p>"


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")[:60] or "item"


def areas():
    """Focus areas as (key, name) pairs; the key links projects to an area."""
    return [(a.get("key") or slugify(a["name"]), a["name"]) for a in C["focus_areas"]["items"]]


def name_html():
    return t(C["settings"].get("name") or "[Name to be decided]")


def name_text():
    """Plain-text name for the browser tab, where highlighting is impossible."""
    return (C["settings"].get("name") or "[Name to be decided]").strip()


def email_html():
    email = (C["settings"].get("email") or "").strip()
    if email and not is_ph(email):
        return f'<a href="mailto:{html.escape(email)}">{html.escape(email)}</a>'
    return ph(email[1:-1] if is_ph(email) else "contact email to be added")


def expander(inner):
    """A "See more" section that opens and closes when clicked."""
    return (
        "<details><summary>"
        '<span class="when-closed">See more</span><span class="when-open">See less</span>'
        f'</summary><div class="detail">{inner}</div></details>'
    )


def definition_list(items):
    return "<dl>" + "".join(f"<dt>{t(i.get('title'))}</dt><dd>{t(i.get('text'))}</dd>" for i in items) + "</dl>"


def bullet_list(items):
    return "<ul>" + "".join(f"<li>{html.escape(i)}</li>" for i in items) + "</ul>"


def row(heading, strap, body, anchor=""):
    """One band of a page: heading on the left, text on the right."""
    ident = f' id="{anchor}"' if anchor else ""
    strap_html = f'<p class="strap">{strap}</p>' if strap else ""
    return (
        f'<section class="row"{ident}><div class="wrap">'
        f"<div><h2>{heading}</h2>{strap_html}</div>"
        f'<div class="body">{body}</div>'
        "</div></section>"
    )


def page_title(title, lede):
    return (
        '<section class="page-title on-navy"><div class="wrap">'
        f'<h1>{title}</h1><p class="lede">{lede}</p>'
        "</div></section>"
    )


CONTACT_BUTTON = '<section class="plain"><div class="wrap"><p><a class="btn" href="contact.html">Contact us</a></p></div></section>'


def hero_chart():
    """The home-page picture: scattered, unsteady data points with one steady
    line drawn through them. Drawn with code, so no image file is needed."""
    rng = random.Random(11)
    width, height = 520, 400

    def trend(x):
        t = x / width
        return 330 - 250 * (t ** 1.15) + 14 * math.sin(t * 7.5)

    dots = []
    for _ in range(120):
        x = rng.uniform(14, width - 14)
        t = x / width
        spread = 22 + 95 * math.sin(math.pi * t) ** 2   # most unsettled mid-way
        y = trend(x) + rng.gauss(0, spread / 2)
        y = min(max(y, 10), height - 10)
        radius = rng.choice([2.2, 2.8, 3.4, 4.2])
        opacity = rng.choice([0.28, 0.4, 0.55, 0.75])
        dots.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{radius}" fill="#9db0cf" opacity="{opacity}"/>'
        )
    points = [(x, trend(x)) for x in range(18, width - 17, 6)]
    path = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in points)
    end_x, end_y = points[-1]
    return (
        f'<svg class="hero-chart" viewBox="0 0 {width} {height}" aria-hidden="true" focusable="false">'
        + "".join(dots)
        + f'<path class="trend" d="{path}" pathLength="1" fill="none" stroke="#f4a916" '
        'stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>'
        + f'<circle class="trend-end" cx="{end_x:.1f}" cy="{end_y:.1f}" r="9" fill="#f4a916"/>'
        + "</svg>"
    )


def layout(title, main, current="", prefix=""):
    """Wrap a page's content in the shared header and footer.

    prefix is what links need in front of them to reach the site's top folder:
    "" for top-level pages, "../" for pages inside docs/projects/.
    """
    S = C["settings"]
    links = "".join(
        "<li><a href=\"{p}{href}\"{cur}>{label}</a></li>".format(
            p=prefix, href=href, label=label,
            cur=' aria-current="page"' if href == current else "",
        )
        for href, label in NAV
    )
    contact_current = ' aria-current="page"' if current == "contact.html" else ""
    robots = '<meta name="robots" content="noindex, nofollow">\n' if HIDE_FROM_SEARCH else ""
    tab_title = f"{title} | {name_text()}" if title else f"{name_text()} | Research and evaluation consultancy"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{robots}<title>{html.escape(tab_title)}</title>
<meta name="description" content="{html.escape(S.get('description', ''))}">
<link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{prefix}assets/css/site.css">
<script src="{prefix}assets/js/site.js" defer></script>
</head>
<body>
<a class="skip-link" href="#main">Skip to main content</a>
<header class="site-header"><div class="wrap">
<a class="wordmark" href="{prefix}index.html">{name_html()}</a>
<button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">Menu</button>
<nav class="site-nav" id="site-nav" aria-label="Main"><ul>
{links}
<li><a class="btn" href="{prefix}contact.html"{contact_current}>Contact us</a></li>
</ul></nav>
</div></header>
<main id="main">
{main}
</main>
<footer class="site-footer on-navy"><div class="wrap">
<div>
<p><a class="wordmark" href="{prefix}index.html">{name_html()}</a></p>
<p>{html.escape(S.get('slogan', ''))}.</p>
</div>
<div>
<p>{html.escape(S.get('footer_line', ''))}</p>
<p>Email: {email_html()}</p>
</div>
<ul>
<li><a href="{prefix}contact.html">Contact us</a></li>
<li><a href="{prefix}diversity.html">Diversity, equity and inclusion</a></li>
</ul>
<p class="small">&copy; {YEAR} {name_html()}. All rights reserved.</p>
</div></footer>
</body>
</html>
"""


# --------------------------------------------------------------------------
# The pages: layout only. The words come from content/site.json.
# --------------------------------------------------------------------------
def home():
    H = C["home"]
    main = f"""
<section class="hero on-navy"><div class="wrap">
<div>
<h1>{html.escape(C["settings"].get("slogan", ""))}</h1>
<p class="pitch">{t(H.get("pitch"))}</p>
<p class="actions"><a class="btn" href="contact.html">Contact us</a> <a href="about.html">Discover more about our approach and team</a></p>
</div>
{hero_chart()}
</div></section>

{row(t(H.get("section_heading")), "", rich(H.get("section_text")) + '<p><a href="services.html">Learn about our services</a></p>')}

{row("Featured publication", "", block(H.get("featured")))}

<section class="plain"><div class="wrap">
<ul class="link-list">
<li><a href="services.html">Learn about our services</a></li>
<li><a href="focus-areas.html">Read about our focus areas</a></li>
<li><a href="work-with-us.html">Work with us</a></li>
<li><a href="projects.html">Explore our projects and publications</a></li>
<li><a href="contact.html">Get in touch</a></li>
</ul>
</div></section>
"""
    return layout("", main, current="index.html")


def person_cards(people):
    cards = "".join(
        '<li><div class="portrait" role="img" aria-label="Photo to be added"></div>'
        f'<h3>{t(p.get("name"))}</h3>'
        f'<p class="role">{t(p.get("role"))}</p>'
        f'{rich(p.get("bio"))}</li>'
        for p in people
    )
    return f'<ul class="people">{cards}</ul>' if cards else ""


def people_section(anchor, heading, intro, people):
    intro_html = f"<p>{t(intro)}</p>" if (intro or "").strip() else ""
    return (
        f'<section class="row stack" id="{anchor}"><div class="wrap">'
        f'<div class="section-head"><h2>{heading}</h2>{intro_html}</div>'
        + person_cards(people)
        + "</div></section>"
    )


def about():
    A = C["about"]
    main = page_title("About us", t(A.get("lede")))
    main += row(
        "What we do",
        "",
        rich(A.get("what_we_do"))
        + "<p>Our services:</p>"
        + bullet_list(s["name"] for s in C["services"]["items"])
        + "<p>The areas we work in:</p>"
        + bullet_list(label for _, label in areas())
        + '<p><a class="btn" href="contact.html">Contact us</a></p>',
    )
    main += people_section("our-team", "Our team", A.get("team_intro"), A.get("team", []))
    main += people_section("board", "Board of directors", A.get("board_intro"), A.get("board", []))
    main += people_section("advisory-council", "Advisory council", A.get("advisers_intro"), A.get("advisers", []))
    return layout("About us", main, current="about.html")


def services():
    S = C["services"]
    main = page_title("Services", t(S.get("lede")))
    for item in S["items"]:
        details = item.get("details") or []
        main += row(html.escape(item["name"]), t(item.get("strap")),
                    rich(item.get("text")) + (expander(definition_list(details)) if details else ""))
    main += CONTACT_BUTTON
    return layout("Services", main, current="services.html")


def focus_areas():
    F = C["focus_areas"]
    main = page_title("Focus areas", t(F.get("lede")))
    for item in F["items"]:
        more = rich(item.get("examples"))
        main += row(html.escape(item["name"]), t(item.get("strap")), rich(item.get("text")) + (expander(more) if more else ""))
    main += CONTACT_BUTTON
    return layout("Focus areas", main, current="focus-areas.html")


def work_with_us():
    W = C["work_with_us"]
    main = page_title("Work with us", t(W.get("lede")))
    for item in W["items"]:
        more = rich(item.get("clients"))
        main += row(html.escape(item["name"]), t(item.get("strap")), rich(item.get("text")) + (expander(more) if more else ""))
    main += CONTACT_BUTTON
    return layout("Work with us", main, current="work-with-us.html")


def project_slugs():
    """One web address per project: from its title, or placeholder-project-N while the title is a placeholder."""
    slugs = []
    for number, p in enumerate(C["projects"]["items"], start=1):
        slug = f"placeholder-project-{number}" if is_ph(p.get("title")) or not (p.get("title") or "").strip() else slugify(p["title"])
        while slug in slugs:
            slug += f"-{number}"
        slugs.append(slug)
    return slugs


def area_tag(key):
    label = dict(areas()).get(key)
    return f'<p><span class="tag">{html.escape(label)}</span></p>' if label else ""


def projects():
    P = C["projects"]
    main = page_title("Projects", t(P.get("lede")))
    checks = "".join(
        f'<label class="check"><input type="checkbox" value="{html.escape(key)}"> {html.escape(label)}</label>'
        for key, label in areas()
    )
    cards = ""
    for slug, p in zip(project_slugs(), P["items"]):
        cards += (
            f'<li data-area="{html.escape(p.get("area", ""))}"><div>'
            f'<h2>{t(p.get("title"))}</h2>'
            f'<p class="summary">{t(p.get("summary"))}</p></div>'
            f'<div>{area_tag(p.get("area"))}'
            f'<p><a href="projects/{slug}.html">See project</a></p></div></li>'
        )
    main += (
        '<section class="plain"><div class="wrap">'
        f'<fieldset class="filter" data-filter><legend>Filter projects by focus area</legend><div class="checks">{checks}</div></fieldset>'
        '<p class="count" data-count aria-live="polite"></p>'
        f'<ul class="entries">{cards}</ul>'
        "</div></section>"
    )
    return layout("Projects", main, current="projects.html")


def project_page(number, p):
    main = page_title(t(p.get("title")), t(p.get("summary")))
    main += row("The question", "", rich(p.get("question")))
    main += row("What we did", "", rich(p.get("what_we_did")))
    main += row("What we learned", "", rich(p.get("what_we_learned")))
    main += row(
        "Publications",
        "",
        rich(p.get("publication"))
        + area_tag(p.get("area"))
        + '<p><a href="../projects.html">Back to all projects</a></p>',
    )
    tab = f"Project {number}" if is_ph(p.get("title")) or not (p.get("title") or "").strip() else p["title"].strip()
    return layout(tab, main, current="projects.html", prefix="../")


def media():
    M = C["media"]
    main = page_title("Media and events", t(M.get("lede")))
    events = "".join(
        "<li><div>"
        f'<h3>{t(e.get("title"))}</h3>'
        f'<p class="summary">{t(e.get("description"))}</p></div>'
        f'<div class="meta"><p>{t(e.get("date"))}</p><p>{t(e.get("place"))}</p>{link_line(e.get("link"), "Event page")}</div></li>'
        for e in M.get("events", [])
    )
    items = "".join(
        "<li><div>"
        f'<h3>{t(a.get("title"))}</h3>'
        f'<p class="summary">{t(a.get("description"))}</p></div>'
        f'<div class="meta"><p>{t(a.get("outlet"))}</p><p>{t(a.get("date"))}</p>{link_line(a.get("link"), "Read, watch or listen")}</div></li>'
        for a in M.get("articles", [])
    )
    main += (
        '<section class="plain" id="events"><div class="wrap">'
        '<div class="section-head"><h2>Events and speaking engagements</h2></div>'
        f'<ul class="entries">{events}</ul></div></section>'
        '<section class="plain" id="media"><div class="wrap">'
        '<div class="section-head"><h2>Articles, videos and podcasts</h2></div>'
        f'<ul class="entries">{items}</ul></div></section>'
    )
    return layout("Media and events", main, current="media.html")


def contact():
    def group(legend, name, options):
        boxes = "".join(
            f'<label class="check"><input type="checkbox" name="{name}" value="{html.escape(o)}"> {html.escape(o)}</label>'
            for o in options + ["Other"]
        )
        return f'<fieldset class="full"><legend>{legend}</legend><div class="checks">{boxes}</div></fieldset>'

    main = page_title("Contact", t(C["contact"].get("lede")))
    main += f"""
<section class="plain"><div class="wrap">
<div class="notice">
<p><strong>This form is not connected yet, so it cannot send messages.</strong> For now, please email us at {email_html()}.</p>
</div>
<form class="form" data-contact-form novalidate>
<label class="field">First name <input type="text" name="first-name" autocomplete="given-name"></label>
<label class="field">Last name <input type="text" name="last-name" autocomplete="family-name"></label>
<label class="field">Email <input type="email" name="email" autocomplete="email"></label>
<label class="field">Organization <input type="text" name="organization" autocomplete="organization"></label>
<label class="field full">Phone number <input type="tel" name="phone" autocomplete="tel"></label>
{group("I work in", "sector", ["Government", "Nonprofit or community group", "Philanthropy", "Business"])}
{group("My area is", "area", [label for _, label in areas()])}
{group("I am interested in", "service", [s["name"] for s in C["services"]["items"]])}
<label class="field full">How can we help? <textarea name="message"></textarea></label>
<div class="full"><button class="btn" type="submit">Send message</button></div>
<p class="notice full" data-form-result hidden tabindex="-1"><strong>Your message was not sent.</strong> This form is not connected yet. Please email us at {email_html()} instead.</p>
</form>
</div></section>
"""
    return layout("Contact", main, current="contact.html")


def diversity():
    D = C["diversity"]
    main = page_title("Diversity, equity and inclusion", t(D.get("lede")))
    main += row("Our commitments", "", block(D.get("commitments")))
    return layout("Diversity, equity and inclusion", main)


def not_found():
    main = (
        '<section class="plain not-found"><div class="wrap">'
        "<h1>Page not found</h1>"
        "<p>The page you are looking for does not exist or has been moved.</p>"
        f'<p><a class="btn" href="{REPO_PATH}index.html">Return to the home page</a></p>'
        "</div></section>"
    )
    # This page can be shown at any address, so its links start from the site's top folder.
    return layout("Page not found", main, prefix=REPO_PATH)


def main():
    global C
    args = argparse.ArgumentParser(description="Build the website from its content file.")
    args.add_argument("--content", type=Path, default=CONTENT, help="content file to build from")
    args.add_argument("--out", type=Path, default=OUT, help="folder to write the pages into")
    opts = args.parse_args()
    C = json.loads(opts.content.read_text(encoding="utf-8"))
    out = opts.out

    pages = {
        "index.html": home(),
        "about.html": about(),
        "services.html": services(),
        "focus-areas.html": focus_areas(),
        "work-with-us.html": work_with_us(),
        "projects.html": projects(),
        "media.html": media(),
        "contact.html": contact(),
        "diversity.html": diversity(),
        "404.html": not_found(),
    }
    for number, (slug, p) in enumerate(zip(project_slugs(), C["projects"]["items"]), start=1):
        pages[f"projects/{slug}.html"] = project_page(number, p)

    for relative, content in pages.items():
        target = out / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
    # Remove project pages left over from projects that were renamed or deleted.
    for old in (out / "projects").glob("*.html"):
        if f"projects/{old.name}" not in pages:
            old.unlink()
    # Tells GitHub Pages to serve the files exactly as they are.
    (out / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Wrote {len(pages)} pages to {out}")


if __name__ == "__main__":
    main()
