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

- ✅ แก้ครบ 3 ด่านแรก: launcher arg, ตำแหน่ง `Bin\`, ไฟล์ `_th` ที่ขาด + `CWebPage.dll`
- ✅ เกมเริ่ม Direct3D, โหลดฟอนต์/texture/mesh ได้ (`All textures reloaded. All meshes reloaded.`)
- ❌ ยัง **crash `0xC0000409`** ตอนโหลดโลก/login ด้วยชุดข้อมูล 4.8 GB นี้

หลักฐานว่าต้นเหตุคือ "ไบนารีไม่ตรงรุ่นกับชุดข้อมูล": `Data\npchelp_th.lod` ของชุดข้อมูล
มี 12,311 ไบต์ ซึ่งไม่ลงตัวกับเรกคอร์ด 8 ไบต์ (`mod 8 = 3`) ขณะที่ `npchelp.lod`/`mobhelp.lod` ลงตัว
→ ต้องใช้ `Nksp.exe`/`Engine.dll` ตัวเดิมของชุดข้อมูลนั้น หรือส่ง crash dump มาให้ไล่ต่อ
(รายละเอียดใน `docs/CLIENT_READY_TH.md` หัวข้อ 6)
