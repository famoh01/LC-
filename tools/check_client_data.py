#!/usr/bin/env python3
"""Report which data files the compiled client references but the game folder lacks.

Inputs: Engine.dll, game folder. Output is a short summary plus the missing list.
Only file names that appear as literals inside the compiled client are checked, so
the result is about this build, not about the game in general.
"""
import re
import sys
from pathlib import Path

PATTERN = re.compile(rb'(?i)((?:data|local|fonts|classes|scripts)[\\/][A-Za-z0-9_\\.\\/]{1,80}?\.(?:lod|bin|dat|ini|lst|fnt|ecl|gms))')


def main():
    engine = Path(sys.argv[1])
    root = Path(sys.argv[2])
    literals = {}
    for match in PATTERN.finditer(engine.read_bytes()):
        literal = match.group(1).decode('ascii', 'ignore').replace('/', '\\')
        if '%' in literal or ' ' in literal:
            continue
        literals.setdefault(literal.casefold(), literal)
    index = {}
    for path in root.rglob('*'):
        if path.is_file():
            index.setdefault(path.relative_to(root).as_posix().casefold(), path)
    missing = []
    for key, literal in sorted(literals.items()):
        relative = literal.replace('\\', '/')
        if relative.casefold() in index:
            continue
        # Windows is case-insensitive; the index is already casefolded.
        missing.append(literal)
    print(f'LITERALS {len(literals)} MISSING {len(missing)}')
    th_missing = [m for m in missing if re.search(r'(?i)_th\.', m)]
    other = [m for m in missing if m not in th_missing]
    print(f'TH_MISSING {len(th_missing)}')
    for item in th_missing[:80]:
        print(f'  TH  {item}')
    print(f'OTHER_MISSING {len(other)}')
    for item in other[:80]:
        print(f'  --  {item}')


if __name__ == '__main__':
    main()
