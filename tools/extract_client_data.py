#!/usr/bin/env python3
"""Safely stage only client data from the supplied ZIP, without running archive content."""
import os
import pathlib
import re
import shutil
import stat
import sys
import zipfile

archive, dest = map(pathlib.Path, sys.argv[1:3])
prefix = 'FamHawaii_Complete_TH2018/client_game/'
max_bytes = 8 * 1024**3
reserved = re.compile(r'^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.|$)', re.I)
blocked = {'.exe', '.dll', '.com', '.bat', '.cmd', '.ps1', '.vbs', '.js', '.msi', '.scr', '.sys'}
seen = set()
selected = []
size = 0
with zipfile.ZipFile(archive) as z:
    for info in z.infolist():
        name = info.filename.replace('\\', '/')
        if not name.startswith(prefix) or info.is_dir():
            continue
        relative = name[len(prefix):]
        parts = relative.split('/')
        if not relative or any(not p or p in ('.','..') or ':' in p or p[-1] in ' .' or reserved.match(p) for p in parts):
            raise ValueError('Unsafe Windows path: ' + repr(relative))
        mode = info.external_attr >> 16
        if stat.S_ISLNK(mode) or info.flag_bits & 1:
            raise ValueError('Symlink or encrypted archive entry: ' + repr(relative))
        if pathlib.PurePosixPath(relative).suffix.lower() in blocked:
            print('SKIPPED_EXECUTABLE:', relative)
            continue
        key = relative.casefold()
        if key in seen:
            raise ValueError('Duplicate/case-colliding path: ' + repr(relative))
        seen.add(key)
        size += info.file_size
        if size > max_bytes or len(seen) > 150000:
            raise ValueError('Client data exceeds extraction limits')
        selected.append((info, parts))
    if not selected:
        raise ValueError('No client data found')
    dest.mkdir(parents=True, exist_ok=False)
    for info, parts in selected:
        out = dest.joinpath(*parts)
        out.parent.mkdir(parents=True, exist_ok=True)
        with z.open(info) as src, out.open('xb') as dst:
            shutil.copyfileobj(src, dst, 1024 * 1024)
print('EXTRACTED_FILES:', len(selected), 'BYTES:', size)
for name in ['Fonts/Standard.fnt', 'Data/itemAll.lod', 'sl.dta']:
    print('PRESENT:', name, dest.joinpath(*name.split('/')).is_file())
