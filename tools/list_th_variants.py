#!/usr/bin/env python3
"""List Thai (_th) data-file variants that the compiled client looks for.

The G_THAI build prefers ``data\\<name>_th.<ext>`` and only some of those files
ship with a given game-data archive. For every ``_th`` literal found in the
compiled Engine.dll this tool derives the generic twin name, so the installer can
fall back to the generic file when the Thai one is absent.
"""
import json
import re
import sys
from pathlib import Path

PATTERN = re.compile(rb'(?i)data[\\/]([A-Za-z0-9_\\.\\/]{1,64}?\.(?:lod|bin|dat|ini|lst))')
TH_SUFFIX = re.compile(r'(?i)_th$')


def main():
    engine = Path(sys.argv[1])
    output = Path(sys.argv[2])
    data = engine.read_bytes()
    pairs = {}
    for match in PATTERN.finditer(data):
        literal = match.group(1).decode('ascii', 'ignore').replace('/', '\\')
        folder, _, name = literal.rpartition('\\')
        stem, dot, extension = name.rpartition('.')
        if not dot or not TH_SUFFIX.search(stem):
            continue
        generic = stem[:-3] + '.' + extension
        key = (folder.casefold(), name.casefold())
        pairs[key] = {'folder': folder, 'thai': name, 'generic': generic}
    ordered = [pairs[key] for key in sorted(pairs)]
    output.write_text(json.dumps({'pairs': ordered}, indent=2) + '\n', encoding='utf-8')
    print(f'TH_VARIANTS {len(ordered)} -> {output}')
    for item in ordered:
        print(f"  {item['folder']}\\{item['thai']}  (generic {item['generic']})")


if __name__ == '__main__':
    main()
