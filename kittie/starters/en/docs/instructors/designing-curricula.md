# Designing a curriculum

All units placed in any curriculum share **one map**; similar units sit close
together (shared topics, type, level, direct links). Each **curriculum is a
coloured path** through that space; the legend under the map shows its title
and description. Curricula are by **concept**, not by audience.

```yaml
# paths/applied.yml
id: applied
title: Applied neural networks
order: 2
level: intermediate
description: >
  Shown in the legend and on the home page.
color: "#e53935"
modules:                       # module and step order = path and unlocking order
  - title: Basics
    steps: [bug-brain, tf-playground]
    optional: [activation-demo]          # dashed
  - title: Team project
    steps:
      - choose: [project-1, project-2]   # branch: learners pick one
edges: [[bug-brain, activation-demo]]    # extra arrows (dotted)
hide_edges: []
```

Positions in the map are stored in `map.yml`.

## Visual editor

`./edit-map.sh` (or the dashboard) opens the shared map:

| Action | How |
|---|---|
| New curriculum | “＋ New curriculum” → identifier + title → Create |
| Title, description, colour, level, order | fields of the curriculum card |
| Add a unit | “Add a unit” — as a step or as optional |
| Branch (choice) | “＋ alternative” under a step |
| Move a unit on the map | drag it (shared by all curricula) |
| Automatic layout | ✨ Arrange by similarity |
| New / delete arrow | ➜ Arrow, click start then end / right-click the arrow |
| Save | 💾 Save (Ctrl+S) — writes `map.yml` and `paths/*.yml`, comments kept |
