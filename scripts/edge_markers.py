"""Vector shaft curves and domain arrowheads/cardinality markers for Matplotlib and Draw.io."""
from __future__ import annotations

import math
from typing import Dict, List, Optional, Sequence, Tuple


MARKER_ALIASES = {
    'arrow': 'solid_arrow',
    'end': 'solid_arrow',
    'block': 'solid_arrow',
    'open': 'open_arrow',
    'inhibit': 'tbar',
    't_bar': 'tbar',
    'inheritance': 'hollow_triangle',
    'generalization': 'hollow_triangle',
    'realization': 'hollow_triangle',
    'composition': 'filled_diamond',
    'aggregation': 'hollow_diamond',
}

VALID_MARKERS = {
    'none',
    'solid_arrow',
    'open_arrow',
    'hollow_triangle',
    'filled_diamond',
    'hollow_diamond',
    'tbar',
    'er_one',
    'er_mand_one',
    'er_many',
    'er_zero_one',
    'er_one_many',
    'er_zero_many',
}

# Exact diagrams.net (mxGraph) arrow keyword & fill bit pairs
DRAWIO_MARKERS: Dict[str, Tuple[str, str]] = {
    'none': ('none', '0'),
    'solid_arrow': ('blockThin', '1'),
    'open_arrow': ('open', '0'),
    'hollow_triangle': ('block', '0'),
    'filled_diamond': ('diamondThin', '1'),
    'hollow_diamond': ('diamondThin', '0'),
    'tbar': ('dash', '0'),
    'er_one': ('ERone', '0'),
    'er_mand_one': ('ERmandOne', '0'),
    'er_many': ('ERmany', '0'),
    'er_zero_one': ('ERzeroToOne', '0'),
    'er_one_many': ('ERoneToMany', '0'),
    'er_zero_many': ('ERzeroToMany', '0'),
}


def normalize_marker(name: Optional[str]) -> str:
    if name is None:
        return 'none'
    if not isinstance(name, str):
        raise ValueError('Edge marker must be text')
    key = MARKER_ALIASES.get(name.strip().lower(), name.strip().lower())
    if key not in VALID_MARKERS:
        raise ValueError(f'Unknown edge marker "{name}". Valid: {sorted(VALID_MARKERS)}')
    return key


def resolve_edge_markers(edge: dict) -> Tuple[str, str]:
    """Return normalized (start_marker, end_marker) preserving legacy `arrow` semantics."""
    arrow = edge.get('arrow', 'end')
    default_start = 'solid_arrow' if arrow == 'both' else 'none'
    default_end = 'solid_arrow' if arrow in ('end', 'both') else 'none'
    start = normalize_marker(edge['start_marker']) if 'start_marker' in edge else default_start
    end = normalize_marker(edge['end_marker']) if 'end_marker' in edge else default_end
    return start, end


def drawio_arrow_attrs(start_marker: str, end_marker: str) -> str:
    s_name, s_fill = DRAWIO_MARKERS[start_marker]
    e_name, e_fill = DRAWIO_MARKERS[end_marker]
    return f'startArrow={s_name};startFill={s_fill};endArrow={e_name};endFill={e_fill};'


def curved_route(points: Sequence[Sequence[float]], curve_spec=True) -> Tuple[List[Tuple[str, Tuple[float, float]]], List[Tuple[float, float]], Tuple[float, float]]:
    """Build smooth Bezier SVG-like commands, sampled polyline points, and Draw.io handle point."""
    pts = [(float(p[0]), float(p[1])) for p in points]
    if len(pts) == 2:
        a, b = pts
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dy)
        if length < 1e-6:
            return [('M', a), ('L', b)], [a, b], a
        sag = float(curve_spec) if isinstance(curve_spec, (int, float)) and not isinstance(curve_spec, bool) else min(28.0, max(14.0, 0.22 * length))
        nx, ny = -dy / length, dx / length
        ctrl = ((a[0] + b[0]) / 2 + nx * sag, (a[1] + b[1]) / 2 + ny * sag)
        commands = [('M', a), ('Q', ctrl), ('Q', b)]
        samples = [a]
        for step in range(1, 25):
            t = step / 24.0
            samples.append((
                (1 - t) ** 2 * a[0] + 2 * (1 - t) * t * ctrl[0] + t ** 2 * b[0],
                (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * ctrl[1] + t ** 2 * b[1],
            ))
        midpoint = ((0.25 * a[0] + 0.5 * ctrl[0] + 0.25 * b[0]), (0.25 * a[1] + 0.5 * ctrl[1] + 0.25 * b[1]))
        return commands, samples, midpoint
    if len(pts) == 3:
        a, ctrl, b = pts
        commands = [('M', a), ('Q', ctrl), ('Q', b)]
        samples = [a]
        for step in range(1, 25):
            t = step / 24.0
            samples.append((
                (1 - t) ** 2 * a[0] + 2 * (1 - t) * t * ctrl[0] + t ** 2 * b[0],
                (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * ctrl[1] + t ** 2 * b[1],
            ))
        return commands, samples, ctrl
    # Multi-point polyline smoothed via Catmull-midpoint quadratic chain
    commands = [('M', pts[0])]
    samples = [pts[0]]
    for i in range(1, len(pts) - 1):
        p_curr = pts[i]
        p_next = pts[i + 1]
        mid = ((p_curr[0] + p_next[0]) / 2, (p_curr[1] + p_next[1]) / 2) if i < len(pts) - 2 else p_next
        p0 = samples[-1]
        commands.extend([('Q', p_curr), ('Q', mid)])
        for step in range(1, 13):
            t = step / 12.0
            samples.append((
                (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p_curr[0] + t ** 2 * mid[0],
                (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p_curr[1] + t ** 2 * mid[1],
            ))
    if samples[-1] != pts[-1]:
        commands.append(('L', pts[-1]))
        samples.append(pts[-1])
    mid_ctrl = pts[len(pts) // 2]
    return commands, samples, mid_ctrl


def _marker_pullback(marker: str, scale: float, linewidth: float, *, dashed: bool = False) -> float:
    if marker == 'none':
        return 0.0
    reach = 0.55 * scale
    if marker == 'solid_arrow':
        return reach if dashed else 0.45 * reach
    if marker in ('open_arrow', 'tbar'):
        return 0.4 * linewidth
    if marker == 'hollow_triangle':
        return 0.95 * reach
    if marker in ('filled_diamond', 'hollow_diamond'):
        return 1.65 * reach
    if marker in ('er_one', 'er_mand_one', 'er_many', 'er_one_many'):
        return 0.25 * linewidth
    if marker in ('er_zero_one', 'er_zero_many'):
        # Leave shaft stopping at outer edge of optional circle
        u = 0.65 * scale
        return 1.25 * u + 0.30 * u
    return 0.0


def _draw_single_marker(ax, marker: str, tip: Tuple[float, float], dx: float, dy: float,
                        stroke: str, scale: float, linewidth: float, zorder: float) -> None:
    from matplotlib.patches import Circle, Polygon

    # Unit normal pointing 90 degrees left from direction vector (dx, dy)
    nx, ny = -dy, dx

    def pt(dist_back: float, side: float = 0.0) -> Tuple[float, float]:
        return (tip[0] - dx * dist_back + nx * side, tip[1] - dy * dist_back + ny * side)

    reach = 0.55 * scale
    half_w = 0.28 * scale

    if marker == 'solid_arrow':
        poly = Polygon([tip, pt(reach, half_w), pt(0.85 * reach, 0.0), pt(reach, -half_w)],
                       closed=True, facecolor=stroke, edgecolor='none', zorder=zorder)
        ax.add_patch(poly)
    elif marker == 'hollow_triangle':
        tri_len = 0.95 * reach
        tri_w = 0.48 * reach
        poly = Polygon([tip, pt(tri_len, tri_w), pt(tri_len, -tri_w)],
                       closed=True, facecolor='#FFFFFF', edgecolor=stroke, lw=linewidth,
                       joinstyle='round', zorder=zorder + 0.05)
        ax.add_patch(poly)
    elif marker == 'open_arrow':
        for side in (1.0, -1.0):
            p = pt(0.95 * reach, side * 0.52 * reach)
            ax.plot([p[0], tip[0]], [p[1], tip[1]], color=stroke, lw=linewidth,
                    solid_capstyle='round', zorder=zorder + 0.05)
    elif marker in ('filled_diamond', 'hollow_diamond'):
        d_len = 1.65 * reach
        d_mid = d_len * 0.5
        d_w = 0.42 * reach
        fc = stroke if marker == 'filled_diamond' else '#FFFFFF'
        poly = Polygon([tip, pt(d_mid, d_w), pt(d_len, 0.0), pt(d_mid, -d_w)],
                       closed=True, facecolor=fc, edgecolor=stroke, lw=linewidth,
                       joinstyle='miter', zorder=zorder + 0.05)
        ax.add_patch(poly)
    elif marker == 'tbar':
        bar_w = 0.48 * scale
        p1, p2 = pt(0.35 * linewidth, bar_w), pt(0.35 * linewidth, -bar_w)
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=stroke, lw=max(linewidth * 1.25, 1.15),
                solid_capstyle='butt', zorder=zorder + 0.05)
    elif marker.startswith('er_'):
        u = 0.65 * scale
        w = 0.44 * scale
        r = 0.30 * u
        if marker == 'er_one':
            p1, p2 = pt(0.55 * u, w), pt(0.55 * u, -w)
            ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=stroke, lw=linewidth, zorder=zorder + 0.05)
        elif marker == 'er_mand_one':
            for offset in (0.35 * u, 0.85 * u):
                p1, p2 = pt(offset, w), pt(offset, -w)
                ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=stroke, lw=linewidth, zorder=zorder + 0.05)
        elif marker in ('er_many', 'er_one_many', 'er_zero_many'):
            fork_base = pt(0.95 * u, 0.0)
            for s in (w, -w):
                branch = pt(0.0, s)
                ax.plot([fork_base[0], branch[0]], [fork_base[1], branch[1]],
                        color=stroke, lw=linewidth, solid_capstyle='round', zorder=zorder + 0.05)
            center_tip = pt(0.0, 0.0)
            ax.plot([fork_base[0], center_tip[0]], [fork_base[1], center_tip[1]],
                    color=stroke, lw=linewidth, zorder=zorder + 0.05)
            if marker == 'er_one_many':
                p1, p2 = pt(1.10 * u, w), pt(1.10 * u, -w)
                ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=stroke, lw=linewidth, zorder=zorder + 0.05)
            elif marker == 'er_zero_many':
                c_pt = pt(1.25 * u, 0.0)
                ax.add_patch(Circle(c_pt, r, facecolor='#FFFFFF', edgecolor=stroke,
                                    lw=linewidth, zorder=zorder + 0.08))
        elif marker == 'er_zero_one':
            p1, p2 = pt(0.55 * u, w), pt(0.55 * u, -w)
            ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=stroke, lw=linewidth, zorder=zorder + 0.05)
            c_pt = pt(1.15 * u, 0.0)
            ax.add_patch(Circle(c_pt, r, facecolor='#FFFFFF', edgecolor=stroke,
                                lw=linewidth, zorder=zorder + 0.08))


def draw_connector_with_markers(
    ax,
    commands: Sequence[Tuple[str, Tuple[float, float]]],
    start_marker: str,
    end_marker: str,
    stroke: str,
    *,
    scale: float,
    linewidth: float,
    zorder: float,
    linestyle=None,
) -> None:
    """Render any straight/rounded/curved shaft with custom UML/ERD/Bio/Flow endpoint markers."""
    from matplotlib.patches import PathPatch
    from matplotlib.path import Path as PlotPath

    shaft = list(commands)
    is_dashed = linestyle is not None

    # Compute exact inward tangent vectors and pull shaft ends back to clear hollow markers
    endpoints = []
    if len(shaft) >= 2:
        for is_end, marker in ((False, start_marker), (True, end_marker)):
            idx = -1 if is_end else 0
            nbr_idx = -2 if is_end else 1
            tip = shaft[idx][1]
            nbr = shaft[nbr_idx][1]
            length = math.hypot(tip[0] - nbr[0], tip[1] - nbr[1])
            if length < 1e-6:
                continue
            dx = (tip[0] - nbr[0]) / length
            dy = (tip[1] - nbr[1]) / length
            pull = min(_marker_pullback(marker, scale, linewidth, dashed=is_dashed), 0.45 * length)
            if pull > 0:
                shaft[idx] = (shaft[idx][0], (tip[0] - dx * pull, tip[1] - dy * pull))
            endpoints.append((marker, tip, dx, dy))

    codes = {'M': PlotPath.MOVETO, 'L': PlotPath.LINETO, 'Q': PlotPath.CURVE3, 'Z': PlotPath.CLOSEPOLY}
    path_obj = PlotPath([p for _, p in shaft], [codes[cmd] for cmd, _ in shaft])
    kw = dict(facecolor='none', edgecolor=stroke, linewidth=linewidth, zorder=zorder,
              joinstyle='round', capstyle='round')
    if linestyle is not None:
        kw['linestyle'] = linestyle
    ax.add_patch(PathPatch(path_obj, **kw))

    for marker, tip, dx, dy in endpoints:
        if marker != 'none':
            _draw_single_marker(ax, marker, tip, dx, dy, stroke, scale, linewidth, zorder + 0.02)
