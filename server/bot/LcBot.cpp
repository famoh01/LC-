// LcBot.cpp  -  ตัวเชื่อมบอทเข้ากับ GameServer จริง (LastChaos TH)
//
// หลักการ: ไม่ไปแก้โค้ดต่อสู้/เคลื่อนที่ของเซิร์ฟเลย
//          บอท "ประกอบแพ็กเก็ตเหมือนที่ client ส่งมา" แล้วเรียก handler เดิมของเซิร์ฟ
//          (do_Move / do_Attack / do_Item / do_Rebirth) -> ผ่านการตรวจทุกอย่างเหมือนผู้เล่นจริง
#include "stdhdrs.h"

#include <cstring>
#include <map>
#include <string>
#include <vector>

#include "Log.h"
#include "Character.h"
#include "Area.h"
#include "Item.h"
#include "Server.h"
#include "CmdMsg.h"
#include "doFunc.h"
#include "../ShareLib/packetType/ptype_old_do_move.h"
#include "../ShareLib/packetType/ptype_old_do_attack.h"
#include "../ShareLib/packetType/ptype_old_do_item.h"

#include "ServerBot.h"
#include "LcBot.h"

// ---------------------------------------------------------------------------
//  ตัวช่วย
// ---------------------------------------------------------------------------
static float Dist2(float x1, float z1, float x2, float z2)
{
	float dx = x1 - x2, dz = z1 - z2;
	return (float)sqrt(dx * dx + dz * dz);
}

static void BotSay(CPC* pc, const char* text)
{
	if (!pc || !pc->m_desc)
		return;

	CNetMsg::SP rmsg(new CNetMsg);
	SayMsg(rmsg, MSG_CHAT_SAY, 0, "", "", text);
	SEND_Q(rmsg, pc->m_desc);
}

// ---------------------------------------------------------------------------
//  LcWorld : adapter ที่ทำให้สมองบอท (sbot::Brain) มองเห็นตัวละครจริง
// ---------------------------------------------------------------------------
class LcWorld : public sbot::IWorld
{
public:
	explicit LcWorld(CPC* pc) : pc_(pc) {}

	long long NowMs()
	{
		return (long long)gserver->m_pulse * 100;
	}

	void Log(const std::string& s)
	{
		LOG_INFO("BOT[%d]: %s", pc_ ? pc_->m_index : -1, s.c_str());
	}

	bool SelfAlive()
	{
		return pc_ && pc_->m_pArea && pc_->m_hp > 0;
	}

	bool SelfBusy()
	{
		if (!pc_ || !pc_->m_pArea)
			return true;
		if (pc_->IsDisable())
			return true;
		if (pc_->IsSetPlayerState(PLAYER_STATE_SITDOWN))
			return true;
		return false;
	}

	float SelfHp()
	{
		return (pc_ && pc_->m_maxHP > 0) ? (float)pc_->m_hp / (float)pc_->m_maxHP : 0.0f;
	}

	float SelfMp()
	{
		return (pc_ && pc_->m_maxMP > 0) ? (float)pc_->m_mp / (float)pc_->m_maxMP : 0.0f;
	}

	sbot::Vec SelfPos()
	{
		if (!pc_) return sbot::Vec();
		return sbot::Vec(GET_X(pc_), GET_Z(pc_));
	}

	bool FindNearestMob(float radius, const std::vector<int>& exclude, sbot::Mob& out)
	{
		if (!pc_ || !pc_->m_pArea)
			return false;

		CArea* area = pc_->m_pArea;
		int cx0, cz0, cx1, cz1;
		area->PointToCellNum(GET_X(pc_) - radius, GET_Z(pc_) - radius, &cx0, &cz0);
		area->PointToCellNum(GET_X(pc_) + radius, GET_Z(pc_) + radius, &cx1, &cz1);

		float best = radius + 0.01f;
		bool found = false;

		for (int x = cx0; x <= cx1; ++x)
		{
			for (int z = cz0; z <= cz1; ++z)
			{
				for (CCharacter* ch = area->m_cell[x][z].m_listChar; ch; ch = ch->m_pCellNext)
				{
					if (!IS_NPC(ch) || DEAD(ch))
						continue;
					if (ABS(GET_YLAYER(ch) - GET_YLAYER(pc_)) > 1)
						continue;
					if (IsExcluded(exclude, ch->m_index))
						continue;

					float d = Dist2(GET_X(pc_), GET_Z(pc_), GET_X(ch), GET_Z(ch));
					if (d < best)
					{
						best = d;
						found = true;
						FillMob(ch, d, out);
					}
				}
			}
		}
		return found;
	}

	bool GetMob(int id, sbot::Mob& out)
	{
		if (!pc_ || !pc_->m_pArea)
			return false;

		CArea* area = pc_->m_pArea;
		int cx0, cz0, cx1, cz1;
		area->PointToCellNum(GET_X(pc_) - 60.0f, GET_Z(pc_) - 60.0f, &cx0, &cz0);
		area->PointToCellNum(GET_X(pc_) + 60.0f, GET_Z(pc_) + 60.0f, &cx1, &cz1);

		for (int x = cx0; x <= cx1; ++x)
		{
			for (int z = cz0; z <= cz1; ++z)
			{
				for (CCharacter* ch = area->m_cell[x][z].m_listChar; ch; ch = ch->m_pCellNext)
				{
					if (ch->m_index != id || !IS_NPC(ch) || DEAD(ch))
						continue;
					FillMob(ch, Dist2(GET_X(pc_), GET_Z(pc_), GET_X(ch), GET_Z(ch)), out);
					return true;
				}
			}
		}
		return false;
	}

	bool FindNearestDrop(float radius, const std::vector<int>& exclude, sbot::Drop& out)
	{
		if (!pc_ || !pc_->m_pArea)
			return false;

		CArea* area = pc_->m_pArea;
		int cx0, cz0, cx1, cz1;
		area->PointToCellNum(GET_X(pc_) - radius, GET_Z(pc_) - radius, &cx0, &cz0);
		area->PointToCellNum(GET_X(pc_) + radius, GET_Z(pc_) + radius, &cx1, &cz1);

		float best = radius + 0.01f;
		bool found = false;

		for (int x = cx0; x <= cx1; ++x)
		{
			for (int z = cz0; z <= cz1; ++z)
			{
				for (CItem* item = area->m_cell[x][z].m_listItem; item; item = item->m_pCellNext)
				{
					if (IsExcluded(exclude, item->getVIndex()))
						continue;
					if (ABS(GET_YLAYER(item) - GET_YLAYER(pc_)) > 1)
						continue;

					float d = Dist2(GET_X(pc_), GET_Z(pc_), GET_X(item), GET_Z(item));
					if (d < best)
					{
						best = d;
						found = true;
						out.id = item->getVIndex();
						out.pos = sbot::Vec(GET_X(item), GET_Z(item));
						out.dist = d;
					}
				}
			}
		}
		return found;
	}

	void MoveTo(const sbot::Vec& p)
	{
		if (!pc_ || !pc_->m_pArea || !pc_->CanMove())
			return;

		float x = p.x, z = p.y;

		// เซิร์ฟตรวจความเร็ว: ระยะต่อแกนต้องไม่เกิน runSpeed*3 -> เราใช้ *2 ให้ปลอดภัย
		float maxStep = pc_->GetRunSpeed() * 2.0f;
		if (maxStep < 2.0f)
			maxStep = 2.0f;

		float d = Dist2(GET_X(pc_), GET_Z(pc_), x, z);
		if (d > maxStep)
		{
			float k = maxStep / d;
			x = GET_X(pc_) + (x - GET_X(pc_)) * k;
			z = GET_Z(pc_) + (z - GET_Z(pc_)) * k;
		}

		if (SendMove(x, z, MSG_MOVE_RUN))
			pc_->SetPlayerState(PLAYER_STATE_MOVING);
	}

	void StopMove()
	{
		if (!pc_ || !pc_->m_pArea)
			return;
		SendMove(GET_X(pc_), GET_Z(pc_), MSG_MOVE_STOP);
	}

	void BasicAttack(int mobId)
	{
		if (!pc_ || !pc_->m_pArea || DEAD(pc_))
			return;

		// ถ้าไกลเกินระยะตีจริงของตัวละคร เซิร์ฟจะไม่รับ -> ไม่ต้องส่งให้เปลือง
		CCharacter* target = pc_->m_pArea->FindCharInCell(pc_, mobId, (MSG_CHAR_TYPE)MSG_CHAR_NPC);
		if (target == NULL)
			return;
		if (GetDistance(pc_, target) > pc_->m_attackRange * 2.0f)
			return;

		CNetMsg::SP msg(new CNetMsg(MSG_ATTACK));
		RequestClient::doAttack* packet =	reinterpret_cast<RequestClient::doAttack*>(msg->m_buf);
		memset(packet, 0, sizeof(RequestClient::doAttack));
		packet->type = MSG_ATTACK;
		packet->subType = 0;
		packet->aIndex = pc_->m_index;
		packet->aCharType = MSG_CHAR_PC;
		packet->tIndex = mobId;
		packet->tCharType = MSG_CHAR_NPC;
		packet->attackType = 0;
		packet->multicount = 0;
		msg->setSize(sizeof(RequestClient::doAttack));

		do_Attack(pc_, msg);
	}

	// สกิล: เวอร์ชันนี้ยังไม่ส่ง (ต้องมีลำดับ ready->fire ที่ผูกกับ state ของ client)
	// ปล่อยไว้ให้คืน false -> บอทจะตีธรรมดาแทน ปลอดภัยกว่า
	bool UseSkill(int skillId, int mobId)
	{
		(void)skillId; (void)mobId;
		return false;
	}

	bool UseItem(int itemId)
	{
		if (!pc_ || !pc_->m_pArea)
			return false;

		CItem* item = pc_->m_inventory.FindByDBIndex(itemId);
		if (item == NULL)
			return false;
		if (item->getWearPos() != WEARING_NONE)
			return false;
		if (item->Count() < 1)
			return false;

		CNetMsg::SP msg(new CNetMsg(MSG_ITEM));
		RequestClient::doItemUse* packet = reinterpret_cast<RequestClient::doItemUse*>(msg->m_buf);
		memset(packet, 0, sizeof(RequestClient::doItemUse));
		packet->type = MSG_ITEM;
		packet->subType = MSG_ITEM_USE;
		packet->tab = (unsigned short)item->tab();
		packet->invenIndex = (unsigned short)item->getInvenIndex();
		packet->virtualIndex = (unsigned int)item->getVIndex();
		msg->setSize(sizeof(RequestClient::doItemUse));

		do_Item(pc_, msg);
		return true;
	}

	bool PickUp(int dropId)
	{
		if (!pc_ || !pc_->m_pArea)
			return false;

		CNetMsg::SP msg(new CNetMsg(MSG_ITEM));
		RequestClient::doItemTake* packet = reinterpret_cast<RequestClient::doItemTake*>(msg->m_buf);
		memset(packet, 0, sizeof(RequestClient::doItemTake));
		packet->type = MSG_ITEM;
		packet->subType = MSG_ITEM_TAKE;
		packet->char_type = MSG_CHAR_PC;
		packet->char_index = pc_->m_index;
		packet->virtualIndex = dropId;
		msg->setSize(sizeof(RequestClient::doItemTake));

		do_Item(pc_, msg);
		return true;
	}

	bool Revive()
	{
		if (!pc_)
			return false;

		CNetMsg::SP msg(new CNetMsg(MSG_PC_REBIRTH));
		RefMsg(msg) << (int)0 << (char)0 << (char)1;   // ใช้ยันต์ = ไม่, revive ที่เดิม = ใช่
		do_Rebirth(pc_, msg);
		return true;
	}

private:
	static bool IsExcluded(const std::vector<int>& ex, int id)
	{
		for (size_t i = 0; i < ex.size(); ++i)
			if (ex[i] == id)
				return true;
		return false;
	}

	void FillMob(CCharacter* ch, float d, sbot::Mob& out)
	{
		out.id = ch->m_index;
		out.pos = sbot::Vec(GET_X(ch), GET_Z(ch));
		out.dist = d;
		out.hp = (ch->m_maxHP > 0) ? (float)ch->m_hp / (float)ch->m_maxHP : 1.0f;
	}

	bool SendMove(float x, float z, unsigned char moveType)
	{
		if (!pc_ || !pc_->m_pArea)
			return false;

		CNetMsg::SP msg(new CNetMsg(MSG_MOVE));
		RequestClient::moveForNormal* packet = reinterpret_cast<RequestClient::moveForNormal*>(msg->m_buf);
		memset(packet, 0, sizeof(RequestClient::moveForNormal));
		packet->type = MSG_MOVE;
		packet->subType = 0;
		packet->charType = MSG_CHAR_PC;
		packet->moveType = moveType;
		packet->ylayer = (char)GET_YLAYER(pc_);
		packet->index = pc_->m_index;
		packet->speed = pc_->GetRunSpeed();
		packet->x = x;
		packet->z = z;
		packet->h = pc_->m_pArea->GetHeight(GET_YLAYER(pc_), x, z);
		packet->r = GET_R(pc_);
		msg->setSize(sizeof(RequestClient::moveForNormal));

		do_Move(pc_, msg);
		return true;
	}

	CPC* pc_;
};

// ---------------------------------------------------------------------------
//  ทะเบียนบอทของแต่ละตัวละคร
// ---------------------------------------------------------------------------
struct BotSlot
{
	sbot::Config	cfg;
	sbot::Brain*	brain;

	BotSlot() : brain(NULL) {}
	~BotSlot() { delete brain; }
};

static std::map<int, BotSlot*>	g_botList;	// charIndex -> slot
static std::string				g_confPath = "bot.conf";

static bool LoadBotConfig(sbot::Config& cfg)
{
	std::string err;
	if (cfg.LoadFromFile(g_confPath, err))
		return true;

	LOG_ERROR("BOT: cannot load '%s' (%s) - using built-in defaults", g_confPath.c_str(), err.c_str());
	return false;
}

static void StopBot(int charIndex, const char* why)
{
	std::map<int, BotSlot*>::iterator it = g_botList.find(charIndex);
	if (it == g_botList.end())
		return;
	delete it->second;
	g_botList.erase(it);
	LOG_INFO("BOT[%d]: stopped (%s)", charIndex, why ? why : "-");
}

// ---------------------------------------------------------------------------
//  API ที่เซิร์ฟเรียก
// ---------------------------------------------------------------------------
void lcbot::OnHundredMs(int pulse)
{
	(void)pulse;
	if (g_botList.empty())
		return;

	std::vector<int> dead;

	for (std::map<int, BotSlot*>::iterator it = g_botList.begin(); it != g_botList.end(); ++it)
	{
		int charIndex = it->first;
		BotSlot* slot = it->second;

		CPC* pc = PCManager::instance()->getPlayerByCharIndex(charIndex);
		if (pc == NULL)
		{
			dead.push_back(charIndex);
			continue;
		}
		if (STATE(pc->m_desc) != CON_PLAYING)
			continue;

		LcWorld world(pc);
		slot->brain->Tick(world);

		if (!slot->brain->Enabled())
			dead.push_back(charIndex);
	}

	for (size_t i = 0; i < dead.size(); ++i)
		StopBot(dead[i], "auto off");
}

bool lcbot::ChatCommand(CPC* pc, const char* chat)
{
	if (pc == NULL || chat == NULL)
		return false;

	if (strncmp(chat, "/bot", 4) != 0)
		return false;

	const char* arg = chat + 4;
	while (*arg == ' ')
		++arg;

	std::map<int, BotSlot*>::iterator it = g_botList.find(pc->m_index);

	// ---- status ----
	if (strcmp(arg, "status") == 0)
	{
		char buf[256];
		if (it == g_botList.end())
			snprintf(buf, sizeof(buf), "[BOT] ปิดอยู่ พิมพ์ /bot เพื่อเปิด");
		else
			snprintf(buf, sizeof(buf), "[BOT] เปิดอยู่ state=%s kills=%d",
					 it->second->brain->StateName(), it->second->brain->Kills());
		BotSay(pc, buf);
		return true;
	}

	// ---- off ----
	if (strcmp(arg, "off") == 0)
	{
		if (it == g_botList.end())
		{
			BotSay(pc, "[BOT] ปิดอยู่แล้ว");
			return true;
		}
		StopBot(pc->m_index, "player off");
		BotSay(pc, "[BOT] ปิด auto-hunt แล้ว");
		return true;
	}

	// ---- on / toggle ----
	if (arg[0] != '\0' && strcmp(arg, "on") != 0)
	{
		BotSay(pc, "[BOT] คำสั่ง: /bot | /bot on | /bot off | /bot status");
		return true;
	}

	if (it != g_botList.end())
	{
		StopBot(pc->m_index, "player toggle");
		BotSay(pc, "[BOT] ปิด auto-hunt แล้ว");
		return true;
	}

	if (STATE(pc->m_desc) != CON_PLAYING || pc->m_pArea == NULL)
	{
		BotSay(pc, "[BOT] เปิดได้หลังเข้าเกมแล้วเท่านั้น");
		return true;
	}
	if (pc->m_hp <= 0)
	{
		BotSay(pc, "[BOT] ตายอยู่ revive ก่อนแล้วค่อยเปิด");
		return true;
	}

	BotSlot* slot = new BotSlot;
	LoadBotConfig(slot->cfg);

	// ปรับระยะตีให้ไม่เกินระยะจริงของอาชีพ/อาวุธ (เซิร์ฟตรวจอยู่ที่ m_attackRange*2)
	if (slot->cfg.attackRange > pc->m_attackRange * 1.8f)
		slot->cfg.attackRange = pc->m_attackRange * 1.8f;

	slot->brain = new sbot::Brain(slot->cfg);
	slot->brain->Enable(true);
	g_botList[pc->m_index] = slot;

	LOG_INFO("BOT[%d]: enabled by player (attackRange=%.2f)", pc->m_index, slot->cfg.attackRange);
	BotSay(pc, "[BOT] เปิด auto-hunt แล้ว (ฟรีทุกคน) ปิดด้วย /bot off");
	return true;
}

void lcbot::Remove(CPC* pc)
{
	if (pc == NULL)
		return;
	StopBot(pc->m_index, "logout");
}
