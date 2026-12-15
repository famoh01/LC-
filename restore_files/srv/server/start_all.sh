#!/bin/bash
# โค้ดใช้ getcwd() หา newStobm.bin → ต้อง cd เข้าโฟลเดอร์ย่อยเสมอ
set -u
ROOT="$(cd "$(dirname "$0")" && pwd)/ServerRelease"
run() { d="$1"; b="$2"; mkdir -p "$ROOT/$d/LogFiles"
        echo "start $d/$b"; (cd "$ROOT/$d" && nohup "./$b" >> "LogFiles/$b.stdout.log" 2>&1 &) ; sleep 2; }
run Messenger  Messenger
run Helper     Helper
run SubHelper  SubHelper
run Connector  Connector
run Login      LoginServer
run Gameserver GameServer
echo "---- ตรวจสถานะ ----"; "$(dirname "$0")/check.sh"
