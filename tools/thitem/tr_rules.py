# -*- coding: utf-8 -*-
# แปลชื่อไอเทมอังกฤษ -> ไทย แบบสไตล์เซิร์ฟไทยทางการ: <ประเภท><ชื่อเฉพาะ> <อาชีพ> (ระยะเวลา)
import re

CLASS = {
    'titan': 'ไททัน', 'titans': 'ไททัน', 'knight': 'ไนท์', 'knights': 'ไนท์', 'healer': 'ฮีลเลอร์', 'healers': 'ฮีลเลอร์',
    'mage': 'เมจ', 'mages': 'เมจ', 'rogue': 'โรก', 'rogues': 'โรก', 'rouge': 'โรก', 'sorcerer': 'ซอร์เซอเรอร์',
    'sorceror': 'ซอร์เซอเรอร์', 'sorcerers': 'ซอร์เซอเรอร์', 'nightshadow': 'ไนท์แชโดว์', 'ns': 'ไนท์แชโดว์',
    'ex-rogue': 'เอ็กซ์โรก', 'exrogue': 'เอ็กซ์โรก', 'archmage': 'อาร์คเมจ', 'arch-mage': 'อาร์คเมจ',
}
# คำบอกประเภท (ตัดออกแล้วใช้คำนามไทยตาม subtype แทน)
PART = {
    'armor': 'เสื้อ', 'shirt': 'เสื้อ', 'tunic': 'เสื้อ', 'breastplate': 'เสื้อ', 'mail': 'เสื้อ', 'top': 'เสื้อ',
    'jacket': 'เสื้อ', 'robe': 'เสื้อ', 'uniform': 'ชุด', 'costume': 'ชุด', 'suit': 'ชุด', 'mageshirt': 'เสื้อ',
    'pants': 'กางเกง', 'pant': 'กางเกง', 'legguards': 'กางเกง', 'legplates': 'กางเกง', 'bottom': 'กางเกง',
    'bottoms': 'กางเกง', 'magepant': 'กางเกง', 'skirt': 'กระโปรง',
    'gloves': 'ถุงมือ', 'glove': 'ถุงมือ', 'gauntlets': 'ถุงมือ', 'bracer': 'ถุงมือ', 'bracelet': 'ถุงมือ',
    'arm': 'ถุงมือ', 'band': '', 'strap': 'ถุงมือ',
    'boots': 'รองเท้า', 'boot': 'รองเท้า', 'warboots': 'รองเท้า', 'shoes': 'รองเท้า', 'sandals': 'รองเท้าแตะ',
    'helmet': 'หมวก', 'helm': 'หมวก', 'hat': 'หมวก', 'cap': 'หมวก', 'hood': 'หมวก', 'circlet': 'มงกุฎ',
    'hair-deco': 'ที่คาดผม', 'evil-headband': 'ที่คาดผมอีวิล', 'headband': 'ที่คาดผม', 'mask': 'หน้ากาก', 'sunglass': 'แว่นกันแดด',
    'sunglasses': 'แว่นกันแดด', 'shield': 'โล่', 'wing': 'ปีก', 'wings': 'ปีก',
    'sword': 'ดาบ', 'blade': 'ดาบใหญ่', 'axe': 'ขวาน', 'broadaxe': 'ขวาน', 'bow': 'ธนู', 'crossbow': 'หน้าไม้',
    'staff': 'ไม้เท้า', 'wand': 'ไม้เท้า', 'dagger': 'มีดสั้น', 'daggers': 'มีดสั้น', 'scythe': 'เคียว',
    'polearm': 'คทา', 'fallarm': 'คทา', 'soul': 'สปิริต', 'katar': 'กรงเล็บ', 'hammer': 'ค้อน',
}
WEAPON_NOUN = {0: 'ดาบ', 1: 'หน้าไม้', 2: 'ไม้เท้า', 3: 'ดาบใหญ่', 4: 'ขวาน', 5: 'ไม้เท้าสั้น', 6: 'ธนู', 7: 'มีดสั้น',
               11: 'ดาบคู่', 12: 'คทา', 13: 'เคียว', 14: 'คทา', 15: 'สปิริต'}
WEAR_NOUN = {0: 'หมวก', 1: 'เสื้อ', 2: 'กางเกง', 3: 'ถุงมือ', 4: 'รองเท้า', 5: 'โล่', 6: 'ปีก', 7: 'ชุด'}
# ชื่อเฉพาะ / ธีม (ทับศัพท์แบบเซิร์ฟไทย)
WORD = {
    'great': 'เกรท', 'masterpiece': 'มาสเตอร์พีซ', 'skillful': 'สกิลฟูล', 'dilamun': 'ดิลามุน', 'kailux': 'ไคลักซ์',
    'theoricus': 'ธีโอริคัส', 'honorise': 'ออนอไรซ์', 'guardian': 'การ์เดียน', 'spirit': 'สปิริต', 'dwelling': 'ดเวลลิ่ง',
    'natin': 'นาติน', 'saera': 'แซรา', 'taron': 'ทารอน', 'robben': 'ร็อบเบน', 'sogen': 'โซเกน', 'mai': 'ไม', 'clo': 'โคล',
    'arzhtan': 'อาร์สรัน', 'parkhas': 'พาร์กัส', 'anat': 'เอนาส', 'ifrit': 'อีฟรีท', 'raphid': 'ราเฟียส',
    'stinger': 'สตริงเกอร์', 'rombe': 'รอมบ์', 'demor': 'เดมอร์', 'nuan': 'โนแอน', 'crem': 'เครม', 'lebru': 'เลบรู',
    'vallie': 'วัลลี', 'lumirhum': 'ลูมิรุม', 'blanc': 'บลองค์', 'luming': 'ลูมิง', 'prierr': 'พรีแอร์',
    'damieng': 'ดาเมียง', 'lai': 'ลาย', 'tireon': 'ไทเรียน', 'krone': 'โครน', 'avana': 'อาวานา', 'hiri': 'ฮิริ',
    'grid': 'กริด', 'suhan': 'ซูฮาน', 'scowl': 'สเคาว์ล', 'terrell': 'เทอร์เรล', 'esso': 'เอสโซ', 'dard': 'ดาร์ด',
    'reza': 'เรซา', 'ella': 'เอลลา', 'arthur': 'อาเธอร์', 'phlahm': 'ฟลาห์ม', 'phlahmdi': 'ฟลาห์มดิ',
    'archlass': 'อาร์คลาส', 'ishla': 'อิชลา', 'dalian': 'ดาเลียน', 'nashal': 'นาชาล', 'magi': 'มากิ', 'straw': 'สตรอว์',
    'elemental': 'เอเลเมนทัล', 'realized': 'เรียลไลซ์', 'colorless': 'ไร้สี', 'burner': 'เบิร์นเนอร์', 'lation': 'เลชั่น',
    'noblesse': 'โนเบลส', 'artisan': 'อาร์ทิซาน', 'alchemist': 'อัลเคมิสต์', 'master': 'มาสเตอร์', 'expert': 'เอ็กซ์เปิร์ต',
    'shadow': 'แชโดว์', 'night': 'ไนท์', 'chaos': 'เคออส', 'heavy': 'เฮฟวี่', 'metal': 'เมทัล', 'plate': 'เพลท',
    'leather': 'หนัง', 'dragon': 'มังกร', 'black': 'ดำ', 'white': 'ขาว', 'red': 'แดง', 'blue': 'น้ำเงิน', 'pink': 'ชมพู',
    'gold': 'ทอง', 'golden': 'ทองคำ', 'silver': 'เงิน', 'green': 'เขียว', 'yellow': 'เหลือง', 'brown': 'น้ำตาล',
    'purple': 'ม่วง', 'dark': 'ดาร์ก', 'holy': 'โฮลี่', 'evil': 'อีวิล', 'fire': 'ไฟ', 'wind': 'ลม', 'water': 'น้ำ',
    'earth': 'ดิน', 'deadly': 'มรณะ', 'poison': 'พิษ', 'fantastic': 'แฟนตาสติก', 'luxurious': 'หรูหรา',
    'elegant': 'สง่างาม', 'gorgeous': 'สุดหรู', 'shining': 'เรืองแสง', 'giant': 'ยักษ์', 'siege': 'ซีจ', 'yaksa': 'ยักษา',
    'wraith': 'เรธ', 'balrog': 'บัลร็อก', 'gargoyle': 'การ์กอยล์', 'elquines': 'เอลควินส์', 'aprone': 'อาโปรน',
    'punisher': 'พันนิชเชอร์', 'gnoll': 'โนล', 'breaker': 'เบรกเกอร์', 'tonita': 'โทนิต้า', 'lukah': 'ลูคาห์',
    'killbejer': 'คิลเบเจอร์', 'ruhcenuss': 'รูเซนัส', 'shezhme': 'เชซเม', 'diesel': 'ดีเซล', 'guitar': 'กีตาร์',
    'fashion': 'แฟชั่น', 'promo': 'โปรโม', 'homecoming': 'โฮมคัมมิ่ง', 'ex-seeklock': 'เอ็กซ์ซีคล็อก',
    'seeklock': 'ซีคล็อก', 'armored': 'หุ้มเกราะ', 'pure': 'เพียว', 'arch': 'อาร์ค', 'legion': 'ลีเจียน',
    'robbenl': 'ร็อบเบน', 'sogenl': 'โซเกน', 'saeral': 'แซรา', 'whetstone': 'หินลับ',
    'pumpkin': 'ฟักทอง', 'ghost': 'ผี', 'owl': 'นกฮูก', 'bila': 'บิลา', 'novice': 'มือใหม่', 'castellan': 'เจ้าปราสาท',
    'conqueror': 'ผู้พิชิต', 'king': 'ราชา', 'hero': 'ฮีโร่', 'angel': 'เทวดา', 'devil': 'ปีศาจ', 'tyrant': 'ไทแรนท์',
    'lucky': 'นำโชค', 'egeha': 'เอเกฮา', 'raindrop': 'หยดฝน', 'snowflakes': 'เกล็ดหิมะ', 'fiery': 'เพลิง',
    'sincere': 'จริงใจ', 'olympic': 'โอลิมปิก', 'western': 'คาวบอย', 'oriard': 'โอริอาร์ด', 'arzh': 'อาร์ส',
}
THEME = {  # ธีมชุดแต่ง
    'school': 'นักเรียน', 'carnival': 'เฟสติวัล', 'japanese': 'ญี่ปุ่น', 'pirate': 'โจรสลัด', 'halloween': 'ฮาโลวีน',
    'snowman': 'สโนว์แมน', 'matsuri': 'มัตสึริ', 'birthday': 'วันเกิด', 'swimming': 'ว่ายน้ำ', 'santa': 'ซานต้า',
    'valentine': 'วาเลนไทน์', 'greek': 'กรีก', 'cowboy': 'คาวบอย', 'wedding': 'แต่งงาน', 'clown': 'ตัวตลก',
    'azmino': 'อาซมิโน', 'taihoku': 'ไทโฮคุ', 'acagi': 'อาคางิ', 'seiguku': 'เซกุคุ', 'souryu': 'โซริว',
    'setsunin': 'เซทสึนิน', 'kusachnin': 'คุซาจนิน', 'tezaka': 'เทซากะ', 'aimotzu': 'ไอโมทสึ', 'cazuki': 'คาซึกิ',
    'sakiiro': 'ซากิอิโร', 'hosino': 'โฮชิโนะ', 'aukage': 'อาโอคาเงะ', 'momosiro': 'โมโมชิโร่', 'gamigo': 'กามิโก้',
    'fam': 'แฟม', 'hawaii': 'ฮาวาย', 'reporter': 'นักข่าว', 'journalist': 'นักข่าว', 'trader': 'พ่อค้า',
    'adventurer': 'นักผจญภัย', 'nurse': 'พยาบาล', 'police': 'ตำรวจ', 'xmas': 'คริสต์มาส', 'christmas': 'คริสต์มาส',
}

def dur(s):
    """ดึงระยะเวลา -> (ข้อความที่เหลือ, ' (7 วัน)')"""
    out = ''
    pats = [(r'\(?\b(\d+)\s*(?:days?)\)?', '{} วัน'), (r'\(?\b(\d+)\s*(?:hours?|hrs?|hr)\)?', '{} ชม.'),
            (r'\(?\b(\d+)\s*(?:months?)\)?', '{} เดือน'), (r'\(\s*unlimited\s*\)|\bunlimited\b', 'ถาวร')]
    for p, f in pats:
        m = re.search(p, s, re.I)
        if m:
            out = ' (' + (f.format(m.group(1)) if m.groups() else f) + ')'
            s = (s[:m.start()] + ' ' + s[m.end():]).strip()
            break
    return s, out

def tokens(s):
    return re.findall(r"[A-Za-z][A-Za-z\-]*(?:'s)?|\+\d+|\d+", s)

def compose(name, typ, sub):
    """แปลชื่อชุด/อาวุธ (type 0/1) แบบมีโครงสร้าง; คืน None ถ้ามีคำที่ไม่รู้จัก"""
    s, d = dur(name)
    s = s.replace('[', ' ').replace(']', ' ').replace('(', ' ').replace(')', ' ')
    s = re.sub(r'\s+-\s+|-(?=(Titan|Knight|Healer|Mage|Rogue|Sorcerer)\b)', ' ', s, flags=re.I)
    plus = ''
    m = re.search(r'\+(\d+)', s)
    if m: plus = '+' + m.group(1) + ' '; s = s.replace(m.group(0), ' ')
    of = ''
    m = re.search(r"\bof\s+(.+)$", s, re.I)
    if m and typ in (0, 1):
        tail = [WORD.get(w.lower().replace("'s", '')) for w in tokens(m.group(1)) if w.lower() != 'the']
        if all(tail): of = 'แห่ง' + ''.join(tail); s = s[:m.start()]
    cls = []; noun = ''; theme = []; words = []
    s = s.replace('/', ' '); toks = tokens(s); low = [t.lower().replace("'s", '') for t in toks]
    i = 0
    while i < len(low):
        w = low[i]
        if w in ('the', 'for', 'item', 'set', 'of'): i += 1; continue
        if w == 'great' and i + 1 < len(low) and low[i + 1] == 'sword': noun = 'ดาบใหญ่'; i += 2; continue
        if w == 'long' and i + 1 < len(low) and low[i + 1] == 'sword': noun = 'ดาบยาว'; i += 2; continue
        if w == 'dual' and i + 1 < len(low) and low[i + 1] in ('sword', 'swords'): noun = 'ดาบคู่'; i += 2; continue
        if w == 'short' and i + 1 < len(low) and low[i + 1] == 'staff': noun = 'ไม้เท้าสั้น'; i += 2; continue
        if w == 'swimming' and i + 1 < len(low) and low[i + 1] == 'suit': theme.append('ชุดว่ายน้ำ'); i += 2; continue
        if w == 'night' and i + 1 < len(low) and low[i + 1] == 'shadow': cls.append(CLASS['nightshadow']); i += 2; continue
        if w == 'arch' and i + 1 < len(low) and low[i + 1] == 'mage': cls.append(CLASS['archmage']); i += 2; continue
        if w in CLASS: cls.append(CLASS[w]); i += 1; continue
        if w in PART:
            if PART[w] and noun in ('', 'ชุด'): noun = PART[w]
            i += 1; continue
        if w in THEME: theme.append(THEME[w]); i += 1; continue
        if w in WORD: words.append(WORD[w]); i += 1; continue
        return None
    if typ == 0 and sub in WEAPON_NOUN and noun not in ('ดาบยาว',): noun = WEAPON_NOUN[sub]
    if typ == 1 and not noun: noun = WEAR_NOUN.get(sub, '')
    if typ == 1 and noun == '' and sub == 7: noun = 'ชุด'
    body = ''.join(theme) + ''.join(words)
    if 'ชุดว่ายน้ำ' in theme and noun in ('ชุด',): noun = ''
    t = plus + noun + body + of
    cls = list(dict.fromkeys(cls))
    if cls: t += ' ' + '/'.join(cls)
    return (t + d).strip()
