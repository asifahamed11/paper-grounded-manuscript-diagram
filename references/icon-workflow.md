# Optional icons grounded in the figure's meaning

Use this mode when icons make an actual research entity or activity easier to recognise at the intended print size. Decoration alone is a weak reason. A clear icon-free diagram remains a valid outcome.

## Decide before generating

Inspect the relevant paper figures, not just their abstracts. If the task requests five or six papers, review that many where legally accessible and disclose shortfalls; an example count is not a new universal minimum. Record paper/figure/page, what the icon communicates, and which choice it informs. Do not copy a paper's artwork or assume its objects, devices, methods or participants exist in the supplied study.

Make a small asset plan: unique semantic ID, meaning, destination nodes, final size, palette, visual style and evidence/rationale. When using an [ImageGen concept](imagegen-preview.md), start from its reviewed symbol inventory. Reuse one asset for repeated identical meanings. Generate exactly the distinct assets needed; do not generate a decorative sheet of unrelated symbols. A manuscript about weather might need a weather-record symbol; it does not automatically need a mosquito, patient, map or laboratory icon. The same principle applies to engineering, education, ecology and other fields.

Check the host's available tools and permissions. Prefer its native image-generation capability when generation is authorised. This workflow does not imply permission for paid APIs, new accounts, model installs or private uploads. Send a minimal generic icon description; keep unpublished text, figures, data and proprietary device details local. If generation is unavailable, use an existing permitted asset, a simple locally authored vector symbol, or omit icons, and report the choice. Do not pretend that a fixture or local vector was AI-generated.

## Generate one white sheet

When the selected icons appear in an approved image, pass that image as a
reference input to the generator and identify the chosen icons by their
visible locations. Ask for their actual silhouette, palette, line weight and
internal details to be preserved. If the tool cannot take that reference
within the task's disclosure scope, use a permitted local extraction or
continue with the allowed icon alternatives.

Put all selected icons on one plain white sheet, with one icon per cell and a shared art direction. Use a single row for a small set or a grid for a larger one. Assign each semantic ID to a specific row and column. Leave wide, uninterrupted white gutters and outer margins. Omit text, numbering, separators and shared shadows that would interfere with extraction.

Reusable prompt structure (replace fields from the asset plan):

> From the attached reference, isolate [icon beside label and panel position]. Preserve [its distinctive silhouette, visible internal marks and colours] and place it in [sheet row, column]. Repeat for every specified icon. Put the set on one pure white #FFFFFF sheet with [rows × columns], generous white margins, wide unmarked gutters and one icon per cell. Keep the reference art direction and make each symbol readable at [print size]. Include each specified icon exactly once. Remove the reference's surrounding text, arrows, cards and panels from the output.

Inspect the sheet alongside its reference before extraction. Confirm count, cell positions, accurate meaning and fidelity of shape, colours and defining marks. Check that gutters are empty and each icon stays within its crop boundary. If problems prevent extraction or change the visible meaning, revise the sheet with specific corrections. Retain one approved raw sheet and record the actual crop bounds for each tile.

## Remove white without destroying white details

Keep the raw sheet. Crop each tile with white space on all four edges and no part of its neighbours, then prepare it individually. Never globally delete every white pixel: white interiors can belong to the subject. No automatic method guarantees a perfect cutout for every icon.

The bundled `scripts/prepare_icon.py` uses Pillow only and never downloads anything:

```sh
python scripts/prepare_icon.py raw/icon-sheet.png --crop 0 0 800 800 --output assets/weather.png
```

Set `--crop LEFT TOP RIGHT BOTTOM` to the inspected tile bounds in oriented
sheet pixels, with right and bottom excluded. The receipt records the raw
sheet hash, tile bounds and cutout hash. Omit the option for an existing
single-icon asset. A supplied mask must match the tile after extraction.

`auto` preserves existing transparency; otherwise it removes **border-connected** near-white exterior (default tolerance 8/255), trims by the alpha bounds and adds eight transparent pixels of margin. A nonuniform border, clipped foreground, blank result or opaque output fails. White enclosed details remain. Enclosed background holes and antialias halos may need a mask, a targeted regeneration, or vector replacement; do not silently raise tolerance until pale features vanish.

For an actually single-colour glyph composited on white, declare its exact foreground colour to recover antialiased alpha and remove white edge contamination analytically:

```sh
python scripts/prepare_icon.py raw/weather.png --output assets/weather.png --foreground '#0072B2'
```

This mode treats white holes as transparent. It rejects inconsistent multi-colour pixels and is inappropriate for white-filled objects. For a reviewed segmentation matte, supply a local grayscale mask (white = keep; black = remove; gray = partial alpha), with the same oriented dimensions:

```sh
python scripts/prepare_icon.py raw/icon.png --mask work/icon-mask.png --output assets/icon.png
```

An RGBA mask uses its alpha channel. `--unmatte-white` additionally removes white colour contamination using that mask; use it only when the source really was composited on white. Native alpha is preserved without this flag. The helper never upscales the asset or stretches its proportions. It writes the cutout PNG, a white/dark/checkerboard preview and a JSON record with input/output hashes and the actual operation.

### GitHub tools for harder cutouts

Official sources inspected 2026-11-23; re-check the installed version and exact checkpoint before use:

| Option | Useful role | Selection constraint |
|---|---|---|
| [rembg](https://github.com/danielgatis/rembg) | Local model inference and mask/edge workflows for more complex artwork | MIT software; checkpoint licences differ. Current upstream also includes cloud backends and a BRIA default: explicitly select an allowed **local** model, rather than calling an unspecified default. Session reuse helps a batch. Review first-run weight download, size, checksum and licence; never hide it inside diagram rendering. |
| [BiRefNet official implementation](https://github.com/ZhengPeng7/BiRefNet) | A candidate when fine foreground boundaries defeat simple exterior removal | More inference/dependency work; inspect the exact official weights, terms and hardware needs. Natural-image benchmarks do not prove superiority for small scientific icons. No automatic `trust_remote_code` execution. |
| [BRIA RMBG-2.0 model card](https://huggingface.co/briaai/RMBG-2.0) | An alternative only when the intended use is permitted | Its model terms and gated access differ from rembg's software licence; do not assume unrestricted commercial use. |

These are candidate tools, not a benchmark ranking. Compare the actual icon on white, dark and checkerboard backgrounds before accepting a mask. Do not upload private assets to a hosted removal service by default. No model-specific wrapper is bundled: the deterministic helper accepts a reviewed local matte from any suitable tool, avoiding version-dependent downloads or licensing surprises.

## Place and verify

Use crisp flat monochrome/two-tone vector icons (`scripts/vector_icons.py` — 61 built-in 24×24 icons — or clean local SVGs) or high-DPI transparent PNG assets. Crop only exterior empty space; retain uniform stroke weights matched to box borders (`0.85–1.25 pt`) so visual weight never clashes across the figure. Match **optical** size to surrounding typography: inline status pill icons (`badge_icon`) render at **`~1.15×` badge font height** (`7–9 pt`), inline title icons (`placement: "title"`) render at **`1.0×–1.25×` label font height** (`8–11 pt`), and standalone biological/instrument specimen glyphs (`fixed`) render at `18–32 pt` outside text boxes with clear `4–8 pt` margin. Keep icon colours consistent with lane/role colours and do not use colour alone to carry meaning. Labels remain authoritative; an icon must not replace a required methodological label, and every icon in a peer class (such as `snowflake` for `FROZEN` and `flame` for `TRAINABLE`, per *DeSAM* and *Med-SA*) must be applied symmetrically rather than stamped on a single isolated module.

### Find the position, not a compulsory icon column

Start with the readable icon-free layout. Do not widen every node, add an isolated icon above text inside just one neural block, or reserve a tall left strip simply because an icon exists. Consider:

| Candidate | Works well when | Watch for |
|---|---|---|
| Inside a compact pill badge (`node.badge_icon`) | Parameter training status or gate state across modules (*DeSAM* / *Med-SA* convention: `snowflake` + `FROZEN`, `flame` + `TRAINABLE`) at `~1.15×` pill font height (`7–9 pt`) | Apply symmetrically across all trainable/frozen modules in the figure; keep pill text+icon contrast `>= 4.5:1`. |
| Inline left of title (`placement: "title"`) | Compact sibling cards with shared domain nouns (`database`, `microscope`, `dna`) scaled `1.0×–1.25×` label height (`8–11 pt`) | Avoid inside `token_strip` / `matrix` boxes or on only one head of an aligned multi-head stack. |
| Standalone outside anchor (`fixed`) | Q1 *Nature Methods* / *Cell* / *Science* schematics where anatomical, wet-lab, or sensor glyphs sit beside input specimens or output readouts | Maintain `4–8 pt` clearance from box borders, arrows, and group frames; match card border stroke weight. |
| Above title (`placement: "top"`) | Standalone visual-first specimen/entity cards without dense technical subtitles (`14–22 pt` emblem above short caption) | Never place an arbitrary large generic icon (`neural_net`) over text inside a single transformer/encoder block while sibling blocks lack icons. |
| No icon | Pure tensor shapes, matrix operations, mathematical stages, and canonical layer architectures (*SAM*, *UNETR*) where geometry and labels are clearer alone | Omit purely decorative chartjunk icons; follow Rougier's "Message Trumps Beauty". |

If the position is uncertain or the icon reduces useful fill, render two or three plausible candidates with the same labels, font sizes and icon family. Discard clipping, overlap or minimum-font failures. Compare extra wraps, required box/canvas growth, unused icon-strip space and optical balance at print size. Prefer the compact readable candidate, not the one with the largest icon or a colour-filled box. Use consistent placement for comparable nodes unless their content justifies a difference. Save a short candidate/choice note with the QA files. The agent makes this design choice; the renderer checks a chosen layout and does not claim a universal aesthetic optimiser.

The bundled renderer accepts an optional top-level `icons` list:

```json
"icons": [
  {"id":"records-symbol", "path":"assets/records.png", "node":"records",
   "placement":"title", "size_pt":[18,18], "gap_pt":4, "alt":"Stored records"}
]
```

Paths are relative to the JSON specification directory and must stay inside it. `placement: "title"` measures and centres an inline icon/title cluster side-by-side with full-width detail underneath. `placement: "top"` with `size_pt` and optional `gap_pt` (recommended for top-center icons above bold headings) measures and vertically centres `[icon -> gap -> title -> detail]` together inside `content_box` so the icon never hugs the top ceiling or drifts away from its title. Both measured modes require `size_pt` instead of a fixed `box`, one attached icon for that node, no `icon_space_pt`, and stacked text. For explicit fixed icon strips (`left`, `right`, or legacy `top`), give a `box` and `icon_space_pt` on the node to reserve the corresponding strip. On composite semantic shapes whose `text_box` starts below a structural top header band (such as `token_strip`), `placement: "top"` anchors the icon cleanly inside `text_box` below that band's divider rather than overlapping the header segments. Old in-node records without a placement retain left-strip behaviour. Standalone fixed icons omit `node` and retain an explicit box. The renderer fits without stretching, checks native resolution (at least 300 DPI at final placement for raster assets, or native vector fidelity for SVG icons), node/label/connector collisions, and embeds assets in SVG/PDF. It records resolved positions and the selected mode in QA. See [rendering](rendering.md) for the full contract. Raster icon inputs remain **raster icons** in vector exports; supply native SVG icons when pure vector exports are required.

Inspect raw image, prepared cutout, a coloured-node composite, full figure and actual print-size figure. Check halos, white rectangles, jagged edges, missing interior features, unintended detached marks, recognisability and palette/weight consistency. A successful mask/geometry check does not prove semantic correctness or visual quality.

Deliver the figure, prepared assets, reproducible source and an asset ledger: semantic ID, placement, sheet prompt and path or other local source, crop bounds, generator/model when known, source terms when relevant, output hashes, background operation and actual visual review. Note any required AI-use disclosure for the target venue. Distinguish generation, local authoring, automated checks and visual inspection.
