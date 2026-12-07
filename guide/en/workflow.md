# Workflow

Work **offline**; **one script** checks everything, processes new files and publishes.

```bash
./main.sh            # dashboard in the browser
./main.sh check      # all checks, no publishing (--offline: without GitHub)
./main.sh publish    # checks + commit + push (asks for confirmation)
./main.sh brand --color "#00695c" --logo logo.png   # menu colour and logo
```

**“Check everything”** runs, in order:

1. **git** — pulls changes from GitHub (unlock button, web edits).
2. **PPTX → pages** — every new `.pptx` becomes an editable `.md` page with
   its images; the original is deleted.
3. **New files → catalog** — files without an entry get a draft entry at the
   end of `catalog.yml` (check level and topics). PDFs in `publications/`
   appear automatically.
4. **Large files** — warning above 20 MB, error above 95 MB (GitHub refuses
   files over 100 MB).
5. **Notebooks** — warns about notebooks without saved outputs (templates for
   students: `template: true`).
6. **Site** — full strict build, exactly as on GitHub.

Publishing commits and pushes only if there are no errors.

## Appearance and the author page

- Colours and logo: dashboard → **Appearance**, or `./main.sh brand`.
- **About the authors:** one or several authors in `authors.yml` (name,
  position, institution, photo, bio, interests, ORCID, links); the page is
  `docs/about.md` and its publication list fills itself.
- **Publication details:** `mkdocs.yml` → `extra.publication` (publisher,
  city, country, year — `auto` = current year —, edition, ISSN, DOI, license)
  are shown **at the bottom of every page**, in the “Publication details”
  table and in the “How to cite” box.
- **Help for learners:** `docs/help.md` (menu “Help”).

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

## Running notebooks on GitHub

Mark notebooks with `execute: true`, list the packages they need in
`requirements-notebooks.txt`, then **Actions → “Изпълни тетрадките” → Run
workflow**. Outputs are saved into the notebooks and the site republishes.
