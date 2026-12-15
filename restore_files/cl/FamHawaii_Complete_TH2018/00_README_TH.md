# FamHawaii LastChaos TH2018: แพ็กรวมชุดเดียว

ซอร์ส november-2018 ชุดเดียวกันทั้งฝั่งลูกค้าและเซิร์ฟเวอร์ เลเวลตัน 185 มี 7 อาชีพ (Titan, Knight, Healer, Mage, Rogue, Sorcerer, Night Shadow) ภาษาไทย

## ทำตาม 4 ขั้นนี้

### ขั้น 1: สั่งคอมไพล์ (ทำครั้งเดียว)
1. เปิด Arena AI แชทใหม่ แล้วเปิดตัวเชื่อมต่อ GitHub
2. แนบไฟล์ `02_ArenaAI_attach/FamHawaii_GitHub_Kit.zip`
3. คัดลอกข้อความทั้งหมดใน `01_PROMPT_ArenaAI.txt` ไปวาง แล้วกดส่ง
4. รอ AI ส่งลิงก์ artifacts กลับมา 3 ชุด:
   - `client-win32-thai`: Nksp.exe และ dll
   - `server-bin-linux-x64`: โปรแกรมเซิร์ฟเวอร์
   - `client-itemAll-lod`: ไฟล์ไอเท็มที่มี NS ครบ

### ขั้น 2: เปิดเซิร์ฟเวอร์บนเครื่องเช่า
- **สเปก:** VPS Linux (Ubuntu 22.04/24.04 หรือ Debian 12) RAM 2 GB ขึ้นไป แนะนำ 4 GB
- **พอร์ตที่ต้องเปิด:** 4001 และ 4101
- อัปโหลดโฟลเดอร์ `server_ready/` ขึ้นเครื่อง แล้วรันคำสั่งต่อไปนี้:
```bash
cd server_ready
sudo bash scripts/install_deps.sh
cp config/famhawaii.env.example config/famhawaii.env && nano config/famhawaii.env   # FH_PUBLIC_IP = IP เครื่องเช่า
bash scripts/setup_database.sh          # พิมพ์ YES
bash scripts/configure.sh
bash scripts/create_account.sh <ไอดี> <รหัสผ่าน>
bash scripts/famhawaii.sh start
```
`server_ready/` มีโปรแกรมที่คอมไพล์แล้วอยู่ในตัว เปิดได้เลยโดยไม่ต้องรอขั้น 1 ถ้าจะใช้ตัวใหม่จาก `server-bin-linux-x64` ให้นำไปแทนไฟล์ชื่อเดียวกันใน `Login/`, `GameServer/` และโฟลเดอร์อื่น ๆ

### ขั้น 3: ประกอบตัวเกม (Windows)
1. ติดตั้ง `client_game/addons/VC_redist.x86.exe` (ทำครั้งเดียว)
2. แตก artifact `client-win32-thai` (และ `client-itemAll-lod` ถ้ามี)
3. ดับเบิลคลิก `client_game_Assemble.bat` แล้วตอบ 3 คำถาม:
   1. โฟลเดอร์ artifact
   2. ไฟล์ itemAll.lod (กด Enter เพื่อข้ามได้)
   3. IP เครื่องเช่า
4. สคริปต์จะคัดลอก exe/dll ลงใน `client_game/Bin` ตั้ง IP และสร้าง `Start-FamHawaii.bat` ให้

### ขั้น 4: เล่น
- เปิดเกมด้วย `client_game/Start-FamHawaii.bat` แล้วล็อกอินด้วยไอดีที่สร้างในขั้น 2
- **Night Shadow:** สร้างได้เมื่อไอดีมีตัวละครเลเวล 90 ขึ้นไป หรือมีบัตร NS (ไอเท็ม 4914)

## ในแพ็กมีอะไร
| โฟลเดอร์/ไฟล์ | เนื้อหา |
|---|---|
| `01_PROMPT_ArenaAI.txt` | ข้อความสั่งงาน Arena AI (คัดลอกไปวางได้เลย) |
| `02_ArenaAI_attach/FamHawaii_GitHub_Kit.zip` | แนบให้ Arena AI: แพตช์เซิร์ฟเวอร์ 14 ไฟล์, สคริปต์ build, Ecc ที่แก้แล้ว, SQL ไอเท็ม |
| `server_ready/` | เซิร์ฟเวอร์พร้อมรัน: โปรแกรม 6 ตัว, ดาต้าแมพทุกโซน, SQL ไอเท็ม/NPC/สกิล/เควสต์, สคริปต์ติดตั้ง |
| `client_game/` | ข้อมูลเกมไทย (Data, Local, Classes, Shaders, Fonts) ใส่ข้อความไทย Fam Hawaii, Option_Game.xml และ GfxAPI.txt=1 ไว้แล้ว **ไม่มี exe/dll เดิม** (`Bin/` ว่างไว้รอไฟล์ที่คอมไพล์เอง) |
| `client_tools/` | สคริปต์ตั้ง IP (`client_game_Assemble.bat` เรียกใช้ให้อัตโนมัติ) |
| `client_game_Assemble.bat` | ประกอบตัวเกมในคลิกเดียว |
| `source/` | ซอร์สเต็มทั้งสองฝั่ง (client = LCClient.sln G_THAI, server = ซอร์สใส่แพตช์แล้ว) + `.github/workflows` สำรองไว้ ใช้ในกรณีอยากอัปเองแทนการ fork |

## หมายเหตุ
- ข้อมูลเกมใน `client_game/` เอามาจากไคลเอนต์ไทย TH181010 (ต.ค. 2018) **เฉพาะไฟล์ข้อมูล** ตัด Nksp.exe, Engine.dll, EasyAntiCheat และตัวติดตั้งออกหมดแล้ว
- ไคลเอนต์ที่คอมไพล์เองยังไม่ได้ทดสอบเปิดจริง ถ้าแครช ให้ส่ง `client_game/Bin/ErrorLog.txt` หรือข้อความ error มาแก้ต่อ
- ก่อนเปิดให้คนทั่วไปเล่น ควรแก้ 2 จุด: รหัสผ่านใน `bg_user` ยังไม่เข้ารหัส และ Login มีไอดีที่ข้ามการตรวจ (ดู `server_ready/README_TH.md`)
