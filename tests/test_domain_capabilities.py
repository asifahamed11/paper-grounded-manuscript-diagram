"""Tests for domain shapes, vector markers, curved arcs, inset plots, and deterministic domain layouts."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

from scripts import domain_layouts
from scripts import edge_markers
from scripts import fetch_bioicons
from scripts import node_shapes
from scripts import plan_diagram
from scripts import plot_insets
from scripts import render_diagram as renderer
from scripts import validate_svg
from scripts import vector_icons

ROOT = Path(__file__).resolve().parents[1]

try:
    import matplotlib
    HAS_MPL = True
except ImportError:
    HAS_MPL = False


class DomainCapabilitiesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def _render_and_check_svg(self, spec: dict, stem: str = 'fig', *, drawio: bool = True) -> dict:
        report = renderer.render(spec, self.out, stem=stem, dpi=150, drawio=drawio)
        self.assertTrue(report['passed_geometry_checks'], f'Errors: {report.get("errors")}')
        svg_path = self.out / f'{stem}.svg'
        self.assertTrue(svg_path.is_file())
        svg_report = validate_svg.validate(svg_path)
        self.assertTrue(svg_report['passed_basic_structural_checks'], f'SVG errors: {svg_report.get("errors")}')
        svg_root = ET.parse(svg_path).getroot()
        img_tags = [el for el in svg_root.iter() if el.tag.rsplit('}', 1)[-1] == 'image']
        self.assertEqual(len(img_tags), 0, f'{stem}.svg embedded raster images!')
        if drawio:
            drawio_path = self.out / f'{stem}.drawio'
            self.assertTrue(drawio_path.is_file())
            ET.parse(drawio_path)
        return report

    def test_marker_aliases_and_drawio_attrs(self):
        self.assertEqual(edge_markers.normalize_marker('inheritance'), 'hollow_triangle')
        self.assertEqual(edge_markers.normalize_marker('composition'), 'filled_diamond')
        self.assertEqual(edge_markers.normalize_marker('aggregation'), 'hollow_diamond')
        self.assertEqual(edge_markers.normalize_marker('inhibit'), 'tbar')
        attrs = edge_markers.drawio_arrow_attrs('er_mand_one', 'er_zero_many')
        self.assertIn('startArrow=ERmandOne', attrs)
        self.assertIn('endArrow=ERzeroToMany', attrs)
        self.assertIn('endFill=0', attrs)
        with self.assertRaises(ValueError):
            edge_markers.normalize_marker('not_a_real_marker')

    def test_sql_ddl_parser_extracts_tables_pk_fk_and_relationships(self):
        sql = """
        CREATE TABLE users (
            id BIGINT PRIMARY KEY,
            email VARCHAR(255) NOT NULL
        );
        CREATE TABLE posts (
            id BIGINT PRIMARY KEY,
            author_id BIGINT REFERENCES users(id),
            title VARCHAR(200)
        );
        CREATE TABLE comments (
            id BIGINT,
            post_id BIGINT,
            body TEXT,
            PRIMARY KEY (id),
            FOREIGN KEY (post_id) REFERENCES posts(id)
        );
        """
        entities, rels = domain_layouts.parse_sql_ddl(sql)
        self.assertEqual([e['id'] for e in entities], ['users', 'posts', 'comments'])
        self.assertEqual(len(rels), 2)
        self.assertEqual((rels[0]['from'], rels[0]['to']), ('users', 'posts'))
        self.assertEqual((rels[1]['from'], rels[1]['to']), ('posts', 'comments'))
        comments_cols = {c['name']: c for c in entities[2]['columns']}
        self.assertTrue(comments_cols['id']['pk'])
        self.assertTrue(comments_cols['post_id']['fk'])

    @unittest.skipUnless(HAS_MPL, 'Optional Matplotlib is not installed')
    def test_edge_markers_curved_routes_and_dotted_drawio(self):
        spec = {
            'title': 'UML & Causal Edge Markers',
            'canvas': {'width_pt': 460, 'height_pt': 220, 'font_pt': 9, 'min_font_pt': 7.5},
            'nodes': [
                {'id': 'base', 'shape': 'compartment', 'box': [20, 20, 120, 74], 'label': 'BaseModel',
                 'sections': ['+ fit(X)\n+ predict(X)'], 'align': 'left'},
                {'id': 'sub', 'shape': 'compartment', 'box': [20, 130, 120, 70], 'label': 'LinearSub',
                 'sections': ['+ weights : Array\n---\n+ coef()'], 'align': 'left'},
                {'id': 'x1', 'shape': 'latent', 'box': [210, 20, 56, 56], 'label': 'Latent\nZ1'},
                {'id': 'x2', 'shape': 'latent', 'box': [360, 20, 56, 56], 'label': 'Latent\nZ2'},
                {'id': 'x3', 'shape': 'latent', 'box': [210, 128, 56, 56], 'label': 'Latent\nZ3'},
                {'id': 'reg', 'shape': 'membrane', 'box': [286, 146, 150, 26], 'label': 'Lipid Bilayer'},
            ],
            'edges': [
                {'id': 'inh', 'from': 'sub', 'to': 'base', 'points': [[80, 130], [80, 94]],
                 'start_marker': 'none', 'end_marker': 'hollow_triangle'},
                {'id': 'comp', 'from': 'base', 'to': 'x1', 'points': [[140, 48], [210, 48]],
                 'start_marker': 'filled_diamond', 'end_marker': 'open_arrow', 'style': 'dotted',
                 'meaning': 'Composition association'},
                {'id': 'corr', 'from': 'x1', 'to': 'x2', 'points': [[266, 48], [360, 48]],
                 'start_marker': 'open_arrow', 'end_marker': 'open_arrow', 'curved': 20,
                 'label': 'cov = 0.42'},
                {'id': 'vcov', 'from': 'x1', 'to': 'x3', 'points': [[266, 48], [266, 156]],
                 'start_marker': 'open_arrow', 'end_marker': 'open_arrow', 'curved': -20,
                 'label': 'r = 0.5'},
                {'id': 'inhibit', 'from': 'x2', 'to': 'reg', 'points': [[388, 76], [388, 146]],
                 'start_marker': 'none', 'end_marker': 'tbar', 'color': '#B45309'},
            ],
        }
        report = self._render_and_check_svg(spec, stem='markers-and-shapes', drawio=True)
        root = ET.parse(self.out / 'markers-and-shapes.drawio').getroot()
        edge_cells = [c for c in root.iter('mxCell') if c.attrib.get('edge') == '1']
        self.assertEqual(len(edge_cells), 5)
        xml_text = (self.out / 'markers-and-shapes.drawio').read_text(encoding='utf-8')
        self.assertIn('endArrow=block;endFill=0', xml_text)
        self.assertIn('startArrow=diamondThin;startFill=1', xml_text)
        self.assertIn('curved=1;', xml_text)
        self.assertIn('dashPattern=1 2;', xml_text)

    @unittest.skipUnless(HAS_MPL, 'Optional Matplotlib is not installed')
    def test_operator_quadrants_and_plot_inset_all_kinds_pure_vector(self):
        spec = {
            'title': 'Control Loop & Signal Insets',
            'canvas': {'width_pt': 515, 'height_pt': 195, 'font_pt': 9, 'min_font_pt': 7.5},
            'nodes': [
                {'id': 'sum1', 'shape': 'operator', 'box': [20, 62, 34, 34], 'label': ' ',
                 'quadrants': {'left': '+', 'bottom': '-'}},
                {'id': 'plant', 'shape': 'process', 'box': [90, 56, 80, 46], 'label': 'Controller\nPID'},
                {'id': 'bars', 'shape': 'plot_inset', 'box': [205, 16, 130, 68], 'label': 'ChIP Signal',
                 'chart': {'kind': 'bar_track', 'values': [0.2, 0.8, 0.4, 0.95, 0.6], 'x_label': 'Bin'}},
                {'id': 'curve', 'shape': 'plot_inset', 'box': [355, 16, 140, 68], 'label': 'Step Response',
                 'chart': {'kind': 'line_curve', 'grid': True,
                           'series': [{'values': [0.1, 0.6, 0.95, 1.0]},
                                      {'values': [0.1, 0.4, 0.75, 0.92], 'style': 'dashed'}]}},
                {'id': 'heat', 'shape': 'plot_inset', 'box': [205, 104, 130, 70], 'label': 'Attention Matrix',
                 'chart': {'kind': 'heatmap', 'values': [[0.1, 0.5, 0.9], [0.4, 0.8, 0.2], [0.7, 0.3, 0.6]]}},
                {'id': 'grad', 'shape': 'plot_inset', 'box': [355, 104, 140, 70], 'label': 'Affinity Scale',
                 'chart': {'kind': 'gradient_bar', 'marker_pos': 0.72, 'left_label': 'Kd High', 'right_label': 'Kd Low'}},
            ],
            'edges': [
                {'id': 'e1', 'from': 'sum1', 'to': 'plant', 'points': [[54, 79], [90, 79]]},
                {'id': 'e2', 'from': 'plant', 'to': 'bars', 'points': [[170, 74], [186, 74], [186, 50], [205, 50]]},
                {'id': 'e3', 'from': 'plant', 'to': 'heat', 'points': [[170, 84], [186, 84], [186, 139], [205, 139]]},
            ],
        }
        self._render_and_check_svg(spec, stem='insets-and-control', drawio=True)
        root = ET.parse(self.out / 'insets-and-control.drawio').getroot()
        img_cells = [c for c in root.iter('mxCell') if 'shape=image;' in c.attrib.get('style', '')]
        self.assertEqual(len(img_cells), 4)
        xml_ctrl = (self.out / 'insets-and-control.drawio').read_text(encoding='utf-8')
        self.assertIn('node-0-q-left', xml_ctrl)
        self.assertIn('node-0-q-bottom', xml_ctrl)

    @unittest.skipUnless(HAS_MPL, 'Optional Matplotlib is not installed')
    def test_sequence_mode_end_to_end_with_activations_self_call_and_drawio(self):
        method = {
            'title': 'API Auth Sequence',
            'mode': 'sequence',
            'canvas': {'width_pt': 460, 'font_pt': 8.5, 'min_font_pt': 7.5},
            'participants': [
                {'id': 'client', 'label': 'Client', 'kind': 'actor'},
                {'id': 'api', 'label': 'Auth Gateway', 'kind': 'database'},
                {'id': 'idp', 'label': 'IdP Vault', 'kind': 'external'},
            ],
            'messages': [
                {'from': 'client', 'to': 'api', 'label': 'POST /token', 'kind': 'sync', 'activate': True},
                {'from': 'api', 'to': 'idp', 'label': 'verify(jwt)', 'kind': 'sync', 'activate': True},
                {'from': 'idp', 'to': 'idp', 'label': 'check key', 'kind': 'sync'},
                {'from': 'idp', 'to': 'api', 'label': 'claims JSON', 'kind': 'reply'},
                {'from': 'api', 'to': 'client', 'label': '200 OK', 'kind': 'reply'},
            ],
        }
        spec = domain_layouts.build_domain_diagram(method)
        self.assertIsNotNone(spec)
        report = self._render_and_check_svg(spec, stem='sequence-test', drawio=True)
        drawio_root = ET.parse(self.out / 'sequence-test.drawio').getroot()
        edge_cells = [c for c in drawio_root.iter('mxCell') if c.attrib.get('edge') == '1']
        self.assertEqual(len(edge_cells), 5)
        xml_text = (self.out / 'sequence-test.drawio').read_text(encoding='utf-8')
        self.assertIn('shape=umlLifeline', xml_text)

    @unittest.skipUnless(HAS_MPL, 'Optional Matplotlib is not installed')
    def test_erd_from_sql_timeline_venn_and_mindmap_modes(self):
        # 1. ERD via SQL DDL
        erd_method = {
            'title': 'Publication Schema',
            'mode': 'erd',
            'sql': """
            CREATE TABLE authors (id INT PRIMARY KEY, orcid VARCHAR(32));
            CREATE TABLE papers (id INT PRIMARY KEY, author_id INT REFERENCES authors(id), venue VARCHAR(64));
            """,
        }
        erd_spec = plan_diagram.choose_layout(erd_method)
        self._render_and_check_svg(erd_spec, stem='erd-sql', drawio=True)
        self.assertIn('ERzeroToMany', (self.out / 'erd-sql.drawio').read_text(encoding='utf-8'))

        # 2. Timeline via CLI --mode timeline
        tl_method = {
            'title': 'Clinical Trial Schedule',
            'phases': [
                {'track': 'Screening', 'label': 'Eligibility QC', 'start': 0, 'end': 4},
                {'track': 'Treatment', 'label': 'Dose Escalation', 'start': 3, 'end': 10},
                {'track': 'Follow-up', 'label': 'Endpoint Washout', 'start': 9, 'end': 12},
            ],
            'milestones': [
                {'time': 4, 'label': 'Randomize'},
                {'time': 12, 'label': 'Primary Readout'},
            ],
            'ticks': [0, 3, 6, 9, 12],
        }
        tl_in = self.out / 'timeline.json'
        tl_in.write_text(json.dumps(tl_method), encoding='utf-8')
        subprocess.run([sys.executable, str(ROOT / 'scripts' / 'plan_diagram.py'),
                        str(tl_in), '--mode', 'timeline', '--output-dir', str(self.out),
                        '--stem', 'timeline-fig', '--dpi', '150', '--drawio'], check=True)
        self.assertTrue((self.out / 'timeline-fig.png').is_file())
        self.assertTrue((self.out / 'timeline-fig.drawio').is_file())
        tl_svg = validate_svg.validate(self.out / 'timeline-fig.svg')
        self.assertTrue(tl_svg['passed_basic_structural_checks'])

        # 3. Venn (overlapping translucent latent sets)
        venn_method = {
            'title': 'Modal Overlap',
            'mode': 'venn',
            'sets': [
                {'label': 'Genomic Track'},
                {'label': 'Hi-C Contacts'},
                {'label': 'ATAC Peaks'},
            ],
            'intersection_label': 'Core Hubs',
        }
        venn_spec = domain_layouts.build_domain_diagram(venn_method)
        self._render_and_check_svg(venn_spec, stem='venn-fig', drawio=True)

        # 4. Mindmap (curved Bezier branches fitting cleanly on 515pt canvas)
        mm_method = {
            'title': 'Study Taxonomy',
            'mode': 'mindmap',
            'root': {'label': 'Graph\nDiagrams'},
            'branches': [
                {'label': 'Software', 'side': 'right', 'children': ['UML Class', 'Sequence', 'ERD']},
                {'label': 'Biology', 'side': 'left', 'children': ['Signaling', 'Membrane']},
            ],
        }
        mm_spec = domain_layouts.build_domain_diagram(mm_method)
        self._render_and_check_svg(mm_spec, stem='mindmap-fig', drawio=True)

    @unittest.skipUnless(HAS_MPL, 'Optional Matplotlib is not installed')
    def test_61_builtin_icons_and_offline_bioicons_fetcher(self):
        icons_list = vector_icons.list_icons()
        self.assertGreaterEqual(len(icons_list), 61)
        # Verify domain and status icons parse cleanly to SVG & Matplotlib paths
        for name in ('cell', 'cell_membrane', 'receptor', 'antibody', 'protein',
                     'neuron', 'virus', 'petri_dish', 'heart', 'lung',
                     'benzene', 'cyclohexane', 'beaker', 'pipette', 'reaction_arrow',
                     'molecular_bond', 'resistor', 'capacitor', 'inductor', 'opamp',
                     'diode', 'ground', 'voltage_source', 'and_gate', 'sum_junction',
                     'clock_timer', 'key_lock', 'queue_buffer', 'snowflake', 'flame', 'git_branch'):
            svg = vector_icons.as_svg(name)
            self.assertIn('<svg', svg)

        # Offline mocked Bioicons catalog + security & license tests
        safe_svg = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><circle cx="12" cy="12" r="8" stroke="#1B2A38" fill="none"/></svg>'
        unsafe_svg = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><script>alert(1)</script></svg>'
        catalog = [
            {'name': 'T_cell', 'category': 'Immunology', 'license': 'cc-0', 'author': 'Jane Doe'},
            {'name': 'B_cell', 'category': 'Immunology', 'license': 'cc-by-4.0', 'author': 'Alex Smith'},
            {'name': 'Locked_cell', 'category': 'Immunology', 'license': 'cc-by-nc', 'author': 'Restricted'},
            {'name': 'Bad_cell', 'category': 'Immunology', 'license': 'mit', 'author': 'Evil Script'},
        ]

        def mock_fetch(url: str) -> bytes:
            if url.endswith('icons.json'):
                return json.dumps(catalog).encode('utf-8')
            if 'Bad_cell.svg' in url:
                return unsafe_svg
            return safe_svg

        # Default allows only CC0/MIT/BSD
        default_matches = fetch_bioicons.search_bioicons('cell', fetcher=mock_fetch)
        self.assertEqual([m['name'] for m in default_matches], ['T_cell', 'Bad_cell'])

        # With allow_ccby includes cc-by-4.0 but never cc-by-nc
        ccby_matches = fetch_bioicons.search_bioicons('cell', allow_ccby=True, fetcher=mock_fetch)
        self.assertEqual([m['name'] for m in ccby_matches], ['T_cell', 'B_cell', 'Bad_cell'])

        res = fetch_bioicons.download_bioicons(ccby_matches, self.out / 'bio_assets', fetcher=mock_fetch)
        self.assertEqual([r['name'] for r in res['saved']], ['T_cell', 'B_cell'])
        self.assertEqual([r['name'] for r in res['rejected']], ['Bad_cell'])
        self.assertFalse((self.out / 'bio_assets' / 'Bad_cell.svg').exists())
        attr_md = (self.out / 'bio_assets' / 'attribution.md').read_text(encoding='utf-8')
        self.assertIn('B_cell', attr_md)

        # Render a bio diagram referencing downloaded SVG + built-in cell_membrane icon
        bio_spec = {
            'title': 'Immune Activation',
            'canvas': {'width_pt': 340, 'height_pt': 140, 'font_pt': 9, 'min_font_pt': 7.5},
            'nodes': [
                {'id': 'tcell', 'shape': 'process', 'box': [20, 42, 120, 44], 'label': 'Effector\nT-Cell',
                 'icon_space_pt': 22},
                {'id': 'mem', 'shape': 'membrane', 'box': [185, 50, 130, 28], 'label': 'Target Membrane'},
            ],
            'edges': [
                {'id': 'e1', 'from': 'tcell', 'to': 'mem', 'points': [[140, 64], [185, 64]], 'end_marker': 'tbar'},
            ],
            'icons': [
                {'id': 'i1', 'node': 'tcell', 'path': 'T_cell.svg', 'alt': 'T cell', 'placement': 'left',
                 'box': [24, 57, 14, 14]},
            ],
        }
        rep = renderer.render(bio_spec, self.out / 'bio_out', stem='bio', dpi=150, asset_dir=self.out / 'bio_assets', drawio=True)
        self.assertTrue(rep['passed_geometry_checks'], f'Errors: {rep.get("errors")}')


if __name__ == '__main__':
    unittest.main()
