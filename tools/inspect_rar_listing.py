#!/usr/bin/env python3
"""Summarize a 7-Zip technical listing without extracting or executing its contents."""
import collections
import pathlib
import sys

text = pathlib.Path(sys.argv[1]).read_text(encoding='utf-8', errors='replace')
entries = []
for block in text.replace('\r\n', '\n').split('\n\n'):
    fields = {}
    for line in block.splitlines():
        key, sep, value = line.partition(' = ')
        if sep:
            fields[key] = value
    if 'Path' in fields:
        entries.append(fields)
paths = [e['Path'].replace('\\', '/') for e in entries if e.get('Folder', '-') != '+']
if not paths:
    raise SystemExit('No archive file entries were listed. The archive may be unsupported or encrypted.')
low = [p.lower() for p in paths]
targets = ['fonts/standard.fnt', 'bin/nksp.exe', 'nksp.exe', 'engine.dll', 'entitiesmp.dll', 'gamemp.dll', 'itemall.lod', 'sl.dta']
extensions = collections.Counter(pathlib.PurePosixPath(p).suffix.lower() or '(no extension)' for p in paths)
print('FILES_LISTED:', len(paths))
print('TOP_LEVEL:', ', '.join(sorted({p.split('/')[0] for p in paths})[:30]))
print('EXTENSIONS:', ', '.join(f'{k}:{v}' for k,v in extensions.most_common(20)))
for target in targets:
    matches = [p for p in paths if p.lower() == target or p.lower().endswith('/'+target)]
    print(f'{target}: {len(matches)}')
    for p in matches[:8]:
        print('  ', ''.join(ch if ch.isprintable() else '?' for ch in p)[:500])
print('POSSIBLE_UNSAFE_PATHS:', sum(1 for p in paths if p.startswith('/') or '..' in p.split('/') or ':' in p.split('/')[0]))
print('ENCRYPTED_RECORDS:', sum(e.get('Encrypted', '-').lower() in ('+', 'yes') for e in entries))
print('NOTE: Inventory only; not a malware scan, format/version compatibility test, or gameplay test.')
