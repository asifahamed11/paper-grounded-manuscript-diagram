"""Tests for real local specimen image panels, integrity audits, and Draw.io/asset bundling."""
from importlib.util import find_spec
import json
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

from scripts import plan_diagram, render_diagram, validate_svg


HAS_RENDER = find_spec('matplotlib') is not None and find_spec('PIL') is not None


class SpecimenPanelTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.out = self.root / 'out'
        self.out.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def _make_raster(self, rel_path: str, size=(240, 240), mode='RGB', color=(32, 96, 168), fmt=None):
        from PIL import Image, ImageDraw

        path = self.root / rel_path
        path.parent.mkdir(parents=True, exist_ok=True)
        img = Image.new(mode, size, color)
        if mode == 'RGB':
            draw = ImageDraw.Draw(img)
            draw.ellipse([size[0] // 4, size[1] // 4, 3 * size[0] // 4, 3 * size[1] // 4], fill=(230, 159, 0))
        img.save(path, format=fmt)
        return path

    def test_specimen_validation_blocks_rainbow_colormaps_and_path_traversal(self):
        base_spec = {
            'title': 'Specimen Validation',
            'canvas': {'width_pt': 220, 'height_pt': 140},
            'nodes': [
                {
                    'id': 'sp1',
                    'shape': 'specimen',
                    'box': [20, 20, 90, 90],
                    'label': 'Input',
                    'image_path': 'data/img.jpg',
                }
            ],
            'edges': [],
        }
        render_diagram.validate_spec(base_spec)

        for bad_cmap in ('jet', 'rainbow', 'hsv', 'turbo'):
            spec_bad_cmap = json.loads(json.dumps(base_spec))
            spec_bad_cmap['nodes'][0]['colorbar'] = {'cmap': bad_cmap, 'vmin': 0.0, 'vmax': 1.0}
            with self.assertRaises(ValueError):
                render_diagram.validate_spec(spec_bad_cmap)

        spec_escape = json.loads(json.dumps(base_spec))
        spec_escape['nodes'][0]['image_path'] = '../outside.png'
        with self.assertRaises(ValueError):
            render_diagram.validate_spec(spec_escape)

    @unittest.skipUnless(HAS_RENDER, 'Matplotlib and Pillow required')
    def test_opaque_jpg_tiff_and_nearest_pixel_grid_render_and_bundle(self):
        self._make_raster('assets/raw_sample.jpg', size=(320, 240), fmt='JPEG')
        self._make_raster('assets/gradcam_l4.tif', size=(28, 28), color=(0, 158, 115), fmt='TIFF')
        self._make_raster('assets/pred_mask.png', size=(320, 240), color=(204, 121, 167), fmt='PNG')

        spec = {
            'title': 'End-to-End Imaging Pipeline',
            'canvas': {'width_pt': 460, 'height_pt': 155, 'font_pt': 9, 'min_font_pt': 7.5},
            'style': {'theme': 'okabe-ito'},
            'nodes': [
                {
                    'id': 'raw',
                    'shape': 'specimen',
                    'role': 'input',
                    'box': [12, 16, 100, 120],
                    'label': 'Raw Input I',
                    'detail': '320x240 · Test #042',
                    'image_path': 'assets/raw_sample.jpg',
                    'alt': 'Held-out test histopathology input image',
                    'roi_box': [0.25, 0.25, 0.5, 0.5],
                    'scale_bar': {'label': '50 um', 'fraction': 0.25},
                    'specimen_meta': {'sample_id': 'case_042', 'split': 'test', 'deidentified': True},
                },
                {
                    'id': 'enc',
                    'shape': 'pyramid',
                    'box': [132, 46, 86, 56],
                    'label': 'Encoder',
                    'detail': 'ResNet-50',
                },
                {
                    'id': 'cam',
                    'shape': 'specimen',
                    'role': 'attention',
                    'box': [238, 16, 108, 120],
                    'label': 'Grad-CAM (L4)',
                    'detail': '28x28 · Nearest',
                    'image_path': 'assets/gradcam_l4.tif',
                    'interpolation': 'nearest',
                    'colorbar': {'cmap': 'viridis', 'vmin': 0.0, 'vmax': 1.0, 'label': 'CAM'},
                    'specimen_meta': {'sample_id': 'case_042', 'split': 'test'},
                },
                {
                    'id': 'pred',
                    'shape': 'specimen',
                    'role': 'prediction',
                    'box': [366, 16, 84, 120],
                    'label': 'Pred. Y_hat',
                    'detail': 'Dice 0.91',
                    'image_path': 'assets/pred_mask.png',
                    'specimen_meta': {'sample_id': 'case_042', 'split': 'test'},
                },
            ],
            'edges': [
                {'id': 'e1', 'from': 'raw', 'to': 'enc', 'points': [[112, 74], [132, 74]]},
                {'id': 'e2', 'from': 'enc', 'to': 'cam', 'points': [[218, 74], [238, 74]]},
                {'id': 'e3', 'from': 'cam', 'to': 'pred', 'points': [[346, 74], [366, 74]]},
            ],
        }
        report = render_diagram.render(spec, self.out, stem='imaging-fig', dpi=200, asset_dir=self.root, drawio=True)
        self.assertTrue(report['passed_geometry_checks'], report['errors'])
        self.assertEqual(len(report['specimens']), 3)
        self.assertTrue(report['raster_specimens_in_vector_exports'])
        self.assertEqual(report['specimens'][1]['interpolation'], 'nearest')
        self.assertTrue(report['specimens'][1]['pixel_preserved'])

        # Role stroke differentiation & CUD White backing
        by_id = {sp['id']: sp for sp in report['specimens']}
        self.assertEqual(by_id['raw']['sample_id'], 'case_042')
        self.assertTrue((self.out / 'imaging-fig-assets' / 'raw.png').exists())
        self.assertTrue((self.out / 'imaging-fig-assets' / 'cam.png').exists())
        source_saved = json.loads((self.out / 'imaging-fig-source.json').read_text(encoding='utf-8'))
        self.assertEqual(source_saved['nodes'][0]['image_path'], 'imaging-fig-assets/raw.png')

        # Draw.io uses sharp rounded=0 frame and embeds 3 specimen images
        self.assertEqual(report['export_checks']['imaging-fig.drawio']['embedded_images'], 3)
        drawio_xml = (self.out / 'imaging-fig.drawio').read_text(encoding='utf-8')
        self.assertIn('rounded=0;fillColor=#FFFFFF;strokeColor=#0072B2', drawio_xml)
        self.assertIn('strokeColor=#D55E00', drawio_xml)
        self.assertIn('strokeColor=#009E73', drawio_xml)

        # SVG passes structural validator and records specimen descriptions
        validate_svg.validate(self.out / 'imaging-fig.svg')
        svg_root = ET.parse(self.out / 'imaging-fig.svg').getroot()
        desc = svg_root.find('{http://www.w3.org/2000/svg}desc').text
        self.assertIn('Specimens:', desc)
        self.assertIn('Held-out test histopathology', desc)

    @unittest.skipUnless(HAS_RENDER, 'Matplotlib and Pillow required')
    def test_specimen_leakage_and_sample_mismatch_warnings(self):
        self._make_raster('assets/in.png', size=(240, 240))
        self._make_raster('assets/out.png', size=(240, 240))
        spec = {
            'title': 'Leakage & Sample Audit',
            'canvas': {'width_pt': 280, 'height_pt': 140, 'font_pt': 9, 'min_font_pt': 7.5},
            'nodes': [
                {
                    'id': 'in_sp', 'shape': 'specimen', 'role': 'input', 'box': [15, 15, 100, 110],
                    'label': 'Input', 'image_path': 'assets/in.png',
                    'specimen_meta': {'sample_id': 'patient_01', 'split': 'test'},
                },
                {
                    'id': 'out_sp', 'shape': 'specimen', 'role': 'prediction', 'box': [155, 15, 100, 110],
                    'label': 'Prediction', 'image_path': 'assets/out.png',
                    'specimen_meta': {'sample_id': 'patient_99', 'split': 'train'},
                },
            ],
            'edges': [{'id': 'e1', 'from': 'in_sp', 'to': 'out_sp', 'points': [[115, 70], [155, 70]]}],
        }
        report = render_diagram.render(spec, self.out, stem='audit-fig', dpi=150, asset_dir=self.root)
        self.assertTrue(report['passed_geometry_checks'], report['errors'])
        joined = '\n'.join(report['warnings'])
        self.assertIn('Leakage guard', joined)
        self.assertIn('Sample continuity check', joined)

    @unittest.skipUnless(HAS_RENDER, 'Matplotlib and Pillow required')
    def test_plan_diagram_handles_specimen_pipeline(self):
        self._make_raster('assets/img_in.png', size=(300, 240))
        self._make_raster('assets/img_out.png', size=(300, 240), color=(0, 158, 115))
        method = {
            'title': 'Auto-Planned Vision Pipeline',
            'canvas': {'width_pt': 460, 'font_pt': 9, 'min_font_pt': 7.5},
            'direction': 'horizontal',
            'nodes': [
                {'id': 'in_img', 'shape': 'specimen', 'role': 'input', 'label': 'Input Patch',
                 'detail': '300x240', 'image_path': 'assets/img_in.png'},
                {'id': 'model', 'shape': 'layer', 'label': 'UNet++', 'detail': 'Segmentation'},
                {'id': 'out_img', 'shape': 'specimen', 'role': 'prediction', 'label': 'Pred. Mask',
                 'detail': 'Overlay', 'image_path': 'assets/img_out.png'},
            ],
            'edges': [
                {'id': 'e1', 'from': 'in_img', 'to': 'model'},
                {'id': 'e2', 'from': 'model', 'to': 'out_img'},
            ],
        }
        spec = plan_diagram.choose_layout(method, asset_dir=self.root, dpi=150)
        report = render_diagram.render(spec, self.out, stem='planned-img', dpi=150, asset_dir=self.root, drawio=True)
        self.assertTrue(report['passed_geometry_checks'], report['errors'])
        self.assertEqual(len(report['specimens']), 2)


if __name__ == '__main__':
    unittest.main()
