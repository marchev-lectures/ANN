# Adding a unit

A **learning unit** is anything learners work with: a lesson, exercise, case
study, project, demo, resource or publication. Each unit is a few lines in
`catalog.yml`. Easiest: drop the file into its folder and press **Check
everything** — a draft entry is created for you.

```yaml
  - id: activation-functions          # unique, latin letters, dashes
    title: Activation functions
    type: lesson                      # lesson | exercise | case | project | demo | resource | publication
    level: beginner                   # beginner | intermediate | advanced
    topics: [basics]
    file: lessons/activation-functions.md   # OR url: https://...
    time: 45 min
    summary: Why a neuron needs non-linearity.
    goals: [Compare sigmoid, tanh and ReLU]
```

## Formats

| File / link | Becomes |
|---|---|
| `.md` | a page (formulas, Mermaid diagrams, admonitions) |
| `.ipynb` | a notebook page with outputs + **Open in Colab** + download |
| `.pdf` | a page with an inline PDF viewer (works on phones) |
| `.pptx` | converted once into an editable `.md` page (one `##` per slide) |
| `.swf` | Flash animation played with **Ruffle** (Rust emulator) |
| YouTube / Vimeo `url:` | an embedded video player |
| Google Drive `url:` | an embedded preview |
| any other `url:` | a page with an **Open ↗** button (`embed: true` to embed) |

## Media inside a page

```markdown
![Description](my-lesson/picture.png){ style="width:50%" }
<!-- video https://www.youtube.com/watch?v=aircAruvnKk Caption -->
<!-- flash ../demos/perceptron.swf 800x600 -->
```

`videos: [url, ...]` embeds videos on any unit's page; `related: [id, ...]`
links units in both directions (e.g. a paper and its case study).

## Copyright

The repository is public — upload only your own work or openly licensed files;
link to books instead of copying them.
