#!/usr/bin/env python3
"""Statically inspect client string tables; never execute archive contents."""
import hashlib
import struct
import sys
import zipfile


def inspect(data):
    if len(data) < 8:
        return 'truncated header'
    count, maximum = struct.unpack_from('<ii', data)
    if not 0 <= count <= 200000 or not 0 <= maximum <= 200000:
        return f'invalid header count={count} max={maximum}'
    pos = 8
    longest = 0
    for i in range(count):
        if pos + 8 > len(data):
            return f'truncated entry header {i}/{count} offset={pos} size={len(data)}'
        index, size = struct.unpack_from('<ii', data, pos)
        pos += 8
        if not 0 <= index <= maximum or not 0 <= size <= 1023 or pos + size > len(data):
            return f'invalid entry {i}/{count} index={index} length={size} offset={pos} size={len(data)} max={maximum}'
        longest = max(longest, size)
        pos += size
    return f'parsed count={count} max={maximum} longest={longest} trailing={len(data)-pos}'

with zipfile.ZipFile(sys.argv[1]) as archive:
    wanted = {'local/th/string/strclient_th.lod', 'data/strclient_th.lod',
              'local/us/string/strclient_us.lod', 'local/de/string/strclient_de.lod'}
    for item in archive.infolist():
        if item.filename.replace('\\', '/').lower() in wanted:
            if item.file_size > 20_000_000:
                raise ValueError('unexpectedly large string table')
            raw = archive.read(item)
            print(item.filename, 'bytes=', len(raw), 'sha256=', hashlib.sha256(raw).hexdigest(), inspect(raw))

with zipfile.ZipFile(sys.argv[1]) as archive:
    seed=b';!k.az"MAEjhgasbube18340-fZ,;asAOJM.joqwAsefFsFjd'
    assert len(seed)==49
    for item in archive.infolist():
        if item.filename.replace('\\','/').lower() in ('data/etc/ps.dat', 'ps.dat'):
            raw=archive.read(item)
            if len(raw)<4: print(item.filename, 'truncated'); continue
            length=struct.unpack_from('<i',raw)[0]
            if length<0 or length>len(raw)-4: print(item.filename, 'invalid length',length,len(raw)); continue
            plain=bytes((((x^seed[(length+23*i)%49]) >> ((length-i)%8+1)) | ((x^seed[(length+23*i)%49]) << (8-((length-i)%8+1)))) & 255 for i,x in enumerate(raw[4:4+length]))
            for line in plain.splitlines():
                if b'g_iCountry' in line: print('PERSISTENT_COUNTRY',item.filename,repr(line))
            print('PERSISTENT_CONFIG',item.filename,'bytes',length,'trailing_bytes',len(raw)-4-length,'country_mentions',plain.count(b'g_iCountry'))

with zipfile.ZipFile(sys.argv[1]) as archive:
    for item in archive.infolist():
        name=item.filename.replace('\\','/').lower()
        if name.startswith('data/') and '/' not in name[5:] and ('skill' in name or 'shopall' in name):
            print('SKILL_CANDIDATE', item.filename, item.file_size)
