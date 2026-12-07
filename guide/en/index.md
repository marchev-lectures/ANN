# Instructor guide

*This guide lives in the `guide/` folder of the repository and opens from the
dashboard (`./main.sh` → “Guide”). It is not published on the site — learners
get a “Help” page instead (`docs/help.md`).*

The site is generated from three kinds of files:

| File | Describes | Edit it when |
|---|---|---|
| `catalog.yml` | **what** each learning unit is — type, level, file or link | adding material |
| `paths/*.yml` | **how** units form a curriculum (map, modules, steps) | designing a curriculum |
| `courses.yml` | course **runs** and how many steps are unlocked | during a course |

Materials live in `docs/` (`lessons/`, `exercises/`, `case-studies/`,
`projects/`, `demos/`, `resources/`, `publications/`).

## In short

Work offline; **`./main.sh`** opens a dashboard that checks everything,
processes new files and publishes — see [Workflow](workflow.md).

```bash
./main.sh                    # dashboard: check, preview, map editor, publish
./preview.sh                 # local preview only
./preview.sh all             # preview including still-locked units
./edit-map.sh                # visual editor of the map and curricula
```

The scripts create `.venv` and install dependencies on first run (only
`python3` is needed). You can also edit files directly on GitHub (✏️) — the
site republishes in ~2 minutes.

## Guides

- [Workflow (./main.sh)](workflow.md)
- [Adding a unit](adding-units.md)
- [Designing a curriculum](designing-curricula.md)
- [Running a course](running-a-course.md)
- [Teaching and self-study](teaching-modes.md)
- [Publishing and registration (ISSN, DOI)](publishing.md)
- [catalog.yml reference](catalog-reference.md)
