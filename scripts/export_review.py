"""Inspect the actual local files produced by the renderer."""
from __future__ import annotations

import base64
import math
import re
import xml.etree.ElementTree as ET


SVG = '{http://www.w3.org/2000/svg}'


def inspect_svg(path):
    root = ET.parse(path).getroot()
    if root.tag != SVG + 'svg' or root.find(SVG + 'title') is None or root.find(SVG + 'desc') is None:
        raise ValueError(f'{path.name} lacks SVG title or description')
    sizes = [float(root.attrib[axis].removesuffix('pt')) for axis in ('width', 'height')]
    texts = list(root.iter(SVG + 'text'))
    css = {part for item in texts for element in item.iter()
           for part in element.get('style', '').split(';')
           if part.strip().startswith(('font:', 'font-family:'))}
    return {'size_pt': sizes, 'text_elements': len(texts), 'font_styles': sorted(css),
            'raster_images': sum(1 for _ in root.iter(SVG + 'image'))}


def inspect_pdf(path):
    try:
        from pypdf import PdfReader
        from pypdf.errors import PdfReadError
    except ImportError:
        return {'status': 'unavailable', 'reason': 'Install pypdf to inspect PDF dimensions and embedded fonts.'}

    try:
        with path.open('rb') as stream:
            reader = PdfReader(stream)
            if len(reader.pages) != 1:
                raise ValueError('The figure PDF must contain one page')
            page = reader.pages[0]
            resources = page['/Resources'].get_object()
            fonts = []
            font_resources = resources['/Font'].get_object() if '/Font' in resources else {}
            for ref in font_resources.values():
                font = ref.get_object()
                descendants = font.get('/DescendantFonts')
                face = descendants[0].get_object() if descendants else font
                descriptor = face.get('/FontDescriptor')
                embedded = descriptor is not None and any(
                    key in descriptor.get_object() for key in ('/FontFile', '/FontFile2', '/FontFile3'))
                fonts.append({'name': str(font.get('/BaseFont', '')).lstrip('/'),
                              'type': str(face.get('/Subtype', '')).lstrip('/'), 'embedded': embedded})
            return {'size_pt': [float(page.mediabox.width) * page.user_unit,
                                float(page.mediabox.height) * page.user_unit],
                    'fonts': fonts, 'raster_images': len(page.images)}
    except (PdfReadError, KeyError) as error:
        raise ValueError(f'Cannot inspect exported PDF: {error}') from error


def inspect_eps(path):
    text = path.read_text(encoding='latin-1')
    bounds = re.search(r'^%%HiResBoundingBox:\s+([-\d.]+) ([-\d.]+) ([-\d.]+) ([-\d.]+)', text, re.M)
    if not bounds:
        raise ValueError(f'{path.name} lacks a high-resolution bounding box')
    left, bottom, right, top = map(float, bounds.groups())
    fonts = sorted(set(re.findall(r'/FontName /([^\s]+)\s+def', text)))
    return {'size_pt': [right - left, top - bottom], 'font_resources': fonts}


def inspect_raster(path):
    from PIL import Image

    with Image.open(path) as image:
        image.verify()
    with Image.open(path) as image:
        return {'size_px': list(image.size), 'dpi': [float(value) for value in image.info.get('dpi', ())],
                'mode': image.mode, 'compression': image.info.get('compression')}


def inspect_drawio(path):
    root = ET.parse(path).getroot()
    model = root.find('diagram/mxGraphModel')
    if root.tag != 'mxfile' or model is None:
        raise ValueError(f'{path.name} is missing an editable mxGraphModel')
    embedded = 0
    for cell in model.findall('root/mxCell'):
        for entry in cell.get('style', '').split(';'):
            if not entry.startswith('image='):
                continue
            media, _, payload = entry.partition(',')
            if media not in ('image=data:image/png', 'image=data:image/svg+xml') or not payload:
                raise ValueError(f'{path.name} contains an invalid image style in cell {cell.get("id")}')
            base64.b64decode(payload, validate=True)
            embedded += 1
    return {'size_pt': [float(model.attrib[axis]) * .75 for axis in ('pageWidth', 'pageHeight')],
            'editable_cells': len(model.findall('root/mxCell')) - 2, 'embedded_images': embedded,
            'math_typesetting': model.get('math') == '1', 'native_visual_review': 'pending'}


def check_exports(directory, filenames, size_pt, main_dpi, *, profile=None):
    """Read staged outputs, validate physical size, and describe per-format scope."""
    readers = {'.svg': inspect_svg, '.pdf': inspect_pdf, '.png': inspect_raster,
               '.tiff': inspect_raster, '.eps': inspect_eps, '.drawio': inspect_drawio}
    checks = {}
    for filename in dict.fromkeys(filenames):
        path = directory / filename
        result = readers[path.suffix](path)
        if 'size_pt' in result and any(not math.isclose(a, b, rel_tol=0, abs_tol=.01)
                                       for a, b in zip(result['size_pt'], size_pt)):
            raise ValueError(f'{filename} physical dimensions differ from the figure specification')
        if 'size_px' in result:
            dpi = (96 if filename.endswith(('-print-size.png', '-topology.png')) else
                   150 if filename.endswith('-preview.png') else main_dpi)
            if (len(result['dpi']) != 2 or any(abs(a - dpi) > .1 for a in result['dpi'])
                    or any(abs(pixels - points * dpi / 72) > 1.01
                           for pixels, points in zip(result['size_px'], size_pt))):
                raise ValueError(f'{filename} pixel dimensions or DPI differ from its export settings')
        if path.suffix == '.pdf' and any(not font['embedded'] for font in result.get('fonts', [])):
            raise ValueError(f'{filename} contains unembedded fonts')
        if profile == 'plos-one':
            fonts = result.get('font_resources', []) + [font['name'] for font in result.get('fonts', [])]
            incorrect = [font for font in fonts if not re.sub(r'^[A-Z]{6}\+', '', font).lower().startswith(
                ('arial', 'timesnewroman', 'symbol'))]
            if incorrect:
                raise ValueError(f'{filename} contains fonts outside the PLOS ONE profile: {", ".join(incorrect)}')
        checks[filename] = {'status': 'checked', **result, 'bytes': path.stat().st_size}
    return checks
