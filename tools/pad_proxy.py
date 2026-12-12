#!/usr/bin/env python3
"""TCP proxy ที่ต่อ 2 ไบต์ให้แพ็กเก็ตแรกของไคลเอนต์ (ไคลเอนต์ส่ง 128 ไบต์ แต่ LoginServer รอ 130)"""
import socket, threading, binascii, sys, os

LISTEN = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
TARGET = int(sys.argv[2]) if len(sys.argv) > 2 else 4001
PAD = bytes.fromhex(sys.argv[3]) if len(sys.argv) > 3 else b"\x00\x00"
LOG = "/tmp/proxy.log"

def log(msg):
    with open(LOG, "ab", 0) as f:
        f.write(msg + b"\n")

def pump(src, dst, pad_first):
    first = True
    try:
        while True:
            d = src.recv(8192)
            if not d:
                break
            if first and pad_first:
                first = False
                log(b"C->S " + str(len(d)).encode() + b"B " + binascii.hexlify(d) + b" (padded)")
                d = d + PAD
            elif not pad_first:
                log(b"S->C " + str(len(d)).encode() + b"B " + binascii.hexlify(d))
            dst.sendall(d)
    except Exception as e:
        log(b"pump error " + str(e).encode())
    finally:
        try: dst.shutdown(socket.SHUT_WR)
        except Exception: pass

def handle(c):
    try:
        s = socket.create_connection(("127.0.0.1", TARGET), timeout=10)
    except Exception as e:
        log(b"target connect failed " + str(e).encode()); c.close(); return
    threading.Thread(target=pump, args=(c, s, True), daemon=True).start()
    threading.Thread(target=pump, args=(s, c, False), daemon=True).start()

srv = socket.socket(); srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind(("127.0.0.1", LISTEN)); srv.listen(16)
log(b"listening %d -> %d pad=%s" % (LISTEN, TARGET, binascii.hexlify(PAD)))
while True:
    c, a = srv.accept()
    threading.Thread(target=handle, args=(c,), daemon=True).start()
