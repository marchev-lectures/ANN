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

## Create a new course from this template (≈ 10 minutes)

1. **New repository:** at the top of this repository press **Use this template →
   Create a new repository**.
   - *Owner:* e.g. **marchev-lectures** (or your own account)
   - *Repository name:* short, e.g. `risk` → the site will be `https://<owner>.github.io/risk/`
   - *Visibility:* **Public** (GitHub Pages is free for public repositories)
   - → **Create repository**
2. **Clone it** to your computer and enter the folder:
   ```bash
   git clone https://github.com/<owner>/risk.git
   cd risk
   ```
3. **Set up the course:**
   ```bash
   ./main.sh init
   ```
   It asks for the **language** (bg/en), **title**, **author**, **GitHub
   repository** (`<owner>/risk`) and — optionally, Enter skips it — your **ORCID**. The first run
   creates `.venv` and installs everything. It writes the title and addresses
   into `mkdocs.yml`, puts in the starter course of the chosen language, creates
   `CITATION.cff` / `.zenodo.json`, and moves this README to `.kittie/`
   (the course gets its own `README.md`).
4. **Appearance (optional):** `./main.sh brand --color "#00695c" --logo logo.png`
   (or the dashboard → *Appearance*) and fill in `docs/about.md`.
5. **Preview:** `./main.sh` → *Site preview* → *open*.
6. **Publish:** `./main.sh` → **Check and publish** (or
   `git add -A && git commit -m "Initial course site" && git push`).
7. **Turn on GitHub Pages** in the new repository (once):
   **Settings → Pages → Build and deployment → Source: GitHub Actions**, then
   **Actions → “Публикуване на сайта” → Run workflow**. After ~2 minutes the
   site is at `https://<owner>.github.io/risk/`.

From then on: add materials and press **Check and publish** in `./main.sh`.

> **Without GitHub templates:** unzip `kittie-<version>.zip` into a new folder,
> run steps 3–5, then `git init -b main`, `git remote add origin
> https://github.com/<owner>/<name>.git`, commit and `git push -u origin main`,
> and step 7.

> This template repository itself is never published to Pages — only the
> courses created from it.

## Everyday use

| You want to… | Do |
|---|---|
| add a lesson, case, PDF, Flash, notebook | drop it into `docs/<type folder>/` → *Check everything* creates a draft catalog entry |
| add a presentation | drop a `.pptx` → it becomes an editable `.md` page (original deleted) |
| add a video / external resource | an entry in `catalog.yml` with `url:` |
| design curricula and the map | `./edit-map.sh` (or the dashboard) |
| unlock material during a course | GitHub → *Actions → “Отключи материал”* |
| run notebooks on GitHub | `execute: true` → *Actions → “Изпълни тетрадките”* |

The full instructor guide (bg/en) is in the `guide/` folder of every course
and opens from the dashboard (`./main.sh` → **Guide**). It is **not**
published on the course website; students get a short **Help** page instead.

## Citation and DOI

`./main.sh init --orcid 0000-…` writes `CITATION.cff` (GitHub shows *Cite this
repository*) and `.zenodo.json`. Connect the repository on
[zenodo.org](https://zenodo.org) (*Log in with GitHub → GitHub → switch the
repository on*); every **GitHub Release** then gets a free, permanent **DOI**.
Every release gets its own **version DOI**; Zenodo also creates one **concept
DOI** for all versions, which always resolves to the latest — that is the one
to put on the site. Find it on the Zenodo record page, right column, under
*Versions*: “Cite all versions? You can cite all versions by using the DOI …”
(it is usually the number just below the first version's DOI). Put the concept
DOI (and an ISSN, if you register one) into `mkdocs.yml` → `extra.publication`
and into `CITATION.cff` — it appears in the footer of every page and in the
citation box.

## ISSN (Bulgaria)

A course site can get an **ISSN** as a continuing online publication. In
Bulgaria ISSNs are assigned **free of charge** by the **National ISSN Agency**
at the National Library “St. St. Cyril and Methodius” (room 72, 88 Vasil Levski
Blvd., Sofia 1037; e-mail **issn@nationallibrary.bg**):
[information](https://www.nationallibrary.bg/www/uslug/%d0%bd%d0%b0%d1%86%d0%b8%d0%be%d0%bd%d0%b0%d0%bb%d0%bd%d0%b0-%d0%b0%d0%b3%d0%b5%d0%bd%d1%86%d0%b8%d1%8f-%d0%b7%d0%b0-issn/) ·
[registration form](https://nationallibrary.bg/wp/wp-content/uploads/2017/04/formaISSN.doc).
Send the form plus the publisher's registration (the EIK is enough for
companies in the Commercial Register); assignment takes up to 5 working days.
Online publications must already be live with at least 5 materials. Kittie
covers the requirements: publisher and editors (`extra.publication`,
`authors.yml`), place (city, country in every footer), a permanent title
(`site_name`), publication dates (`date:` on catalog units), a stable URL and an
archive (GitHub history + Zenodo versions). Then put the number into
`extra.publication.issn`. Other countries: see your national ISSN centre at
[issn.org](https://www.issn.org/).

## Updating Kittie in an existing course

Copy from a newer Kittie (your content is untouched): `hooks/`, `overrides/`,
`scripts/`, `docs/assets/` (keep your `brand.css`, logo and photo),
`.github/workflows/`, `main.sh`, `preview.sh`, `edit-map.sh`,
`requirements*.txt`, `VERSION`, `.kittie/`. Then `./main.sh check`.

## Structure

```
main.sh, preview.sh, edit-map.sh   entry points (create .venv themselves)
catalog.yml   units · paths/*.yml curricula · map.yml positions · courses.yml runs
docs/         content + docs/about.md (authors) + docs/help.md (help for students)
guide/        instructor guide (bg, en) — opened from the dashboard, not published
hooks/ overrides/ scripts/ docs/assets/   the Kittie engine
.github/workflows/  publish · unlock · run notebooks
.kittie/      starter courses (bg, en) and this README after init
```
