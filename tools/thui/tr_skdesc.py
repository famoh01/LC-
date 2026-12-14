import re
P = [
("Call upon fire to greatly damage the opponent can only perform this skill while in the Firestorm Evocation form","เรียกไฟสร้างความเสียหายรุนแรงต่อศัตรู ใช้ได้เฉพาะในร่างอัญเชิญไฟและลม"),
("Aurora of Accoaracy of Royal Knight","ออร่าความแม่นยำของรอยัลไนท์"),("Aurora of defence of Temple Knight","ออร่าป้องกันของเทมเพิลไนท์"),
("amount of damage earned by Physical","ความเสียหายกายภาพที่ได้รับ"),("Stone pillar on Earth Elemental","เสาหินของภูตดิน"),
("Water Elemental's Magic attack","พลังโจมตีเวทของภูตน้ำ"),("Earth Elemental's Magic attack","พลังโจมตีเวทของภูตดิน"),("Fire Elemental's Magic attack","พลังโจมตีเวทของภูตไฟ"),("Wind Elemental's Magic attack","พลังโจมตีเวทของภูตลม"),
("Magic attack of elemental","พลังโจมตีเวทของภูต"),("spirit's magic accuracy","ความแม่นยำเวทของวิญญาณ"),("elemental's spirit","วิญญาณภูต"),("Assassin's spirit","วิญญาณแอสแซสซิน"),("Ranger's spirit","วิญญาณเรนเจอร์"),
("high Defense (Earth|Fire|Water|Wind) Elemental",None),
("Magical attack Hit rate","ความแม่นยำเวท"),("Critical Hit rate","อัตราคริติคอล"),("Attack Hit rate","ความแม่นยำการโจมตี"),("Skill refresh time","คูลดาวน์สกิล"),
("Magical Attack Power","พลังโจมตีเวท"),("Physical Attack Power","พลังโจมตีกายภาพ"),("Scythe Attack Power","พลังโจมตีเคียว"),("Fallarm Attack Power","พลังโจมตีอาวุธสั้น"),
("Magical defenisve power","พลังป้องกันเวท"),("Magical defensive power","พลังป้องกันเวท"),("the พลังป้องกันเวท","พลังป้องกันเวท"),
("Elementals hitpoints","พลังชีวิตของภูต"),("maximum hitpoints","พลังชีวิตสูงสุด"),("Max hit point","HP สูงสุด"),("Max hitpoints","HP สูงสุด"),("Max health","HP สูงสุด"),
("HP regeneration rate","อัตราฟื้นฟู HP"),("Mana regeneration","ฟื้นฟูมานา"),("regeneration rate","อัตราฟื้นฟู"),("MP Regenerate","ฟื้นฟู MP"),("MP Recovery","ฟื้นฟู MP"),("Recovery HP","ฟื้นฟู HP"),("mana regen","ฟื้นฟูมานา"),
("HP continuously","HP ต่อเนื่อง"),("MP continuously","MP ต่อเนื่อง"),
("Close range evasion","หลบหลีกระยะใกล้"),("long range evasion","หลบหลีกระยะไกล"),("Magical evasion","หลบหลีกเวท"),("Magic evasion","หลบหลีกเวท"),("Physical evasion","หลบหลีกกายภาพ"),
("Physical Defense","พลังป้องกันกายภาพ"),("Physical defence","พลังป้องกันกายภาพ"),("Magical Defense","พลังป้องกันเวท"),("Magic Defense","พลังป้องกันเวท"),("Magical resistance","ต้านทานเวท"),
("Defensive power","พลังป้องกัน"),("Defense power","พลังป้องกัน"),("Defense of target","พลังป้องกันของเป้าหมาย"),
("Physical attack","พลังโจมตีกายภาพ"),("Magical attack","พลังโจมตีเวท"),("Magic attack included","รวมพลังโจมตีเวท"),("Magic attack","พลังโจมตีเวท"),("Attack Power","พลังโจมตี"),
("Attack speed","ความเร็วโจมตี"),("Movement speed","ความเร็วเคลื่อนที่"),("Moving speed","ความเร็วเคลื่อนที่"),("casting speed","ความเร็วร่ายเวท"),
("Critical chance","โอกาสคริติคอล"),("Crit chance","โอกาสคริติคอล"),("critical rate","อัตราคริติคอล"),("Magical crt rate","อัตราคริติคอลเวท"),("Critically hits","คริติคอล"),("Critical hits?","คริติคอล"),
("Deadly chance","โอกาสโจมตีรุนแรง"),("Deadly hits","โจมตีรุนแรง"),("Deadly attack","โจมตีรุนแรง"),
("Hit rate","ความแม่นยำ"),("magic accuracy","ความแม่นยำเวท"),("Magical accuracy","ความแม่นยำเวท"),("Accuracy rate","ความแม่นยำ"),("Accurate rate","ความแม่นยำ"),("Accuracy","ความแม่นยำ"),
("[Cc]ool ?time","คูลดาวน์"),("[Hh]it ?[Pp]oints","พลังชีวิต"),("hitpoints","พลังชีวิต"),("Stengthen","เสริมพลัง"),("Long range","ระยะไกล"),("max MP","MP สูงสุด"),("Earthsea evocation","อัญเชิญดินและน้ำ"),("Seed of Agony","เมล็ดแห่งความทรมาน"),("Ice pillar","เสาน้ำแข็ง"),("Arrow of Light","ธนูแห่งแสง"),("Chaos Nova","คาออสโนวา"),("Dark Smog","หมอกมืด"),("Storm Bolt","สายฟ้าพายุ"),("Confusion Capsule","แคปซูลสับสน"),("pillar","เสา"),("elemental","ภูต"),("Mount","พาหนะ"),("range","ระยะ"),("rate","อัตรา"),("Cooldown","คูลดาวน์"),("skill recharge","ชาร์จสกิล"),("Recharge","ชาร์จ"),("skill success","โอกาสสำเร็จของสกิล"),("attack range","ระยะโจมตี"),("degree arc","องศา"),
("Max HP","HP สูงสุด"),("Max MP","MP สูงสุด"),("Max Mana","มานาสูงสุด"),("Mana pool","มานา"),("Hit ?points","พลังชีวิต"),("Intellegence","สติปัญญา"),("Intelligence","สติปัญญา"),("Dexterity","ความคล่องแคล่ว"),
("Constitution","ความแข็งแกร่ง"),("Strength","พละกำลัง"),("Agility","ความว่องไว"),("Toughness","ความทรหด"),("Health","พลังชีวิต"),
("Stre?n?gthen","เสริมพลัง"),("General","ทั่วไป"),("Cube zone","เขตคิวบ์"),("Mount skill","สกิลพาหนะ"),("Soul Attack","โจมตีวิญญาณ"),("Drained soul","วิญญาณที่ถูกดูด"),("Drain soul","ดูดวิญญาณ"),
("Earthsea [Ee]vocation form","ร่างอัญเชิญดินและน้ำ"),("Firestorm evocation form","ร่างอัญเชิญไฟและลม"),("Firewind evocation form","ร่างอัญเชิญไฟและลม"),("Earthsea Evocation","อัญเชิญดินและน้ำ"),("Firewind Evocation","อัญเชิญไฟและลม"),("Evocation form","ร่างอัญเชิญ"),
("Water Elemental","ภูตน้ำ"),("Wind Elemental","ภูตลม"),("Earth Elemental","ภูตดิน"),("Fire Elemental","ภูตไฟ"),("Elementals?","ภูต"),
("Poison effect","ผลพิษ"),("Bleeding","เลือดไหล"),("Paralyze","อัมพาต"),("Stun","สตัน"),("Faint","สลบ"),("Blind","ตาบอด"),("Knock back","กระเด็นถอย"),("Hold","ตรึง"),
("Earth Attack","โจมตีธาตุดิน"),("fire attack","โจมตีธาตุไฟ"),("Water attack","โจมตีธาตุน้ำ"),("Wind attack","โจมตีธาตุลม"),("Fire element stage","ขั้นธาตุไฟ"),("Propterty","คุณสมบัติ"),("Element","ธาตุ"),
("Twinblades","ดาบคู่"),("Dual sword","ดาบคู่"),("Crossbow","หน้าไม้"),("Daggers?","มีดสั้น"),("Staff","ไม้เท้า"),("wand","คทา"),("Bow","ธนู"),("Shield","โล่"),("two-clad","สองมือ"),
("Highlander","ไฮแลนเดอร์"),("War Master","วอร์มาสเตอร์"),("Royal Knight","รอยัลไนท์"),("Temple Knight","เทมเพิลไนท์"),("Archer","อาร์เชอร์"),("Cleric","เคลริก"),("Ranger","เรนเจอร์"),("Elementalist","เอเลเมนทัลลิสต์"),
("Specialist","สเปเชียลลิสต์"),("Assassin","แอสแซสซิน"),("Wizard","วิซาร์ด"),("Witch","วิช"),("EX-Rogue","อีเอ็กซ์โรก"),("sorcerer","ซอร์เซอเรอร์"),
("Critical Hit","คริติคอล"),("Critical","คริติคอล"),("Deadly","โจมตีรุนแรง"),("deadly","โจมตีรุนแรง"),("Physical","กายภาพ"),("Defense","พลังป้องกัน"),("Evasion","หลบหลีก"),("evasion","หลบหลีก"),
("Mana","มานา"),("mana","มานา"),("Magic power","พลังเวท"),("magic power","พลังเวท"),("Magical Attack","พลังโจมตีเวท"),("Attack hit","โจมตีโดน"),("Attack","โจมตี"),("attack","โจมตี"),("Magic","เวท"),("magic","เวท"),
("Maximum","สูงสุด"),("Permanently","ถาวร"),("Transforming","แปลงร่าง"),("Stats?","ค่าสถานะ"),("stats","ค่าสถานะ"),("Skills?","สกิล"),("speed","ความเร็ว"),("movement","การเคลื่อนที่"),("accuracy","ความแม่นยำ"),
("Vital","จุดตาย"),("Soul","วิญญาณ"),("HATE","ความเกลียดชัง"),("Close","ใกล้"),("close","ใกล้"),("Distant","ไกล"),("distant","ไกล"),("Heal","ฮีล"),("Mount Skill","สกิลพาหนะ"),
("Wind","ลม"),("Fire","ไฟ"),("Earth from","ร่างดิน"),("Earth","ดิน"),("Thunder","สายฟ้า"),(r"\band\b","และ"),
]
HD = {'Earth':'ภูตดิน','Fire':'ภูตไฟ','Water':'ภูตน้ำ','Wind':'ภูตลม'}
def fix_skdesc(s):
    for a,b in P:
        if b is None: s = re.sub(a, lambda m: HD[m.group(1)]+'ป้องกันสูง', s); continue
        s = re.sub(r'(?<![A-Za-z])'+a+r'(?![A-Za-z])', b, s)
    return s
