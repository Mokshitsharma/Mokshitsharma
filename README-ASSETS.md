# README assets

| File | What it is |
|---|---|
| `assets/hero.svg` | The name, with the photo popping up beside it |
| `assets/graph.svg` | The last year of contributions as blue boxes, redrawn every day by `.github/workflows/graph.yml` |
| `assets/<project>.svg` | A project picture in a metal frame |
| `scripts/graph.py`, `scripts/letters.json` | What the daily job uses to draw the graph |

Every picture carries its own images and outlined text, because GitHub does not load files or fonts from inside an SVG.
