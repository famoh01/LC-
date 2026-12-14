import re
Q = {
'A Deal with Keron Magic Merchant Gemma':'ข้อตกลงกับพ่อค้าเวทเคอรอน เจมม่า','A Gnollish Solution Again':'ทางแก้แบบนอลล์อีกครั้ง','A Meeting with Burbank Farms Merchant':'พบพ่อค้าฟาร์มเบอร์แบงค์',
'A Proven Bravery':'ความกล้าที่พิสูจน์แล้ว','A Request of Battle Leader':'คำขอของผู้นำการรบ','A Store of Mazar Guardian Merchant Dorris':'ร้านของพ่อค้าผู้พิทักษ์มาซาร์ ดอร์ริส',"Aaron's Report":'รายงานของอารอน',
"Abracadabra! It's all magic!":'อะบราคาดาบรา! ทั้งหมดคือเวทมนตร์!','Acid rains':'ฝนกรด',"Alchemist's request":'คำขอของนักเล่นแร่แปรธาตุ','Alchemy Help':'ช่วยงานเล่นแร่แปรธาตุ',
'All that glitters is not gold.':'สิ่งที่แวววาวไม่ใช่ทองเสมอไป','Almost done':'ใกล้เสร็จแล้ว','Always something to kill':'มีอะไรให้ล่าเสมอ','An Unreflected Goblin':'ก็อบลินไร้สำนึก',
'Ancient Monster':'มอนสเตอร์โบราณ','Ancient secrets?':'ความลับโบราณ?','Anger of fire elemental':'ความโกรธของภูตไฟ','Another Simple Request':'คำของ่ายๆ อีกครั้ง','Another Vengeance':'การแก้แค้นอีกครั้ง',
'Armor Traders request':'คำขอของพ่อค้าชุดเกราะ','Baking':'อบขนม','Best battle ever':'ศึกที่ดีที่สุด','Best of the best.':'ที่สุดของที่สุด','Born with a silver spoon.':'เกิดมาคาบช้อนเงิน',
'Brainwashing Failed':'ล้างสมองล้มเหลว','Calm the lunacy':'สงบความบ้าคลั่ง','Can we go again?':'ไปอีกรอบได้ไหม?',"Can't find it":'หาไม่เจอ','Candle in the wind?':'เทียนกลางสายลม?',
'Certified Cube Completer':'ผู้พิชิตคิวบ์ที่ได้รับรอง','Certified Cube Conqueror':'ผู้ครองคิวบ์ที่ได้รับรอง','Changing your stars, or seals.':'เปลี่ยนดวงดาว หรือตราผนึก','Colorful candies':'ลูกอมหลากสี',
'Complete the outfit':'ชุดให้ครบ','Confirmed Kill':'ยืนยันการสังหาร','Conquer  The Dark Altar':'พิชิตแท่นบูชามืด','Cool colors.':'สีโทนเย็น','Crazy chicken':'ไก่บ้า',"Crean's shoes":'รองเท้าของเครียน',
'Create purple again':'สร้างสีม่วงอีกครั้ง','Cure the Epidemic':'รักษาโรคระบาด','Deerslayer':'นักล่ากวาง','Delivering the Altar Supply':'ส่งเสบียงแท่นบูชา','Did you know?':'รู้หรือไม่?',
'Dilamun Order Application Form':'ใบสมัครภาคีดิลามูน','Dilamun Order Qualification Exam':'สอบคัดเลือกภาคีดิลามูน',"Doesn't matter":'ไม่เป็นไร',"Don't be a loser.":'อย่าเป็นผู้แพ้',
"Don't break the gems!":'อย่าทำอัญมณีแตก!','Dyeing the wool':'ย้อมขนแกะ','Eccentric Alchemist':'นักเล่นแร่แปรธาตุประหลาด','Egg drop soup':'ซุปไข่','Egg of a different color.':'ไข่สีแปลก',
'Everyone is a winner.':'ทุกคนคือผู้ชนะ','Experience is what shapes us':'ประสบการณ์หล่อหลอมเรา','Fine Soil':'ดินชั้นดี','Finish the cakes':'ทำเค้กให้เสร็จ','Gebra in Dratan':'เกบร้าในดราทาน',
'Get ready for the party!':'เตรียมตัวไปปาร์ตี้!','Getting ready for Easter.':'เตรียมรับอีสเตอร์','Getting warmer.':'ใกล้เข้ามาแล้ว','Getting your Camellia':'รับดอกคามีเลีย','Gift Basket':'กระเช้าของขวัญ',
'Gifts for friends.':'ของขวัญให้เพื่อน','Godmode on!':'โหมดเทพเปิด!','Golden treasures.':'สมบัติทองคำ','Goose who laid the golden egg':'ห่านออกไข่ทองคำ','Graveyard Vermin Again':'ตัวร้ายในสุสานอีกครั้ง',
'Green and silver makes turquoise.':'เขียวกับเงินได้สีฟ้าเขียว','Hardened Teath':'ฟันแข็ง',"Have you ever seen Apollon's crown?":'เคยเห็นมงกุฎอพอลลอนไหม?','Held Ransom':'ถูกเรียกค่าไถ่',
'Hello Nurse!':'สวัสดีคุณพยาบาล!','Help for Patriarch Zikil':'ช่วยเหลือผู้นำ ซิกิล','High grade of nobless':'ขุนนางชั้นสูง','How to cool down the anger':'วิธีดับความโกรธ','How to get pink.':'วิธีได้สีชมพู',
'How to make purple.':'วิธีทำสีม่วง','How to take advantage of item?':'ใช้ไอเทมให้คุ้มค่าอย่างไร?','Hungry Horse':'ม้าหิว','Hunt Kailux Soldiers':'ล่าทหารไคลักซ์',
'Hunting the Elite Basilisk':'ล่าบาซิลิสก์ชั้นยอด',"I'm late for a very important date!":'สายแล้วสำหรับนัดสำคัญ!','Interesting challenge':'ความท้าทายที่น่าสนใจ','Jaguar Master':'ปรมาจารย์จากัวร์',
'Judging the Relic':'ประเมินโบราณวัตถุ','Kailux Empire Application Form':'ใบสมัครจักรวรรดิไคลักซ์','Kailux Empire Qualification Exam':'สอบคัดเลือกจักรวรรดิไคลักซ์','Kina of the wind':'คีน่าแห่งสายลม',
'Lesson about Jaguars':'บทเรียนเรื่องจากัวร์','Lesty Researcher':'นักวิจัยเลสตี้',"Lesty Tribe's Relic":'โบราณวัตถุเผ่าเลสตี้','Limes are green':'มะนาวสีเขียว','Looking for materials':'ตามหาวัตถุดิบ',
'Looking for the Altar':'ตามหาแท่นบูชา','Looking for the Relic':'ตามหาโบราณวัตถุ','Lump of Magic Power':'ก้อนพลังเวท','Mad Martin':'มาร์ตินคลั่ง','Magical Research':'วิจัยเวทมนตร์','Magical wonderment':'มหัศจรรย์แห่งเวท',
'Making fruit.':'ทำผลไม้',"Maxie's Leash":'สายจูงของแม็กซี่','Message Delivery':'ส่งข้อความ','Mondshine Charm':'เครื่องรางมอนด์ไชน์','More, more, more':'อีก อีก อีก','Move to Alber':'ย้ายไปอัลเบอร์',
'Mysterious Magic Stone':'หินเวทลึกลับ','NPC of sadness':'NPC ผู้โศกเศร้า','Nightshadow':'ไนท์แชโดว์','No party without food':'ไม่มีอาหารก็ไม่มีปาร์ตี้','Not just pink.':'ไม่ใช่แค่สีชมพู',
'Not the yellow of the egg':'ไม่ใช่ไข่แดง','Party Hat Quest':'เควสหมวกปาร์ตี้','Pimp the attack speed!':'เร่งความเร็วโจมตี!','Pink again?':'ชมพูอีกแล้ว?','Pink is for girls!':'สีชมพูสำหรับสาวๆ!',
'Pinky and what?':'ชมพูกับอะไร?','Playthings of the Gods':'ของเล่นแห่งทวยเทพ',"Polly's pets?":'สัตว์เลี้ยงของพอลลี่?','Pomp and Circumstance':'พิธีการยิ่งใหญ่','Prepare Decorations':'เตรียมของตกแต่ง',
'Prepare the roast':'เตรียมเนื้ออบ','Purification':'การชำระล้าง','Purification Completed':'ชำระล้างเสร็จสิ้น','Purple and blue?':'ม่วงกับน้ำเงิน?','Purple is even better':'สีม่วงยิ่งดี',
'Pyramid crafting.':'สร้างพีระมิด','Repeat performance':'แสดงซ้ำ','Reporting Water Transmutation':'รายงานการแปรธาตุน้ำ','Reporting the Shining Magic Stone':'รายงานหินเวทเปล่งประกาย',
'Researching the earth golem':'วิจัยโกเลมดิน',"Rootbob's Letter":'จดหมายของรูทบ็อบ','Rumors.':'ข่าวลือ',"Sea horse's story":'เรื่องเล่าของม้าน้ำ','Seeing red.':'เห็นสีแดง','Shades of red..':'เฉดสีแดง',
'Shadow of Kyle':'เงาของไคล์',"She-Goat's Head":'หัวแพะตัวเมีย','Shine bright like a diamond...':'เปล่งประกายดั่งเพชร...','Shining Teeth':'ฟันเปล่งประกาย','Slay the Dragon':'สังหารมังกร',
'Slay the Mystic':'สังหารนักเวท','Smelting metals':'หลอมโลหะ','Sneak and steal':'ลอบขโมย','Socket managers needs.':'ความต้องการของผู้ดูแลช่องเจาะ','Soldiers':'ทหาร','Special Gift':'ของขวัญพิเศษ',
'Starting small.':'เริ่มจากเล็กๆ','Starting the Altar':'เริ่มต้นแท่นบูชา','Stolen eggs':'ไข่ที่ถูกขโมย','Stop the outrage':'หยุดความเดือดดาล','Study on the Magic Power':'ศึกษาพลังเวท',
'Study on the Phenomenon':'ศึกษาปรากฏการณ์','Tail of the Silver Fox':'หางจิ้งจอกเงิน','Taking them to market':'นำไปขายที่ตลาด',"The Billionaire's Vengeance":'การแก้แค้นของมหาเศรษฐี',
'The Deepest, Darkest Pit':'หลุมที่ลึกและมืดที่สุด',"The Great Wizzard's Letter Delivery":'ส่งจดหมายของจอมเวทผู้ยิ่งใหญ่',"The Imperial Assassin's Gift":'ของขวัญจากนักฆ่าแห่งจักรวรรดิ',
"The Imperial Magician's Gift":'ของขวัญจากนักเวทแห่งจักรวรรดิ',"The Lord Wizard's Letter":'จดหมายของท่านจอมเวท','The Midas touch':'สัมผัสแห่งไมดาส','The Outbreak':'การระบาด',
'The Popenia Vesuvia':'โพพีเนีย เวซูเวีย','The Power of Force Again':'พลังแห่งพลังอีกครั้ง','The fun of gambling':'ความสนุกของการพนัน','The last step':'ก้าวสุดท้าย','The magic number 150':'เลขมหัศจรรย์ 150',
'The making of Hit Rate':'การสร้างความแม่นยำ','The making of a boxes':'การสร้างกล่อง','The preciousness of Water':'คุณค่าของน้ำ','The purple glow':'แสงสีม่วง','Thirst':'กระหาย','Tired of running.':'เหนื่อยกับการวิ่ง',
'Transmuting Spore':'แปรธาตุสปอร์','Transmuting Water':'แปรธาตุน้ำ','Treant Leaf Collection':'เก็บใบเทรนท์','True Salvation':'การช่วยให้รอดที่แท้จริง','Uncertain Investigation':'การสืบสวนที่ไม่แน่นอน',
'Visit Ben':'ไปพบเบน','Visit Master Archmage':'ไปพบปรมาจารย์อาร์คเมจ','Visit Master EX-Rogue':'ไปพบปรมาจารย์อีเอ็กซ์โรก','Warm tones.':'สีโทนอุ่น','What the...?':'อะไรกัน...?','Wind of revenge':'สายลมแห่งการแก้แค้น',
'Wolf Attacks':'หมาป่าบุก','Wolves everywhere':'หมาป่าเต็มไปหมด','[Event] Halloween Party Invitation':'[กิจกรรม] บัตรเชิญปาร์ตี้ฮาโลวีน',
}
FAC = {'Dilamun Order':'ภาคีดิลามูน','Kailux Empire':'จักรวรรดิไคลักซ์','Dilamun':'ดิลามูน','Kailux':'ไคลักซ์'}
MOB = {'Elite Arcane Golem':'โกเลมเวทชั้นยอด','Elite Giant Larva':'ตัวอ่อนยักษ์ชั้นยอด','Elite Gnoll Lancer':'นอลล์แลนเซอร์ชั้นยอด','Goblin Scout':'ก็อบลินสอดแนม','Head of Dilamun':'หัวหน้าดิลามูน',
       'Head of Kailux':'หัวหน้าไคลักซ์','Kailux Betrayer':'ผู้ทรยศไคลักซ์','Elite Berserker':'เบอร์เซิร์กเกอร์ชั้นยอด','Weapon of Gnoll Lancer':'อาวุธนอลล์แลนเซอร์'}
def quest_th(s):
    s0 = s.strip()
    if s0 in Q: return Q[s0]
    m = re.fullmatch(r'Attack the (Dilamun Order|Kailux Empire) (\d)', s0)
    if m: return 'โจมตี' + FAC[m.group(1)] + ' ' + m.group(2)
    m = re.fullmatch(r'Destroy the (Dilamun Magic Tower|Kailux Watchtower) (\d)', s0)
    if m: return 'ทำลาย' + {'Dilamun Magic Tower':'หอเวทดิลามูน','Kailux Watchtower':'หอสังเกตการณ์ไคลักซ์'}[m.group(1)] + ' ' + m.group(2)
    m = re.fullmatch(r'Hunting (Dilamun Order Monsters|Kailux Empire) (\d)', s0)
    if m: return 'ล่า' + {'Dilamun Order Monsters':'มอนสเตอร์ภาคีดิลามูน','Kailux Empire':'จักรวรรดิไคลักซ์'}[m.group(1)] + ' ' + m.group(2)
    m = re.fullmatch(r'(Preparing a Solid Building|Secret Letter of Kailux Empire|Suspicious Movement) (\d)', s0)
    if m: return {'Preparing a Solid Building':'เตรียมสิ่งก่อสร้างแข็งแรง','Secret Letter of Kailux Empire':'จดหมายลับจักรวรรดิไคลักซ์','Suspicious Movement':'ความเคลื่อนไหวน่าสงสัย'}[m.group(1)] + ' ' + m.group(2)
    m = re.fullmatch(r'Reporting the situation of Margadum Prison, Part (\d)', s0)
    if m: return 'รายงานสถานการณ์คุกมาร์กาดุม ตอนที่ ' + m.group(1)
    m = re.fullmatch(r'(Slay|Study on) the (.+)', s0)
    if m and m.group(2) in MOB: return ('สังหาร' if m.group(1) == 'Slay' else 'ศึกษา') + MOB[m.group(2)]
    return None
