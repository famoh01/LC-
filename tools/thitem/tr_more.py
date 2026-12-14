# -*- coding: utf-8 -*-
import re
import tr_rules as R
from tr_rules import CLASS, compose, dur

R.THEME.update({'zorro': 'ซอร์โร่', 'party': 'ปาร์ตี้', 'easter': 'อีสเตอร์', 'bunny': 'กระต่าย', 'cowboy': 'คาวบอย',
    'gang': 'แก๊งสเตอร์', 'caribbean': 'แคริบเบียน', 'wizard': 'พ่อมด', 'strange': 'สเตรนจ์', 'venetian': 'เวนิส',
    'leaf': 'ใบไม้', 'scream': 'สครีม', 'jason': 'เจสัน', 'thai': 'ไทย', 'wedding': 'แต่งงาน', 'western': 'คาวบอย',
    'journalist': 'นักข่าว', 'group': '', 'clown': 'ตัวตลก', 'invisible': 'ล่องหน', 'character-bound': '(ผูกตัวละคร)',
    'heavy': 'เฮฟวี่', 'metal': 'เมทัล', 'guitar': 'กีตาร์', 'ornament': 'เครื่องประดับ', 'sweatbands': 'ผ้ารัดข้อมือ'})
R.WORD.update({'acimad': 'อาซิแมด', 'furious': 'คลั่ง', 'darkest': 'มืดมิด', 'whisper': 'กระซิบ', 'chilly': 'เยือกเย็น',
    'durahan': 'ดูราฮาน', 'dazzling': 'แพรวพราว', 'hoarfrost': 'น้ำค้างแข็ง', 'gilded': 'ปิดทอง', 'molohki': 'โมโลกิ',
    'piercing': 'เจาะทะลวง', 'darkwatch': 'ดาร์ควอทช์', 'raven': 'เรเวน', 'corrupt': 'ฉ้อฉล', 'anubis': 'อนูบิส',
    'archer': 'อาร์เชอร์', 'wraith': 'เรธ', 'camio': 'คามิโอ', 'oranthes': 'โอแรนธีส', 'skeleton': 'โครงกระดูก',
    'general': 'นายพล', 'rescue': 'กู้ภัย', 'mission': 'มิชชั่น', 'highlander': 'ไฮแลนเดอร์', 'twin': 'แฝด',
    'hadian': 'ฮาเดียน', 'goddess': 'เทพธิดา', 'lilit': 'ลิลิธ', 'bro': 'โบร', 'troll': 'โทรล', 'id': 'อิด',
    'eka': 'เอกะ', 'ekata': 'เอกาตะ', 'halt': 'ฮอลต์', 'rhugun': 'รูกุน', 'rhuhira': 'รูฮิระ', 'bhratus': 'บราตัส',
    'brahato': 'บราฮาโต', 'eltah': 'เอลตาห์', 'elldo': 'เอลโด', 'single': 'เดี่ยว', 'two': '', 'hand': '',
    'cleric': 'เคลริก', 'witch': 'แม่มด', 'angry': 'คลั่ง', 'mind': 'จิต', 'fear': 'ความกลัว', 'rage': 'ความโกรธ',
    'greed': 'ความโลภ', 'honor': 'เกียรติยศ', 'judgement': 'การพิพากษา', 'revenge': 'การแก้แค้น', 'weakened': 'อ่อนแอ',
    'club': 'กระบองไม้', 'green': 'เขียว'})
R.PART.update({'helem': 'หมวก', 'deco': 'ที่คาดผม', 'hair': 'ที่คาดผม', 'ornament': 'เครื่องประดับ', 'ears': 'หูกระต่าย'})

def C(s):
    """อาชีพในชื่อ -> ไทย"""
    s = s.replace('/', ' ').replace('Night Shadow', 'NightShadow').replace('Arch Mage', 'ArchMage')
    out = []
    for w in re.findall(r"[A-Za-z\-]+", s):
        k = w.lower()
        if k in CLASS and CLASS[k] not in out: out.append(CLASS[k])
    return '/'.join(out)

GEM = {'ruby': 'รูบี้', 'emerald': 'มรกต', 'sapphire': 'แซฟไฟร์', 'garnet': 'โกเมน', 'diamond': 'เพชร',
       'aquamarine': 'อความารีน', 'amethyst': 'อเมทิสต์', 'turquoise': 'เทอร์ควอยซ์', 'topaz': 'บุษราคัม',
       'amber': 'อำพัน', 'opal': 'โอปอล', 'jade': 'หยก', 'black pearl': 'ไข่มุกดำ', 'white pearl': 'ไข่มุกขาว',
       'fluorite': 'ฟลูออไรต์', 'pumpkin': 'ฟักทอง'}
COLOR = {'blue': 'ฟ้า', 'golden': 'ทอง', 'gold': 'ทอง', 'green': 'เขียว', 'orange': 'ส้ม', 'pink': 'ชมพู',
         'purple': 'ม่วง', 'red': 'แดง', 'silver': 'เงิน', 'turquoise': 'เทอร์ควอยซ์', 'yellow': 'เหลือง',
         'black': 'ดำ', 'white': 'ขาว', 'brown': 'น้ำตาล'}
FLAG = {'russian': 'รัสเซีย', 'austrian': 'ออสเตรีย', 'albanian': 'แอลเบเนีย', 'hungarian': 'ฮังการี',
        'icelandic': 'ไอซ์แลนด์', 'northern ireland': 'ไอร์แลนด์เหนือ', 'republic of ireland': 'ไอร์แลนด์',
        'romanian': 'โรมาเนีย', 'turkish': 'ตุรกี', 'wales': 'เวลส์'}
MERCH = {'aaron guard': 'ทหารอารอน', 'black fog tribe': 'เผ่าแบล็คฟ็อก', 'burbank farms': 'ฟาร์มเบอร์แบงค์',
         'jinarr forces': 'กองกำลังจีนาร์', 'keron mage collective': 'สมาคมเวทเคอรอน', 'lakin guard': 'ทหารลาคิน',
         'mazar guardian': 'ผู้พิทักษ์มาซาร์', 'oscar merchants': 'พ่อค้าออสการ์', 'owl forces': 'กองกำลังนกฮูก',
         'randol knights': 'อัศวินแรนดอล', 'sin killers': 'ซินคิลเลอร์', 'union of sio': 'สหภาพซิโอ'}
HB = {'bless of guild': 'พรแห่งกิลด์', 'burbank': 'เบอร์แบงค์', 'coin of heroes': 'เหรียญฮีโร่',
      'deep blue rune of protection': 'รูนป้องกันสีน้ำเงิน', 'duration extender': 'ยืดเวลา',
      'empty basket': 'ตะกร้าเปล่า', 'illiad charm i': 'เครื่องรางอิลเลียด I', 'illiad charm ii': 'เครื่องรางอิลเลียด II',
      'illiad charm iii': 'เครื่องรางอิลเลียด III', 'majar': 'มาจาร์', 'matryoska doll 2 lvl 1': 'ตุ๊กตาแม่ลูกดก Lv.1',
      'otins': 'โอทินส์', 'platinum stone remover': 'น้ำยาลบหินแพลทตินั่ม', 'randol': 'แรนดอล',
      "veteran's composure": 'ความสุขุมทหารผ่านศึก', 'halloween token': 'เหรียญฮาโลวีน'}

def fam(n):
    """แปลตามแพทเทิร์นกลุ่ม คืน None ถ้าไม่ตรง"""
    s = n.strip(); l = s.lower()
    m = re.match(r'\+(\d+) Platinum Refining Stone (\d+)\s*Days?$', s, re.I)
    if m: return f'หินสกัดแพลทตินั่ม +{m.group(1)} ({m.group(2)} วัน)'
    m = re.match(r'Platinum Refining Stone \((\d+) Days?\)$', s, re.I)
    if m: return f'หินสกัดระดับแพลทตินั่ม({m.group(1)} วัน)'
    m = re.match(r'(?:\[Private\] )?Master Stone \+1 \(Max \+(\d+)\)$', s)
    if m: return ('[ส่วนตัว] ' if 'Private' in s else '') + f'หินมาสเตอร์ +1 (สูงสุด +{m.group(1)})'
    m = re.match(r'(\[Event\] )?(Chaos )?([A-Za-z ]+?) Lv(?:l|\.)\s*(\d)$', s)
    if m and m.group(3).lower() in GEM:
        return ('เคออส' if m.group(2) else '') + GEM[m.group(3).lower()] + f' Lv.{m.group(4)}' + ('(อีเวนท์)' if m.group(1) else '')
    m = re.match(r'(\[Event\] )?Attack Speed Booster\((\d+)%\)$', s)
    if m: return f'ยาเพิ่มความเร็วโจมตี {m.group(2)}%' + ('(อีเวนท์)' if m.group(1) else '')
    m = re.match(r"Character's (\d+)\w\w Birthday( present)?$", s, re.I)
    if m: return ('ของขวัญ' if m.group(2) else '') + f'วันเกิดตัวละครปีที่ {m.group(1)}'
    m = re.match(r"([A-Za-z ]+)'s Homecoming present$", s)
    if m: return 'ของขวัญคืนถิ่น ' + C(m.group(1))
    m = re.match(r'japanese\s+(\w+)\s*(helmet|helem|shirt|pant|glove|boot)(\d)$', l)
    if not m: m = re.match(r'japanese\s+(mage)(shirt|pant)(\d)$', l)
    if m:
        p = {'helmet': 'หมวก', 'helem': 'หมวก', 'shirt': 'เสื้อ', 'pant': 'กางเกง', 'glove': 'ถุงมือ', 'boot': 'รองเท้า'}[m.group(2)]
        return f'{p}ญี่ปุ่น {m.group(3)} {CLASS[m.group(1)]}'
    m = re.match(r'(\w+(?: \w+)?) Fantastic Costume Hair$|(\w+(?: \w+)?) Luxurious Costume Hair$', s)
    if m:
        c = m.group(1) or m.group(2); return ('ผมแฟนตาสติก ' if m.group(1) else 'ผมหรูหรา ') + C(c)
    m = re.match(r'Matryoshka Level (\d)$|Matryoska Doll 2 Lvl (\d)$', s)
    if m: return ('ตุ๊กตาแม่ลูกดก Lv.' + m.group(1)) if m.group(1) else ('ตุ๊กตาแม่ลูกดก 2 Lv.' + m.group(2))
    m = re.match(r'(Noblesse|Platinum) (Small|Medium|Large) (HP & MP|HP|MP) Boost Potion$', s)
    if m:
        sz = {'Small': 'เล็ก', 'Medium': 'กลาง', 'Large': 'ใหญ่'}[m.group(2)]
        return f"ยาเพิ่ม {m.group(3).replace(' & ', '+')} ขนาด{sz}" + ('โนเบลส' if m.group(1) == 'Noblesse' else 'แพลทตินั่ม')
    m = re.match(r'(Great|Medium) (HP|MP) Recovery Potion Porch$', s)
    if m: return f"ถุงยาฟื้น {m.group(2)} ขนาด{'ใหญ่' if m.group(1) == 'Great' else 'กลาง'}"
    m = re.match(r'(Small|Medium|Big) Special Potion-Crt\.$', s)
    if m: return 'ยาพิเศษคริติคอล ขนาด' + {'Small': 'เล็ก', 'Medium': 'กลาง', 'Big': 'ใหญ่'}[m.group(1)]
    m = re.match(r'Propensity Booster (\d)X$', s)
    if m: return f'ยาเพิ่มค่าความโน้มเอียง x{m.group(1)}'
    m = re.match(r'Propensity Collector \((\d+)%\)$', s)
    if m: return f'ตัวเก็บค่าความโน้มเอียง {m.group(1)}%'
    m = re.match(r"(Repa|Withean)'s Magical Research Device (\d)$", s)
    if m: return f"อุปกรณ์วิจัยเวทของ{'รีพา' if m.group(1) == 'Repa' else 'วิเธียน'} {m.group(2)}"
    m = re.match(r'Platinum (Blessed Iris|Super Skill Pill) ?\(LV(\d+)\)$', s)
    if m: return ('พรแห่งไอริสแพลทตินั่ม' if 'Iris' in m.group(1) else 'ยาสกิลซุปเปอร์แพลทตินั่ม') + f' (Lv{m.group(2)})'
    m = re.match(r'(\w+) Easter (Bunny|egg)$', s)
    if m and m.group(1).lower() in COLOR:
        return ('กระต่ายอีสเตอร์' if m.group(2) == 'Bunny' else 'ไข่อีสเตอร์') + COLOR[m.group(1).lower()]
    m = re.match(r'(.+?) Flag$', s)
    if m and m.group(1).lower() in FLAG: return 'ธงชาติ' + FLAG[m.group(1).lower()]
    m = re.match(r'(.+?) Merchant Ticket$', s)
    if m and m.group(1).lower() in MERCH: return 'ตั๋วพ่อค้า' + MERCH[m.group(1).lower()]
    m = re.match(r'(.+?) Halloween Box$', s)
    if m and m.group(1).lower() in HB: return 'กล่องฮาโลวีน ' + HB[m.group(1).lower()]
    m = re.match(r'Jewel Level (\d) Halloween Box$', s)
    if m: return f'กล่องฮาโลวีน อัญมณี Lv.{m.group(1)}'
    m = re.match(r'Thai Level (\d+) reward box$', s)
    if m: return f'กล่องรางวัลเลเวล {m.group(1)}'
    m = re.match(r'Thai Friend Box (\d)$', s)
    if m: return f'กล่องเพื่อน {m.group(1)}'
    m = re.match(r'Thai Promo Box (\w)$', s)
    if m: return f'กล่องโปรโมชั่น {m.group(1)}'
    m = re.match(r'Thai (\w+) Costume$', s)
    if m: return 'ชุดไทย ' + C(m.group(1))
    m = re.match(r'(\d+)Lv (Jump Potion|Jumping Box)(?: \(1Lv\))?$', s)
    if m: return ('ยาจั๊มป์เลเวล ' if 'Potion' in m.group(2) else 'กล่องจั๊มป์เลเวล ') + m.group(1)
    m = re.match(r'Pet Fairy (.+) \(1 day\)$', s)
    if m:
        f = {'Cupid': 'คิวปิด', 'Djinn': 'จินนี่', 'Dragon': 'มังกร', 'Ghost': 'ผี', 'Lucky Box': 'กล่องนำโชค',
             'Phoenix': 'ฟีนิกซ์', 'Seahorse': 'ม้าน้ำ'}[m.group(1)]
        return f'แฟรี่สัตว์เลี้ยง {f} (1 วัน)'
    m = re.match(r"Combo Lord's Golden (\w+) Box$", s)
    if m:
        p = {'Boot': 'รองเท้า', 'Glove': 'ถุงมือ', 'Helmet': 'หมวก', 'Pants': 'กางเกง', 'Shield': 'โล่', 'Shirt': 'เสื้อ',
             'Weapon': 'อาวุธ', 'Wing': 'ปีก'}[m.group(1)]
        return f'กล่อง{p}ทองคอมโบลอร์ด'
    m = re.match(r'Soul Spirit (.+) Box$', s)
    if m:
        p = {'Armor': 'เสื้อ', 'Boots': 'รองเท้า', 'Gloves': 'ถุงมือ', 'Helm': 'หมวก', 'Pants': 'กางเกง',
             'Shield and Wings': 'โล่และปีก', 'Weapon': 'อาวุธ'}[m.group(1)]
        return f'กล่อง{p}โซลสปิริต'
    m = re.match(r'C2 Fashion Box - (.+)$', s)
    if m: return 'กล่องแฟชั่น C2 ' + C(m.group(1))
    m = re.match(r'Wedding Set - (.+)$', s)
    if m: return 'ชุดแต่งงาน ' + C(m.group(1))
    m = re.match(r'(?:Party )?(Cap|Hat|Pants|Shirt|Shoes|Sweatbands) (?:for )?(.+)$', s) if s.startswith('Party ') else None
    if m and C(m.group(2)):
        p = {'Cap': 'หมวก', 'Hat': 'หมวก', 'Pants': 'กางเกง', 'Shirt': 'เสื้อ', 'Shoes': 'รองเท้า', 'Sweatbands': 'ผ้ารัดข้อมือ'}[m.group(1)]
        return f'{p}ปาร์ตี้ ' + C(m.group(2))
    m = re.match(r'(Bunny Ears|Carnival Mask|Leaf Mask|Venetian Mask) (.+)$', s)
    if m:
        p = {'Bunny Ears': 'หูกระต่าย', 'Carnival Mask': 'หน้ากากคาร์นิวัล', 'Leaf Mask': 'หน้ากากใบไม้',
             'Venetian Mask': 'หน้ากากเวนิส'}[m.group(1)]
        return p + ' ' + C(m.group(2))
    m = re.match(r'(\w+) (Ghost|Jason|Scream) Mask$', s)
    if m: return 'หน้ากาก' + {'Ghost': 'ผี', 'Jason': 'เจสัน', 'Scream': 'สครีม'}[m.group(2)] + ' ' + C(m.group(1))
    m = re.match(r'(.+?) Wing of (Greed|Honor|Judgement|Revenge)$', s)
    if m: return 'ปีกแห่ง' + {'Greed': 'ความโลภ', 'Honor': 'เกียรติยศ', 'Judgement': 'การพิพากษา', 'Revenge': 'การแก้แค้น'}[m.group(2)] + ' ' + C(m.group(1))
    m = re.match(r'(?:\[Event\] )?(.+?) Heavy Metal Guitar$', s)
    if m: return 'กีตาร์เฮฟวี่เมทัล ' + C(m.group(1))
    m = re.match(r'(.+?) Caribbean Ornament$', s)
    if m: return 'เครื่องประดับแคริบเบียน ' + C(m.group(1))
    m = re.match(r'(.+?) School Costume Character-bound$', s)
    if m: return 'ชุดนักเรียน(ผูกตัว) ' + C(m.group(1))
    m = re.match(r'(.+?) journalist group hat$', s, re.I)
    if m: return 'หมวกกองข่าว ' + C(m.group(1))
    m = re.match(r'Carnival (hair deco|Shirt|Skirt)- ?(\w+)$', s, re.I)
    if m:
        p = {'hair deco': 'ที่คาดผม', 'shirt': 'เสื้อ', 'skirt': 'กระโปรง'}[m.group(1).lower()]
        return f'{p}เฟสติวัล ' + C(m.group(2))
    m = re.match(r'(Colorless|Pure) Invisible (Helmet|Armor|Pants|Gloves|Boots|Costume)$', s)
    if m:
        p = {'Helmet': 'หมวก', 'Armor': 'เสื้อ', 'Pants': 'กางเกง', 'Gloves': 'ถุงมือ', 'Boots': 'รองเท้า', 'Costume': 'ชุด'}[m.group(2)]
        return f"{p}ล่องหน{'ไร้สี' if m.group(1) == 'Colorless' else 'บริสุทธิ์'}"
    m = re.match(r"(?:EX-Rogue's Swimming Suit|\[Rogue/Ex\] Matsuri) ?(.*)$", s)
    if m:
        p = {'': 'ชุด', 'Top': 'เสื้อ', 'Bottom': 'กางเกง', 'Bottoms': 'กางเกง', 'Bracelet': 'ถุงมือ', 'Sandals': 'รองเท้าแตะ',
             'Sunglasses': 'แว่นกันแดด', 'Gloves': 'ถุงมือ', 'Shoes': 'รองเท้า'}.get(m.group(1))
        if p is not None:
            th = 'ชุดว่ายน้ำ' if 'Swimming' in s else 'มัตสึริ'
            if p == 'ชุด' and th == 'ชุดว่ายน้ำ': p = ''
            return f'{p}{th} ' + ('เอ็กซ์โรก' if 'EX-' in s else 'โรก/เอ็กซ์โรก')
    m = re.match(r'(Great Masterpiece|Great Skillful|Spirit Dwelling) Wing of (\w+)$', s)
    if m: return 'ปีก' + {'Great Masterpiece': 'เกรทมาสเตอร์พีซ', 'Great Skillful': 'เกรทสกิลฟูล', 'Spirit Dwelling': 'สปิริตดเวลลิ่ง'}[m.group(1)] + 'แห่ง' + R.WORD[m.group(2).lower()]
    m = re.match(r'(\w+) Treasure box\((\d+)Lv\)$', s)
    if m: return f'หีบสมบัติแดง (Lv{m.group(2)})'
    m = re.match(r'Highest Level for (.+)$', s)
    if m: return 'เลเวลสูงสุดของ' + C(m.group(1).rstrip('s') if m.group(1) != 'Night Shadows' else 'NightShadow')
    m = re.match(r'Overthrown (.+) Ranker$', s)
    if m: return 'อดีตแรงค์เกอร์ ' + C(m.group(1))
    m = re.match(r'(.+?) Ranker$', s)
    if m and C(m.group(1)): return 'แรงค์เกอร์ ' + C(m.group(1))
    m = re.match(r'(Accuracy|Critical|Evasion) Pendant of Evil\((\d+) days\)$', s)
    if m: return 'จี้อีวิล' + {'Accuracy': 'แม่นยำ', 'Critical': 'คริติคอล', 'Evasion': 'หลบหลีก'}[m.group(1)] + f' ({m.group(2)} วัน)'
    m = re.match(r'(Friend List|Guild Stash) Expansion Card\((\d+) days\)$', s)
    if m: return ('การ์ดขยายรายชื่อเพื่อน' if 'Friend' in s else 'การ์ดขยายคลังกิลด์') + f' ({m.group(2)} วัน)'
    m = re.match(r'(Memory|Warehouse) extender (\d+) days$', s)
    if m: return ('ขยายช่องจำตำแหน่ง' if m.group(1) == 'Memory' else 'ขยายโกดัง') + f' ({m.group(2)} วัน)'
    m = re.match(r'Guild emblem registration license\((\d+) days?\)$', s, re.I)
    if m: return f'ใบอนุญาตตรากิลด์ ({m.group(1)} วัน)'
    m = re.match(r'Guild Winner ring(\d)$', s)
    if m: return f'แหวนกิลด์ชนะเลิศ {m.group(1)}'
    m = re.match(r'Charitable item (\d)$', s, re.I)
    if m: return f'ไอเทมการกุศล {m.group(1)}'
    m = re.match(r'(Epic|Mega|Super) (EXP|SP) Spell$', s, re.I)
    if m: return 'คาถา' + m.group(2).upper() + {'epic': 'อีพิค', 'mega': 'เมก้า', 'super': 'ซุปเปอร์'}[m.group(1).lower()]
    m = re.match(r'Necklace for level (\d+)$', s)
    if m: return f'สร้อยคอเลเวล {m.group(1)}'
    m = re.match(r'(\w+) colored paper$', s)
    if m: return 'กระดาษสี' + COLOR[m.group(1).lower()]
    m = re.match(r'Tied (\w+) Lucky Pouch$', s)
    if m: return 'ถุงนำโชคสี' + COLOR[m.group(1).lower()]
    m = re.match(r'Heart of (\w+) horse$', s)
    if m: return 'หัวใจม้าสี' + COLOR[m.group(1).lower()]
    m = re.match(r'The one who (\w+) the (\w+) of (\w+)(?: of (\w+))?$', s)
    if m:
        v = {'cut': 'ตัด', 'dominated': 'สยบ', 'prevented': 'หยุด', 'saved': 'ช่วย', 'silenced': 'ระงับ'}[m.group(1)]
        o = {'shadow': 'เงา', 'wind': 'ลม', 'rage': 'ความโกรธ', 'soul': 'วิญญาณ', 'fury': 'ความเกรี้ยวกราด', 'madness': 'ความบ้าคลั่ง'}[m.group(2)]
        e = {'darkness': 'ความมืด', 'storm': 'พายุ', 'earth': 'ปฐพี', 'water': 'สายน้ำ', 'fire': 'เปลวไฟ', 'light': 'แสง'}[m.group(4) or m.group(3)]
        return f'ผู้{v}{o}แห่ง{e}'
    m = re.match(r'Trader who realized the (value|effectiveness) of (.+)$', s)
    if m:
        o = {'moonstone': 'มูนสโตน', 'accessory': 'เครื่องประดับ', 'elemental attack': 'ธาตุโจมตี',
             'elemental defense': 'ธาตุป้องกัน', 'marble': 'หินอ่อน', 'sand': 'ทราย'}[m.group(2)]
        return f'พ่อค้าผู้รู้ค่า{o}'
    m = re.match(r'(\w+) Alchemist$', s)
    if m:
        a = {'aloof': 'สันโดษ', 'apprentice': 'ฝึกหัด', 'buried': 'ถูกฝัง', 'damp': 'ชื้นแฉะ', 'dark': 'มืด',
             'earth': 'ดิน', 'exclusive': 'พิเศษ', 'fallible': 'พลาดได้', 'famous': 'ชื่อดัง', 'fire': 'ไฟ',
             'gloomy': 'หม่นหมอง', 'light': 'แสง', 'novice': 'มือใหม่', 'sand': 'ทราย', 'sparkling': 'เปล่งประกาย',
             'water': 'น้ำ', 'wind': 'ลม', 'winding': 'วกวน'}.get(m.group(1).lower())
        if a: return f'นักเล่นแร่{a}'
    m = re.match(r"(.+?) Adventurer(?: blabla)?$", s)
    if m:
        a = {'akan temple': 'วิหารอาคาน', 'alber': 'อัลเบอร์', 'close call': 'เฉียดตาย', 'courageous': 'กล้าหาญ',
             'dratan': 'ดราทาน', 'egeha': 'เอเกฮา', 'evil dungeon': 'ดันเจี้ยนอีวิล', 'experienced': 'ช่ำชอง',
             'faithful': 'ซื่อสัตย์', 'famous': 'ชื่อดัง', "floraim's cave": 'ถ้ำฟลอเรม', 'juno': 'จูโน',
             'lust trum': 'ลัสทรัม', 'merac': 'เมรัค', 'misty canyon': 'หุบเขาหมอก', 'mondshine': 'มอนด์ไชน์',
             'neophyte': 'หน้าใหม่', 'prokion': 'โพรคิออน', 'road-blind': 'หลงทาง', 'streiana': 'สไตรอานา',
             'successful': 'ประสบความสำเร็จ', 'tarian': 'ทาเรียน', 'temple of forgetfulness': 'วิหารแห่งการลืม',
             'the expert': 'ผู้เชี่ยวชาญ', 'the great': 'ผู้ยิ่งใหญ่', 'the sincere': 'ผู้จริงใจ', 'trivia': 'ตอบคำถาม',
             'veteran': 'ทหารผ่านศึก', 'giga': 'กิกะ', 'hyper': 'ไฮเปอร์', 'mega': 'เมก้า', 'terra': 'เทอร์รา',
             'skilled': 'ชำนาญ'}.get(m.group(1).lower())
        if a: return f'นักผจญภัย{a}'
    m = re.match(r'(\w+(?: \w+)?) Trader$', s)
    if m:
        a = {'burbank farm': 'ฟาร์มเบอร์แบงค์', 'famous': 'ชื่อดัง', 'fearless': 'ไม่กลัวใคร', 'fledgling': 'มือใหม่',
             'fortunate': 'โชคดี', 'jinarr tribe': 'เผ่าจีนาร์', 'mazar guardians': 'ผู้พิทักษ์มาซาร์',
             'nobody': 'ไร้นาม', 'owl force': 'กองกำลังนกฮูก', 'randol knights': 'อัศวินแรนดอล', 'regular': 'ประจำ',
             'richest': 'ร่ำรวยที่สุด', 'unscrupulous fledgling': 'มือใหม่ไร้ยางอาย'}.get(m.group(1).lower())
        if a: return f'พ่อค้า{a}'
    m = re.match(r'(\w+) Mercenary$', s)
    if m:
        a = {'acknowledged': 'ที่ได้รับการยอมรับ', 'famous': 'ชื่อดัง', 'obscure': 'ไร้ชื่อ', 'rookie': 'มือใหม่',
             'valiant': 'ผู้กล้า'}.get(m.group(1).lower())
        if a: return f'ทหารรับจ้าง{a}'
    m = re.match(r'Elegant (\w+)$', s)
    if m: return {'Baron': 'บารอน', 'Count': 'เคานต์', 'Duke': 'ดยุค', 'Knight': 'อัศวิน', 'Marquis': 'มาร์ควิส'}[m.group(1)] + 'ผู้สง่างาม'
    m = re.match(r'The King of the (\w+) Gladiators$', s)
    if m: return 'ราชาแห่งกลาดิเอเตอร์' + {'Expert': 'เชี่ยวชาญ', 'Probationary': 'ฝึกหัด', 'Senior': 'อาวุโส'}[m.group(1)]
    m = re.match(r'Affinity (\w+)$', s)
    if m and m.group(1) != 'Medal':
        return {'Addicted': 'ผู้คลั่งไคล้มิตรภาพ', 'Expert': 'ผู้เชี่ยวชาญมิตรภาพ', 'Master': 'ปรมาจารย์มิตรภาพ', 'Novice': 'มือใหม่มิตรภาพ'}[m.group(1)]
    return None
