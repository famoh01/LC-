import os, collections
from common import *
from tr_client import KEEP, TR
from tr_misc import OPT, set_th, SKD, SSK, AFF, ACT
from tr_npc import NPC, npc_desc
from tr_title import fix_desc
from tr_skill import skill_th
from tr_quest import quest_th
from tr_skdesc import fix_skdesc

OUT = '/home/user/client_overlay/patches/003_ตัวเลือก_NPC_หน้าต่าง_ไทย'
LS = OUT + '/Local/th/String'
os.makedirs(LS, exist_ok=True); os.makedirs(OUT + '/Data', exist_ok=True)
REP = collections.OrderedDict(); LEFT = collections.defaultdict(list)
enc = lambda s: s.encode('cp874', 'replace')

def process(name, src, cnt, fixer, dst=None):
    nmax, rows = read_str(src, cnt)
    out = []; st = collections.Counter()
    for idx, ss in rows:
        vals = [b.decode('cp874', 'replace') for b in ss]; new = list(ss)
        for k in range(cnt):
            v = vals[k]
            if not isen(v): continue
            st['en_before'] += 1
            t = fixer(idx, k, v)
            if t and (isth(t) or t == v or (name=='strClient' and idx in TR)):
                if t != v: new[k] = enc(t); st['fixed'] += 1
                else: st['kept'] += 1
            else:
                st['left'] += 1; LEFT[name].append((idx, k, v))
        out.append([idx, new])
    write_str(dst or f'{LS}/{name}_th.lod', nmax, out)
    REP[name] = dict(st)

# ---------- strClient
T = {int(r['a_index']): r['a_string_thai'] for r in table('t_string')}
def f_client(i, k, v):
    if i in KEEP: return v
    if i in TR: return TR[i]
    t = T.get(i, '')
    if ok(t) and fmt(t) == fmt(v): return t.rstrip('\n') if not v.endswith('\n') else t
    return None
process('strClient', CL, 1, f_client)

# ---------- options
TO = {int(r['a_index']): r['a_name_thai'] for r in table('t_option')}
process('strOption', '/tmp/ls/th/strOption_th.lod', 1, lambda i, k, v: OPT.get(i) or (TO.get(i) if ok(TO.get(i, '')) else None))
TR_ = {int(r['a_index']): r['a_prefix_thai'] for r in table('t_rareoption')}
process('strRareOption', '/tmp/ls/th/strRareOption_th.lod', 1, lambda i, k, v: TR_.get(i) if ok(TR_.get(i, '')) else None)
process('strSetItem', '/tmp/ls/th/strSetItem_th.lod', 1, lambda i, k, v: set_th(v))

# ---------- NPC
TN = {int(r['a_index']): r for r in table('t_npc')}
M = {int(a): b for a, b in json.load(open('/tmp/ls/old/parsed.json'))['M'].items()}
def f_npc(i, k, v):
    r = TN.get(i, {})
    if k == 0:
        for c in (r.get('a_name_thai', ''), M.get(i, '')):
            if ok(c): return c.strip()
        return NPC.get(v)
    c = r.get('a_descr_thai', '')
    if ok(c): return c.strip()
    return npc_desc(v)
process('strNpcName', '/tmp/ls/th/strNpcName_th.lod', 2, f_npc)

# ---------- skills (names stay English like official TH client; desc/tooltip -> Thai)
TK = {int(r['a_index']): r for r in table('t_skill')}
def f_skill(i, k, v):
    if k == 0: return skill_th(v) or v
    c = TK.get(i, {}).get('a_client_description_thai' if k == 1 else 'a_client_tooltip_thai', '')
    if ok(c): return c
    return SKD.get(v)
process('strSkill', '/tmp/ls/th/strSkill_th.lod', 3, f_skill)
# second pass: English words inside Thai skill descriptions
_n, _r = read_str(f'{LS}/strSkill_th.lod', 3); _o = []; _c = 0
for idx, ss in _r:
    ss = list(ss)
    for k in (1, 2):
        v = ss[k].decode('cp874', 'replace'); w = fix_skdesc(v)
        if w != v: ss[k] = enc(w); _c += 1
    _o.append([idx, ss])
write_str(f'{LS}/strSkill_th.lod', _n, _o); REP['strSkill_desc_words'] = _c
process('strSSkill', '/tmp/ls/th/strSSkill_th.lod', 2, lambda i, k, v: SSK.get(i, (None, None))[k])
TA = {int(r['a_index']): r['a_name_thai'] for r in table('t_action')}
process('strAction', '/tmp/ls/th/strAction_th.lod', 2, lambda i, k, v: ACT.get(i) or (TA.get(i) if k == 0 and ok(TA.get(i, '')) else None))
process('strAffinity', '/tmp/ls/th/strAffinity_th.lod', 1, lambda i, k, v: AFF.get(i))

# ---------- quests (titles shown at NPC)
TQ = {int(r['a_index']): r for r in table('t_quest')}
def f_quest(i, k, v):
    r = TQ.get(i, {})
    c = r.get(['a_name_thai', 'a_desc_thai', 'a_desc2_thai', 'a_desc3_thai'][k], '')
    if ok(c): return c.strip()
    return quest_th(v) if k == 0 else None
process('strQuest', '/tmp/ls/th/strQuest_th.lod', 4, f_quest)

# ---------- strItem: title names back to ORIGINAL English, title desc -> Thai, jewel desc words
recs = json.load(open('title_recs.json')); TIT = {it for _, it in recs if it > 0}
TNAME = {5006:'Korea Champion 2009',5007:'World Tournament Champion 2009',5008:'World Tournament Runner-up 2009',5009:'World Tournament 3rd Place 2009',6250:'Title Item'}
TDESC = {5010: 'ทีมชาติทัวร์นาเมนต์โลก', 9060: 'เกมมาสเตอร์ของ Fam Hawaii', 9349: '[กิจกรรม] ฉายาคาออส', 9350: '[กิจกรรม] ฉายาครบรอบ'}
JW = [(r'Chaos Jewels?', 'อัญมณีคาออส'), (r'[Jj]ewelry', 'อัญมณี'), (r'[Jj]ewels?\b', 'อัญมณี'), (r'\bjewe\b', 'อัญมณี'), (r'Socket', 'ช่องเจาะ'),
      (r'Middle [Gg]rade', 'ระดับกลาง'), (r'[Aa]dvanced [Gg]rade', 'ระดับสูง'), (r'[Pp]latinum [Gg]rade', 'ระดับแพลทินัม'), (r'[Pp]latinum', 'แพลทินัม'),
      (r'Locked cas[eh] of', 'กล่องล็อก'), (r'Gold Tokens', 'โกลด์โทเค็น'), (r'random ', ''), (r'Fusion', 'การหลอม'), (r'General', 'ทั่วไป')]
def items(src, orig, dst, local):
    nmax, rows = read_str(src, 2); _, O = L(orig, 2)
    TI = json.load(open('/home/user/thitem/t_item.json'))
    out = []; st = collections.Counter()
    for idx, (nb, db) in rows:
        n, d = nb.decode('cp874', 'replace'), db.decode('cp874', 'replace')
        if idx in TIT:
            on = O.get(idx, ['', ''])[0]
            if on.strip() and not isth(on) and on != n: nb = enc(on); st['title_name_en'] += 1
            if idx in TNAME and not on.strip(): nb = enc(TNAME[idx]); st['title_name_en'] += 1
            if idx in TDESC and isen(d): d = TDESC[idx]
            d2 = fix_desc(d)
            if d2 != db.decode('cp874','replace'): db = enc(d2); st['title_desc_th'] += 1
        elif ('มณี' in n) and re.search('[Jj]ewel|Socket', d):
            for a, b in JW: d = re.sub(a, b, d)
            db = enc(d); st['jewel_desc'] += 1
        out.append([idx, [nb, db]])
    write_str(dst, nmax, out); REP['strItem_' + local] = dict(st)
P2 = '/home/user/client_overlay/patches/002_ชื่อไอเทมไทยครบ'
items(P2 + '/Local/th/String/strItem_th.lod', '/home/user/thitem/backup_shop_th2/Local_strItem_th.lod', LS + '/strItem_th.lod', 'Local')
items(P2 + '/Data/strItem_th.lod', '/home/user/thitem/backup_shop_th2/Data_strItem_th.lod', OUT + '/Data/strItem_th.lod', 'Data')

for k, v in REP.items(): print(k, v)
json.dump({k: v for k, v in LEFT.items()}, open('left.json', 'w'), ensure_ascii=False, indent=0)
for k, v in LEFT.items(): print('LEFT', k, len(v), v[:6])
