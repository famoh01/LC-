#!/usr/bin/env python3
"""Build an immutable patch snapshot from an already-vetted Windows client directory."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile

RESERVED = re.compile(r'^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?$', re.I)

def valid_path(path):
    if len(path) > 1024 or '\\' in path:
        raise ValueError(f'Invalid path: {path}')
    for part in path.split('/'):
        if (not part or len(part) > 255 or part in ('.', '..') or part[-1] in '. '
            or any(ord(c) < 32 or c in '<>:"|?*' for c in part) or RESERVED.match(part)):
            raise ValueError(f'Invalid Windows path: {path}')
    if path.casefold() in ('famlauncher.exe', 'launcher.json'):
        raise ValueError(f'Launcher file cannot be included: {path}')
    return path

def snapshot(source, output, version, game_executable):
    source = Path(source).resolve(strict=True)
    output = Path(output).resolve()
    if not source.is_dir() or output == source or source in output.parents or output in source.parents:
        raise ValueError('Source and output must be separate directories')
    if output.exists():
        raise ValueError('Output already exists; choose a new output directory')
    if not version.strip() or len(version) > 200:
        raise ValueError('Version must be non-empty and no longer than 200 characters')
    valid_path(game_executable)
    # Stage beside output, so a failure never publishes a partial output directory.
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.fam-patch-', dir=output.parent) as tmp:
        stage = Path(tmp) / 'snapshot'
        files = stage / 'files'
        files.mkdir(parents=True)
        entries, seen = [], set()
        for parent, dirs, names in os.walk(source, followlinks=False):
            for name in dirs + names:
                path = Path(parent) / name
                if path.is_symlink() or (hasattr(path, 'is_junction') and path.is_junction()):
                    raise ValueError(f'Links are not allowed: {path}')
            for name in sorted(names):
                path = Path(parent) / name
                if not path.is_file():
                    raise ValueError(f'Not a regular file: {path}')
                rel = valid_path(path.relative_to(source).as_posix())
                key = rel.casefold()
                if key in seen:
                    raise ValueError(f'Case-insensitive path collision: {rel}')
                seen.add(key)
                target = files.joinpath(*rel.split('/'))
                target.parent.mkdir(parents=True, exist_ok=True)
                digest = hashlib.sha256()
                size = 0
                with path.open('rb') as src, target.open('xb') as dst:
                    while data := src.read(1024 * 1024):
                        size += len(data)
                        if size > 20 * 1024**3:
                            raise ValueError(f'File too large: {rel}')
                        digest.update(data)
                        dst.write(data)
                entries.append({'path': rel, 'size': size, 'sha256': digest.hexdigest()})
        if game_executable.casefold() not in seen:
            raise ValueError(f'Game executable missing: {game_executable}')
        if len(entries) > 100000:
            raise ValueError('Too many files')
        entries.sort(key=lambda entry: entry['path'].casefold())
        manifest = json.dumps({'schema': 1, 'version': version, 'files': entries}, ensure_ascii=False, indent=2) + '\n'
        if len(manifest.encode('utf-8')) > 32 * 1024 * 1024:
            raise ValueError('Manifest too large')
        (stage / 'manifest.json').write_text(manifest, encoding='utf-8')
        os.rename(stage, output)
    return len(entries)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('client_directory')
    parser.add_argument('output_directory', help='new folder outside the client directory')
    parser.add_argument('--version', required=True)
    parser.add_argument('--game-executable', default='Bin/Nksp.exe')
    args = parser.parse_args()
    try:
        count = snapshot(args.client_directory, args.output_directory, args.version, args.game_executable)
        print(f'Created patch snapshot with {count} files at {args.output_directory}')
    except (ValueError, OSError) as exc:
        parser.error(str(exc))

if __name__ == '__main__':
    main()
