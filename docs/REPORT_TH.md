# รายงานสรุปงาน — LastChaos TH2018 (FamHawaii)

**วันที่:** 2026-12-10 (UTC)
**repo:** https://github.com/famoh01/LC-
**branch ส่งงาน:** `arena/0842e8b5-lc`
**สถานะรวม:** งานที่ 1 ✅ / งานที่ 2 ✅ / งานที่ 3 ✅
**ฉบับ Google Doc สำหรับเจ้าของงาน:** [รายงานสรุป LastChaos TH2018 — 3 งาน (2026-12-10)](https://docs.google.com/document/d/10MVry8QEzJmujlMij9_JDwkh6WyXHQy7VT_lfd0kNMc/edit?usp=drivesdk)

---

## 1. ลิงก์ดาวน์โหลด artifact ทั้ง 3 ชุด

| # | งาน | artifact | run ที่เขียว | ลิงก์ดาวน์โหลด |
|---|---|---|---|---|
| 1 | เซิร์ฟเวอร์ Linux x64 | `server-bin-linux-x64` | `48412658723` (ต้นฉบับ) / `48522205387` (main ล่าสุด) | [run 48412658723](https://github.com/famoh01/LC-/actions/runs/48412658723/artifacts/16339891243) · [run 48522205387](https://github.com/famoh01/LC-/actions/runs/48522205387/artifacts/16393613130) |
| 2 | ไคลเอนต์ Win32 **G_THAI** | `client-win32-thai` | ✅ **`48527335147`** (branch นี้, เขียว 11:07 UTC) / `48517844347` (เขียวครั้งแรก) | **[run 48527335147](https://github.com/famoh01/LC-/actions/runs/48527335147/artifacts/16399925384)** · [run 48517844347](https://github.com/famoh01/LC-/actions/runs/48517844347/artifacts/16393543838) |
| 3 | ItemAll.lod ไอเท็มครบ | `client-itemAll-lod` | `48412659192` (ต้นฉบับ) / `48522205481` (main ล่าสุด) | [run 48412659192](https://github.com/famoh01/LC-/actions/runs/48412659192/artifacts/16339660538) · [run 48522205481](https://github.com/famoh01/LC-/actions/runs/48522205481/artifacts/16393585847) |

> **artifact ที่แนะนำให้โหลดคือ run `48527335147`** (7,403,110 ไบต์, 15 ไฟล์)
> workflow ยืนยันด้วย annotation `client-win32-thai: 15 ไฟล์, ครบ 9/9 ตามสเปก`
> และสคริปต์ build ยืนยัน `สร้างครบทุกไฟล์ที่ต้องการ (PE x86 ทั้ง 9 ไฟล์)`
> ใช้เวลา 10:39–11:07 UTC (~27 นาที) บน `windows-2022`

## 1.1 ⭐ แพ็กรวมไฟล์เดียว (แนะนำ — โหลดอันนี้จบ)

**[⬇️ ดาวน์โหลด `LastChaos_TH2018_Bundle_CLIENT_SERVER.zip` (11.8 MB)](https://github.com/famoh01/LC-/releases/download/th2018-bundle-v1/LastChaos_TH2018_Bundle_CLIENT_SERVER.zip)**

หน้า Release: <https://github.com/famoh01/LC-/releases/tag/th2018-bundle-v1>
→ **กดลิงก์แล้วโหลดได้เลย ไม่ต้องหาหัวข้อ Artifacts ในหน้า Actions** (เหมาะกับมือถือ)

แตก zip แล้วเจอ `LastChaos_TH2018/` มี 3 โฟลเดอร์ **ตั้งชื่อบอกฝั่งชัดเจน** + `README_อ่านก่อน_TH.txt`:

| โฟลเดอร์ใน zip | คือฝั่ง | สิ่งที่อยู่ข้างใน |
|---|---|---|
| `01_CLIENT__ฝั่งลูกค้า_Win32_G_THAI` | **ฝั่งลูกค้า** — Windows 32-bit, G_THAI | 9 ไฟล์ตามสเปก + `lib*.dll`, `D3DX9_43.dll` ฯลฯ (15 ไฟล์) → วางในโฟลเดอร์เกม |
| `02_SERVER__ฝั่งเซิร์ฟเวอร์_Linux_x64` | **ฝั่งเซิร์ฟเวอร์** — Linux x64 | `LoginServer`, `Messenger`, `Connector`, `Helper`, `SubHelper`, `GameServer` + `build_manifest.json` |
| `03_ITEMALL__ไอเท็ม_วางในโฟลเดอร์ข้อมูลเกม` | ใช้คู่กับฝั่งลูกค้า | `ItemAll.lod`, `ItemAll_th.lod` (ไทยใช้ `_th`) + log → copy ไป `data/` ของเกม |

- SHA256: `b62942a8a9542563e54f6682405a41420d754454a3eec38e7f64b4bfb302bdd1`
  ([ไฟล์ .sha256](https://github.com/famoh01/LC-/releases/download/th2018-bundle-v1/LastChaos_TH2018_Bundle_CLIENT_SERVER.zip.sha256))
- สร้างโดย workflow `bundle-artifacts.yml` run **`48541186513` ✅** — ดึง artifact เดิมมารวมบน `ubuntu-24.04`
  **ไม่ได้คอมไพล์ใหม่** จึงไม่กิน windows runner และได้ไบนารีชุดเดียวกับที่เขียวทุกประการ
- สำรองเป็น artifact: [LastChaos-TH2018-Bundle](https://github.com/famoh01/LC-/actions/runs/48541186513/artifacts/16402009289)
- ⚠️ ใน zip ห้ามลบ `lib*.dll` ออกจากโฟลเดอร์ไคลเอนต์ เพราะ `Engine` โหลด `libvorbisfile.dll` ตอนเล่นเสียง OGG

## 1.2 ทำไมแพ็กดูเล็ก? (ตรวจสอบขนาดก่อน/หลังบีบอัด)

**ไม่ได้เล็กผิดปกติครับ** — ไฟล์ที่เห็น 11,779,448 B (11.2 MiB) คือขนาด **หลังบีบ zip -9**
เนื้อหาที่แตกออกมาจริง ~**38.7 MiB** (ลดลง ~71%) เพราะ DLL/EXE/ELF/LOD มีข้อมูลซ้ำและศูนย์จำนวนมาก
จึงบีบได้มาก โดยเฉพาะ `.lod` ที่เป็นตารางข้อความ บีบลงได้ 96%

| ส่วน | จำนวนไฟล์ | ขนาดจริง (แตกแล้ว) | ใน zip | บีบลง |
|---|---|---|---|---|
| `01_CLIENT__ฝั่งลูกค้า_Win32_G_THAI` | 15 | **18,892,896 B** (18.0 MiB) | 7,403,110 B | 61% |
| `02_SERVER__ฝั่งเซิร์ฟเวอร์_Linux_x64` | 6 + manifest | **11,605,824 B** (11.1 MiB) | 4,239,522 B | 63% |
| `03_ITEMALL__...` | 2 `.lod` + log | ~10,048,628 B (9.6 MiB) | 444,398 B | 96% |
| **รวม** | 29 | **~40,547,348 B (38.7 MiB)** | **11,779,448 B** | **71%** |

ขนาดไบนารีเซิร์ฟเวอร์แต่ละตัว (จาก `build_manifest.json` ในแพ็ก / build log run `48522205387`):

```
GameServer   6,618,640 B      Helper       1,382,296 B
SubHelper    1,006,344 B      Connector      939,256 B
Messenger      840,392 B      LoginServer    818,896 B
```

`file` ใน build log ยืนยันทุกตัวเป็น **ELF 64-bit LSB PIE, x86-64, dynamically linked,
not stripped** (ยังมี debug symbol อยู่ จึงใหญ่กว่าแบบ stripped) คอมไพล์จาก 279 translation units
ใน 784 วินาที — ขนาดระดับนี้ปกติสำหรับเซิร์ฟเวอร์ C++ ปี 2018 ที่เป็น **แค่ executable**
(ไม่มีฐานข้อมูล/แผนที่/คอนฟิก/ assets ใด ๆ รวมอยู่)

**อีกเหตุผลที่แพ็กเล็กกว่าที่คิด:** artifact ต้นทางทั้ง 3 ชุดเป็น **zip ที่ GitHub บีบไว้แล้ว**
(7,403,110 + 4,239,522 + 444,398 = 12,087,030 B) แพ็กรวมจึงมีขนาดใกล้เคียงกัน
และเล็กกว่านิดหน่อยเพราะบีบใหม่ด้วย `-9` + ตัดโฟลเดอร์ซ้ำ `bin/` และ `dist/` ออก
(รอบแรกที่ยังไม่ตัดซ้ำอยู่ที่ 15,843,706 B)

### สิ่งที่ **ไม่ได้** อยู่ในแพ็ก (สำคัญมาก)
แพ็กนี้คือ **เฉพาะไฟล์ที่คอมไพล์เสร็จ** ตาม prompt งาน 1–3 เท่านั้น ไม่ใช่เกมพร้อมเล่น:
- ฝั่งลูกค้ายังต้องใช้โฟลเดอร์เกม TH2018 เดิม (แผนที่ พื้นผิว เสียง ไฟล์ข้อมูลอื่น ๆ)
  แล้วเอาไฟล์จาก `01_CLIENT__...` ไป **ทับ/วางเพิ่ม** ในโฟลเดอร์นั้น
- ฝั่งเซิร์ฟเวอร์ยังต้องมีไฟล์คอนฟิก + ฐานข้อมูล
  (`server_sql/01_data.sql.xz` 6.0 MB มีอยู่ใน repo แล้ว) + ไลบรารีระบบตาม workflow
- งาน 1 ตาม prompt ระบุให้ artifact มีแค่ `LoginServer Messenger Connector Helper
  SubHelper GameServer` → ที่ส่งมอบตรงตามสโคปครับ

### ตรวจสอบเองได้
```bash
unzip -l LastChaos_TH2018_Bundle_CLIENT_SERVER.zip     # ดูขนาดแตกแล้วรายไฟล์
file   "02_SERVER__ฝั่งเซิร์ฟเวอร์_Linux_x64/GameServer"   # ต้องเป็น ELF 64-bit x86-64
cd     "02_SERVER__ฝั่งเซิร์ฟเวอร์_Linux_x64" && sha256sum LoginServer Messenger \
       Connector Helper SubHelper GameServer           # เทียบกับ build_manifest.json
```
`actions/download-artifact@v4` ยังตรวจ SHA256 ของ artifact ต้นทางทั้ง 3 ชุดก่อนนำมารวมด้วย

### วิธีดาวน์โหลด (สำคัญ)

1. เปิดเบราว์เซอร์ไปที่ <https://github.com/famoh01/LC-/actions>
2. เลือก workflow (`build-server` / `build-client` / `build-itemall`) แล้วคลิก **run** ที่เขียวตามตารางข้างบน
3. เลื่อนลงล่างสุด หัวข้อ **Artifacts** แล้วคลิกชื่อ artifact เพื่อดาวน์โหลด `.zip`
   (หรือเปิดลิงก์ในตารางซึ่งพาไปหน้า artifact นั้นโดยตรง แล้วกดปุ่มดาวน์โหลด)
4. แตก zip วางไฟล์ลงโฟลเดอร์เกม/เซิร์ฟเวอร์ตามปกติ

- ในพื้นที่ทำงานของ Agent (sandbox) **ดาวน์โหลด artifact ไม่ได้** เพราะเครือข่ายบล็อก `blob.core.windows.net`
  จึงต้องโหลดจากเบราว์เซอร์ของเจ้าของงานเท่านั้น
- ถ้าใช้เครื่องตัวเองและล็อกอิน `gh` แล้ว ใช้คำสั่งนี้ได้:
  ```bash
  gh run download 48522205387 -n server-bin-linux-x64
  gh run download 48527335147 -n client-win32-thai
  gh run download 48522205481 -n client-itemAll-lod
  ```
- artifact เก็บไว้ 90 วัน (`client-build-logs` / `server-build-logs` เก็บ 30 วัน)

---

## 2. สิ่งที่ส่งมอบในแต่ละชุด

### งานที่ 1 — `server-bin-linux-x64` (4.24 MB)
`LoginServer`, `Messenger`, `Connector`, `Helper`, `SubHelper`, `GameServer`
+ `build_manifest.json` (ขนาด + sha256)
build บน `ubuntu-24.04` ด้วย `g++ -std=gnu++11 -O1 -DLC_TLD=4` หลังใส่แพตช์ `0001..0014`

### งานที่ 2 — `client-win32-thai` (ไคลเอนต์ 32-bit, G_THAI)
ครบ **9 ไฟล์ตามสเปก**:

```
Nksp.exe         352,256    Engine.dll       9,534,464
EntitiesMP.dll 2,563,584    GameMP.dll          93,184
Shaders.dll       87,552    ogg.dll             19,968
vorbis.dll       661,504    vorbisfile.dll      33,280
d3dx9_43.dll   2,001,304
```
(ตัวเลข = ไบต์ จาก annotation ของ run `48527335147`, ตรวจแล้วเป็น PE x86 ทุกไฟล์)

artifact ยังมี DLL ตัวอื่นที่ msbuild สร้างมาด้วย (เช่น `libogg.dll`, `libvorbis.dll`,
`libvorbisfile.dll`, `D3DX9_43.dll`, `D3DCompiler_43.dll`, …) — **ตั้งใจเก็บไว้** เพราะ
`Engine/Sound/SoundDecoder.cpp` โหลดจริงด้วย `LoadLibrary("libvorbisfile.dll")` และ DLL นั้น
import ต่อไปยัง `libvorbis.dll` / `libogg.dll` การมีทั้งชื่อสั้นและชื่อ `lib*` จึงทำให้
ทั้งสเปก 9 ไฟล์และการเล่นเสียง OGG ทำงานพร้อมกัน

### งานที่ 3 — `client-itemAll-lod` (444 KB)
`ItemAll.lod` (5,024,314 ไบต์ / 11,190 รายการ), `ItemAll_th.lod`, `abi_check.txt`, log ตรวจสอบ
สร้างจาก `t_item` ใน `server_sql/01_data.sql.xz` ด้วย `tools/make_itemall_lod.py`
และตรวจ ABI ด้วย `tools/check_itemstruct.cpp`

---

## 3. สิ่งที่แก้ในรอบนี้ (งานที่ 2)

**สาเหตุที่เคยแดง:** msbuild build สำเร็จทุกโปรเจกต์แล้ว (log `main-v142 exit = 0`) แต่
สคริปต์ตรวจไม่เจอ `ogg.dll` / `vorbis.dll` / `vorbisfile.dll` จึง throw
`ขาดไฟล์: ogg.dll, vorbis.dll, vorbisfile.dll`

เมื่ออ่าน job log ทั้งก้อนพบว่า `.vcxproj` ตั้ง `<ProjectName>libogg</ProjectName>` ฯลฯ
ทำให้ไฟล์ที่สร้างจริงคือ **`libogg.dll` / `libvorbis.dll` / `libvorbisfile.dll`**
(ไม่ใช่ `libogg_dynamic.dll` ตามที่สคริปต์เดาสาเหตุไว้) และ CustomBuildStep ของโปรเจกต์
ใช้ `$(InputName)` ที่ MSBuild รุ่นใหม่ไม่มี → ไม่ได้เปลี่ยนชื่อเป็นชื่อสั้นให้เกม

**การแก้:**

1. `client/build_client.ps1`
   - แก้ตาราง rename ให้รองรับชื่อจริง `libogg.dll` / `libvorbis.dll` / `libvorbisfile.dll`
     (ยังเก็บ `lib*_dynamic.dll` ไว้เป็นทางเลือกสำหรับซอร์สอัปสตรีมรุ่นอื่น)
   - คง **ชั้นสำรองข้อ 4.2**: ถ้าชื่อสั้นยังขาด ให้คอมไพล์เองด้วย `cl /O2 /MD /LD`
     จาก `libogg/src/*.c` + `libvorbis/lib/*.c` + `.def` ของแต่ละตัว
     DLL ที่ได้ import หา `ogg.dll` / `vorbis.dll` ตรง ๆ (ไม่ติดชื่อ `lib*`)
   - เพิ่ม `Test-PeBinary` ตรวจว่าทั้ง 9 ไฟล์เป็น PE **x86** จริง (`MZ` + `PE\0\0` +
     `IMAGE_FILE_MACHINE_I386`) กันไฟล์เขียนไม่เสร็จ
   - เพิ่ม `Emit-AudioLogDetail` รวมท้าย log ของ `libs-libogg_dynamic-*.log`,
     `libs-libvorbis_dynamic-*.log`, `libs-libvorbisfile_dynamic-*.log` และ `*-cl.log`
     ลง annotation เดียว (แก้จุดที่ handoff ข้อ 5.1 บ่นว่าเดิมเห็นแค่ 8 บรรทัดแรก)
   - ออก `::notice::CLIENT 9/9 OK: ...` พร้อมขนาดไฟล์ทุกตัว

2. `.github/workflows/build-client.yml`
   - ก่อนอัปโหลด artifact ให้ตรวจชื่อ 9 ไฟล์แบบไม่สนตัวพิมพ์ใหญ่/เล็ก
     (สำคัญเพราะ NuGet ให้ไฟล์มาเป็น `D3DX9_43.dll`) ถ้าขาดให้ throw ทันที
   - ออก `::notice::` สรุปจำนวนไฟล์และรายชื่อ 9/9

**สิ่งที่ไม่ได้ถอยกลับ (ยังคงอยู่ตาม handoff):**
Boost 1.78 x86 vc142 ผ่าน `user-config.jam`, ecc มี `/DYYSTYPE_IS_TRIVIAL=1` +
`/DYYMAXDEPTH=1000000`, `Nksp.rc` ใช้ `winres.h`, `G_USA → G_THAI` ใน 5 โปรเจกต์,
ตัด `_AFXDLL`, แก้ซอร์สด้วย `client/fix_gthai_sources.py` (ระดับ byte, ไม่ใช้ `git apply`),
d3dx9 จาก NuGet `Microsoft.DXSDK.D3DX` 9.29.952.8

---

## 4. วิธีรันซ้ำ (ถ้าต้องการ)

```bash
gh workflow run build-client.yml --ref arena/0842e8b5-lc
# หรือ push เปลี่ยนแปลงใน client/** หรือ .github/workflows/build-client.yml
```

แต่ละรอบใช้ runner `windows-2022` ~25–47 นาที (Engine มีไฟล์เยอะ)
workflow `build-server` / `build-itemall` จะไม่รันซ้ำตอน push นี้ เพราะแก้เฉพาะ `client/**`
และ workflow ของงานที่ 2 — ประหยัด runner ตามที่แจ้งไว้
