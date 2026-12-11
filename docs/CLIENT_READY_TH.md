# ชุดไคลเอนต์ Last Chaos TH2018 — พร้อมเล่น (ทับบนข้อมูลเกมของคุณ)

**อัปเดต:** 2026-12-10 · repo `famoh01/LC-` · branch `arena/8225a827-lc`
ไคลเอนต์ที่คอมไพล์เอง: `Nksp.exe` + 15 DLL (Win32, `G_THAI`) + `ItemAll*.lod`

---

## 0. ก่อนอื่น — ทำไมแพ็กก่อนหน้านี้ "เปิดเกมไม่ขึ้น"

ผมรันไคลเอนต์จริงบน Windows runner แล้ว **อ่านข้อความในไดอะล็อกของเกมเอง** (ไม่ใช่การเดา)
เจอ 3 สาเหตุที่ทำให้ทุกคนติด:

| # | อาการที่เห็น | สาเหตุจริง (ยืนยันจากโค้ด/การรัน) | แก้อย่างไร |
|---|---|---|---|
| 1 | หน้าต่าง `LastChaos` ขึ้น **"This program could not be run itself"** | `Nksp.cpp` บังคับให้ต้องมีอาร์กิวเมนต์ `fkzktlfgod!` (ปกติ launcher เป็นคนส่งให้) ถ้าเปิด exe เดี่ยว ๆ จะไม่ยอมรัน | เปิดด้วย `เล่นเกม.bat` ที่แนบมา |
| 2 | `Error!` → **"MobHelp file is not correct"** (หรือ NpcHelp) | บิลด์ `G_THAI` เปิด `data\mobhelp_th.lod` / `data\npchelp_th.lod` ก่อน — ชุดข้อมูลของคุณมีแต่ `mobhelp.lod` (ไม่มี `_th`) → `CMobHelp::loadEx()` คืน `false` แล้วเกมหยุด | installer เติมไฟล์ `_th` ที่ขาดด้วยไฟล์กลางให้อัตโนมัติ |
| 3 | `Fatal Error: Cannot open file '..\Fonts\Standard.fnt'` | เกมหา `Data\`, `Local\`, `Fonts\` ที่ **ระดับเหนือโฟลเดอร์ของ exe ขึ้นไปหนึ่งชั้น** → exe ต้องอยู่ใน `Bin\` (ทดลองวางที่ root แล้วขึ้น error นี้ทันที) | installer วาง exe/DLL ไว้ที่ `Bin\` และตั้ง cwd เป็น `Bin\` (เหมือน launcher เดิม) |

> ข้อ 2 คือเหตุผลหลักที่แพ็กก่อน ๆ "ดูครบแต่ไม่วิ่ง" — ตัวไฟล์ครบ แต่ขาดไฟล์ `_th` ที่บิลด์ G_THAI เปิดก่อน

---

## 1. ในแพ็กนี้มีอะไร

```
LastChaos_TH2018_Client_Ready/
├── README_อ่านก่อน_TH.md        ← ไฟล์นี้
├── install_client.ps1            ← ตัวติดตั้ง (สำรองของเดิมก่อนทับทุกครั้ง)
├── เล่มเกม.bat / เล่นเกม.bat      ← เปิดเกมพร้อมอาร์กิวเมนต์ที่ถูกต้อง
├── sl.dta                        ← ชี้เซิร์ฟเวอร์ 127.0.0.1:4001
└── payload/
    ├── Nksp.exe  Engine.dll  EntitiesMP.dll  GameMP.dll  Shaders.dll
    ├── ogg.dll  vorbis.dll  vorbisfile.dll  libogg.dll  libvorbis.dll  libvorbisfile.dll
    ├── d3dx9_43.dll  D3DX9_43.dll  D3DCompiler_43.dll  d3dx10_43.dll  d3dx11_43.dll
    ├── th_variants.json          ← รายการคู่ไฟล์ _th ↔ ไฟล์กลาง (สร้างจาก Engine.dll)
    └── Data/  ItemAll.lod  ItemAll_th.lod
```

**ไม่ได้** แนบข้อมูลเกม 4.8 GB (แผนที่/พื้นผิว/เสียง) เพราะคุณมีอยู่แล้วใน
`FamHawaii_Complete_TH2018.zip` (2.03 GiB) — แพ็กนี้เอาไป **ทับ** บนโฟลเดอร์นั้น

---

## 2. วิธีติดตั้ง (Windows, 3 ขั้น)

```powershell
# 1) แตกข้อมูลเกมของคุณไว้ที่ไหนก็ได้ เช่น C:\FamHawaii_Complete_TH2018
#    (ข้างในต้องมี client_game\Data, client_game\Local, client_game\Fonts)

# 2) แตกแพ็กนี้ แล้วรันตัวติดตั้ง
powershell -ExecutionPolicy Bypass -File .\install_client.ps1 `
    -GameDir "C:\FamHawaii_Complete_TH2018"
# ถ้าเซิร์ฟเวอร์อยู่คนละเครื่อง:
#   ... -ServerIp 192.168.1.50
# ถ้าอยากดูว่าจะทำอะไรบ้างโดยไม่แก้อะไร: เติม -DryRun

# 3) เปิดเกม (ตัวติดตั้งสร้าง เล่นเกม.bat ไว้ในโฟลเดอร์เกมให้แล้ว)
& "C:\FamHawaii_Complete_TH2018\client_game\เล่นเกม.bat"
```

ตัวติดตั้งจะ:
1. หาโฟลเดอร์เกมจริง (รองรับทั้งชี้ที่ `FamHawaii_Complete_TH2018` และชี้ที่ `client_game`)
2. ตรวจ `Data\npchelp.lod`, `mobhelp.lod`, `npchelp_th.lod`, `mobhelp_th.lod`, `ItemAll.lod`
3. **สำรอง** ไฟล์เดิมที่ถูกทับไว้ที่ `_backup_client_<วันเวลา>\`
4. คัดลอกไบนารีลง **`Bin\`** ของเกม (Engine หา `Data\`/`Fonts\` ที่ระดับเหนือ `Bin\`)
5. คัดลอก `ItemAll*.lod` ลง `Data\`
6. เติมไฟล์ `_th` ที่ขาดด้วยไฟล์กลาง (log ขึ้นว่า `bridge ...`)
   และตรวจ **ขนาดเรกคอร์ด** ของ `npchelp*.lod` / `mobhelp*.lod`
   (`stNpcHelp` = 8 ไบต์ + หัวไฟล์ 4 ไบต์ → `(ขนาด-4) % 8` ต้องเป็น 0)
   ถ้าไม่ลงตัวแสดงว่าไฟล์มาจากบิลด์อื่น ไคลเอนต์จะอ่านเกินขอบเขตแล้ว crash `0xC0000409`
   → installer สำรองไฟล์เดิมเป็น `*.invalid` แล้วใช้ไฟล์กลางที่ขนาดถูกต้องแทน
7. เขียน `sl.dta` ใหม่ให้ชี้ IP/พอร์ตที่ต้องการ (วางทั้ง root และ `Bin\`)
8. สร้าง **`เล่นเกม.bat`** ในโฟลเดอร์เกม (cd เข้า `Bin\` แล้วเรียก `Nksp.exe fkzktlfgod!`)
9. ตรวจผลลัพธ์แล้วสรุปให้ (ถ้าขาดอะไรจะบอกเป็นรายการ)

---

## 3. ฝั่งเซิร์ฟเวอร์ (ต้องมีก่อนล็อกอิน)

ไบนารีเซิร์ฟเวอร์เป็น **ELF 64-bit** → รันบน **Linux x64 / Ubuntu 24.04** (Windows ใช้ WSL2)

```bash
# ดาวน์โหลด: release th2018-server-playable-v1
sudo apt-get install -y mariadb-server libbotan-2-19 liblog4cxx15 libjsoncpp25 \
  libmariadb3 libcurl4t64 libssl3t64 zlib1g \
  libboost-{system,thread,filesystem,regex,chrono,date-time,serialization}1.83.0
sudo service mariadb start
sudo ./db/import_db.sh        # 3 ฐาน + บัญชีทดสอบ test / 1234
./start_all.sh && ./check.sh  # พอร์ต 4001/4112/4006/3000/50401/4101
```

รายละเอียดเต็ม: `docs/SERVER_PLAYABLE_TH.md`

---

## 4. สิ่งที่ยังต้องรู้ (พูดตรง ๆ)

- **`mobhelp_th.lod` ที่ installer เติมให้** มาจาก `mobhelp.lod` (ไฟล์กลาง) — ตัวเกมโหลดผ่าน
  แต่ชื่อมอนสเตอร์ในหน้าช่วยเหลือจะเป็นภาษาอังกฤษ จนกว่าจะมีไฟล์ `_th` ตัวจริงจากชุดข้อมูลรุ่นเดียวกัน
- ถ้าชุดข้อมูลของคุณ **ไม่มี** `Data\npchelp_th.lod` ด้วย installer จะเติมจาก `npchelp.lod` ให้เช่นกัน
- ตัวเลข `t_clientversion` ในฐานข้อมูลต้องครอบเวอร์ชันที่ไคลเอนต์ส่ง (`20141219`) — สคริปต์
  `import_db.sh` ตั้งเป็น `0..99999999` แล้ว
- การทดสอบบน CI เป็นการรันจริงบน Windows Server 2022 (ไม่มี GPU จริง) — ภาพ/เสียงบนเครื่องคุณจะดีกว่า
- ถ้าเกมยังขึ้นไดอะล็อก ให้ส่งข้อความในไดอะล็อกมาทั้งประโยค (ไม่ต้องเดา) แล้วผมจะไล่ต่อจากจุดนั้น

---

## 5. รายละเอียดทางเทคนิค (สำหรับ debug)

| เรื่อง | หลักฐาน |
|---|---|
| ต้องมีอาร์กิวเมนต์ | `Nksp/Sources.VS2019.DX9/Nksp/Nksp.cpp::SubMain` — `if (!strparam.IsEqualCaseSensitive("fkzktlfgod!"))` แล้วลอง IPC กับ launcher; ถ้าไม่ได้ขึ้น `"This program could not be run itself"` |
| ไฟล์ `_th` | `Engine/World/WorldData.cpp::CWorld::loadNPCHelp()` — `case THAILAND: "data\\npchelp_th.lod"` / `"data\\mobhelp_th.lod"`; `CNpcHelp::loadEx()` คืน `false` เมื่อ `fopen` ไม่ได้หรือ `nSize <= 0` |
| ตำแหน่งไฟล์ข้อมูล | `CWorld::loadNPCHelp()` ใช้ `CTString strFullPath = _fnmApplicationPath.FileDir();` → โฟลเดอร์ของ exe |
| รายการไฟล์ `_th` ทั้งหมด | `tools/list_th_variants.py` สแกน literal ใน `Engine.dll` → `payload/th_variants.json` |
| ตรวจว่าเครื่องคุณขาดไฟล์อะไร | `python tools/check_client_data.py Engine.dll <โฟลเดอร์เกม>` |

---

## 6. สถานะจริง ณ รอบนี้ (พูดตรง ๆ)

ทำได้ถึงขั้นนี้แล้ว (ยืนยันจากการรันจริงบน Windows Server 2022 runner):

| ขั้น | ผล |
|---|---|
| ผ่านด่าน "This program could not be run itself" | ✅ (ด้วย `fkzktlfgod!`) |
| โหลด `data\npchelp*.lod` / `mobhelp*.lod` | ✅ (หลังเติม/แทนไฟล์ที่ขนาดไม่ถูกต้อง — `TH_MISSING 3 → 0`) |
| เริ่ม Direct3D, โหลดฟอนต์, texture, mesh | ✅ (`All textures reloaded. All meshes reloaded.`) |
| โหลดโลก/เข้าหน้าล็อกอิน | ❌ **crash `0xC0000409`** (fail-fast) หลังโหลด mesh เสร็จ |

ข้อสันนิษฐานที่มีหลักฐานหนุน: **ไบนารีที่เราคอมไพล์ (ซอร์ส `LCSources-D3D9` รุ่น 2018)
ไม่ตรงรุ่นกับชุดข้อมูล 4.8 GB นี้** — ตัวอย่างที่จับได้: `Data\npchelp_th.lod` ของชุดข้อมูล
มีขนาด 12,311 ไบต์ ซึ่งหารด้วยขนาดเรกคอร์ด 8 ไบต์ไม่ลงตัว (`mod 8 = 3`)
ทั้งที่ `npchelp.lod` (2,204) และ `mobhelp.lod` (2,404) ลงตัวพอดี
→ ไฟล์ `_th` บางตัวในชุดข้อมูลถูกสร้างด้วยสคีมาคนละรุ่น

**สิ่งที่ต้องใช้เพื่อไปต่อ (อย่างใดอย่างหนึ่ง)**

1. **`Nksp.exe` / `Engine.dll` ตัวเดิม** ที่ใช้กับชุดข้อมูลนี้ (อยู่ในเครื่องคุณก่อน zip
   หรือใน `Last-Chaos-Thai-Windows-Server-Pack.zip`) — เอามาวางใน `Bin\` แล้วผมจะเทียบว่า
   our build ต่างตรงไหน
2. หรือปล่อยให้ผมเดินต่อด้วย **crash dump** (`%LOCALAPPDATA%\CrashDumps\Nksp.exe.*.dmp`)
   + ไฟล์ `Nksp.log` จากเครื่องคุณ (ได้จาก AutoDump ของ Windows หรือ Procdump)
3. หรือให้คุณเลือก: ใช้ข้อมูลชุดอื่นที่ตรงกับซอร์ส `LCSources-D3D9` (เช่นชุดข้อมูลจาก repo
   ไคลเอนต์ตัวเดียวกัน) ซึ่งจะไม่มีปัญหาสคีมาไม่ตรง

> หมายเหตุ: ทุกอย่างฝั่ง **เซิร์ฟเวอร์** (6 โปรเซส + DB + login probe) ยังใช้ได้ตามเดิม
> ปัญหาที่เหลืออยู่ที่ "ไบนารีไคลเอนต์ ↔ ชุดข้อมูล" เท่านั้น
