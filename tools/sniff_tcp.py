#!/usr/bin/env python3
"""ดักแพ็กเก็ต TCP บน Windows (raw socket + SIO_RCVALL) เพื่อดูว่าโปรแกรมพยายามต่อไปที่ไหน
ใช้: python sniff_tcp.py <seconds> [filter-process-name]
"""
import socket
import struct
import sys
import time

SECONDS = int(sys.argv[1]) if len(sys.argv) > 1 else 45

try:
    host = socket.gethostbyname(socket.gethostname())
except Exception:
    host = '0.0.0.0'

try:
    sock = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_IP)
    sock.bind((host, 0))
    sock.setsockopt(socket.IPPROTO_IP, socket.IP_HDRINCL, 1)
    sock.ioctl(socket.SIO_RCVALL, socket.RCVALL_ON)
except Exception as exc:  # pragma: no cover
    print(f'SNIFF unavailable bind={host} err={exc}', flush=True)
    raise SystemExit(0)

print(f'SNIFF listening on {host} for {SECONDS}s', flush=True)
end = time.time() + SECONDS
seen = set()
sock.settimeout(1.0)
while time.time() < end:
    try:
        raw, _addr = sock.recvfrom(65535)
    except socket.timeout:
        continue
    except Exception:
        break
    if len(raw) < 20:
        continue
    ihl = (raw[0] & 0x0F) * 4
    proto = raw[9]
    if proto != 6 or len(raw) < ihl + 20:
        continue
    src = socket.inet_ntoa(raw[12:16])
    dst = socket.inet_ntoa(raw[16:20])
    tcp = raw[ihl:ihl + 20]
    sport, dport = struct.unpack('!HH', tcp[0:4])
    flags = tcp[13]
    if flags & 0x02:  # SYN
        key = (src, sport, dst, dport)
        if key not in seen:
            seen.add(key)
            print(f'SNIFF SYN {src}:{sport} -> {dst}:{dport}', flush=True)

print(f'SNIFF done flows={len(seen)}', flush=True)
