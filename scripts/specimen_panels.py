"""Validated local dataset, intermediate, and output specimen image panels."""
from __future__ import annotations

import hashlib
import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


SPECIMEN_EXTENSIONS = ('.png', '.jpg', '.jpeg', '.tif', '.tiff', '.webp')
VALID_INTERPOLATIONS = ('hanning', 'nearest', 'bilinear')
VALID_ROLES = ('input', 'processed', 'feature', 'attention', 'prediction', 'ground_truth', 'comparison', 'roi')
UNIFORM_COLORMAPS = ('viridis', 'cividis', 'plasma', 'magma', 'inferno', 'gray', 'greys', 'binary')
FORBIDDEN_COLORMAPS = ('jet', 'rainbow', 'hsv', 'gist_rainbow', 'nipy_spectral', 'turbo')
SCALE_BAR_POSITIONS = ('bottom-right', 'bottom-left', 'top-right', 'top-left')

ROLE_DEFAULT_STROKES: Dict[str, str] = {
    'input': '#0072B2',
    'processed': '#0072B2',
    'feature': '#D55E00',
    'attention': '#D55E00',
    'prediction': '#009E73',
    'ground_truth': '#B25287',
    'comparison': '#0F172A',
    'roi': '#D55E00',
}


def _finite_number(value: Any, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f'{name} must be a finite number')
    return float(value)


def validate_specimen_node(node: dict, color_validator, number_validator) -> None:
    """Validate scientific framing, path safety, colormap rules, and overlays on a specimen node."""
    nid = node['id']
    img_path = node.get('image_path')
    if (not isinstance(img_path, str) or not img_path or img_path.startswith('/')
            or '\\' in img_path or ':' in img_path or Path(img_path).is_absolute()
            or '..' in Path(img_path).parts or Path(img_path).suffix.lower() not in SPECIMEN_EXTENSIONS):
        exts = ', '.join(SPECIMEN_EXTENSIONS)
        raise ValueError(f'Specimen node {nid} image_path must be a relative local raster ({exts}) within asset_dir')

    if 'alt' in node and (not isinstance(node['alt'], str) or not node['alt'].strip()):
        raise ValueError(f'Specimen node {nid} alt must be nonempty text')

    interp = node.get('interpolation', 'hanning')
    if interp not in VALID_INTERPOLATIONS:
        raise ValueError(f'Specimen node {nid} interpolation must be one of {", ".join(VALID_INTERPOLATIONS)}')

    if 'role' in node and node['role'] not in VALID_ROLES:
        raise ValueError(f'Specimen node {nid} role must be one of {", ".join(VALID_ROLES)}')

    if 'min_dpi' in node:
        min_dpi = _finite_number(node['min_dpi'], f'Specimen node {nid} min_dpi')
        if min_dpi < 0:
            raise ValueError(f'Specimen node {nid} min_dpi must be nonnegative')

    if 'scale_bar' in node:
        sb = node['scale_bar']
        if not isinstance(sb, dict):
            raise ValueError(f'Specimen node {nid} scale_bar must be a JSON object')
        if not isinstance(sb.get('label'), str) or not sb['label'].strip():
            raise ValueError(f'Specimen node {nid} scale_bar.label with physical unit (e.g. "20 um") is required')
        frac = number_validator(sb.get('fraction', 0.22), f'Specimen node {nid} scale_bar.fraction')
        if not 0.04 <= frac <= 0.5:
            raise ValueError(f'Specimen node {nid} scale_bar.fraction must lie in [0.04, 0.5]')
        pos = sb.get('position', 'bottom-right')
        if pos not in SCALE_BAR_POSITIONS:
            raise ValueError(f'Specimen node {nid} scale_bar.position must be one of {", ".join(SCALE_BAR_POSITIONS)}')
        if 'color' in sb:
            color_validator(sb['color'])
        if 'outline_color' in sb:
            color_validator(sb['outline_color'])

    if 'roi_box' in node:
        rb = node['roi_box']
        if not isinstance(rb, list) or len(rb) != 4:
            raise ValueError(f'Specimen node {nid} roi_box must be [rx, ry, rw, rh] normalized in [0, 1]')
        rx, ry, rw, rh = [_finite_number(v, f'Specimen node {nid} roi_box') for v in rb]
        if rx < 0 or ry < 0 or rw <= 0 or rh <= 0 or rx + rw > 1.0 + 1e-6 or ry + rh > 1.0 + 1e-6:
            raise ValueError(f'Specimen node {nid} roi_box must stay inside normalized [0, 1] image bounds')
        if 'roi_color' in node:
            color_validator(node['roi_color'])
        if 'roi_style' in node and node['roi_style'] not in ('solid', 'dashed'):
            raise ValueError(f'Specimen node {nid} roi_style must be solid or dashed')

    if 'colorbar' in node:
        cb = node['colorbar']
        if not isinstance(cb, dict):
            raise ValueError(f'Specimen node {nid} colorbar must be a JSON object')
        cmap = cb.get('cmap')
        if not isinstance(cmap, str) or not cmap.strip():
            raise ValueError(f'Specimen node {nid} colorbar.cmap is required')
        cmap_low = cmap.strip().lower()
        if cmap_low in FORBIDDEN_COLORMAPS:
            raise ValueError(
                f"Specimen node {nid} colorbar.cmap '{cmap}' is non-perceptual/rainbow; "
                f"use a perceptually uniform colormap ({', '.join(UNIFORM_COLORMAPS)})"
            )
        if cmap_low not in UNIFORM_COLORMAPS:
            raise ValueError(f'Specimen node {nid} colorbar.cmap must be one of {", ".join(UNIFORM_COLORMAPS)}')
        vmin = _finite_number(cb.get('vmin', 0.0), f'Specimen node {nid} colorbar.vmin')
        vmax = _finite_number(cb.get('vmax', 1.0), f'Specimen node {nid} colorbar.vmax')
        if vmax <= vmin:
            raise ValueError(f'Specimen node {nid} colorbar.vmax must exceed vmin')
        if 'label' in cb and (not isinstance(cb['label'], str) or not cb['label'].strip()):
            raise ValueError(f'Specimen node {nid} colorbar.label must be nonempty text')

    if 'specimen_meta' in node:
        meta = node['specimen_meta']
        if not isinstance(meta, dict):
            raise ValueError(f'Specimen node {nid} specimen_meta must be a JSON object')
        for key in ('sample_id', 'split', 'license', 'source_dataset'):
            if key in meta and (not isinstance(meta[key], str) or not meta[key].strip()):
                raise ValueError(f'Specimen node {nid} specimen_meta.{key} must be nonempty text')
        if 'deidentified' in meta and not isinstance(meta['deidentified'], bool):
            raise ValueError(f'Specimen node {nid} specimen_meta.deidentified must be true or false')


def resolve_specimen_source(path_str: str, asset_dir: Optional[Path]) -> Path:
    """Resolve and sandbox-check a local specimen raster path against asset_dir."""
    root_dir = Path(asset_dir or '.').resolve()
    source = (root_dir / path_str).resolve()
    if not source.is_relative_to(root_dir):
        raise ValueError(f'Specimen path escapes asset directory: {path_str}')
    if not source.exists() or not source.is_file():
        raise ValueError(f'Specimen file not found: {path_str}')
    return source


def load_specimen_image(source: Path):
    """Load a local single-frame raster specimen, normalizing high-bit grayscale safely."""
    from PIL import Image

    raw_bytes = source.read_bytes()
    sha256 = hashlib.sha256(raw_bytes).hexdigest()
    with Image.open(source) as raw_img:
        if raw_img.width * raw_img.height > 16_777_216 or getattr(raw_img, 'n_frames', 1) != 1:
            raise ValueError(f'Specimen {source.name} must be a single-frame raster under 16 megapixels')
        if raw_img.mode in ('I;16', 'I;16B', 'I;16L', 'I', 'F'):
            lo, hi = raw_img.getextrema()
            span = max(1e-9, float(hi) - float(lo))
            scaled = raw_img.point(lambda v: int(round((float(v) - float(lo)) * 255.0 / span)))
            image = scaled.convert('RGB')
        elif raw_img.mode in ('RGBA', 'LA'):
            rgba = raw_img.convert('RGBA')
            bg = Image.new('RGBA', rgba.size, (255, 255, 255, 255))
            image = Image.alpha_composite(bg, rgba).convert('RGB')
        else:
            image = raw_img.convert('RGB')
    return image, sha256


def render_specimen_image(ax, node: dict, img_viewport: Tuple[float, float, float, float],
                          source: Path, image, sha256: str, color_resolver,
                          base_font: float, report: dict) -> Tuple[float, float, float, float]:
    """Render an aspect-locked specimen image with optional colorbar, scale bar, and ROI box."""
    from matplotlib.patches import Rectangle
    import matplotlib.patheffects as path_effects
    import matplotlib as mpl

    vx, vy, vw, vh = img_viewport
    if vw <= 4.0 or vh <= 4.0:
        raise ValueError(f'Specimen node {node["id"]} viewport too small for image placement')

    cb = node.get('colorbar')
    has_cb_label = bool(cb and cb.get('label'))
    cb_reserve = (28.0 if has_cb_label else 20.0) if cb else 0.0
    avail_w = max(2.0, vw - cb_reserve)
    scale = min(avail_w / image.width, vh / image.height)
    iw, ih = image.width * scale, image.height * scale
    ix = vx + (avail_w - iw) / 2.0
    iy = vy + (vh - ih) / 2.0
    img_bounds = (ix, iy, ix + iw, iy + ih)

    interp = node.get('interpolation', 'hanning')
    ax.imshow(
        image,
        extent=(ix, ix + iw, iy + ih, iy),
        origin='upper',
        aspect='auto',
        interpolation=interp,
        interpolation_stage='rgba' if interp == 'hanning' else 'data',
        zorder=2.4,
    )
    ax.add_patch(Rectangle((ix, iy), iw, ih, facecolor='none', edgecolor='#CBD5E1', linewidth=0.5, zorder=2.6))

    roi = node.get('roi_box')
    if roi:
        rx, ry, rw, rh = [float(v) for v in roi]
        rc = color_resolver(node.get('roi_color', '#E69F00'))
        r_ls = (0, (2.5, 1.5)) if node.get('roi_style') == 'dashed' else 'solid'
        ax.add_patch(Rectangle(
            (ix + rx * iw, iy + ry * ih), rw * iw, rh * ih,
            facecolor='none', edgecolor=rc, linewidth=1.0, linestyle=r_ls, zorder=3.0,
        ))

    sb = node.get('scale_bar')
    if sb:
        frac = float(sb.get('fraction', 0.22))
        bar_w = iw * frac
        bar_h = max(1.6, min(2.4, ih * 0.03))
        pad = max(2.5, min(5.0, iw * 0.045))
        pos = sb.get('position', 'bottom-right')
        bar_x = (ix + iw - pad - bar_w) if 'right' in pos else (ix + pad)
        bar_y = (iy + ih - pad - bar_h) if 'bottom' in pos else (iy + pad + 6.5)
        bar_col = color_resolver(sb.get('color', '#FFFFFF'))
        out_col = color_resolver(sb.get('outline_color', '#0F172A' if bar_col.upper() != '#0F172A' else '#FFFFFF'))
        ax.add_patch(Rectangle(
            (bar_x - 0.3, bar_y - 0.3), bar_w + 0.6, bar_h + 0.6,
            facecolor=out_col, edgecolor='none', zorder=3.05,
        ))
        ax.add_patch(Rectangle((bar_x, bar_y), bar_w, bar_h, facecolor=bar_col, edgecolor='none', zorder=3.1))
        sb_font = max(5.5, min(7.0, base_font - 2.0))
        txt_y = bar_y - 1.5 if 'bottom' in pos else bar_y + bar_h + 1.5
        va = 'bottom' if 'bottom' in pos else 'top'
        txt = ax.text(
            bar_x + bar_w / 2.0, txt_y, sb['label'].strip(),
            ha='center', va=va, fontsize=sb_font, fontweight='bold', color=bar_col, zorder=3.2,
        )
        txt.set_path_effects([path_effects.Stroke(linewidth=1.2, foreground=out_col), path_effects.Normal()])

    if cb:
        cmap_name = cb['cmap'].strip().lower()
        cmap_obj = mpl.colormaps['Greys'] if cmap_name == 'greys' else (
            mpl.colormaps['gray'] if cmap_name == 'gray' else mpl.colormaps[cmap_name]
        )
        cb_x = ix + iw + 4.0
        cb_w = 5.5
        steps = 28
        vmin = float(cb.get('vmin', 0.0))
        vmax = float(cb.get('vmax', 1.0))
        step_h = ih / steps
        for s_idx in range(steps):
            t = 1.0 - (s_idx + 0.5) / steps
            r, g, b, _ = cmap_obj(t)
            ax.add_patch(Rectangle(
                (cb_x, iy + s_idx * step_h), cb_w, step_h + 0.15,
                facecolor=(r, g, b), edgecolor='none', zorder=2.5,
            ))
        ax.add_patch(Rectangle((cb_x, iy), cb_w, ih, facecolor='none', edgecolor='#475569', linewidth=0.55, zorder=2.7))
        tick_font = max(5.5, min(7.0, base_font - 2.0))
        tick_col = color_resolver(node.get('text_color', '#0F172A'))
        detail_col = color_resolver(node.get('detail_color', '#1E293B'))
        ax.text(cb_x + cb_w + 1.6, iy, f'{vmax:g}', ha='left', va='top', fontsize=tick_font, color=tick_col, zorder=2.8)
        ax.text(cb_x + cb_w + 1.6, iy + ih, f'{vmin:g}', ha='left', va='bottom', fontsize=tick_font, color=tick_col, zorder=2.8)
        if cb.get('label'):
            ax.text(vx + vw - 0.8, iy + ih / 2.0, cb['label'].strip(), ha='right', va='center',
                    fontsize=tick_font, color=detail_col, rotation=90, zorder=2.8)

    native_dpi = 72.0 / scale
    default_min_dpi = 0.0 if interp == 'nearest' else 150.0
    min_dpi = float(node.get('min_dpi', default_min_dpi))
    if native_dpi < min_dpi:
        report['errors'].append(
            f'Specimen {node["id"]} has only {native_dpi:.0f} native DPI (< {min_dpi:g}); '
            'supply a higher-resolution local image or use interpolation="nearest" for low-res pixel grids'
        )
    elif native_dpi < 300.0:
        report['warnings'].append(
            f'Specimen {node["id"]} renders at {native_dpi:.0f} native DPI '
            f'({"pixel-preserved nearest" if interp == "nearest" else "benchmark native resolution"})'
        )

    meta = node.get('specimen_meta') or {}
    rec = {
        'id': node['id'],
        'path': node['image_path'],
        'alt': node.get('alt') or node['label'],
        'role': node.get('role', 'specimen'),
        'interpolation': interp,
        'pixel_preserved': interp == 'nearest',
        'sha256': sha256,
        'native_size_px': [image.width, image.height],
        'bounds_pt': [round(v, 3) for v in img_bounds],
        'aspect_ratio': round(image.width / max(1, image.height), 4),
        'native_dpi': round(native_dpi, 2),
        'scale_bar': sb['label'].strip() if sb else None,
        'colorbar': cb['cmap'].strip().lower() if cb else None,
        'has_roi_box': bool(roi),
        'sample_id': meta.get('sample_id'),
        'split': meta.get('split'),
        'deidentified': meta.get('deidentified'),
        'license': meta.get('license'),
        'visual_review': 'pending human inspection',
    }
    report['specimens'].append(rec)
    return img_bounds


def audit_specimen_provenance(specimens_report: List[dict], warnings: List[str]) -> None:
    """Emit integrity advisories for train-split leakage and sample discontinuity."""
    if not specimens_report:
        return
    for rec in specimens_report:
        if str(rec.get('split', '')).lower() == 'train' and rec.get('role') in ('prediction', 'comparison'):
            warnings.append(
                f"Leakage guard: specimen '{rec['id']}' declares split='train' in a {rec['role']} stage; "
                "use a held-out test/val specimen for evaluation figures"
            )
    traced = [rec for rec in specimens_report if rec.get('sample_id')]
    if len(traced) >= 2:
        sample_ids = sorted({str(rec['sample_id']) for rec in traced})
        if len(sample_ids) > 1:
            warnings.append(
                f"Sample continuity check: pipeline specimens span multiple sample_ids ({', '.join(sample_ids)}); "
                "verify side-by-side panels do not imply they come from one patient/sample"
            )
