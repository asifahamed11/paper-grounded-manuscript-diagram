"""Vector Matplotlib inset charts and editorial Stage 4b plot styling helpers."""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

try:
    from .themes import THEMES
except ImportError:
    try:
        from scripts.themes import THEMES
    except ImportError:
        from themes import THEMES


CHART_KINDS = {'bar_track', 'line_curve', 'heatmap', 'gradient_bar'}


def validate_chart_spec(chart: Any, node_id: str) -> None:
    if not isinstance(chart, dict):
        raise ValueError(f'Node {node_id} chart must be a JSON object')
    kind = chart.get('kind')
    if kind not in CHART_KINDS:
        raise ValueError(f'Node {node_id} chart.kind must be one of {sorted(CHART_KINDS)}')
    if kind == 'bar_track':
        vals = chart.get('values')
        if not isinstance(vals, list) or not vals or not all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in vals):
            raise ValueError(f'Node {node_id} bar_track requires nonempty finite numeric values')
    elif kind == 'line_curve':
        series = chart.get('series')
        vals = chart.get('values')
        if series is not None:
            if not isinstance(series, list) or not series:
                raise ValueError(f'Node {node_id} line_curve.series must be a nonempty list')
            for idx, item in enumerate(series):
                if not isinstance(item, dict) or not isinstance(item.get('values'), list) or len(item['values']) < 2:
                    raise ValueError(f'Node {node_id} line_curve.series[{idx}] needs at least 2 values')
        elif not isinstance(vals, list) or len(vals) < 2:
            raise ValueError(f'Node {node_id} line_curve requires values (>=2 points) or series')
    elif kind == 'heatmap':
        vals = chart.get('values')
        if (not isinstance(vals, list) or not vals
                or not all(isinstance(row, list) and row and all(isinstance(v, (int, float)) and math.isfinite(v) for v in row) for row in vals)):
            raise ValueError(f'Node {node_id} heatmap requires a 2D numeric matrix in values')
    elif kind == 'gradient_bar':
        if 'marker_pos' in chart:
            mp = chart['marker_pos']
            if isinstance(mp, bool) or not isinstance(mp, (int, float)) or not 0.0 <= mp <= 1.0:
                raise ValueError(f'Node {node_id} gradient_bar.marker_pos must lie in [0, 1]')


def _hex_to_rgb(hex_str: str) -> Tuple[float, float, float]:
    h = hex_str.lstrip('#')
    if len(h) != 6:
        return (0.17, 0.36, 0.52)
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def _lerp_color(c0: Tuple[float, float, float], c1: Tuple[float, float, float], t: float) -> Tuple[float, float, float]:
    t = max(0.0, min(1.0, t))
    return tuple(c0[i] + (c1[i] - c0[i]) * t for i in range(3))


def apply_editorial_axes(ax, *, font_pt: float = 8.0, theme_name: str = 'nature-editorial',
                         grid_y: bool = False) -> None:
    """Apply despined publication-grade styling to any Matplotlib Axes."""
    theme = THEMES.get(theme_name, THEMES['nature-editorial'])
    spine_color = theme['strokes'].get('process', '#64748B')
    ink = theme['text_color']
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color(spine_color)
    ax.spines['bottom'].set_color(spine_color)
    ax.spines['left'].set_linewidth(0.75)
    ax.spines['bottom'].set_linewidth(0.75)
    ax.tick_params(colors=ink, labelsize=font_pt, width=0.65, length=2.8, pad=2)
    ax.xaxis.label.set_color(ink)
    ax.yaxis.label.set_color(ink)
    ax.title.set_color(ink)
    if grid_y:
        ax.yaxis.grid(True, linestyle='--', linewidth=0.5, color='#E2E8F0', alpha=0.9)
        ax.set_axisbelow(True)


def render_plot_inset(fig, canvas_width: float, canvas_height: float,
                      plot_box: Tuple[float, float, float, float],
                      node: dict, design: dict, color_resolver) -> None:
    """Render pure-vector signal tracks, curves, heatmaps, or gradients inside a plot_inset node."""
    from matplotlib.patches import Circle, Rectangle

    chart = node['chart']
    kind = chart['kind']
    px, py, pw, ph = plot_box
    pad_l = chart.get('pad_left_pt', 32.0 if kind in ('bar_track', 'line_curve') and chart.get('show_axes', True) else 8.0)
    pad_r = chart.get('pad_right_pt', 8.0)
    pad_t = chart.get('pad_top_pt', 5.0)
    default_b = 18.0 if (kind in ('bar_track', 'line_curve') and chart.get('x_label')) else (13.0 if kind in ('bar_track', 'line_curve', 'gradient_bar') else 6.0)
    pad_b = chart.get('pad_bottom_pt', default_b)

    ix = px + pad_l
    iy = py + pad_t
    iw = max(8.0, pw - pad_l - pad_r)
    ih = max(8.0, ph - pad_t - pad_b)

    fx = ix / canvas_width
    fy = 1.0 - (iy + ih) / canvas_height
    fw = iw / canvas_width
    fh = ih / canvas_height

    sub_ax = fig.add_axes([fx, fy, fw, fh], facecolor='none')
    sub_ax.set_zorder(3.5)

    accent = color_resolver(chart.get('color', node.get('stroke_color', '#2B5B84')))
    secondary = color_resolver(chart.get('secondary_color', '#9C6126'))
    ink = color_resolver(design.get('text_color', '#0F172A'))
    font_pt = float(chart.get('font_pt', 6.5))

    if kind == 'bar_track':
        vals = list(chart['values'])
        xs = list(range(len(vals)))
        top_nice = math.ceil(max(vals) * 10.0) / 10.0 if vals else 1.0
        y_lim = chart.get('y_lim', [0, max(1.0, top_nice)])
        bar_w = chart.get('bar_width', 0.72)
        sub_ax.bar(xs, vals, width=bar_w, color=accent, edgecolor='none', alpha=0.88)
        sub_ax.set_xlim(-0.6, len(vals) - 0.4)
        sub_ax.set_ylim(y_lim[0], y_lim[1])
        apply_editorial_axes(sub_ax, font_pt=font_pt)
        if not chart.get('show_axes', True):
            sub_ax.set_xticks([])
            sub_ax.set_yticks([])
        else:
            sub_ax.set_xticks([])
            sub_ax.set_yticks([y_lim[0], y_lim[1]])
            sub_ax.set_yticklabels([f'{y_lim[0]:g}', f'{y_lim[1]:g}'])
        if chart.get('x_label'):
            sub_ax.set_xlabel(str(chart['x_label']), fontsize=font_pt, labelpad=2)
        if chart.get('y_label'):
            sub_ax.set_ylabel(str(chart['y_label']), fontsize=font_pt, labelpad=1)

    elif kind == 'line_curve':
        series_list = chart.get('series') or [{'values': chart['values'], 'color': accent}]
        palette = [accent, secondary, '#246A59', '#524E7D']
        y_min, y_max = float('inf'), float('-inf')
        max_len = 0
        for idx, s in enumerate(series_list):
            vals = s['values']
            xs = chart.get('x') or list(range(len(vals)))
            col = color_resolver(s.get('color', palette[idx % len(palette)]))
            ls = '--' if s.get('style') == 'dashed' else '-'
            sub_ax.plot(xs, vals, color=col, linewidth=float(s.get('width', 1.25)),
                        linestyle=ls, solid_capstyle='round')
            y_min = min(y_min, min(vals))
            y_max = max(y_max, max(vals))
            max_len = max(max_len, len(vals))
        span = max(1e-6, y_max - y_min)
        y_lim = chart.get('y_lim', [y_min - 0.08 * span, y_max + 0.08 * span])
        sub_ax.set_ylim(y_lim[0], y_lim[1])
        apply_editorial_axes(sub_ax, font_pt=font_pt, grid_y=chart.get('grid', False))
        if not chart.get('show_axes', True):
            sub_ax.set_xticks([])
            sub_ax.set_yticks([])
        else:
            sub_ax.set_yticks([round(y_lim[0], 2), round(y_lim[1], 2)])
            if 'x' not in chart:
                sub_ax.set_xticks([0, max_len - 1] if max_len > 1 else [0])
        if chart.get('x_label'):
            sub_ax.set_xlabel(str(chart['x_label']), fontsize=font_pt, labelpad=2)
        if chart.get('y_label'):
            sub_ax.set_ylabel(str(chart['y_label']), fontsize=font_pt, labelpad=1)

    elif kind == 'heatmap':
        mat = chart['values']
        rows = len(mat)
        cols = max(len(r) for r in mat)
        flat = [v for r in mat for v in r]
        vmin = chart.get('vmin', min(flat))
        vmax = chart.get('vmax', max(flat))
        span = max(1e-9, vmax - vmin)
        low_rgb = _hex_to_rgb(color_resolver(chart.get('low_color', '#F8FAFC')))
        high_rgb = _hex_to_rgb(accent)
        # Render as pure vector Rectangles so SVG/PDF contain zero raster bitmaps
        for r_idx, row in enumerate(mat):
            for c_idx, val in enumerate(row):
                t = (val - vmin) / span
                fc = _lerp_color(low_rgb, high_rgb, t)
                sub_ax.add_patch(Rectangle((c_idx, rows - 1 - r_idx), 1.0, 1.0,
                                           facecolor=fc, edgecolor='#FFFFFF', linewidth=0.4))
        sub_ax.set_xlim(0, cols)
        sub_ax.set_ylim(0, rows)
        for sp in sub_ax.spines.values():
            sp.set_edgecolor('#94A3B8')
            sp.set_linewidth(0.6)
        sub_ax.set_xticks([])
        sub_ax.set_yticks([])

    elif kind == 'gradient_bar':
        steps = 28
        low_rgb = _hex_to_rgb(color_resolver(chart.get('low_color', '#FFFFFF')))
        high_rgb = _hex_to_rgb(accent)
        for i in range(steps):
            t = i / max(1, steps - 1)
            sub_ax.add_patch(Rectangle((i / steps, 0.25), 1.02 / steps, 0.50,
                                       facecolor=_lerp_color(low_rgb, high_rgb, 1.0 - t if chart.get('invert', False) else t),
                                       edgecolor='none'))
        sub_ax.add_patch(Rectangle((0.0, 0.25), 1.0, 0.50, facecolor='none',
                                   edgecolor='#475569', linewidth=0.75))
        if 'marker_pos' in chart:
            mp = float(chart['marker_pos'])
            sub_ax.plot([mp], [0.50], marker='o', markersize=5.0,
                        markerfacecolor=color_resolver(chart.get('marker_color', '#FFFFFF')),
                        markeredgecolor=ink, markeredgewidth=1.0, zorder=5)
        low_lbl = chart.get('left_label', 'Low')
        high_lbl = chart.get('right_label', 'High')
        sub_ax.text(0.0, 0.06, str(low_lbl), ha='left', va='center', fontsize=font_pt, color=ink)
        sub_ax.text(1.0, 0.06, str(high_lbl), ha='right', va='center', fontsize=font_pt, color=ink)
        sub_ax.set_xlim(0, 1)
        sub_ax.set_ylim(0, 0.85)
        sub_ax.axis('off')
