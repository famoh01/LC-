# Fam Hawaii Server — TH181010 (รอบ 43)

เซิร์ฟเวอร์ Last Chaos สำหรับ Linux ใช้กับไคลเอนต์ไทย `TH181010`
คอมไพล์จากซอร์ส `november2018` บวกแพตช์ `0001..0011` (`patches_th2018`) และแพตช์ `0012..0014` (อยู่ในโฟลเดอร์ `patches/`)

## ในแพ็กนี้มีอะไรบ้าง
| โฟลเดอร์ | เนื้อหา |
|---|---|
| `Messenger/ Helper/ SubHelper/ Connector/ Login/ GameServer/` | ไบนารีเซิร์ฟเวอร์ 6 ตัว (Linux x86-64) |
| `GameServer/data/` | ไฟล์แมพ `.sat/.sht` และข้อมูลรันไทม์ |
| `sql/` | ฐานข้อมูล 4 ชุด พร้อมข้อมูลเกมเดือนพฤศจิกายน 2018 และตารางบัญชีภาษาไทย |
| `scripts/` | สคริปต์ติดตั้ง ตั้งค่า สร้างบัญชี และสั่ง start/stop |
| `config/ conf/` | ไฟล์ตั้งค่า (`famhawaii.env`) และค่าของ MariaDB |
| `patches/` | แพตช์ซอร์ส `0012..0014` |
| `tools/` | เครื่องมือทดสอบ (`peer_game_client`, `seed_characters_probe`, `memory_patches.py`) |
| `docs/` | รายงานรอบ 23 และรอบ 43 |

## ขั้นตอนติดตั้ง (Ubuntu/Debian)
```bash
sudo bash scripts/install_deps.sh            # ติดตั้ง MariaDB และไลบรารี (ตั้ง lower_case_table_names=1, tis620)
cp config/famhawaii.env.example config/famhawaii.env
nano config/famhawaii.env                    # แก้ FH_PUBLIC_IP เป็น IP ของเครื่องนี้
bash scripts/setup_database.sh               # สร้างฐานข้อมูล 4 ชุด (พิมพ์ YES เพื่อยืนยัน)
bash scripts/configure.sh                    # สร้างไฟล์ newStobm.bin ทุกตัว
bash scripts/create_account.sh <ไอดี> <รหัสผ่าน>
bash scripts/famhawaii.sh start              # เปิดตามลำดับ Messenger > Helper > SubHelper > Connector > Login > GameServer
```
ต้องเปิดพอร์ต `4001` (Login) และ `4101` (Game) ในไฟร์วอลล์ ส่วนพอร์ตอื่นให้ใช้แค่ 127.0.0.1

ฝั่งผู้เล่น: ใช้ไคลเอนต์ที่คอมไพล์จาก `../client` (ดู README หลัก)

## สิ่งที่แก้แล้วในแพ็กนี้
- `t_characters.a_admin` เปลี่ยนค่าเริ่มต้นเป็น **0** (เดิมเป็น 10 ทำให้ตัวละครใหม่ทุกตัวได้สิทธิ์ GM)
- แพตช์ `0014` ทำให้ขนาดแพ็กเก็ต `appearPc` (`0x1A5`) ตรงกับไคลเอนต์ไทย ถ้าไม่มีแพตช์นี้ไคลเอนต์จะแครชเมื่อเจอผู้เล่นคนอื่น
- แพตช์ `0013` ทำให้เซิร์ฟเวอร์รับ nation 9 ของ TH181010 ได้

## ข้อจำกัดที่ยังมีอยู่ (ต้องอ่าน)
1. **อาชีพ Night Shadow (NS):** ฝั่งเซิร์ฟเวอร์เปิดอยู่แล้ว สร้างได้เมื่อไอดีมีตัวละครเลเวล 90 ขึ้นไป หรือมีบัตร NS (ไอเท็ม 4914) ต้องใช้ไคลเอนต์ที่คอมไพล์จาก `source/client` (Engine.dll ของ TH181010 เดิมแครชเมื่อเจอ NS)
2. ไฟล์ `itemAll.lod` ของข้อมูลเกม TH ยังขาดไอเท็ม NS 391 ชิ้น ต้องสร้างใหม่ (งานที่ 3 ในพรอมต์)
3. รหัสผ่านใน `bg_user` ยังเก็บแบบไม่เข้ารหัส และซอร์สยังมีไอดีที่ข้ามการตรวจได้ (`IP_BLOCK_AUTO`) ควรแก้ก่อนเปิดให้คนทั่วไปเล่น
4. ถ้าไคลเอนต์แครชตอนเจอ NPC/มอนสเตอร์บางตัว ให้ลบแถวใน `t_npc_regen` ที่ ID ไม่มีอยู่ใน `Data/mobAll.lod` ของไคลเอนต์ (ในสภาพแวดล้อมทดสอบทำขั้นนี้ไว้แล้ว)
5. GameServer ที่เปิดครบทุกโซนใช้ RAM ประมาณ 800 MB ขึ้นไป แนะนำให้เครื่องมี RAM 2 GB ขึ้นไป
6. แพ็กนี้ยังไม่ได้ทดสอบซ้ำแบบติดตั้งใหม่ทั้งชุดหลังแพ็ก ที่ทดสอบแล้วคือในสภาพแวดล้อม scratch รอบ 42–43
