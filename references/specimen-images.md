# Local Dataset, Intermediate, and Output Specimen Images

When a manuscript or codebase investigates image data (e.g., computer vision, medical radiology, microscopy, histopathology, remote sensing, or generative imaging), schematics become scientifically stronger when real example images from the researcher's own project replace generic cartoons or placeholder icons.

Use transparent **icons** ([icon workflow](icon-workflow.md)) for schematic domain symbols (DNA, brain, sensors). Use `shape: "specimen"` panels for opaque empirical dataset inputs, intermediate feature/attention maps, and prediction/ground-truth readouts.

## 1. When to embed real specimen images

Activate real specimen placement when **all three** signals hold:
1. The figure's claim involves image processing, visual representation, segmentation, detection, reconstruction, or spatial microscopy/imaging.
2. Inspected published figures or the Step 3 ImageGen concept show example images inside pipeline stages.
3. The researcher's local workspace holds verified sample inputs, intermediate maps (patches, normalized slices, feature grids, Grad-CAM/attention heatmaps), or evaluation outputs.

Do **not** search the web for unattributed photos, fabricate synthetic example patches, or mix generic stock pictures when real local project assets exist.

## 2. Pipeline zones & sample traceability

Follow canonical IEEE CVPR / MICCAI / *Nature Methods* multi-zone flow:

| Stage Role (`role`) | Okabe–Ito Frame Border | What to Embed | Required Companion Context |
| --- | --- | --- | --- |
| `input` | `#0072B2` (Blue) | Raw dataset patch, natural photo, multi-view MPR slice | Concise `label` (`Raw Input I`), optional `detail` with tensor shape / physical spacing (e.g. `256×256 · 1 mm³`), `scale_bar` if microscopy/spatial |
| `processed` | `#0072B2` (Blue) | Preprocessed / normalized / augmented slice or patch | `detail` naming normalization / orientation (`RAS · Z-score`) |
| `feature` / `attention` | `#D55E00` (Vermillion) | Feature grid, layer activation, Grad-CAM / saliency map | Mandatory `colorbar` using a perceptually uniform colormap (`viridis`, `cividis`, `plasma`, `magma`, `inferno`, `gray`) + numeric `vmin`/`vmax`; use `interpolation: "nearest"` on low-res grids |
| `prediction` | `#009E73` (Bluish Green) | Model mask overlay on specimen, reconstructed output | Never use red–green overlays; pair Okabe–Ito hues (e.g. Magenta/Green or Blue/Orange) with crisp contour boundaries |
| `ground_truth` / `comparison` | `#B25287` / `#0F172A` | Reference target \(Y\) alongside prediction \(\hat{Y}\) | Clear distinction between `Pred. Y_hat` and `GT Y` |
| `roi` | `#D55E00` (Vermillion) | Magnified region-of-interest crop | Linked `roi_box: [rx, ry, rw, rh]` on the overview panel + `interpolation: "nearest"` if pixel-resolution crop + distinct `scale_bar` |

### Traceability & leakage integrity
- **Single-sample continuity:** Within one end-to-right method trace (`input -> attention -> prediction -> ground_truth`), display stages from the **exact same `sample_id`** whenever possible. Record `specimen_meta.sample_id` so QA can verify continuity.
- **Zero train-split leakage:** Select evaluation/output specimens from a held-out **`test`**, **`val`**, or **`external-test`** split (`specimen_meta.split`). Never disguise a `train` sample as a test prediction.
- **Privacy & licensing (NeurIPS / CVPR / *npj Imaging*):** Verify DICOM/PHI de-identification (`specimen_meta.deidentified: true`) on human medical or face imagery and confirm dataset redistribution license/attribution (`specimen_meta.source_dataset`, `specimen_meta.license`). Distinguish `synthetic` vs `real` explicitly.

## 3. Formatting & peer-reviewed integrity rules

Grounded in *Rougier et al. (2014, PLOS Comput Biol)*, *Jambor et al. (2021, PLOS Biol, PMC8041175)*, and *Schmied et al. (2023, Nature Methods)*:

1. **Sharp 90° rectangular boundaries (`0 pt` radius):** Never clip scientific specimen data inside rounded cards or circles; corners carry pixel boundary integrity. `shape: "specimen"` renders sharp right-angle borders automatically.
2. **Neutral CUD White (`#FFFFFF`) frame backing:** Keep the frame background `#FFFFFF` so simultaneous chromatic contrast illusions do not distort specimen intensity or color perception.
3. **Never anonymous (`label` required):** Place crisp top micro-labels (`5–7+ pt`) above the image slot and optional technical metadata in `detail` below — keeping image data unobstructed.
4. **Physical scale bars over magnification text:** Use `scale_bar: {"label": "20 µm", "fraction": 0.22}` in a low-contrast corner instead of magnification numbers (`60×`) that break upon page scaling.
5. **Perceptually uniform heatmaps only:** `colorbar.cmap` permits `viridis`, `cividis`, `plasma`, `magma`, `inferno`, `gray`, `greys`, and `binary`, while explicitly blocking non-perceptual rainbow maps (`jet`, `rainbow`, `hsv`, `turbo`).
6. **Honest pixel interpolation:** Use `"interpolation": "nearest"` for low-res patches, discrete masks, feature-map grids, or zoomed pixel crops so smooth resampling does not fabricate apparent resolution. Use `"hanning"` for high-resolution downsampled photos/scans.
7. **Aspect ratio lock:** The renderer automatically fits the image preserving exact native aspect ratio (`min_dpi` defaults to `150` for smooth photo thumbnails, warns below `300 DPI`, and permits lower native grids under `"interpolation": "nearest"`).

## 4. Specification example

```json
{
  "id": "cam_map",
  "shape": "specimen",
  "role": "attention",
  "image_path": "assets/case042_gradcam.png",
  "alt": "BraTS-2021 Test Case #042 Grad-CAM Layer-4 activation overlay",
  "label": "Grad-CAM (L4)",
  "detail": "Case #042 · Test split",
  "interpolation": "nearest",
  "colorbar": {"cmap": "viridis", "vmin": 0.0, "vmax": 1.0, "label": "CAM"},
  "scale_bar": {"label": "15 mm", "fraction": 0.24, "position": "bottom-right"},
  "specimen_meta": {
    "sample_id": "BraTS_042",
    "split": "test",
    "source_dataset": "BraTS-2021",
    "deidentified": true,
    "license": "CC-BY-4.0"
  },
  "source_refs": ["dataset-brats", "code-gradcam"]
}
```
