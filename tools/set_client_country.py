#!/usr/bin/env python3
"""เขียนค่า g_iCountry ในไฟล์ persistent config (ps.dat) ของไคลเอนต์

ไฟล์จริงถูกเข้ารหัสแบบสะสม (ดู Engine/PersistentSymbolTool) — ตัวนี้ถอด/ใส่กลับ
ด้วยกุญแจเดียวกับที่ใช้ในไคลเอนต์ แล้วเขียนเฉพาะตัวเลขประเทศ ไม่แตะอย่างอื่น
"""
import argparse
import re
import struct
from pathlib import Path

SEED = b';!k.az"MAEjhgasbube18340-fZ,;asAOJM.joqwAsefFsFjd'
PATTERN = re.compile(rb'(\bpersistent\s+extern\s+INDEX\s+g_iCountry\s*=\s*\(INDEX\)\s*)(-?\d+)(\s*;)')


def encode(data):
    n = len(data)
    out = bytearray(n)
    for i, value in enumerate(data):
        shift = (n - i) % 8 + 1
        value = ((value << shift) | (value >> (8 - shift))) & 255
        out[i] = value ^ SEED[(n + 23 * i) % len(SEED)]
    return bytes(out)


def decode(data):
    n = len(data)
    out = bytearray(n)
    for i, value in enumerate(data):
        shift = (n - i) % 8 + 1
        value ^= SEED[(n + 23 * i) % len(SEED)]
        out[i] = ((value >> shift) | (value << (8 - shift))) & 255
    return bytes(out)


def read_country(raw):
    if len(raw) < 4:
        raise ValueError('truncated')
    n = struct.unpack_from('<i', raw)[0]
    if n < 0 or 4 + n > len(raw):
        raise ValueError('bad length')
    text = decode(raw[4:4 + n])
    match = PATTERN.search(text)
    if not match:
        raise ValueError('g_iCountry not found')
    return int(match.group(2)), text, n


def write_country(raw, country):
    current, text, n = read_country(raw)
    patched = PATTERN.sub(lambda m: m.group(1) + str(country).encode() + m.group(3), text, count=1)
    encoded = encode(patched)
    if decode(encoded) != patched:
        raise ValueError('round-trip verification failed')
    return struct.pack('<i', len(encoded)) + encoded + raw[4 + n:]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source', type=Path)
    ap.add_argument('output', type=Path)
    ap.add_argument('--country', type=int, required=True)
    ap.add_argument('--show', action='store_true')
    args = ap.parse_args()
    raw = args.source.read_bytes()
    if args.show:
        print('current country =', read_country(raw)[0])
        return
    if args.source.resolve() == args.output.resolve():
        ap.error('source and output must differ')
    args.output.write_bytes(write_country(raw, args.country))
    print('country ->', args.country)


if __name__ == '__main__':
    main()
