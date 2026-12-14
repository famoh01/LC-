# -*- coding: utf-8 -*-
import sys, json, re
sys.path.insert(0, '/home/user/thshop'); sys.path.insert(0, '/home/user/thitem')
from lodlib import read_str
import tr_rules as R, tr_more as M
from tr_ko import ko
from tr_manual import MAN
isth = lambda s: any('\u0e00' <= c <= '\u0e7f' for c in s)
T = {int(k): v for k, v in json.load(open('/home/user/thitem/t_item.json', encoding='utf-8')).items()}
un = lambda s: (s or '').replace("\\\\'", "'").replace("\\'", "'").replace('\\"', '"')
OFF = {}
for v in T.values():
    th, us = un(v['a_name_thai']), un(v['a_name_usa'])
    if isth(th) and us: OFF.setdefault(us.strip().lower(), th)
MANL = {k.lower(): v for k, v in MAN.items()}
GUESS = [('crossbow', (0, 1)), ('dual sword', (0, 11)), ('short staff', (0, 5)), ('sword', (0, 0)), ('axe', (0, 4)),
         ('bow', (0, 6)), ('dagger', (0, 7)), ('staff', (0, 2)), ('wand', (0, 5)), ('scythe', (0, 13)), ('fallarm', (0, 12)),
         ('polearm', (0, 14)), ('shield', (1, 5)), ('armor', (1, 1)), ('shirt', (1, 1)), ('jacket', (1, 1)), ('pants', (1, 2)),
         ('gloves', (1, 3)), ('boots', (1, 4)), ('helmet', (1, 0)), ('helm', (1, 0)), ('hood', (1, 0)), ('hat', (1, 0)), ('costume', (1, 7))]
def tr(en, idx):
    e = re.sub(r'\s+', ' ', en).strip(); l = e.lower()
    if l in MANL: return MANL[l]
    if l in OFF: return OFF[l]
    r = M.fam(e)
    if r: return r
    v = T.get(idx)
    ts = (int(v['a_type_idx']), int(v['a_subtype_idx'])) if v else next((g for k, g in GUESS if k in l), None)
    if ts and ts[0] in (0, 1):
        r = R.compose(e, *ts)
        if r: return r
    return None
def build(src):
    nmax, rows = read_str(src, 2)
    stat = {'keep': 0, 'titem': 0, 'tr': 0, 'empty': 0, 'miss': []}
    out = []
    for idx, (nb, db) in rows:
        n = nb.decode('cp874', 'replace')
        if not n.strip():
            v = T.get(idx); new = None
            if v and v['a_enable'] == '1':
                th = un(v['a_name_thai'])
                new = th if isth(th) else ko(un(v['a_name'])) if v['a_name'] else None
            if new: stat['fill'] = stat.get('fill', 0) + 1; out.append([idx, [new.encode('cp874', 'replace'), db]])
            else: stat['empty'] += 1; out.append([idx, [nb, db]])
            continue
        if isth(n) or re.fullmatch(r'[\d\W_]*', n):
            stat['keep'] += 1; out.append([idx, [nb, db]]); continue
        v = T.get(idx); th = un(v['a_name_thai']) if v else ''
        if isth(th) and not th.startswith('t_item'): new = th; stat['titem'] += 1
        else:
            new = tr(n, idx) or (ko(un(v['a_name'])) if v and v['a_name'] else None)
            if new: stat['tr'] += 1
            else: stat['miss'].append((idx, n)); new = None
        out.append([idx, [new.encode('cp874', 'replace') if new else nb, db]])
    return nmax, out, stat
def build_data(src, LN):
    nmax, rows = read_str(src, 2); out = []; c = 0; miss = []
    for idx, (nb, db) in rows:
        n = nb.decode('cp874', 'replace')
        if n.strip() and not isth(n) and not re.fullmatch(r'[\d\W_]*', n):
            v = T.get(idx)
            new = LN.get(idx) if isth(LN.get(idx, '')) else (ko(un(v['a_name'])) if v and v['a_name'] else None) or tr(n, idx)
            if new: c += 1; nb = new.encode('cp874', 'replace')
            else: miss.append((idx, n))
        out.append([idx, [nb, db]])
    return nmax, out, c, miss
if __name__ == '__main__':
    nmax, out, st = build('/home/user/shop_th2/Local/th/String/strItem_th.lod')
    print({k: (v if k != 'miss' else len(v)) for k, v in st.items()})
    from collections import Counter
    print(Counter(n for _, n in st['miss']).most_common(80))
