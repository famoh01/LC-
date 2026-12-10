#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_itemall_lod.py — สร้าง data/ItemAll.lod (+ ItemAll_th.lod) สำหรับไคลเอนต์ LastChaos G_THAI
จากตาราง `t_item` ในไฟล์ดัมพ์ SQL ของเซิร์ฟเวอร์ (server_sql/01_data.sql[.xz])

รูปแบบไฟล์ (อ่านจาก Engine/Entities/ItemData.cpp :: CItemData::loadItemEx + Engine/Help/LoadLod.h):

    int32   count                       // จำนวนไอเท็ม
    stItem  items[count]                // โครงสร้างต่อเนื่อง ขนาดคงที่ sizeof(stItem) = 449 ไบต์

`stItem` ประกาศใน Common/header/def_item.h ภายใต้ `#pragma pack(push, 1)`
(อ้าง stTbl_base = { int index; }) จึงไม่มี padding เลย:

    offset  size  field
    ------  ----  ---------------------------------------------
      0       4   index              (stTbl_base)
      4       4   job
      8       4   stack
     12       4   fame
     16       4   level
     20       8   flag      (__int64)
     28       4   wearing
     32       4   type
     36       4   subType
     40      40   needItemIndex[10]
     80      40   needItemCount[10]
    120       4   needSSkillIndex
    124       4   needSSkillCount
    128       4   needSSkillIndex2
    132       4   needSSkillCount2
    136       4   textureID
    140       4   textureRow
    144       4   textureCol
    148       4   num0
    152       4   num1
    156       4   num2
    160       4   num3
    164       4   price
    168      20   set0..set4
    188      64   fileSMC[64]
    252      32   effectName[32]
    284      32   attackEffectName[32]
    316      32   damageEffectName[32]
    348       4   JewelOptionType
    352       4   JewelOptionLevel
    356      40   rareOptionType[10]
    396      40   rareOptionLevel[10]
    436       4   syndicate_type
    440       4   syndicate_grade
    444       4   fortuneIndex
    448       1   castleWar
    ------------------------------- total 449

การจับคู่คอลัมน์ในฐานข้อมูล -> ฟิลด์ใน stItem เป็นไปตามที่เซิร์ฟเวอร์โหลด
(GameServer/Item.cpp :: CItemList::Load) และตัวเรียกใช้ฝั่งไคลเอนต์
(Engine/Entities/ItemData.h getters) ดูตาราง DB_TO_STRUCT ด้านล่าง

ใช้:
    python3 tools/make_itemall_lod.py --sql server_sql/01_data.sql.xz --out dist
"""

import argparse
import lzma
import os
import re
import struct
import sys
from collections import Counter

# ---------------------------------------------------------------- stItem layout
SIZEOF_STITEM = 449
DEF_MAX_ORIGIN_OPTION = 10
MAX_MAKE_ITEM_MATERIAL = 10
DEF_SMC_DEFAULT_LENGTH = 64
DEF_EFFECT_DEFAULT_LENGTH = 32

# ลำดับฟิลด์ตาม struct (ใช้เขียนแบบคงที่ ไม่ต้องอาศัย padding ของ compiler)
FMT_HEAD = '<i'                    # index
FMT_INT = '<i'
FMT_I64 = '<q'

ITEM_NAME_FIELD = 'a_file_smc'     # ใช้แค่เป็นเอกสารอ้างอิง


# ------------------------------------------------------------------ SQL parsing
_CREATE_RE = re.compile(r'CREATE TABLE `t_item`\s*\((.*?)\)\s*ENGINE=', re.S)
_COL_RE = re.compile(r'^\s*`([^`]+)`', re.M)
_INSERT_RE = re.compile(r'INSERT INTO `t_item` VALUES\s*\((.*?)\);\s*$', re.M)


def read_sql(path):
    """อ่านไฟล์ SQL (รองรับ .xz ตรง ๆ)"""
    if path.endswith('.xz'):
        with lzma.open(path, 'rb') as f:
            return f.read().decode('utf-8', 'replace')
    with open(path, 'rb') as f:
        return f.read().decode('utf-8', 'replace')


def table_columns(sql):
    """คืนชื่อคอลัมน์ตามลำดับใน CREATE TABLE `t_item` ครั้งสุดท้ายของดัมพ์"""
    matches = list(_CREATE_RE.finditer(sql))
    if not matches:
        raise SystemExit('ERROR: ไม่พบ CREATE TABLE `t_item` ในไฟล์ SQL')
    block = matches[-1].group(1)
    cols = _COL_RE.findall(block)
    if not cols:
        raise SystemExit('ERROR: อ่านรายชื่อคอลัมน์ t_item ไม่ได้')
    return cols


def parse_value_list(body):
    """แยกค่าในวงเล็บ VALUES (...) แบบ SQL ทีละค่า (str | None)"""
    out = []
    i = 0
    n = len(body)
    while i < n:
        ch = body[i]
        if ch in ' \t\r\n,':
            i += 1
            continue
        if ch == "'":
            i += 1
            buf = []
            while i < n:
                c = body[i]
                if c == '\\' and i + 1 < n:
                    nxt = body[i + 1]
                    mapping = {'0': '\0', 'n': '\n', 'r': '\r', 't': '\t',
                               'Z': '\x1a', 'b': '\b', "'": "'", '"': '"', '\\': '\\'}
                    buf.append(mapping.get(nxt, nxt))
                    i += 2
                    continue
                if c == "'":
                    if i + 1 < n and body[i + 1] == "'":   # ''  escapes a quote
                        buf.append("'")
                        i += 2
                        continue
                    i += 1
                    break
                buf.append(c)
                i += 1
            out.append(''.join(buf))
            continue
        # unquoted token (number / NULL)
        start = i
        while i < n and body[i] not in ',)':
            i += 1
        tok = body[start:i].strip()
        out.append(None if tok.upper() == 'NULL' else tok)
    return out


def load_items(sql):
    """คืน (columns, rows) โดย rows เป็น list ของ dict"""
    cols = table_columns(sql)
    ncol = len(cols)
    rows = []
    bad = 0
    for m in _INSERT_RE.finditer(sql):
        vals = parse_value_list(m.group(1))
        if len(vals) != ncol:
            bad += 1
            continue
        rows.append(dict(zip(cols, vals)))
    if bad:
        print('WARN: ข้ามแถวที่จำนวนคอลัมน์ไม่ตรง %d แถว' % bad, file=sys.stderr)
    return cols, rows


# --------------------------------------------------------------------- helpers
def as_int(v, default=0):
    if v is None or v == '':
        return default
    try:
        return int(float(v))
    except ValueError:
        return default


def as_i64(v, default=0):
    if v is None or v == '':
        return default
    try:
        return int(v)
    except ValueError:
        try:
            return int(float(v))
        except ValueError:
            return default


def fixed_bytes(text, size):
    """ตัด/เติม \0 ให้พอดี size ไบต์ (Latin-1 แบบ client ใช้ char[])"""
    if not text:
        return b'\0' * size
    raw = text.encode('latin-1', 'replace')
    if len(raw) >= size:
        return raw[:size]
    return raw + b'\0' * (size - len(raw))


def item_record(row):
    """แปลง 1 แถว t_item -> 449 ไบต์ของ stItem"""
    def g(name, default=0):
        return as_int(row.get(name), default)

    seg = bytearray()
    # stTbl_base
    seg += struct.pack(FMT_HEAD, g('a_index', -1))
    # job, stack, fame, level
    seg += struct.pack(FMT_INT, g('a_job_flag', 0))
    seg += struct.pack(FMT_INT, g('a_weight', 0))          # stack count (CItemList ใช้ a_weight)
    seg += struct.pack(FMT_INT, g('a_fame', -1))
    seg += struct.pack(FMT_INT, g('a_level', 0))
    # flag (bigint)
    seg += struct.pack(FMT_I64, as_i64(row.get('a_flag'), 0))
    seg += struct.pack(FMT_INT, g('a_wearing', -1))
    seg += struct.pack(FMT_INT, g('a_type_idx', 0))
    seg += struct.pack(FMT_INT, g('a_subtype_idx', 0))
    # needItemIndex / needItemCount
    for i in range(MAX_MAKE_ITEM_MATERIAL):
        seg += struct.pack(FMT_INT, g('a_need_item%d' % i, -1))
    for i in range(MAX_MAKE_ITEM_MATERIAL):
        seg += struct.pack(FMT_INT, g('a_need_item_count%d' % i, 0))
    # sskill requirements
    seg += struct.pack(FMT_INT, g('a_need_sskill', -1))
    seg += struct.pack(FMT_INT, g('a_need_sskill_level', 0))
    seg += struct.pack(FMT_INT, g('a_need_sskill2', -1))
    seg += struct.pack(FMT_INT, g('a_need_sskill_level2', 0))
    # icon
    seg += struct.pack(FMT_INT, g('a_texture_id', -1))
    seg += struct.pack(FMT_INT, g('a_texture_row', -1))
    seg += struct.pack(FMT_INT, g('a_texture_col', -1))
    # num0..num3, price
    for i in range(4):
        seg += struct.pack(FMT_INT, g('a_num_%d' % i, 0))
    seg += struct.pack(FMT_INT, g('a_price', 0))
    # set0..set4
    for i in range(5):
        seg += struct.pack(FMT_INT, g('a_set_%d' % i, 0))
    # mesh / effect names
    seg += fixed_bytes(row.get('a_file_smc'), DEF_SMC_DEFAULT_LENGTH)
    seg += fixed_bytes(row.get('a_effect_name'), DEF_EFFECT_DEFAULT_LENGTH)
    seg += fixed_bytes(row.get('a_attack_effect_name'), DEF_EFFECT_DEFAULT_LENGTH)
    seg += fixed_bytes(row.get('a_damage_effect_name'), DEF_EFFECT_DEFAULT_LENGTH)
    # jewel option (ไม่ได้ใช้ฝั่งไคลเอนต์รุ่นนี้)
    seg += struct.pack(FMT_INT, 0)
    seg += struct.pack(FMT_INT, 0)
    # rare / socket / origin option
    for i in range(DEF_MAX_ORIGIN_OPTION):
        seg += struct.pack(FMT_INT, g('a_rare_index_%d' % i, -1))
    for i in range(DEF_MAX_ORIGIN_OPTION):
        seg += struct.pack(FMT_INT, g('a_rare_prob_%d' % i, 0))
    # syndicate
    seg += struct.pack(FMT_INT, g('a_rvr_value', 0))
    seg += struct.pack(FMT_INT, g('a_rvr_grade', 0))
    seg += struct.pack(FMT_INT, 0)                          # fortuneIndex (ไม่มีคอลัมน์ใน DB)
    seg += struct.pack('<b', max(-128, min(127, g('a_castle_war', 0))))

    if len(seg) != SIZEOF_STITEM:
        raise SystemExit('BUG: record size %d != %d' % (len(seg), SIZEOF_STITEM))
    return bytes(seg)


# ------------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--sql', default='server_sql/01_data.sql.xz',
                    help='ไฟล์ดัมพ์ SQL (หรือ .xz)')
    ap.add_argument('--out', default='dist', help='โฟลเดอร์ปลายทาง')
    ap.add_argument('--all-rows', action='store_true',
                    help='ไม่กรอง a_enable (ค่าเริ่มต้นกรองแบบเดียวกับเซิร์ฟเวอร์)')
    args = ap.parse_args()

    sql = read_sql(args.sql)
    cols, rows = load_items(sql)
    print('อ่าน t_item ได้ %d แถว (%d คอลัมน์)' % (len(rows), len(cols)))

    if args.all_rows:
        usable = rows
    else:
        usable = [r for r in rows if as_int(r.get('a_enable'), 0) == 1]
    print('แถวที่ a_enable=1 : %d' % len(usable))

    # เรียงตาม a_index เหมือน SELECT ... ORDER BY a_index ของเซิร์ฟเวอร์
    usable.sort(key=lambda r: as_int(r.get('a_index'), 0))

    # กัน index ซ้ำ (ไคลเอนต์เก็บลง std::map ด้วย index)
    seen = set()
    unique = []
    dup = 0
    for r in usable:
        idx = as_int(r.get('a_index'), -1)
        if idx in seen:
            dup += 1
            continue
        seen.add(idx)
        unique.append(r)
    if dup:
        print('ข้าม index ซ้ำ %d แถว' % dup)

    blob = bytearray(struct.pack('<i', len(unique)))
    for r in unique:
        blob += item_record(r)

    os.makedirs(args.out, exist_ok=True)
    for name in ('ItemAll.lod', 'ItemAll_th.lod'):
        path = os.path.join(args.out, name)
        with open(path, 'wb') as f:
            f.write(blob)
        print('เขียน %s (%d ไบต์, %d ไอเท็ม)' % (path, len(blob), len(unique)))

    # สรุปสำหรับตรวจสอบ: นับตาม a_job_flag (บิตคลาส ตาม Engine/Interface/UIPartyAuto.h)
    CLASSES = [(0x01, 'Titan'), (0x02, 'Knight'), (0x04, 'Healer'), (0x08, 'Mage'),
               (0x10, 'Rogue'), (0x20, 'Sorcerer'), (0x40, 'NightShadow')]
    jobs = Counter(as_int(r.get('a_job_flag'), 0) for r in unique)
    print('\nสรุปจำนวนไอเท็มตาม a_job_flag (top 20):')
    for job, cnt in jobs.most_common(20):
        names = '+'.join(n for bit, n in CLASSES if job & bit) or 'ALL/NONE'
        print('  job_flag=%-10d %5d   (%s)' % (job, cnt, names))

    print('')
    for bit, name in CLASSES:
        c = sum(1 for r in unique if as_int(r.get('a_job_flag'), 0) & bit)
        print('ไอเท็มคลาส %-12s (0x%02X): %5d' % (name, bit, c))
    print('ไอเท็มทั้งหมดใน ItemAll.lod: %d' % len(unique))

    print('\nตัวอย่าง 5 รายการแรก:')
    for r in unique[:5]:
        print('  idx=%-6s type=%-2s sub=%-2s name=%s file=%s' % (
            r.get('a_index'), r.get('a_type_idx'), r.get('a_subtype_idx'),
            (r.get('a_name_thai_eng') or r.get('a_name_eng') or r.get('a_name') or '')[:28],
            (r.get('a_file_smc') or '')[:40]))


if __name__ == '__main__':
    main()
