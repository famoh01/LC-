#!/usr/bin/env python3
# แก้ราคาที่ผิดใน catalog.lod (ฝั่งไคลเอนต์) + สร้าง SQL แก้ t_catalog (ฝั่งเซิร์ฟ) ให้ตรงกัน
import sys; sys.path.insert(0, '/home/user/thshop'); from lodlib import read_catalog, write_catalog
PRICES = {349: 3000, 205: 2500, 551: 500, 552: 1000, 822: 2000, 898: 1500,
          880: 1500, 881: 1500, 882: 1500, 883: 1500, 884: 1500, 885: 1500, 886: 1500}
src, dst, sqlout = sys.argv[1:4]
n, items = read_catalog(src)
done = {}
for it in items:
    if it['idx'] in PRICES:
        done[it['idx']] = (it['cash'], PRICES[it['idx']]); it['cash'] = PRICES[it['idx']]
assert set(done) == set(PRICES), set(PRICES) - set(done)
write_catalog(dst, n, items)
n2, chk = read_catalog(dst)
assert n2 == n and len(chk) == len(items) and all(c['cash'] == PRICES[c['idx']] for c in chk if c['idx'] in PRICES)
with open(sqlout, 'w', encoding='utf-8') as f:
    f.write('-- Fam Hawaii: แก้ราคาร้านแคชที่ผิด (ตรงกับ Data/catalog.lod ฝั่งไคลเอนต์) รันซ้ำได้\n')
    for k, (old, new) in sorted(done.items()):
        f.write(f'UPDATE t_catalog SET a_cash={new} WHERE a_ctid={k}; -- เดิม {old}\n')
for k, (o, nw) in sorted(done.items()): print(k, o, '->', nw)
