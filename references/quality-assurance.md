# Final Quality Assurance Protocol

A figure is complete only after both scientific and visual checks have been performed.

## 1. Scientific correctness

- [ ] Figure purpose matches the user's request.
- [ ] Figure content matches the manuscript, code, data, and experiment records.
- [ ] Every process block is real and correctly named.
- [ ] Every arrow or relationship is logically correct.
- [ ] Inputs and outputs are not reversed.
- [ ] Dataset names, split names, model names, parameters, metrics, and units are exact.
- [ ] No unreported model, dataset, result, or experimental stage was added.
- [ ] The figure does not imply causation when only association is supported.
- [ ] Map location, boundary, CRS, coordinates, and mapped features are verified.
- [ ] Abbreviations and terminology match the manuscript.

For an [ImageGen concept](imagegen-preview.md), compare the final render with
its correction record. Verify the actual fix for each scientific or visual
error, and confirm that adopted design and icon choices carry the intended
meaning at print size.

When the concept is the visual target, inspect it beside the export at the
same width. Check panel proportions, typography, prominent bounds and
connector orientation against the reference measurements. Treat changes in
reading order or icon footprint as review findings even when the geometry
checks pass.

## 2. Visual quality

- [ ] One clear reading path or hierarchy is visible.
- [ ] Text is readable at intended final size.
- [ ] No text is clipped, overlapped, or hidden.
- [ ] Nodes are aligned and spacing is consistent.
- [ ] Connectors reach the correct nodes.
- [ ] Arrowheads are visible and consistent.
- [ ] No avoidable connector crossings.
- [ ] Colors have adequate contrast.
- [ ] Meaning is not encoded by color alone.
- [ ] Legend, scale bar, north arrow, and notes are present where required.
- [ ] Figure is balanced and not unnecessarily dense.
- [ ] No oversized boxes, long empty corridors or excessive outside margins make the layout feel scattered; [density advisories](layout-density.md) have been reviewed without forcing a numerical target.
- [ ] Figure is understandable without relying on surrounding paragraphs.

### Visual hierarchy and label load

Review the final editable export at its actual print width alongside the
reviewed concept. Identify the first visual focal point and follow the main
path. Give the most important mechanism a distinct silhouette, position or
accent. Where the study warrants it, use a compact vector motif to explain
an input, representation or output. Make peers comparable and give
secondary paths less visual weight.

Read every line of figure text. Retain stage names, necessary values,
branch conditions and units. Move explanations and repeated definitions to
the caption. Keep scientifically distinct operations visible when merging
them would hide an important transformation or make an edge ambiguous.
Preserve the scales, state updates, decision conditions and outputs that
the reader needs to reconstruct the mechanism. Compare a text-led draft
with a more visual composition when the focal point is unclear, then answer
the reader checks from the export before using the caption. Check that the
chosen hierarchy survives editable reconstruction and the publication-size
export.

### Connector endpoints

Trace each arrow from its named source to its named destination. Open the
print-size export and zoom in on joins, short final segments and angled or
curved node sides. The shaft or tip should visibly meet the intended outline
once, with no gap, pass-through, kink or extra head. Check joins and branch
labels with the text visible. For dashed arrows, inspect the shaft-to-head
join and confirm the head is solid, with its tip on the target boundary.
Repeat in each delivered viewer, including
Draw.io Desktop when available. Use the edge ID and `resolved_ports` in the
receipt to locate the connection. If a join is unclear, check the approach
side, then reroute or give the final segment more room. Re-export and inspect
the affected join again.

When icons are used, follow [icon QA](icon-workflow.md): inspect raw assets, transparent cutouts on light/dark/checkerboard and the final coloured-node/print-size composite. Verify meaning, palette/stroke consistency, no halos/clipping and truthful provenance; generation/model processing and local fixture testing are separate claims.

## 3. Export checks

Read `export_checks` in the renderer receipt. Check each delivered file's
physical dimensions, raster resolution and embedded fonts. When Draw.io is
required, open the Desktop preview made by `scripts/verify_drawio.py` and
compare its visible labels, math, icon roles and endpoints against the
print-size preview. The renderer reports which checks and tools ran.

- [ ] SVG/PDF/PNG opens successfully.
- [ ] Canvas size and aspect ratio are correct.
- [ ] No unexpected blank page or clipping.
- [ ] Fonts and special characters render correctly.
- [ ] Raster resolution meets the target journal's instructions.
- [ ] Editable source is saved.
- [ ] Final render has been visually inspected.

## 4. Reader and literature checks

Open the `--topology-preview` rendering with labels hidden. Check that a
reader can distinguish the main path, any split or merge, and any nested
system boundaries. Restore the labels to assess the scientific meaning.
Compare at the physical width in the Figure Contract.

For a new design, answer the reader checks from the rendered figure at its
intended physical width. Trace each required relation from its source through
the visible edge or panel handoff, and check the actual study evidence.
Compare the final composition with the adopted conventions in the review record.
Trace important node shapes to the per-figure inventories and relevant study
roles. Check that each form remains recognizable in the print-size export.
[Shape selection and placement](scientific-shapes.md)

### Literature grounding

- [ ] Paper titles and metadata are verified.
- [ ] DOI or stable URLs are provided when available.
- [ ] Citation count source and date are stated.
- [ ] Downloaded full texts are distinguished from metadata-only records.
- [ ] Figure-inspected status is truthful.
- [ ] The actual number and locators inspected are recorded; any explicit user-requested count is honoured or its shortfall disclosed. A simple styling correction can reuse a reviewed precedent that still applies.
- [ ] The new figure is not a copy or trace of a published figure.

## 5. Iteration rule

If any material check fails:
1. identify the specific defect;
2. revise the source;
3. re-export;
4. inspect the new render;
5. repeat until all critical issues pass or explain the remaining limitation.

Do not mark a check as passed merely because a script ran without an error. Script checks are only partial automation.

## 6. Separate evidence layers

- Schema check: valid coordinates, IDs and references only.
- Renderer geometry: measured label bounds, node overlap, edge sides, route crossings, obstacles, contrast and minimum font size. Check the current `-qa.json` for status, source traceability and artifact hashes. Earlier runs are archived when the stem is reused.
- SVG structure: positive dimensions/viewBox, static local resources and editable-text presence. This does not establish readable visual geometry.
- Visual review: open both full preview and print-size output. Check grouping, typography, interrupted or ambiguous paths and the meaning of any allowed crossing. Inspect the native diagram separately when delivering one.
- Scientific/literature review: compare each element with the supplied method and inspected source locators. Neither helper performs this step.

Regression checks should call the actual validator/renderer, reject deliberately broken inputs and check real export dimensions/text. Tests that only parse XML with a separate standard-library function do not test this skill's validator.
