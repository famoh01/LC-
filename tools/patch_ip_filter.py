#!/usr/bin/env python3
"""Disable the client's IP filter inside Engine.dll (TH2018).

Source (OpenSocket_t):
    if (CheckIPFilter() == TRUE) {
        if (IsValidIP() == FALSE) {
            cci_iSelectedServerNum = -1;
            return;
        }
    }
In the release build CheckIPFilter() is inlined (always TRUE), so the machine code is:

    call IsValidIP
    test al, al        ; 84 C0
    jne  ok            ; 75 xx
    mov  dword ptr [cci_iSelectedServerNum], -1   ; C7 05 .. .. .. .. FF FF FF FF
    ret

This tool looks for the "-1" store preceded by `84 C0 75` and turns the `jne` into `jmp`,
so the client always proceeds to connect.
"""
import argparse
import sys


def find_candidates(data: bytes):
    out = []
    start = 0
    needle = b'\xC7\x05'
    while True:
        idx = data.find(needle, start)
        if idx < 0:
            break
        start = idx + 1
        if idx + 10 > len(data):
            continue
        if data[idx + 6:idx + 10] != b'\xFF\xFF\xFF\xFF':
            continue
        window_start = max(0, idx - 40)
        window = data[window_start:idx]
        pos = window.rfind(b'\x84\xC0\x75')
        if pos < 0:
            continue
        jne = window_start + pos + 2
        out.append((jne, idx, data[window_start:idx + 10]))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('dll')
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--out')
    args = ap.parse_args()

    data = bytearray(open(args.dll, 'rb').read())
    candidates = find_candidates(bytes(data))
    print('scan %s size=%d candidates=%d' % (args.dll, len(data), len(candidates)))
    for jne, store, ctx in candidates:
        print('  jne at 0x%X (store at 0x%X) ctx=%s' % (jne, store, ctx.hex()))
    if not candidates:
        print('pattern not found')
        return 1

    if args.apply:
        for jne, _store, _ctx in candidates:
            if data[jne] == 0x75:
                data[jne] = 0xEB
                print('  patched 0x%X: 75 -> EB' % jne)
        out = args.out or args.dll
        open(out, 'wb').write(bytes(data))
        print('written %s' % out)
    else:
        print('dry-run (use --apply)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
