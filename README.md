# Consultancy website

The website for a research and evaluation consultancy (name still to be decided).
It is a small set of plain web pages with no outside services: no tracking, no
outside fonts or scripts.

## How to view it

Open `docs/index.html` in a browser, or run this from the repository folder and
visit <http://localhost:8000>:

```
python3 -m http.server 8000 --directory docs
```

## What is in the repository

| Folder or file | Contents |
|---|---|
| `docs/` | The finished site, exactly as it is served online |
| `docs/assets/css/site.css` | Colours, fonts and spacing for every page (edited by hand) |
| `docs/assets/js/site.js` | The phone menu, the Projects filter and the contact form note |
| `docs/assets/fonts/` | Newsreader and Public Sans, both free under the SIL Open Font License |
| `content/site.json` | Every word the site shows. Normally changed through the website editor |
| `content/form.json` | How the editor labels each box (which words exist, their help text) |
| `tools/build_site.py` | Lays the words out as pages and writes the `.html` files |
| `tools/check_site.py` | Checks for broken links and lists the placeholders left to fill |

## How to change the words

**The usual way: the website editor.** It is a private web page with a labelled box
for every piece of text, a Preview button and a Publish button. Publishing rebuilds
the pages and saves the change here; the online site updates a minute or two later.
Each founder has their own private link to it.

**By hand**, if you prefer:

1. Edit `content/site.json`.
2. Rebuild and check:

```
python3 tools/build_site.py
python3 tools/check_site.py
```

3. Commit and push. The online site updates a minute or so later.

How the words are written:

- A value written entirely in `[square brackets]` is a placeholder. It shows on the
  site with a yellow dashed highlight so nobody mistakes it for a fact.
- In longer text, a blank line starts a new paragraph, lines starting with `- ` make
  a bullet list, and a web address (or `[words](address)`) becomes a link.
- To add a new kind of text to a page, add it to `content/site.json`, give it a box
  in `content/form.json`, and use it in `tools/build_site.py`.

## Placeholders

Anything on the site with a yellow dashed highlight in [square brackets] is a
placeholder for a fact that has not been supplied yet: the name, the contact
email, people, projects, clients, events and publications.
`python3 tools/check_site.py` prints the full list.

## Before the site is promoted

- Fill in the placeholders, above all the name and contact email.
- Connect the contact form to a real inbox, or remove it. It sends nothing today.
- Set `HIDE_FROM_SEARCH = False` in `tools/build_site.py` so search engines can
  list the site. Until then every page asks them to ignore it.
- If the repository is renamed, update `REPO_PATH` in both files in `tools/`.
