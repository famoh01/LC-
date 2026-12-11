#!/usr/bin/env python3
"""ไล่ดูว่าไฟล์ .exe/.dll ในโฟลเดอร์เกมเรียก DLL ตัวไหนที่หาไม่เจอทั้งใน Bin และ System32"""
import os
import sys

try:
    import pefile
except ImportError:  # pragma: no cover
    print('IMPORTS no-pefile')
    raise SystemExit(0)

EXTS = ('.exe', '.dll')


def system_dirs():
    root = os.environ.get('SystemRoot') or os.environ.get('windir') or r'C:\Windows'
    dirs = [os.path.join(root, 'System32'), os.path.join(root, 'SysWOW64')]
    # บาง DLL อยู่ในโฟลเดอร์ redist ของ VC++
    program = os.environ.get('ProgramFiles', r'C:\Program Files')
    programx86 = os.environ.get('ProgramFiles(x86)', r'C:\Program Files (x86)')
    for base in (program, programx86):
        for rel in ('Common Files\\microsoft shared\\Windows Live',
                    'Common Files\\microsoft shared\\MSEnv'):
            dirs.append(os.path.join(base, rel))
    return [d for d in dirs if d]


def main() -> int:
    if len(sys.argv) < 2:
        print('usage: check_imports.py <game dir>')
        return 2
    root = sys.argv[1]
    if not os.path.isdir(root):
        print(f'IMPORTS no-dir {root}')
        return 0

    local = set()
    files = []
    for base, _dirs, names in os.walk(root):
        for name in names:
            if name.lower().endswith(EXTS):
                local.add(name.lower())
                files.append(os.path.join(base, name))

    sysdirs = system_dirs()
    missing = {}
    for path in files:
        try:
            pe = pefile.PE(path, fast_load=True)
            pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_IMPORT']])
        except Exception:
            continue
        for entry in getattr(pe, 'DIRECTORY_ENTRY_IMPORT', []) or []:
            name = entry.dll.decode('latin-1', 'replace')
            if name.lower() in local:
                continue
            if any(os.path.exists(os.path.join(d, name)) for d in sysdirs):
                continue
            missing.setdefault(name.lower(), set()).add(os.path.basename(path))

    if not missing:
        print(f'IMPORTS ok files={len(files)}')
        return 0
    print(f'IMPORTS missing={len(missing)} scanned={len(files)}')
    for name in sorted(missing):
        print(f'  MISSING {name} <- {sorted(missing[name])[:4]}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
