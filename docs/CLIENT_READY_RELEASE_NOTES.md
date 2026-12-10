ชุดไคลเอนต์ **พร้อมเล่น** — ทับลงบนข้อมูลเกมที่คุณมีอยู่แล้ว (ไฟล์เดียวจบ)

## ทำไมก่อนหน้านี้เปิดเกมไม่ขึ้น (แก้แล้วทั้ง 3 ข้อ)

1. **ตำแหน่ง `Nksp.exe`** — Engine หาไฟล์ข้อมูลจากโฟลเดอร์ของ exe (`_fnmApplicationPath` ใน `Engine/World/WorldData.cpp`)
   แพ็กก่อนวาง exe ไว้ใน `Bin\` → เกมไปหา `Bin\data\npchelp_th.lod` ไม่เจอ
   **รอบนี้ติดตั้งที่ root ของเกม** (ระดับเดียวกับ `Data\`, `Local\`, `Fonts\`)
2. **ไฟล์ `_th` ที่ชุดข้อมูลไม่มี** — บิลด์ `G_THAI` เปิด `data\mobhelp_th.lod` ก่อน
   (ชุดข้อมูลมีแต่ `mobhelp.lod`) → ขึ้น `MobHelp file is not correct` แล้วเกมหยุด
   **installer เติมไฟล์ `_th` ที่ขาดด้วยไฟล์กลางให้อัตโนมัติ** (รายการสร้างจาก literal ใน `Engine.dll`)
3. **ต้องเปิดด้วยอาร์กิวเมนต์** — `Nksp.exe` ไม่ยอมรันเดี่ยว ๆ (ขึ้น "This program could not be run itself")
   เพราะรอ IPC จาก launcher → **ใช้ `เล่นเกม.bat`** ที่แนบมา (`Nksp.exe fkzktlfgod!`)

## วิธีใช้

```powershell
powershell -ExecutionPolicy Bypass -File .\install_client.ps1 -GameDir "C:\FamHawaii_Complete_TH2018" -ServerIp 127.0.0.1
.\เล่นเกม.bat
```

ล็อกอินทดสอบ `test / 1234` · เซิร์ฟเวอร์อยู่ที่ release `th2018-server-playable-v1` (Linux x64 / WSL2)

## หลักฐานจากการรันจริงบน Windows runner

- ติดตั้งด้วย `install_client.ps1` แล้วเปิด `Nksp.exe fkzktlfgod!` → **ไม่มีไดอะล็อก fatal แล้ว**
  (เหลือแค่คำเตือน `Failed to load CWebPage.dll` ซึ่งเป็นตัวเปิดหน้าเว็บในเกม — ไม่กระทบการเล่น)
- ก่อนเติมไฟล์: `TH_MISSING 3` (`Actions_th.lod`, `Skills_th.lod`, `mobhelp_th.lod`) → หลังเติม: `TH_MISSING 0`
- รายละเอียดเต็ม: `docs/CLIENT_READY_TH.md` ใน repo
