#!/usr/bin/env python3
"""List data-path literals inside compiled client binaries (read-only, no execution).

The client binaries are MSVC output, so string literals survive. This tool only
reads bytes from files that are already on disk and prints a filtered list, which
is enough to see which data files a given build tries to open.
"""
import re
import sys
from pathlib import Path

BINARIES = ('Engine.dll', 'GameMP.dll', 'EntitiesMP.dll', 'Shaders.dll', 'Nksp.exe')
PATTERN = re.compile(rb'[\x20-\x7e]{4,}')
FILTER = re.compile(r'(?i)(help|\.lod|\.dat|\.fnt|\.ecl|\.gms|\.ini|\bdata\\|\blocal\\|\bscripts\\)')
LIMIT = 400


def strings(path):
    data = path.read_bytes()
    for match in PATTERN.finditer(data):
        value = match.group().decode('ascii', 'ignore')
        if FILTER.search(value):
            yield value


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
    seen = []
    known = set()
    for name in BINARIES:
        path = next((p for p in root.rglob(name) if p.is_file()), None)
        if not path:
            print(f'MISSING_BINARY {name}')
            continue
        count = 0
        for value in strings(path):
            count += 1
            key = value.casefold()
            if key in known:
                continue
            known.add(key)
            if len(seen) < LIMIT:
                seen.append((name, value))
        print(f'SCANNED {name} matches={count} bytes={path.stat().st_size}')
    print(f'UNIQUE_LISTED {len(seen)} (cap {LIMIT})')
    for name, value in sorted(seen, key=lambda item: (item[0], item[1].casefold())):
        print(f'{name}\t{value}')


if __name__ == '__main__':
    main()
