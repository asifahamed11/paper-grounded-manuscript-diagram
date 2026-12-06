import base64
from importlib.util import find_spec
import json
from math import hypot
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from urllib.parse import unquote
from xml.etree import ElementTree as ET
import zlib

from scripts import plan_diagram, render_diagram
from scripts.node_shapes import AUTOMATIC_SHAPES, NODE_SHAPES, SHAPES


ROOT = Path(__file__).resolve().parents[1]
HAS_RENDER = find_spec('matplotlib') is not None and find_spec('PIL') is not None


def template(name):
    return json.loads((ROOT / 'templates' / f'{name}.json').read_text(encoding='utf-8'))


def decode_stencil(cell):
    encoded = re.search(r'shape=stencil\(([^)]+)\);', cell.get('style'))[1]
    xml = unquote(zlib.decompress(base64.b64decode(encoded), -zlib.MAX_WBITS).decode('ascii'))
    return ET.fromstring(xml)


class ShapeReviewTests(unittest.TestCase):
    def test_commands_list_roles_without_render_packages(self):
        for script, count in [('render_diagram', len(NODE_SHAPES)), ('plan_diagram', len(AUTOMATIC_SHAPES))]:
            with self.subTest(script=script):
                result = subprocess.run(
                    [sys.executable, '-S', str(ROOT / 'scripts' / f'{script}.py'), '--list-shapes'],
                    capture_output=True, text=True, check=True, cwd=ROOT,
                )
                names = {line.partition(':')[0] for line in result.stdout.splitlines()}
                self.assertEqual(len(names), count)
                self.assertTrue(set(SHAPES).issubset(names))
                self.assertIn('process', names)

    def test_five_actual_papers_have_inventories_and_mapped_choices(self):
        spec = template('multiscale-architecture')
        report = render_diagram.provenance(spec)
        render_diagram.enforce_review(report, require_sources=True, require_paper_figures=True,
                                     require_shape_review=True)
        review = report['design_review']
        self.assertEqual(review['reported_published_papers'], 5)
        self.assertEqual(review['shape_review']['inventoried_figures'], 5)
        self.assertGreater(review['shape_review']['shape_observations'], 20)
        self.assertEqual(review['shape_review']['mapped_nodes'], 17)
        self.assertEqual(review['shape_review']['nodes_using_paper_conventions'], 15)

    def test_strict_review_requires_each_inspected_figure_inventory(self):
        spec = template('multiscale-architecture')
        row = spec['design_review']['precedents'][0]
        row.pop('shapes')
        for choice in spec['design_review']['shape_choices']:
            choice['from_shapes'] = [ref for ref in choice['from_shapes'] if ref['source'] != row['source']]
        report = render_diagram.provenance(spec)
        with self.assertRaisesRegex(ValueError, 'inventory for each reviewed figure: changeformer'):
            render_diagram.enforce_review(report, require_shape_review=True)

    def test_strict_review_requires_a_reason_for_each_actual_shape(self):
        spec = template('scientific-shapes')
        spec['design_review']['shape_choices'].pop()
        report = render_diagram.provenance(spec)
        with self.assertRaisesRegex(ValueError, 'shape choice for each method node: state'):
            render_diagram.enforce_review(report, require_shape_review=True)

    def test_shape_choices_check_the_observation_id_and_rendered_shape(self):
        spec = template('multiscale-architecture')
        choice = spec['design_review']['shape_choices'][2]
        choice['from_shapes'][0]['shape'] = 'made-up'
        with self.assertRaisesRegex(ValueError, 'unrecorded observation'):
            render_diagram.provenance(spec)
        choice['from_shapes'].pop(0)
        choice['shape'] = 'process'
        with self.assertRaisesRegex(ValueError, 'must match its rendered shape: tensor'):
            render_diagram.provenance(spec)

    def test_an_empty_inventory_requires_a_note_and_allows_a_local_choice(self):
        spec = template('multiscale-architecture')
        row = spec['design_review']['precedents'][0]
        row['shapes'] = []
        with self.assertRaisesRegex(ValueError, 'empty-inventory note'):
            render_diagram.provenance(spec)
        row['shape_inventory_note'] = 'Hypothetical source represented by annotated edges.'
        for choice in spec['design_review']['shape_choices']:
            choice['from_shapes'] = [ref for ref in choice['from_shapes'] if ref['source'] != row['source']]
        render_diagram.enforce_review(render_diagram.provenance(spec), require_shape_review=True)


@unittest.skipUnless(HAS_RENDER, 'Local rendering dependencies unavailable')
class ScientificShapeRenderTests(unittest.TestCase):
    def test_all_seven_render_as_editable_native_shapes_and_native_legend_swatches(self):
        spec = template('scientific-shapes')
        spec['canvas']['height_pt'] = 272
        spec['legend'] = {
            'box': [8, 246, 441, 18],
            'items': [
                {'shape': 'tensor', 'label': 'Feature pair', 'color': '#E8F3FB', 'stroke_color': '#0072B2',
                 'role': 'presentation'},
                {'shape': 'event', 'label': 'Review trigger', 'color': '#E5F3EF', 'stroke_color': '#009E73',
                 'role': 'presentation'},
            ],
        }
        with TemporaryDirectory() as output:
            report = render_diagram.render(spec, output, 'shapes', drawio=True, profile='ieee-double',
                                           require_sources=True, require_shape_review=True)
            self.assertTrue(report['passed_geometry_checks'], report['errors'])
            template_shapes = {'tensor', 'grid', 'operator', 'document', 'external', 'state', 'event'}
            self.assertTrue(template_shapes <= report['node_shape_counts'].keys())
            root = ET.parse(Path(output) / 'shapes.drawio').getroot()
        cells = {cell.get('id'): cell for cell in root.iter('mxCell')}
        for index, node in enumerate(spec['nodes']):
            shape = node['shape']
            if shape not in SHAPES:
                continue
            cell_id = f'node-{index}'
            stencil = decode_stencil(cells[cell_id])
            self.assertEqual(stencil.get('name'), shape)
            self.assertIsNotNone(stencil.find('background'))
            text_cell = cells[f'{cell_id}-text-0']
            self.assertEqual(text_cell.get('parent'), cell_id)
            self.assertIn('font-weight:bold', text_cell.get('value'))
        for i, shape in enumerate(('tensor', 'event')):
            self.assertEqual(decode_stencil(cells[f'legend-swatch-{i}']).get('name'), shape)
        for cell in cells.values():
            if cell.get('id', '').startswith('edge-'):
                self.assertIn('exitPerimeter=0;', cell.get('style'))
                self.assertIn(cell.get('source'), cells)
                self.assertIn(cell.get('target'), cells)

    def test_the_planner_sizes_new_shapes_in_two_lanes(self):
        method = template('scientific-shapes')
        method['nodes'] = [node for node in method['nodes'] if node['shape'] != 'group']
        method.pop('annotations')
        method['design_review']['checks'][2]['elements'].remove('nodes:review-boundary')
        method.update(direction='vertical', lanes=['comparison-lane', 'review-lane'])
        for index, node in enumerate(method['nodes']):
            node.pop('box')
            node['lane'] = method['lanes'][index // 4]
        for edge in method['edges']:
            edge.pop('points')
        spec = plan_diagram.plan(method)
        operator = next(node for node in spec['nodes'] if node['shape'] == 'operator')
        self.assertEqual(operator['box'][2], operator['box'][3])
        with TemporaryDirectory() as output:
            report = render_diagram.render(spec, output, preview_only=True,
                                           require_sources=True, require_shape_review=True)
        self.assertTrue(report['passed_geometry_checks'], report['errors'])

    def test_off_center_port_touches_the_circle_instead_of_its_box(self):
        spec = {
            'title': 'Off-center comparison input',
            'canvas': {'width_pt': 160, 'height_pt': 84},
            'nodes': [
                {'id': 'source', 'shape': 'process', 'label': 'Input', 'box': [10, 18, 50, 26]},
                {'id': 'op', 'shape': 'operator', 'label': 'Sub', 'box': [80, 24, 42, 42]},
            ],
            'edges': [{'id': 'route', 'from': 'source', 'to': 'op', 'points': [[60, 33], [80, 33]]}],
        }
        with TemporaryDirectory() as output:
            report = render_diagram.render(spec, output, preview_only=True)
        self.assertTrue(report['passed_geometry_checks'], report['errors'])
        x, y = report['resolved_ports'][0]['end']
        self.assertEqual(y, 33)
        self.assertGreater(x, 82)
        self.assertAlmostEqual(hypot(x - 101, y - 45), 21, delta=.12)

    def test_drawio_ports_meet_the_exported_input_and_decision_outlines(self):
        from matplotlib.path import Path as PlotPath

        spec = {
            'title': 'Off-center Draw.io connections',
            'canvas': {'width_pt': 290, 'height_pt': 132},
            'nodes': [
                {'id': 's1', 'label': 'Start', 'box': [10, 12, 52, 27]},
                {'id': 'input', 'shape': 'input', 'label': 'Input', 'box': [100, 19, 174, 36]},
                {'id': 's2', 'label': 'Start', 'box': [10, 75, 52, 27]},
                {'id': 'decision', 'shape': 'decision', 'label': 'If', 'box': [100, 77, 112, 44]},
            ],
            'edges': [
                {'from': 's1', 'to': 'input', 'points': [[62, 22], [100, 22]]},
                {'from': 's2', 'to': 'decision', 'points': [[62, 86], [100, 86]]},
            ],
        }
        with TemporaryDirectory() as output:
            report = render_diagram.render(spec, output, drawio=True)
            self.assertTrue(report['passed_geometry_checks'], report['errors'])
            root = ET.parse(Path(output) / 'figure-01.drawio')
        for index, label in enumerate(('input', 'decision')):
            with self.subTest(shape=label):
                edge = root.find(f'.//mxCell[@id="edge-{index}"]')
                self.assertEqual(edge.get('source'), f'node-{index * 2}')
                target = root.find(f'.//mxCell[@id="{edge.get("target")}"]')
                stencil = decode_stencil(target)
                self.assertEqual(stencil.get('name'), label)
                vertices, codes = [], []
                for part in stencil.find('background/path'):
                    if part.tag == 'quad':
                        vertices.extend((float(part.get('x' + n)), float(part.get('y' + n))) for n in ('1', '2'))
                        codes.extend((PlotPath.CURVE3, PlotPath.CURVE3))
                    elif part.tag == 'close':
                        vertices.append(vertices[0])
                        codes.append(PlotPath.CLOSEPOLY)
                    else:
                        vertices.append((float(part.get('x')), float(part.get('y'))))
                        codes.append(PlotPath.MOVETO if part.tag == 'move' else PlotPath.LINETO)
                outline = PlotPath(vertices, codes)
                style = dict(item.split('=', 1) for item in edge.get('style').split(';') if '=' in item)
                x = float(style['entryX']) * float(stencil.get('w'))
                y = float(style['entryY']) * float(stencil.get('h'))
                self.assertFalse(outline.contains_point((x - .1, y)))
                self.assertTrue(outline.contains_point((x + .1, y)))

    def test_horizontal_planner_keeps_the_operator_compact(self):
        spec = plan_diagram.plan({
            'title': 'Horizontal merge',
            'direction': 'horizontal',
            'canvas': {'width_pt': 360},
            'nodes': [
                {'id': 'input', 'shape': 'grid', 'label': 'Pair'},
                {'id': 'op', 'shape': 'operator', 'label': '+'},
                {'id': 'output', 'shape': 'tensor', 'label': 'Merged'},
            ],
            'edges': [{'from': 'input', 'to': 'op'}, {'from': 'op', 'to': 'output'}],
        })
        first, operator, last = spec['nodes']
        self.assertLess(operator['box'][2], first['box'][2])
        self.assertEqual(operator['box'][2], operator['box'][3])
        self.assertLess(first['box'][0], operator['box'][0])
        self.assertLess(operator['box'][0], last['box'][0])
        with TemporaryDirectory() as output:
            report = render_diagram.render(spec, output, preview_only=True)
        self.assertTrue(report['passed_geometry_checks'], report['errors'])

    def test_architecture_shapes_render_with_drawio_stencils(self):
        arch_shapes = ('cuboid', 'pyramid', 'token_strip', 'layer')
        spec = {
            'title': 'Architecture Primitive Shapes',
            'canvas': {'width_pt': 460, 'height_pt': 140},
            'nodes': [
                {'id': 'tokens', 'shape': 'token_strip', 'label': 'Patch Tokens', 'box': [12, 26, 98, 44]},
                {'id': 'block', 'shape': 'layer', 'label': 'Transformer Block', 'box': [132, 32, 92, 34]},
                {'id': 'enc', 'shape': 'pyramid', 'label': 'Downsample', 'box': [246, 24, 92, 48]},
                {'id': 'vol', 'shape': 'cuboid', 'label': '3D Volume', 'box': [360, 22, 88, 52]},
            ],
            'edges': [
                {'id': 'tok-to-block', 'from': 'tokens', 'to': 'block', 'points': [[110, 48], [132, 48]]},
                {'id': 'block-to-enc', 'from': 'block', 'to': 'enc', 'points': [[224, 48], [246, 48]]},
                {'id': 'enc-to-vol', 'from': 'enc', 'to': 'vol', 'points': [[338, 48], [360, 48]]},
            ],
            'legend': {
                'box': [12, 96, 436, 24],
                'items': [
                    {'shape': 'cuboid', 'label': '3D tensor volume', 'color': '#EAF4FA', 'stroke_color': '#0072B2'},
                    {'shape': 'token_strip', 'label': 'Token sequence', 'color': '#EAF4FA', 'stroke_color': '#0072B2'},
                ],
            },
        }
        with TemporaryDirectory() as output:
            report = render_diagram.render(spec, output, 'arch', drawio=True, profile='ieee-double')
            self.assertTrue(report['passed_geometry_checks'], report['errors'])
            for shape in arch_shapes:
                self.assertEqual(report['node_shape_counts'][shape], 1)
            root = ET.parse(Path(output) / 'arch.drawio').getroot()
        cells = {cell.get('id'): cell for cell in root.iter('mxCell')}
        for index, shape in enumerate(('token_strip', 'layer', 'pyramid', 'cuboid')):
            stencil = decode_stencil(cells[f'node-{index}'])
            self.assertEqual(stencil.get('name'), shape)
            self.assertIsNotNone(stencil.find('background'))
        for i, shape in enumerate(('cuboid', 'token_strip')):
            self.assertEqual(decode_stencil(cells[f'legend-swatch-{i}']).get('name'), shape)
        # Sloped pyramid left/right walls (~10% taper) resolve inside the rectangular bounds.
        block_enc = next(p for p in report['resolved_ports'] if p['id'] == 'block-to-enc')
        enc_vol = next(p for p in report['resolved_ports'] if p['id'] == 'enc-to-vol')
        self.assertGreater(block_enc['end'][0], 249.0)
        self.assertLess(enc_vol['start'][0], 335.0)
        self.assertGreater(enc_vol['start'][0], 331.0)


if __name__ == '__main__':
    unittest.main()
