"""Comprehensive test suite for visual engine styling, themes, and vector icons."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

from scripts import render_diagram as renderer
from scripts import themes
from scripts import vector_icons

ROOT = Path(__file__).resolve().parents[1]

try:
    import matplotlib
    HAS_MPL = True
except ImportError:
    HAS_MPL = False


def minimal_spec():
    return {
        'title': 'Test Schematic',
        'canvas': {'width_pt': 300, 'height_pt': 200, 'font_pt': 9, 'min_font_pt': 8.0},
        'nodes': [
            {'id': 'a', 'label': 'Start Process', 'box': [20, 30, 100, 40]},
            {'id': 'b', 'label': 'End Outcome', 'box': [180, 30, 100, 40]},
        ],
        'edges': [
            {'id': 'e1', 'from': 'a', 'to': 'b', 'points': [[120, 50], [180, 50]]}
        ]
    }


class VisualEngineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def draw(self, spec, **kwargs):
        return renderer.render(spec, self.out, stem='test-fig', dpi=150, **kwargs)

    # 1. Themes
    def test_themes_definitions_and_application(self):
        expected = {'nature-editorial', 'tol-muted', 'okabe-ito', 'print-mono'}
        self.assertEqual(set(themes.THEMES.keys()), expected)
        for theme_name in sorted(expected):
            theme = themes.THEMES[theme_name]
            self.assertFalse(theme['shadow'], f"{theme_name} must default to flat (shadow: False)")
            # Verify WCAG >= 4.5:1 contrast across role fills and header
            text_c = renderer.color(theme['text_color'])
            detail_c = renderer.color(theme['detail_color'])
            header_tc = renderer.color(theme['header_text_color'])
            for role, hex_fill in {**theme['fills'], **theme.get('shape_fills', {})}.items():
                bg_c = renderer.color(hex_fill)
                if role == 'header':
                    ratio = renderer.contrast(header_tc, bg_c)
                    self.assertGreaterEqual(ratio, 4.5, f"{theme_name} header contrast {ratio:.2f} < 4.5")
                else:
                    ratio_t = renderer.contrast(text_c, bg_c)
                    ratio_d = renderer.contrast(detail_c, bg_c)
                    self.assertGreaterEqual(ratio_t, 4.5, f"{theme_name} {role} text contrast {ratio_t:.2f} < 4.5")
                    self.assertGreaterEqual(ratio_d, 4.5, f"{theme_name} {role} detail contrast {ratio_d:.2f} < 4.5")

            spec = minimal_spec()
            spec['style'] = {'theme': theme_name}
            resolved = themes.apply_theme(spec)
            # Original untouched
            self.assertNotIn('connector_color', spec['style'])
            # Resolved populated
            self.assertIn('connector_color', resolved['style'])
            self.assertIn('fill', resolved['nodes'][0])
            self.assertIn('stroke_color', resolved['nodes'][0])

    def test_theme_preserves_explicit_user_overrides(self):
        spec = minimal_spec()
        spec['style'] = {'theme': 'okabe-ito', 'connector_color': '#FF0000'}
        spec['nodes'][0]['fill'] = '#123456'
        spec['nodes'][0]['stroke_color'] = '#654321'
        resolved = themes.apply_theme(spec)
        self.assertEqual(resolved['style']['connector_color'], '#FF0000')
        self.assertEqual(resolved['nodes'][0]['fill'], '#123456')
        self.assertEqual(resolved['nodes'][0]['stroke_color'], '#654321')

    def test_unknown_theme_rejected(self):
        spec = minimal_spec()
        spec['style'] = {'theme': 'non-existent-theme'}
        with self.assertRaises(ValueError):
            renderer.validate_spec(spec)

    @unittest.skipUnless(HAS_MPL, 'Optional Matplotlib is not installed')
    def test_theme_recorded_in_report(self):
        spec = minimal_spec()
        spec['style'] = {'theme': 'okabe-ito'}
        report = self.draw(spec)
        self.assertTrue(report['passed_geometry_checks'])
        self.assertEqual(report['style']['theme'], 'okabe-ito')
        self.assertFalse(report['style']['shadow'])

        # Explicit shadow=True
        spec_shadow = minimal_spec()
        spec_shadow['style'] = {'theme': 'print-mono', 'shadow': True}
        report_shadow = self.draw(spec_shadow)
        self.assertTrue(report_shadow['style']['shadow'])

    # 2. Font Auto
    @unittest.skipUnless(HAS_MPL, 'Optional Matplotlib is not installed')
    def test_font_family_auto_resolves_and_renders(self):
        name, path = themes.resolve_font('auto')
        self.assertIsInstance(name, str)
        self.assertTrue(Path(path).exists())

        spec = minimal_spec()
        spec['canvas']['font_family'] = 'auto'
        report = self.draw(spec)
        self.assertTrue(report['passed_geometry_checks'])
        self.assertEqual(report['font_requested'], 'auto')
        self.assertEqual(report['font_used'], name)

    # 3. Vector Card Elevation (Shadow)
    @unittest.skipUnless(HAS_MPL, 'Optional Matplotlib is not installed')
    def test_card_shadow_elevation(self):
        spec = minimal_spec()
        spec['style'] = {'shadow': True}
        spec['nodes'][0]['shadow'] = True
        report = self.draw(spec, eps=True)
        self.assertTrue(report['passed_geometry_checks'])
        self.assertIn('test-fig.eps', report['exports'])

    # 4. Accent Stripes
    @unittest.skipUnless(HAS_MPL, 'Optional Matplotlib is not installed')
    def test_accent_stripe_padding_and_validation(self):
        spec = minimal_spec()
        spec['nodes'][0]['accent'] = 'left'
        spec['nodes'][0]['accent_color'] = '#0072B2'
        spec['nodes'][1]['accent'] = 'top'
        report = self.draw(spec)
        self.assertTrue(report['passed_geometry_checks'])

        # Bad accent direction
        bad_spec = minimal_spec()
        bad_spec['nodes'][0]['accent'] = 'bottom'
        with self.assertRaises(ValueError):
            renderer.validate_spec(bad_spec)

        # Accent on group shape rejected
        bad_grp = minimal_spec()
        bad_grp['nodes'][0]['shape'] = 'group'
        bad_grp['nodes'][0]['accent'] = 'left'
        with self.assertRaises(ValueError):
            renderer.validate_spec(bad_grp)

    # 5. Group Containers
    @unittest.skipUnless(HAS_MPL, 'Optional Matplotlib is not installed')
    def test_group_container_fill_and_border_style(self):
        spec = minimal_spec()
        spec['nodes'][0]['box'] = [20, 45, 100, 40]
        spec['nodes'][1]['box'] = [180, 45, 100, 40]
        spec['edges'][0]['points'] = [[120, 65], [180, 65]]
        spec['nodes'].append({
            'id': 'grp', 'shape': 'group', 'box': [10, 5, 280, 95],
            'label': 'Group Container', 'container_fill': '#F0F4F8',
            'border_style': 'dashed'
        })
        report = self.draw(spec)
        self.assertTrue(report['passed_geometry_checks'])

        # Non-group container_fill rejected
        bad_spec = minimal_spec()
        bad_spec['nodes'][0]['container_fill'] = '#F0F4F8'
        with self.assertRaises(ValueError):
            renderer.validate_spec(bad_spec)

    # 6. Badges
    @unittest.skipUnless(HAS_MPL, 'Optional Matplotlib is not installed')
    def test_badge_rendering_and_contrast_checks(self):
        spec = minimal_spec()
        spec['nodes'][0]['badge'] = 'INPUT'
        spec['nodes'][0]['badge_fill'] = '#1B2A38'
        spec['nodes'][0]['badge_text_color'] = '#FFFFFF'
        report = self.draw(spec)
        self.assertTrue(report['passed_geometry_checks'])
        badge_text = next((t for t in report['text'] if t['id'] == 'a:badge'), None)
        self.assertIsNotNone(badge_text)
        self.assertEqual(badge_text['text'], 'INPUT')
        self.assertGreaterEqual(badge_text['contrast'], 4.5)

        # Low contrast badge rejected
        bad_spec = minimal_spec()
        bad_spec['nodes'][0]['badge'] = 'FAIL'
        bad_spec['nodes'][0]['badge_fill'] = '#EEEEEE'
        bad_spec['nodes'][0]['badge_text_color'] = '#FFFFFF'
        bad_report = self.draw(bad_spec)
        self.assertFalse(bad_report['passed_geometry_checks'])
        self.assertTrue(any('Badge a:badge contrast' in e for e in bad_report['errors']))

    # 7. Arrow Scale & Crossing Jump
    @unittest.skipUnless(HAS_MPL, 'Optional Matplotlib is not installed')
    def test_arrow_scale_and_crossing_jump(self):
        spec = {
            'title': 'Crossing Test',
            'canvas': {'width_pt': 300, 'height_pt': 240},
            'style': {'arrow_scale': 7.5, 'crossing_jump': True},
            'nodes': [
                {'id': 'a', 'label': 'A', 'box': [20, 100, 60, 30]},
                {'id': 'b', 'label': 'B', 'box': [200, 100, 60, 30]},
                {'id': 'c', 'label': 'C', 'box': [110, 20, 60, 30]},
                {'id': 'd', 'label': 'D', 'box': [110, 180, 60, 30]},
            ],
            'edges': [
                {'id': 'ab', 'from': 'a', 'to': 'b', 'points': [[80, 115], [200, 115]]},
                {'id': 'cd', 'from': 'c', 'to': 'd', 'points': [[140, 50], [140, 180]]},
            ],
            'allowed_crossings': [
                {'edges': ['ab', 'cd'], 'reason': 'Independent orthogonal paths'}
            ]
        }
        report = self.draw(spec)
        self.assertTrue(report['passed_geometry_checks'])
        self.assertEqual(report['style']['arrow_scale'], 7.5)

    # 8. Legend
    @unittest.skipUnless(HAS_MPL, 'Optional Matplotlib is not installed')
    def test_legend_rendering_and_collision(self):
        spec = minimal_spec()
        spec['legend'] = {
            'box': [20, 140, 260, 24],
            'items': [
                {'label': 'Category A', 'color': '#0072B2'},
                {'label': 'Category B', 'color': '#D55E00'}
            ]
        }
        report = self.draw(spec)
        self.assertTrue(report['passed_geometry_checks'])
        leg_items = [t for t in report['text'] if t['id'].startswith('legend:item-')]
        self.assertEqual(len(leg_items), 2)

        # Legend overlapping node triggers error
        bad_spec = minimal_spec()
        bad_spec['legend'] = {
            'box': [20, 30, 150, 40], # overlaps node a
            'items': [{'label': 'Item', 'color': '#0072B2'}]
        }
        bad_report = self.draw(bad_spec)
        self.assertFalse(bad_report['passed_geometry_checks'])
        self.assertTrue(any('Legend overlaps node a' in e for e in bad_report['errors']))

    # 9. Vector Icons
    def test_vector_icons_complete_library(self):
        icons_list = vector_icons.list_icons()
        self.assertGreaterEqual(len(icons_list), 61)
        for expected in ('cell_membrane', 'receptor', 'antibody', 'benzene', 'resistor', 'opamp', 'clock_timer', 'flame'):
            self.assertIn(expected, icons_list)
        for name in icons_list:
            svg = vector_icons.as_svg(name)
            uri = vector_icons.as_data_uri(name)
            self.assertTrue(svg.startswith('<svg'))
            self.assertTrue(uri.startswith('data:image/svg+xml;base64,'))

    @unittest.skipUnless(HAS_MPL, 'Optional Matplotlib is not installed')
    def test_vector_icon_rendering_does_not_flag_raster(self):
        spec = minimal_spec()
        spec['icons'] = [
            {'id': 'vicon', 'vector_icon': 'database', 'node': 'a', 'placement': 'title', 'size_pt': [12, 12], 'alt': 'Database'}
        ]
        report = self.draw(spec)
        self.assertTrue(report['passed_geometry_checks'])
        self.assertEqual(report['icons'][0]['format'], 'vector')
        self.assertFalse(report.get('raster_icons_in_vector_exports', False))

    # 10. Draw.io Parity
    @unittest.skipUnless(HAS_MPL, 'Optional Matplotlib is not installed')
    def test_drawio_parity_with_container_fill_shadow_and_icons(self):
        spec = minimal_spec()
        spec['nodes'][0]['box'] = [20, 45, 100, 40]
        spec['nodes'][1]['box'] = [180, 45, 100, 40]
        spec['edges'][0]['points'] = [[120, 65], [180, 65]]
        spec['style'] = {'shadow': True}
        spec['nodes'].append({
            'id': 'grp', 'shape': 'group', 'box': [10, 5, 280, 95],
            'label': 'Group Container', 'container_fill': '#F0F4F8'
        })
        spec['icons'] = [
            {'id': 'vicon', 'vector_icon': 'cpu', 'node': 'a', 'placement': 'title', 'size_pt': [12, 12], 'alt': 'CPU'}
        ]
        spec['legend'] = {
            'box': [20, 150, 260, 24],
            'items': [{'label': 'Proc', 'color': '#0072B2'}]
        }
        report = self.draw(spec, drawio=True)
        self.assertTrue(report['passed_geometry_checks'])
        drawio_file = self.out / 'test-fig.drawio'
        self.assertTrue(drawio_file.exists())
        content = drawio_file.read_text(encoding='utf-8')
        self.assertIn('shadow=1;', content)
        self.assertIn('fillColor=#F0F4F8', content)
        self.assertIn('data:image/svg+xml,', content)
        self.assertIn('legend-frame', content)

    # 11. Showcase Templates Pass Geometry Checks
    @unittest.skipUnless(HAS_MPL, 'Optional Matplotlib is not installed')
    def test_bundled_showcase_templates(self):
        for tpl_name in ['medsam-architecture.json', 'ml-architecture.json', 'multi-panel-method.json', 'transformer-architecture.json', 'skill-pipeline.json']:
            with self.subTest(template=tpl_name):
                path = ROOT / 'templates' / tpl_name
                spec = json.loads(path.read_text(encoding='utf-8'))
                report = self.draw(spec, asset_dir=path.parent, drawio=True, eps=True)
                self.assertTrue(report['passed_geometry_checks'], report['errors'])

    @unittest.skipUnless(HAS_MPL, 'Optional Matplotlib is not installed')
    def test_rounded_token_strip_and_wide_document_shapes(self):
        spec = {
            'title': 'Rounded Scientific Primitives',
            'canvas': {'width_pt': 360, 'height_pt': 140},
            'style': {'theme': 'nature-editorial', 'corner_radius_pt': 5.0},
            'nodes': [
                {'id': 'tok', 'shape': 'token_strip', 'label': 'Token Sequence', 'box': [20, 30, 130, 62]},
                {'id': 'doc', 'shape': 'document', 'label': 'Protocol Summary', 'box': [180, 42, 160, 40]},
            ],
            'edges': [
                {'id': 'e-tok-doc', 'from': 'tok', 'to': 'doc', 'points': [[150, 62], [180, 62]]},
            ],
        }
        report = self.draw(spec, drawio=True)
        self.assertTrue(report['passed_geometry_checks'], report['errors'])
        svg_text = (self.out / 'test-fig.svg').read_text(encoding='utf-8')
        # FancyBboxPatch and rounded_polygon emit curve commands rather than sharp box rects
        self.assertIn('<path', svg_text)

    @unittest.skipUnless(HAS_MPL, 'Optional Matplotlib is not installed')
    def test_top_center_icon_on_token_strip_respects_header_band(self):
        spec = {
            'title': 'Top Icon on Token Strip',
            'canvas': {'width_pt': 220, 'height_pt': 140},
            'nodes': [
                {'id': 'tok', 'shape': 'token_strip', 'label': 'Seq Input', 'detail': '10 kb window',
                 'box': [40, 20, 140, 92], 'icon_space_pt': 26},
            ],
            'icons': [
                {'id': 'ico', 'vector_icon': 'database', 'node': 'tok', 'placement': 'top',
                 'box': [100, 45, 20, 20], 'alt': 'DB'},
            ],
            'edges': [],
        }
        report = self.draw(spec, drawio=True)
        self.assertTrue(report['passed_geometry_checks'], report['errors'])
        ico_bounds = report['icons'][0]['bounds_pt']
        # text_box top starts at y = 20 + 0.24*92 = 42.08; icon sits cleanly below divider band
        self.assertGreaterEqual(ico_bounds[1], 42.0)

    @unittest.skipUnless(HAS_MPL, 'Optional Matplotlib is not installed')
    def test_top_measured_size_pt_centers_icon_title_stack_without_ceiling_crowding(self):
        spec = {
            'title': 'Balanced Measured Top Stack',
            'canvas': {'width_pt': 220, 'height_pt': 140},
            'nodes': [
                {'id': 'card', 'shape': 'layer', 'label': 'Base Methy',
                 'detail': 'Focal alpha=8, beta=32', 'box': [40, 20, 140, 88], 'padding_pt': 4},
            ],
            'icons': [
                {'id': 'ico', 'vector_icon': 'dna', 'node': 'card', 'placement': 'top',
                 'size_pt': [20, 20], 'gap_pt': 4, 'alt': 'DNA helix'},
            ],
            'edges': [],
        }
        report = self.draw(spec, drawio=True)
        self.assertTrue(report['passed_geometry_checks'], report['errors'])
        ico_bounds = report['icons'][0]['bounds_pt']
        title_bounds = next(t['bounds_pt'] for t in report['text'] if t['id'] == 'card:title')
        detail_bounds = next(t['bounds_pt'] for t in report['text'] if t['id'] == 'card:detail')
        # Icon should sit well below the top border, balanced with bottom padding, and gap_pt=4 above title
        top_margin = ico_bounds[1] - 20.0
        bottom_margin = 108.0 - detail_bounds[3]
        self.assertGreater(top_margin, 12.0)
        self.assertAlmostEqual(top_margin, bottom_margin, delta=1.5)
        self.assertAlmostEqual(title_bounds[1] - ico_bounds[3], 4.0, delta=0.8)

    def test_okabe_ito_palette_includes_white_and_parallel_study_headers_centered(self):
        self.assertEqual(themes.OKABE_ITO_PALETTE['white'], '#FFFFFF')
        self.assertEqual(len(themes.OKABE_ITO_PALETTE), 9)
        okabe = themes.THEMES['okabe-ito']
        self.assertEqual(okabe['canvas_fill'], '#FFFFFF')
        self.assertEqual(okabe['fills']['base'], '#FFFFFF')
        self.assertEqual(okabe['shape_fills']['specimen'], '#FFFFFF')

        parallel_spec = json.loads((ROOT / 'templates' / 'parallel-study.json').read_text(encoding='utf-8'))
        nodes_by_id = {n['id']: n for n in parallel_spec['nodes']}
        self.assertEqual(nodes_by_id['lane-a'].get('align'), 'center')
        self.assertEqual(nodes_by_id['lane-b'].get('align'), 'center')
        self.assertEqual(nodes_by_id['reference'].get('fill'), '#FFFFFF')

    @unittest.skipUnless(HAS_MPL, 'Optional Matplotlib is not installed')
    def test_directional_pyramids_conv_stack_matrix_footer_open_group_and_offset_edges(self):
        spec = {
            'title': 'ImageGen-Grade Vector Architecture Primitives',
            'canvas': {'width_pt': 515, 'height_pt': 210, 'font_pt': 8.5, 'min_font_pt': 7.5, 'math': True},
            'style': {'theme': 'okabe-ito'},
            'nodes': [
                {'id': 'panel_a', 'shape': 'group', 'box': [6, 6, 360, 198], 'border_style': 'none',
                 'label': 'A  Multi-Scale Architecture', 'align': 'left', 'bold': True, 'font_pt': 10, 'label_height_pt': 18},
                {'id': 'panel_b', 'shape': 'group', 'box': [376, 6, 133, 198], 'border_style': 'solid',
                 'container_fill': '#F0F7FC', 'label': 'B  Variant', 'bold': True, 'font_pt': 9.5, 'label_height_pt': 20},
                {'id': 'seq', 'shape': 'matrix', 'box': [14, 34, 88, 102], 'label': 'DNA Sequence',
                 'detail': 'GRCh38 [4, L]',
                 'matrix': {
                     'rows': ['A', 'C', 'G', 'T'],
                     'values': [[1, 0, 0, 1], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 0]],
                     'palette': 'blue',
                 }},
                {'id': 'enc', 'shape': 'pyramid', 'orientation': 'down', 'taper': 0.14, 'box': [128, 34, 72, 40],
                 'label': 'Encoder', 'detail': 'Stride 4'},
                {'id': 'dec', 'shape': 'pyramid', 'orientation': 'up', 'taper': 0.14, 'box': [128, 98, 72, 40],
                 'label': 'Decoder', 'detail': 'Up 4x'},
                {'id': 'sum', 'shape': 'operator', 'box': [214, 72, 18, 18], 'label': '+'},
                {'id': 'slab', 'shape': 'conv_stack', 'box': [210, 146, 86, 46], 'label': 'ConvBlock',
                 'detail': 'GN + SiLU'},
                {'id': 'head', 'shape': 'layer', 'box': [246, 34, 112, 82], 'label': 'Base Methy',
                 'detail': '1x1 Conv -> [B, T, L]', 'footer': 'Focal Loss (alpha=8)', 'footer_fill': '#D6EEFA'},
                {'id': 'var_card', 'shape': 'process', 'box': [388, 42, 108, 66], 'label': '1D U-Net',
                 'detail': 'Shared trunk', 'footer': 'Two-Stage G1 -> G2', 'footer_fill': '#F7D994'},
            ],
            'edges': [
                {'id': 'e_seq_enc', 'from': 'seq', 'to': 'enc', 'points': [[102, 54], [128, 54]],
                 'label': '4 ch', 'label_position': 'above', 'label_offset_pt': 3.5},
                {'id': 'e_enc_dec', 'from': 'enc', 'to': 'dec', 'points': [[164, 74], [164, 98]],
                 'label': 's=4', 'label_position': 'right', 'label_offset_pt': 4.0},
                {'id': 'e_enc_sum', 'from': 'enc', 'to': 'sum', 'points': [[200, 54], [223, 72]],
                 'routing': 'straight'},
                {'id': 'e_enc_head', 'from': 'enc', 'to': 'head', 'points': [[200, 48], [246, 48]]},
            ],
        }
        report = self.draw(spec, drawio=True)
        self.assertTrue(report['passed_geometry_checks'], report['errors'])
        text_ids = {t['id'] for t in report['text']}
        self.assertIn('head:footer', text_ids)
        self.assertIn('var_card:footer', text_ids)
        self.assertIn('edge:e_seq_enc:label', text_ids)
        self.assertIn('edge:e_enc_dec:label', text_ids)
        drawio_xml = (self.out / 'test-fig.drawio').read_text(encoding='utf-8')
        self.assertIn('strokeColor=none', drawio_xml)
        self.assertIn('node-7-footer-bg', drawio_xml)
        self.assertIn('node-2-mt-0', drawio_xml)

    @unittest.skipUnless(HAS_MPL, 'Optional Matplotlib is not installed')
    def test_plan_diagram_compact_operator_matrix_and_footer_cards(self):
        from scripts import plan_diagram

        method = {
            'title': 'Auto-Planned Rich Neural Method',
            'canvas': {'width_pt': 460, 'font_pt': 8.5, 'min_font_pt': 7.5},
            'direction': 'horizontal',
            'nodes': [
                {'id': 'inp', 'shape': 'matrix', 'label': 'Input Grid', 'detail': '4x4 One-Hot',
                 'matrix': {'rows': ['A', 'C', 'G', 'T'], 'values': [[1, 0, 0, 1], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 0]]}},
                {'id': 'enc', 'shape': 'pyramid', 'orientation': 'down', 'label': 'Encoder', 'detail': 'Conv1D'},
                {'id': 'op', 'shape': 'operator', 'label': '+'},
                {'id': 'out', 'shape': 'layer', 'label': 'Predict', 'detail': '1x1 Conv',
                 'footer': 'Focal Loss', 'footer_fill': '#D6EEFA'},
            ],
            'edges': [
                {'id': 'e1', 'from': 'inp', 'to': 'enc'},
                {'id': 'e2', 'from': 'enc', 'to': 'op'},
                {'id': 'e3', 'from': 'op', 'to': 'out'},
            ],
        }
        planned = plan_diagram.choose_layout(method, dpi=150)
        nodes_by_id = {n['id']: n for n in planned['nodes']}
        self.assertLessEqual(nodes_by_id['op']['box'][2], 24.0)
        report = self.draw(planned, drawio=True)
        self.assertTrue(report['passed_geometry_checks'], report['errors'])

    @unittest.skipUnless(HAS_MPL, 'Optional Matplotlib is not installed')
    def test_badge_icons_pyramid_badges_and_drawio_parity(self):
        spec = {
            'title': 'Badge Icons and Draw.io Parity Check',
            'canvas': {'width_pt': 460, 'height_pt': 170, 'font_pt': 8.5, 'min_font_pt': 7.5},
            'style': {'theme': 'okabe-ito'},
            'nodes': [
                {'id': 'grp', 'shape': 'group', 'box': [10, 10, 440, 150],
                 'border_style': 'solid', 'container_fill': '#F8FAFC',
                 'label': 'Encoder-Decoder Stage', 'bold': True, 'font_pt': 9.5, 'label_height_pt': 22},
                {'id': 'mat', 'shape': 'matrix', 'box': [20, 40, 96, 108], 'label': 'Box',
                 'detail': 'px', 'matrix': {'rows': ['TL', 'BR'], 'cols': ['x', 'y'],
                                            'values': [[0.2, 0.7], [0.5, 0.9]],
                                            'cell_text': [['95', '255'], ['190', '350']]}},
                {'id': 'enc', 'shape': 'pyramid', 'orientation': 'right', 'taper': 0.09,
                 'box': [144, 42, 104, 104], 'label': 'ViT Encoder', 'detail': 'Patch 16',
                 'badge': 'TRAINABLE', 'badge_icon': 'flame',
                 'badge_fill': '#F7D994', 'badge_text_color': '#0F172A'},
                {'id': 'penc', 'shape': 'layer', 'box': [286, 42, 146, 104], 'label': 'Prompt',
                 'detail': 'Corner PE', 'badge': 'FROZEN', 'badge_icon': 'snowflake',
                 'badge_fill': '#0072B2', 'badge_text_color': '#FFFFFF',
                 'footer': 'Loss = L_Dice', 'footer_fill': '#DDF0FA'},
            ],
            'edges': [
                {'id': 'e_m_e', 'from': 'mat', 'to': 'enc', 'points': [[116, 94], [144, 94]],
                 'label': 'coords', 'label_position': 'above', 'label_offset_pt': 3.5},
                {'id': 'e_e_p', 'from': 'enc', 'to': 'penc', 'points': [[248, 94], [286, 94]],
                 'label': 'emb', 'label_position': 'below', 'label_offset_pt': 3.5},
            ],
        }
        report = self.draw(spec, drawio=True)
        self.assertTrue(report['passed_geometry_checks'], report['errors'])
        badges = {t['id']: t for t in report['text'] if t['id'].endswith(':badge')}
        self.assertIn('enc:badge', badges)
        self.assertIn('badge_icon', badges['enc:badge'])
        self.assertEqual(badges['penc:badge']['badge_icon']['vector_icon'], 'snowflake')
        drawio_xml = (self.out / 'test-fig.drawio').read_text(encoding='utf-8')
        self.assertIn('node-1-mc-0', drawio_xml)
        self.assertIn('edge-0-label', drawio_xml)
        self.assertIn('node-2-badge-icon', drawio_xml)
        self.assertIn('node-3-footer-border', drawio_xml)
        self.assertIn('node-0-text-0', drawio_xml)


if __name__ == '__main__':
    unittest.main()
