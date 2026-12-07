<!-- kittie-product-readme -->
# 🐱 Kittie — course websites for teachers

**Kittie** turns a folder of teaching materials into a modern course website on
GitHub Pages — in **English** or **Bulgarian**.

- **Learning units** — lessons, exercises, case studies, projects, demos,
  resources, publications — described in one `catalog.yml`
- **Curricula by concept** and a **shared visual map** with coloured paths,
  a legend and “what's next” highlighting
- **Presentation mode** for class, **Done ✓** progress for self-study
- **Gradual unlocking** per course run (button in GitHub Actions)
- **PowerPoint → editable pages**, inline **PDF**, **YouTube/Vimeo**, **Flash** (Ruffle)
- Jupyter **notebooks** with *Open in Colab*, optional execution on GitHub
- **About the author** page, **citation** box (ISSN/DOI), `CITATION.cff`, Zenodo-ready
- **One script, one dashboard** — check, convert, preview, edit the map, publish

Version: see `VERSION` · Author: Angel Marchev, Jr. · License: MIT ·
Български: [README.bg.md](README.bg.md)

## Requirements

Linux or macOS (Windows: WSL), **Python 3.9+**, **git**, a **GitHub** account.

## Create a new course (≈ 10 minutes)

1. **Get Kittie:** on GitHub press **Use this template → Create a new
   repository** (choose the owner, e.g. your organisation), then clone it —
   or unzip `kittie-<version>.zip` into a new folder.
2. **Enter the folder** and set up the course:
   ```bash
   ./main.sh init            # language (bg/en), title, author, GitHub repository, ORCID
   ```
   The first run creates `.venv` and installs everything. This README moves to
   `.kittie/README.kittie.md`; the course gets its own `README.md`.
3. **Appearance (optional):** `./main.sh brand --color "#00695c" --logo logo.png`
   and fill in `docs/about.md`.
4. **Preview:** `./main.sh` → *Site preview* → *open*.
5. **First publish** (skip `git init`/`remote` if you used *Use this template*):
   ```bash
   git init -b main
   git remote add origin https://github.com/<account>/<name>.git
   git add -A && git commit -m "Initial course site"
   git push -u origin main
   ```
6. **Turn on GitHub Pages** (once): *Settings → Pages → Source: **GitHub
   Actions***, then *Actions → “Публикуване на сайта” → Run workflow*.
   The site is at `https://<account>.github.io/<name>/`.

From then on: `./main.sh` → **Check and publish**.

## Everyday use

| You want to… | Do |
|---|---|
| add a lesson, case, PDF, Flash, notebook | drop it into `docs/<type folder>/` → *Check everything* creates a draft catalog entry |
| add a presentation | drop a `.pptx` → it becomes an editable `.md` page (original deleted) |
| add a video / external resource | an entry in `catalog.yml` with `url:` |
| design curricula and the map | `./edit-map.sh` (or the dashboard) |
| unlock material during a course | GitHub → *Actions → “Отключи материал”* |
| run notebooks on GitHub | `execute: true` → *Actions → “Изпълни тетрадките”* |

Full guides are on each course site under **For instructors**
(`docs/instructors/`).

## Citation and DOI

`./main.sh init --orcid 0000-…` writes `CITATION.cff` (GitHub shows *Cite this
repository*) and `.zenodo.json`. Connect the repository on
[zenodo.org](https://zenodo.org) (*Log in with GitHub → GitHub → switch the
repository on*); every **GitHub Release** then gets a free, permanent **DOI**.
Put the DOI (and an ISSN, if you register one) into `mkdocs.yml` →
`extra.publication` — it appears in the citation box on the author page.

## Updating Kittie in an existing course

Copy from a newer Kittie (your content is untouched): `hooks/`, `overrides/`,
`scripts/`, `docs/assets/` (keep your `brand.css`, logo and photo),
`.github/workflows/`, `main.sh`, `preview.sh`, `edit-map.sh`,
`requirements*.txt`, `VERSION`, `.kittie/`. Then `./main.sh check`.

## Structure

```
main.sh, preview.sh, edit-map.sh   entry points (create .venv themselves)
catalog.yml   units · paths/*.yml curricula · map.yml positions · courses.yml runs
docs/         content + docs/instructors (guides) + docs/about.md
hooks/ overrides/ scripts/ docs/assets/   the Kittie engine
.github/workflows/  publish · unlock · run notebooks
.kittie/      starter courses (bg, en) and this README after init
```
