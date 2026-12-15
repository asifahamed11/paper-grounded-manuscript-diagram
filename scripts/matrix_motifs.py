"""Pure-vector populated matrix, sequence one-hot, and attention tile motifs."""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple


MATRIX_PALETTES = {
    'blue': ('#EFF6FB', '#0072B2'),
    'sky_blue': ('#FFFFFF', '#56B4E9'),
    'orange': ('#FFF8EB', '#E69F00'),
    'vermillion': ('#FFF3ED', '#D55E00'),
    'green': ('#EDF8F4', '#009E73'),
    'purple': ('#FAF0F5', '#CC79A7'),
    'gray': ('#FFFFFF', '#334155'),
}


def _hex_to_rgb(hex_str: str) -> Tuple[float, float, float]:
    h = hex_str.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def _rgb_to_hex(rgb: Tuple[float, float, float]) -> str:
    return '#{:02X}{:02X}{:02X}'.format(
        max(0, min(255, int(round(rgb[0] * 255)))),
        max(0, min(255, int(round(rgb[1] * 255)))),
        max(0, min(255, int(round(rgb[2] * 255)))),
    )


def _lerp_hex(c0: str, c1: str, t: float) -> str:
    t = max(0.0, min(1.0, float(t)))
    r0, g0, b0 = _hex_to_rgb(c0)
    r1, g1, b1 = _hex_to_rgb(c1)
    return _rgb_to_hex((r0 + (r1 - r0) * t, g0 + (g1 - g0) * t, b0 + (b1 - b0) * t))


def _contrast_ratio(fg_hex: str, bg_hex: str) -> float:
    def lum(h: str) -> float:
        rgb = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in _hex_to_rgb(h)]
        return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]

    a, b = sorted((lum(fg_hex), lum(bg_hex)))
    return (b + 0.05) / (a + 0.05)


def _pick_text_color(bg_hex: str) -> str:
    return '#FFFFFF' if _contrast_ratio('#FFFFFF', bg_hex) >= _contrast_ratio('#0F172A', bg_hex) else '#0F172A'


def validate_matrix_spec(matrix: Any, node_id: str, color_validator, number_validator) -> None:
    """Validate populated matrix dimensions, values, labels, and tile palette options."""
    if not isinstance(matrix, dict):
        raise ValueError(f'Matrix node {node_id} requires a matrix JSON object')
    values = matrix.get('values')
    cell_text = matrix.get('cell_text')
    if values is None and cell_text is None:
        raise ValueError(f'Matrix node {node_id} requires matrix.values or matrix.cell_text')
    grid_rows: int = 0
    grid_cols: int = 0
    if values is not None:
        if (not isinstance(values, list) or not values
                or not all(isinstance(r, list) and r for r in values)):
            raise ValueError(f'Matrix node {node_id} matrix.values must be a nonempty 2D numeric array')
        ncols = {len(r) for r in values}
        if len(ncols) != 1:
            raise ValueError(f'Matrix node {node_id} matrix.values rows must share equal length')
        for r in values:
            for v in r:
                if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
                    raise ValueError(f'Matrix node {node_id} matrix.values must contain finite numbers')
        grid_rows, grid_cols = len(values), len(values[0])
    if cell_text is not None:
        if (not isinstance(cell_text, list) or not cell_text
                or not all(isinstance(r, list) and r for r in cell_text)):
            raise ValueError(f'Matrix node {node_id} matrix.cell_text must be a nonempty 2D array')
        ncols = {len(r) for r in cell_text}
        if len(ncols) != 1:
            raise ValueError(f'Matrix node {node_id} matrix.cell_text rows must share equal length')
        if values is not None and (len(cell_text) != grid_rows or len(cell_text[0]) != grid_cols):
            raise ValueError(f'Matrix node {node_id} cell_text shape must match values shape')
        grid_rows, grid_cols = len(cell_text), len(cell_text[0])
    if 'rows' in matrix:
        rows = matrix['rows']
        if not isinstance(rows, list) or len(rows) != grid_rows:
            raise ValueError(f'Matrix node {node_id} matrix.rows length must equal row count ({grid_rows})')
    if 'cols' in matrix:
        cols = matrix['cols']
        if not isinstance(cols, list) or len(cols) != grid_cols:
            raise ValueError(f'Matrix node {node_id} matrix.cols length must equal col count ({grid_cols})')
    if 'cell_colors' in matrix:
        cc = matrix['cell_colors']
        if not isinstance(cc, list) or len(cc) != grid_rows or any(not isinstance(r, list) or len(r) != grid_cols for r in cc):
            raise ValueError(f'Matrix node {node_id} matrix.cell_colors shape must match ({grid_rows}x{grid_cols})')
        for r in cc:
            for item in r:
                color_validator(item)
    if 'low_color' in matrix:
        color_validator(matrix['low_color'])
    if 'high_color' in matrix:
        color_validator(matrix['high_color'])
    if 'palette' in matrix:
        pal = matrix['palette']
        if pal != 'diverging' and pal not in MATRIX_PALETTES:
            color_validator(pal)
    if 'cell_gap_pt' in matrix:
        if number_validator(matrix['cell_gap_pt'], f'Matrix {node_id} cell_gap_pt') < 0:
            raise ValueError(f'Matrix {node_id} cell_gap_pt must be nonnegative')
    if 'cell_radius_pt' in matrix:
        if number_validator(matrix['cell_radius_pt'], f'Matrix {node_id} cell_radius_pt') < 0:
            raise ValueError(f'Matrix {node_id} cell_radius_pt must be nonnegative')


def resolve_matrix_tiles(matrix: dict, box_bounds: Tuple[float, float, float, float],
                         color_resolver, base_font: float) -> dict:
    """Compute exact pure-vector tile geometries, fills, labels, and contrast-safe ink colors."""
    vx, vy, vw, vh = box_bounds
    values = matrix.get('values')
    cell_text = matrix.get('cell_text')
    nrows = len(values) if values is not None else len(cell_text)
    ncols = len(values[0]) if values is not None else len(cell_text[0])

    row_labels = [str(r) for r in matrix.get('rows', [])]
    col_labels = [str(c) for c in matrix.get('cols', [])]
    row_pad = 12.0 if row_labels else 0.0
    col_pad = 10.0 if col_labels else 0.0
    gap = float(matrix.get('cell_gap_pt', 1.2))
    cell_radius = float(matrix.get('cell_radius_pt', 1.5))

    grid_x = vx + row_pad
    grid_y = vy + col_pad
    grid_w = max(4.0, vw - row_pad)
    grid_h = max(4.0, vh - col_pad)

    tile_w = max(2.0, (grid_w - gap * max(0, ncols - 1)) / ncols)
    tile_h = max(2.0, (grid_h - gap * max(0, nrows - 1)) / nrows)
    tile_font = max(5.5, min(base_font - 0.5, 0.56 * min(tile_w, tile_h)))

    pal = matrix.get('palette', 'blue')
    if pal == 'diverging':
        low_c = color_resolver(matrix.get('low_color', '#56B4E9'))
        mid_c = '#FFFFFF'
        high_c = color_resolver(matrix.get('high_color', '#D55E00'))
    elif pal in MATRIX_PALETTES:
        default_low, default_high = MATRIX_PALETTES[pal]
        low_c = color_resolver(matrix.get('low_color', default_low))
        mid_c = None
        high_c = color_resolver(matrix.get('high_color', default_high))
    else:
        low_c = color_resolver(matrix.get('low_color', '#FFFFFF'))
        mid_c = None
        high_c = color_resolver(matrix.get('high_color', pal))

    vmin, vmax = 0.0, 1.0
    if values is not None:
        flat = [float(v) for r in values for v in r]
        vmin = float(matrix.get('vmin', min(flat)))
        vmax = float(matrix.get('vmax', max(flat)))
    span = max(1e-9, vmax - vmin)

    explicit_colors = matrix.get('cell_colors')
    show_values = matrix.get('show_values', True)
    tiles: List[dict] = []
    for r_idx in range(nrows):
        for c_idx in range(ncols):
            tx = grid_x + c_idx * (tile_w + gap)
            ty = grid_y + r_idx * (tile_h + gap)
            if explicit_colors is not None:
                fill_hex = color_resolver(explicit_colors[r_idx][c_idx])
            elif values is not None:
                t = (float(values[r_idx][c_idx]) - vmin) / span
                if mid_c is not None:
                    fill_hex = _lerp_hex(low_c, mid_c, t * 2.0) if t < 0.5 else _lerp_hex(mid_c, high_c, (t - 0.5) * 2.0)
                else:
                    fill_hex = _lerp_hex(low_c, high_c, t)
            else:
                fill_hex = low_c

            txt_str = ''
            if cell_text is not None:
                txt_str = str(cell_text[r_idx][c_idx])
            elif show_values and values is not None:
                val = values[r_idx][c_idx]
                txt_str = f'{int(val)}' if float(val).is_integer() else f'{val:.2g}'

            tiles.append({
                'box': (tx, ty, tile_w, tile_h),
                'fill': fill_hex,
                'text': txt_str,
                'text_color': _pick_text_color(fill_hex),
                'radius': min(cell_radius, tile_w / 3.0, tile_h / 3.0),
            })

    row_positions = [
        (vx + row_pad - 3.0, grid_y + r_idx * (tile_h + gap) + tile_h / 2.0, row_labels[r_idx])
        for r_idx in range(len(row_labels))
    ]
    col_positions = [
        (grid_x + c_idx * (tile_w + gap) + tile_w / 2.0, vy + col_pad - 2.5, col_labels[c_idx])
        for c_idx in range(len(col_labels))
    ]
    return {
        'tiles': tiles,
        'rows': row_positions,
        'cols': col_positions,
        'font_pt': tile_font,
    }


def render_matrix_motif(ax, node: dict, box_bounds: Tuple[float, float, float, float],
                        color_resolver, base_font: float) -> dict:
    """Draw vector grid cells, semantic row/col headers, and high-contrast cell values."""
    from matplotlib.patches import FancyBboxPatch, Rectangle

    layout = resolve_matrix_tiles(node['matrix'], box_bounds, color_resolver, base_font)
    stroke_col = '#94A3B8'
    ink = color_resolver(node.get('text_color', '#0F172A'))
    font_pt = layout['font_pt']
    axis_font = max(5.8, min(base_font - 0.8, font_pt + 0.3))

    for tile in layout['tiles']:
        tx, ty, tw, th = tile['box']
        rad = tile['radius']
        if rad > 0.2:
            patch = FancyBboxPatch(
                (tx, ty), tw, th, boxstyle=f'round,pad=0,rounding_size={rad}',
                facecolor=tile['fill'], edgecolor=stroke_col, linewidth=0.45, zorder=2.3,
            )
        else:
            patch = Rectangle(
                (tx, ty), tw, th, facecolor=tile['fill'], edgecolor=stroke_col, linewidth=0.45, zorder=2.3,
            )
        ax.add_patch(patch)
        if tile['text']:
            ax.text(
                tx + tw / 2.0, ty + th / 2.0, tile['text'],
                ha='center', va='center', fontsize=font_pt,
                color=tile['text_color'], zorder=2.5,
            )

    for rx, ry, rlbl in layout['rows']:
        ax.text(rx, ry, rlbl, ha='right', va='center', fontsize=axis_font, fontweight='bold', color=ink, zorder=2.6)
    for cx, cy, clbl in layout['cols']:
        ax.text(cx, cy, clbl, ha='center', va='bottom', fontsize=axis_font, fontweight='bold', color=ink, zorder=2.6)
    return layout
