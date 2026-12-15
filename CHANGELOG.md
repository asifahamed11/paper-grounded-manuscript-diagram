# Changelog

## Unreleased

- Added symmetrical status pill icon support (`node.badge_icon`, `badge_icon_color`), added the 61st built-in vector icon (`flame` alongside 6-tip `snowflake`), fixed directional `pyramid` badge bounds (`text_box(..., node=n)`), and codified evidence-backed iconography and optional-legend discipline across `SKILL.md` and `references/`.
- Fixed 1:1 PNG ↔ Native Draw.io parity in `scripts/export_drawio.py` and `scripts/node_shapes.py`: exported missing `matrix` column headers (`-mc-*`), placed offset `edge-*-label` text at measured `bounds_pt`, preserved `group` / multi-line card typography, masked flush bottom-rounded `footer` borders, added rounded `conv_stack` stencil plates (`<roundrect arcsize="10">`), proportional `terminator` pill radii, per-node/edge stroke widths, and inline SVG `badge-icon` exports.
- Added reproducible `templates/medsam-architecture.json` (plus staged CT slices in `templates/medsam-assets/`) grounded in `bowang-lab/MedSAM@d71e8a1` and 6 published precedent papers, refreshed all `assets/readme/` showcase PNGs, and added the MedSAM + 1:1 Draw.io parity showcase gallery in `README.md`.
- Added ImageGen-grade visual architecture primitives and workflow upgrades to eliminate generic flowchart look while keeping 100% vector editability and scientific accuracy: directional `pyramid` funnels (`orientation: "up"|"down"|"left"|"right"` and `taper`), 2.5D depth-shaded `conv_stack`, populated pure-vector `matrix` motifs (`scripts/matrix_motifs.py` with `rows`, `cols`, `values`, `cell_text`, WCAG auto-contrast tiles, and native Draw.io tile export), two-zone `footer` / `footer_fill` card bands, open borderless editorial panels (`border_style: "none"` on `group`), straight stepped routing (`routing: "straight"` / `connector_style: "direct"`), offset beside-arrow labels (`label_position: "above"|"below"|"left"|"right"`), compact `18 pt` `operator` sizing in `plan_diagram.py`, and explicit Step 3 -> Step 4 Visual Grammar Preservation rules in `SKILL.md` and `references/imagegen-preview.md`.
- Added `scripts/specimen_panels.py` and the 26th native shape (`specimen`) for embedding real local dataset inputs, intermediate processed/Grad-CAM maps, and output predictions with sharp 90° (`0 pt` radius) CUD White (`#FFFFFF`) framing, Okabe–Ito role borders, physical `scale_bar` units, overview `roi_box` highlights, perceptually uniform `colorbar` ramps (blocking rainbow/jet colormaps), `nearest`/`hanning` pixel interpolation control, portable `<stem>-assets/` & `.drawio` exports, and test-split leakage / sample continuity QA audits (plus `references/specimen-images.md` and `SKILL.md` auto-discovery rules).
- Upgraded the Okabe–Ito Color Universal Design (`okabe-ito`) palette in `scripts/themes.py`, `scripts/plan_diagram.py`, and docs to the complete 9-color CUD system including calibrated neutral **White (`#FFFFFF`)** (`OKABE_ITO_PALETTE['white']`, `canvas_fill`, `base`/`neutral`/`specimen`/`compartment` surfaces, high-contrast inverted header ink, and yellow-on-white contrast guards).
- Centered both top lane headings (`A Retrospective modelling` and `B Prospective follow-up`) inside `templates/parallel-study.json`, applied the CUD White baseline fill on `Reference model`, and refreshed `assets/readme/showcase-framework.png`.
- Upgraded `okabe-ito` to the full 8-color WCAG-verified Okabe–Ito publication system (`shape_fills`/`shape_strokes` + vibrant non-faded chromatic fills with `>= 12:1` text contrast, `>= 3.4:1` border/connector contrast, `1.0 pt` strokes, `1.25 pt` connectors) and set it as default across `plan_diagram.py`, `domain_layouts.py`, `plot_insets.py`, `templates/`, and README showcases (`hero-comparison.png` and `showcase-*.png`).
- Added `scripts/edge_markers.py` with 13 semantic markers (`hollow_triangle`, `filled_diamond`, `hollow_diamond`, `tbar`, and 6 Crow's Foot ER cardinality heads), `dotted` shafts, quadratic Bezier `curved` arcs with midpoint labels, and exact Draw.io `mxGraph` arrow/curve mapping.
- Expanded `scripts/node_shapes.py` from 18 to 25 native shapes adding `compartment` (multi-section UML/SysML/ERD tables), `latent` (`fill_alpha` + `overlap_allowed`), `lifeline` (`umlLifeline` trunk), `activation`, `timeline_bar`, `membrane`, and `plot_inset`, plus `+`/`-` `quadrants` on control `operator` junctions.
- Added `scripts/plot_insets.py` providing pure-vector `bar_track`, `line_curve`, `heatmap`, and `gradient_bar` insets (`0` raster bitmaps in SVG/PDF, raster snapshot export for `.drawio`) plus shared `apply_editorial_axes()` styling.
- Added `scripts/domain_layouts.py` and `plan_diagram.py --mode` supporting deterministic `sequence`, `erd` (JSON or `CREATE TABLE` SQL DDL parser), `timeline`, `venn`, and `mindmap` diagrams.
- Expanded `scripts/vector_icons.py` from 30 to 60 pure-vector 24x24 icons (Biology/Medicine, Chemistry/Lab, Hardware/Circuits, Systems) and added `scripts/fetch_bioicons.py` (license-gated Bioicons CC-0/MIT/BSD fetcher with `--allow-ccby` `attribution.md` logging and optional RDKit `smiles_to_svg`).
- Added `references/domain-diagram-recipes.md` documenting Stage 4a/4b workflows including Statistical Plots, `schemdraw` circuits, and `Cartopy`/`GeoPandas` study maps.
- Added measured vertical stack support (`size_pt` + `gap_pt`) for `placement: "top"` icons so centered biological/concept symbols stay paired right above bold headings with symmetrical top/bottom margins inside `content_box` (including composite shapes like `token_strip`).
- Smoothed `token_strip` corners (`r_box`), clamped divider/fold strokes to shape bounds, and added proportionally capped rounded dog-ear geometry for wide `document` shapes.
- Updated `references/scientific-shapes.md`, `references/icon-workflow.md`, and `SKILL.md` to enforce preserving true domain semantic shapes alongside clean icon anchoring across *Nature*/*Cell*-style layouts.
- Switched `parallel-study.json`, `review-selection-method.json`, and all README showcase visuals (`assets/readme/hero-comparison.png` and `showcase-*.png`) to the muted `nature-editorial` engine.
- Use five inspected published papers by default to inform the full ImageGen overview, and review the generated composition for originality, hierarchy and connector clarity.
- Draw dashed shafts and solid arrowheads separately in local exports so the tips meet their resolved ports cleanly.
- Required all five skill steps, including published-figure review and an ImageGen concept. Added a print-first brief, correction record and one optional reference-based icon sheet. Added measured layout matching when the concept is the visual target.
- Preserved measured input and decision outlines in editable Draw.io exports so connector ports meet the same contour. Added endpoint inspection to the figure review.
- Added local icon sheet cropping, editable group title bands and dividers, and selectable math font sets.
- Fixed default detail text sizing to respect the canvas minimum while preserving explicit font sizes.
- Added the Figure Contract, label-free previews, and fixed-width comparison of layout candidates.
- Counted published paper inspections from declared inspection records and extended study evidence checks to scientific annotations and legends.
- Fixed native Draw.io icon and math serialization, retained editable badges and accents, and added local Desktop preview verification.
- Added connector contrast, per-format export inspection, deterministic vector outputs, and corrected the Nature and PLOS ONE profile checks.
- Consolidated the bundled presets to Okabe–Ito and monochrome. Added optional Crossref metadata discovery and a reference rendering environment.

- Added seven role-based shapes with measured labels, contour-aware connectors, and editable Draw.io stencils.
- Added per-figure shape inventories and checked placement mappings, with a five-paper multiscale example.
- Added figure-type planning, traceable reader checks, and a sourced multiscale example.
- Deduplicate paper identities and separate study evidence from visual precedents.
- Use a topic-aware shortlist across providers and index figure-like PDF captions.
- Try bounded routing alternatives and support fixed-width planning and profile previews.

## 2.0.0

- Added 5 curated publication themes (`nature-clean`, `ieee-crisp`, `neurips-soft`, `biomed-prisma`, `print-mono`) with non-destructive override semantics.
- Added automatic modern sans-serif font resolution (`"font_family": "auto"` targeting Inter, Arial, Helvetica, Segoe UI, fallback DejaVu Sans).
- Introduced card elevation shadows, directional accents (`accent: left/top`), metadata badges (`badge`, `badge_fill`, `badge_text_color`), structural containers (`container_fill`), and horizontal swatch legends (`kind: "node"`/`"edge"`).
- Added a 3-tier icon system: host AI cutout integration (`prepare_icon.py`), custom local `.svg` vector path rendering with strict security validation, and 30 built-in instant vector icons (`scripts/vector_icons.py`).
- Added native Matplotlib mathtext rendering for inline LaTeX equations (`\( ... \)` automatic, `$...$` with `"math": true`) with math-token-aware line wrapping.
- Added 6 calibrated publication profiles (`ieee-single`, `ieee-double`, `springer-lncs`, `nature-single`, `nature-double`, `elsevier-double`, `plos-one`) and TrueType-embedded EPS export (`--eps`).
- Upgraded layout planner (`plan_diagram.py`) with automatic skip-rank DAG corridor routing, cyclic feedback loop back-edge detection and return routing, and dynamic horizontal LR layout.
- Added a 100% free, local Python stdlib paper fetcher (`fetch_papers.py`) querying OpenAlex and arXiv with deduplication and OA filtering.
- Extended Draw.io export (`export_drawio.py`) with native container fills, shadow elevations, base64 SVG/vector icon cells, and legend swatches.

## 1.4.0

- Added a measured first layout for sequences, parallel lanes and decision branches, with a reproducible public-method example.
- Refined the examples with a quieter palette, aligned primary paths and consistent typography. Added measured icon placement candidates.
- Fixed PDF extraction cleanup, contrast on transparent labels, inward ports, route crossings, and input field validation.
- Added archived revisions, current-run artifact fingerprints, and failed-run diagnostics.
- Added source references for method stages and links, an inspected-figure ranking mode, native draw.io and lossless TIFF outputs, and a PLOS One export profile.

## 1.3.0

- Made compact, balanced composition the default guidance across layouts, with content-first canvas sizing, measured text stacks and space for meaningful routing.
- Added advisory node-box occupancy, margins, nearest gaps, crowding and rendered content-envelope metrics; headers/containers cannot inflate main-node occupancy.
- Added a package-free `--layout-only` check; density warnings remain separate from geometry failures and scientific review.
- Centred title/detail together by default; retained explicit legacy band heights for compatibility.
- Added measured inline-title icons plus right/top placement, so icon positioning can be compared without a compulsory empty left strip.
- Shortened the README around real visual examples and a clear quick start; refreshed contribution guidance.

## 1.2.0

- Added optional evidence-led, capability-aware icon generation guidance with coherent white-background prompts and explicit fallback behaviour.
- Reviewed official rembg/BiRefNet sources; separated software/model licences and local inference from cloud backends and weight downloads.
- Added an offline Pillow cutout/crop helper with native-alpha preservation, connected-exterior removal, single-colour antialias recovery, local masks and background QA previews.
- Added local transparent-PNG placement with reserved label space, aspect-ratio preservation, collision/resolution checks, embedded exports and portable asset copies.
- Kept image generation and model inference optional and separate from the core local renderer.

## 1.1.0

- Added an offline JSON-to-Matplotlib drawing engine with editable-text SVG, vector PDF, 600-DPI PNG and print-size previews.
- Added explicit layout, title/detail typography, semantic shapes and measured overflow, contrast, overlap and connector checks.
- Added parallel and sequential demonstration specifications and real renderer/validator regression tests.
- Matched research depth to the requested task; removed the unconditional five-paper finalization gate while preserving explicit reference requests.
- Rejected active/nonlocal SVG content and invalid dimensions; fixed nonfinite paper scores, CSV field loss, zero PDF end-page handling and contact-sheet self-inclusion.
- Added optional Codex discovery metadata and CI rendering coverage. Scientific review and human visual inspection remain separate from automated checks.
- Unified the rounded visual language across shapes and connector bends; added noncausal association and decision-branch layouts plus curve-aware obstacle checks.

## 1.0.0

- Initial portable Agent Skill release.
- Added paper-grounded research and figure-analysis workflow.
- Added legal full-text access and citation-integrity rules.
- Added Okabe-Ito default palette and rounded-shape design guidance.
- Added diagram conventions, map-specific safeguards, and QA protocol.
- Added offline paper-ranking, PDF figure extraction, contact-sheet, and SVG validation helpers.
- Added templates, tests, and GitHub Actions validation.
