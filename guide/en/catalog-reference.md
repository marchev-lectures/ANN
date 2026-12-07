# catalog.yml reference

| Field | Required | Description |
|---|---|---|
| `id` | ✔ | unique identifier (latin letters, dashes) |
| `title` | ✔ | title on the site |
| `type` | ✔ | a key from `types:` |
| `level` | ✔ | a key from `levels:` |
| `file` / `url` | ✔ (one) | path under `docs/` (`.md`, `.ipynb`, `.pdf`, `.pptx`, `.swf`) or external address |
| `topics` | | tags for search and the Tags page |
| `time`, `summary`, `goals` | | shown in the info box |
| `date` | | publication date, e.g. `2027-02-15` (📅 in the info box; needed for an ISSN of online publications) |
| `links` | | extra links `[{title, url}]` |
| `videos` | | YouTube/Vimeo videos embedded on the unit page |
| `related` | | related units (shown both ways) |
| `assets` | | extra files shown/hidden with the unit |
| `preview` | | `false` = link only; or an embeddable URL |
| `embed` / `page` | | embed an external site / `false` = no own page |
| `width`, `height` | | Flash aspect ratio |
| `hidden` | | `true` = never published |
| `template` / `execute` | | notebook template / may be run on GitHub |

`levels:` and `types:` at the top of the file define the allowed values,
colours, map shapes and folders. The type with `role: publications` collects
the author's papers (PDFs in its folder appear automatically).
