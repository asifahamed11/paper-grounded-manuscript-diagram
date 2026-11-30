# ImageGen concept before editable layout

Run this step after the Figure Contract and precedent review for a new
diagram when an approved image generator is available. Use it for process,
architecture and conceptual figures across disciplines. Use the applicable
local diagram or plotting workflow for data encodings and measurements. The
editable layout and export checks remain local. When generation is unavailable
or outside the task's scope, continue with a local layout sketch.

## 1. Write the brief from the actual figure

Prepare a separate prompt for each figure. Derive the prompt from the Figure
Contract, supported relations and chosen precedent conventions. For hosted
generation, use public facts or abstract placeholders. Keep private source
material and the full accuracy checklist local. Follow the same rule for
reference images. Check venue rules for any generated assets intended to
appear in the release.

Replace these fields with concrete instructions for the figure. Include only
constraints that guide the drawing or guard against a plausible error.

| Prompt part | What to specify |
| --- | --- |
| Purpose | The reader, the question the figure answers and the one takeaway the hierarchy should emphasise. |
| Format | Physical print width, aspect ratio, panel boundaries, reading direction and minimum visual importance of labels. |
| Content | Exact short labels, values and units when public, or placeholders with their roles. Name which details go in the caption. |
| Topology | Each material arrow's source and destination, any grouping or containment, and the real meaning of colour, line style and symbols. |
| Composition | Positions and proportions of the main views, the focal elements, spacing, typography, contrast and use of whitespace, with choices derived from the reviewed precedents. |
| Asset direction | Useful icons by entity and position. Specify visual style and what the icon must depict to be recognisable at print size. |
| Exclusions | List plausible errors specific to the study, such as linking independent cohorts, mistaking a repository for a physical device or making an association look causal. Exclude extra values, stages, illustrative data and borrowed artwork. |

For example, in a field-sampling diagram with independent sensor and manual
measurements, tell the generator where each lane starts, which cards are
observations, and which single arrow from each lane reaches the agreement
check. Specify that each lane keeps its own units and that a sensor-to-manual
arrow would imply the wrong procedure. This makes the draft review possible
even when actual locations and values must remain placeholders.

## 2. Review the generated concept at the target width

Save the exact prompt, raw concept and tool/model name when known. Compare
the concept with the local checklist. Trace arrow endpoints, branch order,
quantities, equations, units, terminology, containments and panel handoffs.
Check legibility by fitting the mockup to its intended width. Record the
composition choices to retain and any edit needed for meaning or readability.

For each error, record `observed → expected → evidence locator → final figure
element → verification`. A correction can be an edge, a label, a replacement
glyph or a detail moved to the caption with its meaning preserved. Resolve
the list against the final render, and identify anything still unresolved.
Use a targeted concept retry only when the existing image cannot communicate
the layout to rebuild.

### Measure a concept that the user wants to match

Fit the reference to the target print width with uniform scaling. Record its
aspect ratio, the panel bounds and gutters, title and count hierarchy, font
roles, fills and strokes, icon footprints and positions, and the route and
orientation of the edges that determine the reading path. Measure important
anchors in print units or as fractions of the reference width. Keep explicit
scientific corrections in the review record. Decide which lower-priority
details can be carried by a linked caption without altering the visual
hierarchy. Use the request to decide which visual aspects may change.

Build from the measured positions and styles. An older layout is useful for
evidence and labels, and the chosen reference supplies the layout in this
mode. Use a permitted close font when the reference font is unknown. Use
each prepared icon at its recorded visual footprint, including the visible
artwork inside the transparent padding. Specify a useful tolerance for the
few measurements that determine whether this figure still looks like the
reference.

## 3. Prepare the icons that advance the reading

Inventory the concept's symbols by meaning and destination node. Retain icons
that help distinguish real inputs, entities or activities. Use native editable
shapes for functional operators or exact scientific encodings. Keep equivalent
icons consistent across figures and omit ambiguous or decorative candidates.

Attach the approved concept image as an ImageGen reference. Identify each
selected icon by its panel, adjacent label and position. Ask for those
specific icons on one plain white sheet, preserving their silhouettes,
perspective, internal marks, stroke appearance and palette. Specify a cell
for each icon, wide empty gutters and the planned print size. Keep reference
images in the same disclosure scope as the concept prompt.

Compare the returned icons directly with the reference. Check every requested
icon appears once, its defining details match, and it fits its cell. Record
material deviations and refine the sheet when necessary. Describe a
regenerated icon as a recreation. If literal pixel preservation is required
and the source permits it, extract the existing artwork directly.

Save the reference locator, raw sheet and cell map. Crop each tile, remove
the connected white exterior, and trim to the icon with a safety margin
using [icon preparation](icon-workflow.md). Inspect the sheet, individual
cutouts on light/dark/checkerboard, and final placements. Record the meaning,
destination, source reference, sheet cell, background operation, hashes and
review per asset.

## 4. Rebuild and reconcile

Carry the approved arrangement, hierarchy and visual conventions into the
editable specification. Typeset text and math, draw semantic connectors, and
place prepared assets by their role. Use the study evidence for the final
labels and edges. Keep the concept as a design-review artifact. Verify each
correction and icon in the final export alongside the standard scientific,
print and native-app checks. Record any tool-use disclosure needed for the
chosen venue.

For a requested visual match, compare the final render and the reference at
the same physical width. Check the recorded measurements and the visual
reading order, including whether an adjacent pair became stacked or an
illustration became a small title icon. Iterate on any unapproved drift.
Check scientific meaning and export fitness independently. Record remaining
differences and why they are required.
