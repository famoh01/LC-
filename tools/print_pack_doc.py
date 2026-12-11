#!/usr/bin/env python3
"""Print one document from the user's client pack as GitHub annotations."""
import pathlib
import sys
import zipfile

index = int(sys.argv[1])
zips = list(pathlib.Path('pack').rglob('*.zip'))
archive = zipfile.ZipFile(zips[0])
wanted = []
for target in archive.namelist():
    low = target.lower()
    parts = target.replace('\\', '/').split('/')
    if len(parts) > 3 or 'logfiles' in low:
        continue
    if low.endswith(('.md', '.ps1', '.bat', '.txt')) and archive.getinfo(target).file_size < 60000:
        wanted.append(target)
name = wanted[index]
text = archive.read(name).decode('utf-8', 'replace').replace('\r', '')
print('::notice::FILE ' + name)
chunks = [text[i:i + 2900] for i in range(0, len(text), 2900)][:7]
for chunk in chunks:
    safe = chunk.replace('%', '%25').replace('\n', '%0A')
    print('::notice::' + safe)
