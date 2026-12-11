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

**สถานะจริง:** แก้ครบ 5 ด่านแรกแล้ว (arg `fkzktlfgod!`, ตำแหน่ง `Bin\`, ไฟล์ `_th` ที่ขาด,
`CWebPage.dll`, ตรวจขนาดเรกคอร์ด) — เกมโหลดฟอนต์/texture/mesh ได้ แต่ยัง **ไม่ถึงหน้าล็อกอิน**:
crash dump ชี้ `Engine!CUIManager::LoadStringData` → `CTStream::Throw_t` → abort `0xC0000409`
เพราะชุดข้อมูล 4.8 GB นี้มาจากบิลด์อื่น (ทดสอบ `g_iCountry` ทุกค่าแล้ว มีค่า 3 ค่าเดียวที่ผ่านจุดนั้น
แล้วก็ยังพังที่ `Skills.lod` / `TradeItem` LOD) → ต้องใช้ `Nksp.exe`/`Engine.dll` ตัวเดิมของชุดข้อมูล
หรือชุดข้อมูลที่ตรงกับซอร์ส (หัวข้อ 6 ใน `docs/CLIENT_READY_TH.md`)
