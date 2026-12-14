import re
SUB = [(r'ให้n ','ให้ '),(r'Physical defense','พลังป้องกันกายภาพ'),(r'Magic defense','พลังป้องกันเวท'),(r'\b[Cc]onstitution\b','ความแข็งแกร่ง'),
(r'\bdexterity\b','ความคล่องแคล่ว'),(r'\bwisdom\b','สติปัญญา'),(r'\bpoints?\b','หน่วย'),(r'Magic accuracy','ความแม่นยำเวท'),(r'\bmana\b','MP'),(r'\bAccuracy\b','ความแม่นยำ'),
(r'\bEvasion\b','การหลบหลีก'),(r'Attack power','พลังโจมตี'),(r'Block rate','อัตราบล็อก'),(r'\bStone\b','กลายเป็นหิน'),(r'\bSilence\b','ใบ้'),(r'\bStun\b','สตัน'),
(r'critical chance','โอกาสคริติคอล'),(r'Critical, deadly hit','คริติคอล, โจมตีรุนแรง'),(r'\btendency\b','ค่าแนวโน้ม'),(r'\bHunter ผู้','ฮันเตอร์ผู้'),(r'\bChaotic ผู้','คาโอติกผู้'),
(r'Easter Title','ฉายาอีสเตอร์'),(r'Custom title','ฉายาที่กำหนดเอง'),(r'ที่ Crean','ที่ เครียน'),(r'^Title สำหรับ','ฉายาสำหรับ'),(r"Gamigo's GM event",'กิจกรรม GM'),(r'Guild Challenge','ท้าทายกิลด์'),
(r'Level Challenge','ท้าทายเลเวล'),(r'Castle Siege','สงครามล้อมปราสาท'),(r'\bDratan\b','ดราทาน'),(r'\bMerac\b','เมรัค'),(r'\bKandant\b','คันดานต์'),(r'\bCastellan\b','เจ้าปราสาท'),
(r'Kailux Empire','จักรวรรดิไคลักซ์'),(r'Dilamun Order ?f?','ภาคีดิลามูน'),(r'\balchemist\b','นักเล่นแร่แปรธาตุ'),(r'Gold และ Silver','ทองและเงิน'),(r'Costume Intentory','ช่องชุดแฟชั่น'),
(r'Book of Melding','คัมภีร์หลอมรวม'),(r'Punish Erraticrat" เควสใน Temple of Forgetfulness"','"ลงโทษเออร์ราติแครต" ในวิหารแห่งการลืมเลือน'),(r'Temple of Forgetfulness','วิหารแห่งการลืมเลือน'),
(r'Pest Repeller กำจัด Karabakh','ไล่ศัตรูพืช กำจัดคาราบัค'),(r'\bTitans\b','ไททัน'),(r'\bKnights\b','ไนท์'),(r'\bHealers\b','ฮีลเลอร์'),(r'\bMages\b','เมจ'),(r'\bRogues\b','โรก'),(r'\bSorcerers\b','ซอร์เซอเรอร์'),
(r'Night Shadows','ไนท์แชโดว์'),(r'angry salamander Ulkan','ซาลาแมนเดอร์โกรธเกรี้ยว อุลคาน'),(r'salvaged sea horse Bache','ม้าน้ำ บาเช่'),(r'outraged golem Muta','โกเลมเดือดดาล มูต้า'),
(r'revengeful elf Kina','เอลฟ์แค้นเคือง คีน่า'),(r'mad archbishop Martin','อาร์คบิชอปคลั่ง มาร์ติน'),(r'greedy swordsman Kyle','นักดาบละโมบ ไคล์'),(r'ไตเติ้ล','ฉายา')]
def fix_desc(d):
    parts=re.split(r'(\[[^\]]*\])',d)
    out=[]
    for p in parts:
        if p.startswith('[') and p.endswith(']'):
            out.append({'[Ranking]':'[อันดับ]','[Title]':'[ฉายา]','[C2 Item]':'[ไอเทม C2]'}.get(p,p))
        else:
            for a,b in SUB: p=re.sub(a,b,p)
            out.append(p)
    return ''.join(out)
