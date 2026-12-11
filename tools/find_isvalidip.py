#!/usr/bin/env python3
"""Locate the IP-filter helper inside Engine.dll (TH2018 client).

Prints the WS2_32 IAT entries of interest, every absolute indirect call to
`gethostbyname`, and the nearest preceding MSVC-style prologue for each, so the
calling function can be identified and patched.
"""
import struct
import sys


def u16(b, o):
    return struct.unpack_from('<H', b, o)[0]


def u32(b, o):
    return struct.unpack_from('<I', b, o)[0]


def parse_pe(data):
    e_lfanew = u32(data, 0x3C)
    assert data[e_lfanew:e_lfanew + 4] == b'PE\0\0'
    coff = e_lfanew + 4
    nsec = u16(data, coff + 2)
    opt_size = u16(data, coff + 16)
    opt = coff + 20
    magic = u16(data, opt)
    image_base = u32(data, opt + 28)
    ndirs_off = opt + (92 if magic == 0x10B else 108)
    dirs = opt + (96 if magic == 0x10B else 112)
    sec_off = opt + opt_size
    sections = []
    for i in range(nsec):
        s = sec_off + i * 40
        name = data[s:s + 8].rstrip(b'\0').decode('latin1')
        vsize = u32(data, s + 8)
        vaddr = u32(data, s + 12)
        rsize = u32(data, s + 16)
        raddr = u32(data, s + 20)
        sections.append((name, vaddr, vsize, raddr, rsize))
    imp_rva = u32(data, dirs + 8)
    imp_size = u32(data, dirs + 12)
    return image_base, sections, imp_rva, imp_size


def rva_to_off(sections, rva):
    for _name, vaddr, vsize, raddr, rsize in sections:
        if vaddr <= rva < vaddr + max(vsize, rsize):
            return raddr + (rva - vaddr)
    return None


def imports(data, sections, imp_rva):
    """yield (dll, name, iat_va)"""
    off = rva_to_off(sections, imp_rva)
    out = []
    idx = 0
    while True:
        desc = off + idx * 20
        name_rva = u32(data, desc + 12)
        first_thunk = u32(data, desc + 16)
        if name_rva == 0 and first_thunk == 0:
            break
        dll = data[rva_to_off(sections, name_rva):].split(b'\0')[0].decode('latin1')
        orig_thunk = u32(data, desc)
        thunk_off = rva_to_off(sections, orig_thunk if orig_thunk else first_thunk)
        i = 0
        while True:
            entry = u32(data, thunk_off + i * 4)
            if entry == 0:
                break
            if not entry & 0x80000000:
                hint = rva_to_off(sections, entry)
                fname = data[hint + 2:].split(b'\0')[0].decode('latin1')
                out.append((dll, fname, None, first_thunk + i * 4))
            i += 1
        idx += 1
    return out


def prologue_before(data, off, limit=0x2000):
    """find the nearest MSVC prologue before off"""
    best = None
    start = max(0, off - limit)
    i = start
    while i < off - 4:
        if data[i] == 0x55 and data[i + 1] == 0x8B and data[i + 2] == 0xEC:
            nxt = data[i + 3]
            if nxt in (0x83, 0x81, 0x53, 0x56, 0x57, 0x8B, 0xE8, 0x6A, 0xA1, 0x33):
                best = i
        i += 1
    return best


def main():
    path = sys.argv[1]
    data = open(path, 'rb').read()
    image_base, sections, imp_rva, _ = parse_pe(data)
    print('image_base=0x%X sections=%s' % (image_base, [s[0] for s in sections]))
    targets = {}
    for dll, fname, _va, iat_rva in imports(data, sections, imp_rva):
        if dll.lower().startswith('ws2_32') and fname in ('gethostbyname', 'connect', 'WSAConnect', 'WSASocketA', 'socket'):
            targets[fname] = iat_rva + image_base
    print('iat: ' + ', '.join('%s=0x%X' % kv for kv in targets.items()))
    text = [s for s in sections if s[0] == '.text'][0]
    t_off, t_rva, t_size = text[3], text[1], max(text[2], text[4])
    body = data[t_off:t_off + t_size]
    for name in ('gethostbyname', 'connect', 'WSAConnect'):
        va = targets.get(name)
        if va is None:
            continue
        needle = b'\xFF\x15' + struct.pack('<I', va)
        pos = 0
        while True:
            idx = body.find(needle, pos)
            if idx < 0:
                break
            pos = idx + 1
            foff = t_off + idx
            start = prologue_before(data, foff)
            dist = foff - start if start is not None else -1
            print('%s call at RVA 0x%X (file 0x%X) func_start=0x%X dist=0x%X' % (
                name, idx + t_rva, foff, (start - t_off) + t_rva if start is not None else 0, dist))
            if start is not None:
                print('   prologue: %s' % data[start:start + 48].hex())
                print('   around  : %s' % data[foff - 24:foff + 24].hex())
    return 0


if __name__ == '__main__':
    sys.exit(main())
