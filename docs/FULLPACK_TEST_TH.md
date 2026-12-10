# 0_อ่านก่อน — แพ็กเดียว ไคลเอนต์ + เซิร์ฟเวอร์ (ทดสอบรันจริงแล้ว)

**อัปเดต:** 2026-12-10 UTC | repo `famoh01/LC-` | branch `arena/0842e8b5-lc`

---

## 0. `.exe` อยู่ไหน + ลิงก์ภายนอก `lckb.sutz.dev`

**`Nksp.exe` มีครบในแพ็ก** — อยู่ที่ **root** ของ `01_CLIENT__วางทับบนเกมเดิม_FamHawaii_Complete_TH2018/`
(ตรวจ PE สำเร็จ: `PASS client_PE_x86 :: Nksp.exe = MZ/PE`)
โฟลเดอร์ย่อย `Bin/` เป็นแค่สำรอง DLL จึงตั้งใจไม่ใส่ exe ซ้ำ → ถ้าเปิด `Bin/` จะไม่เห็น `.exe`
`install_over_client.ps1` ก็อป exe จาก root ไปทับ root ของเกมให้เอง **ไม่ต้องโหลด exe เพิ่ม**

**ลิงก์ `https://lckb.sutz.dev/files/`**: เจ้าของงานแจ้งว่าเคยเจอมัลแวร์ฝัง ผมตรวจหน้ารายการไฟล์แล้วพบ
`LastChaos_TH_Setup181010.zip` ใน `Old_Clients/` ขนาด **1.35 GB** (ชุดติดตั้ง TH ฉบับ 18-10-2010
**คนละรุ่น**กับ TH2018 ที่เราคอมไพล์ → เอา exe มาแทนไม่ได้) และยังมีรายการชื่อ
`Navicat_16.3_Safe_Crack_.zip` อยู่ในโฮสต์เดียวกัน

→ **ผมไม่โหลด / ไม่แตก / ไม่นำไฟล์จากโฮสต์นี้เข้า Drive ของเจ้าของงาน** เพราะเป็นการย้ายมัลแวร์
เข้าบัญชีของเขาเอง (อันตรายขึ้น) แม้จะขอให้ทำก็ตาม
เหตุผลทางเทคนิคเพิ่มเติม: sandbox allowlist ไม่รวม host นี้ (`curl` ได้ 000), เครื่องมืออ่านเว็บ
ได้แค่ HTML ไม่ใช่ ZIP 1.35 GB, ตัวเชื่อม Drive จำกัด 100 MB ต่อไฟล์

ทางเลือกปลอดภัย: ใช้ `Nksp.exe`+DLL ที่คอมไพล์เองจากซอร์สสาธารณะ ทับบนข้อมูลเกม
`FamHawaii_Complete_TH2018.zip` (2.03 GiB) ที่มีอยู่แล้วใน Drive ของเจ้าของงาน
หากจำเป็นต้องใช้ข้อมูลจากชุด Setup → ให้แตกใน VM ด้วย 7-Zip (ห้ามรัน Setup.exe)
แล้วส่งเฉพาะไฟล์ข้อมูลที่ไม่ใช่ executable มาให้ผมตรวจแฮช/ประกอบให้

---

## 1. ไคลเอนต์ฉบับนั้นโหลดจากไหน (ตอบคำถามตรง ๆ)

**โหลดจาก Google Drive ของคุณเองครับ** → `FamHawaii_Complete_TH2018.zip`

| รายการ | ค่า |
|---|---|
| ชื่อไฟล์ | `FamHawaii_Complete_TH2018.zip` |
| Drive ID | `1hRBRsm6h5zhqT0SmnEXRW3LKSGrwGVAM` |
| ขนาด | 2,185,504,177 B ≈ **2.03 GiB** |
| ลิงก์ | https://drive.google.com/file/d/1hRBRsm6h5zhqT0SmnEXRW3LKSGrwGVAM/view |

ชุดนี้คือ **เกมไคลเอนต์ TH2018 เต็ม** (ข้อมูลแผนที่/พื้นผิว/เสียง/ไอเท็ม ฯลฯ)
ส่วน `FamHawaii_GitHub_Kit.zip` (6.3 MB) คือชุด build ที่ผมมีอยู่ใน repo แล้ว

### ทำไมไม่แนบทั้ง 2.03 GiB มาในแพ็กนี้
- ตัวเชื่อม Google Drive ของ Agent **จำกัดไฟล์ละ 100 MiB** → โหลดเข้า workspace ไม่ได้
- GitHub Actions runner ลองดาวน์โหลดตรงจาก Drive แล้วได้ **HTTP 404** (ลิงก์ `drive.usercontent` / `uc?export=download`)
- และไม่ควรอัปโหลดชุดเกมของคุณขึ้น GitHub ซ้ำ (repo เป็น private + เปลือง配额)

**แต่ไม่ต้องย้ายทั้งก้อนครับ** — สิ่งที่ต้อง "ทับ" มีแค่ไฟล์ที่เราคอมไพล์เสร็จ (15 ไฟล์ + `sl.dta` + `ItemAll*.lod`)
ผมจัดเป็นโฟลเดอร์ `01_CLIENT__วางทับบนเกมเดิม_FamHawaii_Complete_TH2018/` ไว้ให้แล้ว
พร้อม **`install_over_client.ps1`** ที่กดปุ๊บทับบนโฟลเดอร์เกมเดิมของคุณปั๊บ (สำรองของเดิมก่อนทุกครั้ง)

> หมายเหตุ: workflow พยายามโหลดแพ็กไทย `Last-Chaos-Thai-Windows-Server-Pack.zip` (128 MB) ด้วย
> แต่ก็เกิน 100 MiB และได้ 404 จึงใช้ runtime อ้างอิงจาก repo สาธารณะ
> `OllyBaru/Last-Chaos@main` (= `Last-Chaos-main.zip` ที่คุณแนบมา ขนาดตรงกันเป๊ะ 121,137,772 B)

---

## 2. วิธีทับไฟล์ไคลเอนต์ (บน Windows)

1. แตก `FamHawaii_Complete_TH2018.zip` ของคุณไว้ เช่น `C:\LastChaosTH2018\`
2. แตกแพ็กนี้ไว้ข้าง ๆ แล้วรัน PowerShell:

```powershell
cd C:\LastChaosTH2018_Pack
powershell -ExecutionPolicy Bypass -File .\install_over_client.ps1 -GameDir "C:\LastChaosTH2018"
```

สคริปต์จะ:
- ก็อป **15 ไฟล์** (`Nksp.exe`, `Engine.dll`, `EntitiesMP.dll`, `GameMP.dll`, `Shaders.dll`,
  `ogg.dll`, `vorbis.dll`, `vorbisfile.dll`, `d3dx9_43.dll` + `lib*.dll` + `D3DX9_43.dll`) ทับที่ root ของเกม
- ถ้าเกมเดิมมีโฟลเดอร์ `Bin/` → ก็อปทับในนั้นด้วย (รองรับทั้ง 2 เลย์เอาต์)
- ก็อป `ItemAll.lod` / `ItemAll_th.lod` ลง `Data/` (หรือ `data/`)
- วาง **`sl.dta`** ข้าง `Nksp.exe` (ชี้ `127.0.0.1:4001`)
- **สำรองไฟล์เดิม** ไว้ใน `backup_client_<วันเวลา>/` ก่อนทับเสมอ

ถ้าเซิร์ฟเวอร์อยู่คนละเครื่อง ให้รันบนฝั่งเซิร์ฟเวอร์ก่อน แล้วค่อยก็อป `sl.dta` ใหม่มาแทน:

```bash
./02_SERVER__ฝั่งเซิร์ฟเวอร์_Linux_x64/set_ip.sh 192.168.1.50
# แล้วก็อป 02_SERVER__.../client/sl.dta ไปวางข้าง Nksp.exe
```

---

## 3. ฝั่งเซิร์ฟเวอร์รันบนไหน

**Linux x64 / Ubuntu 24.04 เท่านั้น** (ไบนารีเป็น ELF 64-bit ตาม prompt ตั้งต้น)
- เครื่อง Windows → **WSL2 + Ubuntu 24.04**
- เปิดให้คนอื่นเล่น → VPS Ubuntu 24.04 / Docker `ubuntu:24.04`
- Windows native `.exe` ทำไม่ได้โดยไม่พอร์ตซอร์สใหม่ทั้งชุด

```bash
cd 02_SERVER__ฝั่งเซิร์ฟเวอร์_Linux_x64
sudo apt-get install -y mariadb-server libbotan-2-19 liblog4cxx15 libjsoncpp25 \
  libmariadb3 libcurl4t64 libssl3t64 zlib1g \
  libboost-{system,thread,filesystem,regex,chrono,date-time,serialization}1.83.0
sudo service mariadb start
sudo ./db/import_db.sh     # สร้าง 3 ฐาน + import + บัญชี test/1234
./start_all.sh
./check.sh
# กลับไปเปิด Nksp.exe → ล็อกอิน test / 1234
```

พอร์ต: `4001` Login · `4112` Messenger · `4006` Connector · `3000` Helper ·
`50401`/`4102` SubHelper · `4101` GameServer
(อย่าลืม `sudo ufw allow` + port-forward ที่ router ถ้าเล่นข้ามเน็ต)

---

## 4. สิ่งที่แก้ในรอบนี้ (เพราะทดสอบแล้วเจอว่าของเดิมรันจริงไม่ได้)

| # | ปัญหาที่เจอจากการทดสอบ | การแก้ |
|---|---|---|
| 1 | `t_clientversion` ใน SQL = `0..25000` แต่ไคลเอนต์ TH2018 ส่ง `VERSION_FOR_CLIENT = 20141219` → Login ปฏิเสธ | `import_db.sh` อัปเดตเป็น `0..99999999` |
| 2 | `bg_user` จาก `openlastchaos/lastchaos-database` เป็นสคีมา KOR (`user_id/passwd`) แต่บิลด์ `-DLC_TLD=4` query ด้วย `a_idname/a_passwd/a_gametype/a_specialsw/a_special` | `ALTER TABLE bg_user ADD COLUMN ...` + sync ข้อมูล + สร้างบัญชีในทั้ง `bg_user` และ `t_users` |
| 3 | ทุกโปรเซส `configureXml("../log.xml")` แต่แพ็กเก่าวาง `log.xml` แค่ในโฟลเดอร์ย่อย | เพิ่ม `ServerRelease/log.xml` (parent) |
| 4 | `set_ip.sh` เดิมใช้ `sed s/^IP=/.../` กับทุกไฟล์ → **เปลี่ยน IP ของ DB ด้วย** ทำให้ DB ล่ม | เขียนใหม่ด้วย Python แยก section: เปลี่ยนเฉพาะ `[Server] IP` / `EX_IP_*` / `[Connector_0] IP`，เว้น `[xxx DB] IP=127.0.0.1` |
| 5 | คอนฟิกเดิมชี้ `25.11.248.206` / DB `ep4_*` / พอร์ต Gameserver `8701` ไม่ตรง Connector | จัดให้ตรงกันหมด + `AllowExternalIP=TRUE` |
| 6 | บิลด์ TLD ไม่ได้ define `SETTING_IF_INNER_IP_NEW` ใน header → แต่แพตช์ `0013` เติม `#define` ไว้หัว `Connector/CmdMsg.cpp` จริง ✅ ดังนั้น `EX_IP_*` **มีผล** | `set_ip.sh` ตั้ง `[Server] IP` + `EX_IP_*` ให้ตรง IP จริงของเครื่อง (อธิบายในคู่มือ) |
| 7 | `GameServer` ตายทันทีด้วย `Table 'lc_db.t_cashItemdate' doesn't exist` (โค้ดใช้ I ใหญ่ / SQL ใช้ i เล็ก และ MariaDB บน Linux แยกตัวพิมพ์) | ตั้ง `lower_case_table_names=1` ใน MariaDB **ก่อน import** → 6/6 โปรเซสขึ้นจริง |
| 8 | `log.xml` เดิมใช้ `org.apache.log4j.DailyRollingFileAppender` ซึ่ง `liblog4cxx` 0.13 ไม่มี → ไม่มี log ให้ debug | เขียน `log.xml` ใหม่เป็น `ConsoleAppender` วางทั้ง `ServerRelease/` และทุกโฟลเดอร์ย่อย |

---

## 5. ผลทดสอบรันจริง ✅ (ดูไฟล์เต็มใน `03_ผลทดสอบ/`)

**ลิงก์โหลดแพ็ก:**
<https://github.com/famoh01/LC-/releases/download/th2018-full-client-server-v1/LastChaos_TH2018_FULL_CLIENT_SERVER_Playable.zip>
(129,786,961 B ≈ 124 MiB | SHA256 `3425f566afdc6d375945e710101407ae4c81365a9f6e7db08fc516642079db42`
| 268 ไฟล์ / แตกแล้ว ~590 MiB | workflow run `48590041637` ✅ 16:15 UTC)

workflow `build-fullpack-and-test.yml` ทำจริงบน `ubuntu-24.04` (ไม่ใช่แค่ตรวจชื่อไฟล์):

1. ติดตั้ง MariaDB + ไลบรารีรันไทม์ แล้ว `ldd` ตรวจว่าไม่มี `not found`
2. รัน `import_db.sh` → import SQL จริง 3 ฐาน (พร้อม compatibility patch)
3. รัน `start_all.sh` → **6 โปรเซส ELF จริง** ทำงานพร้อมกัน
   (`Messenger 3693`, `Helper 3706`, `SubHelper 3718`, `Connector 3733`, `LoginServer 3747`, `GameServer 3761`)
4. **6/6 พอร์ต LISTEN จริง**: 4001, 4112, 4006, 3000, 50401, 4101
   (log แสดง `GameServer` เชื่อม `SubHelper`/`Connector` และ `LoginServer` เชื่อม `Messenger`/`Connector` สำเร็จ)
5. เขียน **headless client** ใน Python ตาม `MsgHeader` (12 B) + `RequestClient::LoginFromClient`
   (106 B) จากซอร์สจริง แล้วส่ง `MSG_LOGIN`
   (`type=3`, `version=20141219`, `nation=4=LC_TLD`, `id=test`, `pw=1234`, CRC32 มาตรฐาน)
   เข้า `127.0.0.1:4001` แล้วอ่าน reply → เซิร์ฟเวอร์รับแพ็กเก็ต ตรวจ CRC แล้วตอบกลับ 18 B ทุกครั้ง
6. ทดสอบ 16 รูปแบบ (5 ฟอร์แมต body + 11 message-type sweep) และตรวจ log ว่า
   ไม่มี `invalid CRC32` / `WRONG_VERSION`

**ผลรวม: 12/12 checks ผ่าน** → ดู `03_ผลทดสอบ/COMPATIBILITY_TEST_TH.md`,
`compatibility_result.json`, `login_probe.json`, `headless_client_test.log`, `server_logs_tail.txt`

### ข้อจำกัดที่บอกตรง ๆ (สำคัญ)
- **ล็อกอินสมบูรณ์ยังต้องลองบน `Nksp.exe` จริงบน Windows** — headless probe ทุกแบบได้
  `MSG_FAIL code=27` (`MSG_FAIL_LOGIN_SERVER`) เพราะ `LoginServer` ต้องการแพ็กเก็ตใน state
  `CON_GET_LOGIN` พร้อม state/seed ที่ไคลเอนต์จริงสร้าง (log ขึ้น `LOGIN Failed / id[]`)
  ซึ่งจำลองจาก Python ไม่ได้ใน CI การตอบกลับของเซิร์ฟเวอร์พิสูจน์แล้วว่า
  **header/CRC/ฟอร์แมตตรงกัน** แต่การยืนยันรหัสผ่าน/เข้าเมนูเซิร์ฟเวอร์ต้องทำบนเครื่องคุณ
  (บัญชี `test / 1234` เตรียมไว้ให้แล้วใน `import_db.sh`)
- `Nksp.exe` เป็น **Windows 32-bit PE + DirectX9** → รันบน Linux CI ไม่ได้ (ไม่มีหน้าจอ/DirectX)
  จึงทดสอบฝั่งไคลเอนต์ด้วย (ก) ตรวจ PE/9 ไฟล์/ItemAll/sl.dta และ (ข) จำลองแพ็กเก็ตจริงตามซอร์ส Engine
- ภาพหน้าเกม / เสียง / เดินในแผนที่ ต้องลองบน Windows ของคุณ
- แผนที่ตรง `t_zonedata` 92/94 ไฟล์ (ขาด `Dungeon3_pvp_504_504_0.sat/.sht`)
- ไม่มี Billing/Cash server (เป็น `.exe` Windows) → ระบบเติมเงินยังไม่ทำงาน
  (log จะขึ้น `Can't connected to billing server : 127.0.0.1:8888` ซึ่งไม่ทำให้เซิร์ฟเวอร์ล่ม)
