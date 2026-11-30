---
name: paper-grounded-manuscript-diagram
description: Create or refine editable research diagrams from a manuscript, method, code, or existing figure. Covers scientific workflows, model and system architecture, conceptual diagrams, and multi-panel compositions. Use comparable published figures for design decisions when applicable. Route map and quantitative plot creation to their dedicated tools.
license: MIT
---

# Paper-Grounded Manuscript Diagram

Deliver an original, readable figure at its intended print size. The study's
manuscript, code, and data support the scientific content. Published figures
inform how to communicate that content. Keep unpublished material local and
send only public topic or bibliographic queries to external services.
The renderer uses local Python 3.10+. Draw.io Desktop is optional for native
preview. Start from supplied sources to work offline.

## Decide what the figure must explain

- Determine the reader's question, what has to be visible to answer it, the
  target width, and the required output formats. For a new figure, write a
  [Figure Contract](references/figure-planning.md#record-the-figure-contract)
  with its claim, takeaway and visual cues. Choose overview, mechanism
  detail, or both. Use more than one panel when separate views help the reader
  follow the study at the target size.
- Choose a recipe in [figure planning](references/figure-planning.md).
  Architecture, decision flow, association, and chronology use different
  relations. A multi-panel figure can combine several kinds of view.
- Record the important components and relationships with local manuscript or
  code locators before styling. Link scientific annotations and legend claims
  to the same evidence. A connection the reader must trace needs a
  drawn edge or an explicit handoff between panels. Keep supported operations,
  units, counts, and data roles intact. Ask about missing facts only when the
  answer materially affects the figure.

## Select and use comparable figures

- For a new complex figure or a requested deep design review, aim for at least
  five distinct, inspected published papers. Respect any source set or count
  specified by the user. For a focused drawing or a style revision, reuse
  supplied or previously inspected references when they answer the design
  question. For a local-only or no-search task, use the supplied evidence and
  record that scope. Leave precedents empty if no figures were inspected.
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

## Preview the composition with ImageGen when available

- After reviewing the study evidence and published precedents, prepare a
  figure-specific [ImageGen concept and review](references/imagegen-preview.md)
  before laying out each new diagram. Apply this step across research fields
  when an approved image generator is available. Continue directly to the
  editable layout when generation is unavailable or outside the task's scope.
- Write a detailed prompt with the reader's question, print width, exact
  label and relationship checklist, panel composition, visual hierarchy and
  forbidden visual implications. Use public facts or abstract placeholders in
  hosted prompts. Apply the same scope to reference images.
- Inspect the concept. Record which design choices to carry forward, which
  factual or visual errors to fix, and which icons have an evidence-backed role.
  When the concept is the requested visual target, measure it at the intended
  width and record the panel layout, text hierarchy, icon footprints and
  connector routes before building the editable layout.
  Attach the reviewed concept as the icon-generation reference. Ask for its
  selected icons together on one white sheet with their observed appearance
  preserved. Compare the sheet with the reference, then crop and prepare each
  icon for placement. Rebuild the editable figure from the study evidence.

## Build and review the layout

- For layerable workflows, start with [the planner](references/method-to-figure.md).
  For closely coupled feature levels, nested system boundaries, conceptual
  networks, and mixed panels, choose an appropriate template and use the
  [explicit renderer](references/rendering.md) when the planner cannot produce
  the intended composition.
- When a layout is crowded or routing fails, keep the evidence-backed
  connections. Check the diagnostic and attempt JSON, then choose a different
  arrangement, draw explicit routes, or split the explanation into linked
  panels. For a dense diagram, compare the plausible alternatives at the same
  physical width before selecting one.
- Use [design conventions](references/diagram-conventions.md) and
  [print styling](references/design-system.md) for the chosen figure. Use
  Okabe–Ito accents or a monochrome palette. Use shape, grouping, annotation,
  or line style when it conveys information.
  Use `--list-shapes` to discover native shapes for feature stacks, matrices,
  operators, documents, external actors, states, and timeline events.
  Keep illustrations and icons limited to those that help identify a real
  component. [Icon preparation](references/icon-workflow.md) is optional.

## Verify and deliver

- For a new figure with supplied study evidence, include `design_review` and
  run `--require-contract --require-sources --require-design-review --require-shape-review`.
  When the planned minimum of inspected published examples is met, add
  `--require-paper-figures --min-paper-figures N`. If access falls short,
  preserve the real records, report the shortfall and use the applicable checks.
- Inspect the full render and the print-size view. Answer the reader checks
  using the drawing, then verify each important relationship against the
  study. Use `--topology-preview` to check whether branching and grouping
  remain clear with the labels hidden. See the [QA guide](references/quality-assurance.md).
- If an ImageGen concept was used, check each recorded correction against
  the final export and confirm the placement and legibility of each adopted icon.
  When the concept is the visual target, compare the exports side by side at
  the same physical width. Resolve layout differences outside the recorded
  design tolerances or identify the required change and its reason.
- Deliver the editable source, the requested formats and the per-format receipt.
  For Draw.io, use the [native preview check](references/rendering.md#native-drawio-check)
  when Desktop is installed. Record which files you opened, what the evidence
  supports, and any gaps. See the [output guide](references/output-specification.md).
