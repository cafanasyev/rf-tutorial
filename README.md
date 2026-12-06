# RF, explained with simulators

Short lessons on radio and software-defined radio, with interactive simulators that run
offline in the browser. Lessons are written in markdown; a small script builds the static site.

## Build and open
```bash
python3 -I tools/build.py          # builds site/
python3 -I tools/build.py --watch  # rebuilds on every save
```
Then open `site/index.html`, or serve it: `python3 -m http.server -d site 8000`.
No dependencies beyond Python 3.

## What's inside
```
content/en/*.md            lessons in English (front matter: title, lede, short, card)
content/uk/*.md            the same lessons in Ukrainian, block for block
content/<lang>/figures/    figures with photos and drawings, placed with {{figure name}}
widgets/                   one simulator per page, placed with {{widget name | title}}
assets/                    theme, images and page scripts
tools/build.py             markdown -> site/, checks that both languages match
tools/make_uk_widgets.py   translations for the Ukrainian simulators (run by build.py)
tools/screenshot.py        screenshots every built page and reports console errors
archive/                   the original full tutorial (lesson 1 in Russian, lessons 2–4)
site/                      generated; not edited by hand
```

## Checking pages
```bash
pip install playwright && python -m playwright install chromium
python tools/screenshot.py --width 380
```

The simulators are simplified models built for intuition, not measurement tools.
