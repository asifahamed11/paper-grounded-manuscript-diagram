#!/usr/bin/env python3
"""Zero-key scientific SVG fetcher (Bioicons CC0/MIT/BSD) and optional RDKit SMILES-to-SVG helper."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
import urllib.parse
import urllib.request
from typing import Any, Callable, Dict, Iterable, List, Optional

try:
    from . import vector_icons
except ImportError:
    try:
        from scripts import vector_icons
    except ImportError:
        import vector_icons


BIOICONS_BASE = 'https://raw.githubusercontent.com/duerrsimon/bioicons/main/static/icons'
BIOICONS_INDEX_URL = f'{BIOICONS_BASE}/icons.json'

PERMISSIVE_LICENSES = {'cc-0', 'cc0', 'mit', 'bsd', 'bsd-3', 'public-domain', 'public domain'}
ATTRIBUTION_LICENSES = {'cc-by', 'cc-by-3.0', 'cc-by-4.0'}


def normalize_license(license_name: str) -> str:
    return re.sub(r'[\s_]+', '-', str(license_name or '').strip().lower())


def is_license_allowed(license_name: str, *, allow_ccby: bool = False) -> bool:
    norm = normalize_license(license_name)
    if norm in PERMISSIVE_LICENSES:
        return True
    if allow_ccby and norm in ATTRIBUTION_LICENSES:
        return True
    return False


def build_bioicon_url(entry: Dict[str, Any], *, base_url: str = BIOICONS_BASE) -> str:
    lic = str(entry['license']).strip()
    cat = str(entry['category']).strip()
    author_slug = str(entry['author']).strip().replace(' ', '_')
    name = str(entry['name']).strip()
    return (
        f"{base_url.rstrip('/')}/"
        f"{urllib.parse.quote(lic)}/"
        f"{urllib.parse.quote(cat)}/"
        f"{urllib.parse.quote(author_slug)}/"
        f"{urllib.parse.quote(name)}.svg"
    )


def _default_fetch_bytes(url: str, timeout: float = 15.0) -> bytes:
    req = urllib.request.Request(url, headers={'User-Agent': 'paper-grounded-manuscript-diagram/1.0'})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def search_bioicons(
    query: str,
    *,
    category: Optional[str] = None,
    allow_ccby: bool = False,
    limit: int = 10,
    index_url: str = BIOICONS_INDEX_URL,
    fetcher: Callable[[str], bytes] = _default_fetch_bytes,
) -> List[Dict[str, Any]]:
    raw = fetcher(index_url)
    catalog = json.loads(raw.decode('utf-8'))
    if not isinstance(catalog, list):
        raise ValueError('Bioicons index must be a JSON array')

    terms = [t.lower() for t in re.split(r'\s+', query.strip()) if t]
    cat_filter = category.strip().lower() if category else None
    matches: List[Dict[str, Any]] = []
    for entry in catalog:
        if not isinstance(entry, dict):
            continue
        if not is_license_allowed(entry.get('license', ''), allow_ccby=allow_ccby):
            continue
        entry_cat = str(entry.get('category', ''))
        if cat_filter and cat_filter not in entry_cat.lower():
            continue
        hay = f"{entry.get('name', '')} {entry_cat} {entry.get('author', '')}".lower()
        if all(t in hay for t in terms):
            enriched = dict(entry)
            enriched['url'] = build_bioicon_url(entry)
            matches.append(enriched)
            if len(matches) >= limit:
                break
    return matches


def _safe_filename(name: str) -> str:
    cleaned = re.sub(r'[^A-Za-z0-9._-]+', '_', name.strip()).strip('._')
    return cleaned or 'icon'


def download_bioicons(
    entries: Iterable[Dict[str, Any]],
    output_dir: str | Path,
    *,
    fetcher: Callable[[str], bytes] = _default_fetch_bytes,
) -> Dict[str, Any]:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    saved: List[Dict[str, Any]] = []
    rejected: List[Dict[str, Any]] = []
    attributions: List[str] = []

    for entry in entries:
        url = entry.get('url') or build_bioicon_url(entry)
        stem = _safe_filename(entry['name'])
        target = out / f'{stem}.svg'
        svg_bytes = fetcher(url)
        target.write_bytes(svg_bytes)
        try:
            vector_icons.load_local_svg(target)
        except Exception as exc:
            target.unlink(missing_ok=True)
            rejected.append({'name': entry['name'], 'url': url, 'reason': str(exc)})
            continue

        record = {
            'name': entry['name'],
            'category': entry.get('category', ''),
            'license': entry.get('license', ''),
            'author': entry.get('author', ''),
            'url': url,
            'file': str(target),
        }
        saved.append(record)
        if normalize_license(entry.get('license', '')) in ATTRIBUTION_LICENSES:
            attributions.append(
                f"- **{entry['name']}** (`{target.name}`): by {entry.get('author', 'Unknown')} "
                f"({entry.get('license')}) — {url}"
            )

    if attributions:
        attr_path = out / 'attribution.md'
        header = '# Icon Attributions\n\nIcons licensed under CC-BY require figure/caption or repository attribution:\n\n'
        existing = attr_path.read_text(encoding='utf-8') if attr_path.is_file() else header
        attr_path.write_text(existing.rstrip() + '\n' + '\n'.join(attributions) + '\n', encoding='utf-8')

    manifest_path = out / 'bioicons_manifest.json'
    manifest_path.write_text(json.dumps({'saved': saved, 'rejected': rejected}, indent=2), encoding='utf-8')
    return {'saved': saved, 'rejected': rejected, 'manifest': str(manifest_path)}


def smiles_to_svg(
    smiles: str,
    out_path: str | Path,
    *,
    width: int = 240,
    height: int = 180,
) -> Path:
    """Generate a clean transparent 2D molecular structure SVG from SMILES using RDKit (if installed)."""
    try:
        from rdkit import Chem
        from rdkit.Chem.Draw import rdMolDraw2D
    except ImportError as exc:
        raise RuntimeError('Optional package rdkit is required for smiles_to_svg (pip install rdkit)') from exc

    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f'Invalid SMILES string: {smiles!r}')
    drawer = rdMolDraw2D.MolDraw2DSVG(width, height)
    opts = drawer.drawOptions()
    opts.clearBackground = False
    drawer.DrawMolecule(mol)
    drawer.FinishDrawing()
    svg_text = drawer.GetDrawingText()

    target = Path(out_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(svg_text, encoding='utf-8')
    vector_icons.load_local_svg(target)
    return target


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description='Search and download permissive scientific SVGs from Bioicons.')
    parser.add_argument('query', help='Space-separated search keywords (e.g. "dna polymerase" or "mitochondria")')
    parser.add_argument('--category', help='Optional category substring filter (e.g. Cell_biology, Chemistry)')
    parser.add_argument('--limit', type=int, default=8, help='Maximum matches to list or download')
    parser.add_argument('--allow-ccby', action='store_true', help='Include CC-BY icons and write attribution.md')
    parser.add_argument('--output-dir', type=Path, help='Save matching SVGs to this directory')
    parser.add_argument('--list-only', action='store_true', help='Print matches without downloading files')
    args = parser.parse_args(argv)

    matches = search_bioicons(
        args.query,
        category=args.category,
        allow_ccby=args.allow_ccby,
        limit=args.limit,
    )
    if args.list_only or not args.output_dir:
        print(json.dumps({'count': len(matches), 'matches': matches}, indent=2))
        return 0

    result = download_bioicons(matches, args.output_dir)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
