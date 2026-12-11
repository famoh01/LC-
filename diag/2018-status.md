# Last Chaos TH 2018 — สถานะการต่อไคลเอนต์ (ล่าสุด)

## สรุปสั้น
ไคลเอนต์อย่างเป็นทางการ **ต่อ TCP ได้จริงเป็นครั้งแรก** ในการทดสอบล่าสุด:

```
 t=5s  TCP 10.1.0.100:51492 -> 103.4.158.227:50100  SYN_SENT  pid=3640
```

ที่อยู่ `103.4.158.227:50100` คือค่าใน `sl.dta` ที่ชุดติดตั้งแถมมา (ถอดรหัสได้เป็น `test 103.4.158.227 50100`)

## สาเหตุที่ก่อนหน้านี้ "ไม่เห็น SYN เลย"
ไม่ใช่เพราะตัวกรอง IP และไม่ใช่ไฟร์วอลล์ แต่เป็น **เรื่องเวลา**:
- กดปุ่ม «เข้าสู่ระบบ» → `CUILogin` เรียก `CGame::PreNewGame()`
- `PreNewGame` → `StartProviderFromName()` → `StartProvider_t()` → `CCommunicationInterface::PrepareForUse()`
- ใน `PrepareForUse` มีการเรียก `gethostname()` + `gethostbyname(hostname)` ก่อนสร้างซ็อกเก็ต
  บนเครื่อง CI (และอาจบนเครื่องผู้เล่นที่ DNS ตอบช้า) ขั้นนี้กินเวลา **~60 วินาที**
- ก่อนหน้านี้เราดักดูแต่ในช่วง 10–35 วินาทีแรก จึงเห็น "ไม่มีซ็อกเก็ตเลย"

## ตัวกรอง IP
- `CCommunicationInterface::IsValidIP()` เทียบ IP ปลายทางกับตารางที่ผูกกับ `g_iCountry`
  และตารางถูกสร้างตอน `CMessageDispatcher` ถูกสร้าง (ก่อนโหลด `ps.dat` จึงได้ค่า country = 0)
- แต่ผลทดสอบล่าสุดพิสูจน์ว่า `103.4.158.227` (country 25 จาก `ps.dat`) **ผ่านตัวกรอง**
  แปลว่า `Engine.dll` ที่ขายจริงมีตารางต่างจากซอร์สที่หลุดมา (มีรายการสำหรับ 103.4.158.227)
- `Engine.dll` ถูกครอบด้วย VMProtect (`.vmp0/.vmp1`, import table ถูกซ่อน) → แพตช์ไบนารีไม่คุ้มที่จะทำ

## แนวทางแก้ที่ไม่ต้องแพตช์ไคลเอนต์
1. เพิ่ม IP ที่ผ่านตัวกรองเป็น IP ท้องถิ่นของเครื่องที่จะรันเซิร์ฟเวอร์ เช่น
   ```powershell
   New-NetIPAddress -IPAddress 103.4.158.227 -PrefixLength 24 -InterfaceAlias "Ethernet"
   ```
2. ให้เซิร์ฟเวอร์ฟังที่พอร์ตใน `sl.dta` (ค่าเดิม 50100 หรือแก้ `sl.dta` เป็นพอร์ตที่ต้องการ)
3. เปิดไคลเอนต์ → ใส่ user/รหัส → กดเข้าสู่ระบบ → **รออย่างน้อย 60–90 วินาที**

## ไฟล์/เครื่องมือที่เกี่ยวข้อง
- `tools/tcp_listener_4001.py <port> <seconds>` — ดักพอร์ตและพิมพ์แพ็กเก็ตแรก (hex)
- `tools/sniff_tcp.py <seconds>` — ดัก SYN ด้วย raw socket
- `tools/patch_country_same_len.py <src> <dst> --country N` — แก้ country ใน `ps.dat` แบบคงความยาว
- `tools/dump_sl_dta.py`, `tools/inspect_dll.py` — ถอด `sl.dta` / ตรวจ PE ของ `Engine.dll`
- `.github/workflows/long-login.yml`, `retail-ip.yml` — ทดสอบการต่อกับ IP ที่ผ่านตัวกรอง
