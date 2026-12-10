#!/usr/bin/env python3
"""Inventory fixed game-data path literals against two user-supplied archives.

Static absence is a lead, not proof that a path is required or compatible.
"""
from collections import Counter
import pathlib
import re
import sys
import zipfile

client_zip, rar_listing, sources = map(pathlib.Path, sys.argv[1:4])
with zipfile.ZipFile(client_zip) as z:
    paths_a={i.filename.replace('\\','/').lstrip('./').casefold() for i in z.infolist() if not i.is_dir()}
# 7-Zip's -slt -ba list contains one Path field per entry.
paths_b=set()
for line in rar_listing.read_text(encoding='utf-8', errors='replace').splitlines():
    if line.startswith('Path = '):
        path=line[7:].replace('\\','/')
        if path.casefold().startswith('goldeng-mcl/'):
            paths_b.add(path[len('goldeng-mcl/'):].casefold())
print('ZIP_FILES:',len(paths_a),'RAR_ENTRIES:',len(paths_b))
for label, paths in [('transferred', paths_a), ('golden', paths_b)]:
    local_counts=Counter(p.split('/')[1] for p in paths if p.startswith('local/') and len(p.split('/'))>1)
    names=sorted(p for p in paths if ('strclient' in p or (p.startswith('local/th/string/') and p.endswith(('.lod','.dat')))))
    print('LOCAL_FOLDERS',label,dict(local_counts))
    print('STRING_CANDIDATES',label, ' | '.join(names[:80]))
for path in ['local/th/string/strclient_th.lod','local/th/string/characterchatfilter.dat','local/th/string/immoralword_th.dat','local/th/string/immoralcharactername_th.dat']:
    print('TH_REQUIRED',path,'transferred=',path in paths_a,'golden=',path in paths_b)
for root in ('scripts/','data/','fonts/','local/','classes/','shaders/'):
    print(f'ROOT {root}: transferred={sum(p.startswith(root) for p in paths_a)} golden={sum(p.startswith(root) for p in paths_b)}')
for path in ['Scripts/GLSettings/GLSettings.lst','Scripts/Addons/SFX-AutoAdjust.ini','Data/nksp.gms','Fonts/Standard.fnt','Data/itemAll.lod','Data/ShopAll.lod','Data/Skills_th.lod','Data/MobAll.lod','Data/zoneflag.lod']:
    print(f'CHECK {path}: transferred={path.casefold() in paths_a} golden={path.casefold() in paths_b}')
pattern=re.compile(rb'(?i)\b(?:Scripts|Data|Fonts|Local|Classes|Shaders)(?:\\\\|/)[a-z0-9_./\\-]+\.(?:ini|lst|gms|fnt|ecl|lod|txt|xml|lua|tex|tbn|dta)')
refs={}
for path in sources.rglob('*'):
    if path.is_file() and path.suffix.lower() in ('.cpp','.h','.c','.hpp'):
        try: content=path.read_bytes()
        except OSError: continue
        for match in pattern.finditer(content):
            name=match.group().decode('ascii','ignore').replace('\\\\','/').replace('\\','/')
            refs.setdefault(name.casefold(),name)
missing_a=[k for k in refs if k not in paths_a]
available_b=[k for k in missing_a if k in paths_b]
print('FIXED_SOURCE_REFERENCES:',len(refs),'MISSING_FROM_TRANSFERRED:',len(missing_a),'MISSING_BUT_IN_GOLDEN:',len(available_b))
print('MISSING_ROOT_COUNTS:',', '.join(f'{k}:{v}' for k,v in Counter(p.split('/')[0] for p in missing_a).most_common()))
print('MISSING_IN_TRANSFERRED_AND_FOUND_IN_GOLDEN:')
for k in sorted(available_b)[:90]: print(' ',refs[k])
print('NOTE: Files mentioned in source can be optional, unused, generated, or version-specific; no compatibility or safety claim.')
