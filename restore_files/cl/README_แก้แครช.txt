FamHawaii TH2018 - แพตช์แก้ไคลเอนต์แครช (ทดสอบแล้ว: Login > สร้างตัว > เข้าเกมได้)

วิธีใช้: แตก zip นี้ทับโฟลเดอร์ client_game (ที่มี Bin กับ Data) กด "แทนที่ทั้งหมด"

แก้อะไรบ้าง
1) Data/Etc/ps.dat : g_iCountry 25 -> 3 (THAILAND) เดิมหา strClient_.lod ไม่เจอ
2) Data/*_th.lod : ใช้ไฟล์ปี 2018 แทนไฟล์ _th เก่าปี 2011-2014 (เดิมขึ้น "File is not Exist.")
3) Data/armor_preview.bin : เดิมมี 9 อาชีพ แต่ exe รองรับ 7 อาชีพ ทำให้หน่วยความจำพังแล้วแครช (Program Error) ตอนหลอดโหลดเต็ม -> ตัดเหลือ 7
