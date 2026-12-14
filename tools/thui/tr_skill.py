import re
B = {
'nocturnal habit':'นิสัยราตรี','adrenaline mastery':'ชำนาญอะดรีนาลีน','amor increase':'เพิ่มพลังป้องกัน','amplication':'ขยายพลัง','animate death':'ปลุกศพ',
'ankle cutter':'ตัดข้อเท้า','anti-magic':'ต้านเวทมนตร์','arcane knowledge':'ความรู้ลึกลับ','arch enemy':'ศัตรูคู่แค้น','armor break':'ทำลายเกราะ',
'armor of courage':'เกราะแห่งความกล้า','armor of mother earth':'เกราะแม่พระธรณี','arrow storm':'พายุลูกธนู','arrow of blue wind':'ธนูสายลมสีฟ้า','arrow of silence':'ธนูแห่งความเงียบ',
'astral energy':'พลังดวงดาว','attack power increase':'เพิ่มพลังโจมตี','aura of accuracy':'ออร่าความแม่นยำ','aura of darkness':'ออร่าความมืด','aura of defense':'ออร่าป้องกัน',
'aura of illusion':'ออร่าภาพลวงตา','aura of weakness':'ออร่าอ่อนแอ','axe crasher':'ขวานทลาย','axe mastery':'ชำนาญขวาน','backside kick':'เตะด้านหลัง','baller':'ลูกบอลพลัง',
'barrier':'บาเรีย','battle roar':'คำรามสงคราม','bellow':'ตะโกนก้อง','black hole':'หลุมดำ','black shield':'โล่ดำ','blade fury':'ใบมีดเดือดดาล','blazing fire':'เพลิงลุกโชน',
'bless arrow':'ธนูศักดิ์สิทธิ์','blind':'ตาบอด','blind fear':'ความกลัวมืดบอด','blizzard':'พายุหิมะ','blood boil':'เลือดเดือด','body crasher':'กระแทกร่าง','bow mastery':'ชำนาญธนู',
'burn out':'เผาผลาญ','burning flame':'เปลวเพลิงเผาไหม้','call lightning':'เรียกสายฟ้า','candid fence':'รั้วป้องกัน','canid fence':'รั้วป้องกัน','cannon spike':'แคนนอนสไปค์',
'casting guard':'ป้องกันขณะร่าย','chain lighting':'สายฟ้าลูกโซ่','chakra shield':'โล่จักระ','chaos nova':'คาออสโนวา','charge':'พุ่งชน','charm':'เสน่ห์','claw of death':'กรงเล็บมรณะ',
'combat reflection':'สะท้อนการต่อสู้','concentrate attack':'โจมตีรวมพลัง','concentration':'สมาธิ','confusion':'สับสน','confusion capsule':'แคปซูลสับสน',
'constitution of ex-rogue':'ร่างกายอีเอ็กซ์โรก','constitution of knight':'ร่างกายไนท์','constitution of rogue':'ร่างกายโรก','constitution of titan':'ร่างกายไททัน','contract':'พันธสัญญา',
'control mastery':'ชำนาญการควบคุม','controlled shooting':'ยิงควบคุม','cop of night':'ผู้พิทักษ์รัตติกาล','coup de grace':'ปลิดชีพ','coup de gras':'ปลิดชีพ','courtship':'เกี้ยวพาราสี',
'critical master':'ปรมาจารย์คริติคอล','critical mastery':'ชำนาญคริติคอล','critical chance':'โอกาสคริติคอล','critical increase':'เพิ่มคริติคอล','crying':'ร้องไห้','cure poison':'ถอนพิษ',
'cure resource':'ฟื้นฟูทรัพยากร','curse':'คำสาป','curse cure':'แก้คำสาป','curse of blood':'คำสาปโลหิต','cursed soul':'วิญญาณต้องสาป','curtain of grand royal':'ม่านราชันย์',
'dagger master':'ปรมาจารย์มีดสั้น','dagger mastery':'ชำนาญมีดสั้น','damage link':'เชื่อมความเสียหาย','damage reflection':'สะท้อนความเสียหาย','dark arrow':'ธนูมืด','dark blow':'หมัดมืด',
'dark energy':'พลังมืด','dark explosion':'ระเบิดมืด','dark immunity':'ต้านความมืด','dark morals':'ศีลธรรมมืด','dark smog':'หมอกมืด','darkness':'ความมืด','darkness arrow':'ธนูแห่งความมืด',
'dash':'แดช','deadline':'เส้นตาย','deadly body':'ร่างมรณะ','deadly light':'แสงมรณะ','deadly master':'ปรมาจารย์โจมตีรุนแรง','deadly mastery':'ชำนาญโจมตีรุนแรง','deadly shot':'ยิงมรณะ',
'death motion':'ท่ามรณะ','decay':'เสื่อมสลาย','deceiving':'หลอกลวง','deep wound training':'ฝึกบาดแผลลึก','defend':'ตั้งรับ','defense guard':'การ์ดป้องกัน','defense posture':'ท่าตั้งรับ',
'defense shield':'โล่ป้องกัน','defensive howling':'หอนป้องกัน','detect weakness':'หาจุดอ่อน',"devil's grace":'พรของปีศาจ','devotion':'อุทิศตน','dexterity of ex-rogue':'ความคล่องแคล่วอีเอ็กซ์โรก',
'dexterity of healer':'ความคล่องแคล่วฮีลเลอร์','dexterity of rogue':'ความคล่องแคล่วโรก','dire strike':'โจมตีสาหัส','disease cure':'รักษาโรค','dispel':'สลายเวท','distracting shot':'ยิงเบี่ยงเบน',
'divine shield':'โล่ศักดิ์สิทธิ์','divine soul':'วิญญาณศักดิ์สิทธิ์','double bash':'ดับเบิลแบช','double stingshot':'ยิงเหล็กไนคู่','double strike':'โจมตีคู่','down stroke':'ฟันลง',
'dragon breath':'ลมหายใจมังกร','dragon poison':'พิษมังกร','dragon roar':'คำรามมังกร','drain life':'ดูดชีวิต','dual sword mastery':'ชำนาญดาบคู่',"earth elemental's blessing":'พรภูตดิน',
'earthquake':'แผ่นดินไหว','earthsea enforcement':'เสริมพลังดินและน้ำ','earthsea evocation':'อัญเชิญดินและน้ำ','elven walk':'ก้าวเอลฟ์','empowered earth elemental':'ภูตดินเสริมพลัง',
'empowered fire elemental':'ภูตไฟเสริมพลัง','empowered water elemental':'ภูตน้ำเสริมพลัง','empowered wind elemental':'ภูตลมเสริมพลัง','enchant arrow':'ธนูต้องมนตร์','encourage':'ปลุกใจ',
'energy bolt':'ลูกศรพลังงาน','energy cutter':'ใบมีดพลังงาน','energy field':'สนามพลังงาน','enforce arrow':'เสริมพลังธนู','enforce firewind':'เสริมพลังไฟและลม','epidemic':'โรคระบาด',
'exterior barrier':'บาเรียภายนอก','fallarm mastery':'ชำนาญอาวุธสั้น','fallen stat':'ลดค่าสถานะ','far seeing':'มองไกล','fast bow fixing':'ขึ้นธนูเร็ว','fast heal':'ฮีลเร็ว',
'fast spell casting':'ร่ายเวทเร็ว','fatal attack':'โจมตีมรณะ','fatal blow':'หมัดมรณะ','fatal divide':'แบ่งแยกมรณะ','fear':'หวาดกลัว','fighting spirit':'จิตวิญญาณนักสู้',
'fire ball':'ลูกไฟ','fireball':'ลูกไฟ','fire blowing':'พ่นไฟ','fire command':'บัญชาเพลิง',"fire elemental's blessing":'พรภูตไฟ','fire wall':'กำแพงไฟ','fire pillar':'เสาไฟ',
'fire swing':'เหวี่ยงไฟ','firewind evocation':'อัญเชิญไฟและลม','flame armor':'เกราะเพลิง','flame arrow':'ธนูเพลิง','flame field':'สนามเพลิง','flame shock':'เพลิงช็อก',
'flame storm':'พายุเพลิง','flame volt':'โวลต์เพลิง','flight':'บิน','focus':'โฟกัส','focus eye':'ตาเพ่ง','focus mastery':'ชำนาญความแม่นยำ','force of moonshine':'พลังแสงจันทร์',
'free walk':'ก้าวอิสระ','freeze arrow':'ธนูน้ำแข็ง','giant body':'ร่างยักษ์','golden arch enemy':'ศัตรูคู่แค้นทองคำ','golden chaos nova beam':'ลำแสงคาออสโนวาทองคำ',
'golden energy volt':'โวลต์พลังงานทองคำ','golden nova break':'โนวาเบรกทองคำ','grace of holy shield':'พรโล่ศักดิ์สิทธิ์','great curse':'คำสาปมหันต์','great touch of mother nature':'สัมผัสยิ่งใหญ่แห่งธรรมชาติ',
'greater heal':'ฮีลขั้นสูง','ground charge':'พุ่งชนพื้นดิน','hp drain':'ดูด HP','hp up':'เพิ่ม HP','hp/mp up':'เพิ่ม HP/MP','hand of earth':'หัตถ์แห่งดิน','hand of darkness':'หัตถ์แห่งความมืด',
'hard rejection':'ปฏิเสธแข็งกร้าว','hard swing':'เหวี่ยงหนัก','harden skin':'ผิวแข็ง','haste':'เร่งความเร็ว','hawk strike':'โจมตีเหยี่ยว','heal':'ฮีล','heal master':'ปรมาจารย์ฮีล',
'healing of miracle':'การรักษาปาฏิหาริย์','health mastery':'ชำนาญพลังชีวิต','hell great curse':'คำสาปนรกมหันต์',"hell's fireball":'ลูกไฟนรก','hide shot':'ยิงซ่อนตัว','hide step':'ก้าวซ่อนตัว',
'holy bless':'พรศักดิ์สิทธิ์','horse crying':'ม้าร้อง','hyde regen':'ฟื้นฟูขณะซ่อน','ice armor':'เกราะน้ำแข็ง','ice ball':'ลูกน้ำแข็ง','ice spike':'หนามน้ำแข็ง','ice pillar':'เสาน้ำแข็ง',
'impenetrable defense':'การป้องกันไร้ช่องโหว่','improved mana':'เพิ่มมานา','improved resist':'เพิ่มการต้านทาน','increased armor':'เพิ่มเกราะ','increased life':'เพิ่มชีวิต','increased power':'เพิ่มพลัง',
'inferno volt':'โวลต์นรก','innate movement':'การเคลื่อนไหวโดยกำเนิด','intellegence of mage':'สติปัญญาเมจ','intelligence of healer':'สติปัญญาฮีลเลอร์','intelligence of mage':'สติปัญญาเมจ',
'intelligence of sorcerer':'สติปัญญาซอร์เซอเรอร์','invisibility':'ล่องหน','iron skin':'ผิวเหล็ก','jail of water':'คุกน้ำ','judgement':'พิพากษา','judgement strike':'โจมตีพิพากษา','kick':'เตะ',
'knee crash':'เข่ากระแทก','knighthood':'เกียรติอัศวิน','knuckle spear':'หมัดหอก','life regen':'ฟื้นฟูชีวิต','light spear':'หอกแสง','lightning shock':'สายฟ้าช็อก','mp up':'เพิ่ม MP',
'mage armor':'เกราะเมจ','magic arrow':'ธนูเวท','magic counterforce':'สะท้อนเวท','magic load':'บรรจุเวท','magic protection':'ป้องกันเวท','magic research':'วิจัยเวทมนตร์','magic rod':'คทาเวท',
'magical defense':'ป้องกันเวท','magical power':'พลังเวท','mana break':'ทำลายมานา','mana flow':'มานาไหลเวียน','mana heal':'ฮีลมานา','mana recovery':'ฟื้นฟูมานา','mana screen':'ม่านมานา',
'mana shield':'โล่มานา','mana barrier':'บาเรียมานา','mark of despair':'ตราแห่งความสิ้นหวัง','mark of earth':'ตราแห่งดิน','mark of thunder':'ตราแห่งสายฟ้า','mass drain':'ดูดหมู่','mass-drain':'ดูดหมู่',
'meditation':'ทำสมาธิ','mental defense':'ป้องกันจิต','mental preserve':'รักษาจิต','mental spirit':'จิตวิญญาณ','meteor':'อุกกาบาต','meteorite fall':'อุกกาบาตตก','mind break':'ทำลายจิต',
'mind training':'ฝึกจิต','misty chain':'โซ่หมอก','move mastery':'ชำนาญการเคลื่อนที่','multi strike':'โจมตีหลายครั้ง','multiple attack':'โจมตีหลายเป้า','natural mind':'จิตธรรมชาติ',
'nitro bomber':'ไนโตรบอมเบอร์','nova break':'โนวาเบรก','offense posture':'ท่าบุก','offensive howling':'หอนจู่โจม','overcome crisis':'ฝ่าวิกฤต',"owl's eye":'ตานกฮูก','pain field':'สนามความเจ็บปวด',
'paralyzing arrows':'ธนูอัมพาต','parasite':'ปรสิต','party heal':'ฮีลปาร์ตี้','party heal master':'ปรมาจารย์ฮีลปาร์ตี้','perfect body':'ร่างสมบูรณ์','photic shield':'โล่แสง','piercing':'ทะลวง',
'poison capsule':'แคปซูลพิษ','poison trap':'กับดักพิษ','poison arrow':'ธนูพิษ','power magnum':'พาวเวอร์แม็กนั่ม','power storm':'พายุพลัง','power training':'ฝึกพลัง','power up':'เพิ่มพลัง',
'promise of nature':'คำสัญญาแห่งธรรมชาติ','protection':'ปกป้อง','provoke':'ยั่วยุ','quick recovery':'ฟื้นตัวเร็ว','rage of mother earth':'ความพิโรธแม่พระธรณี','raise focus':'เพิ่มสมาธิ','rise focus':'เพิ่มสมาธิ',
'rapid arrow':'ธนูรัว','reflection shield':'โล่สะท้อน','regain':'ฟื้นคืน','reinforce':'เสริมกำลัง','resurrection':'ชุบชีวิต','rise mana':'เพิ่มมานา','roar':'คำราม','robe mastery':'ชำนาญชุดคลุม',
'robe of hell':'ชุดคลุมนรก','royal resistance':'การต้านทานราชันย์','scream of highlander':'เสียงร้องไฮแลนเดอร์','scream of warmaster':'เสียงร้องวอร์มาสเตอร์','screaming soul':'วิญญาณกรีดร้อง',
'scud':'พุ่งทะยาน','scythe mastery':'ชำนาญเคียว','secret study':'ศึกษาลับ','secret study mastery':'ชำนาญศึกษาลับ','seed of agony':'เมล็ดแห่งความทรมาน','self heal':'ฮีลตัวเอง',
'shadow form':'ร่างเงา','shadow step':'ก้าวเงา','shadow movement':'เคลื่อนไหวเงา','shaking head':'ส่ายหัว','sharpen':'ลับคม','shield strike':'โล่กระแทก','shield chop':'โล่ฟัน',
'shining arrow':'ธนูเปล่งประกาย','shock wave':'คลื่นกระแทก','skilled archery':'ยิงธนูชำนาญ','sleeping fog':'หมอกนิทรา','sloth':'เชื่องช้า','sloth curse':'คำสาปเชื่องช้า','slowshot':'ยิงชะลอ',
'smite':'ฟาดฟัน','snare':'บ่วงรัด','sonic break':'โซนิคเบรก','soul break':'ทำลายวิญญาณ','soul buster':'ขยี้วิญญาณ','soul drain':'ดูดวิญญาณ','soul eruption':'วิญญาณปะทุ','soul purification':'ชำระวิญญาณ',
'soul of archer':'วิญญาณอาร์เชอร์','soul of assassin':'วิญญาณแอสแซสซิน','soul of cleric':'วิญญาณเคลริก','soul of elementalist':'วิญญาณเอเลเมนทัลลิสต์','soul of fire':'วิญญาณไฟ',
'soul of highlander':'วิญญาณไฮแลนเดอร์','soul of ranger':'วิญญาณเรนเจอร์','soul of royal knight':'วิญญาณรอยัลไนท์','soul of specialist':'วิญญาณสเปเชียลลิสต์','soul of temple knight':'วิญญาณเทมเพิลไนท์',
'soul of war master':'วิญญาณวอร์มาสเตอร์','soul of witch':'วิญญาณวิช','soul of wizard':'วิญญาณวิซาร์ด','speed step':'ก้าวเร็ว','spell focus':'สมาธิร่ายเวท','spin chop':'หมุนฟัน','spirit blood':'โลหิตวิญญาณ',
'spirit haste':'วิญญาณเร่งเร็ว','splitting field':'สนามแยก','spring of mana':'น้ำพุมานา','sprint':'วิ่งเร็ว','staff mastery':'ชำนาญไม้เท้า','stone':'กลายเป็นหิน','stone pillar':'เสาหิน','stone skin':'ผิวหิน',
'storm':'พายุ','storm arrow':'ธนูพายุ','storm cloud':'เมฆพายุ','storm shot':'ยิงพายุ','strength of knight':'พละกำลังไนท์','strengthen spirit':'เสริมจิตวิญญาณ','stun shot':'ยิงสตัน','sudden attack':'จู่โจมฉับพลัน',
'sudden evolution':'วิวัฒนาการฉับพลัน','sudden precision':'แม่นยำฉับพลัน','summon earth elemental':'อัญเชิญภูตดิน','summon fire elemental':'อัญเชิญภูตไฟ','summon high earth elemental':'อัญเชิญภูตดินขั้นสูง',
'summon high fire elemental':'อัญเชิญภูตไฟขั้นสูง','summon high water elemental':'อัญเชิญภูตน้ำขั้นสูง','summon high wind elemental':'อัญเชิญภูตลมขั้นสูง','summon water elemental':'อัญเชิญภูตน้ำ',
'summon wind elemental':'อัญเชิญภูตลม','summon of ancient weapon':'อัญเชิญอาวุธโบราณ','support magic':'เวทสนับสนุน','survival training':'ฝึกเอาตัวรอด','swift bash':'แบชรวดเร็ว','sword wave':'คลื่นดาบ',
'sword of wind':'ดาบแห่งสายลม','taunt':'ท้าทาย','telekenisis':'เทเลไคนีซิส','temple offense':'จู่โจมวิหาร','terra spear':'หอกปฐพี','the last immunity':'ภูมิคุ้มกันสุดท้าย','throw dagger':'ขว้างมีด',
'thunder':'สายฟ้า','thunder armor':'เกราะสายฟ้า','titan force':'พลังไททัน','to the shadow':'สู่เงามืด','toughness':'ความทรหด','transformation':'แปลงร่าง','traps':'กับดัก','trick swing':'เหวี่ยงหลอก',
'triple bash':'ทริปเปิลแบช','tumble cleave':'กลิ้งฟัน','twister':'ทอร์นาโด','two weapon fighting':'สู้สองอาวุธ','two hand control':'ควบคุมสองมือ','two hand pierce':'แทงสองมือ','tyrant':'ทรราช',
'ultimate strength':'พลังสูงสุด','un-holy mana':'มานาอธรรม','uncanny movement':'เคลื่อนไหวพิสดาร','upgrade mana':'อัพเกรดมานา','uppercut':'อัปเปอร์คัต',"veteran's composure":'ความสุขุมของทหารผ่านศึก',
'vision master':'ปรมาจารย์การมองเห็น','vision study':'ศึกษาการมองเห็น','vital conversion':'แปลงพลังชีวิต','vital mastery':'ชำนาญจุดตาย','vital spot blow':'โจมตีจุดตาย','vitality control':'ควบคุมพลังชีวิต',
'wall of belief':'กำแพงศรัทธา','war stamp':'กระทืบสงคราม',"water elemental's blessing":'พรภูตน้ำ','weapon break':'ทำลายอาวุธ','weapon mastery':'ชำนาญอาวุธ','weapon perfection':'อาวุธสมบูรณ์แบบ',
'weapon reject':'ปัดอาวุธ','whisper of water':'กระซิบแห่งสายน้ำ','whittling spray':'สเปรย์เฉือน','wild axe':'ขวานป่าเถื่อน',"wind elemental's blessing":'พรภูตลม','wind storm':'พายุลม','wind cutter':'ใบมีดลม',
'winds blessing':'พรแห่งสายลม','windy hands':'มือสายลม','windy step':'ก้าวสายลม','wing shaking':'สะบัดปีก','wrath of light':'ความพิโรธแห่งแสง','quick fire':'ยิงเร็ว',
}
TAG = {'[horse]':'[ม้า]','[mount]':'[พาหนะ]','[dragon]':'[มังกร]','[cube]':'[คิวบ์]'}
CLS = {'ER':'อีเอ็กซ์โรก','H':'ฮีลเลอร์','K':'ไนท์','M':'เมจ','N':'ไนท์แชโดว์','R':'โรก','S':'ซอร์เซอเรอร์','T':'ไททัน'}
def skill_th(name):
    s = name.strip(); pre = ''; post = ''
    s = s.replace('(|)', '').strip()
    m = re.match(r'^\[(\w+)\]\s*(.*)$', s)
    if m: pre = TAG.get('[' + m.group(1).lower() + ']', '') + ' '; s = m.group(2)
    m = re.match(r'^(.*?)\s*(\[\w+\])$', s)
    if m: post = ' ' + TAG.get(m.group(2).lower(), ''); s = m.group(1)
    m = re.match(r'^(.*?)\s*\((lv\d)\)$', s, re.I)
    if m: post = ' (' + m.group(2).upper().replace('LV', 'Lv') + ')' + post; s = m.group(1)
    m = re.match(r"^(.*?)\((ER|H|K|M|N|R|S|T)\)$", s)
    if m: post = ' (' + CLS[m.group(2)] + ')' + post; s = m.group(1)
    m = re.match(r'^(.*?)\s*(\d+)$', s)
    if m and m.group(1).lower() in B: post = ' ' + m.group(2) + post; s = m.group(1)
    t = B.get(s.lower().strip())
    return (pre + t + post).strip() if t else None
