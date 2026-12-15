# คู่มือส่งต่องาน (Handoff) — FamHawaii LastChaos TH2018

> เอกสารนี้เขียนไว้ให้ **คนหรือ AI คนต่อไป** ทำงานต่อได้ทันทีโดยไม่ต้องไล่อ่านแชทเดิม
> อัปเดตล่าสุด: 2026-12-10 10:10 UTC

---

## 0. 🚨 อ่านก่อนทุกอย่าง: GitHub Actions ล่มเพราะ "บิล" (ไม่ใช่โค้ด)

ทุก run ตั้งแต่ 2026-12-14 ~19:16 UTC ล้มเหลวใน 2 วินาทีด้วยข้อความ:

```
The job was not started because recent account payments have failed
or your spending limit needs to be increased.
```

ยืนยันแล้วทั้ง `build-itemall` (49465081635, 49440506575, 49373246791, 49367258337),
`win-play` (49465199779) และ run ของงานบอท (49501439364)
→ **อย่าไปแก้สคริปต์ itemAll ก่อน** มันไม่ได้พัง เพราะโค้ด

แก้ที่: GitHub → Settings → **Billing & plans** แล้วรัน workflow ใหม่

---

## 0.1 บอท auto-hunt (รอบล่าสุด, ยังไม่ผ่าน build)

เพิ่ม `server/bot/` + `server/apply_bot.py` + hook 2 จุดในเซิร์ฟ + step ใหม่ใน `build-server.yml`
ผู้เล่นใช้ `/bot`, `/bot off`, `/bot status` — รายละเอียดทั้งหมดอยู่ที่ **`docs/BOT_TH.md`**
สถานะ: โค้ดครบ, ผ่าน syntax check ด้วย mock API, **ยังไม่ผ่านคอมไพล์จริงเพราะบิล**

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
| 1 | เซิร์ฟเวอร์ Linux x64 | `build-server.yml` | `48412658723` | ✅ **success** — artifact `server-bin-linux-x64` (4.24 MB, 6 ไบนารี) + `server-build-logs` |
| 3 | ItemAll.lod | `build-itemall.yml` | `48412659192` | ✅ **success** — artifact `client-itemAll-lod` (ItemAll.lod 5,024,314 B / 11,190 เพราะ, ItemAll_th.lod, abi_check.txt, log) |
| 2 | ไคลเอนต์ Win32 G_THAI | `build-client.yml` | ดูหัวข้อ 3 | 🟡 **เหลือ 3 ไฟล์** |

### งานที่ 2 — คืบหน้าแค่ไหน
ผ่านแล้ว: `Engine.dll`, `EntitiesMP.dll`, `GameMP.dll`, `Shaders.dll`, `Nksp.exe`
เหลือ: `ogg.dll`, `vorbis.dll`, `vorbisfile.dll`

ถ้า run ล่าสุด **success** → งานจบ ดาวน์โหลด `client-win32-thai` ได้เลย (ควรมี 9 ไฟล์)
ถ้า **failure** → ไปข้อ 5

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
โครงรายงานดูได้ที่ `README_TH.md` (มีตาราง artifacts และรายละเอียดแต่ละงานอยู่แล้ว)
สถานะที่ต้องเติม: งาน 1 ✅ (run 48412658723), งาน 3 ✅ (run 48412659192), งาน 2 = run ที่เขียวล่าสุด
