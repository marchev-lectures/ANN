# Running a course

A **course run** is one delivery of a curriculum (e.g. “Spring 2027”).
Several runs can go on in parallel, each with its own switch.

```yaml
# courses.yml
gated: false     # false = open library; true = curriculum units appear only when unlocked
runs:
  - id: applied-2027-spring        # page /runs/applied-2027-spring/
    title: Applied — spring 2027
    path: applied
    unlocked: 0                    # THE SWITCH: number of open steps
    extra: []                      # single units unlocked out of order
    active: true
```

With `gated: true`, a curriculum unit is published only if an active run has
unlocked it; locked units show as “🔒 title” so learners see what is coming.
`hidden: true` in the catalog removes a unit completely.

## Unlocking

- **GitHub button** (also from the phone): **Actions → “Отключи материал” →
  Run workflow** → course id + action (`next`, `prev`, `set`, `module`,
  `unit`, `activate`, `deactivate`).
- **Locally:** `python scripts/unlock.py --run applied-2027-spring --next`.

The repository is public: locked files are not on the site but can be found on
GitHub — do not put exam solutions there.
