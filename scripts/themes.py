"""Curated Publication Themes for Scientific & Technical Figures."""
from __future__ import annotations

from copy import deepcopy
from typing import Any, Dict

try:
    from .node_shapes import palette_role
except ImportError:
    try:
        from scripts.node_shapes import palette_role
    except ImportError:
        from node_shapes import palette_role


THEMES: Dict[str, Dict[str, Any]] = {
    'nature-editorial': {
        'name': 'nature-editorial',
        'text_color': '#0F172A',
        'header_text_color': '#FFFFFF',
        'detail_color': '#475569',
        'detail_font_pt': 8.0,
        'title_detail_gap_pt': 2.2,
        'connector_color': '#334155',
        'connector_width_pt': 1.15,
        'line_width_pt': 0.75,
        'corner_radius_pt': 5.0,
        'arrow_scale': 7.0,
        'shadow': False,
        'container_fill': '#F8FAFC',
        'fills': {
            'process': '#FFFFFF',
            'data': '#EEF4F9',
            'input': '#F3F2F8',
            'decision': '#FBF5EC',
            'terminator': '#EDF5F2',
            'header': '#1E3A5F',
        },
        'strokes': {
            'process': '#64748B',
            'data': '#2B5B84',
            'input': '#524E7D',
            'decision': '#9C6126',
            'terminator': '#246A59',
            'header': '#1E3A5F',
            'group': '#94A3B8',
        },
        'accents': {
            'data': '#2B5B84',
            'input': '#524E7D',
            'decision': '#9C6126',
            'terminator': '#246A59',
            'process': '#2B5B84',
        },
    },
    'tol-muted': {
        'name': 'tol-muted',
        'text_color': '#111827',
        'header_text_color': '#FFFFFF',
        'detail_color': '#4B5563',
        'detail_font_pt': 8.0,
        'title_detail_gap_pt': 2.2,
        'connector_color': '#2D3748',
        'connector_width_pt': 1.15,
        'line_width_pt': 0.75,
        'corner_radius_pt': 5.0,
        'arrow_scale': 7.0,
        'shadow': False,
        'container_fill': '#F8FAFC',
        'fills': {
            'process': '#FFFFFF',
            'data': '#EEF1F9',
            'input': '#EDF7F5',
            'decision': '#FAF7EB',
            'terminator': '#EDF5EF',
            'header': '#332288',
        },
        'strokes': {
            'process': '#5B6573',
            'data': '#332288',
            'input': '#277D70',
            'decision': '#8A7928',
            'terminator': '#117733',
            'header': '#332288',
            'group': '#94A3B8',
        },
        'accents': {
            'data': '#332288',
            'input': '#277D70',
            'decision': '#8A7928',
            'terminator': '#117733',
            'process': '#332288',
        },
    },
    'okabe-ito': {
        'name': 'okabe-ito',
        'text_color': '#0F172A',
        'header_text_color': '#FFFFFF',
        'detail_color': '#475569',
        'detail_font_pt': 8.0,
        'title_detail_gap_pt': 2.2,
        'connector_color': '#1E293B',
        'connector_width_pt': 1.15,
        'line_width_pt': 0.75,
        'corner_radius_pt': 5.0,
        'arrow_scale': 7.0,
        'shadow': False,
        'container_fill': '#F8FAFC',
        'fills': {
            'process': '#FFFFFF',
            'data': '#EAF4FA',
            'input': '#F0F8FD',
            'decision': '#FEF5E6',
            'terminator': '#E6F5F0',
            'header': '#0072B2',
        },
        'strokes': {
            'process': '#64748B',
            'data': '#0072B2',
            'input': '#0072B2',
            'decision': '#D55E00',
            'terminator': '#009E73',
            'header': '#0072B2',
            'group': '#94A3B8',
        },
        'accents': {
            'data': '#0072B2',
            'input': '#56B4E9',
            'decision': '#E69F00',
            'terminator': '#009E73',
            'process': '#0072B2',
        },
    },
    'print-mono': {
        'name': 'print-mono',
        'text_color': '#111827',
        'header_text_color': '#FFFFFF',
        'detail_color': '#4B5563',
        'detail_font_pt': 8.0,
        'title_detail_gap_pt': 2.2,
        'connector_color': '#111827',
        'connector_width_pt': 1.15,
        'line_width_pt': 0.75,
        'corner_radius_pt': 4.0,
        'arrow_scale': 7.0,
        'shadow': False,
        'container_fill': '#F9FAFB',
        'fills': {
            'process': '#FFFFFF',
            'data': '#F3F4F6',
            'input': '#E5E7EB',
            'decision': '#F9FAFB',
            'terminator': '#F3F4F6',
            'header': '#111827',
        },
        'strokes': {
            'process': '#4B5563',
            'data': '#374151',
            'input': '#374151',
            'decision': '#111827',
            'terminator': '#374151',
            'header': '#111827',
            'group': '#9CA3AF',
        },
        'accents': {
            'data': '#111827',
            'input': '#374151',
            'decision': '#111827',
            'terminator': '#374151',
            'process': '#111827',
        },
    },
}

AUTO_FONTS = ['Helvetica', 'Arial', 'Liberation Sans', 'Inter', 'IBM Plex Sans', 'Segoe UI', 'DejaVu Sans']


def resolve_font(requested_font: str = 'DejaVu Sans') -> tuple[str, str]:
    """Resolve requested font or 'auto' to an installed font name and file path."""
    from matplotlib import font_manager
    if requested_font == 'auto':
        for candidate in AUTO_FONTS:
            try:
                font_path = font_manager.findfont(candidate, fallback_to_default=False)
                font_name = font_manager.FontProperties(fname=font_path).get_name()
                return font_name, font_path
            except ValueError:
                continue
        font_path = font_manager.findfont('DejaVu Sans')
        return 'DejaVu Sans', font_path
    try:
        font_path = font_manager.findfont(requested_font, fallback_to_default=False)
        font_name = font_manager.FontProperties(fname=font_path).get_name()
        return font_name, font_path
    except ValueError:
        font_path = font_manager.findfont('DejaVu Sans')
        return 'DejaVu Sans', font_path


def apply_theme(spec: dict, theme_override: str | None = None) -> dict:
    """Apply theme defaults to a specification copy without modifying explicit overrides."""
    if not isinstance(spec, dict):
        return spec
    resolved = deepcopy(spec)
    if not isinstance(resolved.get('style', {}), dict):
        return resolved
    style = resolved.setdefault('style', {})
    if theme_override is not None:
        style['theme'] = theme_override
    theme_name = style.get('theme')
    if not theme_name:
        return resolved
    if not isinstance(theme_name, str) or theme_name not in THEMES:
        valid = ', '.join(sorted(THEMES.keys()))
        raise ValueError(f"Unknown theme: {theme_name}. Valid themes: {valid}")
    theme = THEMES[theme_name]

    # Style defaults
    canvas = resolved.get('canvas', {})
    for key in ('connector_color', 'connector_width_pt', 'line_width_pt', 'corner_radius_pt', 'arrow_scale', 'shadow',
                'detail_color', 'detail_font_pt', 'title_detail_gap_pt'):
        if key in theme and key not in style:
            style[key] = theme[key]
            if key == 'detail_font_pt' and isinstance(canvas, dict):
                canvas_font = canvas.get('font_pt', 9)
                if isinstance(canvas_font, (int, float)) and not isinstance(canvas_font, bool) and canvas_font > 0:
                    style[key] = min(style[key], canvas_font)
                minimum = canvas.get('min_font_pt', 8.5)
                if isinstance(minimum, (int, float)) and not isinstance(minimum, bool) and minimum > 0:
                    style[key] = max(style[key], minimum)

    # Node defaults
    nodes = resolved.get('nodes', [])
    if isinstance(nodes, list):
        for node in nodes:
            if not isinstance(node, dict):
                continue
            shape = node.get('shape', 'process')
            if not isinstance(shape, str):
                continue
            if shape == 'group':
                if 'container_fill' not in node and 'container_fill' in theme:
                    node['container_fill'] = theme['container_fill']
                if 'stroke_color' not in node and 'group' in theme.get('strokes', {}):
                    node['stroke_color'] = theme['strokes']['group']
                if 'text_color' not in node and 'text_color' in theme:
                    node['text_color'] = theme['text_color']
            else:
                role = palette_role(shape)
                if 'fill' not in node and role in theme.get('fills', {}):
                    node['fill'] = theme['fills'][role]
                if 'stroke_color' not in node and role in theme.get('strokes', {}):
                    node['stroke_color'] = theme['strokes'][role]
                if 'text_color' not in node:
                    if shape == 'header':
                        node['text_color'] = theme.get('header_text_color', '#FFFFFF')
                    else:
                        tc = theme.get('text_color', '#111827')
                        if 'fill' in node:
                            try:
                                from .render_diagram import contrast, color
                            except Exception:
                                try:
                                    from render_diagram import contrast, color
                                except Exception:
                                    try:
                                        from scripts.render_diagram import contrast, color
                                    except Exception:
                                        contrast = color = None
                            if contrast and color:
                                try:
                                    bg_c = color(node['fill'])
                                    if contrast(color(tc), bg_c) < 4.5:
                                        tc = '#000000' if contrast(color('#000000'), bg_c) >= 4.5 else '#FFFFFF'
                                except Exception:
                                    pass
                        node['text_color'] = tc
    return resolved
