# Domain Diagram Recipes & Specialized Modes

Use this guide when extending diagrams beyond standard layered flowcharts into software engineering, databases, causal statistics, molecular/cellular biology, hardware control loops, project schedules, hybrid quantitative panels, or geospatial study maps.

---

## 1. Deterministic Domain Modes (`plan_diagram.py --mode <mode>`)

Set `"mode"` in the method JSON (or pass `--mode <mode>` to `scripts/plan_diagram.py`):

| Mode | Trigger Inputs | Emitted Shapes & Markers | Native Draw.io Support |
|---|---|---|---|
| `sequence` | `participants` (`kind`: `actor`/`database`/`external`/`component`), `messages` (`kind`: `sync`/`reply`/`async`, `activate: true`, self-calls) | `lifeline` trunks, `activation` bars, solid/dashed arrows, right/left self-loops | `shape=umlLifeline`, `dashed=1`, `endArrow=open` |
| `erd` | `entities` + `relationships` **or** `sql` (`CREATE TABLE ... REFERENCES ...`) | `compartment` PK/FK tables, `er_mand_one`, `er_zero_many`, `er_one_many`, `er_zero_one` | `ERmandOne`, `ERzeroToMany`, `ERoneToMany`, `ERzeroToOne` (`startFill=0;endFill=0`) |
| `timeline` | `phases` (`track`, `label`, `start`, `end`), `milestones`, `ticks` | Calibrated `timeline_bar` spans, milestone `event` pins, tick dividers | Rounded bars & vector tick axis |
| `venn` | `sets` (2 or 3 sets), optional `intersection_label` | Translucent overlapping `latent` circles (`fill_alpha: 0.38`, `overlap_allowed: true`) | `ellipse;fillOpacity=38` |
| `mindmap` | `root` dict, `branches` (`side`: `left`/`right`, `children`) | `terminator` root, `layer` branches, `process` leaves, curved radial arcs | `curved=1` Bezier connectors |

### Minimal Sequence & SQL ERD Inputs

```json
{
  "title": "Service Handshake",
  "mode": "sequence",
  "participants": [
    {"id": "client", "label": "Client", "kind": "actor"},
    {"id": "api", "label": "Gateway", "kind": "database"}
  ],
  "messages": [
    {"from": "client", "to": "api", "label": "POST /run", "kind": "sync", "activate": true},
    {"from": "api", "to": "client", "label": "202 Accepted", "kind": "reply"}
  ]
}
```

```json
{
  "title": "Experiment Ledger Schema",
  "mode": "erd",
  "sql": "CREATE TABLE cohorts (id INT PRIMARY KEY, name TEXT); CREATE TABLE samples (id INT PRIMARY KEY, cohort_id INT REFERENCES cohorts(id));"
}
```

---

## 2. UML Class Diagrams, Causal SEM & Curved Associations

Combine explicit spec coordinates in `render_diagram.py` with semantic markers and Bezier curves:

- **UML / SysML Compartments**: `"shape": "compartment"` with `"header_fill": "#EEF4F9"`, `"sections": ["+ weights : Tensor\n+ bias : Tensor", "+ forward(x)"]` (or `"detail"` separated by `"\n---\n"`).
- **UML Connectors**:
  - Inheritance / Generalization: `"end_marker": "hollow_triangle"` (`endArrow=block;endFill=0`)
  - Interface Realization: `"style": "dashed"`, `"end_marker": "hollow_triangle"`
  - Composition / Aggregation: `"start_marker": "filled_diamond"` or `"hollow_diamond"`
  - Dotted Dependency: `"style": "dotted"` (`dashPattern=1 2` in Draw.io)
- **Causal SEM / Moderation DAGs**:
  - Latent constructs: `"shape": "latent"`, `"fill_alpha": 0.4` (optional), `"overlap_allowed": true` when intersecting
  - Double-headed covariance arcs: `"curved": 20` (scalar sag in pt or `true`), `"start_marker": "open_arrow"`, `"end_marker": "open_arrow"`

---

## 3. Pure-Vector Plot Insets (`shape: "plot_inset"`)

Embed real vector plots directly inside schematic cards without inserting raster bitmaps into `.svg` or `.pdf` (`.drawio` automatically embeds high-DPI PNG crops of the inset panel):

```json
{
  "id": "track-chip",
  "shape": "plot_inset",
  "box": [180, 30, 140, 74],
  "label": "H3K27ac ChIP Track",
  "chart": {
    "kind": "bar_track",
    "values": [0.15, 0.42, 0.92, 0.65, 0.21],
    "x_label": "Locus Bin"
  }
}
```

Supported `chart.kind` presets (defined in `scripts/plot_insets.py`):
- `"bar_track"`: Bar signal track / genomic coverage track
- `"line_curve"`: Single or multi-series calibration/response curve (`"series": [{"values": [...], "style": "dashed"}]`, optional `"grid": true`)
- `"heatmap"`: Pure-vector tiled matrix (`"values": [[...], [...]]`, `"low_color"`, `"color"`)
- `"gradient_bar"`: Continuous scalar affinity/color ramp (`"marker_pos"` in `[0, 1]`, `"left_label"`, `"right_label"`)

---

## 4. Biology, Chemistry & Circuit Tooling (100% Free Local + CC-0/MIT)

- **61 Built-In Pure-Vector Icons** (`scripts/vector_icons.py`, list with `python scripts/render_diagram.py --list-icons`):
  - **Biology & Medicine**: `cell`, `cell_membrane`, `receptor`, `antibody`, `protein`, `neuron`, `virus`, `petri_dish`, `heart`, `lung`, plus `microscope`, `dna`, `flask`
  - **Chemistry**: `benzene`, `cyclohexane`, `beaker`, `pipette`, `reaction_arrow`, `molecular_bond`
  - **Hardware, Systems & ML Status**: `resistor`, `capacitor`, `inductor`, `opamp`, `diode`, `ground`, `voltage_source`, `and_gate`, `sum_junction`, plus `snowflake`, `flame`, `shield`, `cpu`, `layers`, `neural_net`
  - **Control Junctions & Membranes**: Use `"shape": "operator"` with `"quadrants": {"left": "+", "bottom": "-"}` for feedback summing junctions, `"shape": "membrane"` for lipid bilayers, and `"end_marker": "tbar"` for pathway inhibition.
- **Bioicons Fetcher (`scripts/fetch_bioicons.py`)**: Query 2,800+ community scientific SVGs with strict license filtering (`cc-0`, `mit`, `bsd` by default; `--allow-ccby` auto-generates `attribution.md`) and security validation via `load_local_svg`:
  ```sh
  python scripts/fetch_bioicons.py "mitochondria" --output-dir assets/icons --limit 5
  ```
- **2D Molecular Structures (RDKit)**: If `rdkit` is installed, generate clean transparent SVG structures via `fetch_bioicons.smiles_to_svg("CC(=O)Oc1ccccc1C(=O)O", "assets/aspirin.svg")` and attach with `{"svg": "aspirin.svg", ...}`.

---

## 5. Stage 4b Dedicated Domain Libraries (Statistical Plots, Circuits, Study Maps)

When a figure is primarily quantitative charts, schematic electrical wiring, or geographic study maps rather than a node-edge concept diagram:

1. **Statistical Charts & Multi-Plot Composites (Matplotlib / Seaborn)**: Call `scripts/plot_insets.py:apply_editorial_axes(ax, font_pt=8.0, theme_name='okabe-ito')` to match figure spines, ink contrast, and print fonts automatically, exporting 600 DPI vector SVG/PDF.
2. **Electrical & PCB Schematics (SchemDraw / MIT)**: Build IEEE/IEC circuit topologies with `schemdraw` when exact wire-to-pin SPICE schematics are required.
3. **Geospatial Study Maps (Cartopy / GeoPandas)**: Render projected publication study-area maps and regional choropleths cleanly using Natural Earth vectors (never paid tile APIs).
4. **Precision CAD Blueprints (Out of Scope)**: Metric architectural floorplans or ISO mechanical tolerance drawings belong in dedicated CAD software (such as FreeCAD or `ezdxf`), not node-edge scientific figures.
