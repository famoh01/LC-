#!/usr/bin/env python3
"""เปลี่ยน g_iCountry ใน ps.dat โดยคงความยาวไฟล์เดิมเป๊ะ (เขียนเลขสองหลัก เช่น 03 แทน 25)

การเปลี่ยนความยาว (เช่น 25 -> 3) ทำให้ข้อมูลหลังจากนั้นเลื่อน และไคลเอนต์แครช 0xC0000005
"""
import argparse
import re
import sys

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from set_client_country import decode, encode  # noqa: E402


def patch(src: bytes, country: int) -> bytes:
    n = int.from_bytes(src[:4], 'little')
    text = decode(src[4:4 + n]).decode('latin-1')
    pattern = re.compile(r'g_iCountry=\(INDEX\)(\d+)')
    match = pattern.search(text)
    if not match:
        raise SystemExit('ไม่พบ g_iCountry ใน ps.dat')
    current = match.group(1)
    replacement = str(country).rjust(len(current), '0')
    if len(replacement) != len(current):
        raise SystemExit(f'ความยาวไม่เท่าเดิม ({current} -> {replacement})')
    new_text = text[:match.start(1)] + replacement + text[match.end(1):]
    if len(new_text) != len(text):
        raise SystemExit('ความยาวข้อความเปลี่ยน')
    encoded = encode(new_text.encode('latin-1'))
    if len(encoded) != n:
        raise SystemExit('ความยาวข้อมูลเข้ารหัสเปลี่ยน')
    if decode(encoded).decode('latin-1') != new_text:
        raise SystemExit('round-trip ไม่ผ่าน')
    return src[:4] + encoded + src[4 + n:]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('src')
    ap.add_argument('dst')
    ap.add_argument('--country', type=int, required=True)
    args = ap.parse_args()
    raw = open(args.src, 'rb').read()
    out = patch(raw, args.country)
    assert len(out) == len(raw)
    open(args.dst, 'wb').write(out)
    print(f'patched {args.src} -> {args.dst} country={args.country} size={len(out)}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
