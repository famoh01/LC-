# บอท auto-hunt ฝั่งเซิร์ฟเวอร์ (คำสั่ง `/bot`) — คู่มือติดตั้ง/ใช้งาน

> สรุปสั้น: บอททำงาน **ใน GameServer** ไม่ใช่โปรแกรมนอก
> ผู้เล่นพิมพ์ `/bot` ในช่องแชทเพื่อเปิด/ปิด auto-hunt ของ **ตัวเอง** (ฟรีทุกคน)
> เซิร์ฟไม่ได้ "โกง" อะไร: บอทประกอบแพ็กเก็ตเหมือนที่ client ส่งมา แล้วเรียก handler เดิมของเซิร์ฟ
> (`do_Move` / `do_Attack` / `do_Item` / `do_Rebirth`) จึงผ่านการตรวจระยะ, ความเร็ว, cooldown, สิทธิ์ ฯลฯ ทุกอย่างเหมือนผู้เล่นจริง

---

## 1. ไฟล์ที่เพิ่มเข้ามา

| ไฟล์ | หน้าที่ |
|---|---|
| `server/bot/ServerBot.h` / `.cpp` | "สมอง" บอท (C++11 ล้วน ไม่ผูกกับเกม) — ไฟล์ที่ได้รับมาจาก Google Drive |
| `server/bot/LcBot.h` / `.cpp` | **adapter** เชื่อมสมองเข้ากับ GameServer จริง + คำสั่งแชท `/bot` |
| `server/bot/bot.conf` | ไฟล์ตั้งค่า (ระยะ, ยา, ความปลอดภัย, route/เควสต์) |
| `server/apply_bot.py` | ติดตั้งบอทลงซอร์สเซิร์ฟ (คัดลอกไฟล์ + เติม hook 2 จุด, รันซ้ำได้) |
| `.github/workflows/build-server.yml` | เพิ่ม step "ติดตั้งบอท auto-hunt (/bot)" หลังใส่แพตช์ 0001..0014 |

### hook 2 จุดที่ `apply_bot.py` เติมให้ (ไม่แตะตรรกะเดิมของเกม)

1. `GameServer/ServerTimer.cpp` → ใน `ServerTimerPerHundredMSecond::operate()`
   ```cpp
   gserver->ProcMobItemControl();
   lcbot::OnHundredMs(gserver->m_pulse);   // <- เพิ่ม
   ```
2. `GameServer/doFuncChat.cpp` → ใน `do_Chat()` หลัง `chat.Trim();`
   ```cpp
   if (lcbot::ChatCommand(ch, (const char*)chat)) return;   // <- เพิ่ม
   ```

ถ้าย้ายไป build ด้วยมือ (ไม่ผ่าน workflow) ให้รัน:
```bash
cd <ซอร์สเซิร์ฟเวอร์>
python3 <repo>/server/apply_bot.py --source . --bin-dir ./bin
```

---

## 2. วิธีใช้ (สำหรับผู้เล่น)

พิมพ์ในช่องแชท:

| คำสั่ง | ผล |
|---|---|
| `/bot` | เปิด/ปิด auto-hunt (สลับ) |
| `/bot on` | เปิด |
| `/bot off` | ปิด |
| `/bot status` | ดูสถานะ + จำนวนที่ล่าได้ |

สิ่งที่บอททำ (วนเป็นลูป):
1. ใช้ยา HP/MP เมื่อต่ำกว่าเกณฑ์ (ถ้าตั้ง item id ไว้)
2. หามอนในรัศมี → เดินเข้าหา → ตี (หรือยิงสกิลถ้าเปิดใช้)
3. มอนตาย → เก็บของดรอปในรัศมี
4. ไม่มีมอน → เดินสุ่มรอบจุดที่กดเปิดบอท (หรือเดินตาม `route`/เควสต์ถ้าตั้งไว้)
5. ความปลอดภัย: ไม่ไล่ไกลเกิน `leash_radius`, ถ้าตีไม่เข้า/ติดนานเกินจะ blacklist มอนตัวนั้นชั่วคราว, ตายแล้วปิดบอทเอง (หรือ revive ถ้าเปิด)

---

## 3. ตั้งค่า (`bot.conf` — วางไว้ข้างไฟล์ binary `GameServer`)

ค่าเริ่มต้นอยู่ในโค้ดแล้ว ไฟล์นี้ใช้ override เฉพาะที่ต้องการ

```ini
tick_ms=200          # บอทคิดทุกกี่ ms (200 = 5 ครั้ง/วินาที)
hunt_radius=25       # รัศมีหามอน
leash_radius=60      # ห่างจุดตั้งต้นได้ไม่เกินนี้
attack_range=3       # ระยะเริ่มตี (ระบบจะบีบให้ไม่เกินระยะจริงของอาวุธอัตโนมัติ)
loot_radius=15       # รัศมีเก็บของ (0 = ไม่เก็บ)
pickup_range=2.5
wander_radius=12     # เดินสุ่มรอบจุดตั้งต้น

hp_potion=0          # item id ยา HP (0 = ไม่ใช้)
hp_below=0.5
hp_potion_cd_ms=3000
mp_potion=0
mp_below=0.3
mp_potion_cd_ms=3000

attack_interval_ms=1000
stuck_ms=12000       # ตีมอนแล้วเลือดไม่ลดเกินนี้ = เปลี่ยนตัว
max_fight_ms=60000
blacklist_ms=30000
revive_on_death=0    # 1 = ตายแล้วฟื้นเอง
max_kills=0          # 0 = ไม่จำกัด

route_loop=1
# step=move,<x>,<y>,<รอ ms>
# step=npc,<npc id>,<รอ ms>
# step=quest_accept,<quest id>,<รอ ms>
# step=quest_done,<quest id>,<รอ ms>
# step=wait,<ms>
```

> **สำคัญ:** `bot.conf` ใช้ตัวคั่น `key=value` และ **ห้ามมี key ที่ไม่รู้จัก** (ตัวโหลดจะปฏิเสธทั้งไฟล์)
> ถ้าโหลดไม่ผ่าน เซิร์ฟจะใช้ค่า default แล้วเขียน log `BOT: cannot load ...`

---

## 4. สถานะ / ข้อจำกัดที่รู้อยู่แล้ว

- ✅ เดิน / ตีปกติ / เก็บของ / ใช้ยา / revive / leash / blacklist / route — ทำงานผ่าน handler จริงของเซิร์ฟ
- ⏳ **สกิลยังไม่เปิด** (`UseSkill()` คืน `false` โดยตั้งใจ) — เพราะลำดับ `MSG_SKILL_READY` → `MSG_SKILL_FIRE` ผูกกับ state ภายในของ client ถ้าส่งผิดลำดับจะทำให้สกิลเพี้ยน
  บอทจะตีธรรมดาแทน → ปลอดภัย แต่ dps ต่ำกว่าที่ตั้งใจ
- ⏳ `npc` / `quest_accept` / `quest_done` ใน route ยังเป็น stub (คืน `false`) — ต้องต่อกับระบบเควสต์ของเซิร์ฟก่อน
- ⚠️ ยังไม่ได้ผ่านการคอมไพล์จริง เพราะ **GitHub Actions ติดปัญหาระบบบิล** (ดูข้อ 5) — โค้ดผ่านการตรวจ syntax ด้วย mock ของ API แล้วเท่านั้น

---

## 5. 🚨 ตัวบล็อกใหญ่: GitHub Actions ใช้ไม่ได้ (ปัญหาบิล ไม่ใช่โค้ด)

ทุก run ตั้งแต่ 2026-12-14 ~19:16 UTC ล้มเหลวใน 2 วินาที ด้วยข้อความเดียวกัน:

```
The job was not started because recent account payments have failed
or your spending limit needs to be increased.
Please check the 'Billing & plans' section in your settings
```

ยืนยันจาก run: `49465199779` (win-play), `49465081635`, `49440506575`, `49373246791`,
`49367258337` (build-itemall) และ run ใหม่ของบอท `49501439364` / `49501438548`
→ **ไม่ใช่ regression ของโค้ด itemAll** อย่างที่เข้าใจกันตอนแรก

**วิธีแก้ (เจ้าของ repo ต้องทำเอง):**
1. ไปที่ GitHub → Settings → Billing & plans
2. ตรวจว่ามี payment failed / spending limit = 0 หรือ minutos หมด
3. แก้ให้เรียบร้อย แล้วรัน workflow ใหม่ (ไม่ต้องแก้โค้ด)

รันใหม่หลังแก้บิล:
```bash
gh workflow run build-server.yml --ref main
# หรือ
gh workflow run build-server.yml --ref arena/e310ee96-lc
```

---

## 6. ตรวจหลัง build ผ่าน (ทำครั้งแรกหลังบิลกลับมาปกติ)

1. run `build-server` ต้อง ✅ และ artifact `server-bin-linux-x64` ต้องมี `bot.conf` อยู่ข้าง binary
2. เอา binary ไปวางทับของเดิมบนเซิร์ฟ แล้วรีสตาร์ท GameServer
3. เข้าเกม พิมพ์ `/bot` → ต้องเห็นข้อความ `[BOT] เปิด auto-hunt แล้ว (ฟรีทุกคน)`
4. ดู log เซิร์ฟเวอร์: ควรมี `BOT[<charIndex>]: hunt mob ...`
5. ถ้า error ตอนคอมไพล์ ให้ดู log ของ step "ติดตั้งบอท auto-hunt (/bot)" และ step "build" ใน artifact `server-build-logs`

---

## 7. ข้อควรระวังด้านเกม/สังคม

- บอททำงาน 24/7 ทำให้เศรษฐกิจในเกมเปลี่ยน (ของดรอปเยอะขึ้น) — ถ้าต้องการจำกัด ให้ใช้ `max_kills` หรือเพิ่มเงื่อนไขใน `lcbot::ChatCommand()` (เช่น เฉพาะ level ขึ้นไป / เฉพาะ zone)
- ถ้าอยากให้เฉพาะ GM ใช้ ให้เปลี่ยนเงื่อนไขใน `lcbot::ChatCommand()` เป็น `if (pc->m_admin < 1) return true;`

---

## 8. ผลทดสอบสมองบอท (รันจริงในเครื่อง, 2026-12-15)

ไฟล์เทสต์: `server/bot/test/sim_test.cpp` — จำลองโลกเกม (ผู้เล่น/มอน/ของดรอป/ยา) แล้วป้อนให้ `Brain` คิด

```bash
cd server/bot/test
g++ -std=gnu++11 -O2 -o /tmp/sim_test sim_test.cpp ../ServerBot.cpp
/tmp/sim_test
```

ผลล่าสุด: **PASS 17 / FAIL 0**

| สถานการณ์ที่ทดสอบ | ผล |
|---|---|
| เดินเข้าหามอน (MoveTo ถูกเรียก) | ✅ |
| เข้าสู่สถานะ HUNT | ✅ |
| ตีจนมอนตาย (kills ≥ 1) | ✅ |
| เก็บของหลังฆ่า (PickUp) | ✅ |
| กลับมาว่าง (IDLE) หลังเก็บของ | ✅ |
| ไม่ตีรัวเกิน 1 ครั้ง/วินาที | ✅ |
| มอนไกลเกิน leash → ไม่ไล่ | ✅ |
| HP ต่ำ → กินยา | ✅ |
| ตีไม่เข้า → blacklist แล้วเลิก (max_fight) | ✅ |
| ตาย → ปิดบอทเอง (revive_on_death=0) | ✅ |
| ตาย → ฟื้นเอง (revive_on_death=1) | ✅ |
| อ่าน `bot.conf` จริงได้ (tick_ms/leash ตรง) | ✅ |

> เทสต์นี้ครอบ "การตัดสินใจ" ของบอท ไม่ได้ครอบการต่อกับเซิร์ฟจริง (อันนั้นยืนยันด้วย build ที่เขียว)

## 9. ภาพจำลองหน้าตาบอท

![ตัวอย่างหน้าจอ](bot_preview.png)

สร้างใหม่ได้ด้วย: `python3 tools/make_bot_preview.py` (ใช้ฟอนต์ Sarabun; ส่ง `--font` ถ้าไม่มี)
**เป็นภาพวาดจำลอง ไม่ใช่ภาพจากเกมจริง** — ข้อความที่เห็นคือข้อความจริงที่บอทส่งเข้าแชท
