#!/usr/bin/env python3
"""ปิดการตรวจ IP ใน Engine.dll ของไคลเอนต์ TH2018

โค้ดต้นฉบับ (OpenSocket_t):
    call CheckIPFilter
    test al, al
    je   ผ่าน
    call IsValidIP
    test al, al
    jne  ผ่าน
    mov  cci_iSelectedServerNum, -1
    ret

ถ้า g_iCountry ตอน IniT ไม่ตรงกับค่าในตัวกรอง จะไม่มี IP ไหนผ่านเลย (ไคลเอนต์ไม่ยอมต่อ TCP)
สคริปต์นี้หาไบต์ `84 C0 74 ?? E8 ?? ?? ?? ?? 84 C0 75 ??` แล้วเปลี่ยน `75` (jne) เป็น `EB` (jmp)
เท่ากับข้ามการเช็ก IP ไปเลย
"""
import argparse
import re
import sys


PATTERN = re.compile(rb'\x84\xC0\x74(.)\xE8(....)\x84\xC0\x75(.)', re.S)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('dll')
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--out')
    args = ap.parse_args()

    data = bytearray(open(args.dll, 'rb').read())
    matches = list(PATTERN.finditer(bytes(data)))
    print(f'scan {args.dll} size={len(data)} matches={len(matches)}')
    if not matches:
        print('ไม่พบรูปแบบการเช็ก IP')
        return 1

    patched = 0
    for m in matches:
        jne_pos = m.start() + 3 + 1 + 5 + 2  # หลัง 84 C0 74 xx E8 rel32 84 C0
        old = data[jne_pos]
        print(f'  at 0x{m.start():X}: jne=0x{old:02X} -> 0xEB (IsValidIP call at 0x{m.start()+5:X})')
        if args.apply and old == 0x75:
            data[jne_pos] = 0xEB
            patched += 1

    if args.apply:
        out = args.out or args.dll
        open(out, 'wb').write(bytes(data))
        print(f'patched {patched}/{len(matches)} -> {out}')
    else:
        print('dry-run (ใส่ --apply เพื่อแก้ไฟล์จริง)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
