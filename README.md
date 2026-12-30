# Obsidian Notes

Public notes site, published from Obsidian with the Enveloppe plugin and served by GitHub Pages.

Live site: https://mritunjay28.github.io/obsidian-notes/

Only notes with `share: true` in their front matter are published into `content/`.

## How the site is built

GitHub Pages serves this repository as plain static files (`.nojekyll`), so the HTML is
committed. `build.py` turns `content/**/*.md` into the pages:

```
content/**/*.md  ->  build.py  ->  index.html, s/<subject>/, n/<subject>/<note>/,
                                    study-orders/, coverage/, review-register/, search.json
```

- `.github/workflows/build.yml` runs `build.py` on every push that touches `content/` and
  commits the result, so publishing from Obsidian still updates the site by itself.
- Build locally with `pip install markdown==3.10.3 && python3 build.py`.
- Old `/content/...` URLs are kept alive by redirect stubs that `build.py` writes next to
  each note.
- `build.py` also generates the pages the notes link to but which have no markdown file:
  `00 Study topic orders`, `Fresher SDE coverage review - 2026-12-30` and
  `Non-DSA review register`.
