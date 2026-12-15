"""Write native diagrams.net vertices and edges for a checked local specification."""

from __future__ import annotations

import base64
from html import escape
import re
import xml.etree.ElementTree as ET

try:
    from .edge_markers import drawio_arrow_attrs, resolve_edge_markers
    from .node_shapes import SHAPES as SCIENTIFIC_SHAPES, compartment_sections, drawio_outline_stencil, drawio_stencil, shape_swatch_size
except ImportError:
    try:
        from scripts.edge_markers import drawio_arrow_attrs, resolve_edge_markers
        from scripts.node_shapes import SHAPES as SCIENTIFIC_SHAPES, compartment_sections, drawio_outline_stencil, drawio_stencil, shape_swatch_size
    except ImportError:
        from edge_markers import drawio_arrow_attrs, resolve_edge_markers
        from node_shapes import SHAPES as SCIENTIFIC_SHAPES, compartment_sections, drawio_outline_stencil, drawio_stencil, shape_swatch_size


PT_TO_PX = 4 / 3
SHAPES = {
    'process': 'rounded=1;',
    'terminator': 'rounded=1;arcSize=45;',
    'data': 'shape=cylinder3;size=8;',
    'decision': 'rhombus;rounded=1;',
    'input': 'shape=parallelogram;perimeter=parallelogramPerimeter;size=0.08;rounded=1;',
    'header': 'rounded=1;',
    'group': 'container=1;collapsible=0;pointerEvents=0;rounded=1;dashed=1;verticalAlign=top;',
}


def pixels(length):
    return f'{length * PT_TO_PX:.5f}'


def vertex(root, identifier, value, style, bounds, *, parent='1'):
    cell = ET.SubElement(root, 'mxCell', id=identifier, value=value, style=style, vertex='1', parent=parent)
    ET.SubElement(cell, 'mxGeometry', dict(zip(('x', 'y', 'width', 'height'), map(pixels, bounds)), **{'as': 'geometry'}))
    return cell


def image_style_uri(data, media_type):
    """Draw.io restores the Base64 marker after parsing style separators."""
    return f'data:{media_type},' + base64.b64encode(data).decode('ascii')


def write_drawio(spec, report, destination, icon_paths, color, *, node_outlines=None, plot_images=None,
                 specimen_images=None, matrix_layouts=None, footer_fills=None, footer_heights=None):
    """Create editable objects. The native editor can rewrap labels and reroute edges."""
    node_outlines = node_outlines or {}
    plot_images = plot_images or {}
    specimen_images = specimen_images or {}
    matrix_layouts = matrix_layouts or {}
    footer_fills = footer_fills or {}
    footer_heights = footer_heights or {}
    canvas = spec['canvas']
    design = spec.get('style', {})
    bg_canvas = color(canvas.get('fill', '#FFFFFF'))
    file = ET.Element('mxfile', host='drawio')
    page = ET.SubElement(file, 'diagram', name=spec['title'])
    model = ET.SubElement(page, 'mxGraphModel', page='1', pageScale='1', grid='0',
                          pageWidth=pixels(canvas['width_pt']), pageHeight=pixels(canvas['height_pt']),
                          background=bg_canvas)
    root = ET.SubElement(model, 'root')
    ET.SubElement(root, 'mxCell', id='0')
    ET.SubElement(root, 'mxCell', id='1', parent='0')
    nodes = {node['id']: node for node in spec['nodes']}
    native_ids = {identifier: f'node-{i}' for i, identifier in enumerate(nodes)}
    fonts = {record['id']: record for record in report['text']}
    if any(record.get('math') for record in fonts.values()):
        model.set('math', '1')
    connector_color = design.get('connector_color', 'black')
    line_width = pixels(design.get('line_width_pt', .85))
    connector_width = pixels(design.get('connector_width_pt', design.get('line_width_pt', .85)))
    family = report['font_used'].replace(';', '').replace('=', '').replace('"', '').replace("'", '')
    font_stack = escape(f"'{family}',Arial,Helvetica,sans-serif", quote=True)
    round_style = '1' if design.get('connector_style','rounded') == 'rounded' else '0'
    ports = {str(record['id']): record for record in report['resolved_ports']}
    corner_radius = design.get('corner_radius_pt', 5)
    arc_size_px = pixels(corner_radius)

    def label_html(text_id, *, bold=False, measured=False):
        record = fonts[text_id]
        label = record.get('display_text', record['text'])
        if record.get('math'):
            # Keep each measured expression together in MathJax's inline layout.
            label = re.sub(r'(?<!\\)\$((?:\\.|[^$\\])+)(?<!\\)\$',
                           lambda match: r'\({' + match[1] + r'}\)', label)
            label = label.replace(r'\$', '$')
        label = escape(label).replace('\n', '<br>')
        font_size = pixels(record['font_pt'])
        weight = 'bold' if bold else 'normal'
        whitespace = 'white-space:nowrap;' if measured else ''
        color_attr = ''
        if 'badge_colors' in record:
            color_attr = f'color:{record["badge_colors"]["text"]};'
        elif 'color' in record:
            color_attr = f'color:{record["color"]};'
        elif text_id.endswith(':detail'):
            node_id = text_id[:-7]
            n = nodes.get(node_id, {})
            detail_col = n.get('detail_color', design.get('detail_color'))
            if detail_col:
                color_attr = f'color:{color(detail_col)};'
        return f'<div style="font-family:{font_stack};font-size:{font_size}px;font-weight:{weight};line-height:1.13;{whitespace}{color_attr}">{label}</div>'

    def vector_icon_uri(vname, stroke_col):
        try:
            from .vector_icons import as_svg
        except ImportError:
            try:
                from scripts.vector_icons import as_svg
            except ImportError:
                from vector_icons import as_svg
        return image_style_uri(as_svg(vname, stroke=stroke_col).encode('utf-8'), 'image/svg+xml')

    # Map each non-group node to its enclosing group container (if any)
    group_nodes = [node for node in spec['nodes'] if node.get('shape') == 'group']
    enclosing_group = {}
    for identifier, node in nodes.items():
        if node.get('shape') == 'group':
            continue
        nx, ny, nw, nh = node['box']
        candidates = []
        for grp in group_nodes:
            gx, gy, gw, gh = grp['box']
            if (nx >= gx - 1e-4 and ny >= gy - 1e-4 and
                nx + nw <= gx + gw + 1e-4 and ny + nh <= gy + gh + 1e-4):
                candidates.append(grp)
        if candidates:
            chosen = min(candidates, key=lambda g: g['box'][2] * g['box'][3])
            enclosing_group[identifier] = chosen

    # Draw containers first. Independently editable nodes retain their own labels.
    for identifier, node in sorted(nodes.items(), key=lambda pair: pair[1].get('shape') != 'group'):
        shape = node.get('shape', 'process')
        fg = color(node.get('text_color', 'black'))
        stroke = color(node.get('stroke_color', design.get('stroke_color', 'black')))
        if shape == 'group':
            c_fill = node.get('container_fill')
            bg = color(c_fill) if c_fill else 'none'
            b_style = node.get('border_style', 'dashed')
            if b_style == 'none':
                stroke = 'none'
                dash_override = 'dashed=0;'
            else:
                dash_override = 'dashed=0;' if b_style == 'solid' else 'dashed=1;'
        else:
            bg = color(node.get('fill', 'white'))
            dash_override = ''
        node_lw_pt = 0.0 if stroke == 'none' else node.get('line_width_pt', design.get('line_width_pt', .85))
        node_line_width = pixels(node_lw_pt)
        has_shadow = (shape != 'group') and bool(node.get('shadow', design.get('shadow', False)))
        shadow_style = 'shadow=1;' if has_shadow else ''
        alpha_val = node.get('fill_alpha')
        alpha_style = f'fillOpacity={int(round(alpha_val * 100))};' if alpha_val is not None and alpha_val < 1.0 else ''
        if shape == 'terminator':
            term_rad_px = pixels(min(node['box'][3] / 2.0, 9.0))
            arc_style = f'absoluteArcSize=1;arcSize={term_rad_px};'
        elif shape in ('process', 'header', 'group', 'compartment', 'timeline_bar', 'plot_inset', 'matrix'):
            arc_style = f'absoluteArcSize=1;arcSize={arc_size_px};'
        else:
            arc_style = ''
        drawio_box = list(node['box'])
        if identifier in node_outlines:
            base_shape = drawio_outline_stencil(shape, node['box'], node_outlines[identifier])
        elif shape == 'latent':
            base_shape = 'ellipse;'
        elif shape == 'lifeline' and 'lifeline_height_pt' in node:
            hdr_px = pixels(node['box'][3])
            base_shape = f'shape=umlLifeline;perimeter=lifelinePerimeter;container=1;collapsible=0;recursiveResize=0;outlineConnect=0;rounded=1;size={hdr_px};'
            drawio_box[3] = node['lifeline_height_pt']
        elif shape in ('compartment', 'activation', 'timeline_bar', 'plot_inset', 'matrix'):
            base_shape = 'rounded=1;'
        elif shape == 'specimen':
            base_shape = 'rounded=0;'
        elif shape == 'terminator':
            base_shape = 'rounded=1;'
        elif shape == 'pyramid':
            p_orient = node.get('orientation', 'up')
            p_taper = node.get('taper', 0.12 if ('orientation' in node or 'taper' in node) else 0.10)
            base_shape = drawio_stencil(shape, orientation=p_orient, taper=p_taper)
        else:
            base_shape = drawio_stencil(shape) if shape in SCIENTIFIC_SHAPES else SHAPES[shape]
        if shape == 'group' and dash_override:
            base_shape = base_shape.replace('dashed=1;', dash_override)
        if 'title_band_fill' in node:
            title_size = pixels(node.get('label_height_pt', 34))
            base_shape += f'shape=swimlane;horizontal=1;startSize={title_size};swimlaneFillColor={bg};swimlaneLine=0;'
            bg = color(node['title_band_fill'])
        style = (base_shape + arc_style + shadow_style + alpha_style + f'fillColor={bg};strokeColor={stroke};strokeWidth={node_line_width};'
                 f'fontFamily={family};fontColor={fg};html=1;whiteSpace=wrap;'
                 f'align={node.get("align", "center")};spacing=3;')
        if identifier+':title' in fonts and identifier+':detail' in fonts:
            label = label_html(identifier+':title', bold=True) + label_html(identifier+':detail')
        else:
            label = label_html(identifier, bold=node.get('bold', False)) if identifier in fonts else ''

        parent_group = enclosing_group.get(identifier)
        if parent_group:
            parent_id = native_ids[parent_group['id']]
            gx, gy, _, _ = parent_group['box']
            nx, ny, nw, nh = drawio_box
            node_bounds = (nx - gx, ny - gy, nw, nh)
        else:
            parent_id = '1'
            node_bounds = drawio_box

        # Preserve measured text positions for multi-part, styled, or group nodes.
        # Single-label primitive nodes keep parent value text cleanly editable.
        if shape == 'compartment':
            text_ids = [tid for tid in (f'{identifier}:title', f'{identifier}:detail',
                                        *[f'{identifier}:section-{k}' for k in range(1, 10)]) if tid in fonts]
        elif identifier + ':title' in fonts:
            text_ids = [identifier + ':title', identifier + ':detail'] if identifier + ':detail' in fonts else [identifier + ':title']
        else:
            text_ids = [identifier] if identifier in fonts else []
        if f'{identifier}:footer' in fonts:
            text_ids.append(f'{identifier}:footer')
        separate_text = (shape in SCIENTIFIC_SHAPES or shape == 'group' or node.get('badge') or node.get('accent')
                         or 'title_band_fill' in node or identifier in footer_heights
                         or identifier + ':title' in fonts
                         or any(fonts[text_id].get('math') for text_id in text_ids)
                         or any(icon.get('node_id') == identifier for icon in report['icons']))
        vertex(root, native_ids[identifier], '' if separate_text else label, style, node_bounds, parent=parent_id)
        x, y, w, h = node['box']
        if shape == 'compartment' and h > 0:
            hdr_h = node.get('title_height_pt', min(22.0, max(16.0, 0.28 * h)))
            if 'header_fill' in node:
                hfill = color(node['header_fill'])
                vertex(root, native_ids[identifier] + '-hdr', '',
                       f'rounded=0;fillColor={hfill};strokeColor=none;', (1, 1, w - 2, hdr_h - 1),
                       parent=native_ids[identifier])
            secs = compartment_sections(node)
            sep_ys = [hdr_h]
            if secs and len(secs) > 1:
                counts = [max(1, len(s.splitlines())) for s in secs]
                total_c = sum(counts)
                cur_y = hdr_h
                avail_h = max(1.0, h - hdr_h)
                for cnt in counts[:-1]:
                    cur_y += avail_h * (cnt / total_c)
                    sep_ys.append(cur_y)
            for si, sy in enumerate(sep_ys):
                vertex(root, native_ids[identifier] + f'-sep-{si}', '',
                       f'line;strokeWidth={line_width};strokeColor={stroke};fillColor=none;',
                       (0, sy - 0.5, w, 1), parent=native_ids[identifier])
        if identifier in footer_heights:
            fh = footer_heights[identifier]
            ffill = footer_fills[identifier]
            f_rad = min(corner_radius, w / 2.0, h / 2.0)
            f_rad_px = pixels(f_rad)
            f_top = max(0.5, h - fh - f_rad)
            vertex(root, native_ids[identifier] + '-footer-bg', '',
                   f'rounded=1;absoluteArcSize=1;arcSize={f_rad_px};fillColor={ffill};strokeColor=none;',
                   (0.5, f_top, max(1.0, w - 1.0), max(1.0, (h - f_top) - 0.5)),
                   parent=native_ids[identifier])
            if h - fh > 1.0 and f_rad > 0.2:
                mask_h = min(f_rad + 0.5, max(0.5, h - fh - 0.5))
                vertex(root, native_ids[identifier] + '-footer-mask', '',
                       f'rounded=0;fillColor={bg};strokeColor=none;',
                       (0.5, h - fh - mask_h, max(1.0, w - 1.0), mask_h),
                       parent=native_ids[identifier])
            sep_lw = pixels(max(0.5, node_lw_pt * 0.65))
            vertex(root, native_ids[identifier] + '-footer-sep', '',
                   f'line;strokeWidth={sep_lw};strokeColor={stroke};fillColor=none;',
                   (0, h - fh - 0.5, w, 1), parent=native_ids[identifier])
            if stroke != 'none':
                vertex(root, native_ids[identifier] + '-footer-border', '',
                       f'{base_shape}{arc_style}fillColor=none;strokeColor={stroke};strokeWidth={node_line_width};',
                       (0, 0, w, h), parent=native_ids[identifier])
        if identifier in matrix_layouts:
            mlayout = matrix_layouts[identifier]
            tfont_px = pixels(mlayout['font_pt'])
            for tidx, tile in enumerate(mlayout['tiles']):
                tx_t, ty_t, tw_t, th_t = tile['box']
                t_arc_px = pixels(tile.get('radius', 1.5))
                t_html = f'<div style="font-family:{font_stack};font-size:{tfont_px}px;">{escape(tile["text"])}</div>' if tile['text'] else ''
                vertex(root, native_ids[identifier] + f'-mt-{tidx}', t_html,
                       f'rounded=1;absoluteArcSize=1;arcSize={t_arc_px};fillColor={tile["fill"]};strokeColor=#94A3B8;strokeWidth=0.6;html=1;fontColor={tile["text_color"]};align=center;verticalAlign=middle;spacing=0;',
                       (tx_t - x, ty_t - y, tw_t, th_t), parent=native_ids[identifier])
            axis_pt = max(5.8, min(float(spec.get('canvas', {}).get('font_pt', 9)) - 0.8, mlayout['font_pt'] + 0.3))
            afont_px = pixels(axis_pt)
            for ridx, (rx_r, ry_r, rlbl) in enumerate(mlayout['rows']):
                vertex(root, native_ids[identifier] + f'-mr-{ridx}',
                       f'<div style="font-family:{font_stack};font-size:{afont_px}px;font-weight:bold;">{escape(rlbl)}</div>',
                       f'text;strokeColor=none;fillColor=none;html=1;align=right;verticalAlign=middle;spacing=0;fontColor={fg};',
                       (rx_r - x - 14.0, ry_r - y - 5.0, 14.0, 10.0), parent=native_ids[identifier])
            col_w = (mlayout['tiles'][0]['box'][2] + 4.0) if mlayout['tiles'] else 16.0
            for cidx, (cx_c, cy_c, clbl) in enumerate(mlayout.get('cols', [])):
                vertex(root, native_ids[identifier] + f'-mc-{cidx}',
                       f'<div style="font-family:{font_stack};font-size:{afont_px}px;font-weight:bold;">{escape(clbl)}</div>',
                       f'text;strokeColor=none;fillColor=none;html=1;whiteSpace=nowrap;align=center;verticalAlign=bottom;spacing=0;fontColor={fg};',
                       (cx_c - x - col_w / 2.0, cy_c - y - 10.5, col_w, 10.5), parent=native_ids[identifier])
        if identifier in plot_images:
            p_path, (px_p, py_p, pw_p, ph_p) = plot_images[identifier]
            payload = image_style_uri(p_path.read_bytes(), 'image/png')
            vertex(root, native_ids[identifier] + '-plot', '',
                   f'shape=image;imageAspect=1;image={payload};',
                   (px_p - x, py_p - y, pw_p, ph_p), parent=native_ids[identifier])
        if identifier in specimen_images:
            s_path, (sx_s, sy_s, sw_s, sh_s) = specimen_images[identifier]
            payload = image_style_uri(s_path.read_bytes(), 'image/png')
            vertex(root, native_ids[identifier] + '-specimen', '',
                   f'shape=image;imageAspect=1;image={payload};',
                   (sx_s - x, sy_s - y, sw_s, sh_s), parent=native_ids[identifier])
        if shape == 'operator' and 'quadrants' in node and w > 0 and h > 0:
            q_offsets = {
                'left': (0.22 * w, 0.50 * h),
                'right': (0.78 * w, 0.50 * h),
                'top': (0.50 * w, 0.22 * h),
                'bottom': (0.50 * w, 0.78 * h),
            }
            q_font_pt = max(float(spec.get('canvas', {}).get('min_font_pt', 7.5)),
                            float(spec.get('canvas', {}).get('font_pt', 9.0)) - 2.0)
            q_fs_px = pixels(q_font_pt)
            for qk, qsym in node['quadrants'].items():
                qx, qy = q_offsets[qk]
                qbox_s = max(8.0, q_font_pt * 1.4)
                q_html = f'<div style="font-family:{font_stack};font-size:{q_fs_px}px;font-weight:bold;">{escape(str(qsym))}</div>'
                q_style = f'text;strokeColor=none;fillColor=none;html=1;whiteSpace=nowrap;align=center;verticalAlign=middle;spacing=0;fontFamily={family};fontColor={fg};'
                vertex(root, f'{native_ids[identifier]}-q-{qk}', q_html, q_style,
                       (qx - qbox_s / 2, qy - qbox_s / 2, qbox_s, qbox_s), parent=native_ids[identifier])
        accent = node.get('accent')
        if accent:
            accent_c = color(node.get('accent_color', node.get('stroke_color', design.get('connector_color', '#334E68'))))
            inset = min(corner_radius, w / 4, h / 4)
            bounds = ((.5, inset, 2.5, h - 2 * inset) if accent == 'left'
                      else (inset, .5, w - 2 * inset, 2.5))
            vertex(root, native_ids[identifier]+'-accent', '',
                   f'rounded=1;fillColor={accent_c};strokeColor=none;', bounds,
                   parent=native_ids[identifier])
        badge_id = identifier + ':badge'
        if badge_id in fonts:
            badge = fonts[badge_id]
            left, top, right, bottom = badge['bounds_pt']
            bg_pill = badge['badge_colors']['fill']
            badge_rad_px = pixels(2.5)
            has_b_icon = 'badge_icon' in badge
            vertex(root, native_ids[identifier]+'-badge', '' if has_b_icon else label_html(badge_id, bold=True),
                   f'rounded=1;absoluteArcSize=1;arcSize={badge_rad_px};fillColor={bg_pill};strokeColor=none;html=1;spacing=0;',
                   (left - x, top - y, right - left, bottom - top), parent=native_ids[identifier])
            if has_b_icon:
                bi = badge['badge_icon']
                ibx, iby, ibx2, iby2 = bi['bounds_pt']
                bi_uri = vector_icon_uri(bi['vector_icon'], bi['color'])
                vertex(root, native_ids[identifier]+'-badge-icon', '',
                       f'shape=image;imageAspect=1;image={bi_uri};',
                       (ibx - x, iby - y, ibx2 - ibx, iby2 - iby), parent=native_ids[identifier])
                tx0, ty0, tx1, ty1 = badge.get('text_box_pt', badge['bounds_pt'])
                vertex(root, native_ids[identifier]+'-badge-text', label_html(badge_id, bold=True, measured=True),
                       f'text;strokeColor=none;fillColor=none;html=1;whiteSpace=nowrap;align=center;verticalAlign=middle;spacing=0;fontFamily={family};',
                       (tx0 - x, ty0 - y - 0.5, max(2.0, tx1 - tx0), (ty1 - ty0) + 1.0), parent=native_ids[identifier])
        if separate_text:
            for j, text_id in enumerate(text_ids):
                record = fonts[text_id]
                a, b, c, d = record['bounds_pt']
                text_width = c - a + 2
                text_x = a - x - 1
                if shape == 'group' and node.get('align', 'center') == 'center' and not record.get('math'):
                    text_x = 0
                    text_width = w
                elif record.get('math') and node.get('align', 'center') == 'center':
                    midpoint = (a + c) / 2 - x
                    width_limit = 2 * min(midpoint, w - midpoint)
                    text_width = max(text_width, width_limit - 2)
                    text_x = midpoint - text_width / 2
                col = fg
                if text_id.endswith(':detail'):
                    d_col = node.get('detail_color', design.get('detail_color'))
                    if d_col:
                        col = color(d_col)
                elif text_id.endswith(':footer'):
                    col = color(node.get('footer_text_color', node.get('text_color', 'black')))
                text_align = 'center' if (shape == 'compartment' and text_id.endswith(':title')) else node.get('align', 'center')
                child_text_style = (f'text;strokeColor=none;fillColor=none;html=1;whiteSpace=nowrap;align={text_align};'
                                    f'verticalAlign=middle;spacing=0;fontFamily={family};fontColor={col};')
                bold = text_id.endswith(':title') or (text_id.endswith(':footer') and node.get('footer_bold', False)) or (text_id == identifier and node.get('bold', False))
                vertex(root, native_ids[identifier]+f'-text-{j}', label_html(text_id, bold=bold, measured=True),
                       child_text_style, (text_x, b - y - 0.5, text_width, (d - b) + 1.0), parent=native_ids[identifier])

    for i, divider in enumerate(spec.get('dividers', [])):
        fill = color(divider.get('color', '#C4CAD1'))
        vertex(root, f'divider-{i}', '', f'strokeColor=none;fillColor={fill};', divider['box'])

    for i, edge in enumerate(spec.get('edges', [])):
        identifier = str(edge.get('id', i))
        resolved = ports[identifier]
        stroke = color(edge.get('color', connector_color))
        edge_lw = pixels(edge.get('line_width_pt', design.get('connector_width_pt', design.get('line_width_pt', .85))))
        is_curved = bool(edge.get('curved'))
        edge_routing = edge.get('routing', 'straight' if design.get('connector_style') == 'direct' else 'orthogonal')
        if is_curved:
            style = f'edgeStyle=none;curved=1;rounded=0;strokeColor={stroke};strokeWidth={edge_lw};html=1;'
        elif edge_routing == 'straight':
            style = f'edgeStyle=none;rounded=0;strokeColor={stroke};strokeWidth={edge_lw};html=1;'
        else:
            style = (f'edgeStyle=segmentEdgeStyle;rounded={round_style};strokeColor={stroke};'
                     f'strokeWidth={edge_lw};html=1;')
        start_m, end_m = resolve_edge_markers(edge)
        style += drawio_arrow_attrs(start_m, end_m)
        e_style = edge.get('style', 'solid')
        if e_style == 'dashed':
            style += 'dashed=1;'
        elif e_style == 'dotted':
            style += 'dashed=1;dashPattern=1 2;'
        for port_name, side, node_key in [('exit', 'start', 'from'), ('entry', 'end', 'to')]:
            n_ref = nodes[edge[node_key]]
            x, y, w, h = n_ref['box']
            if n_ref.get('shape') == 'lifeline' and 'lifeline_height_pt' in n_ref:
                h = n_ref['lifeline_height_pt']
            px, py = resolved[side]
            style += f'{port_name}X={(px-x)/w:.5f};{port_name}Y={(py-y)/h:.5f};{port_name}Perimeter=0;'
        
        edge_value = ''
        edge_inline_value = ''
        l_pos = edge.get('label_position', 'inline')
        edge_text_id = f'edge:{identifier}:label'
        if edge.get('label'):
            if edge_text_id in fonts:
                edge_value = label_html(edge_text_id, measured=(l_pos != 'inline'))
            else:
                edge_font_size = pixels(edge.get('font_pt', max(canvas.get('min_font_pt', 8.5), canvas.get('font_pt', 9) - 0.5)))
                edge_label_escaped = escape(edge['label']).replace('\n', '<br>')
                edge_value = f'<div style="font-family:{font_stack};font-size:{edge_font_size}px;font-weight:normal">{edge_label_escaped}</div>'
            if l_pos == 'inline' or edge_text_id not in fonts:
                edge_inline_value = edge_value
                style += 'labelBackgroundColor=#FFFFFF;' if l_pos == 'inline' else 'labelBackgroundColor=none;'

        cell = ET.SubElement(root, 'mxCell', id=f'edge-{i}', value=edge_inline_value, edge='1', parent='1',
                             source=native_ids[edge['from']], target=native_ids[edge['to']], style=style)
        geometry = ET.SubElement(cell, 'mxGeometry', relative='1', **{'as': 'geometry'})
        waypts = edge['points'][1:-1]
        if is_curved and not waypts and 'curve_handle' in resolved:
            waypts = [resolved['curve_handle']]
        if waypts:
            waypoints = ET.SubElement(geometry, 'Array', **{'as': 'points'})
            for wx, wy in waypts:
                ET.SubElement(waypoints, 'mxPoint', x=pixels(wx), y=pixels(wy))
        if edge.get('label') and l_pos != 'inline' and edge_text_id in fonts:
            eb = fonts[edge_text_id]['bounds_pt']
            ecol = fonts[edge_text_id].get('color', '#334155')
            e_txt_style = (f'text;strokeColor=none;fillColor=none;html=1;whiteSpace=nowrap;align=center;'
                           f'verticalAlign=middle;spacing=0;fontFamily={family};fontColor={ecol};')
            vertex(root, f'edge-{i}-label', edge_value, e_txt_style,
                   (eb[0] - 2.0, eb[1] - 0.5, (eb[2] - eb[0]) + 4.0, (eb[3] - eb[1]) + 1.0))

    for i, note in enumerate(spec.get('annotations', [])):
        style = ('text;strokeColor=none;fillColor=none;html=1;whiteSpace=wrap;'
                 f'align={note.get("align", "center")};fontFamily={family};fontColor={color(note.get("text_color","black"))};')
        vertex(root, f'note-{i}', label_html(f'annotation-{i}', bold=note.get('bold', False)), style, note['box'])

    for i, icon in enumerate(report['icons']):
        x, y, right, bottom = icon['bounds_pt']
        owner = icon.get('node_id')
        nx, ny = nodes[owner]['box'][:2] if owner else (0, 0)
        orig_icon = next((ic for ic in spec.get('icons', []) if ic.get('id') == icon.get('id')), icon)
        if icon.get('vector_icon'):
            vcol = color(orig_icon.get('color', orig_icon.get('stroke_color', connector_color)))
            payload = vector_icon_uri(icon['vector_icon'], vcol)
        elif icon.get('format') == 'vector-svg' or str(orig_icon.get('path', '')).lower().endswith('.svg'):
            svg_text = icon_paths[icon['id']].read_text(encoding='utf-8')
            if 'color' in orig_icon or 'stroke_color' in orig_icon:
                vcol = color(orig_icon.get('color', orig_icon.get('stroke_color', connector_color)))
                svg_text = re.sub(r'currentColor', vcol, svg_text, flags=re.IGNORECASE)
            payload = image_style_uri(svg_text.encode('utf-8'), 'image/svg+xml')
        else:
            payload = image_style_uri(icon_paths[icon['id']].read_bytes(), 'image/png')
        style = f'shape=image;imageAspect=1;image={payload};'
        vertex(root, f'icon-{i}', '', style, (x-nx, y-ny, right-x, bottom-y), parent=native_ids.get(owner, '1'))

    if 'legend' in spec:
        leg = spec['legend']
        lx, ly, lw, lh = leg['box']
        has_frame = leg.get('frame') is True
        if has_frame:
            leg_fill = color(leg.get('fill', '#FFFFFF'))
            leg_stroke = color(leg.get('stroke_color', '#CBD5E1'))
            vertex(root, 'legend-frame', '', f'rounded=1;fillColor={leg_fill};strokeColor={leg_stroke};strokeWidth={line_width};', (lx, ly, lw, lh))
        else:
            vertex(root, 'legend-frame', '', 'rounded=1;fillColor=none;strokeColor=none;', (lx, ly, lw, lh))
        leg_items = leg.get('items', [])
        leg_color = color(leg.get('text_color', '#334155'))
        avail_top = ly
        avail_h = lh
        if 'legend:title' in fonts:
            t_rec = fonts['legend:title']
            ttx, tty, tend_x, tend_y = t_rec['bounds_pt']
            t_style = (f'text;strokeColor=none;fillColor=none;html=1;whiteSpace=nowrap;align=center;'
                       f'verticalAlign=middle;spacing=0;fontFamily={family};fontColor={leg_color};')
            vertex(root, 'legend-title', label_html('legend:title', bold=True), t_style,
                   (lx, tty, lw, tend_y - tty))
            avail_top = tend_y + 2.0
            avail_h = max(1.0, (ly + lh) - avail_top - 2.0)
        if leg_items:
            import math
            text_gap = 5.0
            num_cols = leg.get('columns', len(leg_items))
            num_rows = math.ceil(len(leg_items) / num_cols) if 'columns' in leg else 1
            row_h = avail_h / num_rows
            for idx, it in enumerate(leg_items):
                record = fonts[f'legend:item-{idx}']
                tx, ty, end_x, end_y = record['bounds_pt']
                shape = it.get('shape')
                is_line = it.get('kind') == 'edge' or shape == 'line'
                scol = color(it.get('color', it.get('stroke_color' if is_line else 'fill', '#334E68')))
                s_stroke = color(it.get('stroke_color', scol))
                has_stencil = not is_line and isinstance(shape, str) and shape in SCIENTIFIC_SHAPES
                swatch_w, swatch_h = shape_swatch_size(shape) if has_stencil else (22.0 if is_line else 11.0, 6.5)
                ix = tx - swatch_w - text_gap
                row_idx = idx // num_cols if 'columns' in leg else 0
                iy = avail_top + (row_idx + 0.5) * row_h
                if is_line:
                    raw_arrow = it.get('arrow', 'end')
                    arrow = 'end' if raw_arrow is True else ('none' if raw_arrow is False else raw_arrow)
                    end_arr = 'classic' if arrow in ('end', 'both') else 'none'
                    start_arr = 'classic' if arrow in ('start', 'both') else 'none'
                    dash_str = 'dashed=1;' if it.get('style') == 'dashed' or it.get('border_style') == 'dashed' else ''
                    lw_px = pixels(it.get('line_width_pt', 1.15))
                    l_style = f'edgeStyle=none;endArrow={end_arr};startArrow={start_arr};strokeColor={scol};strokeWidth={lw_px};{dash_str}'
                    cell = ET.SubElement(root, 'mxCell', id=f'legend-swatch-{idx}', value='', edge='1', parent='1', style=l_style)
                    geom = ET.SubElement(cell, 'mxGeometry', relative='1', **{'as': 'geometry'})
                    ET.SubElement(geom, 'mxPoint', x=pixels(ix), y=pixels(iy), **{'as': 'sourcePoint'})
                    ET.SubElement(geom, 'mxPoint', x=pixels(ix + swatch_w), y=pixels(iy), **{'as': 'targetPoint'})
                else:
                    swatch_shape = drawio_stencil(shape) if has_stencil else 'rounded=1;'
                    swatch_style = f'{swatch_shape}fillColor={scol};strokeColor={s_stroke};strokeWidth=0.8;'
                    vertex(root, f'legend-swatch-{idx}', '', swatch_style, (ix, iy - swatch_h / 2, swatch_w, swatch_h))
                text_style = (f'text;strokeColor=none;fillColor=none;html=1;whiteSpace=nowrap;align=left;'
                              f'verticalAlign=middle;spacing=0;fontFamily={family};fontColor={leg_color};')
                vertex(root, f'legend-text-{idx}', label_html(record['id']), text_style,
                       (tx, ty, end_x - tx + 2, end_y - ty))

    ET.indent(file, space='  ')
    ET.ElementTree(file).write(destination, encoding='utf-8', xml_declaration=True)
