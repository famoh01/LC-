// ServerBot.h  -  "สมอง" บอทฝั่งเซิร์ฟเวอร์ (server-side bot brain)
//
// แนวคิด: สมองบอท (Brain) ไม่รู้จักโค้ดเกมโดยตรง คุยกับโลกเกมผ่าน interface IWorld เท่านั้น
//         ฝั่งเซิร์ฟจริงเขียน adapter ที่ implement IWorld (ดู LcBot.cpp)
//         ใช้ได้ 2 แบบ:  (A) ตัวละครบอทที่เซิร์ฟคุมเอง   (B) โหมด auto-hunt ให้ผู้เล่นจริง
//
// ฟีเจอร์: ใช้ยา HP/MP -> ล่ามอน (สกิลตาม cooldown) -> เก็บของ -> เดินตามจุด/เควสต์
// ความปลอดภัย: leash (ไม่ไล่ไกลเกินจุดตั้งต้น), กันติด/สู้นานเกิน (blacklist มอน),
//              ตาย -> หยุด หรือ revive, จำกัดจำนวนตัวที่ล่า
//
// มาตรฐาน: C++11 (ไม่ใช้ thread / ไม่ใช้ไลบรารีมาตรฐานนอกอกมา) เรียก Tick() จาก loop ของเซิร์ฟ
#ifndef SERVER_BOT_H
#define SERVER_BOT_H

#include <map>
#include <string>
#include <vector>

namespace sbot {

struct Vec {
    float x, y;
    Vec() : x(0), y(0) {}
    Vec(float X, float Y) : x(X), y(Y) {}
};
float Dist(const Vec& a, const Vec& b);

struct Mob  { int id; Vec pos; float dist; float hp; Mob() : id(0), dist(0), hp(1) {} };  // hp 0..1
struct Drop { int id; Vec pos; float dist; Drop() : id(0), dist(0) {} };

// ---------------------------------------------------------------------------
//  โลกเกมที่บอทมองเห็น  (adapter ฝั่งเซิร์ฟต้อง implement)
//  ตัวที่ไม่มี "= 0" มีค่าเริ่มต้น: ถ้าเซิร์ฟไม่มีฟีเจอร์นั้นก็ไม่ต้อง override
// ---------------------------------------------------------------------------
class IWorld {
public:
    virtual ~IWorld() {}

    virtual long long NowMs() = 0;          // เวลา ms เพิ่มขึ้นเรื่อย ๆ (monotonic)
    virtual void Log(const std::string& s) = 0;

    // ตัวบอท/ผู้เล่นที่ถูกควบคุม
    virtual bool  SelfAlive() = 0;
    virtual bool  SelfBusy() = 0;           // กำลังร่าย/มึน/คุยกับ NPC ฯลฯ -> บอทรอ
    virtual float SelfHp() = 0;             // 0..1
    virtual float SelfMp() = 0;             // 0..1
    virtual Vec   SelfPos() = 0;

    // มอนสเตอร์ / ของดรอป  (exclude = id ที่ห้ามเลือก)
    virtual bool FindNearestMob(float radius, const std::vector<int>& exclude, Mob& out) = 0;
    virtual bool GetMob(int id, Mob& out) = 0;      // false = ตายแล้ว/หายไป/ไกลเกิน
    virtual bool FindNearestDrop(float radius, const std::vector<int>& exclude, Drop& out) = 0;

    // คำสั่ง
    virtual void MoveTo(const Vec& p) = 0;
    virtual void StopMove() = 0;
    virtual void BasicAttack(int mobId) = 0;
    virtual bool UseSkill(int skillId, int mobId) = 0;
    virtual bool SkillReady(int skillId) { (void)skillId; return true; }
    virtual bool UseItem(int itemId) = 0;
    virtual bool PickUp(int dropId) = 0;
    virtual bool Revive() { return false; }
    virtual bool TalkNpc(int npcId) { (void)npcId; return false; }
    virtual bool QuestAccept(int questId) { (void)questId; return false; }
    virtual bool QuestComplete(int questId) { (void)questId; return false; }
};

// ---------------------------------------------------------------------------
//  ค่าตั้งค่า
// ---------------------------------------------------------------------------
struct Skill {
    int id; int cooldownMs; float minMp;
    Skill() : id(0), cooldownMs(1000), minMp(0) {}
};

enum StepType { STEP_MOVE, STEP_WAIT, STEP_NPC, STEP_QUEST_ACCEPT, STEP_QUEST_DONE };

struct Step {
    StepType type; Vec pos; int arg; int waitMs;   // waitMs = รอหลังทำ step นี้เสร็จ
    Step() : type(STEP_WAIT), arg(0), waitMs(0) {}
};

struct Config {
    int   tickMs;            // บอทคิดทุกกี่ ms
    float huntRadius;        // รัศมีหามอน
    float leashRadius;       // ห่างจากจุดตั้งต้นได้ไม่เกินนี้
    float attackRange;       // ระยะที่เริ่มตี
    float lootRadius;        // รัศมีหาของ (<=0 = ไม่เก็บของ)
    float pickupRange;       // ระยะที่เก็บของได้
    float arriveRadius;      // ถึงจุดเดิน
    float wanderRadius;      // เดินสุ่มรอบจุดตั้งต้น (กรณีไม่มี route)

    std::vector<Skill> skills;  // ใช้ตามลำดับ ตัวแรกที่พร้อมจะถูกใช้
    int   attackIntervalMs;     // ตีธรรมดาทุกกี่ ms เมื่อสกิลยังไม่พร้อม

    int   hpPotionItem; float hpBelow; int hpPotionCdMs;   // item id = 0 -> ไม่ใช้
    int   mpPotionItem; float mpBelow; int mpPotionCdMs;

    int   lootWindowMs; int lootMaxTries;
    int   moveReissueMs; int patrolReissueMs;
    int   stuckMs; int maxFightMs; int blacklistMs;
    int   stepTimeoutMs; int wanderEveryMs;

    bool  reviveOnDeath; int reviveDelayMs;   // false = ตายแล้วบอทหยุด
    int   maxKills;                           // 0 = ไม่จำกัด

    std::vector<Step> route; bool routeLoop;

    Config();
    // โหลดจากไฟล์ข้อความ key=value (ดู bot.conf)  คืน false + err ถ้าผิดรูปแบบ
    bool LoadFromFile(const std::string& path, std::string& err);
    bool LoadFromString(const std::string& text, std::string& err);
};

// ---------------------------------------------------------------------------
//  สมองบอท
// ---------------------------------------------------------------------------
class Brain {
public:
    explicit Brain(const Config& c);

    void Enable(bool on);            // เปิดบอท: จุดตั้งต้น (anchor) = ตำแหน่งปัจจุบัน
    bool Enabled() const { return on_; }
    void Tick(IWorld& w);            // เรียกจาก loop ของเซิร์ฟ (จะคุมความถี่เองด้วย tickMs)

    int         Kills() const { return kills_; }
    const char* StateName() const;

private:
    enum State { ST_IDLE, ST_HUNT, ST_LOOT, ST_DEAD };

    void OnDead(IWorld& w, long long now);
    void UsePotions(IWorld& w, long long now);
    void DoIdle(IWorld& w, long long now);
    void DoHunt(IWorld& w, long long now);
    void DoLoot(IWorld& w, long long now);
    void Patrol(IWorld& w, long long now);
    void StartHunt(IWorld& w, long long now, const Mob& m);
    void Abandon(IWorld& w, long long now, const char* why);
    void FinishStep(long long now, int waitMs);
    std::vector<int> ActiveBlacklist(long long now);

    Config cfg_;
    bool on_;
    State st_;
    long long lastTick_;
    Vec anchor_; bool anchorSet_;
    bool moving_;
    long long lastMoveCmd_;

    // ต่อสู้
    int targetId_; long long fightStart_; float lastMobHp_; long long lastMobHpChange_; long long lastAttack_;
    std::vector<long long> skillNext_;
    std::map<int, long long> blacklist_;
    long long hpPotNext_, mpPotNext_;
    int kills_;

    // เก็บของ
    long long lootUntil_, lootDeadline_;
    std::map<int, int> pickTries_;

    // route
    size_t stepI_; bool stepStarted_; long long stepStart_, stepWaitUntil_;
    long long lastWander_;

    long long deadSince_;
};

}  // namespace sbot

#endif
