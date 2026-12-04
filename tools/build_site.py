#!/usr/bin/env python3
"""Build the website's pages into ./docs (the folder GitHub Pages serves).

Run from the repository folder:

    python3 tools/build_site.py

How to change the site
----------------------
* Facts used on every page (name, email) are in the SETTINGS block just below.
  Fill one in there and rebuild; every page picks it up.
* The words on each page are further down, one function per page.
* Anything wrapped in ph("...") is a placeholder: it shows on the site with a
  yellow dashed highlight so nobody mistakes it for a real fact. Replace the
  ph("...") with ordinary text once the fact is known.
* Colours, fonts and spacing are in docs/assets/css/site.css (edited by hand).

The script only writes the .html files. It never touches docs/assets.
"""
import html
import math
import random
from pathlib import Path

# --------------------------------------------------------------------------
# SETTINGS: fill these in as decisions are made, then rebuild.
# --------------------------------------------------------------------------
NAME = None            # e.g. "Example Consulting". None shows a placeholder.
EMAIL = None           # e.g. "hello@example.org". None shows a placeholder.
SLOGAN = "Leading resilient teams through instability"
REPO_PATH = "/consultancy-site/"   # the part of the web address after github.io
HIDE_FROM_SEARCH = True  # keep True until the placeholders are filled in
YEAR = 2026

OUT = Path(__file__).resolve().parent.parent / "docs"

SERVICES = [
    "Evaluation and impact measurement",
    "Research and evidence synthesis",
    "Service design and user research",
    "Training and leadership development",
]
FOCUS_AREAS = [
    ("health", "Health and wellbeing"),
    ("education", "Education and young people"),
    ("community", "Community and public safety"),
    ("poverty", "Poverty reduction and philanthropy"),
]
AUDIENCES = [
    "Government and public bodies",
    "Nonprofits and community groups",
    "Philanthropy and funders",
    "Business and industry",
]
NAV = [
    ("about.html", "About us"),
    ("services.html", "Services"),
    ("focus-areas.html", "Focus areas"),
    ("work-with-us.html", "Work with us"),
    ("projects.html", "Projects"),
    ("media.html", "Media and events"),
]


# --------------------------------------------------------------------------
# Small helpers
# --------------------------------------------------------------------------
def ph(text):
    """A visible placeholder for a fact that has not been supplied yet."""
    return f'<span class="ph">[{html.escape(text)}]</span>'


def name_html():
    return html.escape(NAME) if NAME else ph("Name to be decided")


def name_text():
    """Plain-text name for the browser tab, where highlighting is impossible."""
    return NAME if NAME else "[Name to be decided]"


def email_html():
    if EMAIL:
        return f'<a href="mailto:{html.escape(EMAIL)}">{html.escape(EMAIL)}</a>'
    return ph("contact email to be added")


def expander(inner):
    """A "See more" section that opens and closes when clicked."""
    return (
        "<details><summary>"
        '<span class="when-closed">See more</span><span class="when-open">See less</span>'
        f'</summary><div class="detail">{inner}</div></details>'
    )


def definition_list(items):
    return "<dl>" + "".join(f"<dt>{t}</dt><dd>{d}</dd>" for t, d in items) + "</dl>"


def bullet_list(items):
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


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
<meta name="description" content="A research and evaluation consultancy: a globally diverse team of researchers, policymakers and practitioners.">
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
<p>{html.escape(SLOGAN)}.</p>
</div>
<div>
<p>A globally diverse team of researchers, policymakers and practitioners, working across countries.</p>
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
# The pages
# --------------------------------------------------------------------------
def home():
    main = f"""
<section class="hero on-navy"><div class="wrap">
<div>
<h1>{html.escape(SLOGAN)}</h1>
<p class="pitch">We are global leaders: a globally diverse team of researchers, policymakers and practitioners. We help organizations steer through unsettled times by finding out what works, for whom, and why.</p>
<p class="actions"><a class="btn" href="contact.html">Contact us</a> <a href="about.html">Discover more about our approach and team</a></p>
</div>
{hero_chart()}
</div></section>

{row("Evidence you can lead with",
     "",
     "<p>When funding shifts, needs change and plans stop holding, leaders still have to decide what to keep, what to change and what to stop. "
     "We give them evidence for those decisions: what a programme is achieving, for which people, and in what circumstances.</p>"
     "<p>Our work is research and evaluation, backed by service design and by training for the teams who carry the work forward.</p>"
     '<p><a href="services.html">Learn about our services</a></p>')}

{row("Featured publication",
     "",
     f'<div class="ph-block"><p><strong>Placeholder.</strong> A report or publication to feature will go here, with a cover image, a two-sentence summary and a link.</p></div>')}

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


def person_cards(count, role_note):
    card = (
        '<li><div class="portrait" role="img" aria-label="Photo to be added"></div>'
        f'<h3>{ph("Name to be added")}</h3>'
        f'<p class="role">{ph(role_note)}</p>'
        f'<p>{ph("Short biography to be added, with the person’s agreement")}</p></li>'
    )
    return '<ul class="people">' + card * count + "</ul>"


def about():
    main = page_title(
        "About us",
        "We are global leaders: a globally diverse team of researchers, policymakers and practitioners.",
    )
    main += row(
        "What we do",
        "",
        "<p>We are a research and evaluation consultancy. Organizations come to us when they need to know whether their work is making the difference they intend, and how to show it.</p>"
        "<p>We take a realist approach. Rather than asking only &ldquo;did it work?&rdquo;, we ask what works, for whom, why, and in what circumstances. "
        "The answers are more useful, because the same programme can succeed in one place and stall in another.</p>"
        "<p>Our services:</p>"
        + bullet_list(SERVICES)
        + "<p>The areas we work in:</p>"
        + bullet_list(label for _, label in FOCUS_AREAS)
        + '<p><a class="btn" href="contact.html">Contact us</a></p>',
    )
    main += (
        '<section class="row stack" id="our-team"><div class="wrap">'
        '<div class="section-head"><h2>Our team</h2>'
        "<p>Our team brings together researchers, policymakers and practitioners from different countries. Individual profiles will be added here.</p></div>"
        + person_cards(3, "Role to be added")
        + "</div></section>"
        '<section class="row stack" id="board"><div class="wrap">'
        '<div class="section-head"><h2>Board of directors</h2>'
        f"<p>{ph('To be confirmed once the organization’s legal form is decided')}</p></div>"
        + person_cards(3, "Board role to be added")
        + "</div></section>"
        '<section class="row stack" id="advisory-council"><div class="wrap">'
        '<div class="section-head"><h2>Advisory council</h2>'
        f"<p>{ph('To be confirmed. Advisers will be listed here once they have agreed to be named')}</p></div>"
        + person_cards(3, "Affiliation to be added")
        + "</div></section>"
    )
    return layout("About us", main, current="about.html")


def services():
    main = page_title(
        "Services",
        "Four ways we help organizations learn what is working and act on it.",
    )
    blocks = [
        (
            SERVICES[0],
            "What works, for whom, why, and in what circumstances.",
            "<p>We evaluate programmes, services and policies so that the people running them can see what difference they make and where to improve. "
            "Our realist approach looks past a single yes-or-no verdict to explain how change happens for different groups of people.</p>",
            [
                ("Realist evaluation.", "We examine how a programme works in practice, who it works for, and which conditions help or hold it back."),
                ("Theory of change.", "We help teams set out, step by step, how their activities are expected to lead to results, drawing on established behaviour-change models such as COM-B."),
                ("Demonstrating impact.", "We turn findings into clear accounts of impact that organizations can share with funders, boards and the communities they serve."),
            ],
        ),
        (
            SERVICES[1],
            "Bringing together what is already known.",
            "<p>Good decisions rarely rest on one study. We gather and weigh the existing evidence on a question, and carry out new research where the gaps are.</p>",
            [
                ("Evidence aggregation.", "We combine results from many studies to give a single, balanced picture of what the evidence says."),
                ("Bayesian statistics.", "We use statistical methods that are honest about uncertainty, so decision-makers can see how confident the evidence allows them to be."),
                ("Applied research.", "We design and carry out focused studies to answer the practical questions an organization is facing."),
            ],
        ),
        (
            SERVICES[2],
            "Starting from the people a service is for.",
            "<p>Services work better when they are shaped around the people who use them. We study how people experience a service and help redesign it around what they need.</p>",
            [
                ("User research.", "We listen to and observe the people who use a service to understand what helps them and what gets in their way."),
                ("Service design.", "We work with teams to redesign services around those findings, and to test changes before they are rolled out."),
            ],
        ),
        (
            SERVICES[3],
            "Building skills that stay with your team.",
            "<p>We offer training and courses so that teams can use evidence confidently in their own work, and so that leaders can guide their people through periods of change.</p>",
            [
                ("Leadership training.", "Support for leaders who are guiding teams through uncertainty and change."),
                ("Statistics and evidence courses.", "Courses on Bayesian statistics and on bringing evidence together."),
                ("User experience courses.", "An introduction to understanding and designing for the people who use a service."),
                ("Course details.", ph("Dates, formats and prices to be added")),
            ],
        ),
    ]
    for heading, strap, intro, items in blocks:
        main += row(heading, strap, intro + expander(definition_list(items)))
    main += '<section class="plain"><div class="wrap"><p><a class="btn" href="contact.html">Contact us</a></p></div></section>'
    return layout("Services", main, current="services.html")


def focus_areas():
    main = page_title(
        "Focus areas",
        "The fields where we concentrate our research and evaluation work.",
    )
    example = f"<p>{ph('Examples of our work in this area will be added here')}</p>"
    blocks = [
        (
            "Health and wellbeing",
            "Healthcare, global health and everyday wellbeing.",
            "<p>Health and wellbeing programmes often work differently from one community to the next. "
            "We help health services, charities and funders understand what supports people&rsquo;s health and wellbeing, and under what conditions.</p>",
        ),
        (
            "Education and young people",
            "Learning, in and out of the classroom.",
            "<p>We work with organizations that teach, train and support young people, helping them see which approaches help which learners, and why.</p>",
        ),
        (
            "Community and public safety",
            "Stronger communities and the services that protect them.",
            "<p>We support community organizations and public safety services in understanding how their work affects the people and places they serve.</p>",
        ),
        (
            "Poverty reduction and philanthropy",
            "Making giving and anti-poverty work count.",
            "<p>We help funders and the organizations they support learn which efforts reduce poverty, for whom, and what it takes for them to succeed.</p>",
        ),
    ]
    for heading, strap, intro in blocks:
        main += row(heading, strap, intro + expander(example))
    main += '<section class="plain"><div class="wrap"><p><a class="btn" href="contact.html">Contact us</a></p></div></section>'
    return layout("Focus areas", main, current="focus-areas.html")


def work_with_us():
    main = page_title(
        "Work with us",
        "We work alongside the people who fund, design and deliver services.",
    )
    clients = f"<p>Some of the organizations we have worked with:</p><p>{ph('Client names to be added, with each client’s permission')}</p>"
    blocks = [
        (
            AUDIENCES[0],
            "Evidence for public decisions.",
            "<p>Public bodies have to show that programmes deliver for the people they are meant to serve. "
            "We evaluate policies and services, and help teams build evidence into how they plan and decide.</p>",
        ),
        (
            AUDIENCES[1],
            "Showing the difference your work makes.",
            "<p>Nonprofits and community groups are often asked to prove their impact with little time or money to do it. "
            "We help them measure what matters, learn from it, and tell that story clearly to funders and supporters.</p>",
        ),
        (
            AUDIENCES[2],
            "Knowing what your funding achieves.",
            "<p>Funders want to know which grants and programmes are working, and why. "
            "We evaluate funded work and bring evidence together across a portfolio to guide future giving.</p>",
        ),
        (
            AUDIENCES[3],
            "Understanding the people you serve.",
            "<p>Businesses use our research, service design and training to understand their users and their own teams, and to back decisions with evidence.</p>",
        ),
    ]
    for heading, strap, intro in blocks:
        main += row(heading, strap, intro + expander(clients))
    main += '<section class="plain"><div class="wrap"><p><a class="btn" href="contact.html">Contact us</a></p></div></section>'
    return layout("Work with us", main, current="work-with-us.html")


# Three placeholder projects, one in each of three focus areas, so the
# tick-box filter has something to filter. Replace with real projects.
PROJECTS = [
    ("placeholder-project-1", "health"),
    ("placeholder-project-2", "education"),
    ("placeholder-project-3", "community"),
]


def projects():
    areas = dict(FOCUS_AREAS)
    main = page_title(
        "Projects",
        "Our projects and publications will be listed here.",
    )
    checks = "".join(
        f'<label class="check"><input type="checkbox" value="{key}"> {label}</label>'
        for key, label in FOCUS_AREAS
    )
    cards = ""
    for number, (slug, area) in enumerate(PROJECTS, start=1):
        cards += (
            f'<li data-area="{area}"><div>'
            f'<h2>{ph(f"Project title {number} to be added")}</h2>'
            f'<p class="summary">{ph("One-sentence summary of the project to be added")}</p></div>'
            f'<div><p><span class="tag">{areas[area]}</span></p>'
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


def project_page(number, area):
    areas = dict(FOCUS_AREAS)
    main = page_title(
        ph(f"Project title {number} to be added"),
        ph("One-sentence summary of the project to be added"),
    )
    main += row("The question", "", f"<p>{ph('What the client wanted to find out, and why it mattered')}</p>")
    main += row("What we did", "", f"<p>{ph('The approach taken and who was involved')}</p>")
    main += row("What we learned", "", f"<p>{ph('The main findings: what worked, for whom, and why')}</p>")
    main += row(
        "Publications",
        "",
        f"<p>{ph('Link to the report, if it can be shared publicly')}</p>"
        f'<p><span class="tag">{areas[area]}</span></p>'
        '<p><a href="../projects.html">Back to all projects</a></p>',
    )
    return layout(f"Project {number}", main, current="projects.html", prefix="../")


def media():
    main = page_title(
        "Media and events",
        "Talks, events, articles and interviews featuring our team will be listed here.",
    )
    events = "".join(
        "<li><div>"
        f'<h3>{ph(f"Event {n} title to be added")}</h3>'
        f'<p class="summary">{ph("Short description of the event and who is speaking")}</p></div>'
        f'<div class="meta"><p>{ph("Date")}</p><p>{ph("Place, or online")}</p><p>{ph("Link to the event")}</p></div></li>'
        for n in (1, 2, 3)
    )
    items = "".join(
        "<li><div>"
        f'<h3>{ph(f"Article, video or podcast {n} title to be added")}</h3>'
        f'<p class="summary">{ph("Short description")}</p></div>'
        f'<div class="meta"><p>{ph("Publication or channel")}</p><p>{ph("Date")}</p><p>{ph("Link")}</p></div></li>'
        for n in (1, 2, 3)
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

    main = page_title(
        "Contact",
        "Get in touch to discuss a project, propose a collaboration or ask a question.",
    )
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
{group("My area is", "area", [label for _, label in FOCUS_AREAS])}
{group("I am interested in", "service", SERVICES)}
<label class="field full">How can we help? <textarea name="message"></textarea></label>
<div class="full"><button class="btn" type="submit">Send message</button></div>
<p class="notice full" data-form-result hidden tabindex="-1"><strong>Your message was not sent.</strong> This form is not connected yet. Please email us at {email_html()} instead.</p>
</form>
</div></section>
"""
    return layout("Contact", main, current="contact.html")


def diversity():
    main = page_title(
        "Diversity, equity and inclusion",
        "We are a globally diverse team, and we want that to show in how we work as well as in who we are.",
    )
    main += row(
        "Our commitments",
        "",
        f'<div class="ph-block"><p><strong>Placeholder.</strong> The team’s commitments on diversity, equity and inclusion will be written here once they have been agreed.</p></div>',
    )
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
    for number, (slug, area) in enumerate(PROJECTS, start=1):
        pages[f"projects/{slug}.html"] = project_page(number, area)

    for relative, content in pages.items():
        target = OUT / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
    # Tells GitHub Pages to serve the files exactly as they are.
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Wrote {len(pages)} pages to {OUT}")


if __name__ == "__main__":
    main()
