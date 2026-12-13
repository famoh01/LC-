#!/usr/bin/env python3
"""Transparent full-duplex TCP relay with byte accounting.

ใช้: python3 full_proxy.py <listen_port> <target_port> [raw_dir]

- forward ทุก chunk ทันทีทั้ง C->S และ S->C (ไม่รอ packet ครบ, ไม่เติม/ตัด/แก้ byte)
- log แยกตาม connection id + ทิศทาง: เวลา, ขนาด recv, ยอดสะสม, EOF, timeout, forwarding error
- เขียนสตรีมดิบลง raw_dir เป็นไฟล์ชั่วคราวของ run นั้น (ไม่ commit)
- ไม่มีการตีความ packet boundary ใด ๆ
"""
import hashlib
import os
import socket
import sys
import threading
import time

LISTEN = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
TARGET = int(sys.argv[2]) if len(sys.argv) > 2 else 4001
RAWDIR = sys.argv[3] if len(sys.argv) > 3 else "/tmp/raw"
LOG = os.path.join(os.path.dirname(RAWDIR) or "/tmp", "proxy.log")

os.makedirs(RAWDIR, exist_ok=True)
_lock = threading.Lock()
_conn_seq = 0


def log(msg):
    line = "[%s] %s" % (time.strftime("%H:%M:%S", time.gmtime()), msg)
    with _lock:
        with open(LOG, "a") as f:
            f.write(line + "\n")
        print(line, flush=True)


def pump(conn_id, src, dst, direction, raw_path):
    """อ่าน-ส่งต่อทันทีทุก chunk; บันทึกดิบลงไฟล์; คืนยอด byte."""
    recv_total = 0
    sent_total = 0
    sha = hashlib.sha256()
    f = open(raw_path, "wb")
    try:
        while True:
            try:
                chunk = src.recv(65536)
            except socket.timeout:
                log("conn=%d %s recv_timeout total=%d" % (conn_id, direction, recv_total))
                break
            except Exception as e:
                log("conn=%d %s recv_error %s: %s" % (conn_id, direction, type(e).__name__, e))
                break
            if not chunk:
                log("conn=%d %s EOF recv_total=%d sent_total=%d" % (conn_id, direction, recv_total, sent_total))
                break
            f.write(chunk)
            f.flush()
            sha.update(chunk)
            recv_total += len(chunk)
            log("conn=%d %s recv=%d total_in=%d" % (conn_id, direction, len(chunk), recv_total))
            try:
                dst.sendall(chunk)
                sent_total += len(chunk)
            except Exception as e:
                log("conn=%d %s forward_error after sent=%d: %s: %s"
                    % (conn_id, direction, sent_total, type(e).__name__, e))
                break
    finally:
        try:
            dst.shutdown(socket.SHUT_WR)
        except Exception:
            pass
        f.close()
        log("conn=%d %s close recv_total=%d sent_total=%d consistent=%s sha256=%s file=%s"
            % (conn_id, direction, recv_total, sent_total,
               "yes" if recv_total == sent_total else "NO", sha.hexdigest(), os.path.basename(raw_path)))


def handle(client, addr, conn_id):
    log("conn=%d accepted from %s:%d" % (conn_id, addr[0], addr[1]))
    try:
        server = socket.create_connection(("127.0.0.1", TARGET), timeout=10)
    except Exception as e:
        log("conn=%d target_connect_failed %s: %s" % (conn_id, type(e).__name__, e))
        client.close()
        return
    server.settimeout(180)
    client.settimeout(180)
    base = os.path.join(RAWDIR, "conn%03d" % conn_id)
    t1 = threading.Thread(target=pump, args=(conn_id, client, server, "C->S", base + "-C2S.bin"), daemon=True)
    t2 = threading.Thread(target=pump, args=(conn_id, server, client, "S->C", base + "-S2C.bin"), daemon=True)
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    try:
        client.close()
    except Exception:
        pass
    try:
        server.close()
    except Exception:
        pass
    log("conn=%d closed" % conn_id)


def main():
    global _conn_seq
    srv = socket.socket()
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", LISTEN))
    srv.listen(16)
    log("listening %d -> %d raw_dir=%s" % (LISTEN, TARGET, RAWDIR))
    while True:
        c, a = srv.accept()
        _conn_seq += 1
        threading.Thread(target=handle, args=(c, a, _conn_seq), daemon=True).start()


if __name__ == "__main__":
    main()
