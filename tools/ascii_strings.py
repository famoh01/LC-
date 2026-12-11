#!/usr/bin/env python3
"""ดึงสตริง ASCII/UTF-16 ออกจากไฟล์ PE แบบง่าย ๆ (ไม่ต้องพึ่ง strings.exe บน Windows)"""
import re
import sys

ASCII_RE = re.compile(rb'[\x20-\x7e]{4,}')
UTF16_RE = re.compile(rb'(?:[\x20-\x7e]\x00){4,}')


def main() -> int:
    if len(sys.argv) < 2:
        print('usage: ascii_strings.py <file> [minlen] [filter-regex]')
        return 2
    path = sys.argv[1]
    minlen = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    pattern = re.compile(sys.argv[3], re.I) if len(sys.argv) > 3 else None
    data = open(path, 'rb').read()
    seen = set()
    out = []
    for m in ASCII_RE.finditer(data):
        s = m.group().decode('latin-1')
        if len(s) >= minlen and s not in seen:
            seen.add(s)
            out.append(s)
    for m in UTF16_RE.finditer(data):
        s = m.group().decode('utf-16le', 'replace')
        if len(s) >= minlen and s not in seen:
            seen.add(s)
            out.append(s)
    if pattern:
        out = [s for s in out if pattern.search(s)]
    print(f'# {path}: {len(out)} strings')
    for s in out:
        print(s)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
