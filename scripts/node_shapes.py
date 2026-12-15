"""Shared scientific node geometry for the renderer, planner and Draw.io exporter."""
from __future__ import annotations

from base64 import b64encode
from functools import lru_cache
from urllib.parse import quote
from xml.etree import ElementTree as ET
import zlib


# Body parts and strokes use fractions of the node box. The separate text
# rectangle leaves space for schematic features without constraining label size.
SHAPES = {
    'tensor': {
        'meaning': 'Feature tensor, image stack or feature pyramid level',
        'palette': 'data',
        'body': (('rect', (.16, 0, .84, .78)), ('rect', (.08, .11, .84, .78)),
                 ('rect', (0, .22, .84, .78))),
        'lines': (),
        'text': (0, .22, .84, .78),
    },
    'grid': {
        'meaning': 'Token or patch grid, matrix, or schematic spatial mask',
        'palette': 'data',
        'body': (('rect', (0, 0, 1, 1)),),
        'lines': (
            ((.05, .23), (.29, .23), (.29, .77), (.05, .77), (.05, .23)),
            ((.13, .23), (.13, .77)), ((.21, .23), (.21, .77)),
            ((.05, .41), (.29, .41)), ((.05, .59), (.29, .59)),
        ),
        'text': (.32, 0, .68, 1),
    },
    'operator': {
        'meaning': 'Explicit merge, sum, subtraction or comparison operation',
        'palette': 'process',
        'body': (('ellipse', (0, 0, 1, 1)),),
        'lines': (),
        'text': (.15, .15, .70, .70),
    },
    'document': {
        'meaning': 'Protocol, annotation sheet, manifest or other named document',
        'palette': 'input',
        'body': (('polygon', ((0, 0), (.82, 0), (1, .23), (1, 1), (0, 1))),),
        'lines': (((.82, 0), (.82, .23), (1, .23)),),
        'text': (0, .23, 1, .77),
    },
    'external': {
        'meaning': 'Actor, service or source outside the system boundary',
        'palette': 'input',
        'body': (('polygon', ((.13, 0), (.87, 0), (1, .5), (.87, 1), (.13, 1), (0, .5))),),
        'lines': (),
        'text': (.13, 0, .74, 1),
    },
    'state': {
        'meaning': 'Observed condition, conceptual construct or named state',
        'palette': 'process',
        'body': (('ellipse', (0, 0, 1, 1)),),
        'lines': (),
        'text': (.15, .15, .70, .70),
    },
    'event': {
        'meaning': 'Dated milestone or discrete trigger on a timeline or flow',
        'palette': 'terminator',
        'body': (('polygon', ((0, 0), (1, 0), (1, .76), (.62, .76),
                              (.5, 1), (.38, .76), (0, .76))),),
        'lines': (),
        'text': (0, 0, 1, .76),
    },
    'cuboid': {
        'meaning': '3D feature volume or multi-channel tensor slab',
        'palette': 'data',
        'body': (('polygon', ((0, .18), (.14, 0), (1, 0), (1, .82), (.86, 1), (0, 1))),),
        'lines': (((0, .18), (.86, .18), (.86, 1)), ((.86, .18), (1, 0))),
        'text': (0, .18, .86, .82),
    },
    'pyramid': {
        'meaning': 'Tapered scale-changing encoder, decoder, or projection block',
        'palette': 'process',
        'body': (('polygon', ((.10, 0), (.90, 0), (1, 1), (0, 1))),),
        'lines': (),
        'text': (.10, 0, .80, 1),
    },
    'conv_stack': {
        'meaning': 'Layered 2.5D convolutional or multi-slice neural feature block',
        'palette': 'data',
        'body': (('rect', (.16, 0, .84, .78)), ('rect', (.08, .11, .84, .78)),
                 ('rect', (0, .22, .84, .78))),
        'lines': (),
        'text': (0, .22, .84, .78),
    },
    'matrix': {
        'meaning': 'Populated sequence, one-hot, or weight matrix with colored grid cells and labels',
        'palette': 'data',
        'body': (('rect', (0, 0, 1, 1)),),
        'lines': (),
        'text': (0, 0, 1, .26),
    },
    'token_strip': {
        'meaning': 'Token sequence, patch array, or 1D embedding vector',
        'palette': 'data',
        'body': (('rect', (0, 0, 1, 1)),),
        'lines': (
            ((0, .24), (1, .24)),
            ((1/6, 0), (1/6, .24)), ((2/6, 0), (2/6, .24)),
            ((3/6, 0), (3/6, .24)), ((4/6, 0), (4/6, .24)), ((5/6, 0), (5/6, .24)),
        ),
        'text': (0, .24, 1, .76),
    },
    'layer': {
        'meaning': 'Compact sharp-cornered neural or architectural module bar',
        'palette': 'process',
        'body': (('rect', (0, 0, 1, 1)),),
        'lines': (),
        'text': (0, 0, 1, 1),
    },
    'latent': {
        'meaning': 'Unobserved latent construct, error term, or overlapping Venn circle',
        'palette': 'input',
        'body': (('ellipse', (0, 0, 1, 1)),),
        'lines': (),
        'text': (.12, .12, .76, .76),
    },
    'compartment': {
        'meaning': 'Structured multi-section UML class, SysML block, or database entity table',
        'palette': 'process',
        'body': (('rect', (0, 0, 1, 1)),),
        'lines': (((0, .26), (1, .26)),),
        'text': (0, .26, 1, .74),
    },
    'lifeline': {
        'meaning': 'Sequence diagram participant header paired with a dashed lifeline trunk',
        'palette': 'data',
        'body': (('rect', (0, 0, 1, 1)),),
        'lines': (),
        'text': (0, 0, 1, 1),
    },
    'activation': {
        'meaning': 'Sequence diagram execution activation bar on a participant lifeline',
        'palette': 'process',
        'body': (('rect', (0, 0, 1, 1)),),
        'lines': (),
        'text': (0, 0, 1, 1),
    },
    'timeline_bar': {
        'meaning': 'Schedule duration bar or study phase span on a time axis',
        'palette': 'data',
        'body': (('rect', (0, 0, 1, 1)),),
        'lines': (),
        'text': (0, 0, 1, 1),
    },
    'membrane': {
        'meaning': 'Biological lipid bilayer or barrier strip in signaling pathways',
        'palette': 'decision',
        'body': (('rect', (0, 0, 1, 1)),),
        'lines': (((0, .18), (1, .18)), ((0, .82), (1, .82))),
        'text': (0, .18, 1, .64),
    },
    'plot_inset': {
        'meaning': 'Embedded vector signal track, calibration curve, heatmap, or scalar ramp card',
        'palette': 'process',
        'body': (('rect', (0, 0, 1, 1)),),
        'lines': (),
        'text': (0, 0, 1, .24),
    },
    'specimen': {
        'meaning': 'Framed real dataset sample, intermediate feature/CAM map, or output prediction image',
        'palette': 'base',
        'body': (('rect', (0, 0, 1, 1)),),
        'lines': (),
        'text': (0, 0, 1, .22),
    },
}

STANDARD_SHAPES = {
    'process': 'Ordinary step or component',
    'data': 'Dataset, store or archive',
    'input': 'Data input or output',
    'decision': 'Condition with alternate routes',
    'terminator': 'Start, end or final output',
    'header': 'Section title',
    'group': 'Container for related elements',
}
NODE_SHAPES = (*STANDARD_SHAPES, *SHAPES)
AUTOMATIC_SHAPES = tuple(shape for shape in NODE_SHAPES if shape not in ('header', 'group'))


def shape_swatch_size(shape):
    return (12.0, 12.0) if shape in ('operator', 'latent') else (18.0, 12.0)


def palette_role(shape):
    return SHAPES[shape]['palette'] if shape in SHAPES else shape


def pyramid_geometry(orientation='up', taper=0.12):
    """Return normalized body vertices and inscribed text box for a tapered funnel."""
    t = max(0.02, min(0.38, float(taper)))
    geoms = {
        'up': (
            ((t, 0.0), (1.0 - t, 0.0), (1.0, 1.0), (0.0, 1.0)),
            (t, 0.0, 1.0 - 2.0 * t, 1.0),
        ),
        'down': (
            ((0.0, 0.0), (1.0, 0.0), (1.0 - t, 1.0), (t, 1.0)),
            (t, 0.0, 1.0 - 2.0 * t, 1.0),
        ),
        'right': (
            ((0.0, 0.0), (1.0, t), (1.0, 1.0 - t), (0.0, 1.0)),
            (0.0, t, 1.0, 1.0 - 2.0 * t),
        ),
        'left': (
            ((0.0, t), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0 - t)),
            (0.0, t, 1.0, 1.0 - 2.0 * t),
        ),
    }
    if orientation not in geoms:
        raise ValueError(f"Unknown pyramid orientation '{orientation}'; use up, down, left or right")
    return geoms[orientation]


def text_fractions(shape, node=None):
    if shape == 'pyramid' and isinstance(node, dict) and ('orientation' in node or 'taper' in node):
        _, rect = pyramid_geometry(node.get('orientation', 'up'), node.get('taper', 0.12))
        return rect
    return SHAPES[shape]['text'] if shape in SHAPES else (0, 0, 1, 1)


def transform_box(bounds, fractions):
    x, y, width, height = bounds
    left, top, w, h = fractions
    return x + left * width, y + top * height, w * width, h * height


def text_box(shape, bounds, node=None):
    return transform_box(bounds, text_fractions(shape, node=node))


def list_shapes():
    return {**STANDARD_SHAPES, **{name: shape['meaning'] for name, shape in SHAPES.items()}}


def compartment_sections(node):
    """Return normalized horizontal compartments from sections or detail (splitting '---' dividers)."""
    raw = node.get('sections')
    if isinstance(raw, list) and raw:
        parts = []
        for item in raw:
            for sub in str(item).split('\n---\n'):
                cleaned = sub.strip()
                if cleaned:
                    parts.append(cleaned)
        return parts
    detail = node.get('detail')
    if isinstance(detail, str) and '\n---\n' in detail:
        return [part.strip() for part in detail.split('\n---\n') if part.strip()]
    return []


def _path(parent, points, close=False):
    path = ET.SubElement(parent, 'path')
    for index, (x, y) in enumerate(points):
        ET.SubElement(path, 'move' if index == 0 else 'line', x=f'{x*100:g}', y=f'{y*100:g}')
    if close:
        ET.SubElement(path, 'close')


def _stencil_body(parent, part, *, rounded_rects=False):
    kind, points = part
    if kind == 'polygon':
        _path(parent, points, close=True)
    elif kind == 'rect' and rounded_rects:
        attrs = {key: f'{value*100:g}' for key, value in zip('xywh', points)}
        attrs['arcsize'] = '10'
        ET.SubElement(parent, 'roundrect', **attrs)
    else:
        ET.SubElement(parent, kind, **{key: f'{value*100:g}' for key, value in zip('xywh', points)})


@lru_cache(maxsize=64)
def drawio_stencil(shape, *, orientation='up', taper=0.12):
    """Encode an inline diagrams.net stencil with its standard file encoding."""
    design = SHAPES[shape]
    if shape == 'pyramid' and (orientation != 'up' or abs(float(taper) - 0.10) > 1e-6):
        pts, _ = pyramid_geometry(orientation, taper)
        body = (('polygon', pts),)
    else:
        body = design['body']
    is_conv_stack = shape == 'conv_stack'
    root = ET.Element('shape', name=shape, w='100', h='100', aspect='variable', strokewidth='inherit')
    background = ET.SubElement(root, 'background')
    _stencil_body(background, body[0], rounded_rects=is_conv_stack)
    foreground = ET.SubElement(root, 'foreground')
    ET.SubElement(foreground, 'fillstroke')
    for part in body[1:]:
        _stencil_body(foreground, part, rounded_rects=is_conv_stack)
        ET.SubElement(foreground, 'fillstroke')
    for points in design['lines']:
        _path(foreground, points)
        ET.SubElement(foreground, 'stroke')
    return _encode_stencil(root)


def drawio_outline_stencil(shape, bounds, commands):
    """Preserve a measured node contour and its connection points in Draw.io."""
    x, y, width, height = bounds
    root = ET.Element('shape', name=shape, w=f'{width:g}', h=f'{height:g}',
                      aspect='variable', strokewidth='inherit')
    outline = ET.SubElement(ET.SubElement(root, 'background'), 'path')
    parts = iter(commands)
    for verb, (px, py) in parts:
        if verb == 'Q':
            _, (end_x, end_y) = next(parts)
            ET.SubElement(outline, 'quad', x1=f'{px-x:.8g}', y1=f'{py-y:.8g}',
                          x2=f'{end_x-x:.8g}', y2=f'{end_y-y:.8g}')
        elif verb == 'Z':
            ET.SubElement(outline, 'close')
        else:
            ET.SubElement(outline, 'move' if verb == 'M' else 'line',
                          x=f'{px-x:.8g}', y=f'{py-y:.8g}')
    ET.SubElement(ET.SubElement(root, 'foreground'), 'fillstroke')
    return _encode_stencil(root)


def _encode_stencil(root):
    data = quote(ET.tostring(root, encoding='unicode'), safe="!~*'()-_.").encode('ascii')
    compressor = zlib.compressobj(wbits=-zlib.MAX_WBITS)
    encoded = b64encode(compressor.compress(data) + compressor.flush()).decode('ascii')
    return f'shape=stencil({encoded});'
