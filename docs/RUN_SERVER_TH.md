# ฝั่งเซิร์ฟเวอร์: ทำไมมีแค่ 6 ไฟล์ / ทำไมรันบน Windows ไม่ได้

**อัปเดต:** 2026-12-10 UTC | repo `famoh01/LC-` | branch `arena/0842e8b5-lc`
อ่านคู่กับ [`docs/REPORT_TH.md`](REPORT_TH.md)

---

## สรุปก่อนเลย (ตอบ 2 คำถาม)

**1) "ไฟล์น้อยไปไหม?" → ไม่น้อยสำหรับ *artifact ที่คอมไพล์* ครับ**
prompt ตั้งต้น (`google_drive/01_PROMPT_ArenaAI.txt` บรรทัด 13) ระบุตรง ๆ ว่า
artifact `server-bin-linux-x64` ต้องมี `LoginServer Messenger Connector Helper SubHelper GameServer`
= **6 ไบนารีพอดี** ที่ส่งมอบจึงตรงตามสโคปทุกประการ

แต่ **6 ไฟล์นี้ไม่ใช่ "เซิร์ฟเวอร์พร้อมรัน"** — มันคือโปรแกรม (executable) ล้วน ๆ
เวลาจะรันจริงต้องมีไฟล์ประกอบอีกชุด ซึ่ง**ไม่ได้มาจากการคอมไพล์** จึงไม่เคยอยู่ใน artifact:
ไฟล์คอนฟิก, ฐานข้อมูล, `log.xml` + โฟลเดอร์ `LogFiles/`, ข้อมูลแผนที่/เกม,
และไลบรารีระบบของ Linux (ดู checklist ด้านล่าง)

**2) "ทำไมรันด้วย Windows ไม่ได้ / หรือระบบเป็นแบบนี้อยู่แล้ว?" → เป็นแบบนี้ตั้งแต่ต้นครับ**
prompt บรรทัด 4 เขียนว่า *"ฝั่งลูกค้าเป็น Windows 32-bit ภาษาไทย (G_THAI)
**ฝั่งเซิร์ฟเวอร์เป็น Linux** แล้วส่งลิงก์ artifacts ให้ผมดาวน์โหลด"*
นี่คือสถาปัตยกรรมมาตรฐานของเกมแนวนี้: **ไคลเอนต์ Windows (PE .exe) / เซิร์ฟเวอร์ Linux (ELF)**
และเป็นเหตุผลที่งานที่ 1 ใช้ runner `ubuntu-24.04` + `g++` ตั้งแต่เริ่ม

---

## 1. ทำไม 6 ไฟล์ถึง "ดูน้อย" — ของที่ขาดคืออะไร

| ต้องมี | ได้มาจากไหน | มีในแพ็กไหม |
|---|---|---|
| 6 ไบนารี (LoginServer, Messenger, Connector, Helper, SubHelper, GameServer) | คอมไพล์จากซอร์ส | ✅ อยู่ใน `02_SERVER__ฝั่งเซิร์ฟเวอร์_Linux_x64` |
| `build_manifest.json` (ขนาด + sha256 ทุกตัว) | สร้างตอน build | ✅ |
| **ไฟล์คอนฟิก** ที่ `CConfigFile::Load(filename, ...)` อ่าน (DB host/user/pass, พอร์ต, IP, ค่าประเทศ ฯลฯ) | **ชุด deploy เดิมของเจ้าของงาน** (private server kit) | ❌ ไม่มีใน repo นี้ |
| **ฐานข้อมูล** `server_sql/01_data.sql.xz` (6.0 MB) | มีใน repo | ✅ เพิ่มในโฟลเดอร์ `04_...` ของแพ็ก |
| `log.xml` (ตั้งค่า log4cxx) + โฟลเดอร์ `LogFiles/` | มากับซอร์สอัปสตรีม | ✅ `log.xml.example` ในโฟลเดอร์ `04_...` |
| **ข้อมูลแผนที่ / ไฟล์ข้อมูลเกม** ที่ GameServer โหลด (มีโค้ด map loader ใน `MapAttr.cpp`) | ชุดเซิร์ฟเวอร์/ไคลเอนต์เดิม | ❌ |
| ไลบรารีระบบ: Boost, log4cxx, Botan-2, MariaDB client, jsoncpp, libcurl, OpenSSL, zlib, APR | ติดตั้งบนเครื่อง Linux (apt) | ❌ (ไม่ใช่ไฟล์ที่ควรยัดใน zip) |
| สคริปต์เริ่มระบบ + ลำดับรัน 6 โปรเซส + ตั้งค่า MariaDB | ชุด deploy เดิม / ต้องเขียนเอง | ❌ |

> ตรวจแล้วจากซอร์สอัปสตรีม `openlastchaos/lastchaos-source-server@november-2018`
> (956 ไฟล์): **มีไฟล์ `.conf` / `.ini` ตัวอย่าง = 0 ไฟล์** มีแค่ `log.xml`
> แสดงว่าคอนฟิกจริงไม่เคยถูกเก็บใน repo ซอร์ส แต่มาพร้อมชุดติดตั้งของผู้ดูแลระบบเดิม
> ผมจึงไม่สามารถ "สร้าง" ไฟล์คอนฟิกที่ถูกต้องให้ได้ (ต้องใช้ของเดิมของคุณ)

---

## 2. ทำไมเป็น Linux (หลักฐานจากโค้ดจริง)

| หลักฐาน | รายละเอียด |
|---|---|
| เป้าหมายตั้งต้น | prompt บรรทัด 4 ระบุเซิร์ฟเวอร์เป็น Linux; บรรทัด 13 ชื่อ artifact `...-linux-x64` |
| วิธี build | workflow `build-server.yml`: `runs-on: ubuntu-24.04`, `g++ -std=gnu++11 -O1 -g0 -pthread -DLC_TLD=4` |
| ไลบรารี | `pkg-config botan-2 liblog4cxx jsoncpp mariadb libcurl openssl` + `-lboost_thread -lboost_system -lboost_chrono -lboost_filesystem -lboost_regex -lboost_serialization -ldl -lz -lrt` |
| โค้ดเป็น POSIX | `#include <pthread.h>`, `<unistd.h>`, `<sys/socket.h>`, `<arpa/inet.h>`, `<netinet/in.h>`, `<dlfcn.h>`; `Makefile` / `makefile.inc` ใช้ `ccache g++` |
| สคริปต์ deploy เดิม | `docs/shell/*.sh` เป็น `#!/bin/bash` + `scp ... root@10.1.90.x:/home/.../new` |
| ผลลัพธ์ | `file` ยืนยัน **ELF 64-bit LSB PIE, x86-64, dynamically linked, not stripped** ทั้ง 6 ตัว |

**Windows รัน ELF ไม่ได้โดยตรง** (Windows ใช้ฟอร์แมต PE `.exe`/`.dll`)
นี่ไม่ใช่ bug และไม่ใช่ build ตก — คนละฟอร์แมตไบนารีกัน
เทียบได้กับ: ฝั่งลูกค้าเป็น PE Win32 (`Nksp.exe` ฯลฯ) ฝั่งเซิร์ฟเวอร์เป็น ELF Linux x64

**มีร่องรอย Windows อยู่จริงไหม?** มีครับ — ในซอร์สอัปสตรีมมี `Server.sln` (VS2010)
กับ `.vcxproj`/`.dsp` ของทั้ง 6 โปรเจกต์ และ `config-win.h` แต่:
- แพตช์ `0001..0014` ทั้งหมดเขียนสำหรับ g++ / Boost.Asio / Botan-2 / log4cxx / MariaDB บน Linux
- workflow ไม่มี MSVC / Winsock / vcpkg และไม่เคยทดสอบ path นั้น
- การจะได้ `GameServer.exe` จริง ๆ = **งานพอร์ตแยกต่างหาก** (Winsock ↔ socket, IOCP/epoll,
  pthread → Win32 thread, `dlfcn` → `LoadLibrary`, ทำแพตช์ 14 ตัวใหม่, หาไลบรารี Windows, ทดสอบ)
  ไม่ใช่แค่เปลี่ยน runner หรือเปลี่ยนนามสกุลไฟล์

---

## 3. แล้วจะรันบนเครื่อง Windows ได้ยังไง (แนะนำ WSL2)

ใช้ **WSL2 (Ubuntu 24.04)** แล้วรันไบนารีชุดนี้ได้เลย โดยไม่ต้องพอร์ต ไม่ต้อง build ใหม่

```powershell
# PowerShell (Administrator) บน Windows
wsl --install -d Ubuntu-24.04
wsl --set-default-version 2
```

ใน Ubuntu (WSL2):

```bash
# 1) ติดตั้งไลบรารี runtime ให้ตรงกับตอน build
sudo apt-get update -qq
sudo apt-get install -y -qq --no-install-recommends \
  libbotan-2-dev liblog4cxx-dev libjsoncpp-dev libmariadb-dev \
  libcurl4-openssl-dev libssl-dev zlib1g-dev \
  libboost-system-dev libboost-thread-dev libboost-filesystem-dev \
  libboost-regex-dev libboost-chrono-dev libboost-date-time-dev \
  libboost-serialization-dev

# 2) แตกแพ็ก แล้วเข้าโฟลเดอร์เซิร์ฟเวอร์
cd "/mnt/c/Users/<คุณ>/Downloads"
unzip LastChaos_TH2018_Bundle_CLIENT_SERVER.zip
cd "LastChaos_TH2018/02_SERVER__ฝั่งเซิร์ฟเวอร์_Linux_x64"

# 3) สำคัญ: zip อาจไม่เก็บ execute bit -> ต้อง chmod
chmod +x LoginServer Messenger Connector Helper SubHelper GameServer

# 4) ตรวจก่อนรัน
file   GameServer                 # ต้องเป็น ELF 64-bit LSB pie executable, x86-64
ldd    GameServer                 # ต้องไม่มี "not found"
sha256sum LoginServer Messenger Connector Helper SubHelper GameServer
#        ^ เทียบกับ build_manifest.json ที่มากับแพ็ก

# 5) เตรียม DB (อีกเทอร์มินอล / ตามชุด deploy เดิมของคุณ)
sudo apt-get install -y mariadb-server
xz -dk ../04_SERVER_RUNTIME__คอนฟิกและฐานข้อมูล/01_data.sql.xz
# mariadb -u root -p < 01_data.sql   (ปรับชื่อฐานข้อมูลตามคอนฟิกเดิม)

# 6) วาง log.xml ไว้ตำแหน่งที่โปรแกรมอ่าน + สร้างโฟลเดอร์ LogFiles
cp ../04_SERVER_RUNTIME__คอนฟิกและฐานข้อมูล/log.xml.example log.xml
mkdir -p ../LogFiles

# 7) วางไฟล์คอนฟิกเดิมของคุณ แล้วเริ่มทีละโปรเซสตามลำดับของชุดเดิม
./LoginServer    # ตามด้วย Messenger, Connector, Helper, SubHelper, GameServer
```

> ⚠️ ขั้นที่ 7 ต้องใช้ **ไฟล์คอนฟิก + ข้อมูลแผนที่จากชุดเซิร์ฟเวอร์เดิมของคุณ**
> ผมไม่มีไฟล์เหล่านั้น (ไม่ได้อยู่ใน repo และไม่ได้อยู่ในซอร์สอัปสตรีม)
> คู่มือนี้จึงพาไปถึงจุด "ไฟล์พร้อมรัน + ไลบรารีครบ" แต่ยังต้องอาศัยคอนฟิกเดิมเพื่อให้ระบบขึ้นจริง

**ทางเลือกอื่น**
- **Docker**: `docker run -it --rm -v "$PWD:/srv" ubuntu:24.04 bash` แล้วทำขั้น 1–7 ใน container
- **VM / VPS Linux (Ubuntu 24.04)**: วิธีมาตรฐานที่สุดสำหรับเปิดเซิร์ฟเวอร์เกม จัดการพอร์ต/ไฟร์วอลล์ได้ง่ายกว่า WSL2
- ** native Windows `.exe`**: ต้องพอร์ตซอร์ส (ดูข้อ 2) — เป็นโปรเจกต์ใหญ่แยกจาก 3 งานนี้

---

## 4. ตรวจว่าไฟล์ไม่เสีย / ไม่ถูกตัด

```bash
cd "02_SERVER__ฝั่งเซิร์ฟเวอร์_Linux_x64"
for b in LoginServer Messenger Connector Helper SubHelper GameServer; do
  test -s "$b" || echo "ขาด/ว่าง: $b"
  file "$b" | grep -q "ELF 64-bit" || echo "ไม่ใช่ ELF: $b"
done
# เทียบ sha256 กับ build_manifest.json (ค่าจริงจาก build log run 48522205387)
sha256sum GameServer    # 124017629060b63897ddadf863ee8a1b8287ad2df94a543189377a62a3bfce6d
```

ขนาดจริง (แตกแล้ว) รวม **11,605,824 B / 11.1 MiB**; `GameServer` ตัวเดียว 6,618,640 B
คอมไพล์จาก 279 translation units ใน 784 วินาที และยัง `not stripped`
จึงไม่ใช่ไฟล์เปล่าหรือ stub แน่นอน

---

## 5. ถ้าอยากได้มากกว่านี้ บอกได้เลย

- **A (ทำได้เร็ว)**: รวม `01_data.sql.xz` + `log.xml.example` + คู่มือนี้ลงแพ็ก → ทำไว้แล้วในโฟลเดอร์ `04_...`
- **B (ต้องได้ไฟล์จากคุณ)**: ถ้าคุณอัปโหลดชุดคอนฟิก/แผนที่/สคริปต์เดิมขึ้นมา ผมจัดโครงสร้างโฟลเดอร์ +
  เขียนสคริปต์ start/stop ให้ครบได้
- **C (งานใหญ่แยก)**: พอร์ตเป็น Windows native `.exe` — ต้องทำแพตช์ใหม่ + toolchain MSVC + ทดสอบ
  ผมจะไม่แอบเปลี่ยนสถาปัตยกรรมที่ prompt กำหนดไว้โดยไม่บอกก่อนครับ
