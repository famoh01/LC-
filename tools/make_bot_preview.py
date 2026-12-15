#!/usr/bin/env python3
"""สร้าง "ภาพจำลอง" หน้าตาของบอทในเกม (mockup) -> docs/bot_preview.png

ไม่ใช่ภาพจากเกมจริง: วาดด้วย PIL เพื่อให้เห็นว่าผู้เล่นจะเห็นอะไรเมื่อพิมพ์ /bot
ใช้:  python3 tools/make_bot_preview.py [--font /path/Sarabun-Regular.ttf]
"""
import argparse
import os
import sys

from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1280, 720
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

C_BG_TOP = (22, 28, 24)
C_BG_BOT = (10, 12, 11)
C_PANEL = (0, 0, 0)
C_GOLD = (214, 182, 106)
C_WHITE = (238, 238, 232)
C_YELLOW = (255, 216, 102)
C_GREEN = (140, 232, 120)
C_CYAN = (120, 214, 255)
C_GRAY = (168, 172, 160)
C_RED = (206, 62, 62)
C_HP = (198, 46, 46)
C_MP = (52, 108, 214)
C_BAR_BG = (32, 28, 24)


def font(size, path):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def vgradient(size, top, bottom):
    w, h = size
    img = Image.new("RGB", (w, h), bottom)
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        d.line([(0, y), (w, y)], fill=c)
    return img


def rounded(draw, box, r, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def draw_bar(draw, x, y, w, h, frac, color, label, f_small, text_color=C_WHITE):
    rounded(draw, (x, y, x + w, y + h), h // 2, C_BAR_BG, (60, 52, 40), 1)
    if frac > 0:
        rounded(draw, (x, y, x + int(w * frac), y + h), (h - 1) // 2, color)
    draw.text((x + 8, y + h // 2), label, font=f_small, fill=text_color, anchor="lm")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--font", default=os.environ.get("THAI_FONT", "/tmp/fonts/Sarabun-Regular.ttf"))
    ap.add_argument("--out", default=os.path.join(REPO, "docs", "bot_preview.png"))
    args = ap.parse_args()

    if not os.path.isfile(args.font):
        print("ไม่พบฟอนต์ไทย: %s (ใช้ --font เพื่อระบุ)" % args.font, file=sys.stderr)
        return 2

    f_chat = font(21, args.font)
    f_chat_b = font(21, args.font)
    f_small = font(16, args.font)
    f_hud = font(19, args.font)
    f_name = font(20, args.font)
    f_cap = font(17, args.font)

    img = vgradient((W, H), C_BG_TOP, C_BG_BOT).convert("RGBA")
    draw = ImageDraw.Draw(img, "RGBA")

    # --- ฉากหลังแบบเบลอ ๆ (ก้อนแสง) ---
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((380, 120, 900, 520), fill=(70, 96, 70, 90))
    gd.ellipse((120, 380, 420, 660), fill=(90, 70, 40, 70))
    gd.ellipse((880, 340, 1220, 640), fill=(40, 60, 90, 70))
    glow = glow.filter(ImageFilter.GaussianBlur(70))
    img = Image.alpha_composite(img, glow)
    draw = ImageDraw.Draw(img, "RGBA")

    # --- มอนตรงกลาง + หลอดเลือด ---
    cx = W // 2
    draw.ellipse((cx - 60, 250, cx + 60, 370), fill=(48, 40, 60, 220), outline=(120, 96, 150, 220), width=2)
    draw.text((cx, 310), "?", font=font(48, args.font), fill=(170, 150, 200), anchor="mm")
    rounded(draw, (cx - 130, 200, cx + 130, 232), 6, (0, 0, 0, 170), (90, 74, 52, 220), 1)
    draw.text((cx, 216), "Night Shadow Warrior  Lv.62", font=f_small, fill=C_WHITE, anchor="mm")
    rounded(draw, (cx - 120, 236, cx + 120, 248), 6, (40, 20, 20, 220))
    rounded(draw, (cx - 120, 236, cx + 120 - 96, 248), 6, C_RED)

    # --- แถบสถานะตัวละคร (มุมซ้ายบน) ---
    rounded(draw, (24, 24, 330, 126), 10, (0, 0, 0, 155), (90, 74, 52, 200), 1)
    draw.text((42, 34), "FamHawaii", font=f_hud, fill=C_GOLD)
    draw.text((42, 68), "HP", font=f_small, fill=C_GRAY)
    draw_bar(draw, 80, 62, 218, 16, 0.78, C_HP, "78%", f_small)
    draw.text((42, 100), "MP", font=f_small, fill=C_GRAY)
    draw_bar(draw, 80, 94, 218, 16, 0.64, C_MP, "64%", f_small)

    # --- HUD บอท (มุมขวาบน) ---
    rounded(draw, (W - 306, 24, W - 24, 96), 10, (0, 0, 0, 165), (70, 140, 80, 210), 2)
    draw.text((W - 288, 38), "BOT : ON", font=f_hud, fill=C_GREEN)
    draw.text((W - 288, 64), "state = HUNT      kills = 12", font=f_small, fill=C_CYAN)
    draw.ellipse((W - 48, 40, W - 36, 52), fill=C_GREEN)

    # --- ช่องแชท (ล่าง) ---
    chat_top = 452
    rounded(draw, (20, chat_top, W - 20, H - 26), 10, (0, 0, 0, 175), (90, 74, 52, 210), 1)
    lines = [
        ("FamHawaii : /bot", C_WHITE),
        ("[BOT] เปิด auto-hunt แล้ว (ฟรีทุกคน) ปิดด้วย /bot off", C_YELLOW),
        ("[BOT] hunt mob 412", C_GRAY),
        ("[BOT] kill #12", C_GREEN),
        ("[BOT] เปิดอยู่ state=HUNT kills=12", C_CYAN),
    ]
    y = chat_top + 16
    for text, color in lines:
        draw.text((40, y), text, font=f_chat, fill=color)
        y += 30
    # ช่องพิมพ์
    rounded(draw, (36, y + 8, W - 36, y + 40), 8, (18, 18, 16, 225), (70, 62, 48, 220), 1)
    draw.text((52, y + 24), "/bot off", font=f_chat, fill=C_WHITE, anchor="lm")
    draw.line([(156, y + 14), (156, y + 34)], fill=C_WHITE, width=2)

    # --- แคปชันล่างสุด ---
    rounded(draw, (0, H - 24, W, H), 0, (0, 0, 0, 210))
    draw.text((W // 2, H - 12),
              "ภาพจำลอง (mockup) — ไม่ใช่ภาพจากเกมจริง · ข้อความที่ผู้เล่นจะเห็นเมื่อพิมพ์ /bot",
              font=f_cap, fill=(190, 190, 180), anchor="mm")

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    img.convert("RGB").save(args.out, "PNG")
    print("เขียนไฟล์:", args.out, os.path.getsize(args.out), "bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
