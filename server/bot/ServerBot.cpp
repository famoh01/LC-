// ServerBot.cpp  -  ดู ServerBot.h
#include "ServerBot.h"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <sstream>

namespace sbot {

float Dist(const Vec& a, const Vec& b) {
    float dx = a.x - b.x, dy = a.y - b.y;
    return std::sqrt(dx * dx + dy * dy);
}

static std::string Num(long long v) { std::ostringstream o; o << v; return o.str(); }

// ===========================================================================
//  Config
// ===========================================================================
Config::Config() {
    tickMs = 200;
    huntRadius = 25; leashRadius = 60; attackRange = 3; lootRadius = 15;
    pickupRange = 2.5f; arriveRadius = 2; wanderRadius = 12;
    attackIntervalMs = 1000;
    hpPotionItem = 0; hpBelow = 0.5f; hpPotionCdMs = 3000;
    mpPotionItem = 0; mpBelow = 0.3f; mpPotionCdMs = 3000;
    lootWindowMs = 2500; lootMaxTries = 3;
    moveReissueMs = 600; patrolReissueMs = 2000;
    stuckMs = 12000; maxFightMs = 60000; blacklistMs = 30000;
    stepTimeoutMs = 30000; wanderEveryMs = 4000;
    reviveOnDeath = false; reviveDelayMs = 5000;
    maxKills = 0; routeLoop = true;
}

static std::string Trim(const std::string& s) {
    size_t a = s.find_first_not_of(" \t\r\n");
    if (a == std::string::npos) return "";
    size_t b = s.find_last_not_of(" \t\r\n");
    return s.substr(a, b - a + 1);
}

static std::vector<std::string> Split(const std::string& s, char c) {
    std::vector<std::string> out;
    std::string cur;
    for (size_t i = 0; i < s.size(); ++i) {
        if (s[i] == c) { out.push_back(Trim(cur)); cur.clear(); }
        else cur += s[i];
    }
    out.push_back(Trim(cur));
    return out;
}

#define SB_F(name, field) if (k == name) { field = (float)atof(v.c_str()); continue; }
#define SB_I(name, field) if (k == name) { field = atoi(v.c_str()); continue; }

bool Config::LoadFromString(const std::string& text, std::string& err) {
    std::istringstream in(text);
    std::string line;
    int ln = 0;
    skills.clear();
    route.clear();
    while (std::getline(in, line)) {
        ++ln;
        line = Trim(line);
        if (line.empty() || line[0] == '#') continue;
        size_t eq = line.find('=');
        if (eq == std::string::npos) { err = "line " + Num(ln) + ": missing '='"; return false; }
        std::string k = Trim(line.substr(0, eq)), v = Trim(line.substr(eq + 1));

        SB_I("tick_ms", tickMs) SB_F("hunt_radius", huntRadius) SB_F("leash_radius", leashRadius)
        SB_F("attack_range", attackRange) SB_F("loot_radius", lootRadius) SB_F("pickup_range", pickupRange)
        SB_F("arrive_radius", arriveRadius) SB_F("wander_radius", wanderRadius)
        SB_I("attack_interval_ms", attackIntervalMs)
        SB_I("hp_potion", hpPotionItem) SB_F("hp_below", hpBelow) SB_I("hp_potion_cd_ms", hpPotionCdMs)
        SB_I("mp_potion", mpPotionItem) SB_F("mp_below", mpBelow) SB_I("mp_potion_cd_ms", mpPotionCdMs)
        SB_I("loot_window_ms", lootWindowMs) SB_I("loot_max_tries", lootMaxTries)
        SB_I("move_reissue_ms", moveReissueMs) SB_I("patrol_reissue_ms", patrolReissueMs)
        SB_I("stuck_ms", stuckMs) SB_I("max_fight_ms", maxFightMs) SB_I("blacklist_ms", blacklistMs)
        SB_I("step_timeout_ms", stepTimeoutMs) SB_I("wander_every_ms", wanderEveryMs)
        SB_I("revive_delay_ms", reviveDelayMs) SB_I("max_kills", maxKills)
        if (k == "revive_on_death") { reviveOnDeath = atoi(v.c_str()) != 0; continue; }
        if (k == "route_loop")      { routeLoop = atoi(v.c_str()) != 0; continue; }

        if (k == "skill") {              // skill=id,cooldownMs[,minMp]
            std::vector<std::string> p = Split(v, ',');
            if (p.size() < 2) { err = "line " + Num(ln) + ": skill=id,cooldownMs[,minMp]"; return false; }
            Skill s; s.id = atoi(p[0].c_str()); s.cooldownMs = atoi(p[1].c_str());
            if (p.size() > 2) s.minMp = (float)atof(p[2].c_str());
            skills.push_back(s);
            continue;
        }
        if (k == "step") {               // step=move,x,y,waitMs | wait,ms | npc,id,waitMs | quest_accept,id,waitMs | quest_done,id,waitMs
            std::vector<std::string> p = Split(v, ',');
            Step st;
            if (p[0] == "move" && p.size() >= 3) {
                st.type = STEP_MOVE; st.pos = Vec((float)atof(p[1].c_str()), (float)atof(p[2].c_str()));
                st.waitMs = p.size() > 3 ? atoi(p[3].c_str()) : 0;
            } else if (p[0] == "wait" && p.size() >= 2) {
                st.type = STEP_WAIT; st.waitMs = atoi(p[1].c_str());
            } else if ((p[0] == "npc" || p[0] == "quest_accept" || p[0] == "quest_done") && p.size() >= 2) {
                st.type = p[0] == "npc" ? STEP_NPC : (p[0] == "quest_accept" ? STEP_QUEST_ACCEPT : STEP_QUEST_DONE);
                st.arg = atoi(p[1].c_str());
                st.waitMs = p.size() > 2 ? atoi(p[2].c_str()) : 1000;
            } else { err = "line " + Num(ln) + ": bad step '" + v + "'"; return false; }
            route.push_back(st);
            continue;
        }
        err = "line " + Num(ln) + ": unknown key '" + k + "'";
        return false;
    }
    return true;
}

bool Config::LoadFromFile(const std::string& path, std::string& err) {
    std::ifstream f(path.c_str());
    if (!f) { err = "cannot open " + path; return false; }
    std::stringstream ss; ss << f.rdbuf();
    return LoadFromString(ss.str(), err);
}

// ===========================================================================
//  Brain
// ===========================================================================
Brain::Brain(const Config& c) : cfg_(c) {
    on_ = false; st_ = ST_IDLE; lastTick_ = -1000000LL;
    anchorSet_ = false; moving_ = false; lastMoveCmd_ = -1000000LL;
    targetId_ = 0; fightStart_ = 0; lastMobHp_ = 1; lastMobHpChange_ = 0; lastAttack_ = -1000000LL;
    skillNext_.assign(cfg_.skills.size(), 0);
    hpPotNext_ = mpPotNext_ = 0; kills_ = 0;
    lootUntil_ = lootDeadline_ = 0;
    stepI_ = 0; stepStarted_ = false; stepStart_ = 0; stepWaitUntil_ = 0; lastWander_ = -1000000LL;
    deadSince_ = 0;
}

const char* Brain::StateName() const {
    switch (st_) {
        case ST_IDLE: return "IDLE";
        case ST_HUNT: return "HUNT";
        case ST_LOOT: return "LOOT";
        case ST_DEAD: return "DEAD";
    }
    return "?";
}

void Brain::Enable(bool on) {
    on_ = on;
    if (on) {
        st_ = ST_IDLE; targetId_ = 0; anchorSet_ = false; moving_ = false;
        lastTick_ = -1000000LL; stepStarted_ = false; stepWaitUntil_ = 0;
    }
}

void Brain::Tick(IWorld& w) {
    if (!on_) return;
    long long now = w.NowMs();
    if (now - lastTick_ < cfg_.tickMs) return;
    lastTick_ = now;

    if (!anchorSet_) { anchor_ = w.SelfPos(); anchorSet_ = true; }

    if (!w.SelfAlive()) { OnDead(w, now); return; }
    if (st_ == ST_DEAD) { st_ = ST_IDLE; targetId_ = 0; stepStarted_ = false; w.Log("bot: alive again"); }
    if (w.SelfBusy()) return;

    UsePotions(w, now);

    switch (st_) {
        case ST_IDLE: DoIdle(w, now); break;
        case ST_HUNT: DoHunt(w, now); break;
        case ST_LOOT: DoLoot(w, now); break;
        case ST_DEAD: break;
    }
}

void Brain::OnDead(IWorld& w, long long now) {
    if (st_ != ST_DEAD) {
        st_ = ST_DEAD; deadSince_ = now; targetId_ = 0; moving_ = false;
        w.Log("bot: character is dead");
    }
    if (cfg_.reviveOnDeath) {
        if (now - deadSince_ >= cfg_.reviveDelayMs) {
            if (w.Revive()) w.Log("bot: revive requested");
            deadSince_ = now;   // ลองใหม่ทุก reviveDelayMs
        }
    } else {
        on_ = false;
        w.Log("bot: dead -> bot disabled");
    }
}

void Brain::UsePotions(IWorld& w, long long now) {
    if (cfg_.hpPotionItem && now >= hpPotNext_ && w.SelfHp() < cfg_.hpBelow) {
        if (w.UseItem(cfg_.hpPotionItem)) w.Log("bot: used HP potion");
        hpPotNext_ = now + cfg_.hpPotionCdMs;
    }
    if (cfg_.mpPotionItem && now >= mpPotNext_ && w.SelfMp() < cfg_.mpBelow) {
        if (w.UseItem(cfg_.mpPotionItem)) w.Log("bot: used MP potion");
        mpPotNext_ = now + cfg_.mpPotionCdMs;
    }
}

std::vector<int> Brain::ActiveBlacklist(long long now) {
    std::vector<int> ex;
    for (std::map<int, long long>::iterator it = blacklist_.begin(); it != blacklist_.end();) {
        if (it->second <= now) blacklist_.erase(it++);
        else { ex.push_back(it->first); ++it; }
    }
    return ex;
}

// ---- IDLE: หามอน ไม่เจอก็เดินตามจุด ----
void Brain::DoIdle(IWorld& w, long long now) {
    if (cfg_.maxKills && kills_ >= cfg_.maxKills) {
        on_ = false; w.Log("bot: reached max_kills -> bot disabled"); return;
    }
    Mob m;
    std::vector<int> ex = ActiveBlacklist(now);
    if (w.FindNearestMob(cfg_.huntRadius, ex, m) && Dist(m.pos, anchor_) <= cfg_.leashRadius) {
        StartHunt(w, now, m);
        return;
    }
    Patrol(w, now);
}

void Brain::StartHunt(IWorld& w, long long now, const Mob& m) {
    targetId_ = m.id; fightStart_ = now; lastMobHp_ = m.hp; lastMobHpChange_ = now;
    lastAttack_ = -1000000LL; lastMoveCmd_ = -1000000LL;
    st_ = ST_HUNT;
    w.Log("bot: hunt mob " + Num(m.id));
}

void Brain::Abandon(IWorld& w, long long now, const char* why) {
    blacklist_[targetId_] = now + cfg_.blacklistMs;
    w.Log(std::string("bot: abandon mob ") + Num(targetId_) + " (" + why + ")");
    targetId_ = 0; st_ = ST_IDLE;
    if (moving_) { w.StopMove(); moving_ = false; }
}

// ---- HUNT ----
void Brain::DoHunt(IWorld& w, long long now) {
    Mob m;
    if (!w.GetMob(targetId_, m)) {                 // ตายแล้ว หรือหายไป
        if (lastMobHp_ < 0.999f) {                 // เราเคยตีมัน = นับเป็นฆ่าได้
            ++kills_;
            w.Log("bot: kill #" + Num(kills_));
        }
        targetId_ = 0;
        if (moving_) { w.StopMove(); moving_ = false; }
        if (cfg_.lootRadius > 0) {
            st_ = ST_LOOT; lootUntil_ = now + cfg_.lootWindowMs; lootDeadline_ = now + 20000;
            pickTries_.clear();
        } else st_ = ST_IDLE;
        return;
    }
    if (Dist(m.pos, anchor_) > cfg_.leashRadius) { Abandon(w, now, "leash"); return; }

    if (std::fabs(m.hp - lastMobHp_) > 0.01f) { lastMobHp_ = m.hp; lastMobHpChange_ = now; }
    if (now - lastMobHpChange_ > cfg_.stuckMs || now - fightStart_ > cfg_.maxFightMs) {
        Abandon(w, now, "stuck/too long"); return;
    }

    if (m.dist > cfg_.attackRange) {               // เดินเข้าหา
        if (now - lastMoveCmd_ >= cfg_.moveReissueMs) { w.MoveTo(m.pos); lastMoveCmd_ = now; moving_ = true; }
        return;
    }
    if (moving_) { w.StopMove(); moving_ = false; }

    float mp = w.SelfMp();
    for (size_t i = 0; i < cfg_.skills.size(); ++i) {
        const Skill& s = cfg_.skills[i];
        if (now < skillNext_[i] || mp < s.minMp || !w.SkillReady(s.id)) continue;
        if (w.UseSkill(s.id, m.id)) { skillNext_[i] = now + s.cooldownMs; lastAttack_ = now; return; }
    }
    if (now - lastAttack_ >= cfg_.attackIntervalMs) { w.BasicAttack(m.id); lastAttack_ = now; }
}

// ---- LOOT ----
void Brain::DoLoot(IWorld& w, long long now) {
    std::vector<int> ex;
    for (std::map<int, int>::iterator it = pickTries_.begin(); it != pickTries_.end(); ++it)
        if (it->second >= cfg_.lootMaxTries) ex.push_back(it->first);

    Drop d;
    if (now < lootDeadline_ && w.FindNearestDrop(cfg_.lootRadius, ex, d)) {
        lootUntil_ = now + cfg_.lootWindowMs;      // ยังมีของ -> ต่อเวลา
        if (d.dist > cfg_.pickupRange) {
            if (now - lastMoveCmd_ >= cfg_.moveReissueMs) { w.MoveTo(d.pos); lastMoveCmd_ = now; moving_ = true; }
            return;
        }
        if (moving_) { w.StopMove(); moving_ = false; }
        ++pickTries_[d.id];
        w.PickUp(d.id);
        return;
    }
    if (now >= lootUntil_ || now >= lootDeadline_) {
        st_ = ST_IDLE; pickTries_.clear();
        if (moving_) { w.StopMove(); moving_ = false; }
    }
}

// ---- เดินตามจุด / เควสต์ ----
void Brain::FinishStep(long long now, int waitMs) {
    stepWaitUntil_ = now + waitMs;
    ++stepI_;
    stepStarted_ = false;
}

void Brain::Patrol(IWorld& w, long long now) {
    if (cfg_.route.empty()) {                      // ไม่มี route: อยู่ใกล้จุดตั้งต้น เดินสุ่มหามอน
        if (Dist(w.SelfPos(), anchor_) > cfg_.leashRadius * 0.5f) {
            if (now - lastMoveCmd_ >= cfg_.patrolReissueMs) { w.MoveTo(anchor_); lastMoveCmd_ = now; }
            return;
        }
        if (now - lastWander_ >= cfg_.wanderEveryMs) {
            float ang = (float)(rand() % 6283) / 1000.0f;
            float r = cfg_.wanderRadius * (0.3f + 0.7f * (float)(rand() % 1000) / 1000.0f);
            w.MoveTo(Vec(anchor_.x + r * std::cos(ang), anchor_.y + r * std::sin(ang)));
            lastWander_ = now;
        }
        return;
    }

    if (now < stepWaitUntil_) return;
    if (stepI_ >= cfg_.route.size()) {
        if (!cfg_.routeLoop) { on_ = false; w.Log("bot: route finished -> bot disabled"); return; }
        stepI_ = 0;
    }
    const Step& s = cfg_.route[stepI_];

    if (!stepStarted_) {
        stepStarted_ = true; stepStart_ = now;
        switch (s.type) {
            case STEP_MOVE:
                w.MoveTo(s.pos); lastMoveCmd_ = now;
                return;
            case STEP_WAIT:
                FinishStep(now, s.waitMs); return;
            case STEP_NPC:
                w.Log(std::string("bot: talk npc ") + Num(s.arg) + (w.TalkNpc(s.arg) ? "" : " (failed)"));
                FinishStep(now, s.waitMs); return;
            case STEP_QUEST_ACCEPT:
                w.Log(std::string("bot: accept quest ") + Num(s.arg) + (w.QuestAccept(s.arg) ? "" : " (failed)"));
                FinishStep(now, s.waitMs); return;
            case STEP_QUEST_DONE:
                w.Log(std::string("bot: complete quest ") + Num(s.arg) + (w.QuestComplete(s.arg) ? "" : " (failed)"));
                FinishStep(now, s.waitMs); return;
        }
        return;
    }

    // step MOVE กำลังเดินอยู่ (อาจถูกมอนขัดจังหวะแล้วกลับมา -> สั่งเดินใหม่เป็นระยะ)
    if (Dist(w.SelfPos(), s.pos) <= cfg_.arriveRadius) { FinishStep(now, s.waitMs); return; }
    if (now - stepStart_ > cfg_.stepTimeoutMs) {
        w.Log("bot: route step timeout, skipping");
        FinishStep(now, 0); return;
    }
    if (now - lastMoveCmd_ >= cfg_.patrolReissueMs) { w.MoveTo(s.pos); lastMoveCmd_ = now; }
}

}  // namespace sbot
