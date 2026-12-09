#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ตรวจ ItemAll.lod ที่สร้างขึ้น เทียบกับตาราง t_item ใน SQL แบบอิสระจากตัวสร้าง

    python3 tools/verify_itemall_lod.py --sql server_sql/01_data.sql.xz --lod dist/ItemAll_th.lod
"""
import argparse
import struct
import sys
from collections import Counter

from make_itemall_lod import (SIZEOF_STITEM, read_sql, load_items, as_int,
                              as_i64, fixed_bytes)


def get_str(rec, off, size):
    raw = rec[off:off + size]
    return raw.split(b'\0', 1)[0].decode('latin-1', 'replace')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sql', default='server_sql/01_data.sql.xz')
    ap.add_argument('--lod', default='dist/ItemAll_th.lod')
    a = ap.parse_args()

    blob = open(a.lod, 'rb').read()
    count = struct.unpack_from('<i', blob, 0)[0]
    expect = 4 + count * SIZEOF_STITEM
    print('ไฟล์ %s: %d ไบต์, count=%d, คาดหวัง %d ไบต์' % (a.lod, len(blob), count, expect))
    if len(blob) != expect:
        print('FAIL: ขนาดไฟล์ไม่ตรงกับ count * %d' % SIZEOF_STITEM)
        return 1

    recs = [blob[4 + i * SIZEOF_STITEM: 4 + (i + 1) * SIZEOF_STITEM] for i in range(count)]
    idxs = [struct.unpack_from('<i', r, 0)[0] for r in recs]
    print('index ซ้ำ: %d' % (len(idxs) - len(set(idxs))))
    print('index เรียงจากน้อยไปมาก: %s' % (idxs == sorted(idxs)))

    # --- เทียบกับ SQL ---
    _, rows = load_items(read_sql(a.sql))
    db = {as_int(r.get('a_index'), -1): r for r in rows if as_int(r.get('a_enable'), 0) == 1}
    print('แถว a_enable=1 ใน DB: %d' % len(db))
    missing = set(db) - set(idxs)
    extra = set(idxs) - set(db)
    print('ไอเท็มใน DB ที่ lod ไม่มี: %d' % len(missing))
    print('ไอเท็มใน lod ที่ DB ไม่มี: %d' % len(extra))

    # --- ตรวจ 200 ระเบียนแบบสุ่มเชิงกำหนด (ทุก ๆ n) เทียบค่าจริง ---
    step = max(1, count // 200)
    bad = 0
    for i in range(0, count, step):
        rec, idx = recs[i], idxs[i]
        row = db.get(idx)
        if row is None:
            bad += 1
            continue
        checks = [
            ('type', struct.unpack_from('<i', rec, 32)[0], as_int(row.get('a_type_idx'))),
            ('subType', struct.unpack_from('<i', rec, 36)[0], as_int(row.get('a_subtype_idx'))),
            ('level', struct.unpack_from('<i', rec, 16)[0], as_int(row.get('a_level'))),
            ('price', struct.unpack_from('<i', rec, 164)[0], as_int(row.get('a_price'))),
            ('flag', struct.unpack_from('<q', rec, 20)[0], as_i64(row.get('a_flag'))),
            ('num0', struct.unpack_from('<i', rec, 148)[0], as_int(row.get('a_num_0'))),
            ('fileSMC', get_str(rec, 188, 64), (row.get('a_file_smc') or '')),
        ]
        for name, got, want in checks:
            if got != want:
                print('MISMATCH idx=%d %s: lod=%r db=%r' % (idx, name, got, want))
                bad += 1
                if bad > 20:
                    print('...หยุดรายงาน')
                    return 1
    print('ตรวจตัวอย่าง %d ระเบียน: ผิดพลาด %d จุด' % (count // step, bad))

    # --- สรุป Night Shadow (JF_NIGHTSHADOW = 0x40) ---
    jobs = Counter(struct.unpack_from('<i', r, 4)[0] for r in recs)
    ns = sum(1 for r in recs if struct.unpack_from('<i', r, 4)[0] & 0x40)
    print('\nไอเท็ม Night Shadow (a_job_flag & 0x40) ใน lod ใหม่: %d' % ns)
    print('ไอเท็มทั้งหมดใน lod ใหม่: %d' % count)
    print('จำนวนไอเท็มตาม a_job_flag: %s' % dict(sorted(jobs.items(), key=lambda kv: -kv[1])[:10]))

    ok = (bad == 0 and not missing and not extra and len(set(idxs)) == count)
    print('\n%s' % ('VERIFY OK' if ok else 'VERIFY FAILED'))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
