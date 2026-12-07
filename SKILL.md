---
name: paper-grounded-manuscript-diagram
description: Create or refine editable research diagrams from a manuscript, method, code, or existing figure. Covers scientific workflows, model and system architecture, conceptual diagrams, and multi-panel compositions. Review comparable published figures and an ImageGen concept before editable authoring. Route map and quantitative plot creation to their dedicated tools.
license: MIT
---

# Paper-Grounded Manuscript Diagram

Deliver an original, readable figure at its intended print size. The study's
manuscript, code, and data support the scientific content. Published figures
inform how to communicate that content. Keep unpublished material local and
send only public topic or bibliographic queries to external services.
The renderer uses local Python 3.10+. Draw.io Desktop is optional for native
preview. Editable authoring and rendering work locally.

Complete all five steps in order. Record each step's status in the final
review. For a revision, check that any reused paper evidence and ImageGen
concept still apply. If a required input or capability is unavailable, record
the affected step and label any interim deliverable as a draft.

## 1. Decide what the figure must explain

- Determine the reader's question, what has to be visible to answer it, the
  target width, and the required output formats. Write or update a
  [Figure Contract](references/figure-planning.md#record-the-figure-contract)
  with its claim, takeaway and visual cues. Choose overview, mechanism
  detail, or both. Use more than one panel when separate views help the reader
  follow the study at the target size.
- Choose a recipe in [figure planning](references/figure-planning.md).
  Architecture, decision flow, association, and chronology use different
  relations. A multi-panel figure can combine several kinds of view.
- Record the important components and relationships with local manuscript,
  code, or dataset locators (including verified sample, intermediate, or output
  images for imaging/vision studies) before styling. Link scientific annotations
  and legend claims to the same evidence. A connection the reader must trace
  needs a drawn edge or an explicit handoff between panels. Keep supported
  operations, units, counts, and data roles intact. Ask about missing facts only
  when the answer materially affects the figure.

## 2. Inspect comparable published figures

- Inspect and document comparable figures from five distinct published
  papers by default. Respect the user's source set and count. Reuse
  supplied or previously inspected figures that answer the design question.
  For a local-only task, use supplied sources and record the scope. Record
  actual counts and access shortfalls.
  Read the [paper protocol](references/paper-research-protocol.md).
- Search with public terms for the topic **and the relationship the figure
  needs to communicate**. Check the actual figure, caption, and surrounding
  text. Distinguish publication from preprint and report any access shortfall.
  Use candidate rankings for discovery and verify figure inspection against
  the opened paper.
- In the [review record](references/figure-analysis-template.md), connect each
  precedent's observation to a specific design decision and to the panel,
  nodes, or edges where it appears. Explain precedents you omit. Draw original
  artwork and use the user's method to resolve each relationship.
- Build a [shape inventory](references/scientific-shapes.md) for each inspected
  figure. Record the visible form, the role it plays, and its location. Compare
  the inventories to choose the shape for each supported object or operation.
  Map the selected conventions to their actual nodes in `shape_choices`.
  Explain local choices from the user's method.

## 3. Create and review the ImageGen concept

- After reviewing the study evidence and published precedents, generate and
  inspect a figure-specific [ImageGen concept](references/imagegen-preview.md).
  Reuse an already reviewed concept for a revision only if the visual brief
  and figure relationships still match. If approved generation is unavailable,
  record the step as incomplete. A local sketch can support draft work.
- Synthesize the study evidence and all reviewed figure precedents into a
  brief for the entire composition. Specify the reading path, panel roles,
  visual hierarchy and each significant connector. Use public facts or
  abstract placeholders in hosted prompts and reference images.
- Review the actual whole-image preview at print width. Check the scientific
  relationships, originality, typography, spacing and connector endpoints
  against the [acceptance criteria](references/imagegen-preview.md#review-the-whole-composition).
  Revise a weak composition before using it. Rebuild text, math, shapes and
  connectors as editable elements.
  When the concept is the requested visual target, measure it at the intended
  width and record the panel layout, text hierarchy, icon footprints and
  connector routes before building the editable layout.
  If generated icons serve an evidence-backed role, use the reviewed concept
  as the reference for a single white icon sheet. Compare the sheet with the
  reference, then crop and prepare the selected icons. Keep generated assets
  and their provenance in the review package.

## 4. Build and review the editable layout

- **Match the drawing tool to the figure's true geometry (avoid the AI-flowchart
  trap):** Use [the planner](references/method-to-figure.md) for clean
  layerable workflows and PRISMA/screening pipelines, the deterministic
  [domain modes and recipes](references/domain-diagram-recipes.md)
  (`plan_diagram.py --mode sequence|erd|timeline|venn|mindmap`, SQL DDL parsing,
  UML/Causal markers, `curved` arcs, and pure-vector `plot_inset` tracks), and
  the [explicit renderer](references/rendering.md) when an editable JSON +
  `.drawio` layout fits orthogonal/curved connectors and 26 vector shapes
  (including framed real-image `specimen` nodes). For image-based research
  (classification, segmentation, radiology, microscopy, remote sensing) where
  inspectable published precedents and the ImageGen concept depict pipeline
  example images, inspect the working directory for real local dataset,
  intermediate/CAM, and output images and embed a single traceable
  held-out `test`/`val` sample using `shape: "specimen"` ([specimen guide](references/specimen-images.md))
  rather than invented cartoons.
  Use `scripts/fetch_bioicons.py` (CC-0/MIT/BSD SVG search + optional RDKit
  `smiles_to_svg`) alongside the 60 built-in pure-vector icons. For full
  quantitative plots, detailed electrical schematics, or geographic projections,
  use Stage 4b dedicated libraries (`plot_insets.apply_editorial_axes` with
  Matplotlib/Seaborn, `schemdraw`, or `Cartopy`/`GeoPandas`) grounded in the
  same Figure Contract.
- When using the editable planner/renderer, preserve **rules-wise domain
  shapes** (`layer` for neural blocks/heads, `tensor` for stacked features or
  multi-track embeddings, `token_strip` for 1D sequences/patch vectors,
  `cuboid` for 3D volumes, `pyramid` for scale-changing encoders/decoders,
  `operator` for `+`/`Δ`, `document` for training protocols/manifests/reports,
  `decision` for gates, `terminator` for final outputs, `specimen` for real
  empirical images) while keeping corners smoothly rounded across method shapes
  (`corner_radius_pt: 5.0` in `okabe-ito` / `nature-editorial` / `tol-muted`,
  `4.0` in `print-mono`) **except** `specimen` image frames, which MUST remain
  sharp 90° rectangles (`0 pt` corner radius) on neutral **White (`#FFFFFF`)**
  backing to preserve pixel boundary integrity. Never flatten sequences, neural
  encoders, or protocol artifacts back into generic `process` rectangles. Avoid
  SQL `data` cylinders or `input` parallelograms inside neural/systems
  architectures unless representing a real database or tabular file store.
- Apply our complete **9-color Okabe–Ito Color Universal Design (CUD)** system (`okabe-ito`
  by default across auto-planners and templates: vibrant, accessible fills across
  all 8 chromatic/ink tones — Blue `#0072B2`, Sky Blue `#56B4E9`, Bluish Green
  `#009E73`, Orange `#E69F00`, Vermillion `#D55E00`, Reddish Purple `#CC79A7`,
  Yellow `#F0E442`, and obsidian ink `#0F172A` / `#000000` — **plus White `#FFFFFF`**
  for neutral canvas/baseline surfaces, `base`/`specimen`/`plot_inset`/`compartment`
  frames, and high-contrast `#FFFFFF` header text on `#0072B2`, with verified
  `>= 12:1` text contrast, `>= 3.4:1` border/connector contrast, `1.0 pt` crisp
  strokes, and role-consistent scientific color semantics; never pair `#F0E442`
  Yellow hairlines or text directly onto White `#FFFFFF`; use `tol-muted`,
  `nature-editorial`, or `print-mono` only when requested), flat hierarchy, and
  uncluttered cards. **Do NOT add a
  `legend` strip by default**—convey meaning directly on node labels,
  annotations, and captions, emitting a `legend` block **only when the user
  explicitly requests a legend**. For biological/domain icons in multi-block
  architectures, follow Q1 *Nature* / *Cell* convention: place crisp
  **standalone (`fixed`) icons outside container borders** beside the input,
  modality anchor, or output readout so inner box shapes and typography stay
  symmetric and aligned (rather than cramming inline glyphs into `token_strip`
  cards or single sibling heads).
- When a layout is crowded or routing fails, keep the evidence-backed
  connections. Check the diagnostic and attempt JSON, then choose a different
  arrangement, draw explicit routes, or split the explanation into linked
  panels. For a dense diagram, compare the plausible alternatives at the same
  physical width before selecting one.

## 5. Verify and deliver

- Include `design_review` and run
  `--require-contract --require-sources --require-design-review --require-shape-review`.
  For final delivery, also run `--require-paper-figures --min-paper-figures N`
  using the requested minimum or five by default. If a required count is
  unmet, preserve the actual review records, run the applicable checks,
  and report the draft status and shortfall.
- Inspect the full render and the print-size view. Answer the reader checks
  using the drawing, then verify each important relationship against the
  study. Use `--topology-preview` to check whether branching and grouping
  remain clear with the labels hidden. See the [QA guide](references/quality-assurance.md).
- Review the final editable export for [visual hierarchy and label load](references/quality-assurance.md#visual-hierarchy-and-label-load).
  Keep short labels for stages, decisions and values a reader must see. Move
  background and definitions to the caption, and use meaningful geometry
  or vector symbols to carry part of the explanation.
- Check each concept correction against the final export. Inspect
  [connector endpoints](references/quality-assurance.md#connector-endpoints)
  and confirm the placement and legibility of each adopted icon.
  When the concept is the visual target, compare the exports side by side at
  the same physical width. Resolve layout differences outside the recorded
  design tolerances or identify the required change and its reason.
- Deliver the editable source, the requested formats and the per-format receipt.
  For Draw.io, use the [native preview check](references/rendering.md#native-drawio-check)
  when Desktop is installed. Record which files you opened, what the evidence
  supports, and any gaps. See the [output guide](references/output-specification.md).
