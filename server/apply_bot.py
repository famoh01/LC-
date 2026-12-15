#!/usr/bin/env python3
"""ติดตั้งบอท auto-hunt ลงซอร์สเซิร์ฟเวอร์ LastChaos (ทำซ้ำได้ ไม่พังถ้ารันอีกรอบ)

ทำงาน 3 อย่าง:
  1) คัดลอกไฟล์บอท (ServerBot.* / LcBot.*) จากโฟลเดอร์ server/bot ไปที่ <source>/GameServer
  2) เติม hook 2 จุด
       - ServerTimer.cpp : เรียก lcbot::OnHundredMs() ทุก 100 ms
       - doFuncChat.cpp  : ดักคำสั่งแชท /bot
  3) คัดลอก bot.conf ไว้ข้างไฟล์ binary (ถ้ากำหนด --bin-dir)

ใช้:  python3 apply_bot.py --source . [--bin-dir ../out]
"""

import argparse
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BOT_SRC = os.path.join(HERE, "bot")

COPY_FILES = ["ServerBot.h", "ServerBot.cpp", "LcBot.h", "LcBot.cpp"]


def read(p):
    with open(p, "r", encoding="utf-8", errors="surrogateescape", newline="") as f:
        return f.read()


def write(p, s):
    with open(p, "w", encoding="utf-8", errors="surrogateescape", newline="") as f:
        f.write(s)


def ensure_include(text, header, after):
    """เติม #include "header" หลังบรรทัดที่มี after (ถ้ายังไม่มี)"""
    if '#include "%s"' % header in text:
        return text, False
    idx = text.find(after)
    if idx < 0:
        raise SystemExit("FAIL: ไม่พบจุดอ้างอิงสำหรับ include: %r" % after)
    end = text.find("\n", idx)
    if end < 0:
        raise SystemExit("FAIL: บรรทัด include ไม่มีขึ้นบรรทัดใหม่")
    ins = '\n#include "%s"' % header
    return text[: end] + ins + text[end:], True


def patch_server_timer(path):
    text = read(path)
    text, added_inc = ensure_include(text, "LcBot.h", '#include "ServerTimer.h"')

    marker = "lcbot::OnHundredMs("
    if marker in text:
        added_hook = False
    else:
        anchor = "gserver->ProcMobItemControl();"
        if text.count(anchor) != 1:
            raise SystemExit("FAIL: ServerTimer.cpp มี %r %d ครั้ง (ต้องมี 1)"
                             % (anchor, text.count(anchor)))
        end = text.find("\n", text.find(anchor))
        text = text[: end + 1] + "\tlcbot::OnHundredMs(gserver->m_pulse);\n" + text[end + 1:]
        added_hook = True

    write(path, text)
    return added_inc, added_hook


def patch_chat(path):
    text = read(path)
    text, added_inc = ensure_include(text, "LcBot.h", '#include "CmdMsg.h"')

    if "lcbot::ChatCommand(" in text:
        added_hook = False
    else:
        anchor = "\tchat.Trim();"
        if text.count(anchor) != 1:
            raise SystemExit("FAIL: doFuncChat.cpp มี %r %d ครั้ง (ต้องมี 1)"
                             % (anchor, text.count(anchor)))
        end = text.find("\n", text.find(anchor))
        text = (text[: end + 1]
                + "\tif (lcbot::ChatCommand(ch, (const char*)chat)) return;\n" + text[end + 1:])
        added_hook = True

    write(path, text)
    return added_inc, added_hook


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default=".", help="root ของซอร์สเซิร์ฟเวอร์ (ที่มีโฟลเดอร์ GameServer)")
    ap.add_argument("--bin-dir", default=None, help="โฟลเดอร์ปลายทางของ binary (จะวาง bot.conf ไว้ด้วย)")
    args = ap.parse_args()

    gs = os.path.join(args.source, "GameServer")
    if not os.path.isdir(gs):
        raise SystemExit("FAIL: ไม่พบโฟลเดอร์ %s" % gs)

    print("== คัดลอกไฟล์บอทไปที่ GameServer/ ==")
    for name in COPY_FILES:
        src = os.path.join(BOT_SRC, name)
        dst = os.path.join(gs, name)
        if not os.path.isfile(src):
            raise SystemExit("FAIL: ไม่พบไฟล์ต้นทาง %s" % src)
        shutil.copyfile(src, dst)
        print("   %-16s -> GameServer/%s (%d bytes)" % (name, name, os.path.getsize(dst)))

    print("== เติม hook ==")
    inc, hook = patch_server_timer(os.path.join(gs, "ServerTimer.cpp"))
    print("   ServerTimer.cpp  include:%s hook:%s" % (inc, hook))
    inc, hook = patch_chat(os.path.join(gs, "doFuncChat.cpp"))
    print("   doFuncChat.cpp   include:%s hook:%s" % (inc, hook))

    if args.bin_dir:
        os.makedirs(args.bin_dir, exist_ok=True)
        dst = os.path.join(args.bin_dir, "bot.conf")
        shutil.copyfile(os.path.join(BOT_SRC, "bot.conf"), dst)
        print("   bot.conf         -> %s (%d bytes)" % (dst, os.path.getsize(dst)))

    print("== ติดตั้งบอทเสร็จ ==")
    return 0


if __name__ == "__main__":
    sys.exit(main())
