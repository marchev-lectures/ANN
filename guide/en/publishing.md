# Publishing and registration (ISSN, DOI)

A Kittie course site is an **online publication**: publicly available, updated
with no planned end, under a permanent title — so it can be registered as an
official publication.

| Identifier | Purpose | Cost | Issued by |
|---|---|---|---|
| **ISSN** | continuing resources — journals, series and **updating online resources** | free | the national ISSN centre of the publisher's country |
| **DOI** | persistent link and citation of a specific version/edition | free (Zenodo) | Zenodo (or Crossref, DataCite, …) |
| ISBN | finished publications (books) only — not an updating website | — | the national ISBN agency |

## ISSN in general

ISSNs are assigned by the ISSN Network: the **International Centre** in Paris
and **national centres**. Apply to the centre of the country where the
**publisher** is registered; where there is none, to the International Centre.
List of centres: [issn.org](https://www.issn.org/) → *ISSN National Centres*.

### Requirements for online resources (ISSN standard)

The resource must **already be published** (no ISSN in advance) and have:

| Requirement | How Kittie covers it |
|---|---|
| mainly textual, editorial content | lessons, case studies, articles, publications |
| an identified publisher and editorial responsibility (usually more than one person) | `extra.publication.publisher` in `mkdocs.yml` + the authors in `authors.yml` |
| place of publication (at least city and country) | `city`, `country` — in every page footer |
| a permanent, recognisable title | `site_name` in `mkdocs.yml` |
| publication dates of the materials (or issue numbering) | `date:` on catalog units (📅 in the info box) |
| a valid, stable URL leading to all content | `site_url`; notify the centre if it changes |
| full text and a maintained archive | the site + GitHub history + Zenodo versions |
| subject-oriented content or audience | a course on a topic |

A minimum amount of content is usually required (e.g. at least 5 materials).

### Steps

1. Publish the site; fill in `publisher`, `city`, `country` in `mkdocs.yml` →
   `extra.publication`, the authors in `authors.yml` and `date:` on materials.
2. Find your national ISSN centre (see above) and fill in its form.
3. Enter the number: `issn: "XXXX-XXXX"` in `extra.publication` — it appears in
   every footer, in “Publication details” and in the citation.
4. Notify the centre if the URL or title changes.

### Example: Bulgaria

National ISSN Agency at the National Library “St. St. Cyril and Methodius”,
room 72, 88 Vasil Levski Blvd., Sofia 1037; e-mail **issn@nationallibrary.bg** ·
[information](https://www.nationallibrary.bg/www/uslug/%d0%bd%d0%b0%d1%86%d0%b8%d0%be%d0%bd%d0%b0%d0%bb%d0%bd%d0%b0-%d0%b0%d0%b3%d0%b5%d0%bd%d1%86%d0%b8%d1%8f-%d0%b7%d0%b0-issn/) ·
[registration form](https://nationallibrary.bg/wp/wp-content/uploads/2017/04/formaISSN.doc).
Send the form plus the publisher's registration (the EIK suffices for
companies in the Commercial Register). Free; assigned within 5 working days;
online publications must already exist with at least one issue or 5 articles.

## DOI via Zenodo — free

1. Log in to [zenodo.org](https://zenodo.org) with GitHub → **GitHub** → switch
   the repository on (it must be public). `./main.sh init` already created
   `.zenodo.json` (metadata) and `CITATION.cff`.
2. Publish a **GitHub Release** (e.g. `v2027.1`, “Edition 2027”).
3. Zenodo archives it and issues a **version DOI**; with the first release it
   also creates a **concept DOI** for all versions (always resolves to the
   latest) — on the record page, right column, *Versions*: “Cite all versions?
   You can cite all versions by using the DOI …”.
4. Put the **concept DOI** into `extra.publication.doi` and `CITATION.cff`.

## Legal deposit

Many countries require publishers to deposit copies of their publications
(including electronic ones) with the national library — check this when you
apply for the ISSN.
