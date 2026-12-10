# 0_อ่านก่อน — ชุดเซิร์ฟเวอร์ LastChaos TH2018 «พร้อมเล่นจริง»

**อัปเดต:** 2026-12-10 UTC | repo `famoh01/LC-` | branch `arena/0842e8b5-lc`

---

## ⚠️ ตอบคำถามหลักก่อนเลย: ต้องรันบนไหน?

**รันบน Linux x64 เท่านั้น** (แนะนำ **Ubuntu 24.04**)

| ต้องการ | ทำยังไง |
|---|---|
| เครื่อง Windows | ติดตั้ง **WSL2 + Ubuntu 24.04** แล้วรันทุกคำสั่งในหน้าต่าง Ubuntu |
| เครื่อง Linux / VPS | ใช้ Ubuntu 24.04 ได้เลย (แนะนำที่สุดสำหรับเปิดให้คนอื่นเล่น) |
| Docker | `docker run -it -v "$PWD:/srv" ubuntu:24.04 bash` แล้วทำตามขั้นตอนเดียวกัน |
| Windows แบบ native (`.exe`) | **ไม่ได้** — ไบนารีที่คอมไพล์เป็น **ELF 64-bit** ไม่ใช่ PE ของ Windows |

เหตุผล: งานที่ 1 ตั้งต้นระบุ *"ฝั่งเซิร์ฟเวอร์เป็น Linux"* และ workflow build ด้วย `g++` บน `ubuntu-24.04`
โค้ดใช้ `pthread/unistd/arpa/inet/dlfcn` + เชื่อม `libmariadb`, `liblog4cxx`, `libbotan-2`, Boost
ผลลัพธ์จึงเป็น ELF ที่ Windows รันไม่ได้โดยตรง (คนละฟอร์แมตกับ `Nksp.exe` ฝั่งลูกค้า)

> ไฟล์ 2 อันที่คุณแนบมา (`Last-Chaos-Thai-Windows-Server-Pack.zip`, `Last-Chaos-main.zip`)
> เป็น **ชุดเซิร์ฟเวอร์ Windows** ที่มี `.exe` + `libmysql.dll` + `StartServers.bat`
> จึง "ดูครบ" กว่า — แต่ `.exe` เหล่านั้นเป็นบิลด์คนละรุ่นกับไคลเอนต์ TH2018 ที่เราเพิ่งคอมไพล์
> **เอามาแทนไบนารีของเราไม่ได้** (โปรโตคอล/สคีมา DB ไม่ตรง) รายละเอียดดูหัวข้อถัดไป

---

## 1. วิเคราะห์ไฟล์อ้างอิง + ความเข้ากันได้ (ทำไมของเราถึงดู "น้อย")

| ไฟล์ | ขนาด | คืออะไร |
|---|---|---|
| `Last-Chaos-main.zip` | 121,137,772 B | archive ของ repo สาธารณะ `OllyBaru/Last-Chaos@main` (ขนาดตรงกันเป๊ะ) |
| `Last-Chaos-Thai-Windows-Server-Pack.zip` | 128,185,506 B | ชุด Windows Server Pack ที่ดัดแปลงเป็นภาษาไทย (ใหญ่กว่าประมาณ 7 MB = SQL/คอนฟิกไทยที่เพิ่มเข้าไป) |

โครงสร้างที่พบในแพ็กอ้างอิง (`ServerRelease/`):

```
Login/       LoginServer.exe  + newStobm.bin + log.xml + LogFiles/
Messenger/   Messenger.exe    + newStobm.bin + log.xml + LogFiles/
Connector/   Connector.exe    + newStobm.bin + log.xml + LogFiles/ + newStobm.bin
Helper/      Helper.exe       + newStobm.bin + log.xml + LogFiles/
SubHelper/   SubHelper.exe    + newStobm.bin + log.xml + LogFiles/
Gameserver/  GameServer.exe   + newStobm.bin + log.xml + LogFiles/
             data/  ... 151 ไฟล์ (.sat .sht socket_config.json event.ini CashType.bin ...)
Billing/     ReZasCashServer.exe + Config.RAWR
StartServers.bat / killlc.bat
```

### ผลตรวจความเข้ากันได้กับสิ่งที่เราคอมไพล์เสร็จ ✅

| ประเด็น | ผล |
|---|---|
| จำนวนโปรเซส | ตรงกัน 6 ตัว: LoginServer, Messenger, Connector, Helper, SubHelper, GameServer (แพ็กอ้างอิงมี Billing เพิ่มอีก 1 ซึ่งของเราไม่ได้ build) |
| **รูปแบบคอนฟิก** | ✅ ตรงกันเป๊ะ — โค้ดเรา `CConfigFile::Load()` อ่าน **`newStobm.bin`** (ข้อความ INI ธรรมดา ไม่ได้เข้ารหัส) มี `[Server] [User DB] [Auth DB] [Data DB] [Char DB] ...` เหมือนในแพ็ก |
| **ตำแหน่งคอนฟิก GameServer** | ✅ โค้ดเราอ่าน `data/newStobm.bin` และแพ็กมีไฟล์นี้พอดี (ไม่ใช่แค่ตัวที่ root) |
| `data/event.ini` | ✅ มี (โค้ดเรา define `DEV_EVENT_AUTO` จึงต้องมีไฟล์นี้) |
| `data/socket_config.json` | ✅ มี และโค้ดเรา `fopen("./data/socket_config.json")` |
| **ไฟล์แผนที่** | ✅ **92 จาก 94 ไฟล์** ที่ `t_zonedata` ใน SQL ของเราอ้างถึง มีอยู่ในแพ็ก (เช่น `StartZone_1536_1536_0.sat/.sht`, `Dratan_3072_3072_0.sat`) ขาดแค่ `Dungeon3_pvp_504_504_0.sat/.sht` |
| `log.xml` | ✅ log4cxx ใช้ `./LogFiles/${logfile}.log` ตรงกับโฟลเดอร์ที่มีอยู่ |
| ไบนารี `.exe` | ❌ **ใช้ไม่ได้** — เป็น PE Windows จากบิลด์ ep4/2010–2012 คนละรุ่นกับ TH2018 |
| ฐานข้อมูล | ❌ แพ็กอ้างอิง **ไม่มีไฟล์ .sql** เลย → ผมเติมสคีมาจาก `openlastchaos/lastchaos-database` ให้ครบ 3 ฐาน |
| ค่า IP/DB เดิม | ⚠️ ชี้ `25.11.248.206` / `20.197.225.254` + user `test/snitch` + DB `ep4_*` → **ผมแก้ให้เป็น `127.0.0.1` + `lc/lc1234` + `lc_auth/lc_data/lc_db` แล้ว** |
| พอร์ต | ⚠️ ใน `Gameserver/data/newStobm.bin` เดิมเป็น 8701/80400/60500 ไม่ตรงกับ Connector (4101/4006/4112) → **ผมจัดให้ตรงกันแล้ว** |

**สรุป:** ของที่ "ขาด" ไม่ใช่ผลจาก build ตก แต่เป็น **ไฟล์รันไทม์ที่ไม่ได้มาจากการคอมไพล์**
(คอนฟิก + แผนที่ + ฐานข้อมูล + สคริปต์) ซึ่งผมประกอบเข้าให้ในแพ็กนี้แล้ว

---

## 2. สิ่งที่อยู่ในแพ็กนี้

```
LastChaos_TH2018_SERVER/
├── 0_อ่านก่อน_TH.md          ← ไฟล์นี้
├── build_manifest.json       ขนาด + sha256 ของไบนารีทั้ง 6
├── ServerRelease/
│   ├── Login/       LoginServer   + newStobm.bin + log.xml + LogFiles/
│   ├── Messenger/   Messenger     + newStobm.bin + log.xml + LogFiles/
│   ├── Connector/   Connector     + newStobm.bin + log.xml + LogFiles/
│   ├── Helper/      Helper        + newStobm.bin + log.xml + LogFiles/
│   ├── SubHelper/   SubHelper     + newStobm.bin + log.xml + LogFiles/
│   └── Gameserver/  GameServer    + newStobm.bin + log.xml + LogFiles/
│                    data/  (แผนที่ .sat/.sht, socket_config.json, event.ini, ...)
├── db/
│   ├── 01_data.sql.xz                ฐาน lc_data (t_item/t_npc/t_shop/t_zonedata ...)
│   ├── newproject_db_auth.sql        ฐาน lc_auth (bg_user/t_users/t_connect_log ...)
│   ├── newproject_db.sql             ฐาน lc_db   (t_characters/t_inven/t_guild ...)
│   ├── newproject_db-t_lcball.sql
│   └── import_db.sh                 สร้าง DB + user + import + บัญชีทดสอบ
├── client/
│   ├── sl.dta                       ไฟล์ชี้ IP เซิร์ฟเวอร์ (ค่าเริ่มต้น 127.0.0.1:4001)
│   └── make_sl_dta.py               ใช้สร้าง sl.dta ใหม่เมื่อเปลี่ยน IP
├── start_all.sh / stop_all.sh / check.sh / set_ip.sh
└── README_TH.md
```

---

## 3. วิธีเปิดเซิร์ฟเวอร์ (ทำตามลำดับ)

### 3.1 เตรียมเครื่อง (Ubuntu 24.04 / WSL2)

```bash
cd ~/LastChaos_TH2018_SERVER
sudo apt-get update -qq
sudo apt-get install -y -qq --no-install-recommends \
  mariadb-server \
  libbotan-2-19 liblog4cxx15 libjsoncpp25 libmariadb3 \
  libcurl4t64 libssl3t64 zlib1g \
  libboost-system1.83.0 libboost-thread1.83.0 libboost-filesystem1.83.0 \
  libboost-regex1.83.0 libboost-chrono1.83.0 libboost-date-time1.83.0 \
  libboost-serialization1.83.0 \
  xz-utils procps iproute2
sudo service mariadb start        # WSL2 ใช้คำสั่งนี้ (บน VPS ใช้ systemctl)
```

> ตรวจไลบรารีก่อนรัน: `ldd ServerRelease/Gameserver/GameServer` ต้องไม่มี `not found`
> (ถ้าขึ้น ให้ติดตั้งแพ็กเกจ `-dev` ชุดเดียวกับ workflow ตาม `docs/RUN_SERVER_TH.md`)

### 3.2 นำเข้าฐานข้อมูล (ครั้งเดียว)

```bash
sudo ./db/import_db.sh
```

สคริปต์สร้าง `lc_auth` / `lc_data` / `lc_db`, user `lc / lc1234`, import SQL ทั้ง 3 ชุด
และสร้าง **บัญชีทดสอบ `test` / รหัส `1234`** ให้เลย

### 3.3 เปิดเซิร์ฟเวอร์

```bash
./start_all.sh
./check.sh          # ดูโปรเซส + พอร์ต + log ล่าสุด
```

ลำดับที่สคริปต์ใช้ (ตรงกับ `StartServers.bat` ต้นฉบับ):
`Messenger → Helper → SubHelper → Connector → LoginServer → GameServer`
(ข้าม Billing ซึ่งเป็น `.exe` Windows และไม่ได้อยู่ในสโคปงานที่ 1)

พอร์ตที่ใช้: `4001` Login · `4112` Messenger · `4006` Connector · `3000` Helper ·
`50401`/`4102` SubHelper · `4101` GameServer

> **สำคัญ:** โค้ดใช้ `getcwd()` หา `newStobm.bin` จึง **ต้อง `cd` เข้าโฟลเดอร์ย่อยก่อนรัน**
> `start_all.sh` ทำให้อยู่แล้ว ถ้ารันเองต้อง `(cd ServerRelease/Login && ./LoginServer)` เสมอ

### 3.4 ให้ไคลเอนต์เชื่อมเข้ามา

1. เอาไฟล์จากแพ็ก `client-win32-thai` (9 ไฟล์ + `lib*.dll`) ไปวางในโฟลเดอร์เกม TH2018 เดิม
   (ต้องมีข้อมูลเกมครบ: แผนที่ พื้นผิว เสียง ฯลฯ)
2. ก็อป `client/sl.dta` ไปวาง **ข้าง ๆ `Nksp.exe`**
3. เปิด `Nksp.exe` → ล็อกอิน **`test` / `1234`**

ถ้าเซิร์ฟเวอร์อยู่คนละเครื่อง ให้แก้ IP ทั้ง 2 ฝั่ง:

```bash
./set_ip.sh 192.168.1.50                 # แก้ newStobm.bin ทุกตัว + config ภายใน
python3 client/make_sl_dta.py 192.168.1.50   # สร้าง sl.dta ใหม่ แล้วก็อปไปข้าง Nksp.exe
```

แล้วเปิดพอร์ต `4001, 4006, 4101, 4102, 4112, 3000, 50401` บน firewall/VPS
(`sudo ufw allow 4001/tcp` ฯลฯ) และใน `Login/newStobm.bin` ตั้ง `AllowExternalIP=TRUE` (ตั้งไว้แล้ว)

### 3.5 หยุด / แก้ปัญหา

```bash
./stop_all.sh
tail -50 ServerRelease/Gameserver/LogFiles/*.log
sudo mysql lc_auth -e "SELECT user_id,passwd FROM bg_user;"   # ตรวจบัญชี
```

| อาการ | สาเหตุ / แก้ |
|---|---|
| ขึ้น `File Open Error` | รันจากโฟลเดอร์ผิด → ใช้ `start_all.sh` |
| `Can't connect to MySQL server` | ยังไม่ได้ `service mariadb start` หรือ user/รหัสไม่ตรง |
| ล็อกอินไม่ได้ | รหัสผ่านใน `bg_user` ต้องเป็นข้อความธรรมดา (โค้ด TLD ใช้ plain/MD5/bcrypt ตามความยาว) |
| ขึ้นโซนแล้วเดินไม่ได้ | ไฟล์ `.sat/.sht` วางไม่ครบ → ดู `data/` (มี 92/94 ไฟล์จาก `t_zonedata`) |
| Client ไม่เห็นเซิร์ฟเวอร์ | วาง `sl.dta` ผิดตำแหน่ง หรือ IP ใน `sl.dta` ไม่ตรง |

---

## 4. ข้อจำกัดที่ควรรู้ (บอกตรง ๆ)

- **แผนที่ 92/94 ไฟล์** ตรงกับ `t_zonedata`; ขาด `Dungeon3_pvp_504_504_0.sat/.sht`
  (โซน PvP ดันเจี้ยน 3) — ถ้าจะเข้าโซนนี้ต้องหาไฟล์จากชุด TH2018 เดิมของคุณ
- **Billing / Cash server** (`ReZasCashServer.exe`) เป็น Windows ไม่ได้รวม และโค้ดเราไม่ได้ build
  ระบบเติมเงิน/คชภัณฑ์จึงยังไม่ทำงาน (เล่นปกติ/ล็อกอิน/สร้างตัวละครได้)
- **สคีมา DB** มาจาก `openlastchaos/lastchaos-database` (คนละ repo กับซอร์ส server แต่เป็นชุดเดียวกับที่อัปสตรีมอ้างถึง) — หากชุดเดิมของคุณมีสคีมา TH2018 ที่ newer กว่า ให้ import ทับได้
- `t_clientversion` ใน SQL = `25000` ต้องตรงกับที่ไคลเอนต์รายงาน มิฉะนั้น Login ปฏิเสธเวอร์ชัน
- ถ้าต้องการ **native Windows `.exe`** จริง ๆ ต้องพอร์ตซอร์สใหม่ (Winsock/MSVC) + ทำแพตช์ 14 ตัวใหม่
  — เป็นโปรเจกต์แยก ไม่ใช่การเปลี่ยนชื่อไฟล์ และจะไม่ใช่บิลด์ TH2018 ที่เขียวอยู่ตอนนี้

---

## 5. ตรวจว่าไฟล์ไม่เสีย

```bash
sha256sum -c ../LastChaos_TH2018_SERVER_Playable_Linux_x64.zip.sha256
cat build_manifest.json        # ขนาด + sha256 ของไบนารีทั้ง 6
file ServerRelease/Gameserver/GameServer   # ELF 64-bit LSB pie executable, x86-64
```

ต้นทางไบนารี: `build-server` run `48522205387` ✅ (เขียว) · ไคลเอนต์: `build-client` run `48527335147` ✅
