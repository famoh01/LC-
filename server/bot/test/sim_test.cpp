// server/bot/test/sim_test.cpp
// เทสต์สมองบอท (ServerBot.cpp) ด้วย "โลกจำลอง" — ไม่ต้องใช้เซิร์ฟเวอร์/ไคลเอนต์
//
//   g++ -std=gnu++11 -O2 -o sim_test sim_test.cpp ../ServerBot.cpp && ./sim_test
//
// จำลอง: ผู้เล่น 1 ตัว, มอน, ของดรอป, ยา และตรวจว่าบอทตัดสินใจถูกในแต่ละสถานการณ์
#include "../ServerBot.h"

#include <cmath>
#include <cstdio>
#include <string>
#include <vector>

using namespace sbot;

static int g_pass = 0;
static int g_fail = 0;

static void Check(const char* name, bool ok, const char* detail = "")
{
    if (ok) { ++g_pass; printf("  [PASS] %-46s %s\n", name, detail); }
    else    { ++g_fail; printf("  [FAIL] %-46s %s\n", name, detail); }
}

// ---------------------------------------------------------------------------
//  โลกจำลอง
// ---------------------------------------------------------------------------
struct FakeMob
{
    int id;
    Vec pos;
    float hp;          // 0..1
    bool damageable;   // false = เลือดไม่ลด (ทดสอบ max_fight)
    FakeMob() : id(0), hp(1), damageable(true) {}
};

struct FakeDrop
{
    int id;
    Vec pos;
    FakeDrop() : id(0) {}
};

class FakeWorld : public IWorld
{
public:
    long long now;
    Vec self;
    float hp, mp;
    bool alive, busy;

    std::vector<FakeMob> mobs;
    std::vector<FakeDrop> drops;

    // สถิติที่เทสต์ตรวจ
    int moves, stops, attacks, pickups, items, revives;
    std::vector<std::string> logs;
    Vec lastMoveTo;

    FakeWorld()
        : now(0), self(100, 100), hp(1), mp(1), alive(true), busy(false),
          moves(0), stops(0), attacks(0), pickups(0), items(0), revives(0) {}

    // --- IWorld ---
    long long NowMs() { return now; }
    void Log(const std::string& s) { logs.push_back(s); }
    bool SelfAlive() { return alive; }
    bool SelfBusy() { return busy; }
    float SelfHp() { return hp; }
    float SelfMp() { return mp; }
    Vec SelfPos() { return self; }

    bool FindNearestMob(float radius, const std::vector<int>& ex, Mob& out)
    {
        float best = radius + 0.01f;
        bool found = false;
        for (size_t i = 0; i < mobs.size(); ++i)
        {
            if (mobs[i].hp <= 0) continue;
            bool skip = false;
            for (size_t k = 0; k < ex.size(); ++k) if (ex[k] == mobs[i].id) skip = true;
            if (skip) continue;
            float d = Dist(self, mobs[i].pos);
            if (d < best) { best = d; out.id = mobs[i].id; out.pos = mobs[i].pos; out.dist = d; out.hp = mobs[i].hp; found = true; }
        }
        return found;
    }

    bool GetMob(int id, Mob& out)
    {
        for (size_t i = 0; i < mobs.size(); ++i)
        {
            if (mobs[i].id != id) continue;
            if (mobs[i].hp <= 0) return false;
            out.id = mobs[i].id;
            out.pos = mobs[i].pos;
            out.dist = Dist(self, mobs[i].pos);
            out.hp = mobs[i].hp;
            return true;
        }
        return false;
    }

    bool FindNearestDrop(float radius, const std::vector<int>& ex, Drop& out)
    {
        float best = radius + 0.01f;
        bool found = false;
        for (size_t i = 0; i < drops.size(); ++i)
        {
            bool skip = false;
            for (size_t k = 0; k < ex.size(); ++k) if (ex[k] == drops[i].id) skip = true;
            if (skip) continue;
            float d = Dist(self, drops[i].pos);
            if (d < best) { best = d; out.id = drops[i].id; out.pos = drops[i].pos; out.dist = d; found = true; }
        }
        return found;
    }

    void MoveTo(const Vec& p)
    {
        ++moves;
        lastMoveTo = p;
        // จำลองการเดินจริง: ขยับได้สูงสุด 5 หน่วยต่อคำสั่ง (เหมือนเซิร์ฟจำกัดความเร็ว)
        float d = Dist(self, p);
        if (d <= 5.0f) { self = p; return; }
        float k = 5.0f / d;
        self.x += (p.x - self.x) * k;
        self.y += (p.y - self.y) * k;
    }
    void StopMove() { ++stops; }
    void BasicAttack(int mobId)
    {
        ++attacks;
        for (size_t i = 0; i < mobs.size(); ++i)
        {
            if (mobs[i].id != mobId) continue;
            if (!mobs[i].damageable) return;      // เลือดไม่ลด
            mobs[i].hp -= 0.34f;
            if (mobs[i].hp < 0) mobs[i].hp = 0;
            if (mobs[i].hp <= 0)
            {
                FakeDrop d; d.id = 9000 + mobId; d.pos = mobs[i].pos;
                drops.push_back(d);
            }
        }
    }
    bool UseSkill(int, int) { return false; }
    bool UseItem(int) { ++items; hp = 1.0f; return true; }
    bool PickUp(int dropId)
    {
        ++pickups;
        for (size_t i = 0; i < drops.size(); ++i)
            if (drops[i].id == dropId) { drops.erase(drops.begin() + i); break; }
        return true;
    }
    bool Revive() { ++revives; alive = true; hp = 1.0f; return true; }

    // --- ตัวช่วยเทสต์ ---
    bool LogContains(const char* needle)
    {
        for (size_t i = 0; i < logs.size(); ++i)
            if (logs[i].find(needle) != std::string::npos) return true;
        return false;
    }

    void Run(Brain& b, long long untilMs, long long stepMs = 200)
    {
        while (now < untilMs) { now += stepMs; b.Tick(*this); }
    }
};

static Config BaseCfg()
{
    Config c;
    c.tickMs = 200;
    c.huntRadius = 25;
    c.leashRadius = 60;
    c.attackRange = 3;
    c.lootRadius = 15;
    c.pickupRange = 2.5f;
    c.attackIntervalMs = 1000;
    return c;
}

// ---------------------------------------------------------------------------
int main()
{
    printf("\n===== TEST 1: ล่ามอน -> ฆ่า -> เก็บของ -> กลับ IDLE =====\n");
    {
        FakeWorld w;
        FakeMob m; m.id = 501; m.pos = Vec(110, 100);   // ห่าง 10 หน่วย
        w.mobs.push_back(m);

        Config c = BaseCfg();
        Brain b(c);
        b.Enable(true);

        w.Run(b, 5000);
        Check("เดินเข้าหามอน (MoveTo ถูกเรียก)", w.moves > 0);
        Check("เข้าสู่ HUNT", std::string(b.StateName()) == "HUNT" || std::string(b.StateName()) == "LOOT");

        w.Run(b, 12000);
        Check("ตีจนมอนตาย (kills >= 1)", b.Kills() >= 1);
        Check("เก็บของหลังฆ่า (PickUp)", w.pickups >= 1);

        w.Run(b, 30000);
        Check("กลับมาว่าง (IDLE) หลังเก็บของ", std::string(b.StateName()) == "IDLE");
        Check("ไม่ตีรัวเกิน 1 ครั้ง/วินาที", w.attacks <= 12);
    }

    printf("\n===== TEST 2: มอนไกลเกิน leash -> ไม่ไล่ =====\n");
    {
        FakeWorld w;
        FakeMob m; m.id = 777; m.pos = Vec(100 + 80, 100);   // ห่าง 80 > leash 60
        w.mobs.push_back(m);

        Config c = BaseCfg();
        Brain b(c);
        b.Enable(true);
        w.Run(b, 10000);

        Check("ไม่เดินไปหามอนนอก leash", w.attacks == 0);
        Check("ไม่เกิด kill", b.Kills() == 0);
    }

    printf("\n===== TEST 3: HP ต่ำ -> กินยา =====\n");
    {
        FakeWorld w;
        w.hp = 0.30f;
        Config c = BaseCfg();
        c.hpPotionItem = 500;
        c.hpBelow = 0.5f;
        Brain b(c);
        b.Enable(true);
        w.Run(b, 1000);
        Check("ใช้ยา HP เมื่อเลือดต่ำ", w.items >= 1);
    }

    printf("\n===== TEST 4: ตีมอนไม่เข้า -> blacklist แล้วเลิก (max_fight) =====\n");
    {
        FakeWorld w;
        FakeMob m; m.id = 888; m.pos = Vec(102, 100);
        m.damageable = false;                 // เลือดไม่ลดเลย
        w.mobs.push_back(m);

        Config c = BaseCfg();
        c.maxFightMs = 5000;
        c.stuckMs = 3000;
        c.blacklistMs = 20000;
        Brain b(c);
        b.Enable(true);
        w.Run(b, 9000);

        Check("เลิกตีมอนที่ตีไม่เข้า", w.LogContains("abandon mob"));
        Check("กลับ IDLE ไม่ค้างที่มอนตัวเดิม", std::string(b.StateName()) == "IDLE");
    }

    printf("\n===== TEST 5: ตาย -> บอทหยุดเอง (revive_on_death=0) =====\n");
    {
        FakeWorld w;
        Config c = BaseCfg();
        Brain b(c);
        b.Enable(true);
        w.alive = false;
        w.Run(b, 1000);
        Check("ตรวจว่าตายแล้วปิดบอท", !b.Enabled() && w.LogContains("dead"));
    }

    printf("\n===== TEST 6: ตาย -> ฟื้นเอง (revive_on_death=1) =====\n");
    {
        FakeWorld w;
        Config c = BaseCfg();
        c.reviveOnDeath = true;
        c.reviveDelayMs = 1000;
        Brain b(c);
        b.Enable(true);
        w.alive = false;
        w.Run(b, 2000);
        Check("เรียก Revive()", w.revives >= 1);
    }

    printf("\n===== TEST 7: อ่าน bot.conf จริง =====\n");
    {
        // ไฟล์เดียวกับที่แจกใน artifact
        FILE* f = fopen("../bot.conf", "r");
        Check("เปิดไฟล์ bot.conf ได้", f != NULL);
        if (f) fclose(f);

        Config c;
        std::string err;
        bool ok = c.LoadFromFile("../bot.conf", err);
        char buf[160];
        snprintf(buf, sizeof(buf), "err=%s hunt=%.0f leash=%.0f", err.c_str(), c.huntRadius, c.leashRadius);
        Check("โหลดค่าจาก bot.conf ผ่าน", ok, buf);
        Check("tick_ms = 200", c.tickMs == 200);
        Check("leash_radius = 60", (int)c.leashRadius == 60);
    }

    printf("\n----------------------------------------------\n");
    printf("ผลรวม: PASS %d / FAIL %d\n", g_pass, g_fail);
    printf("----------------------------------------------\n\n");
    return g_fail == 0 ? 0 : 1;
}
