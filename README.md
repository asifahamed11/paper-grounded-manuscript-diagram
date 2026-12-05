<div align="center">

<h1>Paper-Grounded Manuscript Diagram</h1>

<p>Build editable scientific diagrams from study evidence, inspect them at their intended print width, and export them locally.</p>

<p>
  <a href="https://github.com/asifahamed11/paper-grounded-manuscript-diagram/actions/workflows/validate.yml"><img src="https://github.com/asifahamed11/paper-grounded-manuscript-diagram/actions/workflows/validate.yml/badge.svg" alt="CI Validation"></a>
  <img src="https://img.shields.io/badge/Renderer-Free_Local_Python-10B981?style=flat-square" alt="Free local Python renderer">
  <img src="https://img.shields.io/badge/CLI-No_Paid_API_Required-0072B2?style=flat-square" alt="The local CLI needs no paid API">
  <img src="https://img.shields.io/badge/Exports-SVG_%C2%B7_PDF_%C2%B7_Draw.io-334155?style=flat-square" alt="Editable SVG PDF Draw.io">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-64748B?style=flat-square" alt="License: MIT"></a>
</p>

<p>
  <a href="#before-vs-after">Before vs. After</a> &middot;
  <a href="#showcase-gallery">Gallery</a> &middot;
  <a href="#how-it-works">How It Works</a> &middot;
  <a href="#quickstart">Quickstart</a> &middot;
  <a href="#built-for-real-publishing-standards">Palettes &amp; Profiles</a> &middot;
  <a href="#every-format-reviewers--co-authors-ask-for">Exports</a>
</p>

</div>

---

<h2 id="before-vs-after">Illustrated Comparison</h2>

The [archived comparison image](assets/readme/hero-comparison.png) shows one
synthetic retrieval example. Both runs began with the same prompt, method and
code. The figure-review record describes the published figures consulted for
the skill-guided run. Use the [quickstart](#quickstart) to regenerate the
current diagrams from complete JSON specifications.

<p align="center">
  <em>Inspect the inputs:</em>
  <a href="assets/readme/comparison-prompt.txt">Prompt</a> &middot;
  <a href="examples/manuscript-to-figure/manuscript.md">Manuscript</a> &middot;
  <a href="examples/manuscript-to-figure/retrieval.py">Code</a> &middot;
  <a href="examples/manuscript-to-figure/figure-review.md">5-Paper Figure Review</a>
</p>

---

## What the skill checks

- **Study evidence.** The Figure Contract records the claim, target width and visual cues. Source checks cover scientific nodes, edges, annotations and legend items.
- **Paper precedents.** Search helpers write candidate metadata and available access links. Inspect the selected figures and record the exact conventions they informed.
- **Print and exports.** Check text fit, connector contrast, physical dimensions, exported fonts and raster DPI. Compare the full and label-free previews at print size.
- **Local workflow.** The CLI uses free local packages. Start with a supplied specification and PDFs to work offline. Agent hosting, if used, follows the selected host's terms.

---

<h2 id="how-it-works">From a method to an editable figure</h2>

Open your manuscript, code, or outline in your workspace and ask your agent:

```text
Use $paper-grounded-manuscript-diagram to explain my model architecture.
Show how the inputs, feature scales, and output connect at the target print width.
```

The [skill](SKILL.md) has five required steps:

1. Set the reader question, evidence, physical width and figure contract.
2. Inspect comparable figures and captions from five distinct published
   papers by default, then document their relevance in `design_review`.
3. Combine the study evidence and reviewed conventions into a full-figure
   [ImageGen concept](references/imagegen-preview.md). Review the actual image
   for scientific accuracy, composition and connector clarity.
4. Rebuild the text, shapes and connectors in an editable local layout.
5. Verify the science, print-size design, arrow endpoints and requested exports.

A revision can reuse reviewed evidence and a concept that still fit. If a
required input or an approved generator is unavailable, label any interim
result as a draft and state which step is incomplete. Asset generation
follows the selected host's terms. The CLI examples below exercise local
authoring and export.

The Python tools rank metadata, prepare review pages, plan routes, render, and
check export geometry. An author or agent inspects the publications and the
figure at print size and checks the scientific claims against the study.

---

<h2 id="showcase-gallery">Publication Showcase Gallery</h2>

Every figure below was rendered directly from editable JSON specifications in [`templates/`](templates/) using our local engine (`render_diagram.py` / `plan_diagram.py`) and verified with `validate_svg.py`:

<p align="center">
  <a href="assets/readme/showcase-architecture.png">
    <img src="assets/readme/showcase-architecture.png" alt="Horizontal double-column ML architecture diagram rendered with okabe-ito palette and IEEE double-column profile" width="100%">
  </a><br>
  <strong>ML / AI Architecture &middot; <code>okabe-ito</code> &middot; IEEE Double-Column (<code>515 pt</code>)</strong> — Shaded dashed containers, sans-serif LaTeX math, leakage-free held-out test route, and validation loop (<a href="templates/ml-architecture.json">source JSON</a>).
</p>

<p align="center">
  <a href="assets/readme/showcase-framework.png">
    <img src="assets/readme/showcase-framework.png" alt="Parallel study framework with matched paths and dashed context links" width="640">
  </a><br>
  <strong>Parallel Research Framework &middot; <code>okabe-ito</code></strong><br>
  Coordinated retrospective and prospective tracks with dashed context boundaries (<a href="templates/parallel-study.json">source JSON</a>).
</p>

<p align="center">
  <a href="assets/readme/showcase-prisma.png">
    <img src="assets/readme/showcase-prisma.png" alt="Selection workflow showing screening, eligibility and recorded exits" width="560">
  </a><br>
  <strong>PRISMA-style Selection Flowchart &middot; <code>okabe-ito</code></strong><br>
  Planned screening lanes, an eligibility decision and recorded exits (<a href="templates/review-selection-method.json">source JSON</a>).
</p>

---

<h2 id="built-for-real-publishing-standards">Built for Real Publishing Standards</h2>

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>Scientific Palettes</h3>
      <ul>
        <li><code>okabe-ito</code> — General scientific default (ML/AI pipelines, experimental workflows, labelled comparisons)</li>
        <li><code>print-mono</code> — High-contrast black &amp; white print proceedings</li>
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
      <h3>3-Tier Vector &amp; Cutout Icon System</h3>
      <ul>
        <li><strong>30 Built-in Pure-Vector Icons:</strong> Data, AI/compute &amp; lab symbols listed via <code>--list-icons</code></li>
        <li><strong>Custom Local SVGs:</strong> Pure-vector paths embedded cleanly across SVG, PDF, EPS &amp; Draw.io</li>
        <li><strong>Transparent Cutouts:</strong> Deterministic matte cleanup via <code>scripts/prepare_icon.py</code></li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3 id="every-format-reviewers--co-authors-ask-for">Every Format Reviewers &amp; Co-Authors Ask For</h3>
      <ul>
        <li>Editable <code>.svg</code> &amp; font-independent Outlined <code>.svg</code></li>
        <li>Vector <code>.pdf</code> &amp; <code>.eps</code> + 600-DPI &amp; <code>1:1</code> Print-Size <code>.png</code></li>
        <li>Native <strong>Draw.io</strong> (<code>.drawio</code>) with container groups &amp; connectors</li>
        <li>Lossless RGB LZW <code>.tiff</code>, portable <code>-source.json</code> &amp; auditable <code>-qa.json</code></li>
      </ul>
    </td>
  </tr>
</table>

---

<h2 id="quickstart">30-Second Quickstart</h2>

### 1. With Your AI Coding Agent (Claude Code, Codex, Cursor, Antigravity, Gemini CLI)

Clone or copy `paper-grounded-manuscript-diagram` into your agent's skill directory (see [platform setup guide](references/platform-compatibility.md)) and ask:

```text
Use $paper-grounded-manuscript-diagram to draw my method from methods.md.
Ground it in at least 5 peer-reviewed published diagrams of the same type,
apply a colorblind-safe palette, and inspect the 1:1 print-size PNG.
```

### 2. Try Locally in Python (3 Commands)

Rendering uses Python 3.10+, Matplotlib and Pillow. PDF review uses optional PyMuPDF.

```sh
python -m pip install -r requirements-render.txt
python scripts/plan_diagram.py --doctor
python scripts/plan_diagram.py templates/review-selection-method.json --output-dir demo --drawio --require-contract --require-sources --compare-layouts --topology-preview
```

Inspect `demo/method-print-size.png`, `demo/method-topology.png`, `demo/method.svg`,
and `demo/method.drawio` with the provenance and export receipt `demo/method-qa.json`.
For a reproducible
[architecture overview and detail](templates/multiscale-architecture.json),
render the synthetic four-scale example:

```sh
python scripts/render_diagram.py templates/multiscale-architecture.json --output-dir demo --stem multiscale --drawio --require-contract --require-sources --require-paper-figures --require-shape-review --topology-preview
python scripts/verify_drawio.py demo/multiscale.drawio
```

The last command uses the optional free Draw.io Desktop app and produces a
native preview for visual inspection. Reproduce the 224-pt single-column
example with `python scripts/render_diagram.py templates/linear-workflow.json --output-dir demo --stem single --require-contract`.
For the Python 3.12 reference environment, install from `requirements-render-locked.txt`.

The [shape guide](references/scientific-shapes.md) explains how to inventory the
shapes in each inspected paper figure, then map the conventions to study-backed
nodes. It includes a [second example](templates/scientific-shapes.json) covering
all seven additional shapes in a comparison pipeline and system handoff.

---

## Privacy, Scientific Integrity & Documentation

- **Local-First Privacy:** Unpublished manuscripts, codebases, and extracted PDF figures stay strictly on your local machine — never uploaded to third-party diagram SaaS platforms or external image models.
- **Evidence checks** `--require-sources` requires method, code or dataset
  references for substantive nodes, edges, annotations and legend claims. `--require-design-review` checks
  the mappings from reader questions and figure precedents to elements.
  Combined with `--require-paper-figures`, it counts distinct papers with
  recorded inspection and publication status. DOI/URL normalization and these
  structural checks run offline. Confirm actual access, publication, and
  scientific support during review.

<p align="center">
  <a href="SKILL.md">Skill Instructions</a> &middot;
  <a href="references/paper-research-protocol.md">Research Protocol</a> &middot;
  <a href="references/design-system.md">Design System</a> &middot;
  <a href="references/rendering.md">Rendering Contract</a> &middot;
  <a href="references/method-to-figure.md">Method-to-Figure Guide</a> &middot;
  <a href="CONTRIBUTING.md">Contributing</a> &middot;
  <a href="LICENSE">MIT License</a>
</p>
