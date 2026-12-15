#!/bin/bash
echo "== โปรเซส =="; ps -eo pid,comm,args | grep -E 'LoginServer|Messenger|Connector|Helper|SubHelper|GameServer' | grep -v grep || echo "(ไม่มี)"
echo "== พอร์ต =="; ss -lntup 2>/dev/null | grep -E ':(4001|4112|4006|3000|50401|4102|4101)\b' || echo "(ไม่มี)"
echo "== log ล่าสุด =="; find "$(dirname "$0")/ServerRelease" -path '*LogFiles*' -type f -printf '%T@ %p\n' 2>/dev/null | sort -rn | head -8 | cut -d' ' -f2- | while read f; do echo "--- $f"; tail -5 "$f"; done
