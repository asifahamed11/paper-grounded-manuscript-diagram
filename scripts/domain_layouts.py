"""Deterministic layout builders for sequence, ERD, timeline, mindmap, and Venn diagrams."""
from __future__ import annotations

import copy
import math
import re
from typing import Any, Dict, List, Optional, Tuple


DOMAIN_MODES = {'sequence', 'erd', 'timeline', 'venn', 'mindmap'}


def _copy_base(method: dict) -> dict:
    spec = {
        'title': method['title'],
        'canvas': copy.deepcopy(method.get('canvas', {'width_pt': 515.0, 'font_pt': 9.0, 'min_font_pt': 7.5})),
        'style': copy.deepcopy(method.get('style', {'theme': 'okabe-ito'})),
        'nodes': [],
        'edges': [],
        'annotations': [],
        'dividers': [],
    }
    if 'theme' not in spec['style']:
        spec['style']['theme'] = 'okabe-ito'
    for key in ('description', 'sources', 'figure_contract', 'design_review', 'legend', 'icons'):
        if key in method:
            spec[key] = copy.deepcopy(method[key])
    return spec


def parse_sql_ddl(sql_text: str) -> Tuple[List[dict], List[dict]]:
    """Parse CREATE TABLE SQL DDL into ERD entities and foreign-key relationships."""
    entities = []
    relationships = []
    table_pattern = re.compile(
        r'CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?[`"\[]?(\w+)[`"\]]?\s*\((.*?)\)\s*;',
        re.IGNORECASE | re.DOTALL,
    )
    for match in table_pattern.finditer(sql_text):
        tname = match.group(1)
        body = match.group(2)
        cols = []
        pks = set()
        raw_lines = [line.strip().rstrip(',') for line in re.split(r',\s*(?![^()]*\))', body.strip()) if line.strip()]
        for raw in raw_lines:
            up = raw.upper()
            pk_match = re.match(r'^PRIMARY\s+KEY\s*\(([^)]+)\)', raw, re.IGNORECASE)
            if pk_match:
                for p in pk_match.group(1).split(','):
                    pks.add(p.strip(' `"[]'))
                continue
            fk_match = re.match(
                r'^(?:CONSTRAINT\s+\S+\s+)?FOREIGN\s+KEY\s*\(([^)]+)\)\s+REFERENCES\s+[`"\[]?(\w+)[`"\]]?\s*\(([^)]+)\)',
                raw, re.IGNORECASE,
            )
            if fk_match:
                fk_col = fk_match.group(1).strip(' `"[]')
                ref_tbl = fk_match.group(2)
                for col in cols:
                    if col['name'] == fk_col:
                        col['fk'] = True
                relationships.append({
                    'from': ref_tbl, 'to': tname,
                    'from_card': 'er_mand_one', 'to_card': 'er_zero_many',
                    'label': fk_col,
                })
                continue
            if re.match(r'^(?:UNIQUE|CHECK|CONSTRAINT|INDEX|KEY)\b', up):
                continue
            parts = raw.split()
            if len(parts) >= 2:
                cname = parts[0].strip(' `"[]')
                ctype = parts[1].upper()
                is_pk = 'PRIMARY KEY' in up
                is_fk = False
                ref_inline = re.search(r'REFERENCES\s+[`"\[]?(\w+)[`"\]]?', raw, re.IGNORECASE)
                if ref_inline:
                    is_fk = True
                    relationships.append({
                        'from': ref_inline.group(1), 'to': tname,
                        'from_card': 'er_mand_one', 'to_card': 'er_zero_many',
                        'label': cname,
                    })
                cols.append({'name': cname, 'type': ctype, 'pk': is_pk, 'fk': is_fk})
        for col in cols:
            if col['name'] in pks:
                col['pk'] = True
        entities.append({'id': tname, 'name': tname, 'columns': cols})
    return entities, relationships


def build_sequence_diagram(method: dict) -> dict:
    """Deterministic sequence layout with top lifelines, activation bars, sync/reply/self-call arrows."""
    participants = method.get('participants')
    messages = method.get('messages', [])
    if not isinstance(participants, list) or len(participants) < 2:
        raise ValueError('Sequence mode requires at least two participants')
    spec = _copy_base(method)
    canvas = spec['canvas']
    width = float(canvas.get('width_pt', 515.0))
    margin = 16.0
    n_p = len(participants)
    usable = width - 2 * margin
    col_step = usable / max(1, n_p - 1) if n_p > 1 else usable
    box_w = min(108.0, max(68.0, usable / max(1, n_p) - 18.0))
    xs = [margin + box_w / 2 + i * ((usable - box_w) / max(1, n_p - 1)) for i in range(n_p)]
    hdr_y, hdr_h = 14.0, 30.0
    step_h = float(method.get('step_height_pt', 34.0))
    top_msg_y = hdr_y + hdr_h + 24.0
    total_h = max(140.0, top_msg_y + max(1, len(messages)) * step_h + 18.0)
    canvas['width_pt'] = width
    canvas['height_pt'] = total_h

    p_map: Dict[str, int] = {}
    role_fills = {'actor': ('#F7D994', '#D55E00'), 'database': ('#BCE0F2', '#0072B2'),
                  'external': ('#EED0E0', '#B25287'), 'component': ('#D6EEFA', '#0072B2')}
    cyc = [('#BCE0F2', '#0072B2'), ('#F7D994', '#D55E00'), ('#B3E6D8', '#009E73'), ('#EED0E0', '#B25287')]

    for idx, part in enumerate(participants):
        pid = part['id']
        p_map[pid] = idx
        cx = xs[idx]
        default_fill, default_stroke = role_fills.get(part.get('kind', ''), cyc[idx % len(cyc)])
        node = {
            'id': pid,
            'shape': 'lifeline',
            'box': [round(cx - box_w / 2, 2), hdr_y, round(box_w, 2), hdr_h],
            'lifeline_height_pt': round(total_h - hdr_y - 12.0, 2),
            'label': part['label'],
            'bold': True,
            'fill': part.get('fill', default_fill),
            'stroke_color': part.get('stroke_color', default_stroke),
            'source_refs': part.get('source_refs', []),
        }
        if 'detail' in part:
            node['detail'] = part['detail']
        spec['nodes'].append(node)

    for m_idx, msg in enumerate(messages):
        src_id, dst_id = msg['from'], msg['to']
        if src_id not in p_map or dst_id not in p_map:
            raise ValueError(f'Sequence message {m_idx} references unknown participant')
        my = top_msg_y + m_idx * step_h
        si, di = p_map[src_id], p_map[dst_id]
        kind = msg.get('kind', 'sync')
        is_reply = kind == 'reply'
        is_async = kind == 'async'
        edge_style = 'dashed' if (is_reply or is_async) else 'solid'
        end_marker = 'open_arrow' if (is_reply or is_async) else 'solid_arrow'
        meaning = msg.get('meaning') or ('Sequence return or asynchronous message' if edge_style == 'dashed' else None)

        if si == di:
            # Self-call loop on the right (or left if near canvas right margin)
            cx = xs[si]
            loop_w = 24.0
            loop_h = step_h * 0.52
            right_avail = width - 8.0 - (cx + loop_w + 4.0)
            flip_left = right_avail < 48.0
            lx = cx - loop_w if flip_left else cx + loop_w
            pts = [[cx, my - loop_h * 0.3], [lx, my - loop_h * 0.3],
                   [lx, my + loop_h * 0.4], [cx, my + loop_h * 0.4]]
            edge = {
                'id': msg.get('id', f'm-{m_idx}'),
                'from': src_id, 'to': dst_id,
                'points': [[round(a, 2), round(b, 2)] for a, b in pts],
                'style': edge_style, 'end_marker': end_marker,
                'source_refs': msg.get('source_refs', []),
            }
            if msg.get('label'):
                if flip_left:
                    ann_w = min(84.0, max(44.0, lx - 12.0))
                    ann_x = max(8.0, lx - ann_w - 4.0)
                else:
                    ann_w = min(96.0, right_avail)
                    ann_x = lx + 4.0
                self_label = f'{m_idx + 1}. {msg["label"]}' if method.get('numbered', True) else msg['label']
                spec['annotations'].append({
                    'box': [round(ann_x, 2), round(my - 8.0, 2), round(ann_w, 2), 16.0],
                    'label': self_label, 'align': 'left', 'font_pt': max(float(canvas.get('min_font_pt', 7.5)), float(canvas.get('font_pt', 9)) - 1.0),
                    'padding_pt': 1, 'role': 'presentation',
                })
            if meaning:
                edge['meaning'] = meaning
            spec['edges'].append(edge)
            continue

        x0, x1 = xs[si], xs[di]
        from_node_id, to_node_id = src_id, dst_id
        # Optional narrow activation box when `activate` is true on target
        if msg.get('activate'):
            act_id = f'act-{dst_id}-{m_idx}'
            act_w = 8.0
            act_h = max(18.0, step_h * 0.72)
            spec['nodes'].append({
                'id': act_id,
                'shape': 'activation',
                'owner': dst_id,
                'box': [round(x1 - act_w / 2, 2), round(my - 4.0, 2), act_w, round(act_h, 2)],
                'label': ' ',
                'fill': '#B3E6D8' if not is_reply else '#F7D994',
                'stroke_color': '#009E73' if not is_reply else '#D55E00',
                'source_refs': msg.get('source_refs', []),
            })
            x1 = x1 - act_w / 2 if x0 < x1 else x1 + act_w / 2
            to_node_id = act_id

        edge = {
            'id': msg.get('id', f'm-{m_idx}'),
            'from': from_node_id, 'to': to_node_id,
            'points': [[round(x0, 2), round(my, 2)], [round(x1, 2), round(my, 2)]],
            'style': edge_style, 'end_marker': end_marker,
            'source_refs': msg.get('source_refs', []),
        }
        if msg.get('label'):
            mid_x = (x0 + x1) / 2
            span_w = max(54.0, abs(x1 - x0) - 18.0)
            spec['annotations'].append({
                'box': [round(mid_x - span_w / 2, 2), round(my - 14.5, 2), round(span_w, 2), 12.0],
                'label': f'{m_idx + 1}. {msg["label"]}' if method.get('numbered', True) else msg['label'],
                'font_pt': max(float(canvas.get('min_font_pt', 7.5)), float(canvas.get('font_pt', 9)) - 1.2),
                'padding_pt': 1,
                'text_color': '#0F172A',
                'source_refs': msg.get('source_refs', []),
            })
        if meaning:
            edge['meaning'] = meaning
        spec['edges'].append(edge)

    return spec


def build_erd_diagram(method: dict) -> dict:
    """Lay out database entity compartment tables with Crow's Foot cardinalities."""
    if isinstance(method.get('sql'), str) and method['sql'].strip():
        entities, rels = parse_sql_ddl(method['sql'])
        if 'relationships' in method:
            rels = method['relationships']
    else:
        entities = method.get('entities', [])
        rels = method.get('relationships', [])
    if not entities:
        raise ValueError('ERD mode requires entities list or sql DDL string')

    spec = _copy_base(method)
    canvas = spec['canvas']
    width = float(canvas.get('width_pt', 515.0))
    cols_n = int(method.get('columns', 2 if len(entities) <= 4 else 3))
    cols_n = max(1, min(cols_n, len(entities)))
    margin_x = 16.0
    max_lbl = max([len(str(r.get('label', ''))) for r in rels], default=0)
    gap_x = max(72.0, min(104.0, max_lbl * 5.6 + 24.0)) if cols_n > 1 else 46.0
    gap_y = 42.0 if max_lbl else 34.0
    tbl_w = (width - 2 * margin_x - (cols_n - 1) * gap_x) / cols_n

    # Compute row heights dynamically by column count
    tbl_heights = []
    tbl_sections = []
    for ent in entities:
        col_lines = []
        for col in ent.get('columns', []):
            tags = []
            if col.get('pk'):
                tags.append('PK')
            if col.get('fk'):
                tags.append('FK')
            prefix = f"[{'/'.join(tags)}] " if tags else ''
            ctype = f" : {col['type']}" if col.get('type') else ''
            col_lines.append(f"{prefix}{col['name']}{ctype}")
        sec = '\n'.join(col_lines) if col_lines else 'id : UUID'
        tbl_sections.append(sec)
        n_lines = max(1, len(sec.splitlines()))
        tbl_heights.append(24.0 + n_lines * 13.0 + 12.0)

    rows_n = math.ceil(len(entities) / cols_n)
    row_y = 14.0
    node_lookup: Dict[str, List[float]] = {}
    erd_hdrs = [('#BCE0F2', '#0072B2'), ('#B3E6D8', '#009E73'), ('#F7D994', '#D55E00'), ('#EED0E0', '#B25287')]
    for r in range(rows_n):
        row_slice = list(range(r * cols_n, min(len(entities), (r + 1) * cols_n)))
        row_h = max(tbl_heights[i] for i in row_slice)
        for c_i, idx in enumerate(row_slice):
            ent = entities[idx]
            eid = ent['id']
            x = margin_x + c_i * (tbl_w + gap_x)
            h = tbl_heights[idx]
            box = [round(x, 2), round(row_y, 2), round(tbl_w, 2), round(h, 2)]
            node_lookup[eid] = box
            hfc, hsc = erd_hdrs[idx % len(erd_hdrs)]
            spec['nodes'].append({
                'id': eid,
                'shape': 'compartment',
                'box': box,
                'label': ent.get('name', eid),
                'sections': [tbl_sections[idx]],
                'align': 'left',
                'header_fill': ent.get('header_fill', hfc),
                'fill': ent.get('fill', '#FFFFFF'),
                'stroke_color': ent.get('stroke_color', hsc),
                'title_height_pt': 21.0,
                'padding_pt': 5,
                'detail_font_pt': float(canvas.get('min_font_pt', 7.5)),
                'source_refs': ent.get('source_refs', []),
            })
        row_y += row_h + gap_y

    canvas['width_pt'] = width
    canvas['height_pt'] = max(140.0, round(row_y - gap_y + 18.0, 2))

    for idx, rel in enumerate(rels):
        f_id, t_id = rel['from'], rel['to']
        if f_id not in node_lookup or t_id not in node_lookup:
            raise ValueError(f'ERD relationship {idx} references unknown entity')
        fb, tb = node_lookup[f_id], node_lookup[t_id]
        fx_c, fy_c = fb[0] + fb[2] / 2, fb[1] + fb[3] / 2
        tx_c, ty_c = tb[0] + tb[2] / 2, tb[1] + tb[3] / 2
        # Offset port slightly per relationship index when sharing sides
        offset = ((idx % 3) - 1) * 8.0
        if abs(fx_c - tx_c) >= abs(fy_c - ty_c):
            ov_y0 = max(fb[1] + 22.0, tb[1] + 22.0)
            ov_y1 = min(fb[1] + fb[3] - 6.0, tb[1] + tb[3] - 6.0)
            if ov_y0 <= ov_y1:
                y_share = min(ov_y1, max(ov_y0, (ov_y0 + ov_y1) / 2 + offset))
                y0, y1 = y_share, y_share
            else:
                y0 = min(fb[1] + fb[3] - 8, max(fb[1] + 24, fy_c + offset))
                y1 = min(tb[1] + tb[3] - 8, max(tb[1] + 24, ty_c + offset))
            if fx_c < tx_c:
                p0, p1 = [fb[0] + fb[2], y0], [tb[0], y1]
            else:
                p0, p1 = [fb[0], y0], [tb[0] + tb[2], y1]
            mid_x = (p0[0] + p1[0]) / 2
            pts = [p0, [mid_x, p0[1]], [mid_x, p1[1]], p1] if abs(p0[1] - p1[1]) > 0.5 else [p0, p1]
        else:
            ov_x0 = max(fb[0] + 10.0, tb[0] + 10.0)
            ov_x1 = min(fb[0] + fb[2] - 10.0, tb[0] + tb[2] - 10.0)
            if ov_x0 <= ov_x1:
                x_share = min(ov_x1, max(ov_x0, (ov_x0 + ov_x1) / 2 + offset))
                x0, x1 = x_share, x_share
            else:
                x0, x1 = fx_c + offset, tx_c + offset
            if fy_c < ty_c:
                p0, p1 = [x0, fb[1] + fb[3]], [x1, tb[1]]
            else:
                p0, p1 = [x0, fb[1]], [x1, tb[1] + tb[3]]
            mid_y = (p0[1] + p1[1]) / 2
            pts = [p0, [p0[0], mid_y], [p1[0], mid_y], p1] if abs(p0[0] - p1[0]) > 0.5 else [p0, p1]

        edge = {
            'id': rel.get('id', f'rel-{idx}'),
            'from': f_id, 'to': t_id,
            'points': [[round(a, 2), round(b, 2)] for a, b in pts],
            'style': rel.get('style', 'solid'),
            'start_marker': rel.get('from_card', 'er_mand_one'),
            'end_marker': rel.get('to_card', 'er_zero_many'),
            'source_refs': rel.get('source_refs', []),
        }
        if rel.get('label'):
            edge['label'] = rel['label']
        if edge['style'] == 'dashed' and 'meaning' not in edge:
            edge['meaning'] = 'Non-identifying foreign-key relationship'
        spec['edges'].append(edge)

    return spec


def build_timeline_diagram(method: dict) -> dict:
    """Lay out calibrated multi-track study timeline / Gantt phases and milestone pins."""
    phases = method.get('phases', [])
    milestones = method.get('milestones', [])
    if not phases and not milestones:
        raise ValueError('Timeline mode requires phases or milestones')
    spec = _copy_base(method)
    canvas = spec['canvas']
    width = float(canvas.get('width_pt', 515.0))
    t_min = float(method.get('start', min([p['start'] for p in phases] + [m['time'] for m in milestones])))
    t_max = float(method.get('end', max([p['end'] for p in phases] + [m['time'] for m in milestones])))
    t_span = max(1e-6, t_max - t_min)

    label_col_w = float(method.get('track_label_width_pt', 96.0))
    plot_x0 = label_col_w + 14.0
    plot_w = width - plot_x0 - 16.0

    def map_x(t: float) -> float:
        return plot_x0 + ((t - t_min) / t_span) * plot_w

    tracks = list(dict.fromkeys([p.get('track', 'Phase') for p in phases])) or ['Schedule']
    row_h = 34.0
    top_y = 44.0 if milestones else 16.0
    palette = [('#BCE0F2', '#0072B2'), ('#B3E6D8', '#009E73'), ('#F7D994', '#D55E00'), ('#EED0E0', '#B25287')]

    for m_idx, ms in enumerate(milestones):
        mx = map_x(float(ms['time']))
        mw = min(84.0, max(52.0, len(ms['label']) * 4.8 + 14.0))
        spec['nodes'].append({
            'id': ms.get('id', f'ms-{m_idx}'),
            'shape': 'event',
            'box': [round(max(plot_x0 - mw / 2, min(width - mw - 6, mx - mw / 2)), 2), 10.0, round(mw, 2), 26.0],
            'label': ms['label'],
            'fill': ms.get('fill', '#FAF082'),
            'stroke_color': ms.get('stroke_color', '#D55E00'),
            'bold': True,
            'font_pt': max(float(canvas.get('min_font_pt', 7.5)), float(canvas.get('font_pt', 9)) - 1.2),
            'source_refs': ms.get('source_refs', []),
        })

    for t_idx, tname in enumerate(tracks):
        ty = top_y + t_idx * row_h
        spec['annotations'].append({
            'box': [10.0, round(ty + 4.0, 2), round(label_col_w, 2), 20.0],
            'label': tname,
            'align': 'left',
            'bold': True,
            'font_pt': max(float(canvas.get('min_font_pt', 7.5)), float(canvas.get('font_pt', 9)) - 0.5),
            'padding_pt': 2,
            'role': 'presentation',
        })
        track_phases = [p for p in phases if p.get('track', 'Phase') == tname]
        fc, sc = palette[t_idx % len(palette)]
        for p_idx, ph in enumerate(track_phases):
            px0 = map_x(float(ph['start']))
            px1 = map_x(float(ph['end']))
            pw = max(24.0, px1 - px0)
            bar = {
                'id': ph.get('id', f'phase-{t_idx}-{p_idx}'),
                'shape': 'timeline_bar',
                'box': [round(px0, 2), round(ty + 2.0, 2), round(pw, 2), 24.0],
                'label': ph['label'],
                'fill': ph.get('fill', fc),
                'stroke_color': ph.get('stroke_color', sc),
                'bold': True,
                'font_pt': max(float(canvas.get('min_font_pt', 7.5)), float(canvas.get('font_pt', 9)) - 1.0),
                'source_refs': ph.get('source_refs', []),
            }
            if 'detail' in ph:
                bar['detail'] = ph['detail']
            spec['nodes'].append(bar)

    axis_y = top_y + len(tracks) * row_h + 6.0
    spec['dividers'].append({'box': [round(plot_x0, 2), round(axis_y, 2), round(plot_w, 2), 0.9], 'color': '#64748B'})
    ticks = method.get('ticks') or [t_min + i * (t_span / 4) for i in range(5)]
    for tk in ticks:
        if isinstance(tk, dict):
            tv, tl = float(tk['value']), str(tk['label'])
        else:
            tv, tl = float(tk), (str(int(tk)) if float(tk).is_integer() else f'{tk:g}')
        tx = map_x(tv)
        spec['dividers'].append({'box': [round(tx - 0.4, 2), round(axis_y - 2.5, 2), 0.8, 5.0], 'color': '#64748B'})
        spec['annotations'].append({
            'box': [round(max(8.0, min(width - 46.0, tx - 22.0)), 2), round(axis_y + 4.0, 2), 44.0, 14.0],
            'label': tl, 'font_pt': float(canvas.get('min_font_pt', 7.5)),
            'padding_pt': 1, 'text_color': '#475569', 'role': 'presentation',
        })

    canvas['width_pt'] = width
    canvas['height_pt'] = round(axis_y + 26.0, 2)
    return spec


def build_venn_diagram(method: dict) -> dict:
    """Lay out translucent overlapping 2-set or 3-set Venn diagrams with region annotations."""
    sets = method.get('sets', [])
    if len(sets) not in (2, 3):
        raise ValueError('Venn mode currently supports 2 or 3 sets')
    spec = _copy_base(method)
    canvas = spec['canvas']
    width = float(canvas.get('width_pt', 380.0))
    height = float(canvas.get('height_pt', 260.0 if len(sets) == 3 else 210.0))
    canvas['width_pt'] = width
    canvas['height_pt'] = height
    palette = [('#56B4E9', '#0072B2'), ('#009E73', '#009E73'), ('#E69F00', '#D55E00')]

    if len(sets) == 2:
        d = min(width * 0.42, height * 0.68, 145.0)
        cx0, cx1 = width / 2 - d * 0.32, width / 2 + d * 0.32
        cy = height * 0.54
        centers = [(cx0, cy), (cx1, cy)]
        label_offsets = [(-d * 0.16, 0.0), (d * 0.16, 0.0)]
    else:
        d = min(width * 0.36, height * 0.48, 128.0)
        cx = width / 2
        centers = [(cx - d * 0.30, height * 0.44), (cx + d * 0.30, height * 0.44), (cx, height * 0.66)]
        label_offsets = [(-d * 0.18, -d * 0.12), (d * 0.18, -d * 0.12), (0.0, d * 0.21)]

    for idx, (s, (cx, cy), (ox, oy)) in enumerate(zip(sets, centers, label_offsets)):
        fc, sc = palette[idx % len(palette)]
        spec['nodes'].append({
            'id': s.get('id', f'set-{idx}'),
            'shape': 'latent',
            'box': [round(cx - d / 2, 2), round(cy - d / 2, 2), round(d, 2), round(d, 2)],
            'label': ' ',
            'fill': s.get('fill', fc),
            'stroke_color': s.get('stroke_color', sc),
            'fill_alpha': 0.38,
            'overlap_allowed': True,
            'source_refs': s.get('source_refs', []),
        })
        spec['annotations'].append({
            'box': [round(cx + ox - 36, 2), round(cy + oy - 12, 2), 72.0, 24.0],
            'label': s['label'],
            'bold': True,
            'font_pt': max(float(canvas.get('min_font_pt', 7.5)), float(canvas.get('font_pt', 9)) - 0.5),
            'padding_pt': 1,
            'source_refs': s.get('source_refs', []),
        })

    if method.get('intersection_label'):
        iy = (sum(c[1] for c in centers) / len(centers)) + (d * 0.045 if len(sets) == 3 else 0.0)
        spec['annotations'].append({
            'box': [round(width / 2 - 36, 2), round(iy - 11, 2), 72.0, 22.0],
            'label': method['intersection_label'],
            'bold': True,
            'font_pt': float(canvas.get('min_font_pt', 7.5)),
            'padding_pt': 1,
            'text_color': '#0F172A',
            'source_refs': method.get('intersection_source_refs', []),
        })
    return spec


def build_mindmap_diagram(method: dict) -> dict:
    """Lay out balanced curved Bezier mind-map branches radially on left and right."""
    root = method.get('root')
    branches = method.get('branches', [])
    if not isinstance(root, dict) or not branches:
        raise ValueError('Mindmap mode requires root dict and nonempty branches list')
    spec = _copy_base(method)
    canvas = spec['canvas']
    width = float(canvas.get('width_pt', 515.0))
    palette = [('#BCE0F2', '#0072B2'), ('#B3E6D8', '#009E73'), ('#F7D994', '#D55E00'), ('#EED0E0', '#B25287')]
    leaf_tints = ['#EDF7FC', '#EAF7F3', '#FDF3DE', '#F9EEF4']

    left_b = [b for i, b in enumerate(branches) if (b.get('side') == 'left') or ('side' not in b and i % 2 == 1)]
    right_b = [b for i, b in enumerate(branches) if (b.get('side') == 'right') or ('side' not in b and i % 2 == 0)]

    def count_leaves(blist):
        return sum(max(1, len(b.get('children', []))) for b in blist)

    max_rows = max(1, count_leaves(left_b), count_leaves(right_b))
    row_step = 36.0
    height = max(170.0, max_rows * row_step + 32.0)
    canvas['width_pt'] = width
    canvas['height_pt'] = height

    margin = 10.0
    half = width / 2.0 - margin
    has_leaves = any(b.get('children') for b in branches)
    rw = round(min(92.0, half * 0.34), 2)
    gap1 = 20.0
    gap2 = 14.0 if has_leaves else 0.0
    rem = max(72.0, half - rw / 2.0 - gap1 - gap2)
    bw = round(min(88.0, rem * 0.50 if has_leaves else rem), 2)
    cw = round(max(62.0, rem - bw), 2) if has_leaves else 0.0
    rh = 40.0
    rx, ry = width / 2 - rw / 2, height / 2 - rh / 2
    spec['nodes'].append({
        'id': root.get('id', 'root'),
        'shape': 'terminator',
        'box': [round(rx, 2), round(ry, 2), rw, rh],
        'label': root['label'],
        'bold': True,
        'fill': root.get('fill', '#FAF082'),
        'stroke_color': root.get('stroke_color', '#D55E00'),
        'source_refs': root.get('source_refs', []),
    })

    def place_side(side_branches, direction: int, offset_color: int = 0):
        total_units = sum(max(1, len(b.get('children', []))) for b in side_branches)
        cur_y = (height - total_units * row_step) / 2 + 4.0
        for b_idx, br in enumerate(side_branches):
            ci = (b_idx + offset_color) % len(palette)
            fc, sc = palette[ci]
            lfc = leaf_tints[ci]
            children = br.get('children', [])
            span_units = max(1, len(children))
            b_mid_y = cur_y + (span_units * row_step) / 2 - 14.0
            bh = 28.0
            bx = (rx + rw + gap1) if direction > 0 else (rx - gap1 - bw)
            bid = br.get('id', f'br-{direction}-{b_idx}')
            spec['nodes'].append({
                'id': bid,
                'shape': 'layer',
                'box': [round(bx, 2), round(b_mid_y, 2), bw, bh],
                'label': br['label'],
                'bold': True,
                'fill': br.get('fill', fc),
                'stroke_color': br.get('stroke_color', sc),
                'font_pt': max(7.5, canvas.get('font_pt', 9) - 1.0),
                'source_refs': br.get('source_refs', []),
            })
            r_port_x = rx + rw if direction > 0 else rx
            b_port_x = bx if direction > 0 else bx + bw
            spec['edges'].append({
                'id': f'e-root-{bid}',
                'from': root.get('id', 'root'), 'to': bid,
                'points': [[round(r_port_x, 2), round(ry + rh / 2, 2)], [round(b_port_x, 2), round(b_mid_y + bh / 2, 2)]],
                'curved': -10.0 * direction if (b_mid_y + bh / 2) < (ry + rh / 2) else 10.0 * direction,
                'color': sc,
                'arrow': 'none',
                'source_refs': br.get('source_refs', []),
            })
            for c_idx, ch in enumerate(children):
                ch_obj = ch if isinstance(ch, dict) else {'label': str(ch)}
                cy = cur_y + c_idx * row_step + 4.0
                ch_h = 26.0
                cx = (bx + bw + gap2) if direction > 0 else (bx - gap2 - cw)
                cid = ch_obj.get('id', f'{bid}-c{c_idx}')
                spec['nodes'].append({
                    'id': cid,
                    'shape': 'process',
                    'box': [round(cx, 2), round(cy, 2), cw, ch_h],
                    'label': ch_obj['label'],
                    'fill': ch_obj.get('fill', lfc),
                    'stroke_color': sc,
                    'font_pt': float(canvas.get('min_font_pt', 7.5)),
                    'source_refs': ch_obj.get('source_refs', br.get('source_refs', [])),
                })
                b_out_x = bx + bw if direction > 0 else bx
                c_in_x = cx if direction > 0 else cx + cw
                spec['edges'].append({
                    'id': f'e-{bid}-{cid}',
                    'from': bid, 'to': cid,
                    'points': [[round(b_out_x, 2), round(b_mid_y + bh / 2, 2)], [round(c_in_x, 2), round(cy + ch_h / 2, 2)]],
                    'curved': 8.0 * direction,
                    'color': sc,
                    'arrow': 'none',
                    'source_refs': ch_obj.get('source_refs', br.get('source_refs', [])),
                })
            cur_y += span_units * row_step

    if right_b:
        place_side(right_b, 1, 0)
    if left_b:
        place_side(left_b, -1, 1)
    return spec


def build_domain_diagram(method: dict) -> Optional[dict]:
    mode = method.get('mode') or method.get('diagram_type')
    if mode not in DOMAIN_MODES:
        return None
    if mode == 'sequence':
        return build_sequence_diagram(method)
    if mode == 'erd':
        return build_erd_diagram(method)
    if mode == 'timeline':
        return build_timeline_diagram(method)
    if mode == 'venn':
        return build_venn_diagram(method)
    if mode == 'mindmap':
        return build_mindmap_diagram(method)
    return None
