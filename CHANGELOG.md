# Changelog

## Unreleased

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
