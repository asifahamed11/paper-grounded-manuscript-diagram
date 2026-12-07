# From method to editable figure

Use this path for a sequence, parallel workflow or decision branch with explicit relationships. Keep a manuscript caption separate from labels inside the figure. Set the final physical width first so that typography is measured for the size the reader sees.

## Run the example

Use a local Python environment with Matplotlib and Pillow. The same environment can install the optional PDF helper from `requirements-optional.txt`.

```sh
python scripts/plan_diagram.py --doctor
python scripts/plan_diagram.py templates/review-selection-method.json --output-dir demo --drawio --require-sources
```

Open `demo/method-print-size.png`, `demo/method.drawio` and `demo/method-qa.json`. The screening example is an excerpt of study selection in the database and register path in [Page et al. (2021), Fig. 1](https://www.bmj.com/content/372/bmj.n71), with reporting details from [item 16a](https://www.bmj.com/content/372/bmj.n160). The layout is an original adaptation for teaching. A completed review supplies its own counts, reasons and identification stages. For an official PRISMA form use the [PRISMA flow-diagram templates](https://www.prisma-statement.org/prisma-2020-flow-diagram).

## Describe your method

| Input | What to supply |
|---|---|
| `title`, optional `description` | Identify the figure and describe its reading order or links. |
| `canvas.width_pt` | Intended figure width in points. At 72 points per inch, 252 points equals 3.5 inches. The planner calculates height. |
| `nodes` | Stable `id`, visible `label`, optional `detail`, and a [role-based shape](scientific-shapes.md) (including `cuboid`, `pyramid`, `token_strip`, `layer` for model architectures). Run `--list-shapes` for the planner's 16 automatic shapes. |
| `edges` | Links with `from` and `to` ids. Add `label` for an explicit branch choice. Preserve `arrow`, `style` and `meaning` from the method. Optional `color` helps a reader follow a distinct route. |
| Optional `lanes` | Name lanes in left-to-right order and set each node's `lane`. This keeps a method track aligned over several ranks. |
| Optional `direction` | Use `vertical`, `horizontal` or `auto`. Auto uses a horizontal layout only when short ranks and measured labels fit. |
| Optional `icons` | One prepared local PNG with `id`, `path`, `node` and `alt` per destination. Candidate size is `size_pt` with optional explicit `placement`. |
| Optional `math` | Set `"math": true` (on canvas, node or edge) or use inline `\( ... \)` to render mathematical formulas without external LaTeX dependencies. |
| Optional `sources`, `source_refs` | Put the document or code identity and locator beside the stages and links they support. |

The planner measures wrapping and sizes nodes for the requested font. It lays out adjacent tiers of an acyclic workflow, skip-rank DAG corridors, and cyclic feedback loops with outer return routes. Ranks can hold branches, aligned lanes, or horizontal left-to-right pipelines with vector icons and labels. Branch labels are dynamically spaced to prevent overlap with connector lines and nodes. Use `--drawio`, `--tiff`, `--eps`, or `--profile` (e.g. `ieee-single`, `springer-lncs`, `plos-one`) to generate matching manuscript exports. A geometry error includes the attempted specification for revision. The CLI tries bounded alternatives such as input order or a different skip
corridor. Use `--fixed-width` to enforce the requested physical width. For dense methods, `--compare-layouts` compares feasible candidates at that width. It prioritizes fewer crossings, fewer spacing advisories, shorter links and lower height, in that order. Inspect the result against the reader checks.
Check the attempted JSON and diagnostics when none of the candidates pass.
Preserve the relationships while rerouting or splitting the figure into
linked panels.

If a draft already has `box` for each node and `points` for each edge, use `render_diagram.py` directly to retain the layout.

## Trace content and design choices

Each `sources` record needs an `id`, `title` and `locator`. Optional `kind` distinguishes `method`, `figure`, `dataset`, `code` and `asset`. Use `source_refs` on a node or edge to name the records that support it. Record a paper's DOI or public URL when applicable. For style references add the actual figure locator and the specific convention adopted.

`--require-sources` requires method, code, or dataset references on
substantive nodes, edges, annotations and legend items. Set `role: "presentation"` on a heading or key that only explains the display. A figure precedent can supply a design cue.
Check the study locators for the operation, numbers, and direction of flow.

For a new design use `--require-design-review` and a record like this:

```json
{
  "design_review": {
    "reader_question": "How does a feature reach the decoder?",
    "checks": [
      {
        "question": "Can a reader follow the skip connection?",
        "relationship": true,
        "elements": ["edges:scale-to-decoder"]
      }
    ],
    "precedents": [
      {
        "source": "paper-a",
        "observation": "Offset feature planes lead into a distinct skip route.",
        "decision": "Show the level tensor and draw its edge to the decoder.",
        "elements": ["nodes:features", "edges:scale-to-decoder"],
        "shapes": [
          {
            "id": "offset-planes",
            "form": "Stack of offset rectangles",
            "role": "Encoder-level features",
            "location": "Fig. 2(b), encoder output"
          }
        ]
      }
    ],
    "shape_choices": [
      {
        "shape": "tensor",
        "nodes": ["features"],
        "from_shapes": [{"source": "paper-a", "shape": "offset-planes"}],
        "reason": "The method returns a named feature tensor at this level."
      }
    ]
  }
}
```

Element IDs use the collection name followed by the element ID, as in
`nodes:encoder` or `edges:scale-to-decoder`. For a relationship check, draw and
name an edge. For a reviewed precedent that was omitted, use
`omission_reason` in place of `elements`. An empty precedent list is valid
for a local CLI example or an incomplete draft. A shape choice names one or
more nodes with the chosen shape and study role. List any borrowed conventions by source ID
and observed shape ID. Use `--require-shape-review` to validate coverage in a
new figure. [Shape inventory and placement](scientific-shapes.md)

`--require-paper-figures` counts distinct figure inspections reported as `published`. Its default minimum is five. With either review flag, the gate checks the mapped design decisions for those figures. The receipt lists candidates, inspections and reported published papers as distinct counts. Verify the publication status and the figure before recording an inspection.

## Prefer a clean starting composition

Choose `okabe-ito` (default) for vibrant colorblind-safe Okabe–Ito figures, `nature-editorial` or `tol-muted` for muted/Oxford alternatives, or `print-mono` for grayscale. Set `style.theme` or pass `--theme`. Use labels, shapes or dash patterns to carry meaning. Inspect the actual print-size figure, then try `--topology-preview` to see whether the paths remain clear with the labels hidden.

Compare the full composition at the intended width. Keep room between parallel branches, around arrowheads and near branch labels. Choose the layout that reads most naturally, even if another candidate has a higher occupancy fraction.

For prepared icons the planner compares title, side and top arrangements using measured title and detail lines and the required height. The QA receipt records the options and the chosen placement. Inspect optical spacing and recognisability at print size. Use the existing manual positions for an intentional override.
