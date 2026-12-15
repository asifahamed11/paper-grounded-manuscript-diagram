# Default Figure Design System

## 1. Palette

Use the venue or project palette when specified. Otherwise default to the calibrated **complete 9-color Okabe–Ito Color Universal Design (CUD)** system (`okabe-ito` — chromatic hues plus neutral `#FFFFFF` White and Black/Obsidian), using `tol-muted`, `nature-editorial`, or `print-mono` when specifically requested.

### Okabe–Ito (CUD 9-Color System)

| Role | Color | Hex |
|---|---|---|
| Canvas / neutral baseline / specimen surround | White | `#FFFFFF` |
| Neutral / text | Black | `#000000` |
| Primary accent | Blue | `#0072B2` |
| Secondary accent | Bluish green | `#009E73` |
| Supporting accent | Sky blue | `#56B4E9` |
| Highlight | Orange | `#E69F00` |
| Alert / emphasis | Vermillion | `#D55E00` |
| Secondary category | Reddish purple | `#CC79A7` |
| Caution accent | Yellow | `#F0E442` |

**White (`#FFFFFF`) scientific rules:**
- Use White (`#FFFFFF`) for the figure canvas, empirical image/specimen card backing (preventing simultaneous chromatic contrast distortion), `compartment` / `plot_inset` surfaces, inverted high-contrast titles on deep `#0072B2` headers (`5.19:1`), and neutral reference/baseline cards framed by a `>= 3:1` chromatic stroke (`#0072B2` or `#0F172A`).
- Never place low-contrast Yellow (`#F0E442`) text or thin hairlines directly on White (`#FFFFFF`) (`1.28:1` contrast); always outline yellow fills with dark Ink or Vermillion (`#D55E00`, `3.87:1`).

### Scientific Palette Themes

The themes set flat defaults. Check the actual text, background and connector colors in each figure.

| Theme | Best For | Role Fills (`process`, `data`, `input`, `decision`, `terminator`, `base`) | Text / Detail / Connectors | Card Polish (All `shadow: false`, `arrow_scale: 7.0`) |
|---|---|---|---|---|
| `okabe-ito` *(Recommended Default)* | All publication workflows, ML/AI architectures, imaging pipelines & domain diagrams | `#D6EEFA`, `#BCE0F2`, `#EED0E0` (`#C4E8FC` for `input`/`token_strip`, `#FAF082` Yellow for `operator`), `#F7D994`, `#B3E6D8`, `#FFFFFF` (`base`, `specimen`, `plot_inset`, `compartment`) | `#0F172A` / `#1E293B` / `#1E293B` | Complete 9-color CUD Okabe–Ito fills (incl. crisp `#FFFFFF` neutral/specimen cards) & `#0072B2` / `#D55E00` / `#009E73` / `#B25287` strokes (`1.0 pt`), `5.0 pt` rounded method corners, `0 pt` sharp `specimen` frames |
| `nature-editorial` | Muted Oxford-toned editorial figures when restrained steel/sand/sage is requested | `#EEF4FA`, `#D8E7F5`, `#E6E2F3`, `#F8E6CE`, `#D4EDE4` | `#0F172A` / `#1E293B` / `#1E293B` | Oxford steel, warm sand, pine sage; `0.9 pt` borders, `5.0 pt` rounded corners |
| `tol-muted` | Colorblind-safe multi-category workflows (Paul Tol Muted standard) | `#FFFFFF`, `#EEF1F9`, `#EDF7F5`, `#FAF7EB`, `#EDF5EF` | `#111827` / `#4B5563` / `#2D3748` | Indigo, teal, olive, forest & wine accents; `0.75 pt` borders, `5.0 pt` rounded corners |
| `print-mono` | Grayscale & B&W print proceedings | `#FFFFFF`, `#F3F4F6`, `#E5E7EB`, `#F9FAFB`, `#F3F4F6` | `#111827` / `#4B5563` / `#111827` | Grayscale-only, flat vector, `0.75 pt` borders, `4.0 pt` rounded corners |

### Palette rules

- Use two to four colors in most figures; use more only when categories require them.
- Keep text dark and high contrast. The renderer checks text at 4.5:1 and samples connectors at 3:1 against their background.
- Avoid yellow text or thin yellow lines on white.
- Do not rely on color alone to distinguish categories.
- Use the same semantic color consistently across related panels.
- Carry a branch accent along its route when doing so helps readers trace a distinct input, comparison, feedback or contextual link. Keep its source, destination and other meaning cues visible in grayscale.
- Check the figure in grayscale when practical.

## 2. Shapes and semantics

- Rounded rectangles are the default for ordinary process and information blocks.
- Use standard decision diamonds, terminators, input/output shapes, and map symbols when the diagram convention calls for them.
- Keep corner radii consistent across ordinary boxes and headers. Give decision/input silhouettes gently rounded vertices too; retain their role rather than replacing all shapes with circles.
- Avoid excessive nested containers and decorative shapes.
- Use borders sparingly and consistently.
- **Accent stripes**: Use `node.accent: "left"` or `"top"` with `node.accent_color` to visually highlight stage entry points or distinct data modalities without overwhelming the card fill.
- **Stage & status pill badges**: Use `node.badge` (e.g., `STAGE 1`, `FROZEN`, `TRAINABLE`) anchored cleanly at the top-left text area, optionally paired with a crisp leading inline `node.badge_icon` (`snowflake` for frozen params, `flame` for trainable weights, `shield`, `check`, scaled `~1.15×` badge font). Ensure `badge_fill` provides >= 4.5:1 contrast against badge text and icon.
- **Group containers**: Use `shape: "group"` with `container_fill` (e.g. `#F8FAFC`) and `border_style: "solid"` or `"dashed"` (or `"none"` for open white multi-panel headers) to demarcate sub-systems and logical stages.
- **Vector icons**: Use the built-in 61-icon 24×24 vector library cleanly for semantic clarity (`snowflake`/`flame` in status badges, `dna`/`flask`/`cell` for wet-lab or specimen anchors). Match border stroke weight (`0.85–1.25 pt`), apply symmetrically across sibling nodes, and omit icons on pure mathematical/tensor stages. Avoid decorative clip-art.

## 3. Typography

- Use one sans-serif family unless the journal requires otherwise.
- Choose fonts likely to be available in the host environment; embed fonts in final exports when permitted and supported.
- Keep a clear hierarchy among panel titles, node labels, annotations, and footnotes.
- Avoid tiny text. Review the figure at its actual intended print size.
- Follow journal specifications first; there is no single font size suitable for every journal and figure dimension.
- Use proper subscripts, superscripts, Greek letters, symbols, and units. Do not approximate scientific notation with awkward plain-text substitutes when proper typography is available.

## 4. Spacing and alignment

Use a compact, balanced layout by default. Fit the canvas to the organised content within the venue's dimensions; size boxes around readable text and group title/detail tightly. Reduce oversized boxes, excess outer margins and empty inter-panel corridors before adding more elements. Follow [density and whitespace](layout-density.md) for composition and measured review; a fill percentage is an advisory, not a reason to crowd the figure.

- Use a consistent grid and equal gaps between comparable nodes.
- Align edges and centers deliberately.
- Keep enough whitespace around groups and between labels and connectors.
- Maintain consistent inner padding.
- Avoid crowding nodes against the canvas edge.
- Keep margins balanced.
- Do not let connectors pass through text or unrelated blocks.

## 5. Lines and arrows

- Use consistent connector thickness and arrowhead style. Let arrows carry the visual weight of the reading path when thinner box borders improve the hierarchy.
- Default to rounded caps/joins and smooth filleted connector bends. Use orthogonal control corridors to keep routing clear, and curve the elbows consistently across every diagram type. Hard elbows require an explicit user/venue choice.
- Use solid arrows for the primary flow unless another convention is required.
- Use dashed or dotted lines only when their meaning is explained.
- Route connectors around nodes and labels.
- Avoid unnecessary bidirectional arrows.
- Label feedback loops and conditional branches.

## 6. Canvas and export

- Follow journal dimensions and file requirements when known.
- Prefer vector output (SVG or PDF) for diagrams with text and geometry.
- Also provide a high-resolution PNG when requested or useful.
- For raster-only submission, follow the journal's resolution requirements; 300 dpi is a common baseline for many figure types but is not a universal rule.
- Check final physical size, page bounds, font embedding, transparency, and clipping.
- Use a consistent background.
- Keep editable source alongside exports.

## 7. Visual tone

Draw the reading order before deciding the shapes. Keep consecutive stages on an aligned spine where the relationships allow it. Give peer branches the same level of emphasis. Keep supporting paths to one side when their roles support it, and show exactly where each enters the main path. Use an edge label where two choices would otherwise be ambiguous.

For a small print figure, start with a white page, dark text and clear accents from the chosen palette. Use solid accents or tints according to the role, importance and legibility of each element. Keep important panel colours visible at print size. Give every frame, icon and colour a specific job. Keep comparable gaps consistent, preserve enough space for branches and let typography lead the reading order. Use the source's terminology and read the final lines at the intended width.

At that width, compare an alternative if the first layout looks flat, the arrows are faint or the main stages drift out of alignment. Compare layouts with the same labels and relationships. A slightly taller layout can give annotations and arrowheads the clearance they need.

Aim for:
- precise;
- restrained;
- balanced;
- modern;
- readable;
- scientific.

Avoid:
- childish clip-art;
- excessive gradients;
- glossy 3D effects;
- thick cartoon outlines;
- unnecessary shadows;
- over-saturated backgrounds;
- decorative icons with no informational purpose.

## 8. Human-Crafted Academic Aesthetic (Avoid the AI-Generated Look)

Real top-journal figures (Nature, IEEE, NeurIPS, *Attention Is All You Need*) look human-crafted in Adobe Illustrator, Figma, or LaTeX TikZ. Avoid "AI-generated SaaS card" and "1970s flowchart" tropes:
1. **Flat, vibrant, colorblind-safe Okabe–Ito hierarchy:** Top-tier figures are flat vector schematics with crisp `1.0 pt` role borders, smoothly rounded `5.0 pt` corners (`4.0 pt` in `print-mono`), purposeful semantic color coding (using rich, readable Okabe–Ito tints — never washed-out white boxes or overlapping SaaS shadows/tags), and disciplined alignment.
2. **Typography carries the hierarchy (no heavy all-bold slabs):** Keep plain stage labels clean or reserve **bold** strictly for card headings (when `detail` is present) and key gates (`decision`, `terminator`, `header`), paired with smaller crisp slate subtitles (`detail_color: "#1E293B"`, `detail_font_pt: 8.0`) inside well-proportioned rounded boxes.
3. **Domain-native silhouettes with rounded corners, never SQL cylinders in ML/systems:** Use the right semantic shape per role (`layer` for neural blocks, `tensor` for stacked features, `cuboid` for 3D volumes, `pyramid` for projections/decoders, `operator` for `+`/`Δ`, `document` for splits/reports, `decision` for gates, `terminator` for outcomes) — all keeping smoothly rounded corners (`corner_radius_pt: 5.0`). Never represent neural embeddings or hidden states as SQL `data` cylinders or `input` parallelograms unless genuinely depicting a database or tabular file store.
4. **Restraint & optical symmetry with icons:** An icon-free, typography-led schematic is cleanest for pure tensor/math flows (*SAM*, *UNETR*). When status semantics are needed (`FROZEN` vs `TRAINABLE`), pair a small `~1.15×` `badge_icon` (`snowflake` / `flame`, per *DeSAM* / *Med-SA*) inside all peer status pills rather than floating one decorative glyph inside an isolated encoder block. For biological/instrument emblems, scale `title` inline icons cleanly (`1.0×–1.25×` label height) or place flat symbols `4–8 pt` outside specimen boxes, never mixing heavy 3D clipart with flat `1 pt` schematic cards.
5. **No unrequested legends, clean geometry, and custom vector fallback:** Keep diagrams clean and self-explanatory through direct labels and captions; include a `legend` strip **only when the user explicitly requests one**. Switch to custom vector SVG / Matplotlib composition whenever a figure fundamentally depends on curved residual arcs, curly braces, or embedded plots/heatmaps.
