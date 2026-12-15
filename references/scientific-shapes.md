# Choose shapes from inspected figures

Start with the objects and operations in the user's method. Give each a role
that a reader needs to distinguish. Read the relevant papers' figures, captions,
and adjacent text for the visual conventions used to represent those roles.

## From observed shapes to placements

1. **Inventory each inspected figure.** List distinct forms, their role in that
   figure, and a precise panel or location. Include relevant outlines, symbol
   nodes and image tiles. Group repeats with the same form and role. Record a
   second observation when the same form means something different. Describe
   an unfamiliar form in plain language. Mark a role as unclear when the
   visible evidence cannot resolve it.
2. **Compare by meaning.** Across the inventories, find shapes that represent a
   similar role to an object or operation in the user's method. Check that the
   form stays recognizable at the target print size, works in grayscale, and
   fits the actual routes. Select the shape for each corresponding node. Reuse
   one convention wherever the role repeats. Explain a locally chosen shape
   when none of the observed forms fit the method.
3. **Record the placement.** In the editable JSON, store the inventory in each
   `design_review.precedents[*].shapes` and map your choices in
   `design_review.shape_choices`. The node's `source_refs` support its study role
   and its `from_shapes` entries identify the borrowed visual conventions.
   For a figure without discrete shapes, record `shapes: []` and a
   `shape_inventory_note` describing its visual structure.
4. **Compare at print size.** Ask the reader checks against the rendered figure.
   If a grid, stack or symbol makes adjacent routes hard to trace, revise its
   placement or use a labeled detail panel that preserves the relationships.
   Deliver a short per-figure inventory and explain the important placements.
   The editable JSON carries the full observations and reasons.

Use `--require-shape-review` with either CLI to check that each reviewed figure
has an inventory and that each method node has a shape choice. References must
resolve to an inventoried form and the choice must match the node's actual shape.
Include supplied paper figures you can inspect locally. For a CLI example or
incomplete draft with zero inspections, use an empty precedent list and
explain the choices from the method. The check validates
the record. The figure and its caption establish what the source shows.

## Native shapes by role

| Shape | Intended role and placement |
| --- | --- |
| `process` | Named stage, model block, or action in a workflow. |
| `data` | Dataset, repository, or persistent store. |
| `input` | Input or output crossing a stage boundary. |
| `decision` | Condition with explicitly labeled exits. |
| `terminator` | Start, end, or final handoff. |
| `header`, `group` | Section label or frame for a responsibility, panel, or scope. Set their positions in an explicit layout. |
| `tensor` | A tensor, feature stack, or pyramid level emitted by a stage. Offset planes leave space for a label or a level name. |
| `grid` | A schematic token/patch grid, matrix, or spatial mask. Give the label the actual role. The small repeated cells are a symbol with illustrative dimensions. |
| `operator` | A compact sum, concatenation, subtraction, or other specified operation. Use a short label or glyph, name the operation nearby when needed, and draw the actual inputs and outputs. Use equal width and height for an explicit circle. |
| `document` | A named protocol, training schedule, annotation sheet, manifest, or report. Keep a proportional dog-ear corner with gently rounded sheet corners. |
| `external` | Actor, source, or service outside a system. Put it outside the labeled boundary when the crossing matters. |
| `state` | A persistent condition, construct, or state. Choose the line and arrow semantics from the evidence. |
| `event` | A discrete trigger or milestone. Place a dated event on a scaled axis only when time spacing is supported. |
| `cuboid` | A 3D volumetric tensor, spatial feature block, or multi-channel feature slab rendered in axonometric projection. |
| `pyramid` | A tapered trapezoidal block for scale-changing encoders, decoders, bottlenecks, or projection heads. Supports `orientation: "up" \| "down" \| "left" \| "right"` and `taper` (`0.02–0.38`) so encoders narrow inward and decoders widen outward. |
| `conv_stack` | Layered 2.5D convolutional or neural feature stack with subtle flat depth shading across three offset slabs. |
| `matrix` | Populated 2D grid, one-hot sequence, or weight matrix (`rows`, `cols`, `values`, `cell_text`, auto-contrast tiles) instead of empty placeholder boxes. |
| `token_strip` | A 1D nucleotide/token sequence, patch array, or segmented vector with softly rounded corners (`4.5 pt`) and clean segmented boundaries; keep domain icons standalone outside the frame so inner text remains clean. |
| `layer` | A compact, softly rounded neural or architectural module bar (`4.5 pt` cap radius; e.g., MLP, Norm, Attention, prediction head). |
| `compartment` | Multi-section UML class, SysML block, or ERD entity table supporting `header_fill`, `sections` (or `\n---\n`), and Crow's Foot / UML markers. |
| `latent` | Translucent circular latent factor, causal construct, or overlapping Venn set (`fill_alpha`, optional `overlap_allowed: true`). |
| `lifeline` | Sequence diagram participant header paired with a vertical dashed `lifeline_height_pt` trunk (`shape=umlLifeline` in Draw.io). |
| `activation` | Narrow execution activation bar mounted along a sequence participant lifeline. |
| `timeline_bar` | Calibrated phase or Gantt duration bar positioned along a shared schedule axis. |
| `membrane` | Lipid bilayer / barrier strip in cellular or biochemical pathways with centered interior label. |
| `plot_inset` | Pure-vector embedded quantitative track (`bar_track`, `line_curve`, `heatmap`, or `gradient_bar`) with zero raster bitmaps in SVG/PDF. |
| `specimen` | Sharp 90°-framed real local dataset, intermediate feature/Grad-CAM, or prediction image on neutral CUD White (`#FFFFFF`) with Okabe–Ito role border, micro-labels, optional `scale_bar`, `roi_box`, `colorbar`, and `nearest`/`hanning` interpolation control ([specimen guide](specimen-images.md)). |

Do **not** append a legend by default—label forms directly inside the figure or explain them in the caption, adding `legend` native swatches **only when the user asks for a legend** (matching the item's `shape`, `color`, and `stroke_color` to the corresponding node). Keep any sign inside an operator in the actual node or
explain it with a nearby annotation. Avoid mapping neural layers or tensors onto SQL
`data` cylinders or flowchart `input` parallelograms.

Match the drawing method to the source geometry. Use grids and stacks for
schematic data objects. Use measured heatmaps, maps, imagery, and plots as
local figure assets with their proper units, legends, or scale. Use labeled
group boundaries for nested components and connectors for fan-in, fan-out, and
feedback. For a field-specific symbol with its own meaning, compose a local
vector asset and explain the symbol in the review. These choices keep the
shape vocabulary usable across studies.

```sh
python scripts/render_diagram.py --list-shapes
python scripts/plan_diagram.py --list-shapes
python scripts/render_diagram.py templates/multiscale-architecture.json --output-dir demo --stem multiscale --drawio --profile ieee-double --require-sources --require-paper-figures --require-shape-review
python scripts/render_diagram.py templates/scientific-shapes.json --output-dir demo --stem shape-roles --drawio --profile ieee-double --require-sources --require-shape-review
```

The [multiscale source](../templates/multiscale-architecture.json) contains
five published-figure inventories and the node choices. The [handoff
source](../templates/scientific-shapes.json) shows the seven additional shapes
with choices grounded in a local method. View the `*-print-size.png` and
editable `*.drawio` files. New shape outlines are embedded as native
diagrams.net stencils. [diagrams.net stencil format](https://www.drawio.com/docs/tutorials/custom-shapes/)

## Method for the example

In this synthetic example, a shared encoder processes the token grid at
each of two epochs. The two output tensors hold aligned token features
`A` and `B`. Their element-wise absolute difference yields the token
contrasts. The little grids represent data structure schematically. In the
separate review handoff, a data steward outside the internal review system
submits a QA checklist. Opening the review marks the transition of that
checklist into the in-review state.
