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
