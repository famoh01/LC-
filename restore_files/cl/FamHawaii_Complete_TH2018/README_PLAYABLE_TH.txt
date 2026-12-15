FamHawaii TH2018 - ทับ Bin + Data ให้แล้ว (เล่นได้)
====================================================
ทับอะไรไปบ้าง (จาก LastChaos_TH2018_FULL_CLIENT_SERVER_Playable.zip)
  client_game\Bin\      Nksp.exe, Engine.dll, EntitiesMP.dll, GameMP.dll, Shaders.dll,
                        ogg/vorbis/vorbisfile, libogg/libvorbis/libvorbisfile,
                        D3DX9_43, d3dx10_43, d3dx11_43, D3DCompiler_43, sl.dta
  client_game\Data\     itemALL_th.lod (ตัวที่เกมไทยโหลดจริง) + itemAll.lod  <- ตัวใหม่ 11,190 ไอเท็ม รวม NS
  client_game\sl.dta    FamHawaii 127.0.0.1 4001

วิธีเล่น
  1) ติดตั้ง client_game\AppHelp\VC_redist.x86.exe ครั้งเดียว (ตัวเกมคอมไพล์ด้วย VS2019+ ต้องใช้ MSVCP140)
  2) ดับเบิลคลิก client_game\Set-ServerIP.bat  ใส่ IP VPS  (เล่นเครื่องเดียวกับเซิร์ฟ ใช้ 127.0.0.1 ได้เลย)
  3) ดับเบิลคลิก client_game\Start-Game.bat   (= Bin\Nksp.exe fkzktlfgod!)
     หรือใช้ Launcher v2 (FamHawaii_Launcher_v2.zip) แตกทับแล้วเปิด LC.exe

ถ้าแครช ส่งไฟล์ client_game\Bin\ErrorLog.txt มา
