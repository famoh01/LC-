# 0_อ่านก่อน — แพ็กเดียว ไคลเอนต์ + เซิร์ฟเวอร์ (ทดสอบรันจริงแล้ว)

**อัปเดต:** 2026-12-10 UTC | repo `famoh01/LC-` | branch `arena/0842e8b5-lc`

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
| 6 | บิลด์ TLD **ไม่ได้ define** `SETTING_IF_INNER_IP_NEW` → `EX_IP_*` ใน Connector ไม่มีผล, IP ที่โฆษณามาจาก `[Server] IP` ของ GameServer | `set_ip.sh` ตั้ง `[Server] IP` ให้ตรง IP จริงของเครื่อง (อธิบายในคู่มือ) |

---

## 5. ผลทดสอบรันจริง (ดูไฟล์เต็มใน `03_ผลทดสอบ/`)

 workflow `build-fullpack-and-test.yml` ทำจริงบน `ubuntu-24.04`:

1. ติดตั้ง MariaDB + ไลบรารีรันไทม์ แล้ว `ldd` ตรวจว่าไม่มี `not found`
2. รัน `import_db.sh` → import SQL จริง 3 ฐาน
3. รัน `start_all.sh` → 6 โปรเซส ELF จริง + รอพอร์ตด้วย `nc -z`
4. เขียน **headless client** ใน Python ตาม `MsgHeader` + `RequestClient::LoginFromClient`
   จากซอร์สจริง แล้วส่งแพ็กเก็ต `MSG_LOGIN`
   (`type=3`, `version=20141219`, `nation=4=LC_TLD`, `id=test`, `pw=1234`, CRC32 มาตรฐาน)
   เข้า `127.0.0.1:4001` แล้วอ่าน reply
5. ตรวจ log ว่าต้องไม่มี `invalid CRC32` / `WRONG_VERSION`

ผลอยู่ที่ `03_ผลทดสอบ/COMPATIBILITY_TEST_TH.md`, `compatibility_result.json`,
`headless_client_test.log`, `server_logs_tail.txt`

### ข้อจำกัดที่บอกตรง ๆ
- `Nksp.exe` เป็น **Windows 32-bit PE + DirectX9** → รันบน Linux CI ไม่ได้ (ไม่มีหน้าจอ/DirectX)
  จึงทดสอบฝั่งไคลเอนต์ด้วยการตรวจ PE/9 ไฟล์/ItemAll/sl.dta **และ** จำลองแพ็กเก็ตจริงตามซอร์ส Engine
  (นี่คือระดับสูงสุดที่ทำได้ในสภาพแวดล้อมของผม)
- ภาพหน้าเกม / เสียง / เดินในแผนที่ ต้องลองบน Windows ของคุณ
- แผนที่ตรง `t_zonedata` 92/94 ไฟล์ (ขาด `Dungeon3_pvp_504_504_0.sat/.sht`)
- ไม่มี Billing/Cash server (เป็น `.exe` Windows) → เล่นปกติ/ล็อกอิน/สร้างตัวได้ แต่ระบบเติมเงินยังไม่ทำงาน
