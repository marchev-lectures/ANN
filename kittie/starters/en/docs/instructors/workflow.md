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
- **About the author:** `docs/about.md` (+ photo in `docs/assets/img/`). The
  publication list fills itself; the “How to cite” box comes from
  `mkdocs.yml` → `extra.publication` (publisher, edition, year, ISSN, DOI).

## Running notebooks on GitHub

Mark notebooks with `execute: true`, list the packages they need in
`requirements-notebooks.txt`, then **Actions → “Изпълни тетрадките” → Run
workflow**. Outputs are saved into the notebooks and the site republishes.
