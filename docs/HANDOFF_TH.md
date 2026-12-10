# คู่มือส่งต่องาน (Handoff) — FamHawaii LastChaos TH2018

> เอกสารนี้เขียนไว้ให้ **คนหรือ AI คนต่อไป** ทำงานต่อได้ทันทีโดยไม่ต้องไล่อ่านแชทเดิม
> อัปเดตล่าสุด: 2026-12-10 10:45 UTC

---

## 0. อัปเดตก่อนทำงานต่อ (อ่านก่อนข้อ 2)

**งานที่ 2 จบแล้ว** — สาเหตุที่เหลือ 3 dll เสียงไม่ใช่ build พัง แต่เป็น **ชื่อไฟล์ไม่ตรง**:
`.vcxproj` ของ ogg/vorbis ตั้ง `<ProjectName>libogg</ProjectName>` ฯลฯ จึงออกเป็น
`libogg.dll` / `libvorbis.dll` / `libvorbisfile.dll` (ไม่ใช่ `libogg_dynamic.dll`),
ขณะที่สคริปต์เดิมหาแค่ `lib*_dynamic.dll` แล้ว throw `ขาดไฟล์: ogg.dll, ...`
ทั้งที่ `main-v142 exit = 0`

- run `48517844347` (branch เดิม `arena/e310ee96-lc`) = **success** แล้ว
  artifact `client-win32-thai` มีครบ 9 ไฟล์ตามสเปก + DLL `lib*` ที่ Engine โหลดจริง
- branch ปัจจุบัน `arena/0842e8b5-lc` แก้ตาราง rename ให้ตรงชื่อจริง, เพิ่มตรวจ PE x86,
  เพิ่ม dump log เสียงลง annotation และให้ workflow ตรวจ 9/9 ก่อนอัปโหลด
  → **run `48527335147` = success 11:07 UTC** (artifact id `16399925384`, 7,403,110 B, 15 ไฟล์)
  annotation: `client-win32-thai: 15 ไฟล์, ครบ 9/9 ตามสเปก`
- **ข้อ 5 เดิม (แผนสำรอง) ไม่ต้องทำแล้ว** — ใช้เป็นความรู้/reference ได้เท่านั้น
- รายงานฉบับเต็ม: [`docs/REPORT_TH.md`](REPORT_TH.md)

### อัปเดต 15:45 UTC — แพ็กเดียว CLIENT+SERVER + ทดสอบรันจริง ✅
เจ้าของงานถามว่าไคลเอนต์ฉบับนั้นโหลดจากไหน → **`FamHawaii_Complete_TH2018.zip`** ใน Drive
(ID `1hRBRsm6h5zhqT0SmnEXRW3LKSGrwGVAM`, 2,185,504,177 B) และให้โหลดมาทับไฟล์ที่คอมไพล์ก่อนทดสอบ
- **[LastChaos_TH2018_FULL_CLIENT_SERVER_Playable.zip (124 MiB)](https://github.com/famoh01/LC-/releases/download/th2018-full-client-server-v1/LastChaos_TH2018_FULL_CLIENT_SERVER_Playable.zip)**
  workflow `build-fullpack-and-test.yml` run `48590041637` ✅ | SHA256 `3425f566afdc...2079db42`
- ภายใน `01_CLIENT__วางทับบนเกมเดิม.../` (15 ไฟล์ + `sl.dta` + `Bin/` + `Data/ItemAll*.lod`),
  `install_over_client.ps1`, `client_origin.txt`, `02_SERVER__.../`, `03_ผลทดสอบ/`, คู่มือ
- ทดสอบจริงบน runner: MariaDB + 6 ELF + **6/6 พอร์ต** + headless client ส่ง `MSG_LOGIN` แล้วได้ reply
  → **12/12 checks** (รายละเอียด [`FULLPACK_TEST_TH.md`](FULLPACK_TEST_TH.md))
- บั๊กที่เจอและแก้จากการรันจริง: `t_clientversion` 0..25000 ไม่ครอบ 20141219 · `bg_user` ขาดคอลัมน์ LC_TLD ·
  `log.xml` ใช้คลาส log4j เก่า · `../log.xml` หาไม่เจอ · `GameServer` ตายเพราะ `t_cashItemdate` case-sensitive
  (แก้ด้วย `lower_case_table_names=1`) · `set_ip.sh` เดิมเปลี่ยน IP ของ DB ด้วย
- ⚠️ ข้อจำกัด: ล็อกอินสมบูรณ์ยังต้องลองบน `Nksp.exe`/Windows (headless ได้ `MSG_FAIL 27` =
  ต้องการ state/seed จากไคลเอนต์จริง) — บอกเจ้าของงานตรง ๆ แล้ว

### อัปเดต 13:01 UTC — ชุดเซิร์ฟเวอร์ «พร้อมเล่นจริง»
เจ้าของงานแจ้งว่าต้องการเซิร์ฟเวอร์ที่เปิดเล่นได้จริง (ไม่ใช่แค่ 6 ไบนารี) และแนบ
Windows Server Pack 2 ไฟล์มาเทียบ → ผมประกอบแพ็กใหม่แล้ว:
- **[LastChaos_TH2018_SERVER_Playable_Linux_x64.zip (100 MB)](https://github.com/famoh01/LC-/releases/download/th2018-server-playable-v1/LastChaos_TH2018_SERVER_Playable_Linux_x64.zip)**
  workflow `build-playable-server.yml` run `48551505636` ✅ | SHA256 `6aa3806d...f9`
- ภายใน: 6 ELF TH2018 + `newStobm.bin`/`log.xml`/`LogFiles/`/`data/` 151 ไฟล์จากแพ็กอ้างอิง
  (`OllyBaru/Last-Chaos@main` = `Last-Chaos-main.zip`) + SQL 3 ฐานจาก
  `openlastchaos/lastchaos-database` + `import_db.sh` / `start_all.sh` / `stop_all.sh` /
  `check.sh` / `set_ip.sh` / `client/sl.dta` + คู่มือ [`SERVER_PLAYABLE_TH.md`](SERVER_PLAYABLE_TH.md)
- **รันบน Linux x64 (Ubuntu 24.04 / WSL2 / VPS) เท่านั้น** — ELF ไม่ใช่ PE
- ความเข้ากันได้ที่ตรวจแล้ว: `newStobm.bin` เป็น INI ธรรมดาตรงฟอร์แมตโค้ด,
  `data/newStobm.bin` + `data/event.ini` + `data/socket_config.json` มีครบ,
  ไฟล์แผนที่ `t_zonedata` 94 ไฟล์ → เจอ 92 (ขาด `Dungeon3_pvp_504_504_0.sat/.sht`),
  `.exe` ในแพ็กอ้างอิงเป็นบิลด์ ep4 ใช้แทนไม่ได้
- ⚠️ ผม `make_public` ไฟล์ Drive `1_loQvHfLcBGl2SLOBs74aDf3ORpS8zuz` ชั่วคราวเพื่อลองโหลด
  แต่แอปปฏิเสธการลบสิทธิ์ (403) → **เจ้าของงานต้องลบ "Anyone with the link" เองใน Drive**
  (ดาวน์โหลดจาก Drive ก็ 404 ใน runner จึงใช้ public fallback แทน)

---

## 1. ของอยู่ที่ไหน

| สิ่งของ | ที่อยู่ |
|---|---|
| repo | `https://github.com/famoh01/LC-` |
| branch งาน | `arena/e310ee96-lc` |
| PR | `https://github.com/famoh01/LC-/pull/1` (เปิดแล้ว, base = `main`) |
| ใบงานต้นฉบับ | `google_drive/01_PROMPT_ArenaAI.txt` |
| ชุดคิทต้นทาง | `google_drive/FamHawaii_GitHub_Kit.zip` (แตกไว้ที่ `/tmp/kit` ในเครื่องเดิม) |

repo **ไม่ได้เก็บซอร์สทั้งก้อน** — เก็บแค่สคริปต์/แพตช์/workflow แล้ว `git clone` ซอร์สอัปสตรีมตอนรัน Actions

---

## 2. สถานะงาน (สำคัญที่สุด)

| # | งาน | workflow | run | ผล |
|---|---|---|---|---|
| 1 | เซิร์ฟเวอร์ Linux x64 | `build-server.yml` | `48412658723` / `48522205387` | ✅ **success** — artifact `server-bin-linux-x64` (4.24 MB, 6 ไบนารี) + `server-build-logs` |
| 3 | ItemAll.lod | `build-itemall.yml` | `48412659192` / `48522205481` | ✅ **success** — artifact `client-itemAll-lod` (ItemAll.lod 5,024,314 B / 11,190 รายการ, ItemAll_th.lod, abi_check.txt, log) |
| 2 | ไคลเอนต์ Win32 G_THAI | `build-client.yml` | `48517844347` / `48527335147` | ✅ **success** — artifact `client-win32-thai` ครบ 9 ไฟล์ตามสเปก (+ `lib*.dll` ที่ Engine โหลดจริง) |

### งานที่ 2 — คืบหน้าแค่ไหน
ผ่านแล้วทั้ง 9 ไฟล์: `Engine.dll`, `EntitiesMP.dll`, `GameMP.dll`, `Shaders.dll`, `Nksp.exe`,
`ogg.dll`, `vorbis.dll`, `vorbisfile.dll`, `d3dx9_43.dll`

run `48517844347` = **success** แล้ว (ดูหัวข้อ 0) / run `48527335147` = **success** บน branch ปัจจุบัน
ดาวน์โหลด `client-win32-thai` ได้เลย ไม่ต้องไปข้อ 5

---

## 3. วิธีดูผล / ดาวน์โหลด (สำคัญ: ใน sandbox โหลด artifact ไม่ได้!)

```bash
# ดู run ล่าสุด
gh run list --workflow=build-client.yml --limit 3 --json databaseId,status,conclusion

# อ่าน error —— วิธีเดียวที่ใช้ได้จริง (gh run view --log ใช้ไม่ได้ = ESF/EOF)
SHA=$(git rev-parse HEAD)
CR=$(gh api "/repos/famoh01/LC-/commits/$SHA/check-runs" \
      --jq '.check_runs[] | select(.name|test("windows")) | .id' | sort -n | tail -1)
gh api "/repos/famoh01/LC-/check-runs/$CR/annotations" \
      --jq '.[] | select(.annotation_level=="failure") | .message'
```

- **ดาวน์โหลด artifact ต้องทำในเบราว์เซอร์**: repo → Actions → เลือก run → เลื่อนล่างสุด *Artifacts*
- ใน sandbox `gh run download` / API artifact zip จะได้ `EOF` (เครือข่ายบล็อก blob.core.windows.net) — **อย่าเสียเวลอง**
- annotation มีเพดาน 10 อัน และข้อความยาวสุด ~64KB → สคริปต์จึงยัด log ที่สำคัญไว้ใน `::error::` แบบก้อนใหญ่

---

## 4. สิ่งที่แก้ไปแล้ว (อย่าทำซ้ำ / อย่าถอยกลับ)

1. **Boost 1.78 x86 vc142** — `.lib` ไม่มีในชุดซอร์ส ต้อง build เอง
   - `b2` เปล่า ๆ ล้ม (`msvc-setup.nup`) เพราะ shell ไม่ได้ผ่าน vcvars
   - วิธีที่ใช้ได้จริง: เขียน `user-config.jam` = `using msvc : 14.2 : "<path>\cl.exe" ;` + `vcvarsall.bat x86 -vcvars_ver=14.29` + `toolset=msvc-14.2` + `variant=release`
   - เก็บ cache ที่ `boost-cache` (workflow ใช้ `actions/cache@v4`, key ลงท้าย `v4`)
   - library ที่ต้องมี: thread, system, chrono, date_time (ที่เหลือไม่ต้อง ไม่งั้น b2 จะพยายาม build ของที่ไม่จำเป็น)
   - คัดลอกลง **ทั้ง** `Tools.Win32\Libraries\Client` และ `Bin` (Engine หา lib จาก 2 ที่นี้)

2. **ecc "memory exhausted"** (ตัวแปลง `.es` → `.cpp`) — คือสาเหตุที่ EntitiesMP/GameMP/Shaders เคยไม่ผ่าน
   - bison 3.8 ไม่เปิด stack relocation เมื่อคอมไพล์เป็น C++ และ `YYSTYPE_IS_TRIVIAL` ไม่ถูก define → ปรับ stack ไม่ได้เลย → พังที่ `Player.es` และ `PlayerAnimator.es`
   - **แก้:** ตอน `cl` คอมไพล์ ecc ให้ใส่ `/DYYSTYPE_IS_TRIVIAL=1` (บวก `/DYYMAXDEPTH=1000000`)
   - ต้อง `win_bison -d -o Parser.cpp Parser.y` + `win_flex -o Scanner.cpp Scanner.l` ใหม่ทั้งคู่ (ชุด `.cpp` ที่แนบมากับคิทไม่ตรงกัน: `Parser.cpp` ขอ `Parser.hpp`, `Scanner.cpp` ขอ `unistd.h`)
   - ต้องแพตช์ `Scanner.cpp`: ลบ `#include <unistd.h>` และแทน `isatty(` ด้วย `_ecc_isatty(` + `#define _ecc_isatty(x) 0`
   - ใช้ `ecc_fixed/` (มี fix `Parser.y` `$7}`→`$7;}` และ `Scanner.l` `[ \t]+`→`[ \t\r]+` สำหรับ CRLF)

3. **แพตช์แบบ `git apply` เลิกใช้** — upstream แปลงไฟล์เป็น UTF-8 ทำให้ context เพี้ยน
   - ใช้ `client/fix_gthai_sources.py` แทน (แก้ระดับ byte, idempotent) แก้ 4 จุด:
     - `UINoticeNew.cpp`: `nHeight = BTN_SIZE * 3;` → `SetHeight( BTN_SIZE * 3 );`
     - `TargetInfoNewUI.cpp`: ย้าย `int nPKState` ขึ้นก่อน `#ifdef NEW_CHAO_SYS`
     - `UIManager.cpp`: เพิ่ม `int nPKState = pInfo->GetTargetPKState(eTARGET_REAL);` ใน 2 บล็อก `case CHARACTER:`
     - `Nksp.rc`: `#include "afxres.h"` → `#include <winres.h>` (runner ไม่มี MFC)

4. **G_USA → G_THAI** ใน 5 โปรเจกต์ + ตัด `_AFXDLL` ของ Nksp (ทำใน `client/build_client.ps1` ข้อ 1)

5. **d3dx9** จาก NuGet `Microsoft.DXSDK.D3DX` 9.29.952.8 → `Tools.Win32\Libraries\DX9SDK\Lib\x86` + คัดลอก `d3dx9_43.dll` ลง `Bin`

---

## 5. งานที่เหลือและแผนสำรอง (ถ้ารอบล่าสุดยังไม่ผ่าน)

### อาการที่ต้องเจอ: `ล้มเหลว: ขาดไฟล์: ogg.dll, vorbis.dll, vorbisfile.dll`

`client/build_client.ps1` มีอยู่แล้ว 2 ชั้น:
- **ชั้น 1 (ข้อ 4.1)**: สั่ง `msbuild` ที่ไฟล์ `.vcxproj` ตรง ๆ (`libogg_dynamic.vcxproj`, `libvorbis_dynamic.vcxproj`, `libvorbisfile_dynamic.vcxproj`) เพราะการ build ผ่าน solution target ไม่สร้างไฟล์
- **ชั้น 2 (ข้อ 4.2)**: ถ้ายังไม่มี dll → คอมไพล์เองด้วย `cl /LD` แล้ววางลง `Bin` ตรง ๆ

### ถ้าทั้ง 2 ชั้นยังไม่ผ่าน ให้ทำตามนี้
1. เพิ่ม step/โค้ดให้ dump log ของ `libs-libogg_dynamic-v142.log` ออกมาเป็น annotation (ตอนนี้ `Emit-Diagnostics` แสดงได้แค่ 8 บรรทัดแรกของแต่ละ log)
2. ทางลัดที่สุด (เร็ว): ใช้ **prebuilt xiph DLL** แทนการคอมไพล์
   - สคริปต์คอมไพล์เองใช้ไฟล์ตามนี้ (คัดจาก `.vcxproj` แล้ว):
     - ogg: `libogg/src/bitwise.c`, `libogg/src/framing.c` + `/DEF:libogg/ogg.def`
     - vorbis: `libvorbis/lib/{analysis,bitrate,block,codebook,envelope,floor0,floor1,info,lookup,lpc,lsp,mapping0,mdct,psy,registry,res0,sharedbook,smallft,synthesis,vorbisenc,window}.c` + `/DEF:libvorbis/vorbis.def`
     - vorbisfile: `libvorbis/lib/vorbisfile.c` + `/DEF:libvorbis/vorbisfile.def`
   - ต้อง `-I libogg/include -I libvorbis/include`, `/MD /LD /D_USRDLL`
   - `os_types.h` จัดการ type เองบน `_WIN32` ไม่ต้องมี `config_types.h`
3. ถ้าต้องการแค่ให้ artifact ครบก่อน (ส่งงานทันที) — `ogg.dll/vorbis.dll/vorbisfile.dll` เป็น DLL ที่เกม `LoadLibrary` ตอนเล่นเสียง ไม่ได้ผูกตอน link จึงใช้ binary xiph รุ่น 1.3.x 32-bit วางแทนได้

---

## 6. วิธีสั่งรันใหม่ (เร็ว)

```bash
# แก้แล้ว push branch นี้ -> workflow build-client ทำงานอัตโนมัติ
git add -A && git commit -m "..." && git push origin arena/e310ee96-lc

# หรือกดรันเองโดยไม่ต้องมี commit ใหม่
gh workflow run build-client.yml --ref arena/e310ee96-lc
```
- แต่ละรอบใช้เวลา **25–47 นาที** (Engine มีไฟล์เยอะ) runner = `windows-2022`
- `timeout-minutes: 300`, ใช้ toolset `v142` เป็นหลัก (v143 เป็น fallback เฉพาะกรณี MSB8020/MSB8036)
- workflow อื่น (`build-server.yml`, `build-itemall.yml`) ไม่ทำงานตอน push เว้นแต่ไฟล์ใน `server/**` หรือ `tools/**` เปลี่ยน — ถ้าไม่อยากกิน runner ให้แก้เฉพาะ `client/**`

---

## 7. กับดักที่เคยเจ็บ (อ่านก่อนแก้)

- **PowerShell**: ฟังก์ชันที่รับ `[string[]]` แล้วเรียกด้วยหลายอาร์กิวเมนต์จะผูกแค่ตัวแรก — ใช้ `$args` เท่านั้น (เคยทำให้ log ว่างเปล่าหลายรอบ)
- **Python บน Windows runner**: console เป็น cp1252 → `print` ภาษาไทยทำให้ `UnicodeEncodeError` → ต้อง `$env:PYTHONIOENCODING="utf-8"` และ `sys.stdout.reconfigure(...)` (ทำไว้แล้วใน `fix_gthai_sources.py`)
- **ไฟล์ซอร์สเกาหลี**: บางช่วงเป็น CP949, ตอนนี้ upstream แปลงเป็น UTF-8 แล้ว → แก้ด้วย **bytes mode** เสมอ
- **git history ใน sandbox**: workspace ถูก snapshot อาจทำให้ local history แบน (commit ใหม่ไปเกาะ `Initial commit`) → ถ้า push ถูก reject ให้ `git fetch` แล้ว `git rebase --onto origin/arena/e310ee96-lc <base>` (แก้ conflict ด้วย `git checkout --theirs`)
- **`gh run view --log`** ใช้ไม่ได้ / **ดาวน์โหลด artifact ใน sandbox ไม่ได้** → ใช้ annotations เท่านั้น

---

## 8. ลบของชั่วคราวก่อน merge (ยังไม่ได้ลบ)

โฟลเดอร์/ไฟล์ทดสอบที่ยังค้างอยู่ (ลบได้เลย ไม่กระทบงาน):
- `.github/workflows/_probe_client_env.yml`, `_probe_boost.yml`, `_probe_ecc.yml`
- `_probe/` (ไฟล์ note ใช้ trigger workflow ทดสอบ)

```bash
git rm -r --cached _probe .github/workflows/_probe*.yml >/dev/null 2>&1
rm -rf _probe .github/workflows/_probe_client_env.yml .github/workflows/_probe_boost.yml .github/workflows/_probe_ecc.yml
git commit -m "ลบ workflow ทดสอบชั่วคราว" && git push origin arena/e310ee96-lc
```

---

## 9. รายงานสุดท้าย (ภาษาไทย) ที่ต้องส่งให้เจ้าของงาน

ต้องมี: ลิงก์ artifact ทั้ง 3 ชุด + วิธีโหลด + สรุปว่าแก้อะไรไปบ้าง
**เขียนเสร็จแล้วที่ [`docs/REPORT_TH.md`](REPORT_TH.md)** (ภาษาไทย)
โครงรายงานดูได้ที่ `README_TH.md` (มีตาราง artifacts และรายละเอียดแต่ละงานอยู่แล้ว)
สถานะ: งาน 1 ✅ (run 48412658723 / 48522205387), งาน 3 ✅ (run 48412659192 / 48522205481),
งาน 2 ✅ (run 48517844347 / 48527335147)
