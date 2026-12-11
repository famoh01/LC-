#!/usr/bin/env python3
"""ดักพอร์ต 4001 แล้วพิมพ์แพ็กเก็ตแรกที่ไคลเอนต์ส่งมา (hex) — ใช้พิสูจน์ว่าไคลเอนต์เชื่อมต่อได้"""
import binascii
import socket
import sys
import time

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 4001
SECONDS = int(sys.argv[2]) if len(sys.argv) > 2 else 420

server = socket.socket()
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(("0.0.0.0", PORT))
server.listen(5)
server.settimeout(SECONDS)
print(f"LISTENING {PORT}", flush=True)
end = time.time() + SECONDS
while time.time() < end:
    try:
        conn, addr = server.accept()
    except Exception:
        break
    conn.settimeout(20)
    try:
        data = conn.recv(4096)
    except Exception:
        data = b""
    print("CONNECT %s bytes=%d hex=%s" % (addr, len(data), binascii.hexlify(data[:200]).decode()), flush=True)
    time.sleep(15)
print("LISTENER_DONE", flush=True)
