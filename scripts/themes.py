"""Curated Publication Themes for Scientific & Technical Figures."""
from __future__ import annotations

from copy import deepcopy
from typing import Any, Dict

try:
    from .node_shapes import palette_role
    from .specimen_panels import ROLE_DEFAULT_STROKES
except ImportError:
    try:
        from scripts.node_shapes import palette_role
        from scripts.specimen_panels import ROLE_DEFAULT_STROKES
    except ImportError:
        from node_shapes import palette_role
        from specimen_panels import ROLE_DEFAULT_STROKES


# Canonical 9-color Okabe-Ito Color Universal Design (CUD) palette including neutral white.
OKABE_ITO_PALETTE: Dict[str, str] = {
    'black': '#000000',
    'orange': '#E69F00',
    'sky_blue': '#56B4E9',
    'bluish_green': '#009E73',
    'yellow': '#F0E442',
    'blue': '#0072B2',
    'vermillion': '#D55E00',
    'reddish_purple': '#CC79A7',
    'white': '#FFFFFF',
}


THEMES: Dict[str, Dict[str, Any]] = {
    'nature-editorial': {
        'name': 'nature-editorial',
        'canvas_fill': '#FFFFFF',
        'text_color': '#0F172A',
        'header_text_color': '#FFFFFF',
        'detail_color': '#1E293B',
        'detail_font_pt': 8.0,
        'title_detail_gap_pt': 2.2,
        'connector_color': '#1E293B',
        'connector_width_pt': 1.2,
        'line_width_pt': 0.9,
        'corner_radius_pt': 5.0,
        'arrow_scale': 7.0,
        'shadow': False,
        'container_fill': '#F2F6FA',
        'fills': {
            'process': '#EEF4FA',
            'data': '#D8E7F5',
            'input': '#E6E2F3',
            'decision': '#F8E6CE',
            'terminator': '#D4EDE4',
            'base': '#FFFFFF',
            'header': '#1E3A5F',
        },
        'strokes': {
            'process': '#476685',
            'data': '#1E4E79',
            'input': '#524E7D',
            'decision': '#9C5B16',
            'terminator': '#1C6E58',
            'base': '#476685',
            'header': '#1E3A5F',
            'group': '#64748B',
        },
        'shape_fills': {
            'plot_inset': '#FFFFFF',
            'specimen': '#FFFFFF',
            'matrix': '#FFFFFF',
            'conv_stack': '#D8E7F5',
        },
        'shape_strokes': {
            'plot_inset': '#476685',
            'specimen': '#1E4E79',
            'matrix': '#1E4E79',
            'conv_stack': '#1E4E79',
        },
        'accents': {
            'data': '#1E4E79',
            'input': '#524E7D',
            'decision': '#9C5B16',
            'terminator': '#1C6E58',
            'process': '#1E4E79',
        },
    },
    'tol-muted': {
        'name': 'tol-muted',
        'canvas_fill': '#FFFFFF',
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
            'base': '#FFFFFF',
            'header': '#332288',
        },
        'strokes': {
            'process': '#5B6573',
            'data': '#332288',
            'input': '#277D70',
            'decision': '#8A7928',
            'terminator': '#117733',
            'base': '#5B6573',
            'header': '#332288',
            'group': '#94A3B8',
        },
        'shape_fills': {
            'plot_inset': '#FFFFFF',
            'specimen': '#FFFFFF',
            'matrix': '#FFFFFF',
            'conv_stack': '#EEF1F9',
        },
        'shape_strokes': {
            'plot_inset': '#332288',
            'specimen': '#332288',
            'matrix': '#332288',
            'conv_stack': '#332288',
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
        'canvas_fill': '#FFFFFF',
        'palette': dict(OKABE_ITO_PALETTE),
        'text_color': '#0F172A',
        'header_text_color': '#FFFFFF',
        'detail_color': '#1E293B',
        'detail_font_pt': 8.0,
        'title_detail_gap_pt': 2.2,
        'connector_color': '#1E293B',
        'connector_width_pt': 1.25,
        'line_width_pt': 1.0,
        'corner_radius_pt': 5.0,
        'arrow_scale': 7.0,
        'shadow': False,
        'container_fill': '#F0F7FC',
        'fills': {
            'process': '#D6EEFA',      # Okabe-Ito Sky Blue 24%
            'data': '#BCE0F2',         # Okabe-Ito Blue 26%
            'input': '#EED0E0',        # Okabe-Ito Reddish Purple 35%
            'decision': '#F7D994',     # Okabe-Ito Orange 38%
            'terminator': '#B3E6D8',   # Okabe-Ito Bluish Green 30%
            'base': '#FFFFFF',         # CUD White neutral surface (17.8:1 ink contrast)
            'neutral': '#FFFFFF',      # Alias for explicit neutral / baseline blocks
            'header': '#0072B2',       # Canonical Okabe-Ito Blue (5.19:1 vs white)
        },
        'strokes': {
            'process': '#0072B2',
            'data': '#0072B2',
            'input': '#B25287',        # Reddish Purple high-contrast edge (4.72:1)
            'decision': '#D55E00',     # Canonical Okabe-Ito Vermillion (3.87:1)
            'terminator': '#009E73',   # Canonical Okabe-Ito Bluish Green (3.42:1)
            'base': '#0072B2',
            'neutral': '#0F172A',
            'header': '#0072B2',
            'group': '#0072B2',
        },
        'shape_fills': {
            'input': '#C4E8FC',        # Sky Blue 36%
            'token_strip': '#C4E8FC',  # Sky Blue 36%
            'lifeline': '#BCE0F2',     # Blue 26%
            'operator': '#FAF082',     # Yellow (#F0E442) 62%
            'document': '#EED0E0',     # Reddish Purple 35%
            'external': '#EED0E0',     # Reddish Purple 35%
            'latent': '#EED0E0',       # Reddish Purple 35%
            'pyramid': '#B3E6D8',      # Bluish Green 30%
            'membrane': '#F7D994',     # Orange 38%
            'plot_inset': '#FFFFFF',   # Clean white backing for inset charts
            'specimen': '#FFFFFF',     # Neutral CUD White backing preserves true specimen tone
            'matrix': '#FFFFFF',       # Clean CUD White backing for populated grid/one-hot tiles
            'conv_stack': '#BCE0F2',   # Okabe-Ito Blue multi-layer Conv/Feature slab
            'compartment': '#FFFFFF',  # Clean CUD White body backing for structured UML/ERD tables
        },
        'shape_strokes': {
            'input': '#0072B2',
            'token_strip': '#0072B2',
            'lifeline': '#0072B2',
            'operator': '#D55E00',
            'document': '#B25287',
            'external': '#B25287',
            'latent': '#B25287',
            'pyramid': '#009E73',
            'membrane': '#D55E00',
            'plot_inset': '#0072B2',
            'specimen': '#0072B2',
            'matrix': '#0072B2',
            'conv_stack': '#0072B2',
            'compartment': '#0072B2',
        },
        'accents': {
            'data': '#0072B2',
            'input': '#56B4E9',
            'decision': '#E69F00',
            'terminator': '#009E73',
            'process': '#56B4E9',
            'document': '#CC79A7',
            'exclusion': '#D55E00',
            'operator': '#F0E442',
            'base': '#0072B2',
            'neutral': '#0F172A',
            'white': '#FFFFFF',
        },
    },
    'print-mono': {
        'name': 'print-mono',
        'canvas_fill': '#FFFFFF',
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
            'base': '#FFFFFF',
            'header': '#111827',
        },
        'strokes': {
            'process': '#4B5563',
            'data': '#374151',
            'input': '#374151',
            'decision': '#111827',
            'terminator': '#374151',
            'base': '#374151',
            'header': '#111827',
            'group': '#9CA3AF',
        },
        'shape_fills': {
            'plot_inset': '#FFFFFF',
            'specimen': '#FFFFFF',
            'matrix': '#FFFFFF',
            'conv_stack': '#F3F4F6',
        },
        'shape_strokes': {
            'plot_inset': '#374151',
            'specimen': '#374151',
            'matrix': '#374151',
            'conv_stack': '#374151',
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
    if isinstance(canvas, dict) and 'canvas_fill' in theme and 'fill' not in canvas:
        canvas['fill'] = theme['canvas_fill']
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
                s_fills = theme.get('shape_fills', {})
                s_strokes = theme.get('shape_strokes', {})
                if 'fill' not in node:
                    if shape in s_fills:
                        node['fill'] = s_fills[shape]
                    elif role in theme.get('fills', {}):
                        node['fill'] = theme['fills'][role]
                if 'stroke_color' not in node:
                    if shape == 'specimen' and theme_name != 'print-mono' and node.get('role') in ROLE_DEFAULT_STROKES:
                        node['stroke_color'] = ROLE_DEFAULT_STROKES[node['role']]
                    elif shape in s_strokes:
                        node['stroke_color'] = s_strokes[shape]
                    elif role in theme.get('strokes', {}):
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
