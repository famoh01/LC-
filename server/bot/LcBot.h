// LcBot.h  -  ตัวเชื่อมบอทเข้ากับ GameServer จริง (LastChaos TH)
//
// ใช้งาน:
//   * ServerTimerPerHundredMSecond::operate()  ->  lcbot::OnHundredMs(gserver->m_pulse)
//   * do_Chat() (หลัง chat.Trim())             ->  if (lcbot::ChatCommand(ch, (const char*)chat)) return;
//
// คำสั่งผู้เล่น (พิมพ์ในช่องแชท):
//   /bot           เปิด/ปิด auto-hunt
//   /bot on|off    เปิด/ปิด
//   /bot status    ดูสถานะ
#ifndef LC_BOT_H
#define LC_BOT_H

class CPC;

namespace lcbot {

// เรียกทุก 100ms จาก ServerTimerPerHundredMSecond
void OnHundredMs(int pulse);

// คืน true ถ้าเป็นคำสั่งของบอท (ไม่ต้อง broadcast ต่อ)
bool ChatCommand(CPC* pc, const char* chat);

// ปิดบอทของผู้เล่นรายนี้ (เรียกตอน logout ได้ ไม่เรียกก็ได้ มี self-heal อยู่แล้ว)
void Remove(CPC* pc);

}  // namespace lcbot

#endif
