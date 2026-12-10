#!/usr/bin/env python3
"""Fix only the country value in a COPY of an encoded LC persistent config.

Original config must be preserved by the caller. Never evaluate decoded text.
"""
import argparse
import re
import struct
from pathlib import Path

SEED = b';!k.az"MAEjhgasbube18340-fZ,;asAOJM.joqwAsefFsFjd'
PATTERN = re.compile(rb'(\bpersistent\s+extern\s+INDEX\s+g_iCountry\s*=\s*\(INDEX\)\s*)-?\d+(\s*;)')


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


def patch(raw):
    if len(raw) < 4:
        raise ValueError('truncated persistent config')
    n = struct.unpack_from('<i', raw)[0]
    if n < 0 or n > 1_000_000 or 4 + n > len(raw):
        raise ValueError('invalid persistent config length')
    source = decode(raw[4:4+n])
    patched, count = PATTERN.subn(lambda m: m.group(1) + b'3' + m.group(2), source)
    if count != 1:
        raise ValueError(f'expected exactly one persistent country, found {count}')
    encoded = encode(patched)
    if decode(encoded) != patched:
        raise ValueError('internal persistent encoding verification failed')
    return struct.pack('<i', len(encoded)) + encoded + raw[4+n:]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source', type=Path)
    ap.add_argument('output', type=Path, help='must be a different, non-existing output file')
    args = ap.parse_args()
    if args.source.resolve() == args.output.resolve():
        ap.error('source and output must differ')
    result = patch(args.source.read_bytes())
    with args.output.open('xb') as out:
        out.write(result)
    print('Created Thai-country config copy; original preserved. No commands evaluated.')

if __name__ == '__main__':
    main()
