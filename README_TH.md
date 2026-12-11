# FamHawaii — LastChaos TH2018 บน GitHub Actions (3 งานในรอบเดียว)

repo นี้เก็บ **ชุดควบคุมการ build** (แพตช์ + สคริปต์ + workflow + เครื่องมือสร้าง ItemAll.lod)
ไม่ได้เก็บซอร์สทั้งก้อน เพราะซอร์สอัปสตรีมมีขนาดใหญ่ (เซิร์ฟเวอร์ ~55 MB, ไคลเอนต์ ~486 MB)
workflow จะ `git clone` ซอร์สจาก GitHub แล้วใส่แพตช์/แก้ค่าให้เองทุกครั้งที่รัน

| งาน | workflow | artifact |
|---|---|---|
| 1. เซิร์ฟเวอร์ Linux x64 | `.github/workflows/build-server.yml` | `server-bin-linux-x64` |
| 2. ไคลเอนต์ Win32 ภาษาไทย (G_THAI) | `.github/workflows/build-client.yml` | `client-win32-thai` |
| 3. ItemAll.lod (ไอเท็มครบ) | `.github/workflows/build-itemall.yml` | `client-itemAll-lod` |

**สถานะ 2026-12-10:** ทั้ง 3 workflow เขียวแล้ว ✅
(งาน 1 run `48412658723` / `48522205387`, งาน 3 run `48412659192` / `48522205481`,
งาน 2 run **`48527335147`** บน branch `arena/0842e8b5-lc` เขียว 11:07 UTC /
`48517844347` รอบก่อนหน้า)

---

## ⭐ ล่าสุด (10 ธ.ค. 23:4x UTC) — ชุดไคลเอนต์ "พร้อมเล่น"

**[⬇️ LastChaos_TH2018_Client_Ready_v1.zip](https://github.com/famoh01/LC-/releases/download/th2018-client-ready-v1/LastChaos_TH2018_Client_Ready_v1.zip)**
(7.6 MB) · [หน้า Release](https://github.com/famoh01/LC-/releases/tag/th2018-client-ready-v1)

ไคลเอนต์ที่คอมไพล์เอง (15 ไฟล์) + `install_client.ps1` + `เล่นเกม.bat` + `ItemAll*.lod`
เอาไป **ทับบนข้อมูลเกม** ที่มีอยู่แล้ว (`FamHawaii_Complete_TH2018.zip` 2.03 GiB) ไม่ต้องโหลดข้อมูลเกมซ้ำ

แก้ 3 สาเหตุที่ทำให้ก่อนหน้านี้ "เปิดเกมไม่ขึ้น" — ยืนยันจากการรันจริงบน Windows runner:

| อาการ | สาเหตุ | แก้ |
|---|---|---|
| `This program could not be run itself` | `Nksp.exe` ต้องได้อาร์กิวเมนต์ `fkzktlfgod!` (launcher ส่งให้) | เปิดด้วย `เล่นเกม.bat` |
| `MobHelp file is not correct` | บิลด์ `G_THAI` เปิด `data\mobhelp_th.lod` แต่ชุดข้อมูลมีแต่ `mobhelp.lod` | installer เติมไฟล์ `_th` ที่ขาดด้วยไฟล์กลาง (`TH_MISSING 3 → 0`) |
| `Fatal Error: ... '..\Fonts\Standard.fnt'` | เกมหา `Data\`/`Fonts\` เหนือ `Bin\` ขึ้นไปหนึ่งชั้น | ติดตั้ง exe ไว้ใน `Bin\` + cwd = `Bin\` |

คู่มือ: [`docs/CLIENT_READY_TH.md`](docs/CLIENT_READY_TH.md) ·
เครื่องมือใหม่: `tools/list_th_variants.py`, `tools/check_client_data.py`, `tools/client_strings_scan.py`

**สถานะจริง:** ผ่านด่าน launcher/layout/ข้อมูลครบ แล้ว (เกมโหลดฟอนต์/texture/mesh ได้)
แต่ยัง **crash `0xC0000409` ตอนโหลดโลก** กับชุดข้อมูล 4.8 GB นี้ — หลักฐานชี้ว่าไบนารี
ไม่ตรงรุ่นกับชุดข้อมูล (`Data\npchelp_th.lod` = 12,311 ไบต์ ไม่ลงตัวกับเรกคอร์ด 8 ไบต์)
ต้องใช้ `Nksp.exe`/`Engine.dll` ตัวเดิมของชุดข้อมูล หรือ crash dump เพื่อไล่ต่อ (หัวข้อ 6 ในคู่มือ)

รายงานและลิงก์ดาวน์โหลดดูที่ [`docs/REPORT_TH.md`](docs/REPORT_TH.md)

### ⭐⭐⭐ โหลดอันนี้ (ล่าสุด 15:45 UTC — แพ็กเดียว ทดสอบรันจริงแล้ว)
- **[LastChaos_TH2018_FULL_CLIENT_SERVER_Playable.zip (124 MiB)](https://github.com/famoh01/LC-/releases/download/th2018-full-client-server-v1/LastChaos_TH2018_FULL_CLIENT_SERVER_Playable.zip)**
  → ไคลเอนต์ **วางทับเกมเดิม** (`install_over_client.ps1`) + เซิร์ฟเวอร์พร้อมเล่น + ผลทดสอบ 12/12 checks
  → ต้นฉบับไคลเอนต์ = `FamHawaii_Complete_TH2018.zip` ใน Drive (2.03 GiB)
  → [คู่มือ `docs/FULLPACK_TEST_TH.md`](docs/FULLPACK_TEST_TH.md) · SHA256 `3425f566afdc...2079db42`

### ⭐ โหลดที่นี่ (13:01 UTC)
- **[ชุดเซิร์ฟเวอร์พร้อมเล่นจริง (100 MB)](https://github.com/famoh01/LC-/releases/download/th2018-server-playable-v1/LastChaos_TH2018_SERVER_Playable_Linux_x64.zip)**
  → 6 ไบนารี + คอนฟิก + แผนที่ + ฐานข้อมูล 3 ชุด + start/stop + `sl.dta` + คู่มือไทย
  → **รันบน Linux x64 / Ubuntu 24.04** (บน Windows ใช้ WSL2) · ล็อกอิน `test / 1234`
  → [คู่มือ `docs/SERVER_PLAYABLE_TH.md`](docs/SERVER_PLAYABLE_TH.md)
- **[แพ็กรวม CLIENT+SERVER 18 MB](https://github.com/famoh01/LC-/releases/download/th2018-bundle-v1/LastChaos_TH2018_Bundle_CLIENT_SERVER.zip)**
  (เฉพาะไฟล์ที่คอมไพล์ + SQL + คู่มือ)

---

## งานที่ 1 — เซิร์ฟเวอร์ (Linux)

* ซอร์ส: `openlastchaos/lastchaos-source-server` สาขา `november-2018` (commit `935b770`)
* แพตช์: `server/patches/0001..0014-*.patch` ใส่ตามลำดับด้วย `patch -p1` ที่ root
  (0001 botan2/boost strand, 0002 asio nonblocking, 0003 LP64 seed/md5, 0004 helper stash,
  0005 bnf singleton, 0006 gameserver portability, 0007 feature guards/null types,
  0008 boost::format includes, 0009 map loader ownership, 0010 ปิด time bomb,
  0011 ปฏิเสธ backslash, 0012 helper initTime UB, 0013 TLD รับ nation 9,
  0014 TLD เปิด guildmark/premiumchar)
* build: `server/build_server.py` (คัดลอกเข้า root ของซอร์สแล้วรัน
  `python3 build_server.py --source . --output out`) — คอมไพล์ `g++ -std=gnu++11 -O1 -DLC_TLD=4`
  ทุก translation unit แบบขนาน แล้ว link เป็น 6 ไบนารี
* ผลลัพธ์: `out/bin/{LoginServer,Messenger,Connector,Helper,SubHelper,GameServer}`
  + `out/build_manifest.json` (ขนาด + sha256 ของแต่ละไฟล์)
* หมายเหตุ: ข้าม `ShareLib/LCHttps.cpp` เพราะใช้ API ของ OpenSSL 0.9.8 (`cert->valid`)
  ซึ่งคอมไพล์กับ OpenSSL 3 ไม่ได้ และไม่มีไฟล์ไหนเรียกใช้คลาสนี้จริง

## งานที่ 2 — ไคลเอนต์ (Windows 32-bit, G_THAI)

* ซอร์ส: `tx00100xt/LCSources-D3D9` เฉพาะ `VSProjects/LC2018/Client`
  (sparse checkout `Sources.VS2019.DX9`, `Tools.Win32`, `Classes`, `Shaders`)
* แก้ค่า: `G_USA` → `G_THAI` ใน `Engine`, `EntitiesMP`, `GameMP`, `Nksp`, `Shaders` (.vcxproj)
  และเอา `_AFXDLL` ออกจาก `Nksp` (ปัญหา MFC กับ toolset ใหม่)
* d3dx9: ดึง `Microsoft.DXSDK.D3DX` 9.29.952.8 จาก NuGet →
  `Tools.Win32\Libraries\DX9SDK\Lib\x86` (`d3dx9.lib`) และ `Bin` (`d3dx9_43.dll`)
* ecc: สร้าง `Parser.cpp`/`Scanner.cpp` ใหม่จาก `ecc_fixed/Parser.y` + `Scanner.l` ฉบับแก้แล้ว
  ด้วย winflexbison3 (`Parser.y` บรรทัด 1167 `$7}`→`$7;}`, `Scanner.l` ใช้ `[ \t\r]+` รองรับ .es แบบ CRLF)
  แล้วคอมไพล์ด้วย `cl /DYYMAXDEPTH=1000000` เป็น `ecc.exe` ใส่ PATH
  (EntitiesMP มี CustomBuild `ecc %(Filename).es` — ไฟล์ `.es` 103 ไฟล์ ไม่มี `.cpp` แนบมา)
* build: `msbuild LCClient.sln /p:Configuration=LCRelease /p:Platform=Win32`
  แยกเป็นรอบไลบรารีก่อน (`lua;tinyxml;OpenAES;zlib;libPng;libogg;libvorbis;libvorbisfile;LCCrypt;SharedMemory`)
  แล้วค่อย 5 โปรเจกต์หลัก (`Engine;EntitiesMP;GameMP;Shaders;Nksp`)
  ถ้า toolset `v142` มีปัญหาจะลอง `v143` ให้อัตโนมัติ
* ผลลัพธ์: `Nksp.exe`, `Engine.dll`, `EntitiesMP.dll`, `GameMP.dll`, `Shaders.dll`,
  `ogg.dll`, `vorbis.dll`, `vorbisfile.dll`, `d3dx9_43.dll`

## งานที่ 3 — ItemAll.lod ที่มีไอเท็ม Night Shadow ครบ

* เครื่องมือ: `tools/make_itemall_lod.py` อ่าน `t_item` จาก `server_sql/01_data.sql.xz`
  (ตัวคั่น SQL ที่รองรับ `\\'`, `''`, `NULL`), กรอง `a_enable=1`, เรียงตาม `a_index`
  แล้วเขียนไฟล์ไบนารี `int32 count` + `stItem[count]`
* `stItem` (จาก `Common/header/def_item.h`, `#pragma pack(push,1)`) มีขนาด **449 ไบต์**
  offset ทุกฟิลด์ถูกตรวจซ้ำใน CI ด้วย `tools/check_itemstruct.cpp` ที่คอมไพล์จากเฮดเดอร์จริง
  ของไคลเอนต์ (ถ้า layout ไม่ตรง job จะหยุดทันที)
* การจับคู่คอลัมน์ → ฟิลด์ ตามที่เซิร์ฟเวอร์โหลด (`GameServer/Item.cpp :: CItemList::Load`)
  และ getter ฝั่งไคลเอนต์ (`Engine/Entities/ItemData.h`)
* ผลลัพธ์: `ItemAll.lod` และ `ItemAll_th.lod` (ไคลเอนต์เลือก `data\ItemAll_th.lod`
  เมื่อ `g_iCountry == THAILAND`) — จำนวนไอเท็มทั้งหมดตามฐานข้อมูล และ
  ไอเท็มคลาส Night Shadow (`a_job_flag & 0x40`) ครบทุกชิ้น
* ตรวจซ้ำด้วย `tools/verify_itemall_lod.py` (ขนาดไฟล์, index ซ้ำ, เทียบฟิลด์กับ SQL, สรุปจำนวนตามคลาส)

## วิธีรันเอง

```bash
gh workflow run build-server.yml  --ref arena/0842e8b5-lc
gh workflow run build-client.yml  --ref arena/0842e8b5-lc
gh workflow run build-itemall.yml --ref arena/0842e8b5-lc
```

### ดาวน์โหลด artifact

**แนะนำให้โหลดในเบราว์เซอร์**: <https://github.com/famoh01/LC-/actions> → เลือก run ที่เขียว
→ เลื่อนลงหัวข้อ *Artifacts* → คลิกชื่อ artifact (`server-bin-linux-x64`,
`client-win32-thai`, `client-itemAll-lod`) เพื่อดาวน์โหลด zip
ใน sandbox ของ Agent โหลด artifact ไม่ได้ (บล็อก `blob.core.windows.net`)

ถ้าอยู่บนเครื่องตัวเองและล็อกอิน `gh` แล้ว:

```bash
gh run download 48522205387 -n server-bin-linux-x64
gh run download 48527335147 -n client-win32-thai
gh run download 48522205481 -n client-itemAll-lod
```

## โครงสร้าง repo

```
.github/workflows/build-server.yml   งานที่ 1
.github/workflows/build-client.yml   งานที่ 2
.github/workflows/build-itemall.yml  งานที่ 3
server/build_server.py               สคริปต์ build เซิร์ฟเวอร์
server/patches/0001..0014            แพตช์เซิร์ฟเวอร์
client/build_client.ps1              สคริปต์เตรียม + build ไคลเอนต์
ecc_fixed/                           ซอร์ส Ecc ฉบับแก้ (ใช้สร้าง ecc.exe)
tools/make_itemall_lod.py            ตัวสร้าง ItemAll.lod
tools/verify_itemall_lod.py          ตัวตรวจ ItemAll.lod
tools/check_itemstruct.cpp           ตรวจ ABI ของ stItem
server_sql/01_data.sql.xz            ข้อมูลฐานข้อมูล (ใช้สร้าง ItemAll.lod)
```
