import struct, sys
p = sys.argv[1]
d = open(p, 'rb').read()
e = struct.unpack_from('<I', d, 0x3C)[0]
coff = e + 4
nsec = struct.unpack_from('<H', d, coff + 2)[0]
opt_size = struct.unpack_from('<H', d, coff + 16)[0]
opt = coff + 20
magic = struct.unpack_from('<H', d, opt)[0]
dirs = opt + (96 if magic == 0x10B else 112)
ndirs = struct.unpack_from('<I', d, dirs - 4)[0]
print('magic=0x%X ndirs=%d' % (magic, ndirs))
names = ['export', 'import', 'resource', 'exception', 'security', 'reloc', 'debug', 'arch',
         'globalptr', 'tls', 'loadconfig', 'boundimport', 'iat', 'delayimport', 'clr', 'reserved']
for i in range(min(ndirs, 16)):
    rva, size = struct.unpack_from('<II', d, dirs + i * 8)
    if rva or size:
        print('  dir[%d] %-12s rva=0x%X size=0x%X' % (i, names[i], rva, size))
for pat in (b'WS2_32', b'ws2_32', b'gethostbyname', b'connect', b'VMProtect', b'.vmp'):
    idx, hits = 0, []
    while len(hits) < 6:
        j = d.find(pat, idx)
        if j < 0:
            break
        hits.append(hex(j))
        idx = j + 1
    print('string %-16r hits=%d %s' % (pat, len(hits), ' '.join(hits)))
