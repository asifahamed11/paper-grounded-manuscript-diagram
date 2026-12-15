<div align="center">

<h1>Paper-Grounded Manuscript Diagram</h1>

<p><strong>Ground scientific figures in peer-reviewed precedents &amp; source code. Verify print geometry. Export 1:1 editable SVG, PDF, EPS &amp; Draw.io locally.</strong></p>

<p>
  <a href="https://github.com/asifahamed11/paper-grounded-manuscript-diagram/actions/workflows/validate.yml"><img src="https://github.com/asifahamed11/paper-grounded-manuscript-diagram/actions/workflows/validate.yml/badge.svg" alt="CI Validation"></a>
  <img src="https://img.shields.io/badge/Standard-Agent_Skills-6366F1?style=flat-square" alt="Agent Skills standard">
  <img src="https://img.shields.io/badge/Renderer-Free_Local_Python_3.10%2B-10B981?style=flat-square" alt="Free local Python 3.10+ renderer">
  <img src="https://img.shields.io/badge/Exports-SVG_%C2%B7_PDF_%C2%B7_EPS_%C2%B7_Draw.io-0072B2?style=flat-square" alt="Editable SVG PDF EPS Draw.io">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-64748B?style=flat-square" alt="License: MIT"></a>
</p>

<p>
  <a href="#before-vs-after">Before vs. After</a> &middot;
  <a href="#how-it-works">5-Stage Pipeline</a> &middot;
  <a href="#showcase-gallery">Showcase Gallery</a> &middot;
  <a href="#built-for-real-publishing-standards">Shapes &amp; Profiles</a> &middot;
  <a href="#quickstart">Quickstart</a> &middot;
  <a href="#privacy-integrity">Privacy &amp; QA Gates</a>
</p>

</div>

---

An open [Agent Skills](https://agentskills.io) package and offline Python rendering toolkit for **Claude Code, Codex CLI, Antigravity, Cursor, and Gemini CLI**. Instead of prompting an LLM to guess a generic box-and-arrow flowchart, this skill inspects your manuscript and code, studies comparable published figures, enforces deterministic print-width geometry checks, preserves editorial Step 3 visual grammar cleanly in editable vector geometry, and exports publication-ready **SVG, PDF, EPS, high-DPI PNG, TIFF, and `1:1` native Draw.io** deliverables.

<h2 id="before-vs-after">Before vs. After: Same Prompt, Same Paper, Same Code</h2>

<p align="center">
  <a href="assets/readme/hero-comparison.png">
    <img src="assets/readme/hero-comparison.png" alt="Side-by-side comparison of generic AI diagram versus Paper-Grounded Manuscript Diagram on the same hybrid retrieval manuscript and code" width="100%">
  </a>
</p>

<p align="center">
  <sub>
    <strong>Inspect the reproducible baseline &amp; inputs:</strong>
    <a href="assets/readme/comparison-prompt.txt">Prompt</a> &middot;
    <a href="examples/manuscript-to-figure/manuscript.md">Manuscript</a> &middot;
    <a href="examples/manuscript-to-figure/retrieval.py">Code</a> &middot;
    <a href="examples/manuscript-to-figure/figure-review.md">5-Paper Figure Review</a>
  </sub>
</p>

---

## What You Ask &rarr; What You Get

| Prompt Intent | Paper Grounding &amp; Layout Rules | Verified Outputs |
|---|---|---|
| *"Draw my medical / multimodal architecture from PyTorch code &amp; real dataset scans without wire confusion."* | Uses open `#FFFFFF` multi-panel canvases, directional `pyramid` funnels, 2.5D `conv_stack` slabs, populated `matrix` coordinates, symmetric `flame`/`snowflake` status `badge_icon` pills, shaded `footer` loss cards, and real `specimen` slices with ROI boxes. | [showcase-medsam.png](assets/readme/showcase-medsam.png), `medsam.svg`, `medsam.pdf`, `medsam.drawio` (`1:1` verified) |
| *"Draw my transformer / neural encoder architecture from `model.py` for an IEEE double-column paper."* | Pairs rules-wise `cuboid`, rounded `tensor`, rounded `layer`, `operator`, and `pyramid` shapes at `515 pt` width using the full colorblind-safe `okabe-ito` palette (`1.0 pt` strokes, `5.0 pt` corners, optional legends omitted). | `figure.svg`, `figure-outlined.svg`, `figure.pdf`, `figure.eps`, `figure.drawio`, `figure-print-size.png`, `figure-qa.json` |
| *"Turn `methods.md` into a 3-panel translational workflow with domain icons."* | Anchors symmetric optical-scale icons (`1.0x–1.25x` label height or ImageGen flat PNGs cleaned via `prepare_icon.py`), aligns Panels A–C cleanly, and omits legends unless requested. | `multi-panel.svg`, `multi-panel.pdf`, `multi-panel.drawio`, verified print preview &amp; geometry receipt |
| *"Lay out my PRISMA screening criteria without crossing exclusion lines."* | Runs `plan_diagram.py --compare-layouts` across directions, routes decision exits around same-rank peers with `0` overlaps/crossings. | `selection.svg`, `selection-topology.png`, `selection.tiff`, `selection.drawio`, `-source.json` |
| *"Illustrate a figure needing curved residual arcs, curly braces, or embedded plots/heatmaps."* | Step 4 detects orthogonal-box limits and routes directly to a custom vector SVG / Matplotlib script grounded in the same Figure Contract. | Custom publication SVG / PDF inspected at target print width |

---

<h2 id="how-it-works">How the 5-Stage Grounded Pipeline Works</h2>

Invoke the skill against a draft, manuscript, codebase, or experimental outline:

```text
Use $paper-grounded-manuscript-diagram to draw the architecture diagram from methods.md and model.py.
Inspect 5 peer-reviewed figures first, target ieee-double width, and verify print-size readability.
```

<p align="center">
  <a href="assets/readme/showcase-pipeline.png">
    <img src="assets/readme/showcase-pipeline.png" alt="Five-stage paper-grounded manuscript diagram workflow built with the skill itself" width="100%">
  </a><br>
  <sub><strong>Generated directly using this skill</strong> (<a href="templates/skill-pipeline.json">source JSON</a>) &mdash; Stages 1–3 build evidence &amp; custom ImageGen assets; Stage 4 routes cleanly between editable JSON/Draw.io flows and custom vector SVG; Stage 5 runs geometry &amp; print QA.</sub>
</p>

### Machine-Checked Quality Gates

| Gate / Flag | Scope | What Fails the Build |
|---|---|---|
| `--check-only` / `--layout-only` | Stdlib-only preflight | Malformed nodes, out-of-canvas bounds, non-orthogonal segments, cramped spacing advisories |
| `--require-contract` | Communicative intent | Missing central reader question, claim–element mapping, or physical target width |
| `--require-sources` | Evidence provenance | Substantive nodes, edges, annotations, or legend claims missing method/code/dataset `source_refs` |
| `--require-shape-review` &amp; `--require-design-review` | Visual precedent trace | Unmapped node shapes or design choices missing cited observations from `design_review` |
| `--require-paper-figures` | Literature grounding | Fewer than `N` (default `5`) distinct inspected published paper figures recorded in `sources` |
| Renderer Geometry QA | Print-ready correctness | Label overflow at min pt, `< 4.5:1` text contrast, `< 3.0:1` connector contrast, overlaps, unexpected crossings, or missing font glyphs |
| `validate_svg.py` &amp; `verify_drawio.py` | Post-export validation | Active/external SVG injection risks (`<script>`, `<animate*>`, `@import`, remote URLs), missing `viewBox`, or broken `.drawio` Desktop render |

---

<h2 id="showcase-gallery">Publication Showcase Gallery</h2>

Every figure below was freshly rendered from reproducible JSON specifications in [`templates/`](templates/) using our calibrated **9-color Okabe–Ito Color Universal Design (CUD)** engine (`okabe-ito` — chromatic hues plus crisp neutral **White `#FFFFFF`** and Ink, `1.0 pt` role strokes, rounded `5.0 pt` corners across method silhouettes with sharp `0 pt` boundaries for `specimen` images, symmetrical leading pill `badge_icon` glyphs, zero unrequested legends, and `1:1` PNG &harr; Draw.io parity) and verified with geometry QA, `validate_svg.py`, and `verify_drawio.py`.

<p align="center">
  <a href="assets/readme/showcase-medsam.png">
    <img src="assets/readme/showcase-medsam.png" alt="Flagship MedSAM architecture and inference diagram grounded in PyTorch code, 6 published papers, real CT slices, directional pyramid, 2.5D conv stacks, populated coordinate matrices, symmetric flame/snowflake status pills, and shaded loss footer" width="100%">
  </a><br>
  <strong>1. MedSAM Prompted Segmentation Architecture &amp; Inference &middot; Blind Repo Benchmark &middot; <code>okabe-ito</code> + White</strong><br>
  <sub>Grounded strictly in PyTorch code (<code>bowang-lab/MedSAM@d71e8a1</code>) &amp; 6 peer-reviewed precedents: open white multi-panel canvas + vertical divider, authentic axial CT <code>specimen</code> with <code>--box "[95, 255, 190, 350]"</code> ROI, directional ViT-B <code>pyramid</code>, 2.5D <code>conv_stack</code> slabs, populated corner-coordinate &amp; token <code>matrix</code> motifs, symmetric leading <code>flame</code>/<code>snowflake</code> <code>badge_icon</code> pills, zero-crossing prompt routing, shaded <code>Optimization / Loss</code> footer, and no unrequested legend (<a href="templates/medsam-architecture.json">source JSON</a>).</sub>
</p>

<p align="center">
  <a href="assets/readme/showcase-drawio-parity.png">
    <img src="assets/readme/showcase-drawio-parity.png" alt="Side-by-side verification showing 600 DPI Matplotlib PNG vector output matching Native Editable Draw.io Desktop XML render 1:1" width="100%">
  </a><br>
  <strong>2. 1:1 PNG &harr; Native Editable Draw.io Parity &middot; Verified with Draw.io Desktop</strong><br>
  <sub>Editable <code>.drawio</code> output preserves measured <code>matrix</code> column/row headers, offset beside-arrow labels (<code>no_mask</code>, <code>src</code>, <code>Bilinear</code>, <code>gt 256</code>), rounded <code>conv_stack</code> plates, flush rounded <code>footer</code> borders, vector <code>badge_icon</code> SVGs, and synchronized host font metrics.</sub>
</p>

<p align="center">
  <a href="assets/readme/showcase-transformer.png">
    <img src="assets/readme/showcase-transformer.png" alt="Vision-Transformer multi-scale feature architecture rendered with cuboid, rounded tensor, rounded layer, operator, and pyramid shapes in Okabe-Ito colors" width="100%">
  </a><br>
  <strong>3. Vision-Transformer Architecture &middot; <code>okabe-ito</code> &middot; IEEE Double-Column (<code>515 pt</code>)</strong><br>
  <sub>Rules-wise <code>cuboid</code> volume slab, rounded <code>tensor</code> embedding stack, rounded neural <code>layer</code>s inside a dashed block, circular <code>+</code> operator, residual skip, and rounded <code>pyramid</code> decoder (<a href="templates/transformer-architecture.json">source JSON</a>).</sub>
</p>

<p align="center">
  <a href="assets/readme/showcase-architecture.png">
    <img src="assets/readme/showcase-architecture.png" alt="Horizontal double-column ML training and calibration pipeline rendered with Okabe-Ito palette and IEEE double-column profile" width="100%">
  </a><br>
  <strong>4. ML Training &amp; Calibration Pipeline &middot; <code>okabe-ito</code> &middot; IEEE Double-Column (<code>515 pt</code>)</strong><br>
  <sub>Stacked rounded <code>tensor</code> corpus, rounded <code>layer</code> modules, Matplotlib mathtext, <code>document</code> test split, validation feedback loop, and leakage-free evaluation path (<a href="templates/ml-architecture.json">source JSON</a>).</sub>
</p>

<p align="center">
  <a href="assets/readme/showcase-multipanel.png">
    <img src="assets/readme/showcase-multipanel.png" alt="Three-panel translational biomarker validation pipeline with custom ImageGen icons in Okabe-Ito colors" width="100%">
  </a><br>
  <strong>5. Three-Panel Translational Biomarker Study &middot; Inline Optical Icons &middot; <code>okabe-ito</code></strong><br>
  <sub>Coordinated Panels A–C featuring flat-vector icons aligned inline beside titles (<code>placement: "title"</code>) and cleanly alpha-cut with <code>prepare_icon.py</code> (<a href="templates/multi-panel-method.json">source JSON</a>).</sub>
</p>

<table>
  <tr>
    <td width="54%" align="center" valign="top">
      <a href="assets/readme/showcase-framework.png">
        <img src="assets/readme/showcase-framework.png" alt="Parallel study framework with matched paths and dashed context links" width="100%">
      </a><br>
      <strong>6. Parallel Research Framework</strong><br>
      <sub>Retrospective vs. prospective tracks with centered headers, CUD White baseline cards, and dashed context-only interpretation links (<a href="templates/parallel-study.json">source JSON</a>).</sub>
    </td>
    <td width="46%" align="center" valign="top">
      <a href="assets/readme/showcase-prisma.png">
        <img src="assets/readme/showcase-prisma.png" alt="Selection workflow showing screening, eligibility decision and recorded exits" width="100%">
      </a><br>
      <strong>7. Auto-Planned PRISMA Screening Flow</strong><br>
      <sub><code>plan_diagram.py</code> multi-lane DAG layout routing the right decision tip past peer exclusions with 0 crossings (<a href="templates/review-selection-method.json">source JSON</a>).</sub>
    </td>
  </tr>
</table>

---

<h2 id="built-for-real-publishing-standards">Shapes, Palettes &amp; Journal Profiles</h2>

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>28 Native Shapes &amp; 5 Specialized Layout Modes</h3>
      <ul>
        <li><strong>Neural &amp; Tensor Architectures:</strong> <code>cuboid</code>, <code>conv_stack</code>, directional <code>pyramid</code> (<code>up</code>/<code>down</code>/<code>left</code>/<code>right</code>), <code>matrix</code>, <code>token_strip</code>, <code>layer</code>, <code>tensor</code>, <code>grid</code>, <code>operator</code> (with optional <code>+</code>/<code>-</code> quadrants) &amp; two-zone <code>footer</code> loss/training bands</li>
        <li><strong>Workflow, Imaging &amp; Domain Roles:</strong> <code>process</code>, <code>data</code>, <code>input</code>, <code>decision</code>, <code>terminator</code>, <code>document</code>, <code>external</code>, <code>state</code>, <code>event</code>, <code>compartment</code>, <code>latent</code>, <code>lifeline</code>, <code>activation</code>, <code>timeline_bar</code>, <code>membrane</code>, <code>plot_inset</code>, <code>specimen</code> (sharp-framed local dataset, Grad-CAM &amp; prediction images with <code>scale_bar</code>, <code>roi_box</code> &amp; uniform <code>colorbar</code>)</li>
        <li><strong>Hierarchy &amp; Auto Modes:</strong> <code>group</code>, <code>header</code>, plus <code>plan_diagram.py --mode sequence|erd|timeline|venn|mindmap</code> (incl. SQL DDL parsing) and 13 UML/Crow's Foot/T-bar markers</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>Journal-Calibrated Export Profiles</h3>
      <ul>
        <li><strong>IEEE:</strong> <code>ieee-single</code> (88 mm) &amp; <code>ieee-double</code> (181 mm)</li>
        <li><strong>Nature / Springer / Elsevier:</strong> <code>nature-single</code> (89 mm), <code>nature-double</code> (183 mm), <code>springer-lncs</code> (122 mm), <code>elsevier-double</code> (190 mm)</li>
        <li><strong>PLOS ONE:</strong> <code>plos-one</code> (66.8–190.5 mm, 300–600 DPI, LZW TIFF &lt; 10 MB)</li>
      </ul>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>Four Editorial &amp; Scientific Themes + Status Icons</h3>
      <ul>
        <li><strong>Colorblind-Safe 9-Color Okabe–Ito CUD Default + Editorial Themes:</strong> <code>okabe-ito</code> *(default: WCAG-verified Okabe–Ito fills &amp; strokes across Blue `#0072B2`, Sky Blue `#56B4E9`, Bluish Green `#009E73`, Orange `#E69F00`, Vermillion `#D55E00`, Reddish Purple `#CC79A7`, Yellow `#F0E442`, Obsidian/Black, and CUD neutral **White `#FFFFFF`**)* plus <code>tol-muted</code>, <code>nature-editorial</code>, and <code>print-mono</code></li>
        <li><strong>Symmetrical Status Icons (<code>badge_icon</code>) + 61 Built-In Vector Icons + Bioicons CC-0:</strong> Pair compact leading <code>flame</code> / <code>snowflake</code> status glyphs cleanly inside parameter pills (<code>1.15x</code> badge font), use 61 built-in 24&times;24 vector icons (<code>--list-icons</code>), prepare ImageGen symbols via <code>prepare_icon.py</code>, or fetch CC-0/MIT/BSD SVGs with <code>fetch_bioicons.py</code></li>
        <li><strong>Optional Legends Only:</strong> Legends stay omitted by default unless you explicitly ask to include a legend</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3 id="every-format-reviewers--co-authors-ask-for">Editable &amp; Submission-Ready Exports</h3>
      <ul>
        <li>Editable <code>.svg</code> (live <code>&lt;text&gt;</code>) &amp; font-independent Outlined <code>.svg</code></li>
        <li>Vector <code>.pdf</code> &amp; <code>.eps</code> + 600-DPI &amp; <code>1:1</code> Print-Size <code>.png</code> + label-free <code>-topology.png</code></li>
        <li><strong>1:1 Native Draw.io</strong> (<code>.drawio</code>) preserving stencil shapes, <code>matrix</code> headers, rounded <code>footer</code> cards, SVG <code>badge_icon</code>s, offset edge labels &amp; synchronized fonts</li>
        <li>Lossless RGB LZW <code>.tiff</code>, portable <code>-source.json</code> &amp; auditable <code>-qa.json</code></li>
      </ul>
    </td>
  </tr>
</table>

---

<h2 id="quickstart">30-Second Quickstart</h2>

### 1 · Install as an AI Coding Agent Skill

Copy or clone this repository into your host's skill directory (see [platform compatibility guide](references/platform-compatibility.md)):

```bash
# Claude Code (personal skills)
git clone https://github.com/asifahamed11/paper-grounded-manuscript-diagram.git ~/.claude/skills/paper-grounded-manuscript-diagram

# Codex CLI / Agents standard (~/.agents/skills)
git clone https://github.com/asifahamed11/paper-grounded-manuscript-diagram.git ~/.agents/skills/paper-grounded-manuscript-diagram

# Antigravity global skills (~/.gemini/config/skills)
git clone https://github.com/asifahamed11/paper-grounded-manuscript-diagram.git ~/.gemini/config/skills/paper-grounded-manuscript-diagram
```

Then ask your agent:

```text
Use $paper-grounded-manuscript-diagram to draw my method from methods.md.
Ground it in at least 5 peer-reviewed published diagrams, choose domain-appropriate shapes,
verify at 1:1 print size, and export SVG, PDF, PNG, and native Draw.io.
```

### 2 · Run Locally in Python (No Paid API Required)

Rendering uses Python 3.10+, `matplotlib`, and `Pillow` (plus optional `PyMuPDF` and `pypdf` for PDF inspection and font-embedding checks).

```bash
python -m pip install -r requirements-render.txt
python scripts/plan_diagram.py --doctor

# Auto-plan a selection flowchart and inspect topology, SVG, and Draw.io
python scripts/plan_diagram.py templates/review-selection-method.json \
  --output-dir demo --stem selection --drawio \
  --require-contract --require-sources --compare-layouts --topology-preview

# Render the full 6-paper-grounded MedSAM benchmark architecture with native Draw.io parity
python scripts/render_diagram.py templates/medsam-architecture.json \
  --output-dir demo --stem medsam --dpi 600 --drawio \
  --require-contract --require-sources --require-design-review --require-shape-review --require-paper-figures --min-paper-figures 5
python scripts/validate_svg.py demo/medsam.svg
python scripts/verify_drawio.py demo/medsam.drawio

# Render an IEEE double-column transformer architecture with full checks
python scripts/render_diagram.py templates/transformer-architecture.json \
  --output-dir demo --stem transformer --profile ieee-double --drawio --require-sources
```

Run the test suite to verify your local environment:

```bash
python -m unittest discover -s tests -v
```

---

<details>
<summary><strong>Repository Structure &amp; Helper CLI Reference</strong></summary>

```text
paper-grounded-manuscript-diagram/
├── SKILL.md                       # 5-stage instructions & Step 4 aesthetic/custom-vector gate
├── agents/openai.yaml             # Host integration metadata
├── assets/readme/                 # Refreshed hero, MedSAM & 1:1 Draw.io parity showcase images
├── examples/manuscript-to-figure/ # Complete worked hybrid-retrieval example & 5-paper review
├── references/                    # Domain guides (design system, scientific shapes, QA, rendering)
├── scripts/
│   ├── fetch_papers.py            # OpenAlex, arXiv & Crossref metadata + OA link search (stdlib)
│   ├── score_papers.py            # Transparent paper candidate scoring
│   ├── extract_pdf_figures.py     # PyMuPDF page rendering & caption indexing
│   ├── build_contact_sheet.py     # Labeled figure thumbnail sheet for visual review
│   ├── figure_review.py           # Strict contract, source-ref, design-review & shape checks
│   ├── node_shapes.py             # 28 native shapes + directional pyramids & rounded Draw.io stencils
│   ├── matrix_motifs.py           # Populated one-hot, sequence & weight matrices with contrast ink
│   ├── specimen_panels.py         # Framed opaque specimen images, scale bars, ROI & colorbars
│   ├── edge_markers.py            # 13 semantic markers (UML, Crow's Foot, T-bar) & curved Bezier routes
│   ├── plot_insets.py             # Pure-vector inset plots (bar, curve, heatmap, gradient) & axes helper
│   ├── domain_layouts.py          # Deterministic sequence, SQL ERD, timeline, Venn & mindmap builders
│   ├── fetch_bioicons.py          # Bioicons CC-0/MIT/BSD SVG search/fetcher & optional RDKit helper
│   ├── themes.py                  # nature-editorial, tol-muted, okabe-ito & print-mono presets
│   ├── vector_icons.py            # 61 pure-vector icons (incl. flame/snowflake) + sanitized SVG loader
│   ├── prepare_icon.py            # Local RGBA matte cleanup & sprite cutout helper
│   ├── plan_diagram.py            # Layered DAG/feedback & --mode domain auto-planner
│   ├── render_diagram.py          # Explicit renderer, badge_icon, geometry QA & SVG/PDF/EPS/PNG/TIFF export
│   ├── export_drawio.py           # 1:1 native editable diagrams.net XML generator
│   ├── verify_drawio.py           # Local Draw.io Desktop headless render verification
│   └── validate_svg.py            # Structural & security SVG check
├── templates/                     # 12 JSON templates (incl. medsam-architecture) + MedSAM CT slices
└── tests/                         # Unit & integration test suite (unittest)
```

</details>

---

<h2 id="privacy-integrity">Local-First Privacy, Scientific Integrity &amp; Scope</h2>

- **Private by default:** Unpublished manuscripts, code, and local PDFs never leave your machine when running the CLI or local renderer. Hosted generation is used only when you explicitly invoke an external ImageGen model on public/sanitized briefs.
- **No fabricated citations or evidence:** `--require-sources`, `--require-design-review`, `--require-shape-review`, and `--require-paper-figures` verify provenance locally offline; final scientific claims, access confirmation, and visual inspection remain explicit human/agent review checkpoints.
- **Documentation links:**
  [Skill Instructions](SKILL.md) &middot;
  [Design System](references/design-system.md) &middot;
  [Shape Selection Guide](references/scientific-shapes.md) &middot;
  [Specimen Images Guide](references/specimen-images.md) &middot;
  [Domain Diagram Recipes](references/domain-diagram-recipes.md) &middot;
  [Paper Research Protocol](references/paper-research-protocol.md) &middot;
  [Method-to-Figure Guide](references/method-to-figure.md) &middot;
  [Rendering Contract](references/rendering.md) &middot;
  [QA Guide](references/quality-assurance.md) &middot;
  [Contributing](CONTRIBUTING.md) &middot;
  [MIT License](LICENSE)
