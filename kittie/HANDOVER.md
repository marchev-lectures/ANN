# Kittie — developer handover

State as of 2026-12-08 · version 1.0.0 · author Angel Marchev, Jr. · MIT.

## What Kittie is
A bilingual (bg/en) platform that turns a folder of teaching materials into a
course website on GitHub Pages (MkDocs 1.6 + Material 9.7, one Python hook,
plain JS). Distributed as the **private template repository
`angel-marchev/kittie`** (marked *Template repository*) and as
`dist/kittie-<VERSION>.zip`.

## Where the source lives — important
Kittie is **developed inside the ANN course repo** (`marchev-lectures/ANN`,
local `~/Documents/uchebni/AI/ann_materiali/ANN-lectures-git`). The template
repo is **generated**, never edited by hand:

```bash
cd ANN-lectures-git
python scripts/make_kittie.py ../kittie-repo     # also builds dist/kittie-<VERSION>.zip
cd ../kittie-repo && git fetch && git add -A && git commit -m "…" \
  && git -c credential.helper= -c credential.helper='!gh auth git-credential' push
```
`make_kittie.py` wipes the target folder (except `.git`) and rebuilds it.

### What goes into the distribution (`FRAMEWORK` list in make_kittie.py)
`hooks/ overrides/ scripts/ docs/assets/ guide/ templates/ .github/workflows/
main.sh preview.sh edit-map.sh requirements*.txt .gitignore VERSION LICENSE`
plus, from ANN's `kittie/` folder:
- `kittie/starters/bg`, `kittie/starters/en` → `.kittie/starters/<lang>` (example
  course: authors.yml, catalog.yml, courses.yml, map.yml, paths/example.yml,
  docs/index.md, about.md, help.md, lessons/example-lesson.md, README.md
  with `{{TITLE}} {{AUTHOR}} {{DESCRIPTION}} {{SITE_URL}} {{REPO}}` tokens);
  the bg starter is also copied to the root so the kit builds as-is
- `kittie/README.md`, `kittie/README.bg.md` → root (product READMEs, contain the
  marker `<!-- kittie-product-readme -->`)
- `kittie/HANDOVER.md` (this file) → `.kittie/HANDOVER.md`
- `mkdocs.yml` from ANN with site fields and `extra.publication` neutralised.

## How a course is created
Use this template → clone → `./main.sh init` (asks language, title, author,
repo `owner/name`, optional ORCID; flags `--publisher --city --country`).
`init`: moves product READMEs to `.kittie/`, applies the starter of the chosen
language (only if content is still `example-*`), sets `theme.language` and
search lang, writes site fields, tokens, `CITATION.cff`, `.zenodo.json`.
Then publish and set *Settings → Pages → Source: GitHub Actions*.
`deploy.yml` is skipped in template repos (`github.event.repository.is_template`).

## Engine map
- `hooks/catalog.py` — MkDocs hook: on_config (validate, visibility, nav,
  i18n, footer data), on_files (hide unpublished, generate pages: map,
  curricula/, runs/, type indexes, tags, preview pages, pptx fallback, notebook
  slides), on_page_markdown (placeholders, skips fenced code), on_page_context
  (unit info box, prev/next contexts, related, edit URLs).
- `hooks/annlib.py` — CourseData, steps & unlocking (`unlocked_in`,
  `run_unlocked`, `published`, `hidden_files`), hidden-unit stripping,
  similarity layout (`similarity`, `auto_positions`, placement of new units
  near similar ones), `global_model` (shared map JSON), media detection
  (`video_embed`, `preview_embed`, `media_kind`, `page_src`, `is_external`),
  `publication_type()` (type with `role: publications`).
- `hooks/i18n.py` — `S` (site strings), `JS` (browser strings → `window.KITTIE_I18N`),
  `TOOL_EN` (Bulgarian→English phrase table for tools, applied by `tr()`),
  `lang_of(root)`. **Add new UI text here in both languages.**
- `hooks/pptx2md.py` — PPTX → Markdown (used by `scripts/pptx_to_md.py` and as
  in-memory fallback).
- Templates: `overrides/main.html`, `partials/unit-box.html`, `partials/copyright.html`.
- JS/CSS: `docs/assets/js/{curriculum-map,progress,present,sidebar-toggle,pdf-preview,flash-player,mathjax-config}.js`,
  `docs/assets/css/{site,brand}.css`, vendored cytoscape + pdf.js; Ruffle via CDN
  (`extra.ruffle_url`).
- Tools: `scripts/main.py` (check/publish/init/brand; Bulgarian messages
  translated via `tr`), `dashboard.py` + `dashboard/index.html` (incl. guide
  viewer `/guide/<page>`), `map_editor.py` + `map_editor/` (shared map editor),
  `unlock.py`, `run_notebooks.py`, `pptx_to_md.py`, `make_kittie.py` (excluded
  from the kit).
- Guide (not published on sites): `guide/bg`, `guide/en` — index, workflow,
  adding-units, designing-curricula, running-a-course, teaching-modes,
  publishing (ISSN/DOI, Bulgaria example + form link), catalog-reference.
  Order in `GUIDE_ORDER` (dashboard.py).

## Feature list (for docs/marketing)
Units catalog; curricula by concept; shared similarity map with coloured
routes, legend, next-step glow; Done ✓ progress (localStorage per site);
presentation mode; side-panel toggle; gradual unlocking per course run (Actions
button); hidden units vanish everywhere; PDF.js/Drive/YouTube/Vimeo/Flash
embeds; PPTX → editable md; notebooks with Colab + run on GitHub; multiple
authors; footer with publisher/city/country/year/ISSN/DOI; colophon & citation;
student Help page; instructor guide in dashboard; branding (colour, logo);
bilingual bg/en; dashboard + single `main.sh`.

## Conventions / gotchas
- Python 3.9 locally; keep code 3.9-compatible. `mkdocs<2`.
- Test changes on a fresh unzip: `init --lang en` and `--lang bg`, then
  `scripts/main.py check --offline` and a build; confirm no Bulgarian leaks into
  an English site.
- Restart the preview after hook changes. Fetch before every push.
- Keep the kit generic: no ANN content, names, DOI or publisher in the dist.

## Open ideas
- Edition export (PDF/EPUB with colophon); dashboard form for publication data.
- Automated "update Kittie in an existing course" command (now manual copy).
- Make the repo public → Zenodo DOI for Kittie itself; English versions of the
  remaining Bulgarian-only tool messages beyond the phrase table.
- Move Kittie development into its own repo if ANN-coupling becomes a burden.
