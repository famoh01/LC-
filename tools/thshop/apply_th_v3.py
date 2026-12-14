# ใส่ชื่อไทย v3 ลง catalog.lod + strItem_th.lod (Data และ Local/th/String)
# usage: python3 apply_th_v3.py <catalog.lod> <Data/strItem_th.lod> <Local/strItem_th.lod> <cat.sql> <OUT>
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lodlib import read_catalog, write_catalog, read_str, write_str
from th_names_v3 import N
CAT, SD, SL, SQL, OUT = sys.argv[1:6]
TH = re.compile('[\u0e00-\u0e7f]')
dec = lambda b: b.decode('cp874', 'replace')
def enc(s):
    b = s.encode('cp874')            # ต้องเข้ารหัสได้ทุกตัว (ห้ามมี ?)
    return b
COMB = set(chr(c) for c in [0x0E31] + list(range(0x0E34, 0x0E3B)) + list(range(0x0E47, 0x0E4F)))
width = lambda s: sum(1 for ch in s if ch not in COMB)

# รายการที่เซิร์ฟเปิดขาย
srv = {}
for l in open(SQL, encoding='utf-8', errors='replace'):
    m = re.match(r"INSERT INTO `t_catalog` VALUES \('(\d+)'", l)
    if m:
        v = re.findall(r"'((?:[^'\\]|\\.)*)'", l); srv[int(v[0])] = int(v[8])

# ---------- strItem_th.lod (ชื่อในกระเป๋า) ----------
os.makedirs(OUT + '/Data', exist_ok=True); os.makedirs(OUT + '/Local/th/String', exist_ok=True)
for src, dst in ((SD, OUT + '/Data/strItem_th.lod'), (SL, OUT + '/Local/th/String/strItem_th.lod')):
    raw = open(src, 'rb').read()
    nmax, rows = read_str(src, 2)
    write_str('/tmp/_rt.lod', nmax, rows); assert open('/tmp/_rt.lod', 'rb').read() == raw, 'roundtrip ' + src
    have = {r[0]: r for r in rows}; ch = 0
    for i, (nm, ds) in N.items():
        r = have.get(i)
        if r is None: continue                       # ไม่เพิ่มแถวใหม่ (คงโครงสร้างเดิม)
        r[1][0] = enc(nm)
        if ds and not TH.search(dec(r[1][1])): r[1][1] = enc(ds)
        elif ds and dec(r[1][1]).startswith(('[Cash', '[Charged', '[Titan', 'P1')): r[1][1] = enc(ds)
        ch += 1
    write_str(dst, nmax, rows)
    print('strItem', os.path.relpath(dst, OUT), 'แก้ชื่อ', ch, 'แถว')

# ---------- catalog.lod (ร้านแคช) ----------
n, cat = read_catalog(CAT)
raw = open(CAT, 'rb').read(); write_catalog('/tmp/_rt.lod', n, cat); assert open('/tmp/_rt.lod', 'rb').read() == raw
def fit(s, w):
    if width(s) <= w: return s
    out = ''
    for c in s:
        if c not in COMB and width(out) >= w - 2: break
        out += c
    return out.rstrip() + '..'
fixed = []; left = []
for it in cat:
    nm = dec(it['name'])
    if TH.search(nm) or not it['list']: continue
    lst = it['list']
    if len(lst) == 1:
        i, _, plus, _, cnt = lst[0]
        if i not in N: continue
        s = N[i][0] + (' +%d' % plus if plus else '') + (' x%d' % cnt if cnt > 1 else '')
        it['name'] = enc(fit(s, 28))
        if N[i][1] and not TH.search(dec(it['desc'])): it['desc'] = enc(N[i][1])
        elif N[i][1]: it['desc'] = enc(N[i][1])
    else:
        if lst[0][0] not in N: continue
        it['name'] = enc(fit('แพ็ก ' + N[lst[0][0]][0], 26))
    if it['enable'] and srv.get(it['idx']) == 1: fixed.append((it['idx'], it['cash'], nm, dec(it['name'])))
for it in cat:
    if it['enable'] and srv.get(it['idx']) == 1 and not TH.search(dec(it['name'])): left.append((it['idx'], dec(it['name'])))
write_catalog(OUT + '/Data/catalog.lod', n, cat)
print('catalog: แปลรายการที่เปิดขาย', len(fixed), 'รายการ | ยังเป็นอังกฤษ', len(left), left[:10])
over = [f for f in fixed if width(f[3]) > 28]
print('ชื่อยาวเกิน 28:', over)
import json
json.dump(fixed, open(OUT + '/_translated.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
