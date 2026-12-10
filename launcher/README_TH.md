# FamHawaii Launcher — รุ่นทดลอง ยังไม่พร้อมแจกผู้เล่น

Launcher ที่เขียนขึ้นใหม่สำหรับงานนี้ ไม่ได้นำโค้ดหรือไฟล์ของโปรเจกต์ตัวอย่างมาแจกต่อ รูปแบบเป็นหน้าต่างเรียบง่ายของตัวเอง ไม่ใช่ภาพจำลองที่เหมือนตัวอย่างทุกจุด

**สถานะ:** ยังไม่มีไคลเอนต์เต็มที่ตรวจแล้ว ไม่มี HTTPS patch host ที่ตั้งค่าแล้ว และยังไม่ได้ทดสอบเปิด `Nksp.exe` กับเซิร์ฟเวอร์จริง ปุ่มเริ่มเกมจะไม่เปิดให้กดจนกว่าการตรวจ/ดาวน์โหลดจาก manifest จะสำเร็จ ซึ่งไม่ได้พิสูจน์ว่าเกมครบหรือเล่นได้จริง ต้องให้ผู้ดูแลสร้าง manifest จากไคลเอนต์ที่ครบและตรวจสอบสิทธิ์/ความปลอดภัยแล้วเท่านั้น

## ส่วนประกอบ
- `FamLauncher.exe` สำหรับ Windows x64 (build แบบ self-contained)
- `launcher.json` การตั้งค่าข้างไฟล์ exe
- `make_patch.py` สร้างชุดไฟล์สำหรับเว็บโฮสต์ (ใช้ Python 3)

Launcher อ่าน manifest ผ่าน HTTPS เท่านั้น (ไม่ตาม redirect), ตรวจ SHA-256 ทุกไฟล์ในรายการ ดาวน์โหลดเฉพาะไฟล์ที่ขาด/ผิด และตรวจขนาดกับ hash ก่อนทับไฟล์เดิม ไม่มีการลบไฟล์นอก manifest ไม่มี auto-update ตัว Launcher เอง ไม่มี pause/resume และไม่ได้รองรับ manifest ของโปรเจกต์ตัวอย่าง

## สำหรับผู้ดูแล: สร้างชุดทดสอบ (ไม่ใช่แพ็กเกมที่พร้อมแจก)
1. เตรียม **สำเนาไคลเอนต์เต็ม** ในโฟลเดอร์แยก ตรวจสิทธิ์การใช้งานและสแกนไฟล์ก่อน ไม่ใช้โฟลเดอร์โปรแกรมที่ใช้งานจริง ไฟล์ `Bin/Nksp.exe` ต้องอยู่ในสำเนาหากใช้ค่าเริ่มต้น ห้ามใส่ `FamLauncher.exe` หรือ `launcher.json` ใน source
2. สร้าง snapshot ไปยังโฟลเดอร์ใหม่ที่อยู่นอกโฟลเดอร์ไคลเอนต์:

   ```powershell
   python make_patch.py C:\Staging\Client C:\Staging\patch-v1 --version test-1
   ```

   ถ้าเกมต้องการตำแหน่งอื่น ใช้ `--game-executable` เช่น `--game-executable Nksp.exe` และตั้งค่า `gameExecutable` ให้ตรงกัน สคริปต์คัดลอกไฟล์ทั้งหมดไป `patch-v1/files/` และเขียน `patch-v1/manifest.json`; ต้องมีพื้นที่ว่างพอสำหรับสำเนาอีกชุด ไม่แก้ source และไม่เขียนทับ output ที่มีอยู่
3. วาง **ทั้งโฟลเดอร์ snapshot** บนเว็บเซิร์ฟเวอร์ HTTPS ที่คุณควบคุมและให้ผู้เล่นเข้าถึงได้โดยตรง โดย URLs สำหรับ manifest และ files ห้าม redirect:

   ```text
   https://YOUR-HOST/patch-v1/manifest.json
   https://YOUR-HOST/patch-v1/files/Bin/Nksp.exe
   ```

   `YOUR-HOST` เป็นตัวอย่าง ไม่ใช่บริการที่ตั้งค่าไว้แล้ว ใช้ URL ที่คุณเป็นผู้ควบคุมจริง ตรวจว่าเซิร์ฟเวอร์ส่งไฟล์ไบนารีตาม bytes เดิมและจัดการ URL-encoding ของชื่อไฟล์ถูกต้อง ห้ามแก้ snapshot ที่เผยแพร่ระหว่างมีผู้ดาวน์โหลด ให้สร้างโฟลเดอร์เวอร์ชันใหม่
4. แก้ `launcher.json` ที่อยู่ข้าง Launcher ก่อนนำไปวางในโฟลเดอร์เกม:

   ```json
   {
     "manifestUrl": "https://YOUR-HOST/patch-v1/manifest.json",
     "gameExecutable": "Bin/Nksp.exe",
     "gameArguments": []
   }
   ```

   สำหรับ binary ที่คอมไพล์ในงานนี้ โค้ดต้นทางตรวจ argument `fkzktlfgod!` เป็นรูปแบบเรียกผ่าน launcher และการทดสอบ Windows ใช้ค่านี้ จึงตั้ง `"gameArguments": ["fkzktlfgod!"]` ในแพ็ก overlay ทดลอง (ตัวอย่างด้านบนเป็นค่าทั่วไป) Launcher ตั้ง working directory เป็นโฟลเดอร์ของ exe แต่ยังไม่ได้ยืนยันความเข้ากันได้หรือเข้าสู่เกมกับไคลเอนต์เต็ม
5. ทดสอบบน Windows ในสำเนาแยก: โหลดครั้งแรก, โหลดซ้ำโดยไม่เปลี่ยนไฟล์, ทำไฟล์เสียแล้วซ่อม, ตัดอินเทอร์เน็ตระหว่างโหลด, เปิดเกมและล็อกอินกับเซิร์ฟเวอร์จริง รวมถึงสำรองข้อมูลก่อนทดลอง ห้ามนำไปแทนไฟล์เครื่องผู้เล่นก่อนทดสอบผ่าน

## ขอบเขตความปลอดภัย
HTTPS และ SHA-256 ตรวจไฟล์เสียระหว่างส่ง แต่ **ไม่ได้ป้องกันผู้ที่ยึดเว็บโฮสต์หรือแก้ manifest ได้** และไม่ได้พิสูจน์ว่าไฟล์ปลอดมัลแวร์ Launcher รุ่นนี้ไม่มี signed manifest / code signing / anti-rollback จึงไม่ควรใช้แจกจริงก่อนออกแบบและทดสอบด้านความปลอดภัยเพิ่มเติม ไม่รองรับ reparse point/symlink ในโฟลเดอร์เกม การอัปเดตแทนที่ทีละไฟล์ ไม่ใช่ transaction ทั้งชุด หากถูกขัดจังหวะให้ตรวจใหม่ ไม่มีการตั้งค่าโฮสต์หรือเปลี่ยนสิทธิ์ Drive ให้อัตโนมัติ

## build และทดสอบ
```powershell
python -m unittest discover -s launcher -p test_make_patch.py -v
dotnet run --project launcher/FamLauncher.Tests/FamLauncher.Tests.csproj -c Release
dotnet publish launcher/FamLauncher/FamLauncher.csproj -c Release -r win-x64 --self-contained true -p:PublishSingleFile=true -o out/launcher
```
Workflow `.github/workflows/build-launcher.yml` สร้าง artifact ทดลองหลังผ่านการทดสอบ fixture ไม่ใช่หลักฐานว่าทดสอบเกมจริงแล้ว
