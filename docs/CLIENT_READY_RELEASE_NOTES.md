ชุดไคลเอนต์ **พร้อมเล่น** — ทับลงบนข้อมูลเกมที่คุณมีอยู่แล้ว (ไฟล์เดียวจบ)

## ทำไมก่อนหน้านี้เปิดเกมไม่ขึ้น (แก้แล้วทั้ง 3 ข้อ)

1. **ตำแหน่ง `Nksp.exe`** — เกมหา `Data\`/`Fonts\` ที่ระดับ **เหนือ `Bin\` ขึ้นไปหนึ่งชั้น**
   (ทดลองวาง exe ที่ root แล้วได้ `Fatal Error: Cannot open file '..\Fonts\Standard.fnt'`)
   **installer วาง exe/DLL ใน `Bin\` และตั้ง cwd เป็น `Bin\`** เหมือน launcher เดิม
2. **ไฟล์ `_th` ที่ชุดข้อมูลไม่มี** — บิลด์ `G_THAI` เปิด `data\mobhelp_th.lod` ก่อน
   (ชุดข้อมูลมีแต่ `mobhelp.lod`) → ขึ้น `MobHelp file is not correct` แล้วเกมหยุด
   **installer เติมไฟล์ `_th` ที่ขาดด้วยไฟล์กลางให้อัตโนมัติ** (รายการสร้างจาก literal ใน `Engine.dll`)
3. **ต้องเปิดด้วยอาร์กิวเมนต์** — `Nksp.exe` ไม่ยอมรันเดี่ยว ๆ (ขึ้น "This program could not be run itself")
   เพราะรอ IPC จาก launcher → **ใช้ `เล่นเกม.bat`** ที่แนบมา (`Nksp.exe fkzktlfgod!`)

## วิธีใช้

```powershell
powershell -ExecutionPolicy Bypass -File .\install_client.ps1 -GameDir "C:\FamHawaii_Complete_TH2018" -ServerIp 127.0.0.1
```
แล้วเปิด `เล่นเกม.bat` ที่ installer สร้างไว้ในโฟลเดอร์เกม

ล็อกอินทดสอบ `test / 1234` · เซิร์ฟเวอร์อยู่ที่ release `th2018-server-playable-v1` (Linux x64 / WSL2)

## หลักฐานจากการรันจริงบน Windows runner

- ติดตั้งด้วย `install_client.ps1` แล้วเปิด `Nksp.exe fkzktlfgod!` → **ไม่มีไดอะล็อก fatal แล้ว**
  (เหลือแค่คำเตือน `Failed to load CWebPage.dll` ซึ่งเป็นตัวเปิดหน้าเว็บในเกม — ไม่กระทบการเล่น)
- ก่อนเติมไฟล์: `TH_MISSING 3` (`Actions_th.lod`, `Skills_th.lod`, `mobhelp_th.lod`) → หลังเติม: `TH_MISSING 0`
- รายละเอียดเต็ม: `docs/CLIENT_READY_TH.md` ใน repo

## สถานะจริง (อ่านก่อนโหลด)

- ✅ แก้ครบ: launcher arg `fkzktlfgod!` · ตำแหน่ง `Bin\` · เติมไฟล์ `_th` ที่ขาด · `CWebPage.dll` · ตรวจขนาดเรกคอร์ด
- ✅ เกมเริ่ม Direct3D, โหลดฟอนต์/texture/mesh ได้
- ❌ ยังไม่ถึงหน้าล็อกอิน: crash dump ชี้ว่า `Engine!CUIManager::LoadStringData` → `CTStream::Throw_t` → abort `0xC0000409`
  (หา `Local\<ประเทศ>\String\strClient<ประเทศ>.lod` ไม่เจอ) และเมื่อตั้ง `country=3` ให้ผ่านจุดนั้น
  ก็เจอ `File is not Exist.` / `Skill file is not correct` แล้วพัง `0xC0000005`

**สาเหตุราก:** ไบนารีที่คอมไพล์จากซอร์สสาธารณะ (2018) ไม่ตรงรุ่นกับชุดข้อมูล 4.8 GB นี้
(เช่น `Data\npchelp_th.lod` มีขนาดไม่ลงตัวกับเรกคอร์ด 8 ไบต์) — ต้องใช้ `Nksp.exe`/`Engine.dll`
ตัวเดิมของชุดข้อมูล หรือชุดข้อมูลที่ตรงกับซอร์ส หรือให้แพตช์ซอร์สแล้วคอมไพล์ใหม่

รายละเอียด + หลักฐานทั้งหมด: `docs/CLIENT_READY_TH.md` หัวข้อ 6
