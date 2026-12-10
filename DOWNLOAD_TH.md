# ⬇️ ลิงก์เดียว — แพ็กสมบูรณ์ ฝั่งลูกค้า + ฝั่งเซิร์ฟเวอร์

**โหลดที่นี่ลิงก์เดียว** (กดที่ชื่อไฟล์ในหน้า Release ก็ได้):

## 🔗 https://github.com/famoh01/LC-/releases/tag/th2018-full-client-server-v1

ไฟล์ที่กดโหลด: **`LastChaos_TH2018_FULL_CLIENT_SERVER_Playable.zip`**
(ลิงก์ตรง สำหรับเบราว์เซอร์ที่ล็อกอิน GitHub แล้ว:
<https://github.com/famoh01/LC-/releases/download/th2018-full-client-server-v1/LastChaos_TH2018_FULL_CLIENT_SERVER_Playable.zip>)

| รายการ | ค่า |
|---|---|
| ประเภท | **ZIP ไฟล์เดียว** รวมทั้ง 2 ฝั่ง (แตกแล้วแยกโฟลเดอร์ได้เลย) |
| ขนาด | **129,786,961 B (≈124 MiB)** |
| จำนวน | 268 ไฟล์ / ~590 MiB หลังแตก |
| SHA256 | `3425f566afdc6d375945e710101407ae4c81365a9f6e7db08fc516642079db42` |
| ตรวจความสมบูรณ์ | โหลด **`...zip.sha256`** ที่อยู่ข้าง ๆ แล้ว `sha256sum -c` (ค่า SHA ถูกเขียนทับอัตโนมัติทุกครั้งที่ workflow รัน จึงให้เช็กจากไฟล์นี้เสมอ) |
| สร้างโดย | `build-fullpack-and-test.yml` run **48590041637** ✅ ทดสอบรันจริง **12/12 checks** ก่อนปล่อย (16:15 UTC) |
| repo | **private** → ต้องล็อกอินบัญชีเจ้าของก่อนกดโหลด (ถ้าโปรแกรมโหลดเช่น IDM ได้ 404 ให้กดจากหน้า Release แทน) |

---

## แตกแล้วจะได้อะไร (แยกตามโฟลเดอร์ได้เลย)

```
LastChaos_TH2018_FULL/
│
├── 0_อ่านก่อน_ผลทดสอบ_TH.md          ← ผลทดสอบรันจริง + ข้อจำกัด
├── คู่มือ_วางทับและรัน_TH.md         ← คู่มือฉบับเต็มภาษาไทย
├── client_origin.txt                  ← บอกที่มาไคลเอนต์ฉบับเต็ม
├── install_over_client.ps1            ← 【กดอันนี้】ทับไฟล์ลงเกมเดิม
│
├── 01_CLIENT__วางทับบนเกมเดิม_FamHawaii_Complete_TH2018/   ★ ฝั่งลูกค้า (Windows)
│   ├── Nksp.exe  Engine.dll  EntitiesMP.dll  GameMP.dll  Shaders.dll
│   ├── ogg.dll  vorbis.dll  vorbisfile.dll  d3dx9_43.dll
│   ├── libogg.dll  libvorbis.dll  libvorbisfile.dll
│   ├── D3DX9_43.dll  D3DCompiler_43.dll  d3dx10_43.dll  d3dx11_43.dll   (15 ไฟล์)
│   ├── sl.dta                      ← วางข้าง Nksp.exe (ชี้ 127.0.0.1:4001)
│   ├── ItemAll.lod  ItemAll_th.lod
│   ├── Bin/                        ← ชุดเดียวกัน เผื่อเกมเดิมเก็บ DLL ใน Bin/
│   └── Data/
│       ├── ItemAll.lod  ItemAll_th.lod    ← วางใน Data/ (หรือ data/) ของเกม
│       └── abi_check.txt / verify_itemall_log.txt / build_itemall_log.txt
│
├── 02_SERVER__ฝั่งเซิร์ฟเวอร์_Linux_x64/                    ★ ฝั่งเซิร์ฟเวอร์ (Linux)
│   ├── build_manifest.json          ← ขนาด + SHA ของไบนารีทั้ง 6
│   ├── start_all.sh / stop_all.sh / check.sh / set_ip.sh
│   ├── client/                     ← sl.dta + make_sl_dta.py
│   ├── db/                         ← SQL 3 ฐาน + import_db.sh
│   ├── docs/วิธีรันเซิร์ฟเวอร์_TH.md
│   └── ServerRelease/
│       ├── log.xml                  ← ConsoleAppender (parent ตามที่โค้ดอ่าน ../log.xml)
│       ├── Login/        LoginServer   + newStobm.bin + log.xml + LogFiles/
│       ├── Messenger/    Messenger     + newStobm.bin + log.xml + LogFiles/
│       ├── Connector/    Connector     + newStobm.bin + log.xml + LogFiles/
│       ├── Helper/       Helper        + newStobm.bin + log.xml + LogFiles/
│       ├── SubHelper/    SubHelper     + newStobm.bin + log.xml + LogFiles/
│       └── Gameserver/   GameServer    + newStobm.bin + log.xml + LogFiles/
│           └── data/  151 ไฟล์ (.sat/.sht แผนที่, socket_config.json, event.ini, ...)
│
└── 03_ผลทดสอบ/
    ├── COMPATIBILITY_TEST_TH.md / compatibility_result.json
    ├── login_probe.json / headless_client_test.log
    └── start_all.log / check.log / server_logs_tail.txt
```

---

## วิธีแยกใช้งาน (สั้นสุด)

**ฝั่งลูกค้า — บน Windows**
```powershell
# แตกเกมต้นฉบับ FamHawaii_Complete_TH2018.zip (2.03 GiB ใน Drive ของคุณ) ไว้ก่อน
# แล้วแตกแพ็กนี้ข้าง ๆ แล้วรัน:
powershell -ExecutionPolicy Bypass -File .\install_over_client.ps1 -GameDir "C:\LastChaosTH2018"
```
สคริปต์ทับไฟล์ที่คอมไพล์ใหม่ + `sl.dta` + `ItemAll*.lod` ลงตำแหน่งที่ถูกต้อง
และ **สำรองของเดิม** ไว้ `backup_client_<วันเวลา>/` ก่อนเสมอ

> ⚠️ ในแพ็ก **ไม่ได้รวมข้อมูลเกมทั้งก้อน 2.03 GiB** (แผนที่/พื้นผิว/เสียงของไคลเอนต์)
> เพราะตัวเชื่อม Drive จำกัด 100 MiB — สิ่งที่ต้องทับคือไฟล์ที่เราคอมไพล์ใหม่เท่านั้น
> ซึ่งมีครบใน `01_CLIENT__.../` แล้ว

**ฝั่งเซิร์ฟเวอร์ — บน Linux x64 / Ubuntu 24.04 (บน Windows ใช้ WSL2)**
```bash
sudo service mariadb start
sudo ./02_SERVER__ฝั่งเซิร์ฟเวอร์_Linux_x64/db/import_db.sh
./02_SERVER__ฝั่งเซิร์ฟเวอร์_Linux_x64/start_all.sh
./02_SERVER__ฝั่งเซิร์ฟเวอร์_Linux_x64/check.sh
# แล้วกลับไปเปิด Nksp.exe → ล็อกอิน test / 1234
```

---

## สถานะที่ตรวจแล้วก่อนส่ง

- ✅ 6/6 โปรเซส ELF รันจริง + 6/6 พอร์ต (4001/4112/4006/3000/50401/4101)
- ✅ ไคลเอนต์ 9/9 ไฟล์ PE x86, `ItemAll*.lod`, ถอดรหัส `sl.dta` ได้
- ✅ import SQL จริง 3 ฐาน, headless client ยิง `MSG_LOGIN` แล้วเซิร์ฟเวอร์ตอบกลับ (CRC ถูกต้อง)
- ⚠️ ล็อกอินเข้าหน้าเกมสมบูรณ์ต้องลองบน `Nksp.exe`/Windows (CI ไม่มี DirectX)
- ⚠️ ฝั่งเซิร์ฟเวอร์เป็น ELF → รันบน Windows native ไม่ได้
