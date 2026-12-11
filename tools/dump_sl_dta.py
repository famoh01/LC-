#!/usr/bin/env python3
"""แสดงไบต์ของ sl.dta และถอดรหัสแบบ XOR-accumulate (รูปแบบที่เซิร์ฟเวอร์ LC ใช้)"""
import sys


def decode_xor_acc(data: bytes, offset: int = 18) -> bytes:
    out = bytearray()
    key = 0
    for b in data[offset:]:
        out.append((b - key) & 0xFF)
        key = b
    return bytes(out)


def main() -> int:
    if len(sys.argv) < 2:
        print('usage: dump_sl_dta.py <file> [offset]')
        return 2
    path = sys.argv[1]
    offset = int(sys.argv[2]) if len(sys.argv) > 2 else 18
    data = open(path, 'rb').read()
    print(f'file={path} size={len(data)}')
    for i in range(0, len(data), 16):
        chunk = data[i:i + 16]
        hexpart = ' '.join(f'{b:02x}' for b in chunk)
        print(f'{i:04x}  {hexpart:<47}  {"".join(chr(b) if 32 <= b < 127 else "." for b in chunk)}')
    print('--- xor-accumulate decoded ---')
    dec = decode_xor_acc(data, offset)
    print(repr(dec))
    print('text:', dec.decode('latin-1'))
    print('--- raw printable runs ---')
    cur = bytearray()
    for b in data:
        if 32 <= b < 127:
            cur.append(b)
        else:
            if len(cur) >= 4:
                print('  ', cur.decode('latin-1'))
            cur.clear()
    if len(cur) >= 4:
        print('  ', cur.decode('latin-1'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
