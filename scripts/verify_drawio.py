#!/usr/bin/env python3
"""Render a generated Draw.io artifact through a local Desktop installation."""
from __future__ import annotations

import argparse
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


def locate_drawio(explicit):
    if explicit is not None:
        if explicit.is_file():
            return explicit.resolve()
        raise ValueError(f'Draw.io executable was not found at {explicit}')
    for name in ('drawio', 'draw.io', 'draw.io.exe'):
        if command := shutil.which(name):
            return Path(command)
    candidates = [
        Path('/Applications/draw.io.app/Contents/MacOS/draw.io'),
        *(Path(os.environ[key]) / directory / 'draw.io.exe'
          for key, directory in [('ProgramFiles', 'draw.io'), ('LOCALAPPDATA', 'Programs/draw.io')]
          if key in os.environ),
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    raise ValueError('Install the free Draw.io Desktop app or pass --drawio-bin')


def verify_drawio(source, executable, output_dir):
    from PIL import Image

    if source.suffix != '.drawio':
        raise ValueError('Supply a renderer-generated .drawio file')
    source_bytes = source.read_bytes()
    digest = hashlib.sha256(source_bytes).hexdigest()
    receipt = json.loads(source.with_name(source.stem + '-qa.json').read_text(encoding='utf-8'))
    if not receipt.get('passed_geometry_checks') or receipt.get('artifacts', {}).get(source.name) != digest:
        raise ValueError('The Draw.io file must match its successful render receipt')
    output_dir.mkdir(parents=True, exist_ok=True)
    preview = output_dir / (source.stem + '-native-preview.png')
    report = output_dir / (source.stem + '-native-qa.json')
    if any(path.exists() or path.is_symlink() for path in (preview, report)):
        raise ValueError('Use another output directory to preserve the previous native review')

    with TemporaryDirectory(prefix='drawio-native-') as directory:
        scratch = Path(directory)
        snapshot = scratch / source.name
        snapshot.write_bytes(source_bytes)
        exported = scratch / 'preview.png'
        kwargs = {}
        if sys.platform == 'win32':
            startup = subprocess.STARTUPINFO()
            startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startup.wShowWindow = subprocess.SW_HIDE
            kwargs['startupinfo'] = startup
        result = subprocess.run(
            [str(executable), '--export', '--format', 'png', '--output', str(exported), str(snapshot)],
            capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=45, **kwargs)
        if result.returncode or not exported.is_file():
            detail = result.stderr.strip() or result.stdout.strip() or 'no PNG was written'
            raise ValueError(f'Draw.io Desktop export failed: {detail}')
        png = exported.read_bytes()
        with Image.open(BytesIO(png)) as image:
            rgb = image.convert('RGB')
            if all(low == high for low, high in rgb.getextrema()):
                raise ValueError('Draw.io Desktop produced a blank image')
            size = list(image.size)
    evidence = {'status': 'native_rendered', 'source_sha256': digest, 'size_px': size,
                'preview': preview.name, 'visual_review': 'pending human inspection'}
    with preview.open('xb') as handle:
        handle.write(png)
    try:
        with report.open('x', encoding='utf-8') as handle:
            json.dump(evidence, handle, indent=2)
    except OSError:
        preview.unlink()
        raise
    return evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--drawio-bin', type=Path)
    parser.add_argument('--output-dir', type=Path)
    args = parser.parse_args()
    try:
        report = verify_drawio(args.source, locate_drawio(args.drawio_bin), args.output_dir or args.source.parent)
    except (ValueError, OSError, ImportError, subprocess.TimeoutExpired) as error:
        print(f'Cannot verify Draw.io: {error}', file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
